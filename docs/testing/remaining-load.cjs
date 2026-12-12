// Bounded authenticated local service reads/uploads only; no provider/public RPC load.
const fs=require('node:fs');
const helpers=fs.readFileSync('docs/testing/remaining-browser.cjs','utf8').split('(async()=>{')[0]
 .replaceAll('localhost:3102','localhost:3112').replaceAll('127.0.0.1:28027','127.0.0.1:28037');
new Function('require',helpers+`
return (async()=>{
 const browser=await chromium.launch({channel:'chrome'});
 try {
  const context=await browser.newContext(),session=await login(context,'lead');
  const demo=JSON.parse(fs.readFileSync('docs/testing/remaining-clean-demo.json'));
  const prefix=origin+'/api/v1/projects/'+demo.projectId;
  const metrics={};
  for(const [name,route] of [['project',''],['matrix','/intelligence/evidence-matrix'],['settlement','/settlement']]){
   const samples=[];let next=0;
   await Promise.all(Array.from({length:4},async()=>{
    while(next++<20){
     const start=performance.now();const response=await context.request.get(prefix+route);
     assert.equal(response.status(),200);await response.body();samples.push(performance.now()-start);
    }
   }));
   samples.sort((a,b)=>a-b);assert.equal(samples.length,20);
   metrics[name]={requests:20,concurrency:4,p50Ms:samples[9],p95Ms:samples[18],maxMs:samples[19]};
  }
  const before=await(await context.request.get(prefix+'/settlement')).json();
  const tasks=await(await context.request.get(prefix+'/tasks')).json();
  const task=tasks.items.find(t=>t.assigneeId===session.user.id);assert(task);
  const headers={Origin:origin,'X-CSRF-Token':session.csrfToken,'Idempotency-Key':crypto.randomUUID()};
  const upload=await context.request.post(prefix+'/evidence/upload',{headers,multipart:{taskId:task.id,
   file:{name:'synthetic-limit.txt',mimeType:'text/plain',buffer:Buffer.alloc(65536,65)}}});
  assert.equal(upload.status(),201);const evidence=await upload.json();
  const duplicate=await context.request.post(prefix+'/evidence/upload',{headers,multipart:{taskId:task.id,
   file:{name:'synthetic-limit.txt',mimeType:'text/plain',buffer:Buffer.alloc(65536,65)}}});
  assert.equal(duplicate.status(),201);assert.equal((await duplicate.json()).id,evidence.id);
  const oversized=await context.request.post(prefix+'/evidence/upload',{headers:{...headers,'Idempotency-Key':crypto.randomUUID()},
   multipart:{taskId:task.id,file:{name:'too-large.txt',mimeType:'text/plain',buffer:Buffer.alloc(65537,65)}}});
  assert.equal(oversized.status(),413);
  const intelligence=await(await context.request.get(prefix+'/intelligence')).json();
  const queued=await context.request.post(prefix+'/intelligence/analyses',{headers:{...headers,'Idempotency-Key':crypto.randomUUID()},
   data:{issueId:demo.issueId,expectedSequence:intelligence.nextSequence,baseVersion:'1',shareAuthorizedText:true,maxProviderRequests:4}});
  assert.equal(queued.status(),503,'Disabled provider must refuse new analysis');
  const after=await(await context.request.get(prefix+'/settlement')).json();assert.deepEqual(after.summary,before.summary);
  const output={kind:'ACTUAL_BOUNDED_ISOLATED_AUTHENTICATED_LOAD',status:'PASSED',metrics,
   readRequests:60,maximumConcurrency:4,syntheticUploadsCreated:1,uploadBytesAccepted:65536,
   duplicateCreatesAdditionalRecord:false,uploadBytesRejected:65537,oversizeStatus:413,
   disabledAnalysisQueueStatus:503,providerCalls:0,publicRpcLoadRequests:0,financialMutations:0,
   summary:after.summary,limits:['Small local acceptance, not capacity/SLA or live-model throughput.','One inert synthetic upload appended after recorded three-proof restart drill.']};
  fs.writeFileSync('docs/testing/remaining-load.json',JSON.stringify(output,null,2)+'\\n');
  console.log(JSON.stringify(output));
 } finally {await browser.close();}
})().catch(error=>{console.error(error.message);process.exitCode=1;});`)(require);
