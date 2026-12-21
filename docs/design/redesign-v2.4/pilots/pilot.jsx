import React from 'react';
import {createRoot} from 'react-dom/client';
import {Bar as Segment} from '@visx/shape';
import {BarChart,Bar,XAxis,YAxis} from 'recharts';
import {ReactFlow} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import {Infographic} from '@antv/infographic';
import {animate} from 'motion';
import {easeInOutCubic} from '@motion-canvas/core';
import lottie from 'lottie-web';
import source from './lottie.json';
import lucide from '@iconify-json/lucide/icons.json';
import ph from '@iconify-json/ph/icons.json';
import tabler from '@iconify-json/tabler/icons.json';
import {iconToSVG,getIconData} from '@iconify/utils';
const colors=['#116551','#829d90','#ad5605'];
const values=[1200000,1500000,300000];
let pct=values.map(n=>n/30000);
const hosts=['Native','Recharts','visx','AntV · checks','React Flow · relation','Lottie Web · layers','Motion · disclosure','Motion Canvas · timing'];
const names=['Scope','Evidence','Funds','Dispute','Review'];
function family(set,keys){
 return <div style={{display:'flex'}}>{keys.map((k,i)=>{
 const icon=getIconData(set,k);
 if(!icon)throw Error(k);
 const {body,attributes}=iconToSVG(icon,{height:20});
 return <span key={k} style={{width:82,display:'grid',justifyItems:'center',gap:4}}><svg viewBox={attributes.viewBox} width={20} height={20} dangerouslySetInnerHTML={{__html:body}}/>{names[i]}</span>})}</div>}
function Lab(){return <>
<h2>Northstar · three ways to read the same record</h2>
{[family(lucide,['file-text','paperclip','wallet','flag','search']),family(tabler,['file-text','paperclip','wallet','flag','search']),family(ph,['file-text','paperclip','wallet','flag','magnifying-glass'])].map((f,i)=><div style={{display:'flex',marginBlock:16}} key={i}><b style={{width:116}}>{['Lucide','Tabler','Phosphor'][i]}</b>{f}</div>)}
<p>3.000000 tUSD8 · paid 1.200000 · pending 1.500000 · disputed 0.300000</p>
{hosts.map((h,i)=><section key={h}><b>{h}</b><div id={'s'+i} style={{width:400,height:[32,32,32,145,108,112,42,40][i]}}>
{[
<div style={{display:'flex'}}>{pct.map((v,i)=><div key={i} style={{width:v+'%',height:20,background:colors[i]}}/>)}</div>,
<BarChart layout="vertical" width={400} height={28} margin={{left:0,right:0,top:0,bottom:0}} data={[{name:'M1',...values}]}><XAxis hide type="number" domain={[0,3000000]}/><YAxis hide dataKey="name" type="category"/>{values.map((_,i)=><Bar key={i} dataKey={String(i)} stackId="one" fill={colors[i]} isAnimationActive={false}/>)}</BarChart>,
<svg width={400} height={24}>{pct.map((v,i)=><Segment key={i} width={4*v} height={20} x={4*pct.slice(0,i).reduce((a,b)=>a+b,0)} y={0} fill={colors[i]}/>)}</svg>,null,
<ReactFlow fitView nodes={['M1 · Delivery','PR #42 · source verified'].map((label,i)=>({id:String(i),data:{label},position:{x:i*194,y:0},sourcePosition:'right',targetPosition:'left'}))} edges={[{id:'link',source:'0',target:'1'}]} />,null,
<button id="play">↻　Review PR #42</button>,
<svg width="400" height="40">{Array.from({length:30},(_,i)=><circle key={i} cx={i*13+4} cy={34-28*easeInOutCubic(i/29)} r="3" fill="#116551"/>)}</svg>][i]}</div></section>)}</>}
createRoot(document.querySelector('main')).render(<Lab/>);
setTimeout(()=>{
 const graphic=new Infographic({container:'#s3',width:400,height:145});
 graphic.render('infographic list-row-horizontal-icon-arrow\ndata\n  lists\n    - label Source\n      desc Verified\n    - label Inclusion\n      desc Unknown\n    - label Acceptance\n      desc Pending\ntheme\n  palette #116551 #486258 #ad5605');
 const a=lottie.loadAnimation({container:document.querySelector('#s5'),renderer:'svg',loop:false,autoplay:true,animationData:source});
 document.querySelector('#play').onclick=e=>{animate(e.currentTarget,{rotate:[0,2,0],opacity:[1,.65,1]},{duration:.3});a.goToAndPlay(0,true)};
},400);