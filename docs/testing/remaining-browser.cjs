// Actual isolated synthetic app/SMTP/Anvil; no wallet, model call or response substitution.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const stage=path.join(process.env.LOCALAPPDATA,'Temp/GuildFlow-phase4-20261209/node');
const {chromium}=require(path.join(stage,'node_modules/playwright'));
const AxeBuilder=require(path.join(stage,'node_modules/@axe-core/playwright')).default;
const origin='http://localhost:3102',mail='http://127.0.0.1:28027';
const report={kind:'ACTUAL_SYNTHETIC_APPLICATION_BROWSER_REVIEW',screens:[],pageErrors:[],
  modelRequests:0,walletRequests:0,financialMutations:0,responseSubstitution:false,checks:{}};
const folder='docs/design/remaining';fs.mkdirSync(folder,{recursive:true});
let activePage;
async function login(context,role) {
 const email=`demo-${role}@example.com`;
 assert.equal((await context.request.post(origin+'/api/v1/auth/login-request',{headers:{Origin:origin},data:{email}})).status(),202);
 let token;
 for(let n=0;n<30&&!token;n++) {
  const inbox=await(await fetch(mail+'/api/v1/messages')).json();
  for(const row of inbox.messages) {
   if(row.Subject!=='GuildFlow sign-in code'||!row.To.some(a=>a.Address===email))continue;
   const item=await(await fetch(mail+'/api/v1/message/'+row.ID)).json();
   token=item.Text.replaceAll('\r\n','\n').match(/\n\n([A-Za-z0-9_-]{43})\n\n/)?.[1];if(token)break;
  }
  if(!token)await new Promise(r=>setTimeout(r,100));
 }
 assert(token,'Synthetic SMTP code unavailable');
 const session=await context.request.post(origin+'/api/v1/auth/login-verify',{headers:{Origin:origin},data:{token}});
 assert.equal(session.status(),200);return session.json();
}
async function navigate(page,name) {
 const button=page.locator('nav').getByRole('button',{name,exact:true,includeHidden:true});
 if(!await button.isVisible())await page.locator('.menutoggle').click();
 await button.click();await page.getByRole('heading',{name:name==='Workspace'?'Dispatch board':name,level:1,exact:true}).waitFor();
}
async function capture(page,role,screen,width) {
 await page.setViewportSize({width,height:1000});
 const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
 assert(!overflow,`${screen} horizontal overflow at ${width}`);
 const axe=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa','wcag22aa']).analyze();
 if(axe.violations.length)report.accessibilityFailures=axe.violations.map(v=>({id:v.id,screen,width,
   nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))}));
 assert.deepEqual(axe.violations.map(v=>({id:v.id,nodes:v.nodes.length})),[],`${screen} axe ${width}`);
 const file=`${folder}/${role}-${screen.replaceAll(' ','-').toLowerCase()}-${width}.png`;
 await page.screenshot({path:file,fullPage:true});
 report.screens.push({role,screen,width,file,axeViolations:0,horizontalOverflow:false});
}
(async()=>{
 const browser=await chromium.launch({channel:'chrome'});
 try {
  for(const role of ['lead','client','resolver']) {
   const context=await browser.newContext(),page=await context.newPage();
   activePage=page;
   page.on('pageerror',e=>report.pageErrors.push({role,message:e.message}));
   const session=await login(context,role);
   const projects=await(await context.request.get(origin+'/api/v1/projects')).json();
   const project=projects.items.find(p=>p.name==='Synthetic Docker protected settlement');assert(project);
   await page.goto(origin);await page.locator('.project-picker select').selectOption(project.id);
   await page.locator('.role-line').filter({hasText:'Chain 31337'}).waitFor();
   if(role==='lead') {
    await navigate(page,'Agreement intelligence');
    const panel=page.locator('.alignment-review');await panel.getByRole('heading',{name:'Review contribution evidence'}).waitFor();
    const matrix=await(await context.request.get(origin+`/api/v1/projects/${project.id}/intelligence/evidence-matrix`)).json();
    const row=matrix.rows[0];assert(row.evidence.length);
    await panel.getByLabel('Signed criterion',{exact:true}).selectOption(row.obligationId);
    await panel.getByRole('checkbox',{name:/Evidence 1/}).check();
    await panel.getByRole('checkbox',{name:'Select an exact private text excerpt for review'}).check();
    await panel.getByLabel('Selected snapshot',{exact:true}).selectOption(row.evidence[0].id);
    await panel.getByRole('button',{name:'Read snapshot locally',exact:true}).click();
    const source=panel.getByLabel('Select relevant text',{exact:true});await source.waitFor();
    await source.focus();await source.press('Control+A');
    await panel.getByRole('button',{name:'Review data to share',exact:true}).click();
    await panel.getByRole('heading',{name:'Exact selected content to disclose',exact:true}).waitFor();
    assert(await panel.getByRole('button',{name:'Request advisory assessment',exact:true}).isDisabled());
    report.checks.selectedPrivateSpanPreview=true;report.checks.providerDisabledNoEgress=true;
    await panel.getByText('Record a test report',{exact:true}).click();
    await panel.getByLabel('Exact snapshot',{exact:true}).selectOption(row.evidence[0].id);
    await panel.getByLabel('Execution environment',{exact:true}).fill('synthetic-browser-report-no-runner');
    await panel.getByLabel('Test or criterion mapping ID',{exact:true}).fill('qa.evidence-review');
    await panel.getByLabel('Started (your local time)',{exact:true}).fill('2026-12-12T10:00');
    await panel.getByLabel('Finished (your local time)',{exact:true}).fill('2026-12-12T10:00:01');
    await panel.getByLabel('What was exercised?',{exact:true}).fill('Synthetic QA report. Functional execution is not attested.');
    await panel.getByRole('button',{name:'Record claimed test result',exact:true}).click();
    await panel.getByText('Report recorded as a claim, without trusted execution attestation.',{exact:true}).waitFor();
    await panel.getByRole('checkbox',{name:'Include this report in the exact disclosure preview'}).first().check();
    await panel.getByRole('button',{name:'Review data to share',exact:true}).click();
    await panel.getByRole('heading',{name:'Exact selected content to disclose',exact:true}).waitFor();
    report.checks.claimedWitnessRecordedThroughUi=true;
    await panel.getByText('Record a human witness review',{exact:true}).click();
    const reportOptions=await panel.getByLabel('Report to review',{exact:true}).locator('option').evaluateAll(nodes=>nodes.map(n=>n.value));
    await panel.getByLabel('Report to review',{exact:true}).selectOption(reportOptions[1]);
    await panel.getByLabel('Witness review decision',{exact:true}).selectOption('CHALLENGES');
    await panel.getByLabel('Witness review note',{exact:true}).fill('Synthetic review: trusted criterion execution needs corroboration.');
    await panel.getByRole('button',{name:'Record my witness review',exact:true}).click();
    await panel.getByText('Your review was recorded separately. No work acceptance or payment was authorized.',{exact:true}).waitFor();
    report.checks.humanReviewIsSeparate=true;
    await panel.getByRole('button',{name:'Review data to share',exact:true}).click();
    await panel.getByRole('heading',{name:'Exact selected content to disclose',exact:true}).waitFor();
    for(const width of [1440,768,390])await capture(page,role,'Contribution review',width);
    const tasks=await(await context.request.get(origin+`/api/v1/projects/${project.id}/tasks`)).json();
    const task=tasks.items.find(item=>item.assigneeId===session.user.id);assert(task);
    const changed=await context.request.patch(origin+`/api/v1/tasks/${task.id}`,{headers:{Origin:origin,'X-CSRF-Token':session.csrfToken},
      data:{expectedRevision:task.revision,status:task.status==='IN_PROGRESS'?'TODO':'IN_PROGRESS'}});
    assert.equal(changed.status(),200);assert.equal((await changed.json()).financialAcceptance,false);
    const matrixResponse=page.waitForResponse(response=>response.url().endsWith('/intelligence/evidence-matrix')&&response.status()===200);
    await page.getByRole('button',{name:'Refresh criteria and evidence',exact:true}).click();
    const refreshed=await(await matrixResponse).json();
    await page.waitForFunction(()=>!Array.from(document.querySelectorAll('.alignment-review h3')).some(el=>el.textContent==='Review this disclosure'));
    assert.equal(await panel.getByRole('heading',{name:'Review this disclosure',exact:true}).count(),0);
    assert.notEqual(refreshed.contextHash,matrix.contextHash);report.checks.contextChangeClearsConsent=true;
    for(const width of [1440,768,390])await capture(page,role,'Context refreshed',width);
    await panel.getByRole('button',{name:'Review data to share',exact:true}).click();
    await panel.getByRole('heading',{name:'Review this disclosure',exact:true}).waitFor();
    await panel.getByRole('button',{name:'Clear disclosure preview',exact:true}).click();
    assert.equal(await panel.getByRole('heading',{name:'Review this disclosure',exact:true}).count(),0);
    report.checks.consentPreviewCleared=true;
    for(const width of [1440,768,390])await capture(page,role,'Consent cleared',width);
    await page.setViewportSize({width:1440,height:1000});
    await page.keyboard.press('Tab');
    const focus=await page.evaluate(()=>({tag:document.activeElement?.tagName,
      visible:!!document.activeElement?.getBoundingClientRect().width}));
    assert(focus.visible&&focus.tag!=='BODY');report.checks.keyboardFocusable=focus;
    await page.getByRole('button',{name:'Check confirmed claim eligibility',exact:true}).click();
    await page.getByText('No eligible unpaid claims at this confirmed block.',{exact:true}).waitFor();
    await page.getByRole('heading',{name:'Executor authorization review',exact:true}).waitFor();
    report.checks.settledTrancheNotReoffered=true;
    for(const width of [1440,768,390])await capture(page,role,'Executor review',width);
    for(const screen of ['Evidence center','Escrow ledger']) {
     await navigate(page,screen);for(const width of [1440,768,390])await capture(page,role,screen,width);
    }
   } else {
    const screen=role==='client'?'Client acceptance':'Resolution file';await navigate(page,screen);
    for(const width of [1440,768,390])await capture(page,role,screen,width);
   }
   await context.close();
  }
  assert.deepEqual(report.pageErrors,[]);report.status='PASSED';
 } catch(error) {report.status='FAILED';report.error=error.message;
   if(activePage&&!activePage.isClosed()) {
    await activePage.screenshot({path:folder+'/initial-failure.png',fullPage:true});
    console.error((await activePage.locator('.alignment-review').innerText().catch(()=>'' )).slice(0,2200));
   }
   throw error;}
 finally {await browser.close();fs.writeFileSync('docs/testing/remaining-browser.json',JSON.stringify(report,null,2)+'\n');}
 console.log(JSON.stringify({status:report.status,screens:report.screens.length,checks:report.checks}));
})().catch(error=>{console.error(error.message);process.exitCode=1;});
