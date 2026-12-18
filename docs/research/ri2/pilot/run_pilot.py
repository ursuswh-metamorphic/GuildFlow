"""Component replay only: no model inference. Input includes gold dialogue acts (not gold state).
Public SGD test shards 010 and 011. Exact canonical slot-set equality, not official SGD fuzzy scorer.
"""
import ast, copy, glob, json, collections, hashlib
from pathlib import Path
from typing import Dict
ROOT=Path(__file__).parent
p=ROOT/'refpydst_dialogue_state.py'
# Execute only the inspected, unchanged upstream pure function, avoiding unrelated imports.
tree=ast.parse(p.read_text())
node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='update_dialogue_state')
scope={'copy':copy,'MultiWOZDict':dict}
exec(compile(ast.Module(body=[node],type_ignores=[]),str(p),'exec'),scope)
update=scope['update_dialogue_state']

def norm(v): return tuple(sorted({str(x).strip().casefold() for x in v}))
def gold_of(frame): return {k:norm(v) for k,v in frame['gold'].items() if v}
def acts_of(frame):
    out={}
    for a in frame['actions']:
        if a['act'] in ('INFORM','SELECT') and a['slot'] and a['values']:
            k=a['slot']; out[k]=norm((*out.get(k,()),*a['values']))
    return out

def diff(prev,now):
    return {(k,op,v) for k,v in now.items() if prev.get(k)!=v for op in [('ADD' if k not in prev else 'UPDATE')]} | {(k,'DELETE',()) for k in prev if k not in now}

data=[d for path in sorted(ROOT.glob('sgd_part_*.json')) for d in json.loads(path.read_text())]
arms=('reset','union','refpydst_overwrite')
stat={a:collections.Counter() for a in arms}
by={a:collections.defaultdict(collections.Counter) for a in arms}
gold_ops=collections.Counter()
oracle=collections.Counter()
examples=[]
for d in data:
    preds={a:{} for a in arms}; previous_gold={}
    for ti,t in enumerate(d['turns']):
        if t['speaker']!='USER': continue
        for f in t['frames']:
            svc=f['service']; g=gold_of(f); oldg=previous_gold.get(svc,{})
            delta=acts_of(f); gd=diff(oldg,g)
            gold_ops.update(op for _,op,_ in gd)
            o={k:('[DELETE]' if op=='DELETE' else v) for k,op,v in gd}
            oracle['n']+=1; oracle['correct']+=update(oldg,o)==g
            for a in arms:
                prev=preds[a].get(svc,{})
                if a=='reset': pred=dict(delta)
                elif a=='union':
                    pred={**prev,**{k:norm((*prev.get(k,()),*v)) for k,v in delta.items()}}
                else: pred=update(prev,delta)
                preds[a][svc]=pred
                pd=diff(prev,pred)
                sg={(k,v) for k,v in g.items()}; sp={(k,v) for k,v in pred.items()}
                c=collections.Counter(n=1,jga=(pred==g),tp=len(sg&sp),fp=len(sp-sg),fn=len(sg-sp),
                    change_tp=len(gd&pd),change_fp=len(pd-gd),change_fn=len(gd-pd))
                if any(op=='UPDATE' for _,op,_ in gd):
                    c['update_frames']=1; c['update_jga']=int(pred==g)
                c['gold_update']=sum(op=='UPDATE' for _,op,_ in gd)
                c['hit_update']=sum(op=='UPDATE' for _,op,_ in gd&pd)
                stat[a].update(c); by[a][svc].update(c)
            if len(examples)<6 and gd and preds['refpydst_overwrite'][svc]!=g:
                examples.append(dict(id=d['id'],turn=ti,service=svc,gold_ops=sorted(gd),observed_delta=delta,missing_slots=sorted(set(g)-set(preds['refpydst_overwrite'][svc]))))
            previous_gold[svc]=g

def summarize(c):
    def ratio(a,b): return round(a/b,5) if b else None
    return dict(**c,JGA=ratio(c['jga'],c['n']),slot_set_f1=ratio(2*c['tp'],2*c['tp']+c['fp']+c['fn']),
      change_f1=ratio(2*c['change_tp'],2*c['change_tp']+c['change_fp']+c['change_fn']),
      update_frame_JGA=ratio(c['update_jga'],c['update_frames']),update_recall=ratio(c['hit_update'],c['gold_update']))
out={'dialogues':len(data),'user_turns':sum(t['speaker']=='USER' for d in data for t in d['turns']),
     'services':sorted({s for d in data for s in d['services']}),'gold_ops':dict(gold_ops),
     'oracle_delta_roundtrip':dict(oracle),'upstream_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
     'methods':{a:summarize(c) for a,c in stat.items()},
     'by_service':{a:{s:summarize(c) for s,c in m.items()} for a,m in by.items()},
     'error_examples':examples}
(ROOT/'results.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in out.items() if k not in ('by_service','error_examples')},indent=2))
