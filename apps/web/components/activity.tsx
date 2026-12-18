"use client";
import { useEffect, useState } from "react";
import { api, type Schema } from "../lib/api";
import { Detail, Feedback, Field, Panel } from "./ui";

type Item = Schema<"ActivityItem">;
type Page = Schema<"ActivityPage">;

export function eventLink(project: string, key: string) {
  return "#activity/" + project + "/" + key;
}

export function History({project, task}: {project:string; task:string}) {
  const [rows,setRows] = useState<Schema<"Revision">[]>([]);
  const [more,setMore] = useState(true);
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState<unknown>();
  async function load() {
    setBusy(true);
    setError(undefined);
    try {
      const last = rows.at(-1)?.revision;
      const result = await api<Schema<"Revision">[]>("/projects/"+project+"/tasks/"+task+
        "/revisions"+(last ? "?before="+last : ""));
      setRows(old => [...old,...result]);
      setMore(result.length===25);
    } catch(e) { setError(e); } finally { setBusy(false); }
  }
  return <>
    <Feedback error={error}/>
    {rows.map(r => <p key={r.revision}>
      <a href={eventLink(project,"task/"+task+"/"+r.revision)}>Revision {r.revision}</a>
      {" · "}{r.observed_at ? new Date(r.observed_at).toLocaleString() : "Legacy snapshot, earlier edits unavailable"}
      {" · "}{r.actor_id || "Actor unavailable"}
    </p>)}
    {more && <button disabled={busy} onClick={()=>void load()}>{busy?"Reading…":rows.length?"Earlier revisions":"Task history"}</button>}
  </>;
}

function Original({project,event}: {project:string;event:string}) {
  const [source,setSource] = useState<Schema<"Source">>();
  const [error,setError] = useState<unknown>();
  useEffect(()=>{
    let active=true;
    api<Schema<"Source">>("/projects/"+project+"/source?event="+encodeURIComponent(event))
      .then(s=>{if(active)setSource(s);}).catch(e=>{if(active)setError(e);});
    return ()=>{active=false;};
  },[project,event]);
  if (error) return <Feedback error={error}/>;
  if (!source) return <p role="status">Reading source…</p>;
  return <Panel title="Original record">
    <h3>{source.title}</h3>
    <p style={{whiteSpace:"pre-wrap"}}>{source.body}</p>
    {source.taskKey && <a href={eventLink(project,source.taskKey)}>Task at the time of this record</a>}
    {source.supersededBy && <p><a href={eventLink(project,"evidence/"+source.supersededBy)}>Superseded · view newer evidence</a></p>}
    {event.startsWith("task/") && <History project={project} task={event.split("/")[1]}/>}
  </Panel>;
}

