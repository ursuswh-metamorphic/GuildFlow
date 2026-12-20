import { WordChanges } from "./word-changes";
import { units, type Schema } from "../lib/api";
import { Detail } from "./ui";

type Milestone = Schema<"Milestone">;
type Impact = "schedule" | "payment" | "delivery" | "title";
type Change = [string, string | undefined, string | undefined, Impact];

function deadline(seconds: string) {
  const date = new Date(Number(seconds) * 1000);
  return Number.isFinite(date.valueOf()) ? date.toISOString().replace("T"," ").replace(".000Z"," UTC") : seconds + " Unix seconds";
}

function changedFields(from?: Milestone, to?: Milestone) {
  const fields: Change[] = [];
  const compare = (category:Impact, label: string, read: (m: Milestone) => string) => {
    const before = from && read(from);
    const after = to && read(to);
    if (before !== after) fields.push([label, before, after, category]);
  };
  compare("title", "Title", m => m.title);
  compare("delivery", "Work required", m => m.scope);
  compare("delivery", "Acceptance criteria", m => m.acceptanceCriteria);
  compare("schedule", "Submit by", m => deadline(m.submissionDeadline));
  compare("schedule", "Review window", m => m.reviewSeconds + " seconds");
  compare("schedule", "Challenge window", m => m.challengeSeconds + " seconds");
  compare("schedule", "Resolution window", m => m.resolutionSeconds + " seconds");
  compare("payment", "Token", m => m.token);
  compare("payment", "Budget in token units", m => units(m.budget));
  const recipients = new Set([...(from?.allocations ?? []), ...(to?.allocations ?? [])].map(a => a.payee));
  for (const payee of recipients) {
    const share = (m?: Milestone) => {
      const a = m?.allocations.find(item => item.payee === payee);
      return a && (units(a.amount) + " token units · timeout fallback " + a.fallbackPayeeBps + "/10,000 to payee");
    };
    const before = share(from), after = share(to);
    if (before !== after) fields.push(["Share · " + payee, before, after, "payment"]);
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
  const affected = rows.flatMap(row => row.fields.map(field => field[3]));
  const cues = [
    affected.includes("schedule") && "Check deadlines",
    affected.includes("payment") && "Check payments and fallback",
    affected.includes("delivery") && "Check delivery requirements",
  ].filter(Boolean);
  return (
    <section aria-label="Obligation changes" style={{ overflowWrap: "anywhere" }}>
      <h4>Milestone changes · {rows.length}</h4>
      {!!cues.length && <strong>{cues.join(" · ")}</strong>}
      <p>Funded shares keep the terms in force at funding.</p>
      {rows.map(({id, a, b, fields}) =>
        !a && !b ? <p key={id}>Removal cannot be matched to the loaded version · {id}</p> :
        <details key={labels.join("/") + id} open={rows.length === 1 && !!a && !!b}>
          <summary>{(a ? (b ? "Modified" : "Removed") : "Added") + " · " + (b ?? a)!.title}</summary>
          <div className="details-body">
          <Detail title="Milestone and token IDs">
            <p>Milestone <code>{id}</code></p>
            <p>Token <code>{b?.token ?? a?.token}</code></p>
          </Detail>
          {fields.map(([label, oldValue, newValue, category]) =>
            a && b && newValue !== undefined && category === "delivery" ?
            <div key={label}>
              <strong>{label}</strong>
              <WordChanges before={oldValue} after={newValue} labels={labels}/>
            </div> : (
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
          </div>
        </details>
      )}
    </section>
  );
}

export function SignatureProgress({agreement}: {agreement: Schema<"AgreementView">}) {
  const m = agreement.manifest;
  if (!m.client || !m.resolver || !m.contributors?.length)
    return <p>Required signer details unavailable in this record. Check the original signatures before relying on the count.</p>;
  const parties = [
    {role:"Client", wallet:m.client},
    ...m.contributors.map((wallet, i) => ({role:"Contributor " + (i+1), wallet})),
    {role:"Resolver", wallet:m.resolver},
  ];
  const signed = new Set(agreement.signatures.map(s => s.signer.toLowerCase()));
  const recorded = parties.filter(p => signed.has(p.wallet.toLowerCase())).length;
  return (
    <>
    {agreement.status==="ACTIVE" && recorded < parties.length && <p role="note">Active version · incomplete signer history here. Missing records do not establish missing consent. Check the original signatures and activation receipt.</p>}
    <Detail title={"Signer history · " + recorded + " of " + parties.length + " records available here"}>
      <p>Every listed party must sign. Votes do not count. Activation is confirmed separately on chain.</p>
      {parties.map(({role,wallet}) => (
        <div key={wallet} style={{overflowWrap:"anywhere"}}>
          <strong>{role}</strong> · {signed.has(wallet.toLowerCase()) ? "Signature recorded" : "No signature in this record"}
          <p><code>{wallet}</code></p>
        </div>
      ))}
      <p>Signature deadline · {deadline(m.signDeadline)}</p>
    </Detail>
    </>
  );
}
