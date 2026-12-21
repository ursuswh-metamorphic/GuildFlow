import {chromium} from '@playwright/test';
import {resolve,sep} from 'node:path';
import fs from 'node:fs';
const b=await chromium.launch({channel:'chrome'}),base=resolve('test-results/player24/dist');
try{
const p=await b.newPage({viewport:{width:850,height:620}});
p.on('pageerror',e=>console.log(e.message));
await p.route('**/*',async r=>{
 const url=new URL(r.request().url());
 if(url.origin!=='http://127.0.0.1:3030')return r.abort();
 const file=resolve(base,'.'+url.pathname);
 if(file.startsWith(base+sep)&&fs.existsSync(file)&&fs.statSync(file).isFile())return r.fulfill({path:file});
 if(url.pathname==='/northstar/scene-1')return r.fulfill({path:base+'/index.html'});
 return r.abort();
});
for(const i of [0,14,40]){
await p.goto('http://127.0.0.1:3030/northstar/scene-1?frame='+i);
await p.waitForTimeout(1600);console.log((await p.locator('body').innerText()).slice(0,100));
await p.screenshot({path:'docs/design/redesign-v2.4/pilots/frame-'+i+'.png'});
}
}finally{await b.close()}