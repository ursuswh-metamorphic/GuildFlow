import sharp from "sharp";
import {mkdirSync,writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
const root="docs/design/redesign-v2.3/",[stage,...entries]=process.argv.slice(2);
if(!entries.length||![stage,...entries].every(x=>/^[a-z0-9-]+$/.test(x)))throw Error("arena parameters");
const dir=root+"arena/"+stage+"/";
mkdirSync(dir,{recursive:true});
const views="landing onboarding dashboard agreement discussion evidence change escrow dispute".split(" ");
const order=s=>createHash("sha256").update(stage+"-northstar-231-"+s).digest("hex");
const mix=list=>list.sort((a,b)=>order(a).localeCompare(order(b)));
const keys=Object.fromEntries(mix(entries).map((e,i)=>[String.fromCharCode(65+i),e]));
const pairs=[];
for(const [key,id] of Object.entries(keys)){
 for(const other of Object.keys(keys).filter(x=>x>key))pairs.push(order(key+other)[0]<"8"?key+other:other+key);
 for(const [w,x,y,cols] of [[1440,464,290,3],[390,208,450,5],[768,332,389,3],[320,208,481,5]]){
  let inputs=[];
  for(const [i,name] of views.entries()){
   const input=await sharp(root+"views/"+id+"/"+name+"-"+w+".png").resize(x,y,{fit:'contain',background:'#bbb'}).png().toBuffer();
   inputs.push({input,left:(i%cols)*(x+8),top:Math.floor(i/cols)*(y+8)});
  }
  await sharp({create:{width:cols*(x+8)-8,height:Math.ceil(9/cols)*(y+8)-8,channels:3,background:"#bbb"}}).composite(inputs).png().toFile(dir+key+"-"+w+".png");
 }
}
writeFileSync(dir+"order.json",JSON.stringify(mix(pairs))+"\n");
writeFileSync(dir+"key.json",JSON.stringify(keys)+"\n");
