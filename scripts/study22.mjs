import {chromium,expect} from "@playwright/test";
import {pathToFileURL} from "node:url";
import {mkdirSync,writeFileSync} from "node:fs";
import {resolve} from "node:path";
const root="docs/design/redesign-v2.2";
const browser=await chromium.launch({channel:"chrome"});
try{
for(const name of process.argv.slice(2)){
 const dir=root+"/concepts/"+name;
 const page=await browser.newPage({reducedMotion:"reduce"});
 page.setDefaultTimeout(2200);
 const rows=[];
 for(const width of [390,1440,320,360,430,768,1024]){
  await page.setViewportSize({width,height:800});
  await page.goto(pathToFileURL(resolve(dir,"index.html")).href);
  await page.evaluate(()=>{window.peak=0;window.onscroll=()=>window.peak=Math.max(peak,scrollY)});
  const row={width,done:0};rows.push(row);
  const a=k=>page.locator('[data-act="'+k+'"]'),r=k=>page.locator('[data-result="'+k+'"]');
  const check=async()=>{if(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth))row.overflow=true};
  await check();
  if([390,1440].includes(width))await page.screenshot({path:dir+"/"+width+".png"});
  const start=performance.now();
  try{
   for(const k of ["compare","draft","proof","amount","cancel"]){
    if(k==="amount")await a(k).fill("0.1");else await a(k).click();
    if(k==="cancel")await expect(a("amount")).toHaveValue("");
    else await expect(r(k)).toBeVisible();
    if(k==="draft")await expect(r(k)).toHaveValue(/Which columns/i);
    if(k==="amount"){
     await expect(r(k)).toContainText(/0\.2/);
     await page.waitForTimeout(100);
     const visible=async()=>r("amount").evaluate(el=>{let b=el.getBoundingClientRect();return b.top>=0&&b.bottom<=innerHeight});
     row.resultInView=await visible();
     if(width===390)await page.screenshot({path:dir+"/decision.png"});
    }
    if(k==="amount"&&width<768){
      await page.setViewportSize({width,height:440});await page.waitForTimeout(100);
      const output=r("amount");row.reduced=await output.evaluate(el=>{let b=el.getBoundingClientRect();return b.top>=0&&b.bottom<=innerHeight});
      await page.setViewportSize({width,height:800});
    }
    row.done++;await check();
   }
  }catch(e){row.error=e.message.slice(0,160)}
  row.ms=Math.round(performance.now()-start);row.peak=await page.evaluate(()=>peak);
 }
 console.log(name,rows.map(r=>[r.done,r.peak,r.overflow||false]),rows.find(r=>r.error)?.error);
 writeFileSync(dir+(process.env.RECHECK?"/visibility.json":"/results.json"),JSON.stringify(rows,null,2));
 await page.close();
}
}finally{await browser.close()}
