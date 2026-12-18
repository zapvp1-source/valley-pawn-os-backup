#!/usr/bin/env python3
"""supply_annual.py — yearly per-store supply order builder (2026-12-17, FLEET-INTAKE "Yearly supply order per store").
Additive: reuses supply_order.py's browser + pacing + human-check; never places an order.
  probe            open Business Analytics, screenshot + text dump (find the Items report UI)
  pull FROM TO     download Business Analytics > Reports > Items CSV for order dates FROM..TO into purchasing/
"""
import os, sys, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import supply_order as so

OUT = os.path.join(so.P, "annual_2027")

def dump(page, name):
    so.shot(page, name)
    try:
        open(os.path.join(so.RUNDIR, name + ".txt"), "w").write(page.inner_text("body")[:20000])
    except Exception as e:
        so.log("txt fail", e)

def probe():
    p, ctx, page, vb = so.browser()
    try:
        so.ensure_signed_in(page); so.human_check(page)
        so.log("signed in, no human check on order history")
        for name, url in [("aba", "https://www.amazon.com/b2b/aba/"),
                          ("aba_reports", "https://www.amazon.com/b2b/aba/reports")]:
            so.pace()
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(6)
            so.human_check(page)
            so.log(name, "->", page.url)
            dump(page, name)
    finally:
        vb.close(ctx); p.stop()
    so.log("rundir", so.RUNDIR)

REPORT = ("https://www.amazon.com/b2b/aba/reports?reportType={rt}&dateSpanSelection=CUSTOM_RANGE"
          "&fromDate.day={fd}&fromDate.month={fm}&fromDate.year={fy}&toDate.day={td}&toDate.month={tm}&toDate.year={ty}")

def report_url(frm, to, rt="items_report_1"):
    fy, fm, fd = [int(x) for x in frm.split("-")]
    ty, tm, td = [int(x) for x in to.split("-")]
    return REPORT.format(rt=rt, fd=fd, fm=fm - 1, fy=fy, td=td, tm=tm - 1, ty=ty)   # Amazon months are 0-based

def probe2(frm, to):
    p, ctx, page, vb = so.browser()
    try:
        so.ensure_signed_in(page); so.human_check(page)
        so.pace()
        page.goto(report_url(frm, to, rt), wait_until="domcontentloaded", timeout=60000)
        time.sleep(12)
        so.human_check(page)
        so.log("report ->", page.url)
        dump(page, "items_report")
        btns = page.evaluate("""() => Array.from(document.querySelectorAll('button,a,[role=button],input[type=submit]'))
             .map(e => (e.innerText||e.value||e.getAttribute('aria-label')||'').trim().slice(0,60) + ' | ' + (e.id||'') + ' | ' + (e.getAttribute('data-testid')||''))
             .filter(t => /download|export|csv|generate|request|apply|run/i.test(t))""")
        for b in btns: so.log("BTN", b)
    finally:
        vb.close(ctx); p.stop()
    so.log("rundir", so.RUNDIR)

