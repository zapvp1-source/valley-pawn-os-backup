import csv,io,os,re,collections,sys
from datetime import date,datetime,timedelta
sys.argv=[sys.argv[0]]
from gold import *
B=P+"Loan Reminder Texts/bravo_sms_2026-11/"
T=collections.Counter()
for s in S:
    pm=phones(s); ev,_,_=events(s,pm)
    lines=open(B+"%s-SMS Messages.csv"%s,encoding="utf-8-sig").read().splitlines()
    i=[k for k,l in enumerate(lines) if l.startswith("NumMessages,")][0]
    for r in csv.DictReader(io.StringIO("\n".join(lines[i:]))):
        m=r["Message"]; k="birthday" if re.search("birthday",m,re.I) else "anniversary" if re.search("anniversary",m,re.I) else None
        if not k: continue
        d=datetime.strptime(r["SentTime"],"%m/%d/%Y %I:%M %p").date()
        if d>date(2026,11,11): continue
        p=p10(r["sendto"])
        e=ev.get(p,())
        T[(k,"n")]+=1; T[(k,"known")]+= p in set(pm.values())
        for typ in ("any","purchase"):
            f=lambda a,b: any(a<=x<=b and (typ=="any" or t==typ) for x,t,_ in e)
            T[(k,typ,"after")]+=f(d,d+timedelta(13))
            T[(k,typ,"before")]+=sum(f(d-timedelta(14*(j+1)),d-timedelta(14*j+1)) for j in range(4))/4
for k in ("birthday","anniversary"):
    print(k,"texts 11/1-11/11:",T[(k,"n")],"(in our phone lists:",T[(k,"known")],")")
    for typ in ("any","purchase"): print("   %s visit within 14 days: %d vs usual %.1f"%(typ,T[(k,typ,"after")],T[(k,typ,"before")]))
