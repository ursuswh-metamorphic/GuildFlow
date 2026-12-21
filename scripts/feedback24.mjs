import {chromium, expect} from "@playwright/test";
import {mkdirSync,writeFileSync} from "node:fs";
const browser=await chromium.launch({channel:process.env.CI?undefined:"chrome"});
const out="docs/design/redesign-v2.4/feedback/";
mkdirSync(out,{recursive:true});
const rows=[];
try{
 for(const reducedMotion of ["no-preference","reduce"]){
  const ctx=await browser.newContext({viewport:{width:390,height:844},reducedMotion,recordVideo:{dir:"test-results/v23video",size:{width:390,height:844}}});
  const page=await ctx.newPage();
  await page.route("**/api/v1/**",r=>r.fulfill({status:401,json:{}}));
  await page.goto("http://127.0.0.1:3197");
  await expect(page.getByRole("heading",{name:"From signed scope to paid work."})).toBeVisible();
  const control=page.locator(".layer-switch button");
  const caption=page.locator(".print-demo figcaption p");
  await page.evaluate(()=>document.fonts.ready);
  const top=async()=>Math.round((await control.first().boundingBox()).y);
  const baseline=await top();
  for(const i of [1,2,0]){
    await control.nth(i).click();
    await expect(control.nth(i)).toHaveAttribute("aria-pressed","true");
    await expect(caption).toContainText(["public PDF","verified source","disputed share"][i]);
    const layer=page.locator(".print-stage [data-selected=true] circle");
    const ms=await layer.evaluate(el=>parseFloat(getComputedStyle(el).transitionDuration)*1000);
    expect(ms).toBe(reducedMotion==="reduce"?0:200);
    const translation = await layer.evaluate(el=>parseFloat(getComputedStyle(el.closest("[data-selected]")).transitionDuration)*1000);
    expect(translation).toBe(reducedMotion==="reduce"?0:260);
    await page.waitForTimeout(550);
    const y=await top();
    expect(y).toBe(baseline);
    rows.push({reducedMotion,i,ms,translation,y});
  }
  await page.keyboard.press("Tab");await expect(control.nth(1)).toBeFocused();
  await page.keyboard.press("Space");await expect(control.nth(1)).toHaveAttribute("aria-pressed","true");
  const example=page.locator(".example-flow summary");
  await example.press("Enter");await expect(example.locator("..")).toHaveAttribute("open","");
  await page.waitForTimeout(500);
  const token=page.locator('input[name="token"]');
  const submit=token.locator('xpath=ancestor::form').locator('button[type="submit"]');
  const fill=()=>submit.evaluate(el=>getComputedStyle(el).backgroundColor);
  const empty=await fill();
  await token.fill("synthetic-example");
  await token.blur();
  await page.waitForTimeout(300);
  expect(await fill()).not.toEqual(empty);
  await page.screenshot({path:out+reducedMotion+"-token.png"});
  await ctx.close();await page.video().saveAs(out+reducedMotion+".webm");await page.video().delete();
 }
 writeFileSync(out+"checks.json",JSON.stringify(rows,null,2)+"\n");
 console.table(rows);
}finally{await browser.close()}
