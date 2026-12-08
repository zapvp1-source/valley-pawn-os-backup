import csv,os,collections,re,sys
from datetime import date,timedelta
sys.path.insert(0,'.'); exec(open("loans.py").read().split("res=collections")[0])
def nn(s): return re.sub(r"[^a-z]","",(s or "").lower())
def status(d,s):
    m=L(d,s)
    if not m: return None
    out={}
    for t,(disp,due,mp,lp,c) in m.items():
        k=nn(c)
        if mp.lower()=="activated": out[k]="A"
        else: out.setdefault(k,"N")
    return out
def newcust(d,s):
    f=O+"%s_%s_loan-reminders.csv"%(d.isoformat(),s); out=set()
    if not os.path.exists(f): return out
    for r in csv.DictReader(open(f,encoding="utf-8-sig",errors="replace")):
        try: a=int(r["Age"])
        except: continue
        if r["Disposition"].strip()=="ON LOAN" and 0<=a<=6 and r["MobilePawn"].strip().lower()=="not activated": out.add(nn(r["Customer"]))
    return out
A=collections.Counter(); B=collections.Counter()
for s in S:
    seen=set()
    for i in range(0,3):   # Chekkit invitations sent 11/28-11/30
        d=date(2026,11,28)+timedelta(i)
        pf=T+"%s/plan_%s.csv"%(d.isoformat(),s); sf=T+"%s/sent_%s.csv"%(d.isoformat(),s)
        if not os.path.exists(sf): continue
        ok={r["phone"] for r in csv.DictReader(open(sf)) if r["status"]=="200" and r["kind"]=="app_invite"}
        st=status(d+timedelta(7),s) or status(d+timedelta(6),s)
        for r in csv.DictReader(open(pf)):
            if r["kind"]=="app_invite" and r["phone"] in ok:
                k=nn(r["name"])
                if k in seen or not st or k not in st: continue
                seen.add(k); A["n"]+=1; A["act"]+= st[k]=="A"; A[s+"n"]+=1; A[s+"a"]+=st[k]=="A"
    seen=set()
    for i in range(0,2):   # Bravo's own invitation era: new non-app loan customers seen 11/20-11/21
        d=date(2026,11,20)+timedelta(i)
        st=status(d+timedelta(7),s)
        for k in newcust(d,s):
            if k in seen or not st or k not in st: continue
            seen.add(k); B["n"]+=1; B["act"]+= st[k]=="A"
print("Chekkit invitation 11/28-11/30 -> app active 7 days later:",A["act"],"of",A["n"],{s:(A[s+"a"],A[s+"n"]) for s in S})
print("Bravo invitation era (new non-app loan customers 11/20-21) -> active 7 days later:",B["act"],"of",B["n"])
