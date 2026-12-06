"""Study 2: gold jewelry hold period (9 / 12 / 18 months) at retail vs scrap. Read-only on the warehouse.
Scrap payout = PAYOUT x spot x fine gold content (dwt x 0.05 ozt x purity), same basis as the 2026-11-23 scrap study."""
import sqlite3,os,re,sys,json,collections,datetime as dt
DB=sys.argv[1]; SPOT=float(sys.argv[2]) if len(sys.argv)>2 else 3619.95; PAYOUT=0.83
D0='2026-01-01'; D1='2026-11-27'; ANN=365/((dt.date.fromisoformat(D1)-dt.date.fromisoformat(D0)).days+1)
db=sqlite3.connect(DB); db.row_factory=sqlite3.Row
rows=db.execute("""SELECT i.* FROM item_master i JOIN (SELECT store,item_no,MAX(win_end) w FROM item_master GROUP BY store,item_no) m ON m.store=i.store AND m.item_no=i.item_no AND m.w=i.win_end""").fetchall()
ex=re.compile(r'coin|bullion|watch|scrap',re.I)
def melt(r):
    try: w=float((r['metal_weight'] or '').lower().replace('dwt','')); p=float(r['metal_purity'] or 0)
    except ValueError: return None
    if w<=0 or p<=0 or w>200: return None
    return w*0.05*p*SPOT*PAYOUT
def isgold(r): return (r['metal_type'] or '').startswith('Gold') and not ex.search(r['category'] or '')
def days(a,b): return (dt.date.fromisoformat(b[:10])-dt.date.fromisoformat(a[:10])).days
def band(d): return '0-9 mo' if d<=273 else '9-12 mo' if d<=365 else '12-18 mo' if d<=548 else '18+ mo'
B=['0-9 mo','9-12 mo','12-18 mo','18+ mo']
im={(r['store'],r['item_no']):r for r in rows}
tk={}
for o in db.execute("SELECT store,ticket_no,date_made,closing_date FROM loan_outcomes"):
    k=(o['store'],o['ticket_no']); c=tk.get(k)
    if c is None or (o['closing_date'] and not c[1]): tk[k]=(o['date_made'],o['closing_date'])
def start_of(r):
    if r['date_to_inventory']: return r['date_to_inventory']
    t=r['last_ticket_no'] or ''; t=t[:-3] if len(t)>3 and t[-3]=='-' and t[-2:].isdigit() else t
    v=tk.get((r['store'],t))
    if not v: return None
    return (v[0] if r['source']=='BUY' else v[1]) or None
JW=re.compile(r'gold|diamond|ring|chain|bracelet|necklace|earring|pendant|jewel|charm',re.I); RATIO=1.89
sold=collections.defaultdict(lambda:collections.defaultdict(float)); ref=collections.defaultdict(lambda:collections.defaultdict(float)); skip=collections.Counter()
for r in rows:
    if not isgold(r) or r['status'] not in('SOLD','REFINED') or not (D0<=(r['status_date'] or '')<=D1): continue
    m=melt(r)
    st0=start_of(r)
    if not st0 or st0>r['status_date']: skip[r['status']+' no start date']+=1; continue
    if m is None or r['cost'] is None: skip[r['status']+' no weight/cost']+=1; continue
    b=band(days(st0,r['status_date']))
    if r['status']=='SOLD':
        p=r['last_sold_price']
        if not p or p<=0: skip['SOLD no price']+=1; continue
        for k in (('ALL',b),(r['store'],b)):
            s=sold[k]; s['n']+=1; s['cost']+=r['cost']; s['price']+=p; s['melt']+=m; s['below_melt']+=p<m; s['below_12']+=p<1.2*m
    else:
        for k in (('ALL',b),(r['store'],b)):
            s=ref[k]; s['n']+=1; s['cost']+=r['cost']; s['melt']+=m
stock=collections.defaultdict(lambda:collections.defaultdict(float))
for s in db.execute("select * from inventory_snapshot where snap_date=(select max(snap_date) from inventory_snapshot)"):
    r=im.get((s['store'],s['item_no'])); cat=s['category'] or ''
    if r is not None:
        if not isgold(r): continue
        m=melt(r); est=0
        if m is None: m=(s['cost'] or 0)*RATIO; est=1
        st=min(x for x in (r['date_to_inventory'],s['since_date']) if x)
    else:
        if not JW.search(cat) or re.search('silver',cat,re.I) or ex.search(cat): continue
        m=(s['cost'] or 0)*RATIO; est=1; st=s['since_date']
    b=band(days(st,s['snap_date']))
    for k in (('ALL',b),(s['store'],b)):
        t=stock[k]; t['n']+=1; t['est_n']+=est; t['est_cost']+=(s['cost'] or 0)*est; t['cost']+=s['cost'] or 0; t['melt']+=m; t['tag']+=s['price'] or 0
out=dict(spot=SPOT,payout=PAYOUT,ann=ANN,skip=dict(skip),sold={f'{k[0]}|{k[1]}':dict(v) for k,v in sold.items()},refined={f'{k[0]}|{k[1]}':dict(v) for k,v in ref.items()},stock={f'{k[0]}|{k[1]}':dict(v) for k,v in stock.items()})
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'study2_jewelry_hold.json'),'w'),indent=1)
print('skip',dict(skip))
for st in ['ALL','CUL','HAR','LEX','ROA','WAY']:
    print('==',st)
    for b in B:
        s=sold[(st,b)]; t=stock[(st,b)]; f=ref[(st,b)]
        if not s['n'] and not t['n']: continue
        gp_over=(s['price']-s['melt'])*ANN
        print(f"{b:9} SOLD n={int(s['n'])} cost={s['cost']:.0f} price={s['price']:.0f} melt={s['melt']:.0f} x_cost={s['price']/max(s['cost'],1):.2f} x_melt={s['price']/max(s['melt'],1):.2f} <melt={int(s['below_melt'])} <1.2={int(s['below_12'])} | SHELF n={int(t['n'])} cost={t['cost']:.0f} melt={t['melt']:.0f} tag={t['tag']:.0f} | REFINED n={int(f['n'])} cost={f['cost']:.0f} melt={f['melt']:.0f} | annual over-scrap={gp_over:.0f} return_on_melt={gp_over/max(t['melt'],1)*100:.0f}% annual_units_sold/shelf={s['n']*ANN/max(t['n'],1):.2f}")
print('unweighed shelf cost',stock[('ALL','unweighed')]['cost'])
