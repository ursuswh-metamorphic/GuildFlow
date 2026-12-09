const fs=require('node:fs'),path=require('node:path');
const stage=path.join(process.env.LOCALAPPDATA,'Temp/GuildFlow-phase4-20261209/node');
const {chromium}=require(path.join(stage,'node_modules/playwright'));
const AxeBuilder=require(path.join(stage,'node_modules/@axe-core/playwright')).default;
(async()=>{
  const browser=await chromium.launch({channel:'chrome'});
  try {
    const context=await browser.newContext({viewport:{width:768,height:900}});
    const page=await context.newPage();
    await page.goto('http://localhost:3100');
    await page.getByRole('heading',{name:'An assembly for independent work.',exact:true}).waitFor();
    await page.evaluate(()=>document.fonts.ready);
    await page.keyboard.press('Tab');
    const colors=[];
    for(const delay of [0,20,200]) {
      if(delay) await page.waitForTimeout(delay);
      colors.push(await page.locator('.skip').evaluate(el=>{
        const s=getComputedStyle(el);return {color:s.color,background:s.backgroundColor,transition:s.transition,focused:document.activeElement===el};
      }));
    }
    const axe=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze();
    const report={kind:'ACTUAL_ANONYMOUS_FOCUS_DIAGNOSTIC',colors,violations:axe.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>({target:n.target,html:n.html,failureSummary:n.failureSummary}))}))};
    fs.writeFileSync('docs/testing/final-focus-check.json',JSON.stringify(report,null,2)+'\n');
    console.log(JSON.stringify(report));
  } finally {await browser.close();}
})();
