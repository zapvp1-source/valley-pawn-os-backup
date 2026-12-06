#!/usr/bin/env python3
"""final_targets.py --month YYYY-MM  (month = the month just closed)

Joshua's target method (set 2026-11-01/02, used for Nov and Dec 2026). Runs AFTER bonus_engine targets +
sheet_sync and replaces data/<next>/targets.json with the final numbers, keeping the others under `superseded`.

  base[store]  = max(sheet-method target, closed-month ending assets x store's trailing-12 yield)
  target       = round(base x EDGE)
  Waynesboro   = priced on Culpeper's trailing-12 yield (its own runs abnormally high)
  Exclusions   = months left out of a store's yield average (one-off scrap months)

Also writes out/<month>/slack_targets.txt = the revenue-only field post (no company total, no edge %).
Exit 0 = written, 2 = held (closed month not in history.json).
"""
import argparse, datetime as dt, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import bonus_engine as E
import sheet_sync as SS

EDGE = 1.04                                   # Joshua 2026-11-01: edge targets up 4%
PRICE_ON = {'WAY': 'CUL'}                     # Joshua 2026-09 / 2026-11-02
YIELD_EXCLUDE = {'HAR': ['2026-06']}          # June 2026 HAR scrap month (drops out of the window by 2027-06)
STORES = ['CUL', 'HAR', 'ROA', 'LEX', 'WAY']
NAMES = {'CUL': 'Culpeper', 'HAR': 'Harrisonburg', 'ROA': 'Roanoke', 'LEX': 'Lexington', 'WAY': 'Waynesboro'}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--month', required=True); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args(); month = a.month; nxt = E.next_month(month)
    H = json.load(open(os.path.join(ROOT, 'data', 'history.json')))
    if not all(H.get(month, {}).get(s) for s in STORES):
        print('HELD: %s not complete in history.json' % month); return 2
    # sheet method (same functions sheet_sync uses; plan from the local mirror, else DEFAULT_PLAN)
    MS = sorted(m for m in H if all(H[m].get(s) for s in STORES))
    plan, plan_src = SS.read_plan(os.path.join(ROOT, 'data', 'VP BONUS FINAL Updated.mirror.xlsx'))
    sheet = {}
    if nxt[:4] == month[:4]:
        OT = SS.open_targets(H, MS, SS.seasonal(H, MS), plan, month[:4])
        sheet = {s: OT[s]['targets'].get(nxt[5:]) for s in STORES}
    # trailing-12 yields
    win = E.trailing_months(month, 12); yld = {}
    for s in STORES:
        ys = [H[m][s]['net_revenue'] / H[E.prev_month(m)][s]['ending_assets']
              for m in win if m not in YIELD_EXCLUDE.get(s, [])
              and H.get(m, {}).get(s) and H.get(E.prev_month(m), {}).get(s) and H[E.prev_month(m)][s]['ending_assets']]
        yld[s] = (sum(ys) / len(ys), len(ys)) if len(ys) >= 9 else (None, len(ys))
    base, notes, tg = {}, {}, {}
    for s in STORES:
        src = PRICE_ON.get(s, s); y = yld[src][0]; ea = H[month][s]['ending_assets']
        yt = ea * y if y else None
        cands = [v for v in (sheet.get(s), yt) if v]
        if not cands:
            print('HELD: no target method available for %s' % s); return 2
        base[s] = round(max(cands)); tg[s] = round(base[s] * EDGE)
        notes[s] = 'assets %s x %s yield %.2f%%%s = %s; sheet %s; base %s; x%.2f = %s' % (
            round(ea), NAMES[src], (y or 0) * 100, ' (ex ' + ','.join(YIELD_EXCLUDE[s]) + ')' if s in YIELD_EXCLUDE else '',
            round(yt) if yt else '-', round(sheet[s]) if sheet.get(s) else '-', base[s], EDGE, tg[s])
    pym = '%d-%s' % (int(nxt[:4]) - 1, nxt[5:])
    py = {s: H.get(pym, {}).get(s, {}).get('net_revenue') for s in STORES}
    out = {'targets': tg, 'prior_year': py, 'method': 'yield+edge', 'edge_multiple': EDGE,
           'source': "Joshua's method: max(sheet, ending assets x trailing-12 yield), WAY on CUL yield, scrap-month exclusions, x%.2f (final_targets.py)" % EDGE,
           'base_targets': base, 'notes': notes, 'plan_source': plan_src, 'closed_month': month,
           'generated': dt.datetime.now().isoformat(timespec='seconds'), 'company_target': sum(tg.values())}
    below = [s for s in STORES if py[s] and tg[s] <= py[s]]
    if below: out['below_prior_year'] = below
    print(json.dumps(out, indent=1))
    if a.dry: return 0
    nd = os.path.join(ROOT, 'data', nxt); os.makedirs(nd, exist_ok=True); tp = os.path.join(nd, 'targets.json')
    if os.path.exists(tp):
        prev = json.load(open(tp))
        if prev.get('published'): print('NOT OVERWRITTEN: %s targets already published' % nxt); return 0
        out['superseded'] = {'previous': prev.get('targets'), 'previous_method': prev.get('method')}
    json.dump(out, open(tp, 'w'), indent=1)
    ml = MONTHS[int(nxt[5:]) - 1]
    # Slack mrkdwn (*bold*, :emoji:) to match #bonus-goals; the message body rotates by month so no two
    # consecutive announcements read the same (Joshua 2026-12-02).
    BODY = {
        '01': "New year, new numbers. Every store's target is above what you did last January. Start fast and the rest of the month gets easier.",
        '02': "Short month, same goal. Each target is set above last February. Tax refunds are coming in, so make every one of those customers count.",
        '03': "Spring is here and the book is bigger than a year ago. Every number sits above last March. Go earn it.",
        '04': "April targets are out. Each one is above what your store did last April. Keep the loans turning and the cases full.",
        '05': "May numbers are set, and every store's target is above last May. Push the summer gear and the gold.",
        '06': "Halfway through the year. Each June target is above last June. Finish the first half on a high note.",
        '07': "July targets are live. Every number is above last July. Summer traffic is yours to take.",
        '08': "August numbers are out, each above last August. Back-to-school month, so stay sharp on electronics and tools.",
        '09': "September targets are set above last September. Fall starts now. Build the book.",
        '10': "October numbers are in, every one above last October. Hunting season and the holiday run-up start here.",
        '11': "November targets are out, each above last November. Holiday shoppers are coming. Be ready for them.",
        '12': "Last month of the year. Holiday traffic is here, and every layaway, gift sale and loan renewal counts toward your number. Each target is above what your store did last December.",
    }
    CLOSE = {'12': "Let's close out 2026 strong. :muscle:", '01': "Let's set the tone for %s. :muscle:" % nxt[:4]}
    L = [':date: *%s %s Bonus Targets*' % (ml, nxt[:4]), '']
    L += ['%s — *$%s*' % (NAMES[s], format(tg[s], ',')) for s in STORES]
    body = BODY[nxt[5:]]
    if below:
        body = "%s targets are set on what each store's loans and inventory should earn this month." % ml
    L += ['', body, '', CLOSE.get(nxt[5:], "Let's have a great %s. :muscle:" % ml)]
    od = os.path.join(ROOT, 'out', month); os.makedirs(od, exist_ok=True)
    open(os.path.join(od, 'slack_targets.txt'), 'w').write('\n'.join(L) + '\n')
    with open(os.path.join(ROOT, 'RUN_LOG.md'), 'a') as f:
        f.write('\n## %s — final_targets %s -> %s\n%s (company $%s).\n' % (dt.datetime.now().isoformat(timespec='minutes'), month, nxt,
                ' · '.join('%s $%s' % (s, format(tg[s], ',')) for s in STORES), format(sum(tg.values()), ',')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
