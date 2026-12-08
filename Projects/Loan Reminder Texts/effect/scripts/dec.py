import sys; sys.argv=[sys.argv[0]]
from gold import *
def extra(s):
    out=[]
    f=O+"2026-12-06_%s_buys-written.csv"%s
    for r in csv.DictReader(open(f,encoding="utf-8-sig",errors="replace")):
        try: d=datetime.strptime(r["Pull Date"].split()[0],"%m/%d/%Y").date()
        except Exception:
            try: d=datetime.strptime(r["Disposition Date"].split()[0],"%m/%d/%Y").date()
            except Exception: continue
        out.append((d,r["Category"],r["Customer"],r["Ticket Number"]))
    return out
D=date(2026,12,1); W=6
for s in S:
    pm=phones(s); ex=extra(s); ev,_,_=events(s,pm,ex); by,stops,rep=recips(s)
    if D in by: R=by[D]; lab="TEXTED Dec 1"
    else:
        R=by[max(d for d in by if d<date(2026,9,30))]; lab="NOT texted Dec 1 (Sept gold list)"
    for typ in ("gold_buy","buy"):
        a=rate(ev,R,D,D+timedelta(W-1),typ); befs=[rate(ev,R,D-timedelta(7*(k+1)),D-timedelta(7*(k+1))+timedelta(W-1),typ) for k in range(1,5)]
        print(s,lab,len(R),typ,"Dec 1-6:",a,"| same Tue-Sun in 4 earlier weeks (skipping Thanksgiving week):",befs, "| replies",rep.get(D),"stops",stops.get(D))
    print("   all gold/silver buys in store Dec 1-6 (any customer):",len({t for d,c,cu,t in ex if D<=d<=D+timedelta(5) and GOLD.search(c or "")}), "; dates in file:",min(d for d,_,_,_ in ex),max(d for d,_,_,_ in ex))
