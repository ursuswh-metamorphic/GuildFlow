import {test} from 'node:test';
import assert from 'node:assert/strict';
import {getContractAddress,keccak256} from 'viem';
import {artifact} from './aevum-deployment.mjs';
import {prepareComponent,recordComponent,runtimeMatches,verifyDependency} from './aevum-suite.mjs';
const from='0x'+'11'.repeat(20);const txHash='0x'+'aa'.repeat(32);const blockHash='0x'+'bb'.repeat(32);
function fixture(){
  // Explicit RPC fixture. No Aevum deployment is represented by these unit checks.
  const compiled=artifact();const address=getContractAddress({from,nonce:0n});const code=compiled.deployedBytecode.object;
  const manifest={kind:'CONFIRMED_AEVUM_COMPONENT',contract:'AgreementRegistry',chainId:44005,
    address,codeHash:keccak256(code),deploymentTx:txHash,blockHash,deploymentBlock:'10'};
  const client={getChainId:async()=>44005,getCode:async()=>code,getTransactionReceipt:async()=>({to:null,transactionHash:txHash,status:'success',contractAddress:address,blockHash,blockNumber:10n}),
    getTransaction:async()=>({to:null,hash:txHash,input:compiled.creationCode,value:0n}),
    getBlock:async()=>({hash:blockHash}),getBlockNumber:async()=>11n};
  return {client,manifest,compiled,code};
}
test('dependency verification checks exact pinned runtime outside immutable slots',async()=>{
  const f=fixture();assert.equal(runtimeMatches(f.compiled,f.code),true);
  const mutated='0x00'+f.code.slice(4);assert.equal(runtimeMatches(f.compiled,mutated),false);
  assert.equal(await verifyDependency(f.client,f.manifest,'AgreementRegistry'),f.manifest.address);
});
for(const [name,mutate]of [
  ['wrong chain',f=>f.manifest.chainId=31337],
  ['reverted receipt',f=>f.client.getTransactionReceipt=async()=>({status:'reverted'})],
  ['reorg',f=>f.client.getBlock=async()=>({hash:txHash})],
  ['missing confirmations',f=>f.client.getBlockNumber=async()=>10n],
  ['wrong code hash',f=>f.manifest.codeHash=blockHash],
  ['forged runtime',f=>{f.code='0x6000';f.manifest.codeHash=keccak256(f.code);f.client.getCode=async()=>f.code;}],
])test(`deployment dependencies reject ${name}`,async()=>{
  const f=fixture();mutate(f);await assert.rejects(verifyDependency(f.client,f.manifest,'AgreementRegistry'));
});
test('dependent preparation requires actual confirmed predecessor manifests',async()=>{
  await assert.rejects(prepareComponent({},'EvidenceRegistry',{deployer:from},'a'.repeat(40)),/CONFIRMED_REGISTRY_MANIFEST_REQUIRED/);
  await assert.rejects(prepareComponent({},'MilestoneEscrow',{deployer:from},'a'.repeat(40)),/CONFIRMED_REGISTRY_MANIFEST_REQUIRED/);
});
