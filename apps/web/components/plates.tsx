"use client";
import { useId, useState } from "react";

const layers = [
  ["Scope", "A public PDF is signed. The requested CSV is still a proposal."],
  ["Evidence", "PR #42 has a verified source. The client still reviews the work."],
  ["Shares", "One disputed share stays on hold. Other shares can settle independently."],
] as const;

/** An explanatory print. It never reads or writes project data. */
export function Plates({ selected = 0, compact = false }: { selected?: number; compact?: boolean }) {
  const id = useId();
  return <svg className="plates" viewBox={compact ? "28 24 386 330" : "0 0 520 380"}
    aria-hidden="true" fill="none" stroke="currentColor" strokeLinejoin="round">
    <defs>
      <pattern id={id} width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(32)">
        <path d="M1 0v5" strokeWidth="1.5"/>
      </pattern>
    </defs>
    {!compact && <g strokeWidth=".8">
      {Array.from({length:36},(_,i)=><ellipse key={i} cx="237" cy="192" rx={213-i*2} ry={165-i*1.7}
        transform={`rotate(${i*1.6-32} 237 192)`} opacity=".34"/>)}
      <path d="M16 18h16m-8-8v16m472-8h-16m8-8v16M16 361h16m-8-8v16m472-8h-16m8-8v16"/>
    </g>}
    <path d="M63 102v165M231 13v350M399 102v165" strokeDasharray="3 4"/>
    {[2,1,0].map(n=><g key={n} data-selected={selected===n} transform={`translate(231 ${108+n*74})`}>
      <path d="M-168 0v14L0 99l168-85V0" fill="currentColor"/>
      <path d="M-168 0 0-85 168 0 0 85Z" strokeWidth="2" fill={selected===n?"var(--signal)":"var(--surface)"}/>
      <path d="M-168 0 0-85 168 0 0 85Z M-112 0 0-57 112 0 0 57Z" fillRule="evenodd" fill={`url(#${id})`}/>
      {n===0?<path d="M-84 0 0-43 84 0 0 43Z M-58 0 0 29 58 0 0-29Z M-32 0 0-16 32 0 0 16Z" fillRule="evenodd" fill="currentColor"/>:
        <path d="M-112 0 0 57 112 0 M-90 0 0 46 90 0 M-68 0 0 35 68 0" strokeWidth="2"/>}
      {!compact&&<g>
        <path d="M138 16h56l17-17h14" strokeWidth="1.6"/>
        <circle cx="138" cy="16" r="4" fill="currentColor"/>
        <text x="238" y="4" stroke="none" fill="currentColor" fontFamily="monospace" fontSize="24">0{n+1}</text>
      </g>}
    </g>)}
  </svg>;
}

export function PrintDemo(){
  const [index,setIndex]=useState(0);
  return <figure className="print-demo">
    <div className="print-stage"><Plates selected={index}/></div>
    <figcaption>
      <div className="layer-switch" role="group" aria-label="Explore the example">
        {layers.map(([name],i)=><button type="button" key={name} aria-pressed={i===index}
          onClick={()=>setIndex(i)}>0{i+1} {name}</button>)}
      </div>
      <p aria-live="polite"><strong>Example {index+1} / 3</strong> · {layers[index][1]}</p>
    </figcaption>
  </figure>;
}
