import {test} from 'node:test';
import assert from 'node:assert/strict';
import {prepare,preflight,record,verifyNetwork} from './aevum-deployment.mjs';
import {getContractAddress} from 'viem';
const account='0x0000000000000000000000000000000000000011';
const compiled={creationCode:'0x60006000f3',abi:[]};const hash='0x'+'ab'.repeat(32);
function stub(){return {getChainId:async()=>44005,getCode:async()=> '0x6000',
  readContract:async()=>6,getBlock:async()=>({number:20n,hash,gasLimit:30000000n}),
  call:async()=>({data:'0x6000'}),getTransactionCount:async()=>0,
  estimateGas:async()=>100000n,getGasPrice:async()=>1000n,getBalance:async()=>1000000000n};}
test('deployment preflight rejects wrong chain and token metadata',async()=>{
  const client=stub();client.getChainId=async()=>31337;
  await assert.rejects(verifyNetwork(client),/CHAIN_MISMATCH/);
  client.getChainId=async()=>44005;client.readContract=async()=>18;
  await assert.rejects(verifyNetwork(client),/DECIMALS_MISMATCH/);
});
test('constructor simulation must return runtime code',async()=>{
  const client=stub();client.call=async()=>({data:'0x'});
  await assert.rejects(preflight(client,compiled),/SIMULATION_FAILED/);
});
test('unsigned preparation binds source, nonce, fees and testnet without signing',async()=>{
  const client=stub();client.getCode=async({address})=>address.toLowerCase()===account?'0x':'0x6000';
  await assert.rejects(prepare(client,compiled,account,'dirty'),/SOURCE_REVISION/);
  const result=await prepare(client,compiled,account,'a'.repeat(40));
  assert.equal(result.unsignedTransaction.chainId,'0xabe5');assert.equal(result.unsignedTransaction.value,'0x0');
  assert.equal(result.expectedRegistry,getContractAddress({from:account,nonce:0n}));
  assert.equal(result.readyForBroadcast,true);assert.deepEqual(result.transactions,[]);
  client.getBalance=async()=>0n;
  assert.equal((await prepare(client,compiled,account,'a'.repeat(40))).readyForBroadcast,false);
});
test('pending nonces and mismatched deployment receipts are rejected',async()=>{
  const client=stub();client.getCode=async({address})=>address.toLowerCase()===account?'0x':'0x6000';
  client.getTransactionCount=async({blockTag})=>blockTag==='pending'?1:0;
  await assert.rejects(prepare(client,compiled,account,'a'.repeat(40)),/PENDING_DEPLOYER/);
  await assert.rejects(record(client,compiled,{kind:'WRONG'},hash),/ARTIFACT_MISMATCH/);
});

async function deploymentFixture(){
  // Deliberate RPC fixture: no network call or real deployment is represented here.
  const client=stub();
  client.getCode=async({address})=>address.toLowerCase()===account?'0x':'0x6000';
  const prepared=await prepare(client,compiled,account,'a'.repeat(40));
  const registry=prepared.expectedRegistry;
  client.getTransactionReceipt=async()=>({status:'success',to:null,contractAddress:registry,
    transactionHash:hash,blockNumber:20n,blockHash:hash});
  client.getTransaction=async()=>({to:null,hash,from:account,input:compiled.creationCode,nonce:0,value:0n});
  client.getBlockNumber=async()=>21n;
  client.readContract=async({functionName})=>functionName==='decimals'?6:
    ['0x0f','GuildFlow Agreement','1',44005n,registry,'0x'+'00'.repeat(32),[]];
  return {client,prepared,registry};
}
test('receipt recording binds confirmed creation, domain, source and bytecode',async()=>{
  const {client,prepared,registry}=await deploymentFixture();
  const report=await record(client,compiled,prepared,hash);
  assert.equal(report.kind,'CONFIRMED_AEVUM_AGREEMENT_REGISTRY');
  assert.equal(report.registry,registry.toLowerCase());assert.equal(report.sourceCommit,'a'.repeat(40));
});
for(const [name,mutate,expected]of [
  ['reverted',c=>{c.getTransactionReceipt=async()=>({status:'reverted'});},/RECEIPT_MISMATCH/],
  ['wrong sender',c=>{c.getTransaction=async()=>({to:null,hash,from:'0x'+'22'.repeat(20),input:compiled.creationCode,nonce:0,value:0n});},/RECEIPT_MISMATCH/],
  ['wrong creation code',c=>{c.getTransaction=async()=>({to:null,hash,from:account,input:'0x6001',nonce:0,value:0n});},/RECEIPT_MISMATCH/],
  ['wrong nonce',c=>{c.getTransaction=async()=>({to:null,hash,from:account,input:compiled.creationCode,nonce:1,value:0n});},/RECEIPT_MISMATCH/],
  ['wrong value',c=>{c.getTransaction=async()=>({to:null,hash,from:account,input:compiled.creationCode,nonce:0,value:1n});},/RECEIPT_MISMATCH/],
  ['insufficient depth',c=>{c.getBlockNumber=async()=>20n;},/NOT_CONFIRMED/],
  ['reorg',c=>{c.getBlock=async()=>({number:20n,hash:'0x'+'cd'.repeat(32)});},/NOT_CONFIRMED/],
  ['missing code',(c,p,r)=>{c.getCode=async({address})=>address===r?'0x':'0x6000';},/CODE_MISSING/],
  ['wrong domain',c=>{c.readContract=async({functionName})=>functionName==='decimals'?6:['0x0f','Wrong','1',44005n,account];},/DOMAIN_MISMATCH/],
  ['tampered prepared source',(c,p)=>{p.sourceCommit='uncommitted';},/ARTIFACT_MISMATCH/],
  ['tampered prepared address',(c,p)=>{p.expectedRegistry=account;},/PREPARED_ADDRESS_MISMATCH/],
])test(`receipt recording rejects ${name}`,async()=>{
  const {client,prepared,registry}=await deploymentFixture();mutate(client,prepared,registry);
  await assert.rejects(record(client,compiled,prepared,hash),expected);
});
