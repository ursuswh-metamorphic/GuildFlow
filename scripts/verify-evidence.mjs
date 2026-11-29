// Independent verifier: no GuildFlow backend modules, authentication or signing.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import canonicalize from 'canonicalize';
import {StandardMerkleTree} from '@openzeppelin/merkle-tree';
import {createPublicClient,decodeEventLog,encodeFunctionData,http,keccak256,stringToHex} from 'viem';
const bytes32=/^0x[0-9a-f]{64}$/;const address=/^0x[0-9a-f]{40}$/;
const keys=['schemaVersion','evidenceId','projectId','milestoneId','taskId','contributor','sourceType','sourceId','sourceRevision','sourceActorId','observedAt','verificationLevel','contentHash','supersedes','summary'];
const assert=(condition,message)=>{if(!condition)throw Error(message);};
export function verifyIntegrity(bundle){
  assert(bytes32.test(bundle.root)&&BigInt(bundle.root)>0n&&bytes32.test(bundle.projectId)&&bytes32.test(bundle.milestoneId)&&address.test(bundle.contributor),'INVALID_SCOPE');
  assert(Array.isArray(bundle.records)&&bundle.records.length>=1&&bundle.records.length<=100,'INVALID_RECORD_COUNT');
  const ids=new Set();
  for(const item of bundle.records){
    const r=item.record;
    assert(r&&Object.values(r).every(v=>typeof v!=='string'||v.isWellFormed()),'INVALID_UNICODE');
    assert(r&&Object.keys(r).length===keys.length&&keys.every(k=>Object.hasOwn(r,k)),'INVALID_RECORD_SCHEMA');
    assert(r.schemaVersion==='1'&&bytes32.test(r.evidenceId)&&bytes32.test(r.contentHash),'INVALID_RECORD_SCHEMA');
    assert(r.projectId===bundle.projectId&&r.milestoneId===bundle.milestoneId&&r.contributor===bundle.contributor,'SCOPE_MISMATCH');
    assert(typeof r.taskId==='string'&&/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(r.taskId),'INVALID_TASK');
    assert(['GITHUB_PR','GITHUB_COMMIT','UPLOAD'].includes(r.sourceType)&&['RECORDED','SOURCE_VERIFIED'].includes(r.verificationLevel),'INVALID_PROVENANCE_CLAIM');
    assert(typeof r.sourceId==='string'&&r.sourceId.length>0&&r.sourceId.length<=256&&typeof r.sourceRevision==='string'&&r.sourceRevision.length>0&&r.sourceRevision.length<=256,'INVALID_SOURCE');
    assert(r.sourceActorId===null||typeof r.sourceActorId==='string','INVALID_ACTOR');
    assert(typeof r.observedAt==='string'&&/^(0|[1-9][0-9]{0,19})$/.test(r.observedAt)&&BigInt(r.observedAt)<2n**64n,'INVALID_TIME');
    assert((r.supersedes===null||bytes32.test(r.supersedes))&&typeof r.summary==='string'&&Array.from(r.summary).length<=2000,'INVALID_RECORD_SCHEMA');
    assert(!ids.has(r.evidenceId),'DUPLICATE_RECORD');ids.add(r.evidenceId);
    const canonical=canonicalize(r);const digest=keccak256(stringToHex(canonical));
    assert(item.canonicalRecord===canonical&&item.recordHash===digest,'RECORD_HASH_MISMATCH');
    assert(item.contentHash===r.contentHash,'CONTENT_HASH_MISMATCH');
    assert(Array.isArray(item.proof)&&item.proof.length<=20&&item.proof.every(p=>bytes32.test(p)),'INVALID_PROOF');
    assert(item.leaf===keccak256(keccak256(digest))&&StandardMerkleTree.verify(bundle.root,['bytes32'],[digest],item.proof),'MERKLE_PROOF_INVALID');
  }
  return {integrityValid:true,records:bundle.records.length,qualityOrAuthorshipProven:false};
}
export async function verifyAnchor(bundle,client,{registry,registryCodeHash,chainId,confirmations=2}){
  const integrity=verifyIntegrity(bundle);
  assert(bundle.registry===registry&&bundle.chainId===chainId,'UNTRUSTED_DEPLOYMENT');
  assert(Number.isInteger(confirmations)&&confirmations>=1&&await client.getChainId()===chainId,'CHAIN_MISMATCH');
  const abi=JSON.parse(fs.readFileSync(new URL('../packages/blockchain/abi/EvidenceRegistry.json',import.meta.url),'utf8')).abi;
  assert(bytes32.test(bundle.txHash)&&bytes32.test(bundle.blockHash),'ANCHOR_RECEIPT_REQUIRED');
  const receipt=await client.getTransactionReceipt({hash:bundle.txHash});
  assert(receipt.status==='success'&&receipt.to?.toLowerCase()===registry&&receipt.transactionHash===bundle.txHash,'ANCHOR_RECEIPT_MISMATCH');
  assert(String(receipt.blockNumber)===String(bundle.blockNumber)&&receipt.blockHash===bundle.blockHash,'ANCHOR_BLOCK_MISMATCH');
  const block=await client.getBlock({blockNumber:receipt.blockNumber});const head=await client.getBlockNumber();
  assert(block.hash===receipt.blockHash&&head-receipt.blockNumber+1n>=BigInt(confirmations),'ANCHOR_NOT_CONFIRMED');
  const confirmed=head-BigInt(confirmations)+1n;
  const code=await client.getCode({address:registry,blockNumber:confirmed});
  assert(code&&code!=='0x'&&keccak256(code)===registryCodeHash,'REGISTRY_CODE_MISMATCH');
  const tx=await client.getTransaction({hash:bundle.txHash});
  const data=encodeFunctionData({abi,functionName:'anchor',args:[bundle.projectId,bundle.milestoneId,bundle.contributor,bundle.root]});
  assert(tx.to?.toLowerCase()===registry&&tx.input.toLowerCase()===data&&tx.value===0n,'ANCHOR_CALLDATA_MISMATCH');
  const matching=receipt.logs.some(log=>{
    if(log.address.toLowerCase()!==registry||log.removed)return false;
    try{const event=decodeEventLog({abi,data:log.data,topics:log.topics,strict:true});const a=event.args;
      return event.eventName==='EvidenceAnchored'&&a.projectId===bundle.projectId&&a.milestoneId===bundle.milestoneId
        &&a.contributor.toLowerCase()===bundle.contributor&&a.root===bundle.root&&a.submitter.toLowerCase()===tx.from.toLowerCase();
    }catch{return false;}
  });
  assert(matching,'ANCHOR_EVENT_MISMATCH');
  assert(await client.readContract({address:registry,abi,functionName:'isAnchored',args:[bundle.projectId,bundle.milestoneId,bundle.contributor,bundle.root],blockNumber:confirmed}),'ANCHOR_STATE_MISMATCH');
  return {...integrity,anchorConfirmed:true,chainId,registry,txHash:bundle.txHash,
    sourceVerification:'Committed provenance claim; GitHub access was not independently reauthenticated.'};
}
async function main(){
  const options={};for(let i=2;i<process.argv.length;i+=2){assert(process.argv[i].startsWith('--')&&process.argv[i+1],'Use --option value');options[process.argv[i].slice(2)]=process.argv[i+1];}
  assert(options.file,'Use --file batch.json');const bundle=JSON.parse(fs.readFileSync(options.file,'utf8'));
  let result=verifyIntegrity(bundle);
  if(options.rpc){
    assert(address.test(options.registry)&&bytes32.test(options['registry-code-hash'])&&options['chain-id'],'Provide trusted --registry --registry-code-hash --chain-id');
    const client=createPublicClient({transport:http(options.rpc,{timeout:10000})});
    result=await verifyAnchor(bundle,client,{registry:options.registry,registryCodeHash:options['registry-code-hash'],chainId:Number(options['chain-id'])});
  }else result={...result,anchorConfirmed:false,note:'Offline inclusion only; no chain claim.'};
  console.log(JSON.stringify(result));
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))main().catch(e=>{console.error(e.shortMessage??e.message);process.exitCode=1;});
