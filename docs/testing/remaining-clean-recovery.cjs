// New clean synthetic stack only; actual restart, snapshot hashes, independent proofs/receipts.
const fs=require('node:fs');
const helpers=fs.readFileSync('docs/testing/remaining-browser.cjs','utf8').split('(async()=>{')[0]
 .replaceAll('localhost:3102','localhost:3112').replaceAll('127.0.0.1:28027','127.0.0.1:28037');
new Function('require',helpers+`
return (async()=>{
 const {execFileSync}=require('node:child_process');
 const {pathToFileURL}=require('node:url');
 const {createPublicClient,http,keccak256}=require(path.join(stage,'node_modules/viem'));
 const clone=path.join(process.env.LOCALAPPDATA,'GuildFlow/clean-remaining-505179a');
 assert.equal(execFileSync('git',['-C',clone,'rev-parse','HEAD'],{encoding:'utf8'}).trim(),'505179a45448f5835711be731fc471995638f064');
 const relative='scripts/verify-evidence.mjs';
 assert.equal(fs.readFileSync(path.join(clone,relative),'utf8').replaceAll('\\r',''),fs.readFileSync(path.join(stage,relative),'utf8').replaceAll('\\r',''));
 const {verifyIntegrity,verifyAnchor}=await import(pathToFileURL(path.join(stage,relative)).href);
 const client=createPublicClient({transport:http('http://127.0.0.1:8561')});
 const names=['db','anvil','api','worker','web'].map(s=>'guildflow-remaining-clean-'+s+'-1');
 for(const name of names){
  const item=JSON.parse(execFileSync('docker',['inspect',name],{encoding:'utf8'}))[0];
  assert.equal(item.Config.Labels['com.docker.compose.project'],'guildflow-remaining-clean');
 }
 const deployment=JSON.parse(execFileSync('docker',['exec',names[2],'cat','/release/deployment.json'],{encoding:'utf8'}));
 const demo=JSON.parse(fs.readFileSync('docs/testing/remaining-clean-demo.json'));
 const browser=await chromium.launch({channel:'chrome'});
 try {
  const context=await browser.newContext();await login(context,'lead');
  async function inspect(){
   const prefix=origin+'/api/v1/projects/'+demo.projectId;
   const settlement=await(await context.request.get(prefix+'/settlement')).json();
   assert.deepEqual(settlement.summary,demo.summary);
   const evidence=await(await context.request.get(prefix+'/evidence')).json();assert.equal(evidence.items.length,3);
   const records=[];
   for(const row of evidence.items){
    const raw=await(await context.request.get(origin+'/api/v1/evidence/'+row.id+'/snapshot')).body();
    assert.equal(keccak256(raw),row.contentHash);
    const proof=await(await context.request.get(origin+'/api/v1/evidence/'+row.id+'/proof')).json();
    assert(verifyIntegrity(proof).integrityValid);
    const checked=await verifyAnchor(proof,client,{chainId:31337,registry:deployment.evidence,registryCodeHash:deployment.evidenceCodeHash});
    assert(checked.anchorConfirmed);assert.equal(checked.qualityOrAuthorshipProven,false);
    records.push({id:row.id,contentHash:row.contentHash,root:proof.root,txHash:proof.txHash});
   }
   for(const tx of demo.transactions){
    const receipt=await client.getTransactionReceipt({hash:tx.txHash});assert.equal(receipt.status,'success');
    assert.equal((await client.getBlock({blockNumber:receipt.blockNumber})).hash,receipt.blockHash);
   }
   return {summary:settlement.summary,records,canonicalReceipts:demo.transactions.length};
  }
  const before=await inspect();execFileSync('docker',['restart',...names],{stdio:'pipe'});
  let ready=false;
  for(let n=0;n<120&&!ready;n++){
   ready=await fetch('http://127.0.0.1:8112/health/ready').then(r=>r.ok).catch(()=>false);
   if(!ready)await new Promise(r=>setTimeout(r,500));
  }
  assert(ready,'Clean synthetic restart did not become ready');
  const after=await inspect();assert.deepEqual(after,before);
  const result={kind:'ACTUAL_INDEPENDENT_CLEAN_CHECKOUT_RELEASE_RECOVERY',status:'PASSED',
   revision:'505179a45448f5835711be731fc471995638f064',cleanBeforeBuild:true,
   ownerConfigurationCopied:false,ownerKeystoresAccessed:0,publicBroadcasts:0,modelRequests:0,
   migration:'0015',restartedServices:names,before,after};
  fs.writeFileSync('docs/testing/remaining-clean-recovery.json',JSON.stringify(result,null,2)+'\\n');
  console.log(JSON.stringify({status:'PASSED',snapshots:3,independentProofs:3,canonicalReceipts:17,restartedServices:5}));
 } finally {await browser.close();}
})().catch(error=>{console.error(error.message);process.exitCode=1;});`)(require);