export function Activity({project,event="",openIssue}:{
  project?:Schema<"ProjectView">; event?:string; openIssue:(id:string)=>void;
}) {
  const inbox=!project;
  const [query,setQuery]=useState("");
  const [cursor,setCursor]=useState("");
  const [pages,setPages]=useState<string[]>([]);
  const [data,setData]=useState<Page>();
  const [error,setError]=useState<unknown>();
  const [busy,setBusy]=useState(false);
  const [retry,setRetry]=useState(0);
  const base=project ? "/projects/"+project.id+"/activity" : "/inbox";
  useEffect(()=>{
    let active=true;
    setData(undefined);
    setError(undefined);
    const params=new URLSearchParams(query);
    if(cursor)params.set("cursor",cursor);
    if(event)params.set("event",event);
    api<Page>(base+"?"+params).then(result=>{if(active)setData(result);})
      .catch(e=>{if(active)setError(e);});
    return ()=>{active=false;};
  },[base,query,cursor,event,retry]);
  async function mark(rows:Item[]) {
    setBusy(true);
    setError(undefined);
    try {
      const keys=await api<string[]>("/inbox/read","POST",{keys:rows.map(r=>r.event_key)});
      setData(page=>page && ({...page,items:page.items.map(r=>keys.includes(r.event_key)?{...r,seen:true}:r)}));
    } catch(e) {setError(e);} finally {setBusy(false);}
  }
  const unread=data?.items.filter(r=>!r.seen) || [];
  return <div className="read-grid activity-grid" style={{overflowWrap:"anywhere"}}>
    <div>
      <Panel title={inbox?"Your notifications":"Project activity"}>
        <p>{inbox?"Only your invitations and updates for your project roles appear here. Read status is personal.":"Newest first. Chain dates show when confirmed logs were observed. Unknown historical dates appear last."}</p>
        <p>Suggestions, votes and reviews never authorize payments.</p>
        {project && !event && <form onSubmit={e=>{
          e.preventDefault();
          const params=new URLSearchParams();
          new FormData(e.currentTarget).forEach((v,k)=>{if(v)params.set(k,String(v));});
          setPages([]);setCursor("");setQuery(params.toString());setRetry(v=>v+1);
        }}>
          <Field label="Search activity and records" name="q" required={false}/>
          <Field label="Activity type" name="kind" required={false}>
            <option value="">All types</option>
            {["TASK","MILESTONE","AGREEMENT","SIGNATURE","ISSUE","DISCUSSION","REVIEW","AI","PROPOSAL","VOTE","EVIDENCE","CHAIN"].map(k=><option key={k}>{k}</option>)}
          </Field>
          <Field label="Actor" name="by" required={false}>
            <option value="">All participants</option>
            {project.parties.map(p=><option key={p.userId} value={p.userId}>{p.role} · {p.walletAddress.slice(0,10)}</option>)}
          </Field>
          <Field label="Record ID" name="entity" required={false}/>
          <Field label="From (UTC)" type="date" name="start" required={false}/>
          <Field label="Through (UTC)" type="date" name="end" required={false}/>
          <button className="primary">Apply filters</button>
          <button type="reset" onClick={()=>{setCursor("");setPages([]);setQuery("");}}>Clear</button>
        </form>}
        {project && event && <a href={eventLink(project.id,"")}>All project activity</a>}
        {inbox && unread.length>0 && <button disabled={busy} onClick={()=>void mark(unread)}>Mark this page read ({unread.length})</button>}
        <Feedback error={error}/>
        {error ? <button onClick={()=>setRetry(v=>v+1)}>Retry read</button> : null}
        {!error && !data && <p role="status">Reading updates…</p>}
        {data && !data.items.length && <p role="status">No matching updates.</p>}
      </Panel>
      {project && event && data && <Original key={event} project={project.id} event={event}/>}
    </div>
    <Panel title={inbox?"Inbox updates":"Timeline"}>
      {data?.items.map(r=>{
        const party=project?.parties.find(p=>p.userId===r.actor_id);
        const issue=r.kind==="ISSUE"?r.entity:["DISCUSSION","REVIEW","AI"].includes(r.kind)?r.related:null;
        return <article className="review-term" key={r.event_key}>
          <p className="kicker">{r.kind} · {inbox && (r.seen?"Read · ":"Unread · ")}
            {r.at_time?new Date(r.at_time).toLocaleString():"Date unavailable"}</p>
          <h3>{r.headline.replaceAll("_"," ")}</h3>
          {inbox && r.kind==="AGREEMENT" && <p>Review the agreement before signing in Agreement center.</p>}
          {inbox && r.kind==="PROPOSAL" && <p>Review the proposal before an advisory vote.</p>}
          {inbox && r.kind==="TASK" && <p>Assigned to you at this revision.</p>}
          {r.actor_id && <p>{party?.role || "Participant"} · {r.actor_id.slice(0,8)}</p>}
          {r.detail && <p>{r.detail.length>240?r.detail.slice(0,240)+"…":r.detail}</p>}
          <div className="activity-actions">{r.project_id && !event && <a href={eventLink(r.project_id,r.event_key)}>Open record</a>}
          {project && issue && <button onClick={()=>openIssue(issue)}>Open discussion</button>}
          {inbox && !r.seen && <button disabled={busy} onClick={()=>void mark([r])}>Mark read</button>}</div>
          <Detail title="Record identifiers"><code>{r.entity}</code><p>{r.related}</p><p>{r.project_id}</p></Detail>
        </article>;
      })}
      {pages.length>0 && <button disabled={busy} onClick={()=>{setCursor(pages.at(-1)!);setPages(p=>p.slice(0,-1));}}>Newer</button>}
      {data?.nextCursor && <button disabled={busy} onClick={()=>{setPages(p=>[...p,cursor]);setCursor(data.nextCursor!);}}>Older</button>}
    </Panel>
  </div>;
}
