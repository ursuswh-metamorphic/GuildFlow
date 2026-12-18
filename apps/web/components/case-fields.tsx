import { useState } from "react";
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
  return <section className="case-brief">
    <strong>Funding terms · {snapshot ? "v"+snapshot.version : "unavailable"}</strong>
    {term ? <><h4>{term.title}</h4><p>{term.scope}</p><strong>Acceptance criteria</strong><p>{term.acceptanceCriteria}</p></>
      : <p>Matching terms are not loaded. Check the funding version in Agreement center before deciding.</p>}
    <ol className="case-history">
      {([["Submitted",share.submittedAt],["Accepted",share.acceptedAt],["Disputed",share.disputedAt]] as const)
        .filter(([,at])=>Number(at)>0 && Number.isFinite(new Date(Number(at)*1000).valueOf()))
        .map(([label,at])=><li key={label}>{label} · {new Date(Number(at)*1000).toISOString()}</li>)}
    </ol>
    <p>Check both accounts against the signed criteria. A verified source alone cannot establish quality.</p>
  </section>;
}

function Award({amount,currency}:{amount:string;currency:string}){
  const [value,setValue]=useState("");
  let preview="Enter the payee amount to preview both shares.";
  if(value){
    try{
      const award=tokenUnits(value);
      const rest=BigInt(amount)-BigInt(award);
      preview=rest<0n ? "Award exceeds the disputed share." :
        "Payee "+units(award)+" · Client refund "+units(String(rest))+" "+currency;
    }catch{preview="Use a nonnegative amount with up to six decimal places."}
  }
  return <>
    <label className="field">Payee award ({currency})
      <input required name="award" inputMode="decimal" value={value} onChange={e=>setValue(e.target.value)}/>
    </label>
    <div className="split-preview" role="status">{preview}</div>
    <p>Draft only. Recording the rationale does not execute a payment.</p>
  </>;
}

export function CaseFields({choices,resolver,currency,evidence,inspect,more}:{
  choices:{m:Snapshot;t:Share}[]; resolver:boolean;currency:string;
  evidence?:Evidence[];inspect:(e:Evidence)=>void;more:boolean;
}){
  const [key,setKey]=useState("");
  const selected=choices.find(({m,t})=>m.milestoneId+"|"+t.payee===key);
  return <>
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
      <strong>Dispute file · {selected.m.milestoneId} · funding v{selected.m.version} · {units(selected.t.amount)} {currency}</strong>
      <p>Payee <code>{selected.t.payee}</code></p>
      <p>Client <code>{selected.m.client || "Unavailable"}</code></p>
      <h4>Supporting records</h4>
      <p>Inspect the source and any conflicting accounts. Select only relevant citations.</p>
      {!evidence?.length && <p>No records loaded. Missing evidence does not establish fault.</p>}
      {evidence?.map(e=><div className="citation-row" key={e.id}>
        <label className="check"><input type="checkbox" name="citation" value={e.id}/>
          <span>{e.record.summary || e.record.sourceId}
          <small>{e.record.verificationLevel.replaceAll("_"," ")} · {e.record.milestoneId===selected.m.milestoneId?"Same milestone":"Other milestone"}</small></span>
        </label>
        <button type="button" onClick={()=>inspect(e)}>Inspect source ↗</button>
      </div>)}
      {more && <p>Only loaded evidence is listed. Use More records for selection above to load the next page.</p>}
      <Detail title="Reference another record by ID"><Field name="evidence" label="Additional IDs, comma separated" required={false}/></Detail>
      <Field name="rationale" label="Rationale" type="textarea" />
      {resolver && <Award amount={selected.t.amount} currency={currency}/>}
    </div>}
  </>;
}
