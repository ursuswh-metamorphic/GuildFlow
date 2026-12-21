import {chromium,expect} from "@playwright/test";
import {mkdirSync,writeFileSync} from "node:fs";
import AxeBuilder from "@axe-core/playwright";
const run=process.argv[2];
const probe=process.argv.includes("--stability");
const stability=[];
if(!/^[a-z0-9-]+$/.test(run))throw Error("capture name");
const root="docs/design/redesign-v2.4/",out=root+"views/"+run;
const stress=true;
const sizes=[[1440,900],[768,900],[390,844],[320,740]];
const rows=[];
mkdirSync(out,{recursive:true});
const b=await chromium.launch({channel:process.env.CI?undefined:"chrome"});
async function take(page,view,anchor){
 for(const [width,height] of sizes){
  await page.setViewportSize({width,height});
  await page.mouse.move(0,0);
  await page.evaluate(async()=>{await document.fonts.ready;scrollTo(0,0)});
  if(anchor)await anchor.evaluate(e=>e.scrollIntoView({block:"start",behavior:"instant"}));
  await page.waitForTimeout(320);
  const stats=await page.evaluate(()=>({
    words:document.body.innerText.trim().split(/\s+/).length,
    cls:window.shifts,
    js:performance.getEntriesByType('resource').filter(e=>e.name.includes('.js')).reduce((a,e)=>a+e.encodedBodySize,0),
    css:performance.getEntriesByType('resource').filter(e=>e.name.includes('.css')).reduce((a,e)=>a+e.encodedBodySize,0),
    fcp:performance.getEntriesByName('first-contentful-paint')[0]?.startTime,
    selected:[...document.querySelectorAll(".journey [aria-current]")].map(e=>e.textContent),
    projectNameDisclosure:!!document.querySelector(".project-name"),
    shortcutsY:document.querySelector(".journey")?.getBoundingClientRect().top,
    overflow:document.documentElement.scrollWidth-innerWidth,height:document.documentElement.scrollHeight,
    heading:document.querySelector("h1,h2")?.textContent?.slice(0,55)}));
  await page.screenshot({path:out+"/"+view+"-"+width+".png",animations:"disabled"});
  const violations=
   (await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze()).violations.map(v=>[v.id,v.impact,v.nodes[0].target]);
  rows.push({view,width,...stats,violations});
  writeFileSync(out+"/metrics.json",JSON.stringify(rows,null,2)+"\n");
  if(stats.overflow>0||violations?.length)console.log(view,width,stats.overflow,violations);
 }
 await page.setViewportSize({width:1440,height:900});
}
try{
{
const id="11111111-1111-4111-8111-111111111111";
const addr=n=>"0x"+String(n).repeat(40);
const parties=["CLIENT","CONTRIBUTOR","RESOLVER"].map((role,i)=>({role,userId:"u"+i,walletAddress:addr(i+1)}));
const project={id,name:"Northstar launch · Synthetic",status:"ACTIVE",chainId:44005,token:"0x456569838f1d43009a91eba4263147afd7233483",leadUserId:"u1",activeVersion:"2",parties};
const milestoneId="M1",tranches=["SUBMITTED","DISPUTED","SETTLED"].map((state,i)=>({state,payee:addr(i+4),amount:["1500000","300000","1200000"][i],paid:i===2?"1200000":"0",refunded:"0",disputedAt:i===1?"1800000000":"0",reasonHash:"0x01",fallbackPayeeBps:5000}));
const summary={budget:"3000000",paid:"1200000",refunded:"0",outstanding:"1800000"};
const milestone={milestoneId,title:"Delivery",version:"2",...summary,tranches,reviewSeconds:"3600",resolutionSeconds:"3600",challengeSeconds:"60"};

const settlement={chainId:44005,token:project.token,escrow:addr(7),blockHash:"0x"+"8".repeat(64),confirmedBlock:"81",summary,milestones:[milestone]};
const record={summary:"Delivery · PR #42",verificationLevel:"SOURCE_VERIFIED",taskId:"t1",milestoneId,contributor:addr(4),sourceType:"GITHUB_PR",sourceId:"42"};
const versions=["2","1"].map(version=>({
 id:"a"+version,version,status:version==="2"?"ACTIVE":"SUPERSEDED", signatures:parties,
 manifest:{title:"Northstar delivery",scope:version==="2"?"Public PDF only.":"Deliver the export.",acceptanceCriteria:"Match the agreed schema.",milestones:[]}
}));

const results=[];
const decisionHash="0x"+"d".repeat(64);
if(stress){
 milestone.client=addr(1);
 for(const version of versions){
  const m={...milestone,scope:"Public PDF only.",acceptanceCriteria:"Check column names",
    submissionDeadline:version.version==="2"?"1810000000":"1800000000",token:project.token,
    allocations:tranches.map(({payee,amount,fallbackPayeeBps})=>({payee,amount,fallbackPayeeBps}))};
  Object.assign(version.manifest,{client:addr(1),contributors:[addr(4),addr(5),addr(6)],resolver:addr(3),signDeadline:"1790000000",milestones:[m]});
  version.signatures=[{signer:addr(1)}];
 }
}
for(const role of (process.env.CASE_ONLY ? ["RESOLVER"] : ["landing","CLIENT","RESOLVER"])){
const ctx=await b.newContext({viewport:{width:1440,height:900},reducedMotion:"no-preference",recordVideo:{dir:"test-results/v23video",size:{width:1152,height:720}}});


await ctx.addInitScript(()=>{
 window.shifts=0;window.samples=[];
 new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput){window.shifts+=e.value;window.samples.push({t:e.startTime,score:e.value,nodes:e.sources.map(x=>[x.node?.nodeName,x.node?.className?.toString().slice(0,56),x.previousRect.y,x.currentRect.y])})}}).observe({type:'layout-shift',buffered:true})
});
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
 const json={"execution-reviews":[],assessments:[],witnesses:[],agreements:{items:versions},intelligence:{events:[{id:"e",participantId:"u0",sequence:1,baseVersion:"2",observedAt:"2026-12-18T00:00:00Z",message:"Export public fields only"}],issues:[],analyses:[],providerConfigured:false,nextSequence:2},"evidence-matrix":{rows:[]},me:{user:{id:parties.find(p=>p.role===role).userId,email:"synthetic@example.com",displayName:role==="CLIENT"?"Lin":"Ren"},wallets:[],csrfToken:"synthetic"},projects:{items:[project]},[id]:project,settlement:complete?{...settlement,milestones:[{...milestone,tranches:tranches.map(t=>({...t,submittedAt:"1800000000",submissionRoot:"0x"+"b".repeat(64)}))}]}:settlement,proposals:{items:[{id:"change",rationale:"Add CSV export",status:"OPEN",type:"AMENDMENT",baseVersion:"2",votes:[],electorate:["u1"],changes:{scope:"Add a CSV alongside the signed PDF.",milestones:[]}}]},milestones:{items:[{milestone}]},sync:{status:stale?"UNINDEXED":"CURRENT",confirmedThrough:"81",missingManifestVersions:[],reorgCount:0},disputes:{items:[{milestoneId,tranche:tranches[1]}]},evidence:{items:[{id:"42",record,acceptance:"ON_CHAIN_SUBMISSION_FACT_SEPARATE"}]}}[name]||{items:[]};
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

