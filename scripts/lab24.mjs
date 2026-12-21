import {chromium} from '@playwright/test';
import fs from 'node:fs';
import sharp from 'sharp';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
const root='docs/design/redesign-v2.4/',round=Number(process.argv[2]),path=root+'lab/',out=root+'arena/r'+round+'/';
fs.mkdirSync(out,{recursive:true});
const font=pathToFileURL(process.cwd()+'/apps/web/public/fonts/dmsans/font.ttf').href;
fs.mkdirSync('test-results',{recursive:true});
fs.writeFileSync('test-results/host24.html',`<!doctype html><html lang="en"><meta charset="utf-8"><style>@font-face{font-family:DM;src:url("${font}");font-weight:100 1000}*{box-sizing:border-box}body{margin:0;background:#f8f6ee;color:#102e28;font-family:DM,Arial,sans-serif}</style><main></main></html>`);
const b=await chromium.launch({channel:'chrome'});
const file=pathToFileURL(process.cwd()+'/test-results/host24.html').href;
const salt=s=>createHash('sha256').update('press-v24-'+round+s).digest('hex');
try{for(const g of process.argv.slice(3)){
 const ids=(g==='R'?['A3','B2','C1','D2','F3']:[1,2,3].map(i=>g+i)).filter(id=>fs.existsSync(path+id+'/'+round+'.js')).sort((a,b)=>salt(a).localeCompare(salt(b)));
 const rows=[],tiles=[],mapping={};
 await Promise.all(ids.map(async(id,i)=>{
 const label=g+'XYZVW'[i];mapping[label]=id;
 const motion=g==='E';
 const ctx=await b.newContext({viewport:{width:390,height:680},...(motion?{recordVideo:{dir:'test-results/labvideo',size:{width:390,height:680}}}:{})});
 const page=await ctx.newPage();page.setDefaultTimeout(2600);
 page.on('pageerror',e=>console.error(id,e.message));
 await page.route(/^https?:/,route=>route.abort());
 for(let scene=0;scene<(motion?11:1);scene++){
 for(let w of (scene?[390]:[390,320,768,1440])){
 const h=w===1440?900:680;
 await page.setViewportSize({width:w,height:h});
 await page.goto(file+'?scene='+scene);await page.addScriptTag({path:path+id+'/'+round+'.js'});
 await page.evaluate(()=>document.fonts.ready);await page.waitForTimeout(80);
 const metrics=await page.evaluate(()=>({overflow:document.documentElement.scrollWidth-innerWidth,height:document.documentElement.scrollHeight,words:document.body.innerText.split(/\s+/).length}));
 const snap=async suffix=>page.screenshot({path:out+label+'-'+w+'-'+scene+suffix+'.png'});
 if(!scene){const shot=await snap('');if(w===390)tiles[2*i]=shot}
 const demo=page.locator('[data-demo]').first();
 const t=Date.now();await demo.click().catch(()=>console.log('miss',id,w,scene));
 const ms=Date.now()-t;
 if(motion){await page.waitForTimeout(850);if(w===390)await snap("-mid");await page.waitForTimeout(2250);}
 const open=await page.evaluate(()=>document.body.innerText.includes('44444444')||document.body.innerText.includes('4444 4444'));
 rows.push({label,w,scene,...metrics,open,ms});
 if(w===390||w===320){const shot=await snap('-open');if(w===320)tiles[2*i+1]=shot}
 }
 }
 await ctx.close();if(motion){await page.video().saveAs(out+label+'.webm');await page.video().delete()}
 }));
 if(tiles.length)await sharp({create:{width:710,height:680*ids.length,channels:3,background:'#999'}}).composite(tiles.map((input,i)=>({input,left:i%2?390:0,top:680*Math.floor(i/2)}))).resize().png().toFile(out+g+'-sheet.png');
 fs.writeFileSync(out+g+'-key.json',JSON.stringify(mapping)+'\n');fs.writeFileSync(out+g+'-metrics.json',JSON.stringify(rows,null,1)+'\n');console.log(g,ids,rows.filter(r=>r.overflow||(!r.open&&g!=='E')).length);
}}finally{await b.close()}