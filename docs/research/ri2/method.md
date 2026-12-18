# RI-2 · Independent methodology audit

The reviewer read the supplied scripts, replay wrapper, dataset specification, tests, position-only baseline and DST probes. Measurements below use the **public pilot** scratch replay only. I did not read the new synthetic holdout or its answer-generation programs. A second agent’s audit is not a human label or an independent model replication.

## Reproduction checks and sensitivity

Both result objects matched every supplied field recursively. The SGD rerun contains one additional top-level field, `error_examples`. Preserve this discrepancy. Pin interpreter UTF-8 mode in the parent as well as the subprocess because parent-side runpy would otherwise reopen UTF-8 files using Windows defaults. Compare parsed fields, fail on metric drift, and keep all wildcard cleanup inside a fresh scratch copy.

- CaRB loses argument identity and multiplicity before evaluation. Across 2,120 unique sentence–relation strings in test, exactly 1,010 have a unique contiguous match, 16 have multiple matches, 1,094 have none under casefold + whitespace tokenization. There are zero normalized dev/test sentence duplicates. Of 634 test sentences, 48 disappear, **424 retain partial labels** and only 162 retain every relation string. Dev splits into 56 discarded, 398 partial, 187 complete. This label-dependent selection can remove difficult cases while incorrectly penalizing other tokens as negatives. Neither the sign nor the size of net bias is established. A presence test for and/or/but cannot evaluate coordinated argument attachment. Compare full-coverage versus mixed-label strata and audit missing propositions blind to predictions before drawing semantic conclusions.
- SGD uses three observed services with 30–556 scored user frames each. Unweighted service-mean JGA from reported per-service ratios is .26617 reset, .44202 union and .49331 overwrite. The ranking survives aggregation, the magnitude changes materially. On **559/1,044** frames the previous **gold** state for the service (initially empty) already equals current gold. This is a persistence diagnostic, never an available model baseline. Report changed-frame accuracy separately from inherited-state accuracy.
- The DST probe collapses 368 raw observations with multiple values to the first. The pilot retains **351** observations with multiple distinct values after normalization. These count different objects. Gold round-trip equality in either representation does not measure a free-running tracker. Test DELETE on synthetic lifetimes because these public frames do not exercise it. Probe literal sentinel strings separately from operations. Keep a rejection of another speaker's request distinct from deleting it.

## Cross-review and decision rule

1. The corpus tests verify consistency and group IDs, not independent meaning. Five recurrent programs allow shortcuts even if each surface family ID is unique. Security review found a punctuation shortcut on development. Hold out entire programs and vary question punctuation, unquoted reports and financial vocabulary in benign contexts in a fresh collection. Require a same-text different-speaker pair. Test conjunction as a mandatory bundle versus two separable duties. Never refit this test.
2. Expose only authorized speaker/text prefixes at inference. Hash predictions before joining labels. Keep synthetic exact tuple matching separate from blind one-to-one semantic adjudication. Report omissions and extra predictions separately, preserving multiplicity. A wrong condition can produce both errors. A full-turn envelope match cannot establish evidence support. Compare operational F1 with target-linked F1 because one early ID shift can cascade.
3. Choose two extractors on validation and two trackers on validation under a fixed common input stream. Cross the four once before interpreting test. Include gold events with gold targets as a reducer ceiling and, separately, gold events with targets masked as a reference diagnostic. Under matched extraction compare stance tracking, schema enforcement and speaker resolution separately. If a single arm bundles them, do not attribute a gain to one component. A handwritten rule is not schema-constrained LLM generation. Record unavailable protocol arms explicitly.
4. For paired differences, resample entire matched pairs with both variants and both predictions together. Also inspect leave-one-domain-out sensitivity. Four held-out domains cannot support precise population inference. Report success on **both** changed turns within each pair, breakdown by language, and critical-condition support. Correctness on the unchanged prefix dominates naive turn averages. No payment authority should be reachable even when a model hallucinates a valid-looking instruction.
5. Retain RI-1 historical scores only as context. Compare A0 and B0 on exactly the same fixtures and metric before claiming improvements. No production gate can pass without new blind labels and an authorized safety review.

## Read-only audit replay

Run from this directory with Python 3.12, replacing the scratch path with the output directory passed to verify.py. No network needed.

```python
import json, collections, pathlib, statistics
r=pathlib.Path('/path/to/scratch')
for n in ('results.json','predicate_results.json'):
    a,b=[json.loads(p.read_bytes()) for p in (pathlib.Path('pilot')/n,r/n)]
    print(n,b.keys()-a.keys(),all(a[k]==b[k] for k in a))
def rows(pattern):return [e for p in r.glob(pattern+'*.json') for e in json.loads(p.read_bytes())]
def words(s):return tuple(s.casefold().split())
train=set(words(e['sentence']) for e in rows('carb_dev'))
for split in ('dev','test'):
    c=collections.Counter()
    for e in rows('carb_'+split):
        s=words(e['sentence'])
        c['shared']+=s in train
        hits=0
        for rel in e['rels']:
            w=words(rel)
            h=sum(s[i:i+len(w)]==w for i in range(len(s)) if w)
            c['hits' if h==1 else 'ambig' if h else 'absent']+=1
            hits+=h==1
        c['none' if not hits else 'mixed' if hits<len(e['rels']) else 'full']+=1
    print(split,c)
for arm,services in json.loads((r/'results.json').read_bytes())['by_service'].items():
    print(arm,len(services),round(statistics.mean(s['JGA'] for s in services.values()),5),min(s['n'] for s in services.values()),max(s['n'] for s in services.values()))
c=collections.Counter()
for dialogue in rows('sgd_part_'):
    prev={}
    for t in dialogue['turns']:
        if t['speaker']!='USER':continue
        for f in t['frames']:
            g={k:{x.strip().casefold() for x in v} for k,v in f['gold'].items() if v}
            service=f['service']
            if prev.get(service,{})==g:c['oracle_carry']+=1
            c['frames']+=1
            c['multi']+=sum(len(v)>1 for v in g.values())
            prev[service]=g
print(c)
```
