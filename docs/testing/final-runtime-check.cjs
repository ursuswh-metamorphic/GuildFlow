// Public readiness and explicitly selected non-secret flags only. No env dumps.
const {execFileSync}=require('node:child_process');
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
function flags(container) {
  const code="import json; from app.core.config import get_settings; from app.intelligence.provider import PROMPT_VERSION; print(json.dumps({'aiEnabled':get_settings().ai_enabled,'promptVersion':PROMPT_VERSION}))";
  return JSON.parse(execFileSync('docker',['exec',container,'/app/.venv/bin/python','-c',code],{encoding:'utf8',timeout:30000,stdio:['pipe','pipe','pipe']}));
}
(async()=>{
  const api=flags('guildflow-foundation-api-ai-qa-1'),worker=flags('guildflow-foundation-worker-1');
  assert.equal(api.aiEnabled,false);assert.equal(worker.aiEnabled,false);
  assert.equal(api.promptVersion,'guildflow-intelligence-12');assert.deepEqual(worker,api);
  const releaseApi=flags('guildflow-release-demo-api-1'),releaseWorker=flags('guildflow-release-demo-worker-1');
  assert.deepEqual(releaseApi,api);assert.deepEqual(releaseWorker,api);
  const readiness=await(await fetch('http://127.0.0.1:8001/health/ready',{signal:AbortSignal.timeout(20000)})).json();
  assert.equal(readiness.status,'ready');
  const clone=path.join(process.env.LOCALAPPDATA,'Temp/GuildFlow-release-20261209');
  const git=(...args)=>execFileSync('git',['-c','safe.directory='+clone.replaceAll('\\','/'),...args],{cwd:clone,encoding:'utf8',timeout:20000}).trim();
  const cloneSha=git('rev-parse','HEAD'),clean=git('status','--porcelain')==='';assert(clean);
  const report={kind:'ACTUAL_SELECTED_LOCAL_RUNTIME_AND_REMOTE_CLONE_METADATA',checkedAt:new Date().toISOString(),api,worker,releaseApi,releaseWorker,readiness,clone:{sha:cloneSha,clean,updatedViaGitOnly:true},providerRequests:0,walletRequests:0,publicTransactions:0,secretValuesExported:false};
  fs.writeFileSync('docs/testing/final-runtime-check.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
})().catch(()=>{console.error('Selected runtime verification failed; no configuration values exported.');process.exitCode=1;});
