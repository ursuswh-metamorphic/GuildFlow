import { TermsImpact } from "./terms-impact";
import { units, type Schema } from "../lib/api";
import { Detail, Json } from "./ui";

export function ProposalReview({
  proposal,
  baseline,
  currency,
}: {
  proposal: Schema<"ProposalView">;
  baseline?: Schema<"AgreementManifest">;
  currency: string;
}) {
  const changes = proposal.changes;
  return (
    <section aria-label="Proposed changes and advisory decisions" style={{ overflowWrap: "anywhere" }}>
      <p>{proposal.rationale}</p>
      <p>
        Based on agreement v{proposal.baseVersion}. This proposal does not
        activate an agreement or move funds. Every fixed party must sign a
        matching commitment before activation.
      </p>
      {baseline ? (
        <TermsImpact before={baseline.milestones} after={changes.milestones ?? []}
          removed={changes.removeMilestoneIds ?? []} labels={["Signed v" + proposal.baseVersion, "Proposed"]} />
      ) : <p className="notice">The active baseline is unavailable for this proposal. Check its base version before relying on changes.</p>}
      {(["scope", "acceptanceCriteria"] as const).map((field) =>
        changes[field] != null ? (
          <div className="diff" key={field}>
            <section>
              <h4>Signed {field === "scope" ? "scope" : "acceptance criteria"}</h4>
              <p>{baseline?.[field] || "Prior signed text is not loaded."}</p>
            </section>
            <section>
              <h4>Proposed {field === "scope" ? "scope" : "acceptance criteria"}</h4>
              <p>{changes[field]}</p>
            </section>
          </div>
        ) : null,
      )}
      {changes.scope == null && changes.acceptanceCriteria == null && (
        <p>Shared signed scope and acceptance criteria are not changed.</p>
      )}
      {(changes.milestones || []).map((milestone) => {
        const prior = baseline?.milestones.find(
          (m) => m.milestoneId === milestone.milestoneId,
        );
        return (
          <article className="review" key={milestone.milestoneId}>
            <div className="kicker">
              {prior ? "Proposed milestone revision" : baseline ? "Proposed addition" : "Proposed milestone"}
            </div>
            <h4>{milestone.title}</h4>
            <p>{milestone.scope}</p>
            <h4>Proposed acceptance criteria</h4>
            <p>{milestone.acceptanceCriteria}</p>
            <p>
              Budget: <strong>{units(milestone.budget)} {currency}</strong>
              {prior && <> · prior signed budget {units(prior.budget)} {currency}</>}
            </p>
            <p>
              Deadline {new Date(Number(milestone.submissionDeadline) * 1000).toISOString()}
              {" · "}review {milestone.reviewSeconds}s · challenge {milestone.challengeSeconds}s
              {" · "}resolution {milestone.resolutionSeconds}s
            </p>
            <h4>Proposed fixed contributor tranches</h4>
            {milestone.allocations.map((allocation) => (
              <div key={allocation.payee}>
                <code>{allocation.payee}</code>
                <p>
                  {units(allocation.amount)} {currency} · timeout fallback{" "}
                  {allocation.fallbackPayeeBps}/10,000 basis points to this payee;
                  remainder to Client under the existing timeout rules.
                </p>
              </div>
            ))}
          </article>
        );
      })}
      {(changes.removeMilestoneIds || []).map((id) => (
        <p key={id}>
          Proposed removal: {baseline?.milestones.find((m) => m.milestoneId === id)?.title || id}.
          Funded obligations cannot be removed.
        </p>
      ))}
      <h4>Advisory contributor votes</h4>
      <p>{proposal.votes.length} of {proposal.electorate.length} recorded. Silence is not consent.</p>
      {proposal.votes.map((vote) => (
        <p key={vote.voterId}><code>{vote.voterId}</code> · {vote.vote}{vote.note ? " · " + vote.note : ""}</p>
      ))}
      <Detail title="Technical proposal inspection">
        <Json value={{ changes, votes: proposal.votes }} />
      </Detail>
    </section>
  );
}
