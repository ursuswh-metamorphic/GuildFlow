// Read-only deployment preparation/verification. No wallet client, signing or broadcast method.
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {createPublicClient,getAddress,getContractAddress,http,keccak256,stringToHex} from 'viem';
const config=JSON.parse(fs.readFileSync('packages/blockchain/chains/aevum.json','utf8'));
const SIMULATION_ACCOUNT='0x000000000000000000000000000000000000dEaD';
export const probes={MCOPY:'0x602a6000536001600060015e60016001f3',PUSH0:'0x602a5f5360015ff3'};
export function artifact(name='AgreementRegistry'){
  if(!['AgreementRegistry','EvidenceRegistry','MilestoneEscrow'].includes(name))throw Error('Unsupported application contract');
  const value=JSON.parse(fs.readFileSync(`contracts/out/${name}.sol/${name}.json`,'utf8'));
  const metadata=typeof value.metadata==='string'?JSON.parse(value.metadata):value.metadata;
  if(!metadata?.compiler?.version?.startsWith('0.8.30')||metadata.settings.evmVersion!=='paris')throw Error('Compile the pinned 0.8.30 / Paris artifact first');
  return {...value,creationCode:value.bytecode.object};
}
export async function verifyNetwork(client){
  if(config.chainId!==44005||!config.testnet||await client.getChainId()!==44005)throw Error('AEVUM_CHAIN_MISMATCH');
  const code=await client.getCode({address:config.token.address});
  if(!code||code==='0x')throw Error('OFFICIAL_TOKEN_CODE_MISSING');
  const decimals=await client.readContract({address:config.token.address,
    abi:[{type:'function',name:'decimals',stateMutability:'view',inputs:[],outputs:[{type:'uint8'}]}],functionName:'decimals'});
  if(decimals!==6)throw Error('OFFICIAL_TOKEN_DECIMALS_MISMATCH');
  return {chainId:44005,token:config.token.address,decimals,tokenCodeHash:keccak256(code)};
}
export async function preflight(client,compiled){
  const network=await verifyNetwork(client);
  const block=await client.getBlock();const capabilities={};
  for(const [opcode,data]of Object.entries(probes)){
    try{const r=await client.call({account:SIMULATION_ACCOUNT,data,gas:block.gasLimit});
      capabilities[opcode]={supported:r.data==='0x2a',result:r.data};}
    catch(e){capabilities[opcode]={supported:false,error:e.shortMessage??e.message};}
  }
  const simulation=await client.call({account:SIMULATION_ACCOUNT,data:compiled.creationCode,gas:block.gasLimit});
  if(!simulation.data||simulation.data==='0x')throw Error('REGISTRY_CONSTRUCTOR_SIMULATION_FAILED');
  return {kind:'AEVUM_READ_ONLY_DEPLOYMENT_PREFLIGHT',checkedAt:new Date().toISOString(),...network,
    blockNumber:String(block.number),blockHash:block.hash,compiler:'0.8.30',evmTarget:'paris',
    openZeppelin:'5.4.0',creationCodeHash:keccak256(compiled.creationCode),capabilities,
    constructorSimulation:{status:'PASS',runtimeBytes:(simulation.data.length-2)/2,runtimeCodeHash:keccak256(simulation.data)},
    transactions:[],note:'Read-only eth_call, not a deployment receipt or transaction.'};
}
export async function prepare(client,compiled,deployer,sourceCommit){
  if(!/^([0-9a-f]{40})$/.test(sourceCommit))throw Error('COMMITTED_SOURCE_REVISION_REQUIRED');
  const account=getAddress(deployer);
  if(BigInt(account)===0n)throw Error('NONZERO_DEPLOYER_REQUIRED');
  const report=await preflight(client,compiled);
  const code=await client.getCode({address:account});
  if(code&&code!=='0x')throw Error('EOA_DEPLOYER_REQUIRED');
  const nonce=await client.getTransactionCount({address:account,blockTag:'latest'});
  const pending=await client.getTransactionCount({address:account,blockTag:'pending'});
  if(nonce!==pending)throw Error('WAIT_FOR_PENDING_DEPLOYER_TRANSACTIONS');
  const estimate=await client.estimateGas({account,data:compiled.creationCode});
  const gas=(estimate*12n+9n)/10n;const gasPrice=await client.getGasPrice();
  const balance=await client.getBalance({address:account});const cost=gas*gasPrice;
  return {...report,kind:'AEVUM_UNSIGNED_REGISTRY_DEPLOYMENT',sourceCommit,deployer:account,
    expectedRegistry:getContractAddress({from:account,nonce:BigInt(nonce)}),estimatedGas:String(estimate),
    gasLimit:String(gas),gasPriceUnits:String(gasPrice),nativeBalanceUnits:String(balance),
    estimatedMaximumGasCostUnits:String(cost),readyForBroadcast:balance>=cost,
    unsignedTransaction:{from:account,chainId:'0xabe5',nonce:'0x'+nonce.toString(16),value:'0x0',
      data:compiled.creationCode,gas:'0x'+gas.toString(16),gasPrice:'0x'+gasPrice.toString(16)},
    note:'Unsigned contract creation only. Recheck nonce/fees, then sign locally with your test wallet. No tUSD8 is spent.'};
}
export async function record(client,compiled,prepared,txHash){
  await verifyNetwork(client);
  if(prepared.kind!=='AEVUM_UNSIGNED_REGISTRY_DEPLOYMENT'||prepared.chainId!==44005
      ||prepared.creationCodeHash!==keccak256(compiled.creationCode)
      ||!/^([0-9a-f]{40})$/.test(prepared.sourceCommit??'')
      ||prepared.unsignedTransaction?.data!==compiled.creationCode
      ||prepared.unsignedTransaction?.chainId!=='0xabe5'
      ||prepared.unsignedTransaction?.value!=='0x0'
      ||prepared.unsignedTransaction?.from!==prepared.deployer
      ||!/^0x[0-9a-fA-F]{64}$/.test(txHash))throw Error('PREPARED_ARTIFACT_MISMATCH');
  const expected=getContractAddress({from:getAddress(prepared.deployer),nonce:BigInt(prepared.unsignedTransaction.nonce)});
  if(expected.toLowerCase()!==prepared.expectedRegistry.toLowerCase())throw Error('PREPARED_ADDRESS_MISMATCH');
  const receipt=await client.getTransactionReceipt({hash:txHash});
  const tx=await client.getTransaction({hash:txHash});
  if(receipt.status!=='success'||receipt.to!==null||tx.to!==null||!receipt.contractAddress
      ||receipt.transactionHash.toLowerCase()!==txHash.toLowerCase()||tx.hash.toLowerCase()!==txHash.toLowerCase()
      ||tx.from.toLowerCase()!==prepared.deployer.toLowerCase()||tx.input!==compiled.creationCode
      ||tx.nonce!==Number(BigInt(prepared.unsignedTransaction.nonce))||tx.value!==0n)throw Error('DEPLOYMENT_RECEIPT_MISMATCH');
  const canonical=await client.getBlock({blockNumber:receipt.blockNumber});
  const head=await client.getBlockNumber();
  if(canonical.hash!==receipt.blockHash||head-receipt.blockNumber+1n<BigInt(config.confirmations))throw Error('DEPLOYMENT_NOT_CONFIRMED');
  if(receipt.contractAddress.toLowerCase()!==prepared.expectedRegistry.toLowerCase())throw Error('DEPLOYMENT_ADDRESS_MISMATCH');
  const code=await client.getCode({address:receipt.contractAddress,blockNumber:receipt.blockNumber});
  if(!code||code==='0x')throw Error('DEPLOYED_CODE_MISSING');
  const domain=await client.readContract({address:receipt.contractAddress,abi:compiled.abi,functionName:'eip712Domain'});
  if(domain[1]!=='GuildFlow Agreement'||domain[2]!=='1'||domain[3]!==44005n
      ||domain[4].toLowerCase()!==receipt.contractAddress.toLowerCase())throw Error('DEPLOYED_DOMAIN_MISMATCH');
  return {kind:'CONFIRMED_AEVUM_AGREEMENT_REGISTRY',chainId:44005,sourceCommit:prepared.sourceCommit,
    abiVersion:'AgreementRegistry-v1',abiHash:keccak256(stringToHex(JSON.stringify(compiled.abi))),
    compiler:'0.8.30',evmTarget:'paris',openZeppelin:'5.4.0',registry:receipt.contractAddress.toLowerCase(),
    registryCodeHash:keccak256(code),deploymentBlock:String(receipt.blockNumber),blockHash:receipt.blockHash,
    deploymentTx:txHash,token:config.token.address,explorer:`${config.explorerUrl}/tx/${txHash}`,
    checkedAt:new Date().toISOString(),note:'Registry deployment only; no escrow, funding or payout verified.'};
}
export function sourceRevision(options){
  if(options['source-commit'])return options['source-commit'];
  const source=options['source-root']??process.cwd();const args=['-c','safe.directory='+source,'-C',source];
  if(execFileSync('git',[...args,'status','--porcelain'],{encoding:'utf8'}).trim())throw Error('COMMIT_SOURCE_BEFORE_PREPARING_DEPLOYMENT');
  return execFileSync('git',[...args,'rev-parse','HEAD'],{encoding:'utf8'}).trim();
}
async function main(){
  const mode=process.argv[2];const options={};
  for(let i=3;i<process.argv.length;i+=2){if(!process.argv[i].startsWith('--')||!process.argv[i+1])throw Error('Use --option value');options[process.argv[i].slice(2)]=process.argv[i+1];}
  if(!['preflight','prepare','record'].includes(mode))throw Error('Choose preflight, prepare or record');
  const client=createPublicClient({transport:http(config.rpcUrl,{timeout:20000,retryCount:1})});const compiled=artifact();let report;
  if(mode==='preflight')report=await preflight(client,compiled);
  else if(mode==='prepare'){
    if(!options.deployer)throw Error('Provide only your public 0x deployer address with --deployer');
    report=await prepare(client,compiled,options.deployer,sourceRevision(options));
  }else{
    if(!options.prepared||!options.tx)throw Error('Use --prepared unsigned-request.json --tx 0xHash');
    report=await record(client,compiled,JSON.parse(fs.readFileSync(options.prepared,'utf8')),options.tx);
  }
  const target=options.out??(mode==='preflight'?'docs/testing/aevum-registry-preflight.json':`deployments/aevum/registry-${mode}.json`);
  fs.mkdirSync(path.dirname(target),{recursive:true});fs.writeFileSync(target,JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({kind:report.kind,output:target,chainId:44005,transactionsSent:0,
    constructorSimulation:report.constructorSimulation?.status,readyForBroadcast:report.readyForBroadcast}));
  if(mode==='prepare'&&!report.readyForBroadcast){console.error('FUNDING_REQUIRED: add testnet tQDAY for gas; no private key is needed by this script.');process.exitCode=1;}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))main().catch(e=>{console.error(e.shortMessage??e.message);process.exitCode=1;});
