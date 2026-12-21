import {writeFileSync} from 'node:fs';
import {chromium,expect} from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
const out='docs/design/redesign-v2.4/challenge/';
const b=await chromium.launch({channel:'chrome'});
try{
 const ctx=await b.newContext({viewport:{width:320,height:740}});
 const page=await ctx.newPage();
 page.setDefaultTimeout(5000);
 const stress=true,role="CLIENT",errors=[];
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


 await page.goto("http://127.0.0.1:3197");
 const select=page.locator('.project-picker select');
 await select.selectOption(id);
 await page.locator('.sync-state').waitFor();
 await page.evaluate(()=>document.fonts.ready);
 const measure=()=>page.evaluate(()=>{
   const box=s=>document.querySelector(s).getBoundingClientRect().toJSON();
   return {refresh:box('.reload-project'),menu:box('.menutoggle'),project:box('.project-picker select'),shortcuts:box('.journey').y,disclosure:!!document.querySelector('.project-name'),overflow:document.documentElement.scrollWidth-innerWidth};
 });
 const result={initial:await measure()};
 if(!await page.locator('.navside>.reload-project').count()){
 await page.addStyleTag({path:out+'header.css'});
 await page.evaluate(()=>document.querySelector('.menutoggle').before(document.querySelector('.reload-project')));
 }
 await page.locator('.brand').focus();
 await page.keyboard.press('Tab');
 await expect(page.getByRole('button',{name:'Refresh',exact:true})).toBeFocused();
 await page.keyboard.press('Tab');
 await expect(page.locator('.menutoggle')).toBeFocused();
 await page.keyboard.press('Tab');
 await expect(select).toBeFocused();
 await page.evaluate(()=>document.activeElement.blur());
 for(const view of ['dashboard','escrow']){
   if(view==='escrow'){
    await page.locator('.menutoggle').click();
    await page.getByRole('navigation',{name:'Workspace'}).getByRole('button',{name:'Escrow ledger'}).click();
   }
   await page.waitForTimeout(300);
   await page.screenshot({path:out+view+'-320.png',animations:'disabled'});
   result[view]=await measure();
   console.log(view,result[view]);
   result[view].issues=(await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze()).violations.map(v=>v.id);
 }
 writeFileSync(out+'metrics.json',JSON.stringify(result,null,2)+'\n');
}finally{await b.close()}
