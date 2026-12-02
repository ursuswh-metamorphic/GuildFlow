// Real local auth/project/settlement; explicit intent/receipt fixtures only. No wallet calls.
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const build=process.argv[2]; assert(build,"Pass the owned NTFS dependency stage");
const {chromium}=require(path.join(build,"node_modules/playwright"));
const AxeBuilder=require(path.join(build,"node_modules/@axe-core/playwright")).default;
const live=JSON.parse(fs.readFileSync("docs/testing/aevum-live.json","utf8"));
function findClaim(value){
 if(!value||typeof value!=="object")return;
 if(value.action==="CLAIM"&&value.transaction)return value;
 for(const child of Object.values(value)){const found=findClaim(child);if(found)return found;}
}
const source=findClaim(live);assert(source);
const OLD="0x"+"ab".repeat(32), NEW="0x"+"ef".repeat(32);
let phase="launch";
(async()=>{
 const browser=await chromium.launch({channel:"chrome"});
 const context=await browser.newContext();const page=await context.newPage();
 let session,confirmed=false,reject=false,posts=0,walletCalls=0;const errors=[],checks=[];
 page.on("pageerror",()=>errors.push("pageerror"));
 await page.exposeFunction("fixtureWallet",()=>{walletCalls++;throw Error("Wallet must not be used for recovery");});
 await page.addInitScript(()=>{window.ethereum={request:()=>window.fixtureWallet()};});
 const fixture=(status="PENDING")=>({...source,status,txHash:status==="CONFIRMED"?NEW:OLD,
  broadcasts:status==="CONFIRMED"?[
   {txHash:OLD,nonce:"7",replacesHash:null},{txHash:NEW,nonce:"7",replacesHash:OLD}
  ]:[{txHash:OLD,nonce:"7",replacesHash:null}]});
 await page.route("**/api/v1/tx-intents/"+source.id+"**",async route=>{
  const req=route.request();
  if(req.method()==="GET")return route.fulfill({json:fixture(confirmed?"CONFIRMED":"PENDING")});
  assert.equal(req.method(),"POST");assert.equal(req.postDataJSON().txHash,NEW);posts++;
  if(reject)return route.fulfill({status:409,json:{code:"CONFLICT",message:"The replacement must use the original sender nonce."}});
  const replacement=req.url().endsWith("/replacement");
  assert(replacement||req.url().endsWith("/broadcast"));
  confirmed=!replacement;
  return route.fulfill({json:{...fixture(confirmed?"CONFIRMED":"PENDING"),txHash:NEW,
   broadcasts:[{txHash:OLD,nonce:"7",replacesHash:null},{txHash:NEW,nonce:"7",replacesHash:OLD}]}});
 });
 try{
  phase="actual SMTP login";
  const email=`aevum-contributor-1-lead-${live.runId}@example.com`,headers={Origin:"http://localhost:3000"};
  let r=await context.request.post("http://localhost:3000/api/v1/auth/login-request",{headers,data:{email}});assert(r.ok());
  const inbox=await(await fetch("http://127.0.0.1:28025/api/v1/messages")).json();let token;
  for(const row of inbox.messages){
   if(row.Subject!=="GuildFlow sign-in code"||!row.To.some(a=>a.Address.toLowerCase()===email))continue;
   const body=await(await fetch("http://127.0.0.1:28025/api/v1/message/"+row.ID)).json();
   token=body.Text.replaceAll("\r\n","\n").match(/\n\n([A-Za-z0-9_-]{43})\n\n/)?.[1];if(token)break;
  }
  assert(token);r=await context.request.post("http://localhost:3000/api/v1/auth/login-verify",{headers,data:{token}});assert(r.ok());session=await r.json();
  phase="actual project and fixture recovery";
  await page.goto("http://localhost:3000");
  await page.locator(".project-picker select").selectOption(live.projectId);
  await page.locator("nav").getByRole("button",{name:"Escrow ledger",exact:true}).click();
  await page.getByRole("heading",{name:"Reconciled funds",exact:true}).locator("..").getByText("Confirmed block",{exact:false}).waitFor();
  const form=page.getByRole("heading",{name:"Recover an existing wallet request"}).locator("..");
  async function open(){
   await form.getByLabel("Intent ID",{exact:true}).fill(source.id);
   await form.getByLabel("Transaction hash from your wallet",{exact:false}).fill(NEW);
   await form.getByRole("button",{name:"Read verified status"}).click();
   await page.getByRole("dialog").getByRole("button",{name:"Verify replacement receipt",exact:true}).waitFor();
  }
  await open();assert.equal(await page.getByRole("button",{name:"Approve in wallet",exact:true}).count(),0);
  await page.getByRole("dialog").getByRole("button",{name:"Verify replacement receipt",exact:true}).click();
  await page.getByRole("dialog").getByRole("button",{name:"Check canonical receipt",exact:true}).waitFor();
  await page.getByRole("dialog").getByRole("button",{name:"Check canonical receipt",exact:true}).click();
  await page.getByRole("dialog").getByText("CONFIRMED",{exact:true}).waitFor();
  await page.getByRole("heading",{name:"Reconciled funds",exact:true}).locator("..").getByText("Confirmed block",{exact:false}).waitFor();
  await page.getByRole("dialog").getByText("Transaction history",{exact:true}).click();
  for(const width of [1440,768,390]){
   phase="responsive recovery "+width;await page.setViewportSize({width,height:900});
   await page.getByRole("dialog").getByText("Transaction history",{exact:true}).locator("..").scrollIntoViewIfNeeded();
   const axe=await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21aa"]).analyze();assert.deepEqual(axe.violations,[]);
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);assert.equal(overflow,false);
   await page.getByRole("dialog").evaluate(el=>el.scrollTop=el.scrollHeight);
   const screenshot=`docs/design/production/replacement-${width}.png`;await page.screenshot({path:screenshot,fullPage:true});
   checks.push({width,axeViolations:0,horizontalOverflow:false,screenshot});
  }
  await page.keyboard.press("Escape");assert.equal(await page.getByRole("dialog").count(),0);
  phase="nonce mismatch feedback";confirmed=false;reject=true;await open();
  await page.getByRole("dialog").getByRole("button",{name:"Verify replacement receipt",exact:true}).click();
  await page.getByRole("dialog").getByRole("alert").getByText("The replacement must use the original sender nonce.",{exact:true}).waitFor();
  assert.equal(walletCalls,0);assert.equal(posts,3);assert.deepEqual(errors,[]);
  const report={kind:"CONTROLLED_INTENT_RECEIPT_BROWSER_TEST_REAL_LOCAL_AUTH_PROJECT",status:"PASS",checks,pageErrors:errors,walletCalls,interceptedReceiptPosts:posts,
   suppliedReplacementHashPreferred:true,pendingToConfirmed:true,historyVisible:true,nonceRejectionVisible:true,escapeClosesDialog:true,actualMetaMaskReplacement:false,publicTransactionsSent:0};
  fs.writeFileSync("docs/testing/replacement-browser.json",JSON.stringify(report,null,2)+"\n");console.log(JSON.stringify(report));
 }finally{
  if(session)await context.request.post("http://localhost:3000/api/v1/auth/logout",{headers:{Origin:"http://localhost:3000","X-CSRF-Token":session.csrfToken}});
  await context.close();await browser.close();
 }
})().catch(()=>{console.error("REPLACEMENT_BROWSER_FAILED at "+phase+"; sensitive details suppressed.");process.exitCode=1;});
