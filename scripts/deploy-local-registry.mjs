import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createPublicClient,createWalletClient,http,keccak256} from 'viem';
const transport=http('http://127.0.0.1:8545');
const client=createPublicClient({transport});
assert.equal(await client.getChainId(),31337,'Refusing to deploy local fixtures on another chain');
const [account]=await client.request({method:'eth_accounts'});
const wallet=createWalletClient({transport,account});
const transactions=[];
async function deploy(name){
  const artifact=JSON.parse(fs.readFileSync(`contracts/out/${name}.sol/${name}.json`,'utf8'));
  const hash=await wallet.deployContract({abi:artifact.abi,bytecode:artifact.bytecode.object,chain:null});
  const receipt=await client.waitForTransactionReceipt({hash});
  assert.equal(receipt.status,'success');transactions.push({contract:name,txHash:hash,blockNumber:String(receipt.blockNumber)});
  return receipt.contractAddress.toLowerCase();
}
const registry=await deploy('AgreementRegistry');
const token=await deploy('MockToken');
const escrow=await deploy('LocalEscrowPlaceholder');
const registryCodeHash=keccak256(await client.getCode({address:registry}));
const report={kind:'LOCAL_ANVIL_ONLY',checkedAt:new Date().toISOString(),chainId:31337,deployer:account,registry,registryCodeHash,token,escrow,transactions,
  note:'Mock token and nonfinancial escrow placeholder only. No Aevum deployment, funding or settlement.'};
fs.mkdirSync('docs/testing',{recursive:true});fs.writeFileSync('docs/testing/registry-local-deployment.json',JSON.stringify(report,null,2)+'\n');
fs.writeFileSync('.env.local-registry',`GUILDFLOW_REGISTRY_ADDRESS=${registry}\nGUILDFLOW_REGISTRY_CODE_HASH=${registryCodeHash}\nGUILDFLOW_TOKEN_ADDRESS=${token}\nGUILDFLOW_ESCROW_ADDRESS=${escrow}\n`);
console.log(JSON.stringify(report));
