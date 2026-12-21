import { resolutionEnd } from "./dispatch";
import { Exact } from "./exact";
import { useEffect, useId, useRef, useState } from "react";
import { units, type Schema } from "../lib/api";
import { tokenUnits } from "../lib/authoring";
import { Detail, Field } from "./ui";

type Share = Schema<"TrancheView">;
type Snapshot = Schema<"MilestoneSnapshot">;
type Evidence = Schema<"EvidenceView">;

export function CaseRecord({snapshot,share,agreements}:{
  snapshot?:Snapshot; share:Share; agreements:Schema<"AgreementView">[];
}) {
  const term=agreements.find(a=>a.version===snapshot?.version)?.manifest.milestones
    .find(m=>m.milestoneId===snapshot?.milestoneId);
  const history = ([["Submitted",share.submittedAt],["Accepted",share.acceptedAt],["Disputed",share.disputedAt]] as const)
    .filter(([,at])=>Number(at)>0 && Number.isFinite(new Date(Number(at)*1000).valueOf()));
  return <section className="case-brief">
    <strong>1 · Funding terms · {snapshot ? "v"+snapshot.version : "unavailable"}</strong>
    {term ? <><h4>{term.title}</h4><p>{term.scope}</p><strong>Acceptance criteria</strong><p>{term.acceptanceCriteria}</p></>
      : <p>Matching terms are not loaded. Check the funding version in Agreement center before deciding.</p>}
    {history.length ? <ol className="case-history" aria-label="Share history">
      {history.map(([label,at])=>{
        const iso = new Date(Number(at)*1000).toISOString();
        return <li key={label}>{label} · <time dateTime={iso}>{iso.slice(0,10)} {iso.slice(11,19)} UTC</time></li>;
      })}
    </ol> : <p>Event dates unavailable. Refresh before relying on the timeline.</p>}
    <strong>2 · Compare accounts</strong>
    <p>Read each statement against the criteria. A missing account does not imply agreement.</p>
  </section>;
}

function Award({amount,currency,share,milestone}:{amount:string;currency:string;share:Share;milestone:Snapshot}){
  const end=resolutionEnd(milestone,share);
  const [value,setValue]=useState("");
  const id = useId();
  const input = useRef<HTMLInputElement>(null);
  const preview = useRef<HTMLDivElement>(null);
  let error = "";
  let split;
  if(value){
    try{
      const award = tokenUnits(value);
      const rest = BigInt(amount)-BigInt(award);
      if(rest<0n) error="Award exceeds the disputed share. Enter up to "+units(amount)+" "+currency+".";
      else split = <>
        <small>Preview only · no payment</small><div>Payee <strong><Exact value={award}/> {currency}</strong></div>
        <div>Client refund <strong><Exact value={String(rest)}/> {currency}</strong></div>
      </>;
    }catch{error="Use a nonnegative amount with up to six decimal places."}
  }
  useEffect(()=>{
    input.current?.setCustomValidity(error);
  },[error]);
  useEffect(()=>{
    const viewport = window.visualViewport;
    const reveal = ()=>{
      const field = input.current;
      const result = preview.current;
      if(!field || !result || document.activeElement!==field)return;
      const top = viewport?.offsetTop ?? 0;
      const bottom = top + (viewport?.height ?? window.innerHeight);
      const delta = result.getBoundingClientRect().bottom - bottom + 8;
      const room = field.getBoundingClientRect().top - top - 8;
      if(delta>0 && room>0) window.scrollBy(0,Math.min(room,delta));
    };
    const frame = requestAnimationFrame(reveal);
    viewport?.addEventListener("resize",reveal);
    window.addEventListener("resize",reveal);
    return ()=>{
      cancelAnimationFrame(frame);
      viewport?.removeEventListener("resize",reveal);
      window.removeEventListener("resize",reveal);
    };
  },[value]);
  return <>
    <h4>4 · Preview the split</h4>
    <div className="split-context">
    <p className="split-source">{milestone.milestoneId} · v{milestone.version} · <Exact value={amount}/> {currency} disputed<br/>Payee <code className="payee-address">{share.payee.slice(0,2)}{share.payee.slice(2).match(/.{1,4}/g)?.map((chunk,i)=><span key={i}>{chunk}</span>)}</code>{end ? <><time dateTime={end}>{end.slice(0,10)} {end.slice(11,19)} UTC</time>Resolver deadline · signed fallback from this time.</> : "Deadline unavailable. Refresh chain data."}</p>
    <div>
    <label className="field">Payee award ({currency})
      <input ref={input} required name="award" inputMode="decimal" value={value}
        aria-invalid={!!error} aria-describedby={id} onChange={e=>setValue(e.target.value)}/>
    </label>
    <div id={id} ref={preview} className="split-preview" role="status" aria-atomic="true">
      {error || split || "Enter the payee amount from zero to "+units(amount)+" "+currency+"."}
    </div>
    </div></div>
    {!split && <p>Draft only. Recording the rationale does not execute a payment.</p>}
  </>;
}

