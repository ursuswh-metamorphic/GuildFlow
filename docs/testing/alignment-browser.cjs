// Actual retained Aevum project, read-only metadata preview. No provider call or job submission.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const stage=path.join(process.env.LOCALAPPDATA,'Temp/GuildFlow-phase4-20261209/node');
const {chromium}=require(path.join(stage,'node_modules/playwright'));
const AxeBuilder=require(path.join(stage,'node_modules/@axe-core/playwright')).default;
const origin='http://localhost:3001',projectId='7ef0a3c1-6cb9-4920-b920-f957b51b782f';
const base=`/api/v1/projects/${projectId}/intelligence`;
const keyboard=process.argv.includes('--keyboard-check');
const saved=keyboard||process.argv.includes('--saved-assessment');
const reportFile=keyboard?'docs/testing/alignment-keyboard.json':saved?'docs/testing/alignment-live-browser.json':'docs/testing/alignment-browser.json';
const report={kind:saved?'ACTUAL_SAVED_METADATA_ASSESSMENT_BROWSER_READBACK':'ACTUAL_METADATA_DISCLOSURE_PREVIEW_BROWSER_REVIEW',projectId,screens:[],pageErrors:[],requests:[],providerCalls:0,submittedJobs:0,walletRequests:0,financialMutations:0,renderInterception:false};
if(fs.existsSync(reportFile)) {
  const old=JSON.parse(fs.readFileSync(reportFile,'utf8'));
  if(old.status==='FAILED') {
    const failures=JSON.parse(fs.readFileSync('docs/testing/alignment-browser-failures.json','utf8'));
    if(!failures.observations.some(item=>item.reason===old.error)) failures.observations.push({stage:'browser journey',result:'FAILED',screens:old.screens.length,reason:old.error});
    fs.writeFileSync('docs/testing/alignment-browser-failures.json',JSON.stringify(failures,null,2)+'\n');
  }
}
(async()=>{
  const browser=await chromium.launch({channel:'chrome'}),context=await browser.newContext(),page=await context.newPage();
  try {
    let ready=false;
    for(let attempt=0;attempt<20&&!ready;attempt++) {
      try {const response=await fetch('http://127.0.0.1:8001/health/ready',{signal:AbortSignal.timeout(1500)});ready=response.ok&&(await response.json()).status==='ready';}catch{}
      if(!ready) await new Promise(resolve=>setTimeout(resolve,1000));
    }
    assert(ready,'API/worker must be ready before authentication');
    const email='aevum-client-1cd15772413e@example.com';
    assert.equal((await context.request.post(origin+'/api/v1/auth/login-request',{headers:{Origin:origin},data:{email}})).status(),202);
    const inbox=await(await fetch('http://127.0.0.1:28025/api/v1/messages')).json();
    const message=inbox.messages.find(r=>r.Subject==='GuildFlow sign-in code'&&r.To.some(t=>t.Address===email));assert(message);
    const mail=await(await fetch('http://127.0.0.1:28025/api/v1/message/'+message.ID)).json();
    const token=mail.Text.replaceAll('\r\n','\n').match(/\n\n([A-Za-z0-9_-]{43})\n\n/)?.[1];assert(token);
    assert.equal((await context.request.post(origin+'/api/v1/auth/login-verify',{headers:{Origin:origin},data:{token}})).status(),200);
    const before=await(await context.request.get(origin+base+'/assessments')).json();assert(Array.isArray(before));
    if(saved){
      const job=before.find(j=>j.id==='3899d4e8-977a-4688-86e7-96409041df9f');assert(job);
      assert.equal(job.status,'SUCCEEDED');assert.equal(job.freshness,'CURRENT');assert.equal(job.trace.requests,1);
      assert.equal(job.result.findings[0].judgement,'INSUFFICIENT_EVIDENCE');
      report.observedActualJob={id:job.id,status:job.status,freshness:job.freshness,requests:1,judgement:job.result.findings[0].judgement};
    }
    const overview=await(await context.request.get(origin+base)).json();assert.equal(overview.providerConfigured,false);
    const matrix=await(await context.request.get(origin+base+'/evidence-matrix')).json();
    const row=matrix.rows.find(r=>r.evidence.some(e=>e.integrity==='VERIFIED_SNAPSHOT_AND_RECORD'));assert(row);
    page.on('pageerror',e=>report.pageErrors.push(e.message));
    page.on('request',r=>{if(['POST','PUT','PATCH','DELETE'].includes(r.method())) report.requests.push(new URL(r.url()).pathname);});
    await page.goto(origin);await page.locator('.project-picker select').selectOption(projectId);
    await page.locator('.role-line').filter({hasText:'Chain 44005'}).waitFor();
    await page.locator('nav').getByRole('button',{name:'Agreement intelligence',exact:true}).click();
    await page.getByRole('heading',{name:'Agreement intelligence',level:1,exact:true}).waitFor();
    const panel=page.locator('section.paper').filter({has:page.getByRole('heading',{name:'Review selected evidence metadata',exact:true})});
    await panel.getByLabel('Signed criterion',{exact:true}).selectOption(row.obligationId);
    await panel.locator('fieldset input:not([disabled])').first().check();
    const disclosureResponse=page.waitForResponse(response=>new URL(response.url()).pathname===base+'/assessments/preview');
    await panel.getByRole('button',{name:'Review data to share',exact:true}).click();
    const disclosure=await(await disclosureResponse).json();
    report.reviewedDisclosure={previewHash:disclosure.previewHash,agreementVersion:disclosure.agreementVersion,
      providerEndpoint:disclosure.providerEndpoint,model:disclosure.model,
      acceptanceCriterion:disclosure.acceptanceCriterion,metadata:disclosure.metadata,
      maximumProviderRequests:disclosure.maximumProviderRequests,privateBytesShared:disclosure.privateBytesShared};
    await panel.getByRole('heading',{name:'Review this disclosure',exact:true}).waitFor();
    await panel.getByLabel('I allow this signed criterion and selected metadata to be sent once to the provider above.',{exact:true}).check();
    assert(await panel.getByRole('button',{name:'Request advisory assessment',exact:true}).isDisabled());
    assert.equal(await panel.locator('pre:visible').count(),0);
    if(saved){
      await panel.getByText('INSUFFICIENT EVIDENCE',{exact:true}).waitFor();
      await panel.getByText('The model did not enumerate a missing-evidence checklist. Review its uncertainty and source records.',{exact:true}).waitFor();
    }
    if(keyboard){
      await panel.getByRole('button',{name:'Review data to share',exact:true}).focus();
      await page.keyboard.press('Tab');
      assert.equal(await page.evaluate(()=>document.activeElement?.textContent),'Inspect exact technical payload');
      await page.keyboard.press('Enter');assert.equal(await panel.locator('pre:visible').count(),1);
      await page.keyboard.press('Enter');assert.equal(await panel.locator('pre:visible').count(),0);
      await page.keyboard.press('Tab');
      assert.equal(await page.evaluate(()=>document.activeElement?.getAttribute('type')),'checkbox');
      await page.keyboard.press('Space');
      assert.equal(await panel.getByLabel('I allow this signed criterion and selected metadata to be sent once to the provider above.',{exact:true}).isChecked(),false);
      await page.keyboard.press('Space');
      await page.keyboard.press('Tab');
      assert.equal(await page.evaluate(()=>document.activeElement?.textContent),'Inspect saved advisory result');
      report.keyboard={technicalInspectionEnterOpenClose:true,consentTabAndSpace:true,disabledSubmissionSkipped:true};
    }
    for(const width of (keyboard?[]:[1440,768,390])) {
      await page.setViewportSize({width,height:1000});await page.evaluate(()=>document.fonts.ready);
      const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
      const axe=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze();
      const violations=axe.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,failureSummary:n.failureSummary}))}));
      const file=`docs/design/product/${saved?'metadata-assessment':'metadata-disclosure'}-${width}.png`;
      await panel.screenshot({path:file});
      report.screens.push({width,file,scope:'Actual authenticated disclosure component',overflow,violations});
      assert.equal(overflow,false);assert.equal(violations.length,0);
    }
    await panel.locator('fieldset input:checked').first().focus();
    await page.keyboard.press('Space');
    assert.equal(await panel.getByRole('heading',{name:'Review this disclosure',exact:true}).count(),0);
    assert(await panel.getByRole('button',{name:'Review data to share',exact:true}).isDisabled());
    report.selectionChangeClearsConsent=true;
    report.selectionSpaceClearsConsent=true;
    const after=await(await context.request.get(origin+base+'/assessments')).json();assert.deepEqual(after,before);
    assert.deepEqual([...new Set(report.requests)],[base+'/assessments/preview']);
    assert.equal(report.pageErrors.length,0);report.status='PASSED';
  } catch(error) {
    report.observedHeadings=await page.getByRole('heading').allTextContents();
    report.status='FAILED';report.error=error.message;process.exitCode=1;
  } finally {
    fs.writeFileSync(reportFile,JSON.stringify(report,null,2)+'\n');
    await context.close();await browser.close();console.log(JSON.stringify({status:report.status,screens:report.screens.length,pageErrors:report.pageErrors.length,error:report.error}));
  }
})().catch(()=>{console.error('Browser review failed; credentials suppressed');process.exitCode=1});
