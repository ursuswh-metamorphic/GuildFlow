// Fixed local/public receiver preflight only; no cookies, keys or financial calls.
const fs=require("node:fs");
(async()=>{
  const current=fs.existsSync("docs/testing/webhook-current.json")?JSON.parse(fs.readFileSync("docs/testing/webhook-current.json","utf8")).origin:"https://birds-blacks-appointments-convert.trycloudflare.com";
  if(!/^https:\/\/[a-z0-9-]+\.trycloudflare\.com$/.test(current))throw Error("Unexpected receiver");
  const targets={web:"http://localhost:3000",api:"http://127.0.0.1:8000/health/ready",mailpit:"http://127.0.0.1:28025",webhook:current};
  const results={};
  for(const [name,url] of Object.entries(targets)){
    try{const response=await fetch(url,{signal:AbortSignal.timeout(10000)});results[name]={httpStatus:response.status};
      if(name==="web"){const html=await response.text();results[name].title=html.match(/<title>(.*?)<\/title>/)?.[1];}
      if(name==="api"&&response.ok){
        results[name].readiness=await response.json();
        const schema=await(await fetch("http://127.0.0.1:8000/openapi.json",{signal:AbortSignal.timeout(10000)})).json();
        results[name].replacementRoutePresent=!!schema.paths["/api/v1/tx-intents/{intent_id}/replacement"]?.post;
      }
    }catch{results[name]={httpStatus:null,unavailable:true};}
  }
  const report={kind:"POST_RESOURCE_INTERRUPTION_RUNTIME_CHECK",checkedAt:new Date().toISOString(),results,transactionsSent:0};
  const output="docs/testing/runtime-recovered-20261202.json";
  if(fs.existsSync(output)&&JSON.parse(fs.readFileSync(output,"utf8")).results.webhook.httpStatus!==200)fs.copyFileSync(output,"docs/testing/runtime-interrupted-20261202.json");
  fs.writeFileSync(output,JSON.stringify(report,null,2)+"\n");console.log(JSON.stringify(report));
  if(Object.values(results).some(r=>r.httpStatus!==200)||results.api.replacementRoutePresent!==true)process.exitCode=1;
})().catch(()=>{console.error("RUNTIME_CHECK_FAILED");process.exitCode=1});
