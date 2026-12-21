import { chromium, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import {mkdirSync,writeFileSync} from 'node:fs';
const root=process.env.GF_VISUAL24 ? "docs/design/redesign-v2.4/regression" : process.env.GF_VISUAL23 ? "docs/design/redesign-v2.3/regression" : "docs/design/redesign-v2.2";
const phase=process.argv[2] || "ci";
if(!/^[a-z0-9-]+$/.test(phase)) throw Error("Invalid capture folder");
const stress=phase.includes("stress");
const baseline=phase.startsWith("base");
const widths=[320,360,390,430,768,1024,1440];
const metrics=[];
async function measure(page,width,goal,action){
 await page.setViewportSize({width,height:width<768?740:900});
 await page.evaluate(()=>{scrollTo(0,0);window.peak=0;window.onscroll=()=>window.peak=Math.max(window.peak,scrollY)});
 let count=0,latency=[];
 const start=performance.now();
 const act=async p=>{count++;let t=performance.now();await p;await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>r())));latency.push(Math.round(performance.now()-t))};
 let failure;try{await action(act)}catch(error){failure=error}
 metrics.push({goal,width,count,completed:!failure,error:failure?.message.slice(0,140),ms:Math.round(performance.now()-start),peak:await page.evaluate(()=>Math.max(window.peak,scrollY)),latency});
 writeFileSync(root+"/benchmarks/"+phase+"-actions.json",JSON.stringify(metrics,null,2));if(failure)throw failure;
}
const out=phase==="ci"?"test-results/roles":root+"/screenshots/"+phase;
mkdirSync(out,{recursive:true});
const b=await chromium.launch({channel:process.env.CI?undefined:"chrome"});
try{
const id="11111111-1111-4111-8111-111111111111";
const addr=n=>"0x"+String(n).repeat(40);
const parties=["CLIENT","CONTRIBUTOR","RESOLVER"].map((role,i)=>({role,userId:"u"+i,walletAddress:addr(i+1)}));
const project={id,name:"Northstar launch · Synthetic",status:"ACTIVE",chainId:44005,token:"0x456569838f1d43009a91eba4263147afd7233483",leadUserId:"u1",activeVersion:"2",parties};
const milestoneId=stress?"0x"+"a".repeat(64):"M1",tranches=["SUBMITTED","DISPUTED","SETTLED"].map((state,i)=>({state,payee:addr(i+4),amount:["1500000","300000","1200000"][i],paid:i===2?"1200000":"0",refunded:"0",disputedAt:i===1?"1800000000":"0",reasonHash:"0x01",fallbackPayeeBps:5000}));
const summary={budget:"3000000",paid:"1200000",refunded:"0",outstanding:"1800000"};
const milestone={milestoneId,title:"Delivery",version:"2",...summary,tranches,reviewSeconds:"3600",resolutionSeconds:"3600",challengeSeconds:"60"};
if(stress){
  project.name="Synthetic "+"Northstar".repeat(30);
  for(const t of tranches){t.amount+="0".repeat(30);if(t.paid!=="0")t.paid+="0".repeat(30);}
  for(const k of ["budget","paid","outstanding"])milestone[k]=summary[k]+="0".repeat(30);
}
const settlement={chainId:44005,token:project.token,escrow:addr(7),blockHash:"0x"+"8".repeat(64),confirmedBlock:"81",summary,milestones:[milestone]};
const record={summary:"Delivery · PR #42"+(stress?"e".repeat(156):""),verificationLevel:"SOURCE_VERIFIED",taskId:"t1",milestoneId,contributor:addr(4),sourceType:"GITHUB_PR",sourceId:"42"};
const versions=["2","1"].map(version=>({
 id:"a"+version,version,status:version==="2"?"ACTIVE":"SUPERSEDED", signatures:parties,
 manifest:{title:"Northstar delivery",scope:version==="2"?"Deliver the export and column dictionary.":"Deliver the export.",acceptanceCriteria:"Match the agreed schema.",milestones:[]}
}));
mkdirSync(root+"/benchmarks",{recursive:true});
const results=[];
const decisionHash="0x"+"d".repeat(64);
if(stress){
 milestone.client=addr(1);
 for(const version of versions){
  const m={...milestone,scope:"Public fields only "+"Schema".repeat(60),acceptanceCriteria:"Check column names",
    submissionDeadline:version.version==="2"?"1810000000":"1800000000",token:project.token,
    allocations:tranches.map(({payee,amount,fallbackPayeeBps})=>({payee,amount,fallbackPayeeBps}))};
  Object.assign(version.manifest,{client:addr(1),contributors:[addr(4),addr(5),addr(6)],resolver:addr(3),signDeadline:"1790000000",milestones:[m]});
  version.signatures=[{signer:addr(1)}];
 }
}
for(const role of (process.env.CASE_ONLY ? ["RESOLVER"] : ["landing","CLIENT","RESOLVER"])){
const ctx=await b.newContext({viewport:{width:1440,height:900},reducedMotion:"reduce"});

if(role==="CLIENT"&&phase!=="ci"&&!stress&&!process.env.PROBE_ONLY)await ctx.tracing.start({screenshots:false,snapshots:true});
const page=await ctx.newPage();page.setDefaultTimeout(9000);const errors=[];page.on("pageerror",e=>{errors.push(e.message);console.error(e.message)});
let attempted=false,complete=false,stale=false,revised=false;
await page.route("**/api/v1/**",route=>{
 const req=route.request(),name=new URL(req.url()).pathname.split("/").pop();
 if(role==="landing")return route.fulfill({status:401,json:{}});
 if(req.method()!=="GET"){
 if(role==="RESOLVER" && name==="decision-draft"){
  expect(req.postDataJSON()).toMatchObject({payee:addr(5),milestoneId,awardPayeeUnits:"100000",evidenceIds:["42"]});
  return route.fulfill({json:{hash:decisionHash}});
 }
 if(role==="RESOLVER" && name==="tx-intents"){
  expect(req.postDataJSON()).toEqual({action:"RESOLVE",payee:addr(5),milestoneId,awardPayeeUnits:"100000",decisionHash});
  attempted=true;return route.fulfill({status:503,json:{message:"Synthetic RPC unavailable"}});
 }
 if(name!=="tx-intents" ||req.postDataJSON().action!=="ACCEPT")errors.push("unexpected mutation");
 attempted=true;return route.fulfill({status:503,json:{message:"Synthetic RPC unavailable"}});
 }
 const json={"execution-reviews":[],assessments:[],witnesses:[],agreements:{items:versions},intelligence:{events:[{id:"e",participantId:"u0",sequence:1,baseVersion:"2",observedAt:"2026-12-18T00:00:00Z",message:"Export public fields only"}],issues:[],analyses:[],providerConfigured:false,nextSequence:2},"evidence-matrix":{rows:[]},me:{user:{id:parties.find(p=>p.role===role).userId,email:"synthetic@example.com",displayName:role==="CLIENT"?"Lin":"Ren"},wallets:[],csrfToken:"synthetic"},projects:{items:[project]},[id]:project,settlement:complete?{...settlement,milestones:[{...milestone,tranches:tranches.map(t=>({...t,submittedAt:"1800000000",submissionRoot:"0x"+"b".repeat(64)}))}]}:settlement,proposals:{items:[{id:"change",rationale:"Review export criteria",status:"OPEN",type:"AMENDMENT",baseVersion:"2",votes:[],electorate:["u1"],changes:{scope:"Export public fields only",milestones:[]}}]},milestones:{items:[{milestone}]},sync:{status:stale?"UNINDEXED":"CURRENT",confirmedThrough:"81",missingManifestVersions:[],reorgCount:0},disputes:{items:[{milestoneId,tranche:tranches[1]}]},evidence:{items:[{id:"42",record,acceptance:"ON_CHAIN_SUBMISSION_FACT_SEPARATE"}]}}[name]||{items:[]};
 if(stress && name==="milestones")Object.assign(json.items[0],{id:"m1",revision:1});
 if(stress && name==="freshness")return route.fulfill({json:{analysisId:revised?"revision":"saved",state:"CURRENT",actionable:true}});
 if(stress && name==="intelligence"){
  json.issues=[{id:"scope",title:"Public or private export?"}];
  json.events[0].issueId="scope";json.events[0].message="Only public fields please.";
  json.analyses=[{id:revised?"revision":"saved",status:"SUCCEEDED",issueId:"scope",baseVersion:"2",sequence:2,
    result:{analysis:{requirements:[{id:"R1",statement:"Share a public export",classification:"UNCERTAIN",citations:[{sourceId:"event:e",quote:"Only public fields please.",start:0,end:26}],uncertainties:[]}],questions:[revised?"Who approves the fields?":"Which fields are public?"],scope:{label:"UNCERTAIN",explanation:"The field list is missing.",agreementCitations:[]},relations:[]},
    grounding:{assessments:[]},impacts:[],when:{decision:"ASK",explanation:"Clarify the scope."}}}];
 }
 if(stress && name==="proposals")json.items.push({...json.items[0],id:"other",rationale:"Alternate scope",changes:{scope:"Include date only"}});
 return route.fulfill({json});
});
await page.goto((phase==="before" || baseline)?"http://127.0.0.1:3198":"http://127.0.0.1:3197");
async function take(name){
 if(process.env.PROBE_ONLY)return;
 for(const width of [1440,1024,768,430,390,360,320]){
 await page.setViewportSize({width,height:width===390?844:900});
 await page.evaluate(async()=>{await document.fonts.ready;scrollTo(0,0)});
 if(name==="preview")await page.locator(".split-preview").evaluate(el=>el.scrollIntoView({block:"center"}));
 if(name==="terms")await page.getByText("Modified · Delivery",{exact:true}).first().evaluate(el=>el.scrollIntoView({block:"start"}));
 if(name==="questions")await page.locator(".negotiation").evaluate(el=>el.scrollIntoView({block:"start"}));
 await page.screenshot({path:out+"/"+name+"-"+width+".png"});
 if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))errors.push(name+" overflow "+width);
 if(!baseline && await page.locator(".keyline").count()){
   const markers=await page.locator(".keyline").first().evaluate(el=>
     [...el.querySelectorAll("span")].filter(s=>getComputedStyle(s,"::before").content!=="none")
       .map(s=>s.parentElement===el));
   expect(markers).toEqual([true,true,true,true]);
 }
 if(!baseline && name==="client-home")await expect(page.locator(".dispatch-desk .priority .exact-units").first()).toBeVisible();
 const clipped=await page.locator(".record-state *").evaluateAll(nodes=>nodes.some(el=>el.clientWidth>0 && el.scrollWidth>el.clientWidth+1));
 if(clipped)errors.push(name+" clipped status "+width);
 let audit=await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze();
 for(const v of audit.violations)errors.push([name,width,v.id,v.nodes[0].target]);
 }
 await page.setViewportSize({width:1440,height:900});
}
if(role==="landing"){await page.locator("h1").first().waitFor();await take("landing")}
else{
await page.locator(".project-picker select").selectOption(id);await page.locator(".sync-state").waitFor();
const nav=name=>page.getByRole("navigation",{name:"Workspace"}).getByRole("button",{name,exact:true}).click();
if(role==="CLIENT"){
await take("client-home");
if(["base","after"].includes(phase)){
  for(const width of [1440,1024,768,430,390,360,320]){
    await page.setViewportSize({width,height:900});
    for(const [label,detail] of [
      ["Project & milestones",/Delivery · revision/],
      ["Agreement intelligence",/Discussion history/],
      ["Agreement center",/Compare v1 and v2/],
      ["Evidence center",/Delivery · PR #42/],
      ["Escrow ledger",/Token and escrow/],
      ["Workspace",/Token and escrow/],
    ]){
      const start=performance.now();
      const menuButton=page.getByRole("button",{name:/Menu/});
      const mobile=await menuButton.isVisible();
      const shortcut=page.locator(".journey").getByTitle(label,{exact:true});
      const direct=await shortcut.isVisible();
      if(direct)await shortcut.click();
      else {if(mobile)await menuButton.click();await nav(label);}
      const target=page.locator("summary,button.record").filter({hasText:detail}).first();
      await target.click();
      if(label==="Evidence center"){
        await expect(page.getByRole("dialog")).toBeVisible();
        await page.keyboard.press("Escape");
      }else await expect(target.locator("..")).toHaveAttribute("open","");
      results.push({width,label,clicks:mobile&&!direct?3:2,ms:Math.round(performance.now()-start)});
      if(label==="Agreement center"){
        await expect(page.locator(".diff").first()).toBeVisible();
        if(phase==="after"){
          await page.getByLabel("Compare with").selectOption("a1");
          await expect(page.getByText("Compare v2 and v1",{exact:true})).toBeVisible();
          await expect(page.locator(".role-line")).toContainText("Active version · v2");
        }
        if(width===1440)await take("comparison");
      }
    }
  }
  writeFileSync(root+"/benchmarks/"+phase+"-workflow.json",JSON.stringify(results,null,2));
  await page.setViewportSize({width:1440,height:900});
}

await page.setViewportSize({width:390,height:844});
const menu=page.getByRole("button",{name:/Menu/});
await menu.press("Enter");
await expect(menu).toHaveAttribute("aria-expanded","true");
await page.keyboard.press("Escape");
await expect(menu).toBeFocused();
await expect(menu).toHaveAttribute("aria-expanded","false");
await page.setViewportSize({width:1440,height:900});
await nav("Evidence center");await page.getByText(record.summary,{exact:true}).first().click();
await page.getByText(/Download authorized snapshot/).waitFor();await take("proof");
await page.keyboard.press("Escape");await expect(page.getByText(record.summary,{exact:true}).first().locator("..").locator("..")).toBeFocused();await nav("Client acceptance");await take("client");await expect(page.getByRole("button",{name:"Inspect evidence",exact:true})).toBeVisible();
const review=page.getByText("Review acceptance",{exact:true});
await expect(review).toBeDisabled();
complete=true;
await page.getByRole("button",{name:"Refresh",exact:true}).click();
await expect(review).toBeEnabled();
await take("client-ready");
await review.click();await expect(page.getByText("Synthetic RPC unavailable").first()).toBeVisible();expect(attempted).toBe(true);
await nav("Agreement center");if(stress){
 const signer=page.getByText(baseline ? "Signer records · 1 of 5" : "Signer history · 1 of 5 records available here",{exact:true}).first();
 await signer.click();await expect(signer.locator("..")).toContainText("No signature in this record");
 await page.getByText("Compare v1 and v2",{exact:true}).click();
 if(!await page.getByText("Submit by",{exact:true}).first().isVisible())await page.getByText("Modified · Delivery",{exact:true}).first().click();
 await expect(page.getByText("Submit by",{exact:true}).first()).toBeVisible();
 await take("terms");
 await expect(page.locator("summary").filter({hasText:"AMENDMENT · OPEN"})).toHaveCount(2);
}
await page.locator("summary").filter({hasText:"AMENDMENT · OPEN"}).first().click();
await expect(page.getByText("Export public fields only",{exact:true})).toBeVisible();
await take("proposal");
if(stress){
 for(const w of widths){
  if(process.env.FRESH || phase.includes("fresh")){
   await page.reload();
   await page.locator(".project-picker select").selectOption(id);
   await page.locator(".sync-state").waitFor();
  }
  await nav("Agreement intelligence");
  await page.locator(".intelligence-discussion select").first().waitFor();
  await measure(page,w,"Clarify from source",async act=>{
   const pick=page.locator(".intelligence-discussion select").first();
   expect(await pick.inputValue()).toBe("");
   await act(pick.selectOption("scope"));
   const quote=page.locator("blockquote").filter({hasText:"Only public fields please."}).first();
   await page.getByRole("button",{name:"Draft question"}).waitFor();
   const inline=await quote.isVisible();
   console.log("source",w,inline?"inline":"disclosure");
   if(!inline)await act(page.getByText(/^Source 1: Discussion event/).first().click());
   await quote.scrollIntoViewIfNeeded();
   await expect(quote).toBeInViewport();
   await act(page.getByRole("button",{name:"Draft question"}).press("Enter"));
   await expect(page.locator("textarea[name=message]")).toHaveValue(/Which fields/);
  });
  await page.setViewportSize({width:1440,height:900});await nav("Agreement center");
  await measure(page,w,"Find changed deadline",async act=>{
    const changes=page.getByText("Modified · Delivery",{exact:true}).first();
    if(!await changes.isVisible())await act(page.getByText("Compare v1 and v2",{exact:true}).click());
    if(!await page.getByText("Submit by",{exact:true}).first().isVisible())await act(changes.click());
    const change=page.getByText("Submit by",{exact:true}).first().locator("..");
    for(const epoch of [1800000000,1810000000]){
      const iso=new Date(epoch*1000).toISOString();
      const date=change.getByText(baseline?iso:iso.replace("T"," ").replace(".000Z"," UTC"),{exact:true});
      await date.scrollIntoViewIfNeeded();
      await expect(date).toBeInViewport({ratio:0.95});
    }
  });
  await page.setViewportSize({width:1440,height:900});
 }
 await nav("Agreement intelligence");
 await page.locator(".intelligence-discussion select").first().selectOption("scope");
 const message=page.locator("textarea[name=message]");
 await message.fill("Existing draft.");
 const draft=page.getByRole("button",{name:"Draft question"});
 await draft.press("Enter");await expect(message).toBeFocused();
 await expect(message).toHaveValue(/^Existing draft\.\n.*Which fields are public\?$/);
 await expect(draft).toBeDisabled();await take("questions");
 if(!baseline){
   await page.locator(".decision-item a").first().press("Enter");
   await expect(page.locator("#candidate-0")).toBeFocused();
   await page.setViewportSize({width:390,height:440});
   await message.focus();
   await expect(message).toBeInViewport();
   await page.screenshot({path:out+"/composer-390.png"});
   revised=true;
   await page.getByRole("button",{name:"Check for updates"}).click();
   await expect(page.getByText("Who approves the fields?",{exact:true}).first()).toBeVisible();
   await expect(draft).toBeDisabled();
   await page.getByRole("button",{name:"Post to discussion"}).click();
   await expect(page.getByText("Review the changed context before posting.",{exact:true})).toBeVisible();
   await expect(message).toHaveValue(/Existing draft.*\n.*Which fields/);
   page.once("dialog",dialog=>dialog.dismiss());
   await page.locator(".intelligence-discussion select").first().selectOption("");
   await expect(message).toHaveValue(/Which fields/);
   await page.getByRole("button",{name:"Keep as my manual draft"}).click();
   await expect(draft).toBeEnabled();
   console.log("Revised suggestion blocked until manual recovery");
   await page.setViewportSize({width:1440,height:900});
 }
}
stale=true;await page.getByRole("button",{name:"Refresh",exact:true}).click();await expect(page.locator(".sync-state")).toContainText("UNINDEXED");
}else{await expect(page.getByRole("button",{name:"Client acceptance",exact:true})).toHaveCount(0);await nav("Resolution file");await page.getByText(/^DISPUTED(?: ·|$)/).first().waitFor();await take("resolver");
const share=page.locator("select[name=case]");
await expect(share).toContainText(milestoneId+" · v2");
{
await page.setViewportSize({width:320,height:900});
await share.selectOption({index:1});
const award=page.locator("input[name=award][inputmode=decimal]");
await expect(award).toHaveValue("");
await page.locator("input[name=citation]").check();
if(!stress){
 for(const [value,expected] of [["0","Client refund 0.3"],["0.1","Client refund 0.2"],["0.4","exceeds"]]){
 await award.fill(value);await expect(page.locator(".split-preview")).toContainText(expected);
 }
}
await award.fill("0.1");
if(!phase.startsWith("base")){
 for(const width of [320,360,390,430]){
  await page.setViewportSize({width,height:800});
  await award.evaluate(el=>el.scrollIntoView({block:"center"}));
  await award.focus();
  await page.setViewportSize({width,height:440});
  await page.waitForTimeout(200);
  const bounds=await page.locator("input[name=award][inputmode=decimal],.split-preview").evaluateAll(es=>es.map(e=>[e.getBoundingClientRect().top,e.getBoundingClientRect().bottom]));
  if(!bounds.every(([a,b])=>a>=0&&b<=440))errors.push(["occlusion",width,bounds]);
  await page.screenshot({path:out+"/keyboard-"+width+".png"});
 }
}
await take("preview");
await share.selectOption("");await expect(award).toHaveCount(0);
await share.selectOption({index:1});await expect(award).toHaveValue("");
await expect(page.locator("input[name=citation]")).not.toBeChecked();
const form=page.locator("form:has(select[name=case])");
if(!stress){
 await share.selectOption("");
 for(const w of widths){
  await measure(page,w,"Record and check decision",async act=>{
   if(!await share.inputValue())await act(share.selectOption({index:1}));
   await act(page.locator("input[name=citation]").check());
   await act(award.fill("0.1"));
   await act(form.locator("textarea[name=rationale]").fill("Compare the public export."));
   const confirmed=page.waitForEvent("dialog").then(dialog=>act(dialog.accept()));
   await act(form.locator("button[type=submit]").click());await confirmed;
   await act(page.getByRole("button",{name:"Check transaction details"}).click());
   await expect(page.getByRole("dialog")).toContainText("Synthetic RPC unavailable");
  });
  await page.keyboard.press("Escape");await page.setViewportSize({width:1440,height:900});
  await nav("Evidence center");await nav("Resolution file");
 }
}
await share.selectOption({index:1});await page.locator("input[name=citation]").check();await award.fill("0.1");
await form.locator("textarea[name=rationale]").fill("Signed criteria compared with the submitted export.");
page.once("dialog",dialog=>dialog.accept());
await form.locator("button[type=submit]").click();
await expect(page.getByRole("dialog")).toContainText("Evidence cited · 1");
await expect(page.getByRole("dialog")).toContainText(record.summary);
await page.getByRole("button",{name:"Check transaction details"}).click();
await expect(page.getByRole("dialog")).toContainText("Synthetic RPC unavailable");
expect(attempted).toBe(true);
}}
}
if(role==="CLIENT"&&phase!=="ci"&&!stress&&!process.env.PROBE_ONLY)await ctx.tracing.stop({path:out+"/client.zip"});
console.log(role,errors);if(errors.length)process.exitCode=1;await page.close();
}
}finally{await b.close()}
