// Read-only diagnostic for the historical-code RPC failure in local integration.
const fs = require('node:fs');
(async()=>{
  const query={jsonrpc:'2.0',id:1,method:'eth_getCode',params:['0xb7278a61aa25c888815afc32ad3cc52ff24fe575','0x1608']};
  const response=await fetch('http://127.0.0.1:8545',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(query),signal:AbortSignal.timeout(10000)});
  const value=await response.json();
  const report={kind:'LOCAL_ANVIL_READONLY_HISTORICAL_CODE_DIAGNOSTIC',checkedAt:new Date().toISOString(),chainEndpoint:'127.0.0.1:8545',block:query.params[1],httpStatus:response.status,error:value.error||null,resultCodeBytes:typeof value.result==='string'?(value.result.length-2)/2:null};
  fs.writeFileSync('docs/testing/phase4-anvil-history-check.json',JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify(report));
})().catch(()=>{console.error('LOCAL_HISTORY_DIAGNOSTIC_UNAVAILABLE');process.exitCode=1;});
