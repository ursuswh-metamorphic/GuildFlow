"""Fetch exact pinned PUBLIC inputs with Git blob integrity checks.
Needs access to raw.githubusercontent.com. No API credentials or paid service.
The original source data are intentionally not redistributed in this bundle.
Run from any cwd. Review upstream licenses before reuse/redistribution.
"""
from pathlib import Path
from urllib.request import urlopen
import json, hashlib
ROOT=Path(__file__).parent
SGD='google-research-datasets/dstc8-schema-guided-dialogue/e852981ae34990f4358979625854259302feaa78'
CARB='dair-iitd/openie6/1abe90eb417e60c3a91d591902c84c0a46769710'
REF='jlab-nlp/RefPyDST/c9b7bdac3e66677ab0db37f0d4eae60870f3d363'
def get(path,sha):
    with urlopen('https://raw.githubusercontent.com/'+path, timeout=60) as f: b=f.read()
    actual=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
    if actual!=sha: raise ValueError(f'Blob hash mismatch: {path}: {actual}')
    return b
def chunks(rows,prefix,size):
    for p in ROOT.glob(prefix+'*.json'): p.unlink()
    for i in range(0,len(rows),size):
        (ROOT/f'{prefix}{i//size}.json').write_text(json.dumps(rows[i:i+size],ensure_ascii=False))
def sgd_project(d):
    return {'id':d['dialogue_id'],'services':d['services'],
      'turns':[{'speaker':t['speaker'],'utterance':t['utterance'],
        'frames':[{'service':f['service'],'actions':[{'act':a['act'],'slot':a['slot'],'values':a.get('canonical_values',a.get('values',[]))} for a in f['actions']],
          **({'gold':f['state']['slot_values']} if t['speaker']=='USER' else {})} for f in t['frames']]} for t in d['turns']]}
def carb_project(text):
    grouped={}
    for line in text.split('\n'):
        row=line.split('\t')
        if len(row)>=3: grouped.setdefault(row[0],{})[row[1]]=None
    return [{'sentence':s,'rels':list(r)} for s,r in grouped.items()]
def main():
    data=[]
    for shard,sha in [('010','708b790c91794943848be76b371f81610411078f'),('011','fe1ccf379c6a63b86038dc786ca0732b6f7a797e')]:
        data.extend(json.loads(get(f'{SGD}/test/dialogues_{shard}.json',sha)))
    chunks([sgd_project(d) for d in data],'sgd_part_',10)
    for split,sha in [('dev','f71b3d1f44a2241cdd04d782e35f556c9484820f'),('test','04ee790c2cbc763c01bc5b6060279b776de07e7e')]:
        chunks(carb_project(get(f'{CARB}/carb/data/gold/{split}.tsv',sha).decode('utf-8')),'carb_'+split+'_',100)
    (ROOT/'refpydst_dialogue_state.py').write_bytes(get(f'{REF}/src/refpydst/utils/dialogue_state.py','fcd9a81e238fe9eedcb859154a87df8a18193f74'))
if __name__=='__main__': main()