def pull(frm, to):
    """Quarter chunks (Amazon shows no records for a >1-year custom range). Click Generate report, catch the CSV."""
    import datetime as dt
    d0 = dt.date.fromisoformat(frm); d1 = dt.date.fromisoformat(to)
    chunks, a = [], d0
    while a <= d1:
        m = a.month + 3; y = a.year + (m - 1) // 12; m = (m - 1) % 12 + 1
        b = min(dt.date(y, m, 1) - dt.timedelta(days=1), d1)
        chunks.append((a, b)); a = b + dt.timedelta(days=1)
    os.makedirs(os.path.join(so.P, "items_reports"), exist_ok=True)
    p, ctx, page, vb = so.browser()
    got = []
    try:
        import random
        first = True
        for a, b in chunks:
            if not first:
                time.sleep(25 + random.random() * 20)   # slow: Amazon's bot check tripped at ~4 loads/min
            first = False
            page.goto(report_url(a.isoformat(), b.isoformat()), wait_until="domcontentloaded", timeout=60000)
            if "signin" in page.url:
                raise RuntimeError("AMAZON_SIGNIN")
            so.human_check(page)
            # wait for the table (or a settled empty state) instead of a fixed sleep
            for _ in range(30):
                time.sleep(2)
                try:
                    if page.locator("table tbody tr, [role=row]").count() > 1:
                        break
                except Exception:
                    pass
            time.sleep(3)
            so.human_check(page)
            body = page.inner_text("body")
            tag = "%s_%s" % (a.strftime("%Y%m%d"), b.strftime("%Y%m%d"))
            if "There are no records" in body:
                # try the page's own Submit once (URL params sometimes need it)
                try:
                    page.get_by_role("button", name="Submit").first.click(timeout=5000); time.sleep(10)
                    body = page.inner_text("body")
                except Exception:
                    pass
            if "There are no records" in body:
                so.log(tag, "NO RECORDS"); dump(page, "nore_" + tag); continue
            dest = os.path.join(so.P, "items_reports", "items_%s.csv" % tag)
            try:
                with page.expect_download(timeout=150000) as dl:
                    page.locator("[data-testid=download-csv-file]").first.click()
                dl.value.save_as(dest)
                so.log(tag, "saved", dest, os.path.getsize(dest)); got.append(dest)
            except Exception as e:
                so.log(tag, "no direct download:", type(e).__name__, str(e)[:150]); dump(page, "gen_" + tag)
    finally:
        vb.close(ctx); p.stop()
    so.log("DONE", len(got), "of", len(chunks), "rundir", so.RUNDIR)

def pull1(frm, to, rt="items_report_1", prefix="items"):
    """ONE page load: open the Items report, type the date range, Generate report, take the CSV
    (direct download, else newest file in Download history). Amazon's bot check trips on repeated report loads."""
    import datetime as dt
    d0 = dt.date.fromisoformat(frm); d1 = dt.date.fromisoformat(to)
    os.makedirs(os.path.join(so.P, "items_reports"), exist_ok=True)
    dest = os.path.join(so.P, "items_reports", prefix + "_%s_%s.csv" % (d0.strftime("%Y%m%d"), d1.strftime("%Y%m%d")))
    p, ctx, page, vb = so.browser()
    try:
        page.goto(report_url(frm, to, rt), wait_until="domcontentloaded", timeout=60000)
        if "signin" in page.url:
            raise RuntimeError("AMAZON_SIGNIN")
        so.human_check(page)
        time.sleep(15)
        so.human_check(page)
        vals = [el.get_attribute("value") for el in page.locator("input[type=text]").all()]
        so.log("date fields:", vals)
        dump(page, "after_load")
        try:
            with page.expect_download(timeout=300000) as dl:
                page.locator("[data-testid=download-csv-file]").first.click()
            dl.value.save_as(dest)
            so.log("saved", dest, os.path.getsize(dest)); return
        except Exception as e:
            so.log("no direct download:", type(e).__name__, str(e)[:120])
        dump(page, "after_generate")
        # Download history: newest ready file
        for attempt in range(10):
            try:
                page.get_by_text("Download history").first.click(timeout=5000); time.sleep(4)
                dump(page, "history_%d" % attempt)
                with page.expect_download(timeout=20000) as dl:
                    page.locator("a:has-text('Download'), button:has-text('Download')").filter(has_not_text="history").first.click()
                dl.value.save_as(dest)
                so.log("saved from history", dest, os.path.getsize(dest)); return
            except Exception as e:
                so.log("history try", attempt, type(e).__name__, str(e)[:100])
                try: page.keyboard.press("Escape")
                except Exception: pass
                time.sleep(30)
    finally:
        vb.close(ctx); p.stop()
        so.log("rundir", so.RUNDIR)

if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if a and a[0] == "probe":
            probe()
        elif a and a[0] == "pull1":
            pull1(a[1], a[2], *(a[3:5]))
        elif a and a[0] == "pull":
            pull(a[1], a[2])
        elif a and a[0] == "probe2":
            probe2(a[1], a[2])
        else:
            print(__doc__)
    except RuntimeError as e:
        so.log("STOPPED:", e)
