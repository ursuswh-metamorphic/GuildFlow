import { readFileSync, writeFileSync } from "node:fs";
import assert from "node:assert/strict";
const dir="docs/design/redesign-v2.2/benchmarks/";
const get=k=>JSON.parse(readFileSync(dir+k+".json","utf8"));
const median=a=>{const s=[...a].sort((a,b)=>a-b);return (s[Math.floor(s.length/2)]+s[Math.floor((s.length-1)/2)])/2};
const summarize=rows=>({
 tasks:rows.length,medianActions:median(rows.map(r=>r.count)),
 actions:rows.reduce((a,r)=>a+r.count,0),medianPeak:median(rows.map(r=>r.peak)),
 medianMs:median(rows.map(r=>r.ms)),actionMs:median(rows.flatMap(r=>r.latency)),
 failures:rows.filter(r=>r.completed===false).length
});
const paired=get("paired-loads");
assert.equal(paired.length,56);
assert.equal(new Set(paired.map(p=>p.signature)).size,2);
const widths=[320,360,390,430,768,1024,1440];
const cellKeys=(rows,key)=>rows.map(r=>r.width+"/"+r[key]).sort();
const grid=values=>widths.flatMap(w=>values.map(v=>w+"/"+v)).sort();
let keys,readKeys;
const output={};
for(const phase of ["base","after"]){
 const loads=paired.filter(p=>p.port===(phase==="base"?3198:3197));
 assert.equal(new Set(loads.map(p=>p.signature)).size,1);
 assert.equal(new Set(loads.map(p=>p.round+"/"+p.width)).size,28);
 const reads=get(phase+"-workflow");
 assert.deepEqual(cellKeys(loads,"round"),grid([0,1,2,3]));
 const readIds=cellKeys(reads,"label");
 if(readKeys)assert.deepEqual(readIds,readKeys);
 readKeys=readIds;
 assert.deepEqual(readIds,grid([...new Set(reads.map(r=>r.label))]));
 const rows=[...get(phase+"-actions"),...get(phase==="base"?"base-fresh-stress-actions":"after-stress-actions")];
 const samples=[1,2,3].flatMap(i=>get(phase+"-"+i));
 const ids=rows.map(r=>r.width+"/"+r.goal).sort();
 assert.equal(new Set(ids).size,21);assert.equal(rows.length,21);assert.equal(reads.length,42);assert.equal(samples.length,21);
 assert.deepEqual(ids,grid(["Record and check decision","Clarify from source","Find changed deadline"]));
 assert(rows.every(r=>r.latency.length===r.count));
 assert(rows.filter(r=>r.goal==="Record and check decision").every(r=>r.count===7));
 for(const w of widths)assert.equal(samples.filter(r=>r.width===w).length,3);
 for(const s of samples)for(const k of ["lcp","cls","js","css","encoded","route","heap"])assert(Number.isFinite(s[k]));
 if(keys)assert.deepEqual(ids,keys);keys=ids;
 const calc=a=>Object.fromEntries(["lcp","cls","js","css","encoded","route","heap"].map(k=>[k,median(a.map(s=>s[k]))]));
 assert(rows.every(r=>r.completed));
 output[phase]={paired:Object.fromEntries(["lcp","cls","encoded","route","heap","interaction"].map(k=>{
   assert(loads.every(p=>Number.isFinite(p[k])));
   return [k,median(loads.map(p=>p[k]))];
 })),reads:reads.length,readMs:median(reads.map(r=>r.ms)),
   combinedMedian:median([...reads.map(r=>r.clicks),...rows.map(r=>r.count)]),
   readClicks:reads.reduce((a,r)=>a+r.clicks,0),focus:summarize(rows),
   byGoal:Object.fromEntries([...new Set(rows.map(r=>r.goal))].map(g=>[g,summarize(rows.filter(r=>r.goal===g))])),
   perf:calc(samples),byWidth:Object.fromEntries([...new Set(samples.map(s=>s.width))].map(w=>[w,calc(samples.filter(s=>s.width===w))]))};
 console.log(phase,output[phase].focus,output[phase].byGoal,output[phase].perf);
}
writeFileSync(dir+"summary.json",JSON.stringify(output,null,2)+"\n");
