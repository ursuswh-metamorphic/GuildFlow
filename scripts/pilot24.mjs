import {chromium} from '@playwright/test';
const b=await chromium.launch({channel:'chrome'}), dir='docs/design/redesign-v2.4/pilots/';
try{
const ctx=await b.newContext({viewport:{width:660,height:1060},recordVideo:{dir:'test-results/pilotvideo'}});
const p=await ctx.newPage();
p.on('pageerror',e=>console.log(e.message));
await p.route(/^https?:/,r=>r.abort());
await p.setContent('<!doctype html><style>body{font:16px Arial;background:#f8f6ee;color:#102e28;margin:20px}section{display:flex;align-items:center;margin-top:12px}section b{width:170px}button{padding:10px}</style><main></main>');
await p.addStyleTag({path:'test-results/pilot24/out.css'});
await p.addScriptTag({path:'test-results/pilot24/out.js'});
await p.waitForTimeout(2200);
console.log((await p.locator('body').innerText()).slice(-280));
console.log(await p.locator('#s2').innerHTML());await p.screenshot({path:dir+'engines.png',fullPage:true});
await p.locator('#play').click({timeout:1800});
await p.waitForTimeout(1800);
await ctx.close();await p.video().saveAs(dir+'engines.webm');await p.video().delete()
}finally{await b.close()}