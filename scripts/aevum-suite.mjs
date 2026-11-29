// Read-only simulation, unsigned preparation and receipt verification. Never signs/broadcasts.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createPublicClient,encodeDeployData,getAddress,getContractAddress,http,keccak256,stringToHex} from 'viem';
import {artifact,preflight,prepare,sourceRevision,verifyNetwork} from './aevum-deployment.mjs';
const config=JSON.parse(fs.readFileSync('packages/blockchain/chains/aevum.json','utf8'));
const zero='0x0000000000000000000000000000000000000000';
const simulatedRegistry='0x0000000000000000000000000000000000000041';
const simulatedEvidence='0x0000000000000000000000000000000000000042';
const names=['AgreementRegistry','EvidenceRegistry','MilestoneEscrow'];
const assert=(ok,message)=>{if(!ok)throw Error(message);};
export function runtimeMatches(compiled,code){
  const expected=compiled.deployedBytecode.object;const refs=Object.values(compiled.deployedBytecode.immutableReferences??{}).flat();
  if(typeof code!=='string'||code.length!==expected.length)return false;
  const normalized=value=>{let result=value.toLowerCase();for(const {start,length}of refs){const offset=2+start*2;result=result.slice(0,offset)+'0'.repeat(length*2)+result.slice(offset+length*2);}return result;};
  return normalized(code)===normalized(expected);
}
export async function simulateSuite(client){
  const base=await preflight(client,artifact());const block=await client.getBlock();
  const create=(data,overrides)=>client.request({method:'eth_call',params:[
    {from:'0x000000000000000000000000000000000000dEaD',data,gas:'0x'+block.gasLimit.toString(16)},'0x'+block.number.toString(16),...(overrides?[overrides]:[])]});
  const registry=await create(artifact().creationCode);assert(registry!=='0x','EMPTY_REGISTRY_RUNTIME');
  const results=[{contract:'AgreementRegistry',status:'PASS',runtimeCodeHash:keccak256(registry)}];
  try{
    const a=artifact('EvidenceRegistry');const data=encodeDeployData({abi:a.abi,bytecode:a.creationCode,args:[simulatedRegistry,zero]});
    const evidence=await create(data,{[simulatedRegistry]:{code:registry}});
    assert(evidence!=='0x','EMPTY_EVIDENCE_RUNTIME');results.push({contract:'EvidenceRegistry',status:'PASS',runtimeCodeHash:keccak256(evidence)});
    const b=artifact('MilestoneEscrow');const escrow=await create(encodeDeployData({abi:b.abi,bytecode:b.creationCode,args:[config.token.address,simulatedRegistry,simulatedEvidence]}),
      {[simulatedRegistry]:{code:registry},[simulatedEvidence]:{code:evidence}});
    assert(escrow!=='0x','EMPTY_ESCROW_RUNTIME');results.push({contract:'MilestoneEscrow',status:'PASS',runtimeCodeHash:keccak256(escrow)});
  }catch(e){results.push({contract:results.length===1?'EvidenceRegistry':'MilestoneEscrow',status:'UNVERIFIED',error:(e.details??e.shortMessage??e.message).slice(0,500)});}
  return {kind:'AEVUM_SUITE_READ_ONLY_PREFLIGHT',checkedAt:new Date().toISOString(),chainId:44005,
    compiler:'0.8.30',evmTarget:'paris',openZeppelin:'5.4.0',token:config.token.address,decimals:base.decimals,
    blockNumber:String(block.number),blockHash:block.hash,results,transactions:[],
    note:'eth_call only. Temporary state-override dependencies are simulation addresses, never deployed contracts or receipts.'};
}
export async function verifyDependency(client,manifest,name){
  assert(await client.getChainId()===44005&&manifest.chainId===44005&&(manifest.contract===name||name==='AgreementRegistry'&&manifest.kind==='CONFIRMED_AEVUM_AGREEMENT_REGISTRY'),'INVALID_DEPENDENCY_MANIFEST');
  const address=getAddress(manifest.address??manifest.registry);const codeHash=manifest.codeHash??manifest.registryCodeHash;
  const receipt=await client.getTransactionReceipt({hash:manifest.deploymentTx});
  assert(receipt.status==='success'&&receipt.contractAddress?.toLowerCase()===address.toLowerCase()&&receipt.blockHash===manifest.blockHash,'DEPENDENCY_RECEIPT_MISMATCH');
  const block=await client.getBlock({blockNumber:receipt.blockNumber});const head=await client.getBlockNumber();
  assert(block.hash===receipt.blockHash&&head-receipt.blockNumber+1n>=BigInt(config.confirmations),'DEPENDENCY_NOT_CONFIRMED');
  const code=await client.getCode({address});assert(code&&code!=='0x'&&keccak256(code)===codeHash,'DEPENDENCY_CODE_MISMATCH');
  assert(runtimeMatches(artifact(name),code),'DEPENDENCY_BYTECODE_MISMATCH');
  const tx=await client.getTransaction({hash:manifest.deploymentTx});const compiled=artifact(name);
  const expected=encodeDeployData({abi:compiled.abi,bytecode:compiled.creationCode,args:name==='AgreementRegistry'?[]:manifest.constructorArgs});
  assert(receipt.to===null&&tx.to===null&&receipt.transactionHash===manifest.deploymentTx&&tx.hash===manifest.deploymentTx
    &&tx.input===expected&&tx.value===0n,'DEPENDENCY_CREATION_MISMATCH');
  return address;
}
export async function prepareComponent(client,name,options,commit){
  assert(names.includes(name),'INVALID_CONTRACT');const compiled=artifact(name);const dependencies={};const dependencyManifests={};let args=[];
  if(name!=='AgreementRegistry'){
    assert(options['registry-manifest'],'CONFIRMED_REGISTRY_MANIFEST_REQUIRED');
    dependencyManifests.registry=JSON.parse(fs.readFileSync(options['registry-manifest'],'utf8'));
    dependencies.registry=await verifyDependency(client,dependencyManifests.registry,'AgreementRegistry');
    if(name==='EvidenceRegistry')args=[dependencies.registry,getAddress(options.operator??zero)];
    else{
      assert(options['evidence-manifest'],'CONFIRMED_EVIDENCE_MANIFEST_REQUIRED');
      dependencyManifests.evidence=JSON.parse(fs.readFileSync(options['evidence-manifest'],'utf8'));
      dependencies.evidence=await verifyDependency(client,dependencyManifests.evidence,'EvidenceRegistry');
      const bound=await client.readContract({address:dependencies.evidence,abi:artifact('EvidenceRegistry').abi,functionName:'agreementRegistry'});
      assert(bound.toLowerCase()===dependencies.registry.toLowerCase(),'EVIDENCE_REGISTRY_BINDING_MISMATCH');
      args=[config.token.address,dependencies.registry,dependencies.evidence];
    }
  }
  const creationCode=encodeDeployData({abi:compiled.abi,bytecode:compiled.creationCode,args});
  const prepared=await prepare(client,{...compiled,creationCode},options.deployer,commit);
  return {...prepared,kind:'AEVUM_UNSIGNED_COMPONENT_DEPLOYMENT',contract:name,constructorArgs:args,dependencies,dependencyManifests,
    expectedContract:prepared.expectedRegistry,expectedRegistry:undefined,
    note:'Unsigned testnet creation. Prior dependency receipts verified; sign locally only after authorization. No tUSD8 is spent.'};
}
export async function recordComponent(client,prepared,txHash){
  await verifyNetwork(client);assert(names.includes(prepared.contract),'INVALID_CONTRACT');
  const compiled=artifact(prepared.contract);const data=encodeDeployData({abi:compiled.abi,bytecode:compiled.creationCode,args:prepared.constructorArgs});
  assert(prepared.kind==='AEVUM_UNSIGNED_COMPONENT_DEPLOYMENT'&&prepared.chainId===44005&&/^[0-9a-f]{40}$/.test(prepared.sourceCommit)
    &&keccak256(data)===prepared.creationCodeHash&&prepared.unsignedTransaction?.data===data
    &&prepared.unsignedTransaction.chainId==='0xabe5'&&prepared.unsignedTransaction.from===prepared.deployer
    &&prepared.unsignedTransaction.value==='0x0','PREPARED_ARTIFACT_MISMATCH');
  assert(getContractAddress({from:getAddress(prepared.deployer),nonce:BigInt(prepared.unsignedTransaction.nonce)}).toLowerCase()===prepared.expectedContract.toLowerCase(),'PREPARED_ADDRESS_MISMATCH');
  if(prepared.contract!=='AgreementRegistry'){
    const registry=await verifyDependency(client,prepared.dependencyManifests.registry,'AgreementRegistry');
    const argument=prepared.constructorArgs[prepared.contract==='EvidenceRegistry'?0:1];
    assert(registry.toLowerCase()===argument.toLowerCase(),'PREPARED_DEPENDENCY_MISMATCH');
    if(prepared.contract==='MilestoneEscrow'){
      const evidence=await verifyDependency(client,prepared.dependencyManifests.evidence,'EvidenceRegistry');
      assert(evidence.toLowerCase()===prepared.constructorArgs[2].toLowerCase()&&prepared.constructorArgs[0].toLowerCase()===config.token.address.toLowerCase(),'PREPARED_DEPENDENCY_MISMATCH');
    }
  }
  const tx=await client.getTransaction({hash:txHash});const receipt=await client.getTransactionReceipt({hash:txHash});
  assert(receipt.status==='success'&&receipt.to===null&&tx.to===null&&receipt.contractAddress
    &&receipt.transactionHash===txHash&&tx.hash===txHash&&tx.from.toLowerCase()===prepared.deployer.toLowerCase()
    &&tx.input===data&&tx.value===0n&&tx.nonce===Number(BigInt(prepared.unsignedTransaction.nonce))
    &&receipt.contractAddress.toLowerCase()===prepared.expectedContract.toLowerCase(),'DEPLOYMENT_RECEIPT_MISMATCH');
  const block=await client.getBlock({blockNumber:receipt.blockNumber});const head=await client.getBlockNumber();
  assert(block.hash===receipt.blockHash&&head-receipt.blockNumber+1n>=BigInt(config.confirmations),'DEPLOYMENT_NOT_CONFIRMED');
  const address=receipt.contractAddress;const code=await client.getCode({address,blockNumber:receipt.blockNumber});
  assert(code&&code!=='0x','DEPLOYED_CODE_MISSING');
  assert(runtimeMatches(compiled,code),'DEPLOYED_BYTECODE_MISMATCH');
  if(prepared.contract==='AgreementRegistry'){
    const d=await client.readContract({address,abi:compiled.abi,functionName:'eip712Domain'});
    assert(d[1]==='GuildFlow Agreement'&&d[2]==='1'&&d[3]===44005n&&d[4].toLowerCase()===address.toLowerCase(),'DOMAIN_MISMATCH');
  }else{
    const checks=prepared.contract==='EvidenceRegistry'?[['agreementRegistry',prepared.constructorArgs[0]],['anchorOperator',prepared.constructorArgs[1]]]:
      [['token',config.token.address],['agreementRegistry',prepared.constructorArgs[1]],['evidenceRegistry',prepared.constructorArgs[2]]];
    for(const [method,expected]of checks){const actual=await client.readContract({address,abi:compiled.abi,functionName:method});assert(actual.toLowerCase()===expected.toLowerCase(),'IMMUTABLE_DEPENDENCY_MISMATCH');}
  }
  return {kind:'CONFIRMED_AEVUM_COMPONENT',contract:prepared.contract,chainId:44005,address:address.toLowerCase(),codeHash:keccak256(code),
    deploymentTx:txHash,deploymentBlock:String(receipt.blockNumber),blockHash:receipt.blockHash,sourceCommit:prepared.sourceCommit,
    compiler:'0.8.30',evmTarget:'paris',openZeppelin:'5.4.0',abiVersion:prepared.contract+'-v1',abiHash:keccak256(stringToHex(JSON.stringify(compiled.abi))),
    dependencies:prepared.dependencies,constructorArgs:prepared.constructorArgs,token:config.token.address,explorer:config.explorerUrl+'/tx/'+txHash,
    note:'Actual confirmed deployment receipt only; no funding, acceptance, payout or dispute acceptance is established by deployment.'};
}
async function main(){
  const mode=process.argv[2],options={};for(let i=3;i<process.argv.length;i+=2){assert(process.argv[i].startsWith('--')&&process.argv[i+1],'Use --option value');options[process.argv[i].slice(2)]=process.argv[i+1];}
  const client=createPublicClient({transport:http(config.rpcUrl,{timeout:20000,retryCount:1})});let report;
  if(mode==='preflight')report=await simulateSuite(client);
  else if(mode==='prepare'){assert(options.contract&&options.deployer,'Provide --contract and public --deployer');report=await prepareComponent(client,options.contract,options,sourceRevision(options));}
  else if(mode==='record'){assert(options.prepared&&options.tx,'Provide --prepared and actual --tx');report=await recordComponent(client,JSON.parse(fs.readFileSync(options.prepared,'utf8')),options.tx);}
  else throw Error('Choose preflight, prepare or record');
  const output=options.out??(mode==='preflight'?'docs/testing/aevum-suite-preflight.json':`deployments/aevum/${options.contract??report.contract}-${mode}.json`);
  fs.mkdirSync(path.dirname(output),{recursive:true});fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({kind:report.kind,output,results:report.results,readyForBroadcast:report.readyForBroadcast,transactionsSent:0}));
  if(mode==='prepare'&&!report.readyForBroadcast)process.exitCode=1;
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))main().catch(e=>{console.error(e.shortMessage??e.message);process.exitCode=1;});
