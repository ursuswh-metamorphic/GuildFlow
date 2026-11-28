import fs from 'node:fs';
const report={checkedAt:new Date().toISOString(),kind:'LOCAL_FOUNDATION_COMPOSE',checks:{}};
try {
  for(const path of ['live','ready']){
    const response=await fetch('http://127.0.0.1:8000/health/'+path,{signal:AbortSignal.timeout(8000)});
    report.checks[path]={status:response.status,body:await response.json()};
    if(response.status!==200) throw Error(path+' failed');
  }
  const web=await fetch('http://127.0.0.1:3000',{signal:AbortSignal.timeout(8000)});
  const body=await web.text();
  if(web.status!==200||!body.includes('GuildFlow foundation')) throw Error('Web foundation unavailable');
  report.checks.web={status:web.status,foundationNotice:true};report.status='PASS';
}catch(e){report.status='FAIL';report.error=e.message;process.exitCode=1;}
fs.mkdirSync('docs/testing',{recursive:true});fs.writeFileSync('docs/testing/compose-smoke.json',JSON.stringify(report,null,2)+'\n');console.log(report);
