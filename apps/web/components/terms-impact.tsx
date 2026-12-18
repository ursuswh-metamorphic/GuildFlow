import { units, type Schema } from "../lib/api";
import { Detail } from "./ui";

type Milestone = Schema<"Milestone">;
type Change = [string, string | undefined, string | undefined];

function deadline(seconds: string) {
  const date = new Date(Number(seconds) * 1000);
  return Number.isFinite(date.valueOf()) ? date.toISOString() : seconds + " Unix seconds";
}

function changedFields(from?: Milestone, to?: Milestone) {
  const fields: Change[] = [];
  const compare = (label: string, read: (m: Milestone) => string) => {
    const before = from && read(from);
    const after = to && read(to);
    if (before !== after) fields.push([label, before, after]);
  };
  compare("Title", m => m.title);
  compare("Work required", m => m.scope);
  compare("Acceptance criteria", m => m.acceptanceCriteria);
  compare("Submit by", m => deadline(m.submissionDeadline));
  compare("Review window", m => m.reviewSeconds + " seconds");
  compare("Challenge window", m => m.challengeSeconds + " seconds");
  compare("Resolution window", m => m.resolutionSeconds + " seconds");
  compare("Token", m => m.token);
  compare("Budget in token units", m => units(m.budget));
  const recipients = new Set([...(from?.allocations ?? []), ...(to?.allocations ?? [])].map(a => a.payee));
  for (const payee of recipients) {
    const share = (m?: Milestone) => {
      const a = m?.allocations.find(item => item.payee === payee);
      return a && (units(a.amount) + " token units · timeout fallback " + a.fallbackPayeeBps + "/10,000 to payee");
    };
    const before = share(from), after = share(to);
    if (before !== after) fields.push(["Share · " + payee, before, after]);
  }
  return fields;
}

export function TermsImpact({ before, after, removed, labels }: {
  before: Milestone[];
  after: Milestone[];
  // A proposal is a patch. Omission only means removal for full manifests.
  removed?: string[];
  labels: [string, string];
}) {
  const left = new Map(before.map(m => [m.milestoneId, m]));
  const right = new Map(after.map(m => [m.milestoneId, m]));
  const ids = new Set([...right.keys(), ...(removed ?? left.keys())]);
  const rows = Array.from(ids).map(id => {
    const a = left.get(id), b = right.get(id);
    return { id, a, b, fields: changedFields(a, b) };
  }).filter(row => row.fields.length || !row.a || !row.b);
  return (
    <section aria-label="Obligation changes" style={{ overflowWrap: "anywhere" }}>
      <h4>Milestone changes · {rows.length}</h4>
      <p>Compare exact terms by milestone and payee. Funded terms remain pinned to their funding version.</p>
      {rows.map(({id, a, b, fields}) =>
        !a && !b ? <p key={id}>Removal cannot be matched to the loaded version · {id}</p> :
        <Detail key={id} title={(a ? (b ? "Modified" : "Removed") : "Added") + " · " + (b ?? a)!.title}>
          <small>Milestone {id}</small>
          <p>Token {b?.token ?? a?.token}</p>
          {fields.map(([label, oldValue, newValue]) => (
            <div key={label}>
              <strong>{label}</strong>
              <div className="diff">
                {[oldValue, newValue].map((value, i) => (
                  <section key={i}>
                    <small>{labels[i]}</small>
                    <p style={{whiteSpace:"pre-wrap"}}>{value ?? "Absent"}</p>
                  </section>
                ))}
              </div>
            </div>
          ))}
        </Detail>
      )}
    </section>
  );
}

export function SignatureProgress({agreement}: {agreement: Schema<"AgreementView">}) {
  const m = agreement.manifest;
  if (!m.client || !m.resolver || !m.contributors?.length)
    return <p>Required signer details unavailable in this record.</p>;
  const parties = [
    {role:"Client", wallet:m.client},
    ...m.contributors.map((wallet, i) => ({role:"Contributor " + (i+1), wallet})),
    {role:"Resolver", wallet:m.resolver},
  ];
  const signed = new Set(agreement.signatures.map(s => s.signer.toLowerCase()));
  const recorded = parties.filter(p => signed.has(p.wallet.toLowerCase())).length;
  return (
    <Detail title={"Signer records · " + recorded + " of " + parties.length}>
      <p>Every listed party must sign. Votes do not count. Activation is confirmed separately on chain.</p>
      {parties.map(({role,wallet}) => (
        <div key={wallet} style={{overflowWrap:"anywhere"}}>
          <strong>{role}</strong> · {signed.has(wallet.toLowerCase()) ? "Signature recorded" : "No signature in this record"}
          <p><code>{wallet}</code></p>
        </div>
      ))}
      <p>Signature deadline · {deadline(m.signDeadline)}</p>
    </Detail>
  );
}
