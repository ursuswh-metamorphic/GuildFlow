// Real loopback application records only. No render intercepts, model calls or wallet provider.
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const stage=path.join(process.env.LOCALAPPDATA,'Temp/GuildFlow-phase4-20261209/node');
const {chromium}=require(path.join(stage,'node_modules/playwright'));
const AxeBuilder=require(path.join(stage,'node_modules/@axe-core/playwright')).default;
const product=process.argv.includes('--product-review');
const aevum=product||process.argv.includes('--aevum-readonly');
const reportFile=product?'docs/testing/product-browser.json':aevum?'docs/testing/final-aevum-product-browser.json':'docs/testing/final-product-browser.json';
const out=product?'docs/design/product':'docs/design/release';fs.mkdirSync(out,{recursive:true});
const report={kind:'ACTUAL_AUTHENTICATED_APPLICATION_BROWSER_REVIEW',screens:[],pageErrors:[],modelCalls:0,walletRequests:0,financialMutations:0,renderInterception:false};
async function login(context,origin,mailpit,email) {
  const headers={Origin:origin};
  const anonymous=await context.request.get(origin+'/api/v1/me');assert.equal(anonymous.status(),401);
  assert.equal((await context.request.post(origin+'/api/v1/auth/login-request',{headers,data:{email}})).status(),202);
  let token;
  for(let n=0;n<30&&!token;n++) {
    const inbox=await (await fetch(mailpit+'/api/v1/messages')).json();
    for(const row of inbox.messages) {
      if(row.Subject!=='GuildFlow sign-in code'||!row.To.some(a=>a.Address.toLowerCase()===email)) continue;
      const body=await(await fetch(mailpit+'/api/v1/message/'+row.ID)).json();
      token=body.Text.replaceAll('\r\n','\n').match(/\n\n([A-Za-z0-9_-]{43})\n\n/)?.[1];
      if(token) break;
    }
    if(!token) await new Promise(r=>setTimeout(r,100));
  }
  assert(token,'Actual local SMTP login unavailable');
  const verified=await context.request.post(origin+'/api/v1/auth/login-verify',{headers,data:{token}});
  assert.equal(verified.status(),200);return verified.json();
}
(async()=>{
  const browser=await chromium.launch({channel:'chrome'});
  try {
    for(const role of (aevum?['client']:process.argv.includes('--intelligence-only')?['lead']:['lead','client','resolver'])) {
      const context=await browser.newContext(), page=await context.newPage();
      const origin=aevum?'http://localhost:3001':'http://localhost:3100';
      const session=await login(context,origin,aevum?'http://127.0.0.1:28025':'http://127.0.0.1:28026',aevum?'aevum-client-1cd15772413e@example.com':`demo-${role}@example.com`);
      try {
        page.on('pageerror',e=>report.pageErrors.push({role,message:e.message}));
        const projects=await(await context.request.get(origin+'/api/v1/projects')).json();
        const project=projects.items.find(p=>aevum?p.id==='7ef0a3c1-6cb9-4920-b920-f957b51b782f':p.name==='Synthetic Docker protected settlement');assert(project);
        await page.goto(origin);
        await page.locator('.project-picker select').selectOption(project.id);
        await page.locator('.role-line').filter({hasText:aevum?'Chain 44005':'Chain 31337'}).waitFor();
        const names=aevum?['Agreement intelligence','Evidence center','Escrow ledger']:process.argv.includes('--intelligence-only')?['Agreement intelligence']:role==='lead'?['Workspace','Project & milestones','Agreement center','Evidence center','Escrow ledger','Resolution file','Agreement intelligence','Settings & integrations']:
          role==='client'?['Client acceptance']:['Resolution file'];
        for(const name of names) {
          const target=page.locator('nav').getByRole('button',{name,exact:true,includeHidden:true});
          await target.waitFor({state:'attached'});
          if(!await target.isVisible()) {
            await page.locator('.menutoggle').click();
            assert.equal(await page.locator('.menutoggle').getAttribute('aria-expanded'),'true');
          }
          await target.click();
          await page.getByRole('heading',{name:name==='Workspace'?'Dispatch board':name,level:1,exact:true}).waitFor();
          if(name==='Agreement intelligence') {
            const intelligence=await(await context.request.get(origin+`/api/v1/projects/${project.id}/intelligence`)).json();
            await page.getByLabel(/^Negotiation issue/).selectOption(aevum?'eb4e2bc8-d3fc-4b06-85ac-e64b4f4ccf74':intelligence.issues[0].id);
            if(product) {
              const job=intelligence.analyses.find(j=>j.issueId==='eb4e2bc8-d3fc-4b06-85ac-e64b4f4ccf74');
              report.actualAnalysis={id:job.id,status:job.status,promptVersion:job.promptVersion,requests:job.trace.requests};
              if(job.status==='SUCCEEDED'&&fs.existsSync('docs/ai/runs/option-one-governance.json')) {
                const current=await context.request.get(origin+`/api/v1/intelligence/analyses/${job.id}/freshness`);
                assert.equal(current.status(),200);report.actualAnalysis.freshness=await current.json();
                assert.equal(report.actualAnalysis.freshness.state,'STALE');
                await page.getByText('Project context changed. Refresh and request a new analysis before acting.',{exact:true}).waitFor();
              }
              if(job.status==='FAILED'&&job.errorCode==='CONTEXT_LIMIT') {
                await page.getByText('Analysis stopped before the next model request exceeded its input or output budget.',{exact:false}).waitFor();
              } else if(job.status==='SUCCEEDED') {
                await page.getByRole('heading',{name:'Candidate requirements',exact:true}).waitFor();
              } else throw Error('Expected the actual retained failed or successful project job');
            } else if(aevum) await page.getByText('The project context exceeded a model input limit.',{exact:false}).waitFor();
            await page.getByRole('button',{name:'Check confirmed claim eligibility',exact:true}).click();
            await page.getByText('No eligible unpaid claims at this confirmed block.',{exact:true}).waitFor();
            assert(await page.getByRole('button',{name:'Analyze scope and impacts',exact:true}).isDisabled());
          }
          for(const width of [1440,768,390]) {
            await page.setViewportSize({width,height:900});
            await page.evaluate(()=>document.fonts.ready);
            await page.keyboard.press('Tab');
            const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
            const axe=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze();
            const violations=axe.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.length,details:v.nodes.map(n=>({target:n.target,html:n.html,failureSummary:n.failureSummary}))}));
            const file=`${out}/${aevum?'aevum-':''}${role}-${name.toLowerCase().replace(/[^a-z]+/g,'-')}-${width}.png`;
            await page.screenshot({path:file,fullPage:true});
            report.screens.push({role,name,width,chainId:aevum?44005:31337,source:aevum?(report.actualAnalysis?.status==='SUCCEEDED'?'ACTUAL_AEVUM_RECORDS_SUCCEEDED_MODEL_JOB':'ACTUAL_AEVUM_RECORDS_FAILED_MODEL_JOB'):'ACTUAL_SCRIPTED_SYNTHETIC_DOCKER_RECORDS',screenshot:file,overflow,violations});
            assert.equal(overflow,false,`${role}/${name}/${width} overflow`);
            assert.deepEqual(violations,[],`${role}/${name}/${width} accessibility`);
          }
        }
      } catch(error) {
        await page.screenshot({path:out+(aevum?'/aevum-actual-ui-failure.png':'/actual-ui-failure.png'),fullPage:true});
        report.failureHeadings=await page.getByRole('heading').allTextContents();
        report.failureLabels=await page.locator('label').allTextContents();
        report.failureAlerts=await page.getByRole('alert').allTextContents();
        throw error;
      } finally {
        await context.request.post(origin+'/api/v1/auth/logout',{headers:{Origin:origin,'X-CSRF-Token':session.csrfToken}});
        await context.close();
      }
    }
    assert.deepEqual(report.pageErrors,[]);
    report.status='PASSED';
  } catch(error) {report.status='FAILED';report.error=error.message;process.exitCode=1;}
  finally {await browser.close();fs.writeFileSync(reportFile,JSON.stringify(report,null,2)+'\n');}
  console.log(JSON.stringify({status:report.status,screens:report.screens.length,pageErrors:report.pageErrors,error:report.error}));
})();
