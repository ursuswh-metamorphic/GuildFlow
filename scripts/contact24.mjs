import {chromium} from "@playwright/test";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";
const b=await chromium.launch({channel:process.env.CI?undefined:"chrome"});
try{
 for(const source of process.argv.slice(2)){
  if(!/^(arena\/r[123]\/E[XYZ]|views\/[a-z]+\/[A-Za-z]+|feedback\/[a-z-]+)$/.test(source))throw Error("source");
  const file=resolve("docs/design/redesign-v2.4",source);
  const page=await b.newPage();
  await page.goto(pathToFileURL(file+".webm").href);
  await page.waitForFunction(()=>document.querySelector("video")?.readyState>=2);
  const info=await page.evaluate(async()=>{
   const v=document.querySelector("video");
   v.pause();
   const w=v.videoWidth>v.videoHeight?360:180,h=Math.round(w*v.videoHeight/v.videoWidth);
   const c=document.createElement("canvas");
   c.width=w*3;c.height=h*2;
   const context=c.getContext("2d");
   for(let i=0;i<6;i++){
    const seek=new Promise(resolve=>v.addEventListener("seeked",resolve,{once:true}));
    v.currentTime=v.duration*(i+0.5)/6;
    await seek;context.drawImage(v,i%3*w,Math.floor(i/3)*h,w,h);
   }
   const info=[v.duration,v.videoWidth,v.videoHeight];
   document.body.replaceChildren(c);document.body.style="margin:0";
   return info;
  });
  await page.locator("canvas").screenshot({path:file+"-frames.png"});
  await page.close();console.log(source,info);
 }
}finally{await b.close()}
