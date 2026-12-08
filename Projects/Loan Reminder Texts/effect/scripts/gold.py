import csv,os,glob,collections,re,sqlite3,sys
from datetime import date,datetime,timedelta
P=os.path.expanduser("~/mnt/Projects/"); O=P+"Bravo Data Extraction/output/"; E_=P+"Loan Reminder Texts/effect/"
S=["CUL","HAR","LEX","ROA","WAY"]
def nn(s): return re.sub(r"[^a-z]","",(s or "").lower())
def p10(s):
    d=re.sub(r"\D","",s or ""); return d[-10:] if len(d)>=10 else ""
GOLD=re.compile(r"gold|silver|ring|chain|bracelet|necklace|earring|pendant|coin|bullion|scrap|platinum|diamond|jewel|charm|watch",re.I)
def phones(s):
    m={}
    for pat,nc,pc in (("*_%s_forfeiture-winback-comparison-contacts.csv","Name","Phone"),("*_%s_chekkit-invites-range.csv","first_name","phone"),("*_%s_reminder-phones.csv","first_name","phone")):
        for f in sorted(glob.glob(O+pat%s)):
            try:
                for r in csv.DictReader(open(f,encoding="utf-8-sig",errors="replace")):
                    n,p=nn(r.get(nc)),p10(r.get(pc))
                    if n and p: m[n]=p
            except Exception: pass
    return m
db=sqlite3.connect(os.path.expanduser("~/wh/w.sqlite"))
def events(s,pm,extra_buys=None):
    """per phone: list of (date, type) type in gold_buy, buy, loan, purchase"""
    ev=collections.defaultdict(list); tot=0; hit=0; seen=set()
    for kind,tk,cat,cust,wd in db.execute("select kind,ticket_no,category,customer,written_date from ticket_items where store=?",(s,)):
        if not wd or not cust: continue
        key=(tk,cat)
        d=date.fromisoformat(wd[:10]); tot+=1; p=pm.get(nn(cust))
        if not p: continue
        hit+=1
        if kind=="BUY":
            ev[p].append((d,"buy",tk))
            if GOLD.search(cat or ""): ev[p].append((d,"gold_buy",tk))
        else: ev[p].append((d,"loan",tk))
    for cust,sd in db.execute("select last_sold_to,status_date from item_master where store=? and status='SOLD' and last_sold_to<>''",(s,)):
        p=pm.get(nn(cust))
        if p and sd: ev[p].append((date.fromisoformat(sd[:10]),"purchase",sd))
    for (d,cat,cust,tk) in (extra_buys or []):
        p=pm.get(nn(cust)); tot+=1
        if not p: continue
        hit+=1; ev[p].append((d,"buy",tk))
        if GOLD.search(cat or ""): ev[p].append((d,"gold_buy",tk))
    return ev,hit,tot
def rate(ev,group,a,b,typ):
    return sum(1 for p in group if any(a<=d<=b and t==typ for d,t,_ in ev.get(p,())))
def recips(s):
    f=E_+"recipients_%s.csv"%s
    if not os.path.exists(f): f+=".tmp"
    by=collections.defaultdict(set); stops=collections.Counter(); rep=collections.Counter()
    for r in csv.DictReader(open(f)):
        if r["kind"]=="gold":
            d=date.fromisoformat(r["sent_at"][:10]); by[d].add(r["phone"])
            stops[d]+= r["stop72h"]=="y"; rep[d]+= r["replied72h"]=="y"
    return {d:v for d,v in by.items() if len(v)>=300},stops,rep
if __name__=="__main__":
    W=int(sys.argv[1]) if len(sys.argv)>1 else 14
    T=collections.Counter()
    for s in S:
        pm=phones(s); ev,hit,tot=events(s,pm); by,stops,rep=recips(s)
        allp=set(pm.values())
        print("== %s  phones known for %d of %d ticket rows (%.0f%%)"%(s,hit,tot,100*hit/max(1,tot)))
        for D in sorted(by):
            if D>date(2026,9,30): continue
            R=by[D]; N=allp-R
            for typ in ("gold_buy","buy","loan","purchase"):
                after=rate(ev,R,D,D+timedelta(W-1),typ)
                befs=[rate(ev,R,D-timedelta(W*(k+1)),D-timedelta(W*k+1),typ) for k in range(4)]
                bef=sum(befs)/4
                n_after=rate(ev,N,D,D+timedelta(W-1),typ); n_bef=sum(rate(ev,N,D-timedelta(W*(k+1)),D-timedelta(W*k+1),typ) for k in range(4))/4
                if typ=="gold_buy": print("  %s texted %d | sold us gold/silver in %d days after: %d ; same people, avg of prior four %d-day periods: %.1f %s | not texted (%d): after %d, before %.1f | replies %d, stops %d"%(D,len(R),W,after,W,bef,befs,len(N),n_after,n_bef,rep[D],stops[D]))
                T[(typ,"R")]+=len(R); T[(typ,"a")]+=after; T[(typ,"b")]+=bef; T[(typ,"N")]+=len(N); T[(typ,"na")]+=n_after; T[(typ,"nb")]+=n_bef
    print("\nALL STORES, Aug + Sep sends, %d-day window"%W)
    for typ in ("gold_buy","buy","loan","purchase"):
        print("  %-9s texted (%d customer-sends): after %d vs before-avg %.1f  (x%.2f) | not texted (%d): after %d vs before %.1f (x%.2f)"%(typ,T[(typ,"R")],T[(typ,"a")],T[(typ,"b")],T[(typ,"a")]/max(.01,T[(typ,"b")]),T[(typ,"N")],T[(typ,"na")],T[(typ,"nb")],T[(typ,"na")]/max(.01,T[(typ,"nb")])))
