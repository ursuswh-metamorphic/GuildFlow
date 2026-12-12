// Reuse the reviewed actual browser helpers; stop only this new labelled synthetic API.
const fs=require('node:fs');
const source=fs.readFileSync('docs/testing/remaining-browser.cjs','utf8').split('(async()=>{')[0]
  .replaceAll('localhost:3102','localhost:3112').replaceAll('127.0.0.1:28027','127.0.0.1:28037')
  .replaceAll('docs/design/remaining','docs/design/remaining-outage');
const scenario=`
return (async()=>{
 const {execFileSync}=require('node:child_process');
 const name='guildflow-remaining-clean-api-1';
 const metadata=JSON.parse(execFileSync('docker',['inspect',name],{encoding:'utf8'}))[0];
 assert.equal(metadata.Config.Labels['com.docker.compose.project'],'guildflow-remaining-clean');
 const browser=await chromium.launch({channel:'chrome'});
 try {
  const context=await browser.newContext(),page=await context.newPage();
  await login(context,'lead');
  const projects=await(await context.request.get(origin+'/api/v1/projects')).json();
  const project=projects.items.find(p=>p.name==='Synthetic Docker protected settlement');assert(project);
  await page.goto(origin);await page.locator('.project-picker select').selectOption(project.id);
  await page.locator('.role-line').filter({hasText:'Chain 31337'}).waitFor();
  await navigate(page,'Agreement intelligence');
  await page.getByRole('button',{name:'Refresh criteria and evidence',exact:true}).waitFor();
  execFileSync('docker',['stop',name],{stdio:'pipe'});
  const unavailable=page.waitForResponse(r=>r.url().endsWith('/intelligence/evidence-matrix')&&r.status()===503,{timeout:60000});
  await page.getByRole('button',{name:'Refresh criteria and evidence',exact:true}).click();
  await unavailable;
  const alert=page.getByRole('alert').filter({hasText:'The API is unavailable.'});
  await alert.first().waitFor({timeout:60000});
  report.checks.actualServiceUnavailable=await alert.first().innerText();
  for(const width of [1440,768,390])await capture(page,'lead','Service unavailable',width);
  execFileSync('docker',['start',name],{stdio:'pipe'});
  let ready=false;
  for(let n=0;n<60&&!ready;n++) {
   ready=await fetch('http://127.0.0.1:8112/health/ready').then(r=>r.ok).catch(()=>false);
   if(!ready)await new Promise(r=>setTimeout(r,500));
  }
  assert(ready,'Synthetic API did not recover');
  const recovered=page.waitForResponse(r=>r.url().endsWith('/intelligence/evidence-matrix')&&r.status()===200);
  await page.getByRole('button',{name:'Refresh criteria and evidence',exact:true}).click();
  await recovered;
  await page.getByRole('heading',{name:'Review contribution evidence',exact:true}).waitFor();
  await page.waitForFunction(()=>!Array.from(document.querySelectorAll('[role=alert]')).some(e=>e.textContent.includes('API is unavailable')));
  report.checks.actualServiceRecovered=true;
  const guest=await browser.newContext();
  assert.equal((await guest.request.get(origin+'/api/v1/projects/'+project.id)).status(),401);
  report.checks.unauthenticatedProjectDenied=true;await guest.close();
  for(const width of [1440,768,390])await capture(page,'lead','Service recovered',width);
  report.status='PASSED';
 } catch(error) {report.status='FAILED';report.error=error.message;throw error;}
 finally {
  execFileSync('docker',['start',name],{stdio:'pipe'});
  await browser.close();
  fs.writeFileSync('docs/testing/remaining-outage-browser.json',JSON.stringify(report,null,2)+'\\n');
 }
 console.log(JSON.stringify({status:report.status,screens:report.screens.length,checks:report.checks}));
})().catch(error=>{console.error(error.message);process.exitCode=1;});`;
new Function('require',source+scenario)(require);
