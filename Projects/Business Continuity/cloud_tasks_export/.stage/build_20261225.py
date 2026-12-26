import json, re, os, sys, datetime, zoneinfo
base=os.path.expanduser('~/mnt/Projects')
ex=os.path.join(base,'Business Continuity/cloud_tasks_export')
prev=json.load(open(os.path.join(ex,'latest.json')))
pt={t['id']:t for t in prev['tasks']}
# confirm sort key reproduces yesterday
key=lambda t:(t['name'].lower(),t['id'])
assert [t['id'] for t in sorted(prev['tasks'],key=key)]==[t['id'] for t in prev['tasks']], 'sort key mismatch'
cur=json.load(open(os.path.join(ex,'.stage/run_20261225_enabled.json')))+json.load(open(os.path.join(ex,'.stage/run_20261225_disabled.json')))
assert len({t['id'] for t in cur})==len(cur)
order=['id','name','enabled','cron_expression','run_once_at','model','permission_mode','requires_mac','bound_device','persist_session','connectors','prompt','created_at','updated_at']
out=[];reused=0;fresh=[]
for t in cur:
    if 'prompt' not in t:
        p=pt.get(t['id'])
        if not p or p['updated_at']!=t['updated_at']:
            sys.exit('NO PROMPT for changed/new task '+t['id'])
        t['prompt']=p['prompt']; reused+=1
    else: fresh.append(t['id'])
    r={k:t[k] for k in order}
    m=re.search(r'fleet/task_prompts/([A-Za-z0-9._-]+\.md)',r['prompt'] or '')
    if m:
        rel='Valley Pawn OS/fleet/task_prompts/'+m.group(1)
        fp=os.path.join(base,rel)
        r['effective_prompt_file']=rel
        r['effective_prompt']=open(fp,encoding='utf-8').read() if os.path.exists(fp) else None
    out.append(r)
out.sort(key=key)
now=datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')).replace(microsecond=0).isoformat()
doc={'exported_at':now,'count':len(out),'tasks':out}
open(os.path.join(ex,'latest.json'),'w',encoding='utf-8').write(json.dumps(doc,indent=2,ensure_ascii=False))
def fence(p): return '~~~~' if '```' in p else '```'
secs=['# Claude Scheduled Tasks Export\n\nExported %s — %d tasks\n'%(now,len(out))]
for t in out:
    sch=t['cron_expression'] or ('once at '+t['run_once_at'] if t['run_once_at'] else '')
    p=t['prompt'] or ''; f=fence(p)
    secs.append('## %s\n\n- Schedule: `%s`\n- Enabled: %s\n\n%s\n%s\n%s\n'%(t['name'],sch,'yes' if t['enabled'] else 'no',f,p,f))
open(os.path.join(ex,'latest.md'),'w',encoding='utf-8').write('\n'.join(secs))
# diff vs yesterday
added=set(x['id'] for x in out)-set(pt); removed=set(pt)-set(x['id'] for x in out)
chg=[x['id'] for x in out if x['id'] in pt and {k:v for k,v in x.items()}!=pt[x['id']]]
print('count',len(out),'reused',reused,'fresh',fresh,'added',added,'removed',removed,'changed',chg)
print('ep',sum(1 for x in out if 'effective_prompt' in x),'ep_missing',[x['id'] for x in out if 'effective_prompt' in x and x['effective_prompt'] is None])
