"""CaRB dev -> test diagnostic of explicit relation token identification.
Not a full OpenIE evaluation. Gold relation strings matched to exactly one contiguous
case-folded source span; ambiguous/non-verbatim relations are excluded from the projected labels.
"""
import json,collections
from pathlib import Path
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_fscore_support
ROOT=Path(__file__).parent
def data(split): return [r for p in sorted(ROOT.glob(f'carb_{split}_*.json')) for r in json.loads(p.read_text())]
dev=data('dev'); test=data('test')
devsent={r['sentence'] for r in dev}
test=[r for r in test if r['sentence'] not in devsent]
def project(r):
    words=r['sentence'].split(); low=[w.casefold() for w in words]
    target=set(); hit=0
    for rel in r['rels']:
        rt=rel.casefold().split()
        matches=[i for i in range(len(low)-len(rt)+1) if rt and low[i:i+len(rt)]==rt]
        if len(matches)==1:
            hit+=1; start=matches[0]; target.update(range(start,start+len(rt)))
    return words,[int(i in target) for i in range(len(words))],hit,len(r['rels'])
def feats(words,i):
    w=words[i]; lo=w.casefold()
    f={'word='+lo:1,'suffix='+lo[-3:]:1,'prefix='+lo[:3]:1,'caps':int(w[:1].isupper()),'numeric':int(w.isnumeric())}
    for d in (-2,-1,1,2):
        f[f'context{d}='+(words[i+d].casefold() if 0<=i+d<len(words) else '<boundary>')]=1
    return f
def prepare(rows):
    seq=[]; count=collections.Counter()
    for r in rows:
        words,y,h,tot=project(r)
        count.update({'sentences':1,'relations':tot,'unique_literal_relation_spans':h})
        if h: seq.append((words,y))
    count['included_sentences']=len(seq)
    return seq,count
tr,ctr=prepare(dev); te,cte=prepare(test)
counts=collections.defaultdict(collections.Counter)
for words,y in tr:
    for w,v in zip(words,y): counts[w.casefold()][v]+=1
vec=DictVectorizer(); X=vec.fit_transform([feats(w,i) for w,y in tr for i in range(len(w))]); Y=[v for _,y in tr for v in y]
clf=LogisticRegression(max_iter=500,random_state=42); clf.fit(X,Y)
def score(truth,pred):
    p,r,f,_=precision_recall_fscore_support(truth,pred,average='binary',zero_division=0);return {'precision':round(p,5),'recall':round(r,5),'f1':round(f,5)}
def evaluate(method,subset):
    truth=[]; preds=[]; exact=0
    for words,y in subset:
        if method=='word-majority': p=[int(counts[w.casefold()][1]>counts[w.casefold()][0]) for w in words]
        else:p=clf.predict(vec.transform([feats(words,i) for i in range(len(words))])).tolist()
        truth.extend(y);preds.extend(p);exact+=int(y==p)
    return {**score(truth,preds),'n_sentences':len(subset),'n_tokens':len(truth),'exact_sentence':round(exact/len(subset),5)}
coordinated=[(w,y) for w,y in te if set(x.casefold() for x in w)&{'and','or','but'}]
out={'dev':dict(ctr),'test':dict(cte),'overlapping_sentences_removed':len(data('test'))-len(test),
     'all':{m:evaluate(m,te) for m in ['word-majority','contextual-logistic']},
     'coordination_subset':{m:evaluate(m,coordinated) for m in ['word-majority','contextual-logistic']}}
(ROOT/'predicate_results.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
