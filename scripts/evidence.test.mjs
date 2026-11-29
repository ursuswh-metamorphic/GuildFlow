import {test} from 'node:test';
import assert from 'node:assert/strict';
import canonicalize from 'canonicalize';
import {StandardMerkleTree} from '@openzeppelin/merkle-tree';
import {encodeAbiParameters,encodeEventTopics,encodeFunctionData,keccak256,stringToHex} from 'viem';
import fs from 'node:fs';
import {verifyAnchor,verifyIntegrity} from './verify-evidence.mjs';
const registry='0x'+'44'.repeat(20);const contributor='0x'+'33'.repeat(20);const blockHash='0x'+'ab'.repeat(32);const txHash='0x'+'cd'.repeat(32);
const abi=JSON.parse(fs.readFileSync('packages/blockchain/abi/EvidenceRegistry.json','utf8')).abi;
function fixture(){
  const records=[1,2,3].map(i=>({schemaVersion:'1',evidenceId:'0x'+String(i).padStart(64,'0'),projectId:'0x'+'11'.repeat(32),
    milestoneId:'0x'+'22'.repeat(32),taskId:'11111111-2222-4333-8444-555555555555',contributor,
    sourceType:'UPLOAD',sourceId:'upload:synthetic-'+i,sourceRevision:'1',sourceActorId:null,observedAt:'1796000000',
    verificationLevel:'RECORDED',contentHash:keccak256(stringToHex('Synthetic café '+i)),supersedes:null,summary:'Synthetic UTF-8 café '+i}));
  const digests=records.map(r=>keccak256(stringToHex(canonicalize(r))));const tree=StandardMerkleTree.of(digests.map(h=>[h]),['bytes32']);
  const bundle={chainId:31337,registry,registryCodeHash:keccak256('0x6000'),projectId:records[0].projectId,
    milestoneId:records[0].milestoneId,contributor,root:tree.root,txHash,blockHash,blockNumber:10,
    records:records.map((r,i)=>({record:r,canonicalRecord:canonicalize(r),recordHash:digests[i],contentHash:r.contentHash,
      leaf:keccak256(keccak256(digests[i])),proof:tree.getProof(i)}))};
  const log={address:registry,topics:encodeEventTopics({abi,eventName:'EvidenceAnchored',args:{projectId:bundle.projectId,milestoneId:bundle.milestoneId,contributor}}),
    data:encodeAbiParameters([{type:'bytes32'},{type:'address'}],[bundle.root,contributor])};
  const receipt={status:'success',to:registry,transactionHash:txHash,blockNumber:10n,blockHash,logs:[log]};
  const tx={to:registry,from:contributor,value:0n,input:encodeFunctionData({abi,functionName:'anchor',args:[bundle.projectId,bundle.milestoneId,contributor,bundle.root]})};
  // Explicit offline RPC fixture. It is not an actual blockchain observation.
  const client={getChainId:async()=>31337,getTransactionReceipt:async()=>receipt,getTransaction:async()=>tx,
    getBlock:async()=>({hash:blockHash}),getBlockNumber:async()=>11n,getCode:async()=>'0x6000',readContract:async()=>true};
  return {bundle,client,receipt,tx,log,trust:{registry,registryCodeHash:bundle.registryCodeHash,chainId:31337}};
}
test('independent verifier accepts odd Merkle tree and confirmed scoped fixture only',async()=>{
  const f=fixture();assert.equal(verifyIntegrity(f.bundle).integrityValid,true);
  const result=await verifyAnchor(f.bundle,f.client,f.trust);assert.equal(result.anchorConfirmed,true);assert.equal(result.qualityOrAuthorshipProven,false);
});
for(const [name,mutate]of [
  ['changed canonical byte',f=>f.bundle.records[0].canonicalRecord+=' '],
  ['changed record',f=>f.bundle.records[0].record.summary='Tampered'],
  ['wrong milestone',f=>f.bundle.records[0].record.milestoneId='0x'+'99'.repeat(32)],
  ['wrong contributor',f=>f.bundle.records[0].record.contributor=registry],
  ['wrong sibling',f=>f.bundle.records[0].proof[0]='0x'+'99'.repeat(32)],
  ['accepted as provenance',f=>f.bundle.records[0].record.verificationLevel='ACCEPTED'],
  ['numeric time',f=>f.bundle.records[0].record.observedAt=1796000000],
  ['duplicate record',f=>f.bundle.records[1]=f.bundle.records[0]],
  ['untrusted registry',f=>f.trust.registry=contributor],
  ['wrong chain',f=>f.client.getChainId=async()=>44005],
  ['wrong code',f=>f.client.getCode=async()=>'0x6001'],
  ['reverted receipt',f=>f.receipt.status='reverted'],
  ['reorg',f=>f.client.getBlock=async()=>({hash:txHash})],
  ['insufficient confirmations',f=>f.client.getBlockNumber=async()=>10n],
  ['wrong event scope',f=>f.log.topics[2]='0x'+'99'.repeat(32)],
  ['wrong event root',f=>f.log.data='0x'+'00'.repeat(64)],
  ['wrong source contract',f=>f.log.address=contributor],
  ['wrong calldata',f=>f.tx.input='0xdeadbeef'],
  ['unanchored state',f=>f.client.readContract=async()=>false],
])test(`independent verifier rejects ${name}`,async()=>{
  const f=fixture();mutate(f);await assert.rejects(async()=>verifyAnchor(f.bundle,f.client,f.trust));
});