export function CaseFields({choices,resolver,currency,evidence,inspect,more}:{
  choices:{m:Snapshot;t:Share}[]; resolver:boolean;currency:string;
  evidence?:Evidence[];inspect:(e:Evidence)=>void;more:boolean;
}){
  const [key,setKey]=useState("");
  const selected=choices.find(({m,t})=>m.milestoneId+"|"+t.payee===key);
  return <>
    {!choices.length && <p role="status">No eligible shares loaded. Refresh the project and check the share status.</p>}
    <label className="field">Eligible share
      <select name="case" required value={selected?key:""} onChange={e=>setKey(e.target.value)}>
        <option value="">Choose a share to review</option>
        {choices.map(({m,t})=><option key={m.milestoneId+t.payee} value={m.milestoneId+"|"+t.payee}>
          {m.milestoneId} · v{m.version} · {t.payee} · {units(t.amount)} {currency}
        </option>)}
      </select>
    </label>
    <p>Changing the share clears this draft and its citations.</p>
    {selected && <div key={key}>
      <strong>Dispute file · {selected.m.milestoneId} · funding v{selected.m.version} · <Exact value={selected.t.amount}/> {currency}</strong>
      <p>Payee <code>{selected.t.payee}</code></p>
      <p>Client <code>{selected.m.client || "Unavailable"}</code></p>
      <h4>{resolver && "3 · "}Supporting records</h4>
      <p>Inspect the source before citing a record. Verification alone cannot establish work quality.</p>
      {!evidence?.length && <p>No records loaded. Missing evidence does not establish fault.</p>}
      {!!evidence?.length && !evidence.some(e=>e.record.milestoneId===selected.m.milestoneId) &&
        <p>No loaded records match this milestone. Check the evidence list for gaps.</p>}
      {evidence?.slice().sort((a,b)=>Number(b.record.milestoneId===selected.m.milestoneId)-Number(a.record.milestoneId===selected.m.milestoneId)).map(e=><div className="citation-row" key={e.id}>
        <label className="check"><input type="checkbox" name="citation" value={e.id}/>
          <span>{e.record.summary || e.record.sourceId}
          <small>{e.record.verificationLevel.replaceAll("_"," ")} · {e.record.milestoneId===selected.m.milestoneId?"Same milestone":e.record.milestoneId?"Other milestone":"Milestone unspecified"}</small></span>
        </label>
        <button type="button" onClick={()=>inspect(e)}>Inspect source ↗</button>
      </div>)}
      {more && <p>Only loaded evidence is listed. Use More records for selection above to load the next page.</p>}
      <Detail title="Reference another record by ID"><Field name="evidence" label="Additional IDs, comma separated" required={false}/></Detail>
      <Field name="rationale" label="Rationale" type="textarea" />
      {resolver && <Award amount={selected.t.amount} currency={currency} share={selected.t} milestone={selected.m}/>}
    </div>}
  </>;
}
