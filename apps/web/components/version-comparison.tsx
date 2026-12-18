import { useState } from "react";
import { units, type Schema } from "../lib/api";
import { Detail } from "./ui";
export function VersionComparison({
  versions, active,
}: {
  active?: string;
  versions: Schema<"AgreementView">[];
}) {
  const sorted = [...versions].sort((a, b) =>
    Number(BigInt(b.version) - BigInt(a.version)),
  );
  const [baseId, setBaseId] = useState("");
  const [targetId, setTargetId] = useState("");
  const current = sorted.find(a => a.id === targetId) ?? sorted[0];
  const alternatives = sorted.filter(a => a.version !== current?.version);
  const previous = alternatives.find(a => a.id === baseId)
    ?? alternatives.find(a => a.version === active) ?? alternatives[0];
  if (!current || !previous) return null;
  return (
    <Detail title={"Compare v" + previous.version + " and v" + current.version}>
      <p>Compare two loaded records. Selecting a version here does not change the active agreement.</p>
      <div className="diff">
        <label className="field">Compare from
          <select value={previous.id} onChange={e=>setBaseId(e.target.value)}>
            {alternatives.map(a=><option key={a.id} value={a.id}>v{a.version} · {a.status}</option>)}
          </select>
        </label>
        <label className="field">Compare with
          <select value={current.id} onChange={e=>{setTargetId(e.target.value);setBaseId("")}}>
            {sorted.map(a=><option key={a.id} value={a.id}>v{a.version} · {a.status}</option>)}
          </select>
        </label>
      </div>
      <p role="status">Scope {previous.manifest.scope===current.manifest.scope?"unchanged":"changed"} · Acceptance criteria {previous.manifest.acceptanceCriteria===current.manifest.acceptanceCriteria?"unchanged":"changed"}. Review each milestone and allocation below.</p>
      <div className="diff">
        {[previous, current].map((a) => (
          <section key={a.id}>
            <div className="kicker">
              Version {a.version} · {a.status} {a.version===active && "· Active version"}
            </div>
            <h3>{a.manifest.title}</h3>
            <p>{a.manifest.scope}</p>
            <p>{a.manifest.acceptanceCriteria}</p>
            {a.manifest.milestones.map((m) => (
              <div key={m.milestoneId}>
                <strong>{m.title}</strong>
                <p>Due {new Date(Number(m.submissionDeadline)*1000).toISOString()}</p>
                <p>Budget {units(m.budget)} · Token {m.token}</p>
                {m.allocations.map(row=><div className="line" key={row.payee}><code>{row.payee}</code><strong>{units(row.amount)}</strong></div>)}
                <p>{m.scope}</p>
                <p>{m.acceptanceCriteria}</p>
              </div>
            ))}
          </section>
        ))}
      </div>
      <p>
        Funded terms stay attached to the version used at funding. Signatures
        apply to the complete readable candidate.
      </p>
    </Detail>
  );
}
