import fs from 'node:fs';
import assert from 'node:assert/strict';
import {createPublicClient,createWalletClient,http} from 'viem';
const transport=http('http://127.0.0.1:8545');
const client=createPublicClient({transport});
assert.equal(await client.getChainId(),31337,'Local smoke refuses other networks');
const accounts=await client.request({method:'eth_accounts'});
const wallet=createWalletClient({transport,account:accounts[0]});
const artifact=JSON.parse(fs.readFileSync('contracts/out/MockToken.sol/MockToken.json','utf8'));
const hash=await wallet.deployContract({abi:artifact.abi,bytecode:artifact.bytecode.object,chain:null});
const receipt=await client.waitForTransactionReceipt({hash});assert.equal(receipt.status,'success');
const token=receipt.contractAddress;
const payouts=[];
for(const [i,amount] of [72000000n,63000000n,45000000n].entries()){
  const tx=await wallet.writeContract({address:token,abi:artifact.abi,functionName:'transfer',args:[accounts[i+1],amount],chain:null});
  assert.equal((await client.waitForTransactionReceipt({hash:tx})).status,'success');
  assert.equal(await client.readContract({address:token,abi:artifact.abi,functionName:'balanceOf',args:[accounts[i+1]]}),amount);
  payouts.push({recipient:accounts[i+1],units:String(amount),txHash:tx});
}
const report={checkedAt:new Date().toISOString(),kind:'LOCAL_ANVIL_MOCK_TOKEN_ONLY',chainId:31337,token,deploymentTx:hash,payouts,status:'PASS',note:'Token transfer plumbing only. No escrow, agreement or Aevum transaction tested.'};
fs.mkdirSync('docs/testing',{recursive:true});fs.writeFileSync('docs/testing/anvil-smoke.json',JSON.stringify(report,null,2)+'\n');console.log(report);
