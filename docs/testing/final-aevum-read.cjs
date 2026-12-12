// Public RPC reads only. Never imports wallet clients, signing keys or broadcast helpers.
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const stage=path.join(process.env.LOCALAPPDATA,'Temp/GuildFlow-phase4-20261209/node');
const {createPublicClient,http,keccak256,parseAbi}=require(path.join(stage,'node_modules/viem'));
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const output=process.argv.find(value=>value.startsWith('--output='))?.slice(9)||'final-aevum-read.json';
assert.match(output,/^(?:final|remaining)-[a-z0-9-]+\.json$/,'Expected safe report basename');
(async()=>{
  const client=createPublicClient({transport:http('https://rpc-test.qday.info',{retryCount:0,timeout:20000})});
  assert.equal(await client.getChainId(),44005);
  const original=read('docs/testing/aevum-live.json'), anchor=read('docs/testing/github-aevum-anchor.json');
  const receipts=[];
  for(const [action,row] of Object.entries({...original.transactions,...anchor.transactions})) {
    const [receipt,tx]=await Promise.all([client.getTransactionReceipt({hash:row.txHash}),client.getTransaction({hash:row.txHash})]);
    const block=await client.getBlock({blockNumber:receipt.blockNumber});
    assert.equal(receipt.status,'success');assert.equal(block.hash,receipt.blockHash);assert.equal(receipt.blockHash,row.receipt.blockHash);
    const u=row.unsigned;
    assert.equal(tx.from.toLowerCase(),u.from);assert.equal((tx.to||'').toLowerCase(),u.to||'');
    assert.equal(tx.input,u.data);assert.equal(tx.nonce,u.nonce);assert.equal(tx.value,BigInt(u.value));
    receipts.push({action,txHash:row.txHash,blockNumber:String(receipt.blockNumber),blockHash:receipt.blockHash,
      feeUnits:String(receipt.gasUsed*receipt.effectiveGasPrice),explorer:'https://explorer-test.qday.info/tx/'+row.txHash});
  }
  assert.equal(receipts.length,26);
  const head=await client.getBlockNumber(), block=await client.getBlock({blockNumber:head-1n});
  const manifests={};
  for(const name of ['registry','evidence','escrow']) {
    const manifest=read(`deployments/aevum/${name}.json`);
    assert.equal(keccak256(await client.getCode({address:manifest.address,blockNumber:block.number})),manifest.codeHash);
    manifests[name]=manifest;
  }
  const readContract=(address,abi,functionName,args=[])=>client.readContract({address,abi,functionName,args,blockNumber:block.number});
  const escrowAbi=read('packages/blockchain/abi/MilestoneEscrow.json').abi;
  const evidenceAbi=read('packages/blockchain/abi/EvidenceRegistry.json').abi;
  assert.equal((await readContract(manifests.evidence.address,evidenceAbi,'agreementRegistry')).toLowerCase(),manifests.registry.address);
  for(const [name,address] of [['token',original.token],['agreementRegistry',manifests.registry.address],['evidenceRegistry',manifests.evidence.address]])
    assert.equal((await readContract(manifests.escrow.address,escrowAbi,name)).toLowerCase(),address);
  const accounting={};
  for(const field of ['totalFunded','totalOutstanding','totalPaid','totalRefunded'])
    accounting[field]=String(await readContract(manifests.escrow.address,escrowAbi,field));
  assert.deepEqual(accounting,{totalFunded:'2000000',totalOutstanding:'0',totalPaid:'1600000',totalRefunded:'400000'});
  const tokenAbi=parseAbi(['function balanceOf(address) view returns (uint256)','function allowance(address,address) view returns (uint256)']);
  const held=await readContract(original.token,tokenAbi,'balanceOf',[manifests.escrow.address]);
  const allowance=await readContract(original.token,tokenAbi,'allowance',[original.wallets.client,manifests.escrow.address]);
  assert.equal(held,0n);assert.equal(allowance,0n);
  const balances={};let native=0n,tokenTotal=0n;
  for(const [role,address] of Object.entries(original.wallets)) {
    const [gas,tokens]=await Promise.all([client.getBalance({address,blockNumber:block.number}),readContract(original.token,tokenAbi,'balanceOf',[address])]);
    native+=gas;tokenTotal+=tokens;balances[role]={address,nativeUnits:String(gas),tokenUnits:String(tokens)};
  }
  const fees=receipts.reduce((sum,r)=>sum+BigInt(r.feeUnits),0n);
  assert.equal(native+fees,10n**18n);assert.equal(tokenTotal,5000000n);
  assert.equal((await client.getBlock({blockNumber:block.number})).hash,block.hash);
  const report={kind:'FRESH_PUBLIC_AEVUM_READ_ONLY_RELEASE_VERIFICATION',checkedAt:new Date().toISOString(),status:'PASSED',chainId:44005,
    snapshotBlock:String(block.number),snapshotHash:block.hash,contracts:Object.fromEntries(Object.entries(manifests).map(([k,v])=>[k,{address:v.address,codeHash:v.codeHash,explorer:v.explorer}])),
    receipts,accounting,escrowTokenUnits:String(held),clientAllowanceUnits:String(allowance),balances,totalGasFeesUnits:String(fees),nativeConservation:true,tokenConservation:true,
    transactionsBroadcast:0,scope:'Fresh canonical receipts/code/bindings/accounting. Existing independent GitHub Merkle verification retained separately; no GitHub reauthentication.'};
  fs.writeFileSync('docs/testing/'+output,JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({status:report.status,receipts:receipts.length,block:report.snapshotBlock,accounting,transactionsBroadcast:0}));
})().catch(error=>{console.error('READ_ONLY_AEVUM_VERIFICATION_FAILED: '+error.name);process.exitCode=1;});
