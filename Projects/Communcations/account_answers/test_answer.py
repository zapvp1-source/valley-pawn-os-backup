#!/usr/bin/env python3
"""Self-checks for the answer engine against the current accounts db (ACCOUNTS_DB or ./accounts.sqlite)."""
import os, sys, sqlite3
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import answer as A
db = os.environ.get("ACCOUNTS_DB") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "accounts.sqlite")
c = sqlite3.connect(db); fails = 0
def check(label, cond):
    global fails; print(("PASS " if cond else "FAIL ") + label); fails += (not cond)
ph, nm, bd = c.execute("""select c.phone,c.name,c.dob from customers c join loans l on l.customer_key=c.name_key and l.store=c.store
                          where c.dob is not null group by c.phone having count(distinct c.name_key)=1 limit 1""").fetchone()
mm, dd = bd.split("-")
r = A.answer(ph, nm, f"{mm}/{dd}/1980", db=db, practice=False); check("verified customer gets answer", r["action"] == "answer" and "as of" in r["text"])
check("answer never quotes payoff", "payoff" in r["text"] and "$" not in r["text"].split("For exact")[1])
check("wrong birthday -> handoff", A.answer(ph, nm, "01/01/1900" if bd != "01-01" else "02/02/1900", db=db, practice=False)["action"] == "handoff")
check("no birthday given -> handoff", A.answer(ph, nm, None, db=db, practice=False)["action"] == "handoff")
check("wrong name -> handoff", A.answer(ph, "Zed Nobody", f"{mm}/{dd}", db=db, practice=False)["action"] == "handoff")
check("unknown phone -> handoff", A.answer("5550000000", nm, f"{mm}/{dd}", db=db, practice=False)["action"] == "handoff")
hp = c.execute("select phone from customers group by phone having count(distinct name_key)>1 limit 1").fetchone()[0]
two = c.execute("select name,dob from customers where phone=? group by name_key", (hp,)).fetchall()
check("shared phone, name picks one person (no crash)", A.answer(hp, two[0][0], None, db=db, practice=False)["action"] == "handoff")
nl = c.execute("select c.phone,c.name,c.dob from customers c where c.dob is not null and not exists(select 1 from loans l where l.customer_key=c.name_key) and not exists(select 1 from layaways y where y.customer_key=c.name_key) group by c.phone having count(distinct name_key)=1 limit 1").fetchone()
check("no loans found -> handoff, never 'you have nothing'", A.answer(nl[0], nl[1], nl[2].replace("-", "/"), db=db, practice=False)["action"] == "handoff")
print("FAILURES:", fails); sys.exit(1 if fails else 0)
