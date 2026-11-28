import fs from 'node:fs';
import {createPublicClient,http,keccak256} from 'viem';
const c=JSON.parse(fs.readFileSync('packages/blockchain/chains/aevum.json','utf8'));
const client=createPublicClient({transport:http(c.rpcUrl,{timeout:15000,retryCount:1})});
const report={checkedAt:new Date().toISOString(),kind:'READ_ONLY_RPC',rpc:c.rpcUrl,transactions:[]};
try{
  report.chainId=await client.getChainId();
  if(report.chainId!==c.chainId) throw Error('Wrong chain');
  const block=await client.getBlock();
  report.blockNumber=String(block.number);report.blockHash=block.hash;report.blockTimestamp=String(block.timestamp);
  const code=await client.getCode({address:c.token.address,blockNumber:block.number});
  if(!code||code==='0x') throw Error('Token code missing');
  report.tokenAddress=c.token.address;report.tokenCodeBytes=(code.length-2)/2;report.tokenCodeHash=keccak256(code);
  report.decimals=await client.readContract({address:c.token.address,abi:[{type:'function',name:'decimals',stateMutability:'view',inputs:[],outputs:[{type:'uint8'}]}],functionName:'decimals',blockNumber:block.number});
  if(report.decimals!==6) throw Error('Unexpected token decimals');
  report.status='PASS';
}catch(e){report.status='FAIL';report.error=e.shortMessage??e.message;process.exitCode=1;}
fs.mkdirSync('docs/testing',{recursive:true});
fs.writeFileSync('docs/testing/aevum-readonly.json',JSON.stringify(report,null,2)+'\n');
console.log(report);
