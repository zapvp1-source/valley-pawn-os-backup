import csv,os,glob,collections,re
from datetime import date,datetime,timedelta
P=os.path.expanduser("~/mnt/Projects/")
O=P+"Bravo Data Extraction/output/"; T=P+"Loan Reminder Texts/trial/"
S=["CUL","HAR","LEX","ROA","WAY"]
def pd(s):
    try: return datetime.strptime(s.split()[0],"%m/%d/%Y").date()
    except: return None
lists={}
def L(d,s):
    k=(d,s)
    if k not in lists:
        f=O+"%s_%s_loan-reminders.csv"%(d.isoformat(),s)
        if not os.path.exists(f): lists[k]=None
        else:
            m={}
            for r in csv.DictReader(open(f,encoding="utf-8-sig",errors="replace")):
                t=r["Ticket Number"].strip()
                if t not in m: m[t]=(r["Disposition"].strip(),pd(r["Due Date"]),r["MobilePawn"].strip(),pd(r.get("Last Payment") or ""),r["Customer"].strip())
            lists[k]=m
    return lists[k]
def texted(d,s,kinds):
    """tickets texted on send date d"""
    pf=T+"%s/plan_%s.csv"%(d.isoformat(),s); sf=T+"%s/sent_%s.csv"%(d.isoformat(),s)
    if not (os.path.exists(pf) and os.path.exists(sf)): return set(),False
    ok={(r["phone"],r["kind"]) for r in csv.DictReader(open(sf)) if r["status"]=="200"}
    out=set()
    for r in csv.DictReader(open(pf)):
        if r["kind"] in kinds and (r["phone"],r["kind"]) in ok:
            for t in r["tickets"].split(): out.add(t)
    return out,True
def resolved(s,t,X,by):
    """paid or extended by date `by` (list pulled that night)"""
    for back in range(0,3):
        m=L(by-timedelta(back),s) if back==0 else None
        if back==0 and m is None:
            # nearest later list
            for fw in range(1,4):
                m=L(by+timedelta(fw),s)
                if m: break
        if m: break
    if not m or t not in m: return None
    disp,due,mp,lp,c=m[t]
    return (disp!="ON LOAN") or (due and due>X)
res=collections.defaultdict(lambda: collections.Counter())
first=date(2026,11,22); last=date(2026,12,4)   # due dates X with at least 3 days of follow-up (lists through 12/6)
X=first
while X<=last:
    for s in S:
        base=L(X-timedelta(2),s)   # list used for the send on X-1
        if not base: continue
        tx,sent_ok=texted(X-timedelta(1),s,{"courtesy"})
        for t,(disp,due,mp,lp,c) in base.items():
            if disp!="ON LOAN" or due!=X: continue
            if t in tx or any(t.endswith(x) or x.endswith(t) for x in tx if len(x)>=5 and len(t)>=5 and (t in x or x in t)): g="texted (Chekkit)"
            elif mp.lower()=="activated": g="app customer (Bravo app message)"
            elif not sent_ok and (X-timedelta(1))>=date(2026,12,2): g="not texted: send missed that day"
            elif not sent_ok: g="texted by Bravo (before switch)"
            else: g="not texted: no phone / opted out / dead"
            for lab,by in (("a by due date",X),("ab by due+2",X+timedelta(2)),("b by due+3",X+timedelta(3)),("c by due+7",X+timedelta(7))):
                if by>date(2026,12,6): continue
                r=resolved(s,t,X,by)
                if r is None: continue
                res[(g,lab)]["n"]+=1; res[(g,lab)]["ok"]+=1 if r else 0
                res[(g,lab,s)]["n"]+=1; res[(g,lab,s)]["ok"]+=1 if r else 0
    X+=timedelta(1)
print("LOANS DUE 11/23-12/3: paid or extended")
for k in sorted(k for k in res if len(k)==2):
    v=res[k]; print("  %-48s %-12s %4d of %4d = %4.1f%%"%(k[0],k[1],v["ok"],v["n"],100*v["ok"]/max(1,v["n"])))
