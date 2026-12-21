"use client";
import { Exact } from "./exact";
import { useState, useEffect, type ReactNode } from "react";

import { api, type Schema } from "../lib/api";
import { Plates } from "./plates";
import { Panel } from "./ui";
import { eventLink } from "./activity";

type Ledger = Schema<"SettlementView">;
export function Status({text}:{text:string}) {
  return <div className="record-state" data-state={text}><span>{text.replaceAll("_"," ")}</span></div>;
}
export function DisputeWindow({ledger,id,tranche}:{ledger?:Ledger;id:string;tranche:Schema<"TrancheView">}) {
  if(tranche.state!=="DISPUTED")return null;
  const m=ledger?.milestones.find(row=>row.milestoneId===id);
  const iso=resolutionEnd(m,tranche);
  return <div className="notice">
    <strong>{iso ? <>Resolver deadline · <time dateTime={iso}>{iso.slice(0,10)} {iso.slice(11,19)} UTC</time></> : "Deadline unavailable. Refresh chain data."}</strong>
    <p>Only the named resolver can split this share before the deadline. The signed fallback applies from the deadline. Other shares remain independent.</p>
  </div>;
}

export function resolutionEnd(m:Schema<"MilestoneSnapshot">|undefined,tranche:Schema<"TrancheView">) {
  const pinned=m?.tranches.some(t=>t.payee===tranche.payee && t.disputedAt===tranche.disputedAt && t.state===tranche.state);
  const until = new Date((Number(tranche.disputedAt)+Number(m?.resolutionSeconds))*1000);
  return pinned && Number(tranche.disputedAt)>0 && Number(m?.resolutionSeconds)>0 &&
    Number.isFinite(until.valueOf()) ? until.toISOString() : null;
}
export function Allocation({ledger,currency}:{ledger:Ledger;currency:string}){
  const {budget,paid,outstanding,refunded}=ledger.summary;
  const total=BigInt(budget);
  const held=ledger.milestones.flatMap(m=>m.tranches).filter(t=>t.state==="DISPUTED")
    .reduce((sum,t)=>sum+BigInt(t.amount),0n);
  if(!total && !held && !BigInt(outstanding) && !BigInt(refunded) && !BigInt(paid))return <p>No funded balance in this snapshot.</p>;
  if(total<=0n || BigInt(paid)<0n || BigInt(refunded)<0n || held<0n || held>BigInt(outstanding)||BigInt(paid)+BigInt(refunded)+BigInt(outstanding)!==total)
    return <p role="alert">Allocation breakdown unavailable. Refresh to reconcile.</p>;
  const slices=[BigInt(paid),BigInt(outstanding)-held,held,BigInt(refunded)];
  return <>
    <div className="strata" aria-hidden="true">{slices.map((v,i)=><i key={i} style={{flexGrow:Number(v*1000000n/total)}}/>)}</div>
    <div className="legend keyline" style={{display:"grid",gridTemplateColumns:"repeat(auto-fit,minmax(min(100%, 9rem),1fr))"}}>
      {["Paid","Pending","Disputed","Refunded"].map((label,i)=>
        <span key={label} style={{overflowWrap:"anywhere"}}>{label}
          <strong style={{display:"block",fontVariantNumeric:"tabular-nums"}}><Exact value={String(slices[i])}/> {currency}</strong>
        </span>)}
    </div>
    {held>0n && <div className="subtotal-note">Outstanding includes <strong><Exact value={String(held)}/> {currency}</strong> disputed.</div>}
  </>;
}
export function Recent({id,revision}:{id:string;revision:number}){
  const [page,setPage]=useState<Schema<"ActivityPage">>();
  const [attempt,setAttempt]=useState(0);
  const [failed,setFailed]=useState(false);
  useEffect(()=>{
    let live=true;
    setFailed(false);setPage(undefined);
    api<Schema<"ActivityPage">>("/projects/"+id+"/activity?limit=3")
      .then(p=>{if(live)setPage(p)}).catch(()=>{if(live)setFailed(true)});
    return ()=>{live=false};
  },[id,revision,attempt]);
  return <Panel title="Recent activity">
    {failed?<button onClick={()=>setAttempt(x=>x+1)}>Activity unavailable · retry</button>:!page?<p role="status">Reading updates…</p>:!page.items.length?<p>No project events yet.</p>:page.items.map(item=>
      <a className="index-row" key={item.event_key} href={eventLink(id,item.event_key)}>
        <span>{item.headline}<small>{item.at_time?new Date(item.at_time).toLocaleString():"Time unavailable"}</small></span>↗
      </a>)}
  </Panel>;
}
export type Destination="dispute"|"agreement"|"client"|"evidence"|"project"|"settings"|"activity";
type Entry=[Destination,string,ReactNode];
export function Dispatch({items,funds,role,go,secondary}:{secondary?:ReactNode;items:Entry[];funds:ReactNode;role:string;go:(to:Destination)=>void}) {
  const [first,...rest]=items;
  return <div className="dispatch-desk">
    <section className="priority">
      <div><div className="kicker">{role} / Next step</div>
        <h2>{first[1]}</h2><p>{first[2]}</p>
        <button className="primary" onClick={()=>go(first[0])}>{first[0]==="dispute"?"Review disputes":first[0]==="client"?"Review submissions":"Open "+first[0]} →</button>
        {secondary}
      </div><Plates compact selected={first[0]==="agreement"?0:first[0]==="dispute"?2:1}/>
    </section>
    {funds}
    {rest.length>0 && <Panel title="Related work" className="review-index">
      {rest.map(([to,title,hint],i)=><button className="index-row" key={i} onClick={()=>go(to)}>
        <span className="kicker">{String(i+1).padStart(2,"0")}</span><strong>{title}</strong><span>{hint}</span><b>↗</b>
      </button>)}
    </Panel>}
  </div>;
}
