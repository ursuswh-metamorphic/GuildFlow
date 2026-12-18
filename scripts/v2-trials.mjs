import {chromium} from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import {pathToFileURL} from "node:url";
import {statSync,writeFileSync} from "node:fs";
const browser=await chromium.launch({channel:"chrome"});
const root="docs/design/redesign-v2", rows=[];
try {
for(const design of "abcd"){
 const file=root+"/concepts/concept-"+design+"/index.html";
 for(const width of [1440,1024,768,390,320]){
 const ctx=await browser.newContext({viewport:{width,height:900},reducedMotion:"reduce"});
 const page=await ctx.newPage();page.setDefaultTimeout(2000);
 const errors=[];page.on("pageerror",e=>errors.push(e.message));
 await page.goto(pathToFileURL(file).href);
 const load=await page.evaluate(()=>performance.getEntriesByType("navigation")[0].loadEventEnd);
 for(const view of ["work","ai","terms","proof","funds","home"]){
 const row={design,width,view,load,bytes:statSync(file).size,clicks:0,errors};rows.push(row);
 const start=performance.now();
 try{
 await page.locator('[data-go="'+view+'"]:visible').first().click();row.clicks++;
 await page.locator('[data-view="'+view+'"]:visible').first().waitFor();
 const body=()=>page.locator("body").innerText();
 const before=await body();
 await page.locator("[data-action]:visible").first().click();row.clicks++;
 row.ms=Math.round(performance.now()-start);
 row.changed=before!==await body();
 row.overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
 const audit=await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze();
 row.violations=audit.violations.map(v=>[v.id,v.nodes[0].target]);
 if(!row.changed||row.overflow||row.violations.length)console.log(design,width,view,row.changed,row.overflow,row.violations);
 }catch(e){row.failed=e.message.slice(0,100);console.log(row.failed)}
 }
 await ctx.close();
 }
}
}finally{await browser.close();writeFileSync(root+"/benchmarks/trials.json",JSON.stringify(rows,null,2))}
