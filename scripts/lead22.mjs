import {chromium,expect} from "@playwright/test";
import {writeFileSync} from "node:fs";
import AxeBuilder from "@axe-core/playwright";
const root=process.env.GF_VISUAL24 ? "docs/design/redesign-v2.4/regression" : process.env.GF_VISUAL23 ? "docs/design/redesign-v2.3/regression" : "docs/design/redesign-v2.2";
const browser=await chromium.launch({channel:process.env.CI?undefined:"chrome"});
const rows=[];
try{
 for(const width of [320,360,390,430,768,1024,1440]){
 const ctx=await browser.newContext({viewport:{width,height:800}});
 const page=await ctx.newPage();
 const address="0x"+"4".repeat(40), writes=[],errors=[];
 const project={id:"11111111-1111-4111-8111-111111111111",name:"Northstar review"};
 page.setDefaultTimeout(7000);
 page.on("pageerror",e=>errors.push(e.message));
 await page.addInitScript(()=>{window.calls=[];window.ethereum={request:async({method})=>{window.calls.push(method);throw {code:4001}}}});
 await page.route("**/api/v1/**",route=>{
  const req=route.request(),path=new URL(req.url()).pathname.slice(7);
  if(req.method()==="POST"){
   writes.push([path,req.postDataJSON()]);
   return route.fulfill({json:{status:"synthetic"}});
  }
  const json=path==="/me"?{user:{id:"lin",displayName:"Lin",email:"lin@example.com"},wallets:[{id:"w",address,chainId:31337}],csrfToken:"synthetic"}:
   path==="/guilds"?{items:[{id:"g",name:"Field team",role:"owner"}]}:
   path==="/projects"?{items:[project]}:{items:[]};
  return route.fulfill({json});
 });
 await page.goto("http://127.0.0.1:3197");
 await page.getByRole("button",{name:/Open settings/i}).first().press("Enter");
 await page.getByRole("button",{name:"Request challenge"}).press("Enter");
 await expect(page.getByText(/Wallet request rejected/)).toBeVisible();
 expect(await page.evaluate(()=>window.calls)).toEqual(["eth_requestAccounts"]);
 const heading=page.getByText("Field team · owner",{exact:true});
 await heading.press("Enter");
 const start=page.locator("form:has(input[name=name]):has(select[name=wallet])");
 await start.locator("input[name=name]").fill(project.name);
 await start.getByRole("button",{name:"Save"}).press("Enter");
 await expect.poll(()=>writes.length).toBe(1);
 const invite=page.locator("form:has(input[name=email]):has(select[name=role])");
 await invite.locator("input[name=email]").fill("kai@example.com");
 await invite.locator("select[name=role]").selectOption("CONTRIBUTOR");
 await invite.locator("input[name=project]").fill(project.id);
 await invite.getByRole("button",{name:"Save"}).press("Enter");
 await expect.poll(()=>writes.length).toBe(2);
 expect(writes).toEqual([["/guilds/g/projects",{name:project.name,chainId:31337,leadWalletAddress:address}],["/guilds/g/invites",{email:"kai@example.com",role:"CONTRIBUTOR",projectId:project.id}]]);
 await expect(invite.getByRole("status")).toBeVisible();
 expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
 await page.screenshot({path:root+"/screenshots/after/invite-"+width+".png"});
 const audit=await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze();
 expect(audit.violations.map(v=>v.id)).toEqual([]);expect(errors).toEqual([]);
 rows.push({width,accountRejected:true,syntheticWrites:writes.map(w=>w[0]),violations:audit.violations.length});
 await ctx.close();
 }
 writeFileSync(root+"/benchmarks/lead.json",JSON.stringify(rows,null,2));
 console.log("Synthetic rejection, creation and invitation passed",rows.length);
}finally{await browser.close()}