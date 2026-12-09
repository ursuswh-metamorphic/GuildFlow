// Read-only model-input preparation: local synthetic login, no provider/job/governance call.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const {spawnSync} = require('node:child_process');
const origin = 'http://localhost:3001', project = '7ef0a3c1-6cb9-4920-b920-f957b51b782f';
let cookie = '', csrf = '';
async function request(method, route, body) {
  assert(method === 'GET' || ['/auth/login-request', '/auth/login-verify', '/auth/logout'].includes(route));
  const response = await fetch(origin + '/api/v1' + route, {
    method, redirect:'error', signal:AbortSignal.timeout(20000),
    headers:{Origin:origin, 'Content-Type':'application/json', ...(cookie ? {Cookie:cookie}:{}), ...(csrf ? {'X-CSRF-Token':csrf}:{})},
    body:body === undefined ? undefined : JSON.stringify(body),
  });
  if(response.headers.get('set-cookie')) cookie=response.headers.get('set-cookie').split(';')[0];
  assert(response.ok, 'Local API read unavailable: '+response.status);
  return response.json();
}
(async()=>{
  try {
    const {runId}=JSON.parse(fs.readFileSync('docs/testing/aevum-live.json','utf8'));
    const email=`aevum-client-${runId}@example.com`;
    await request('POST','/auth/login-request',{email});
    let token;
    for(let i=0;i<20 && !token;i++) {
      const inbox=await(await fetch('http://127.0.0.1:28025/api/v1/messages')).json();
      for(const row of inbox.messages) {
        if(row.Subject!=='GuildFlow sign-in code' || !row.To.some(a=>a.Address.toLowerCase()===email)) continue;
        const message=await(await fetch('http://127.0.0.1:28025/api/v1/message/'+row.ID)).json();
        token=message.Text.replaceAll('\r\n','\n').match(/\n\n([A-Za-z0-9_-]{43})\n\n/)?.[1];
        if(token) break;
      }
      if(!token) await new Promise(resolve=>setTimeout(resolve,100));
    }
    assert(token,'Local SMTP sign-in unavailable');
    csrf=(await request('POST','/auth/login-verify',{token})).csrfToken;
    const prefix=`/projects/${project}/intelligence`;
    const overview=await request('GET',prefix);
    assert(overview.issues.length,'Existing synthetic issue required; preflight never creates one');
    const snapshot=await request('GET',prefix+'/context?issueId='+overview.issues[0].id);
    const python=path.join(process.env.LOCALAPPDATA,'Temp/GuildFlow-phase4-20261209/venv/Scripts/python.exe');
    const code=[
      'import json,sys',
      'from app.intelligence.provider import indexed_context,strict_schema,SYSTEM,TASKS',
      'from app.intelligence.schemas import AnalysisOutput',
      'context=json.load(sys.stdin)["context"]',
      'payload=json.dumps(indexed_context({"context":context}),ensure_ascii=False,separators=(",",":"))',
      'schema=strict_schema(AnalysisOutput.model_json_schema())',
      'size=len(payload.encode())+len(SYSTEM.encode())+len(TASKS["extract"])+len(json.dumps(schema).encode())+256',
      'print(json.dumps({"extractConservativeInputUnits":size,"configuredSetupLimit":24000,"extractWithinSetupLimit":size<=24000,"sources":len(context["sources"]),"stage":"extract only; later generated payload sizes unknown"}))',
    ].join('\n');
    const result=spawnSync(python,['-c',code],{cwd:'backend',encoding:'utf8',input:JSON.stringify(snapshot),timeout:30000});
    assert.equal(result.status,0,'Local schema-size calculation failed; output suppressed');
    const report={kind:'ACTUAL_AUTHORIZED_CONTEXT_NO_MODEL_PREFLIGHT',checkedAt:new Date().toISOString(),projectId:project,contextHash:snapshot.contextHash,...JSON.parse(result.stdout),providerCalls:0,analysisJobsCreated:0,financialMutations:0};
    fs.writeFileSync('docs/testing/phase4-context-preflight.json',JSON.stringify(report,null,2)+'\n');
    console.log(JSON.stringify(report));
  } finally {if(csrf) await request('POST','/auth/logout').catch(()=>{});}
})().catch(()=>{console.error('CONTEXT_PREFLIGHT_FAILED; authentication and context contents suppressed');process.exitCode=1;});
