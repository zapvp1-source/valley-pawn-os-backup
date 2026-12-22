#!/usr/bin/env python3
"""Customer account answers - answer engine (PRACTICE MODE ONLY until DOB is loaded and Joshua approves live).

answer(phone, stated_name, stated_dob=None) -> dict(action, text, reason)
  action = "answer"  : reply text is safe to send (only when verification passed)
           "handoff" : send nothing automated about the account; route to store staff
Rules (phone policy + 12/18-12/19 plan):
  * phone must match exactly one customer record; the stated name must match that record
  * birthday must match before ANY account detail (Bravo keeps month+day, no year); none on file -> handoff
  * never say "you have no loans/layaways" (the nightly pull covers ~97% of open tickets) -> handoff
  * every answer carries "as of" the data date; payoff and extension amounts are quoted in store only
"""
import os, re, sqlite3, sys, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
STORE = {"CUL": "Culpeper", "HAR": "Harrisonburg", "LEX": "Lexington", "ROA": "Roanoke", "WAY": "Waynesboro"}
PHONE = {"CUL": "(540) 445-5510", "HAR": "", "LEX": "", "ROA": "", "WAY": ""}  # filled from store registry before live

def _digits(p):
    d = re.sub(r"\D", "", p or ""); return d[-10:] if len(d) >= 10 else ""
def _key(n):
    return " ".join(re.sub(r"[^A-Z ]", " ", (n or "").upper()).split())
def _d(iso):
    return dt.date.fromisoformat(iso).strftime("%b %-d") if iso else "?"

def month_day(s):
    """Accepts 3/20/1973, 03-20, 1973-03-20, March 20 ... -> 'MM-DD' (Bravo stores month+day only)."""
    s = re.sub(r"(?<=\d)(st|nd|rd|th)\b", "", (s or "").strip(), flags=re.I).replace(".", "")
    for f in ("%m/%d/%Y", "%m/%d/%y", "%m-%d-%Y", "%m-%d-%y", "%Y-%m-%d", "%m/%d", "%m-%d", "%B %d", "%b %d", "%B %d %Y", "%B %d, %Y", "%b %d %Y", "%b %d, %Y"):
        try: return dt.datetime.strptime(s, f).strftime("%m-%d")
        except ValueError: pass
    return ""

def name_matches(stated, on_file):
    s, f = _key(stated).split(), _key(on_file).split()
    return bool(s) and len(s) >= 2 and s[0] == f[0] and s[-1] == f[-1]

def answer(phone, stated_name, stated_dob=None, db=None, practice=True):
    c = sqlite3.connect(db or os.path.join(HERE, "accounts.sqlite"))
    as_of = c.execute("select v from meta where k='as_of'").fetchone()[0]
    ph = _digits(phone)
    if not ph:
        return {"action": "handoff", "reason": "no usable phone"}
    recs = c.execute("select store,name,name_key,dob from customers where phone=?", (ph,)).fetchall()
    if not recs:
        return {"action": "handoff", "reason": "phone not on file"}
    recs = [r for r in recs if name_matches(stated_name, r[1])]   # household phones: the stated name picks the person
    people = {r[2] for r in recs}
    if not recs:
        return {"action": "handoff", "reason": "stated name does not match anyone on this phone"}
    if len(people) > 1:
        return {"action": "handoff", "reason": f"name fits {len(people)} customers on this phone"}
    store_list, name, nk = sorted({r[0] for r in recs}), recs[0][1], recs[0][2]
    md = month_day(stated_dob)
    dob_ok = bool(md) and any(r[3] == md for r in recs)
    if not dob_ok and not practice:
        return {"action": "handoff", "reason": "birthday not verified"}
    q = ",".join("?" * len(store_list))
    loans = c.execute(f"select store,ticket,item,amount,due_date from loans where customer_key=? and store in ({q}) order by due_date",
                      (nk, *store_list)).fetchall()
    lays = c.execute(f"select store,number,item,balance,next_due from layaways where customer_key=? and store in ({q}) order by next_due",
                     (nk, *store_list)).fetchall()
    if not loans and not lays:
        return {"action": "handoff", "reason": "nothing found (never tell a customer they have nothing)"}
    lines = [f"Hi {name.split()[0].title()}, here's your account as of {_d(as_of)}:"]
    tickets = {}
    for s, t, item, amt, due in loans:
        clean = re.split(r",?\s*serial\b|,?\s*s/n\b|,?\s*sn[:#]", item or "", flags=re.I)[0].strip(" ,")
        tickets.setdefault((s, t), [due, []])[1].append(clean.title())
    for (s, t), (due, items) in tickets.items():
        late = due and due < dt.date.today().isoformat()
        lines.append(f"- Loan {t[-6:]} ({STORE[s]}): {', '.join(items)[:60]}, {'PAST DUE since' if late else 'due'} {_d(due)}")
    for s, n, item, bal, nxt in lays:
        lines.append(f"- Layaway {n[-8:]} ({STORE[s]}): {(item or '').title()[:40]}, balance ${bal:,.2f}, next payment due {_d(nxt)}")
    lines.append("For exact payoff or extension amounts, call or stop by the store. Paid today? It will show tomorrow.")
    out = {"action": "answer", "text": "\n".join(lines), "as_of": as_of}
    if practice and not dob_ok:
        out["practice_note"] = "PRACTICE: live mode would hand off - birthday not verified"
    return out

if __name__ == "__main__":
    import json; print(json.dumps(answer(*sys.argv[1:4], db=os.environ.get("ACCOUNTS_DB")), indent=1))
