// Actual loopback form preview. Never clicks Save reviewed milestone or submits a proposal.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const stage=path.join(process.env.LOCALAPPDATA,'Temp/GuildFlow-phase4-20261209/node');
const {chromium}=require(path.join(stage,'node_modules/playwright'));
const AxeBuilder=require(path.join(stage,'node_modules/@axe-core/playwright')).default;
const origin='http://localhost:3001',projectId='7ef0a3c1-6cb9-4920-b920-f957b51b782f';
const prefix=origin+'/api/v1/projects/'+projectId;
const submitted=process.argv.includes('--submitted-proposal');
const reportFile=submitted?'docs/testing/option-one-open-proposal.json':'docs/testing/option-one-preview.json';
const report={kind:submitted?'ACTUAL_STORED_ADVISORY_PROPOSAL_READBACK':'ACTUAL_UNSAVED_OPTION_ONE_FORM_PREVIEW',savedByThisRun:false,submittedByThisRun:false,modelCalls:0,walletRequests:0,governanceRequests:[],screens:[],pageErrors:[]};
if(fs.existsSync('docs/testing/option-one-preview.json')&&JSON.parse(fs.readFileSync('docs/testing/option-one-preview.json','utf8')).status==='FAILED'&&!fs.existsSync('docs/testing/option-one-preview-first-failure.json')) fs.copyFileSync('docs/testing/option-one-preview.json','docs/testing/option-one-preview-first-failure.json');
(async()=>{
  const browser=await chromium.launch({channel:'chrome'}), context=await browser.newContext({timezoneId:'Asia/Ho_Chi_Minh'}),page=await context.newPage();
  let session;
  try {
    let ready=false;
    for(let attempt=0;attempt<20&&!ready;attempt++) {
      try {const r=await fetch('http://127.0.0.1:8001/health/ready',{signal:AbortSignal.timeout(1500)});ready=r.ok&&(await r.json()).status==='ready';} catch {}
      if(!ready) await new Promise(r=>setTimeout(r,1000));
    }
    assert(ready,'Actual API/worker must be ready before SMTP authentication');
    const email='aevum-contributor-1-lead-1cd15772413e@example.com';
    assert.equal((await context.request.post(origin+'/api/v1/auth/login-request',{headers:{Origin:origin},data:{email}})).status(),202);
    const inbox=await(await fetch('http://127.0.0.1:28025/api/v1/messages')).json();
    const row=inbox.messages.find(r=>r.Subject==='GuildFlow sign-in code'&&r.To.some(a=>a.Address===email));assert(row);
    const body=await(await fetch('http://127.0.0.1:28025/api/v1/message/'+row.ID)).json();
    const token=body.Text.replaceAll('\r\n','\n').match(/\n\n([A-Za-z0-9_-]{43})\n\n/)?.[1];assert(token);
    const auth=await context.request.post(origin+'/api/v1/auth/login-verify',{headers:{Origin:origin},data:{token}});assert.equal(auth.status(),200);session=await auth.json();
    const before=await(await context.request.get(prefix+'/milestones')).json();
    page.on('pageerror',e=>report.pageErrors.push(e.message));
    page.on('request',r=>{if(['POST','PUT','PATCH','DELETE'].includes(r.method())) report.governanceRequests.push(new URL(r.url()).pathname);});
    await page.goto(origin);
    await page.locator('.project-picker select').selectOption(projectId);
    if(submitted) {
      await page.locator('nav').getByRole('button',{name:'Agreement center',exact:true}).click();
      const proposal=page.locator('details').filter({hasText:'OWNER_APPROVED_OPTION_ONE_PROPOSAL_20261212'}).first();
      await proposal.locator(':scope > summary').click();
      await proposal.getByRole('heading',{name:'Advisory contributor votes',exact:true}).waitFor();
      await proposal.getByText('0 of 3 recorded. Silence is not consent.',{exact:true}).waitFor();
      assert.equal(await proposal.locator('pre').isVisible(),false);
      report.proposalId='86f6ac18-b502-4884-a433-7923c40ee42e';report.proposalStatus='OPEN';report.votes=0;
    } else {
    await page.locator('nav').getByRole('button',{name:'Project & milestones',exact:true}).click();
    const form=page.locator('form').filter({has:page.getByRole('heading',{name:'Define a milestone',exact:true})});
    await form.getByLabel('Milestone title',{exact:true}).fill('DRAFT · awaiting owner review · Mobile onboarding and in-app scheduling');
    await form.getByLabel('Delivery scope',{exact:true}).fill('Separate NEW UNFUNDED milestone: responsive web onboarding and an in-app scheduling prototype. Existing funded scope, criteria, payouts and evidence stay unchanged. No native app, external calendar OAuth, wallet/payment changes or additional resolver acceptance authority.');
    await form.getByLabel('Acceptance criteria',{exact:true}).fill('Client reviews the proposed onboarding sequence/fields; complete/back/retry states preserve input. Calendar displays/selects/confirms synthetic slots, stores UTC, shows timezone and rejects unauthorized/duplicate/conflicting requests. Functional E2E, keyboard/focus review and 390/768/1440 screenshots; retain settlement/evidence regressions. Fields, timezone, collision policy, availability, budget/date/timers still require owner and participant review.');
    await form.getByLabel('Submission deadline (your local time)',{exact:true}).fill('2027-01-16T06:59');
    for(const [label,value,unit] of [['Review period','1','3600'],['Challenge period','1','60'],['Resolution period','1','3600']]) {
      await form.getByLabel(label,{exact:true}).fill(value);
      await form.locator('select[name="'+label.split(' ')[0].toLowerCase()+'Unit"]').selectOption(unit);
    }
    const preparation=JSON.parse(fs.readFileSync('docs/ai/runs/option-one-preparation.json','utf8'));
    for(const allocation of preparation.reviewPlaceholders.allocations) {
      const share=form.locator('.share-row').filter({hasText:allocation.payee});
      await share.getByLabel('Allocation in tUSD8',{exact:true}).fill(String(Number(allocation.units)/1e6));
      await share.getByLabel('Payee share if resolver times out (%)',{exact:true}).fill('50');
    }
    await form.getByRole('button',{name:'Review milestone',exact:true}).click();
    await form.getByRole('button',{name:'Save reviewed milestone',exact:true}).waitFor();
    assert(await form.getByText('This saves an unsigned draft.',{exact:false}).isVisible());
    }
    for(const width of [1440,768,390]) {
      await page.setViewportSize({width,height:900});await page.evaluate(()=>document.fonts.ready);
      const axe=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze();
      const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
      const file=`docs/design/product/option-one-${submitted?'open-proposal':'unsaved-review'}-${width}.png`;
      await page.screenshot({path:file,fullPage:true});
      report.screens.push({width,screenshot:file,overflow,violations:axe.violations.map(v=>({id:v.id,impact:v.impact}))});
      assert(!overflow);assert.deepEqual(axe.violations,[]);
    }
    const after=await(await context.request.get(prefix+'/milestones')).json();assert.deepEqual(after,before);
    assert.deepEqual(report.governanceRequests,[]);assert.deepEqual(report.pageErrors,[]);
    report.milestoneRecordsUnchanged=true;report.status='PASSED';
  } catch(e) {report.status='FAILED';report.error=e.message;process.exitCode=1;}
  finally {
    if(session) await context.request.post(origin+'/api/v1/auth/logout',{headers:{Origin:origin,'X-CSRF-Token':session.csrfToken}});
    await browser.close();fs.writeFileSync(reportFile,JSON.stringify(report,null,2)+'\n');
  }
  console.log(JSON.stringify({status:report.status,screens:report.screens.length,governanceRequests:report.governanceRequests,error:report.error}));
})();
