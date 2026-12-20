import {chromium} from "@playwright/test";
import {writeFileSync} from "node:fs";
const browser=await chromium.launch({channel:"chrome"});
const runs=[];
try{
for(const width of [1440,1024,768,430,390,360,320]){
 const ctx=await browser.newContext({viewport:{width,height:900},reducedMotion:"reduce"});
 const page=await ctx.newPage();
 await page.route("**/api/v1/**",r=>r.fulfill({status:401,json:{}}));
 await page.addInitScript(()=>{
   window.metrics={cls:0};
   for(const type of ["largest-contentful-paint","layout-shift"])new PerformanceObserver(list=>{
     for(const e of list.getEntries())if(type==="layout-shift"){if(!e.hadRecentInput)window.metrics.cls+=e.value}
     else window.metrics.lcp=e.startTime;
   }).observe({type,buffered:true});
 });
 await page.goto("http://127.0.0.1:3197");
 await page.locator(".landing").waitFor();
 await page.evaluate(()=>document.fonts.ready);
 await page.waitForTimeout(900);
 const result=await page.evaluate(()=>{
 const rows=performance.getEntriesByType("resource");
 function sum(ext,prop){return rows.filter(e=>new URL(e.name).pathname.endsWith(ext)).reduce((n,e)=>n+e[prop],0)}
 const nav=performance.getEntriesByType("navigation")[0];return {route:nav.loadEventEnd,heap:performance.memory?.usedJSHeapSize,...window.metrics,fcp:performance.getEntriesByName("first-contentful-paint")[0]?.startTime,js:sum(".js","decodedBodySize"),css:sum(".css","decodedBodySize"),encoded:sum(".js","encodedBodySize")+sum(".css","encodedBodySize")};
 });
 runs.push({width,...result});await ctx.close();
}
console.table(runs);
writeFileSync("docs/design/redesign-v2.2/benchmarks/"+process.argv[2]+".json",JSON.stringify(runs,null,2));
}finally{await browser.close()}
