import { units, type Schema } from "../lib/api";
import { Detail } from "./ui";
export function VersionComparison({
  versions,
}: {
  versions: Schema<"AgreementView">[];
}) {
  const sorted = [...versions].sort((a, b) =>
    Number(BigInt(b.version) - BigInt(a.version)),
  );
  const current = sorted[0],
    previous = sorted.find((a) => a.version !== current?.version);
  if (!current || !previous) return null;
  return (
    <Detail title={"Compare v" + previous.version + " and v" + current.version}>
      <div className="diff">
        {[previous, current].map((a) => (
          <section key={a.id}>
            <div className="kicker">
              Version {a.version} · {a.status}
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