await page.goto("http://127.0.0.1:"+(probe&&run==="baseline"?3198:3197));
if(probe){
 if(role!=="landing"){
  await page.locator(".project-picker select").waitFor();
  await page.waitForTimeout(1500);
  await page.locator(".project-picker select").selectOption(id);
  await page.locator(".sync-state").waitFor();
 }
 await page.waitForTimeout(900);
 stability.push({role,events:await page.evaluate(()=>window.samples)});
 await ctx.close();await page.video().delete();continue;
}
if(role==="landing"){
 await page.locator(".landing").waitFor();
 await take(page,"landing");
 const samples=[];
 for(let i=0;i<12;i++)samples.push(await page.evaluate(async i=>{
 let t=performance.now();document.querySelectorAll('[aria-pressed]')[(i+1)%3].click();
 let cost=performance.now()-t;
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 return [cost,performance.now()-t];
 },i));
 writeFileSync(out+'/responses.json',JSON.stringify(samples)+'\n');
 await page.getByRole("link",{name:/Sign in with email/}).click();
 await take(page,"onboarding",page.locator("#signin"));
}else{
 await page.locator(".project-picker select").selectOption(id);
 await page.locator(".sync-state").waitFor();
 const nav=name=>page.getByRole("navigation",{name:"Workspace"}).getByRole("button",{name,exact:true}).click();
 if(role==="CLIENT"){
  await take(page,"dashboard");
  await nav("Agreement center");
  await take(page,"agreement");
  const change=page.locator("summary").filter({hasText:"AMENDMENT · OPEN"}).first();
  await change.click();await take(page,"change",change);
  await nav("Agreement intelligence");
  await page.locator(".intelligence-discussion select").first().selectOption("scope");
  await page.getByRole("button",{name:"Draft question"}).waitFor();
  await take(page,"discussion",page.locator(".negotiation").first());
  await page.getByRole("button",{name:"Draft question"}).click();
  await expect(page.locator("textarea[name=message]")).toHaveValue(/Which fields/);
  await page.waitForTimeout(500);
  await nav("Evidence center");await take(page,"evidence");
  await nav("Escrow ledger");await take(page,"escrow");
  {
   await expect(page.locator(".funded-total:has(+ .strata)")).toHaveText(/Funded breakdown\s*3.000000 tUSD8/);
   await page.locator(".review-warning").click();
   await expect(page.locator("#review-data")).toBeInViewport();
   await expect(page.locator("#review-data")).toContainText("Refresh before acceptance");
  }
  await nav("Client acceptance");await take(page,"client");
 }else{
  await nav("Resolution file");
  await page.getByText(/^DISPUTED(?: ·|$)/).first().waitFor();
  await page.locator("select[name=case]").selectOption({index:1});
  await page.locator("input[name=award][inputmode=decimal]").fill("0.1");
  await take(page,"dispute",page.locator(".split-preview"));
 }
}
expect(errors).toEqual([]);
await ctx.close();await page.video().saveAs(out+"/"+role+".webm");await page.video().delete();
}
}
if(probe)writeFileSync(out+"/stability.json",JSON.stringify(stability,null,2)+"\n");
else if(rows.length!==40||rows.some(r=>r.overflow>0||r.violations?.length))process.exitCode=1;
console.log(run,rows.length);
}finally{await b.close()}
