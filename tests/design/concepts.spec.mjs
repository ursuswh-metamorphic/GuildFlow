import {test,expect} from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import fs from 'node:fs';
fs.mkdirSync('docs/design/qa',{recursive:true});
for(const concept of ['a','b','c'])for(const width of [1440,768,390])for(const screen of ['overview','evidence','settlement']){
  test(`${concept} ${screen} at ${width}`,async({page})=>{
    const errors=[];page.on('pageerror',e=>errors.push(e.message));
    await page.setViewportSize({width,height:width===390?844:900});
    await page.goto(`/?concept=${concept}&screen=${screen}`);
    await expect(page.locator('h1')).toBeVisible();
    await expect(page.locator('.demo-banner')).toContainText('Synthetic');
    await expect(page.locator('.demo-banner')).toContainText('Aevum TESTNET');
    await expect(page.locator('.demo-banner')).toContainText('no real value');
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
    const a11y=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa','wcag22aa']).analyze();
    expect(a11y.violations).toEqual([]);
    expect(errors).toEqual([]);
    await page.screenshot({path:`docs/design/qa/${concept}-${screen}-${width}.png`,fullPage:true});
  });
}
for(const concept of ['a','b','c'])for(const state of ['loading','empty','error']){
  test(`${concept} ${state} responsive and keyboard`,async({page})=>{
    for(const width of [1440,390]){
      await page.setViewportSize({width,height:width===390?844:900});
      await page.goto(`/?concept=${concept}&screen=settlement&state=${state}`);
      expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
      expect((await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa','wcag22aa']).analyze()).violations).toEqual([]);
      await page.screenshot({path:`docs/design/qa/${concept}-${state}-${width}.png`,fullPage:true});
    }
    await page.getByRole('button',{name:'Review guide'}).click();
    await expect(page.locator('dialog')).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.locator('dialog')).not.toBeVisible();
    await expect(page.getByRole('button',{name:'Review guide'})).toBeFocused();
  });
}
test('selection and disabled financial actions',async({page})=>{
  await page.goto('/');await page.locator('#concept').selectOption('c');
  await page.locator('#screen').selectOption('settlement');
  await expect(page.getByRole('button',{name:'Wallet action disabled'})).toBeDisabled();
  await page.locator('#state').selectOption('error');
  await page.getByRole('button',{name:'Retry connection · demo'}).click();
  await expect(page.locator('#retry-result')).toContainText('Demo retry only');
});
