// Unauthenticated, fixed-path HTTPS isolation check. No real webhook secret is used.
const origin=process.argv[2];
if(!/^https:\/\/[a-z0-9-]+\.trycloudflare\.com$/.test(origin||""))throw Error("Expected verified tunnel origin");
(async()=>{
  const checks={};
  for(const endpoint of ["/","/docs","/api/v1/me"]){
    const response=await fetch(origin+endpoint,{signal:AbortSignal.timeout(10000)});
    checks[endpoint]=response.status;
    if(endpoint==="/"&&!(await response.text()).startsWith("GuildFlow synthetic GitHub evidence webhook receiver."))throw Error("Wrong receiver");
  }
  const forged=await fetch(origin+"/api/v1/webhooks/github",{method:"POST",body:"{}",headers:{"content-type":"application/json","x-hub-signature-256":"sha256="+"0".repeat(64),"x-github-event":"pull_request","x-github-delivery":"restore-invalid-hmac"},signal:AbortSignal.timeout(10000)});
  checks.invalidHMAC=forged.status;
  if(JSON.stringify(checks)!==JSON.stringify({"/":200,"/docs":404,"/api/v1/me":404,invalidHMAC:401}))throw Error("Receiver isolation failed");
  console.log(JSON.stringify({origin,checks}));
})().catch(()=>{console.error("HTTPS_RECEIVER_ISOLATION_NOT_VERIFIED");process.exitCode=1});
