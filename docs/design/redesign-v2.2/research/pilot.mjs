import {chromium} from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import {writeFileSync} from 'node:fs';
const browser=await chromium.launch({channel:'chrome'});
const rows=[];
try{
const context=await browser.newContext();
const page=await context.newPage();
for(const width of [320,360,390,430,768,1440]){
 await page.setViewportSize({width,height:820});
 for(const fault of [true,false]){
  await page.setContent(`<!doctype html><html lang="en"><title>GuildFlow synthetic review</title><main>
   <h1>Project decision</h1><p>Source verified. Acceptance is separate.</p>
   <button ${fault?'aria-label="Workspace"':''}>Terms</button>
   <button style="color:${fault?'#aaaaaa':'#183221'};background:white">Review delivery</button>
   <input type="text" ${fault?'':'aria-label="Rationale"'}></main></html>`);
  const start=performance.now();
  const dom=await page.evaluate(()=>({
    overflow:document.documentElement.scrollWidth>innerWidth,
    emptyButtons:[...document.querySelectorAll('button')].filter(b=>!b.textContent.trim()).length,
    unlabeled:document.querySelectorAll('input:not([aria-label]):not([aria-labelledby])').length
  }));
  const split=performance.now();
  const scan=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze();
  rows.push({width,fault,dom,domMs:split-start,axeMs:performance.now()-split,violations:scan.violations.map(v=>[v.id,v.impact])});
 }
}
writeFileSync(new URL('pilot.json',import.meta.url),JSON.stringify({chrome:browser.version(),rows},null,2)+'\n');
console.log(rows[0],rows[1],rows.reduce((s,r)=>s+r.axeMs,0),rows.reduce((s,r)=>s+r.domMs,0));
}finally{await browser.close()}
