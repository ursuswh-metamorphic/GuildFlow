import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createPublicClient,createWalletClient,http,keccak256} from 'viem';
const rpcUrl=process.env.GUILDFLOW_TEST_RPC_URL||'http://127.0.0.1:8545';
const parsedRpc=new URL(rpcUrl);
assert.equal(parsedRpc.protocol,'http:','Local fixture RPC requires HTTP loopback');
assert.ok(['127.0.0.1','localhost'].includes(parsedRpc.hostname)&&!parsedRpc.username&&!parsedRpc.password&&!parsedRpc.search&&!parsedRpc.hash&&parsedRpc.pathname==='/','Local fixtures require a loopback-only endpoint');
const transport=http(rpcUrl);
const client=createPublicClient({transport});
assert.equal(await client.getChainId(),31337,'Refusing to deploy local fixtures on another chain');
const [account]=await client.request({method:'eth_accounts'});
const wallet=createWalletClient({transport,account});
const transactions=[];
async function deploy(name,args=[]){
  const artifact=JSON.parse(fs.readFileSync(`contracts/out/${name}.sol/${name}.json`,'utf8'));
  const hash=await wallet.deployContract({abi:artifact.abi,bytecode:artifact.bytecode.object,args,chain:null});
  const receipt=await client.waitForTransactionReceipt({hash});
  assert.equal(receipt.status,'success');transactions.push({contract:name,txHash:hash,blockNumber:String(receipt.blockNumber)});
  return receipt.contractAddress.toLowerCase();
}
const registry=await deploy('AgreementRegistry');
const token=await deploy('MockToken');
const evidence=await deploy('EvidenceRegistry',[registry,'0x0000000000000000000000000000000000000000']);
const escrow=await deploy('MilestoneEscrow',[token,registry,evidence]);
const registryCodeHash=keccak256(await client.getCode({address:registry}));
const evidenceCodeHash=keccak256(await client.getCode({address:evidence}));
const escrowCodeHash=keccak256(await client.getCode({address:escrow}));
const report={kind:'LOCAL_ANVIL_ONLY',checkedAt:new Date().toISOString(),chainId:31337,deployer:account,registry,registryCodeHash,token,escrow,escrowCodeHash,evidence,evidenceCodeHash,transactions,
  note:'Actual local contracts with synthetic mock token. No Aevum deployment or real funds.'};
fs.mkdirSync('docs/testing',{recursive:true});fs.writeFileSync('docs/testing/registry-local-deployment.json',JSON.stringify(report,null,2)+'\n');
fs.writeFileSync('.env.local-registry',`GUILDFLOW_REGISTRY_ADDRESS=${registry}\nGUILDFLOW_REGISTRY_CODE_HASH=${registryCodeHash}\nGUILDFLOW_TOKEN_ADDRESS=${token}\nGUILDFLOW_ESCROW_ADDRESS=${escrow}\nGUILDFLOW_ESCROW_CODE_HASH=${escrowCodeHash}\nGUILDFLOW_EVIDENCE_ADDRESS=${evidence}\nGUILDFLOW_EVIDENCE_CODE_HASH=${evidenceCodeHash}\n`);
console.log(JSON.stringify(report));
