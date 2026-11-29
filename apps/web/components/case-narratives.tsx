"use client";
import { useEffect, useState } from "react";
import canonicalize from "canonicalize";
import { keccak256, stringToHex } from "viem";
import { api, type Schema } from "../lib/api";
import { Detail, Feedback, Field, Form, Json, text } from "./ui";

type Narrative = {
  documentType: string;
  actor: string;
  rationale: string;
  chainId: string;
  escrow: string;
  projectId: string;
  milestoneId: string;
  payee: string;
  references: { evidenceId: string; recordHash: string }[];
};
export function CaseNarratives({
  project,
  milestoneId,
  tranche,
  actor,
}: {
  project: Schema<"ProjectView">;
  milestoneId: string;
  tranche: Schema<"TrancheView">;
  actor?: string;
}) {
  const [documents, setDocuments] =
    useState<{ doc: Schema<"DocumentView">; body: Narrative }[]>();
  const [error, setError] = useState<unknown>(),
    [revision, setRevision] = useState(0);
  const client = project.parties.find(
    (p) => p.role === "CLIENT",
  )?.walletAddress;
  useEffect(() => {
    let live = true;
    setDocuments(undefined);
    setError(undefined);
    api<{ items: Schema<"DocumentView">[]; nextCursor: string | null }>(
      `/projects/${project.id}/disputes/documents?milestoneId=${milestoneId}&payee=${tranche.payee}`,
    )
      .then((value) => {
        if (value.nextCursor)
          throw Error(
            "More case documents exist; use the complete private export for the full record.",
          );
        const checked = value.items.map((doc) => {
          if (keccak256(stringToHex(doc.canonicalDocument)) !== doc.hash)
            throw Error("Case document integrity failed.");
          const body = JSON.parse(doc.canonicalDocument) as Narrative;
          if (
            canonicalize(body) !== doc.canonicalDocument ||
            body.documentType !== doc.kind ||
            body.projectId !== project.chainProjectId ||
            body.chainId !== String(project.chainId) ||
            body.escrow !== project.escrow ||
            body.milestoneId !== milestoneId ||
            body.payee !== tranche.payee
          )
            throw Error("Case document scope failed verification.");
          return { doc, body };
        });
        if (live) setDocuments(checked);
      })
      .catch((e) => {
        if (live) setError(e);
      });
    return () => {
      live = false;
    };
  }, [
    project.id,
    project.chainId,
    project.chainProjectId,
    project.escrow,
    milestoneId,
    tranche.payee,
    revision,
  ]);
  function statements(wallet: string | undefined) {
    const rows = documents?.filter(
      (v) => v.body.actor === wallet && v.doc.kind !== "DECISION",
    );
    return rows?.length ? (
      rows.map(({ doc, body }) => (
        <article key={doc.id} className="case-statement">
          <p className="badge">
            {doc.hash === tranche.reasonHash
              ? "On-chain dispute reason"
              : "Off-chain statement · no financial action"}
          </p>
          <p className="narrative-text">{body.rationale}</p>
          <p>{body.references.length} committed evidence references</p>
          <Detail title="Technical document inspection">
            <Json value={doc} />
          </Detail>
        </article>
      ))
    ) : (
      <p>No statement recorded. No narrative is inferred from a hash.</p>
    );
  }
  return (
    <section aria-label="Side-by-side case review">
      <h4>Read both accounts</h4>
      <Feedback error={error} />
      {!documents && !error && (
        <p role="status">Verifying private case documents…</p>
      )}
      {!!error && (
        <button onClick={() => setRevision((v) => v + 1)}>
          Retry narratives
        </button>
      )}
      {documents && (
        <>
          <div className="case-columns">
            <section>
              <h4>Client account</h4>
              {statements(client)}
            </section>
            <section>
              <h4>Contributor account</h4>
              {statements(tranche.payee)}
            </section>
          </div>
          {documents
            .filter((v) => v.doc.kind === "DECISION")
            .map(({ doc, body }) => (
              <section key={doc.id} className="case-statement">
                <h4>Resolver rationale</h4>
                <p>
                  {doc.hash === tranche.decisionHash
                    ? "Matches the on-chain decision"
                    : "Draft only · not a confirmed award"}
                </p>
                <p className="narrative-text">{body.rationale}</p>
                <Detail title="Technical decision inspection">
                  <Json value={doc} />
                </Detail>
              </section>
            ))}
        </>
      )}
      {tranche.fallbackResolution && (
        <p>
          The signed fallback applied. No resolver-authored decision is implied.
        </p>
      )}
      {tranche.state === "DISPUTED" &&
        (actor === client || actor === tranche.payee) && (
          <Form
            title="Add your response"
            submit="Record off-chain response"
            onSubmit={async (d) => {
              await api(
                `/projects/${project.id}/disputes/response-draft`,
                "POST",
                {
                  milestoneId,
                  payee: tranche.payee,
                  rationale: text(d, "rationale"),
                  evidenceIds: [],
                },
              );
              setRevision((v) => v + 1);
            }}
          >
            <Field
              name="rationale"
              label="Your response to the disputed work"
              type="textarea"
            />
            <p>
              This records your account for review. It cannot change the
              submission, award, timer or recipient.
            </p>
          </Form>
        )}
    </section>
  );
}
