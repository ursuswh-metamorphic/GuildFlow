import {chromium,expect} from "@playwright/test";
import {writeFileSync} from "node:fs";
const b=await chromium.launch({channel:"chrome"});
const rows=[];
const phase=process.argv[2] || "review";
if(!/^[a-z]+$/.test(phase))throw Error("invalid phase");
try{
for(let i=0;i<10;i++){
  for(const port of i%2?[3197,3198]:[3198,3197]){
    const label=port===3197?phase:"baseline";
    const p=await b.newPage({viewport:{width:1440,height:900}});
    await p.route("**/api/v1/**",r=>r.fulfill({status:401,json:{}}));
    await p.addInitScript(()=>{
      window.shifts=[];
      new PerformanceObserver(l=>window.shifts.push(...l.getEntries().filter(e=>!e.hadRecentInput).map(e=>e.value))).observe({type:"layout-shift",buffered:true});
    });
    const session=await p.context().newCDPSession(p);
    await session.send('Performance.enable');
    await p.goto('http://127.0.0.1:'+port);
    await expect(p.locator(".landing")).toBeVisible();
    await p.evaluate(()=>document.fonts.ready);
    await p.waitForTimeout(300);
    const metrics=async()=>Object.fromEntries((await session.send('Performance.getMetrics')).metrics.map(({name,value})=>[name,value]));
    const before=await metrics();
    let timing=await p.evaluate(async()=>{
      const t=performance.now();document.querySelectorAll('[aria-pressed]')[1].click();
      await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
      return {frames:performance.now()-t,shift:window.shifts.reduce((x,y)=>x+y,0),fcp:performance.getEntriesByName("first-contentful-paint")[0].startTime};
    });
    await p.waitForTimeout(350);
    const after=await metrics();
    const cost=m=>1000*(m.LayoutDuration+m.RecalcStyleDuration);
    rows.push({label,i,...timing,layout:cost(before),interactionLayout:cost(after)-cost(before)});
    await p.close();
  }
}
const summary={};
for(const k of ['baseline',phase]){
 const sample=rows.filter(r=>r.label===k);
 summary[k]=Object.fromEntries(['fcp','layout','interactionLayout','frames','shift'].map(a=>{
 const t=sample.map(r=>r[a]).sort((x,y)=>x-y);return [a,(t[4]+t[5])/2];
 }));
}
writeFileSync("docs/design/redesign-v2.4/render-"+phase+".json",JSON.stringify({summary,rows},null,2)+"\n");
console.log(summary);
}finally{await b.close()}