import {chromium,expect} from "@playwright/test";
import {writeFileSync} from "node:fs";
const browser=await chromium.launch({channel:"chrome"});
const rows=[],widths=[320,360,390,430,768,1024,1440],root="docs/design/redesign-v2.2/benchmarks/";
try{
 for(let round=0;round<4;round++){
  for(const width of round%2?[...widths].reverse():widths){
   for(const port of (round+widths.indexOf(width))%2?[3197,3198]:[3198,3197]){
    const page=await browser.newPage({viewport:{width,height:900}});
    await page.route("**/api/v1/**",r=>r.fulfill({status:401,json:{}}));
    await page.addInitScript(()=>{window.metrics={cls:0};
     for(const type of ["largest-contentful-paint","layout-shift"])new PerformanceObserver(list=>{
      for(const e of list.getEntries())if(type==="layout-shift"){if(!e.hadRecentInput)window.metrics.cls+=e.value}
      else window.metrics.lcp=e.startTime;
     }).observe({type,buffered:true});
    });
    await page.goto("http://127.0.0.1:"+port);
    await page.locator(".landing").waitFor();await page.evaluate(()=>document.fonts.ready);await page.waitForTimeout(900);
    const data=await page.evaluate(()=>{
     const assets=performance.getEntriesByType("resource").filter(r=>/\.(css|js)$/.test(new URL(r.name).pathname));
     return {...window.metrics,route:performance.getEntriesByType("navigation")[0].loadEventEnd,
       heap:performance.memory?.usedJSHeapSize,encoded:assets.reduce((sum,r)=>sum+r.encodedBodySize,0),
       signature:assets.map(r=>new URL(r.name).pathname).sort().join(",")};
    });
    const time=performance.now();
    await page.getByRole("link",{name:/Sign in with email/}).click();
    await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
    rows.push({round,width,port,...data,interaction:Math.round(performance.now()-time)});
    await page.close();
    writeFileSync(root+"paired-loads.json",JSON.stringify(rows,null,2));
   }
  }
 }
 expect(new Set(rows.map(r=>r.signature)).size).toBe(2);
 console.log("Paired samples",rows.length);
}finally{await browser.close()}