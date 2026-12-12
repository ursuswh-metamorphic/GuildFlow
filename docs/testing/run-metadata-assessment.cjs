// One explicitly approved metadata job through real APIs. No direct model/key/wallet access.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const {execFileSync}=require('node:child_process');
const origin='http://localhost:3001',projectId='7ef0a3c1-6cb9-4920-b920-f957b51b782f';
const base=`/api/v1/projects/${projectId}/intelligence`,out='docs/ai/runs/metadata-assessment.json';
const evidenceId='0x858a7ae2cf299d5173ce1e3f231c4245c84dcc0c516d4eed1fc5dca258e64f26';
const expectedHash='07044b3c75adcbff148661e9201c880fc9375964fdc4c7be075f9157c08b8981';
if(!process.argv.includes('--owner-approved-metadata')) {console.log('PREPARED_ONLY; requires the explicit one-request owner disclosure approval.');process.exit(0);}
const stage=path.join(process.env.LOCALAPPDATA,'Temp/GuildFlow-phase4-20261209/node');
const {request}=require(path.join(stage,'node_modules/playwright'));
let record;
function persist(){const fd=fs.openSync(out,'w');try{fs.writeFileSync(fd,JSON.stringify(record,null,2)+'\n');fs.fsyncSync(fd);}finally{fs.closeSync(fd);}}
(async()=>{
  if(fs.existsSync(out)) {record=JSON.parse(fs.readFileSync(out,'utf8'));assert(record.jobId,'Existing reservation requires read-only reconciliation; never enqueue twice');}
  else {
    record={kind:'ACTUAL_OWNER_APPROVED_METADATA_ASSESSMENT',applicationCommit:execFileSync('git',['-c','safe.directory=G:/GuildFlow','rev-parse','HEAD'],{encoding:'utf8'}).trim(),
      projectId,actor:'EXISTING_SYNTHETIC_TEAM_LEAD',ownerDelegatedDemoAction:true,independentParticipantApproval:false,
      status:'RESERVED',previewHash:expectedHash,evidenceId,idempotencyKey:crypto.randomUUID(),maximumProviderRequests:1,
      allowedEndpoint:'https://api.groq.com/openai/v1',allowedModel:'openai/gpt-oss-120b',paidBudgetUsd:0,
      rawSnapshotsShared:false,walletRequests:0,financialMutations:0,publicTransactions:0};
    const fd=fs.openSync(out,'wx');try{fs.writeFileSync(fd,JSON.stringify(record,null,2)+'\n');fs.fsyncSync(fd);}finally{fs.closeSync(fd);}
  }
  const client=await request.newContext({baseURL:origin,extraHTTPHeaders:{Origin:origin}});
  let csrf;
  const allowed=new Set(['/api/v1/auth/login-request','/api/v1/auth/login-verify',base+'/assessments/preview',base+'/assessments']);
  async function post(route,data,key){assert(allowed.has(route),'Operator route forbidden');return client.post(route,{data,headers:{...(csrf?{'X-CSRF-Token':csrf}:{}),...(key?{'Idempotency-Key':key}:{})}});}
  try {
    let ready=false;for(let n=0;n<20&&!ready;n++){try{ready=(await fetch('http://127.0.0.1:8001/health/ready')).ok;}catch{}if(!ready)await new Promise(r=>setTimeout(r,1000));}assert(ready,'API_NOT_READY');
    const email='aevum-contributor-1-lead-1cd15772413e@example.com';
    const inbox=async()=> (await(await fetch('http://127.0.0.1:28025/api/v1/messages')).json()).messages;
    const old=new Set((await inbox()).map(m=>m.ID));assert.equal((await post('/api/v1/auth/login-request',{email})).status(),202);
    let token;for(let n=0;n<20&&!token;n++){
      const row=(await inbox()).find(m=>!old.has(m.ID)&&m.Subject==='GuildFlow sign-in code'&&m.To.some(t=>t.Address===email));
      if(row){const mail=await(await fetch('http://127.0.0.1:28025/api/v1/message/'+row.ID)).json();token=mail.Text.replaceAll('\r\n','\n').match(/\n\n([A-Za-z0-9_-]{43})\n\n/)?.[1];}
      if(!token)await new Promise(r=>setTimeout(r,1000));
    }assert(token,'LOCAL_SMTP_AUTH_UNAVAILABLE');
    const verified=await post('/api/v1/auth/login-verify',{token});assert.equal(verified.status(),200);const session=await verified.json();csrf=session.csrfToken;
    if(!record.jobId){
      const matrixResponse=await client.get(base+'/evidence-matrix');assert.equal(matrixResponse.status(),200);
      const row=(await matrixResponse.json()).rows.find(r=>r.evidence.some(e=>e.id===evidenceId));assert(row,'EXACT_REVIEWED_OBLIGATION_MISSING');
      const selection={obligationId:row.obligationId,evidenceIds:[evidenceId]};
      const pr=await post(base+'/assessments/preview',selection);assert.equal(pr.status(),200);const preview=await pr.json();
      assert.equal(preview.previewHash,expectedHash);assert.equal(preview.providerEndpoint,record.allowedEndpoint);assert.equal(preview.model,record.allowedModel);
      assert.equal(preview.privateBytesShared,false);assert.equal(preview.metadata.length,1);assert.equal(preview.metadata[0].summary,'Synthetic testnet integration evidence.');
      assert.equal(preview.acceptanceCriterion,'Two accepted shares; one partial dispute.');
      record.selection=selection;record.status='ENQUEUE_ATTEMPTED';persist();
      // Exactly one POST. A lost response requires reconciliation, never a new key/job.
      const queued=await post(base+'/assessments',{...selection,previewHash:expectedHash,shareReviewedMetadata:true},record.idempotencyKey);
      assert.equal(queued.status(),202);const job=await queued.json();record.jobId=job.id;record.status=job.status;persist();
    }
    for(let n=0;n<100;n++){
      const response=await client.get(base+'/assessments');assert.equal(response.status(),200);const job=(await response.json()).find(j=>j.id===record.jobId);assert(job,'EXACT_JOB_NOT_VISIBLE');
      if(!['QUEUED','RUNNING'].includes(job.status)){
        assert((job.trace.requests||0)<=1,'PROVIDER_BOUND_EXCEEDED');record.status=job.status;record.job=job;persist();
        console.log(JSON.stringify({jobId:job.id,status:job.status,requests:job.trace.requests,inputTokens:job.trace.inputTokens,outputTokens:job.trace.outputTokens,errorCode:job.errorCode}));return;
      }
      await new Promise(r=>setTimeout(r,2000));
    }record.status='PENDING_READBACK';persist();throw Error('READBACK_PENDING_NO_RETRY');
  } finally {await client.dispose();}
})().catch(()=>{if(record){record.operatorStoppedSafely=true;persist();}console.error('METADATA_OPERATOR_STOPPED; details suppressed, existing reservation retained; never retry the provider.');process.exitCode=1;});
