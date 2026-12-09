"use client";
import { useState } from "react";
import { units, type Schema } from "../lib/api";
import { localTime, milestoneSet, unixTime } from "../lib/authoring";
import { Detail, Field, Form, Json, text } from "./ui";
import { tokenLabel } from "../lib/token-display";

export function AgreementBuilder({
  project,
  agreements,
  milestones,
  proposals,
  settlement,
  save,
}: {
  project: Schema<"ProjectView">;
  agreements: Schema<"AgreementView">[];
  milestones: Schema<"MilestoneView">[];
  proposals: Schema<"ProposalView">[];
  settlement?: Schema<"SettlementView">;
  save: (body: Schema<"FreezeRequest">) => Promise<unknown>;
}) {
  const active = agreements.find(
    (a) => a.version === project.activeVersion && a.status === "ACTIVE",
  );
  const currency = tokenLabel(project);
  const [proposalId, setProposalId] = useState("");
  const [excluded, setExcluded] = useState<Set<string>>(new Set());
  const [preview, setPreview] = useState<Schema<"FreezeRequest">>();
  const [working, setWorking] = useState<Schema<"FreezeRequest">>();
  const funded = new Set(settlement?.milestones.map((m) => m.milestoneId));
  const choices = proposals.filter(
    (p) =>
      p.baseVersion === project.activeVersion &&
      !["APPLIED", "STALE"].includes(p.status),
  );
  const proposal = choices.find((p) => p.id === proposalId);
  const terms = milestoneSet(active?.manifest, milestones, funded);
  const chosen = new Map(
    (proposal ? active?.manifest.milestones || [] : terms).map((m) => [
      m.milestoneId,
      m,
    ]),
  );
  if (proposal) {
    for (const id of proposal.changes.removeMilestoneIds || [])
      chosen.delete(id);
    for (const m of proposal.changes.milestones || [])
      chosen.set(m.milestoneId, m);
  } else for (const id of excluded) if (!funded.has(id)) chosen.delete(id);
  return (
    <Form
      title="Prepare the next agreement"
      submit={
        preview ? "Freeze for all-party signing" : "Review complete agreement"
      }
      successMessage={false}
      onSubmit={async (d) => {
        if (preview) {
          await save(preview);
          setPreview(undefined);
          return;
        }
        if (!project.registry || !project.escrow || !project.chainProjectId)
          throw Error("Validate the parties and deployment first.");
        if (project.activeVersion !== "0" && (!active || !settlement))
          throw Error(
            "Load the active agreement and verified funding state before amending.",
          );
        const client = project.parties.find((p) => p.role === "CLIENT"),
          resolver = project.parties.find((p) => p.role === "RESOLVER");
        if (!client || !resolver)
          throw Error("A fixed client and independent resolver are required.");
        if (!chosen.size)
          throw Error("Author and include at least one milestone.");
        const manifest: Schema<"AgreementManifest"> = {
          schemaVersion: "1",
          chainId: String(project.chainId),
          registry: project.registry,
          escrow: project.escrow,
          projectId: project.chainProjectId,
          version: (BigInt(project.activeVersion) + 1n).toString(),
          prevHash: active?.manifestHash || "0x" + "00".repeat(32),
          client: client.walletAddress,
          resolver: resolver.walletAddress,
          contributors: project.parties
            .filter((p) => p.role === "CONTRIBUTOR")
            .map((p) => p.walletAddress)
            .sort(),
          title: project.name,
          scope:
            proposal?.changes.scope ??
            (funded.size ? active!.manifest.scope : text(d, "scope")),
          acceptanceCriteria:
            proposal?.changes.acceptanceCriteria ??
            (funded.size
              ? active!.manifest.acceptanceCriteria
              : text(d, "criteria")),
          signDeadline: unixTime(text(d, "deadline")),
          milestones: [...chosen.values()].sort((a, b) =>
            a.milestoneId.localeCompare(b.milestoneId),
          ),
        };
        const next = {
          baseVersion: project.activeVersion,
          manifest,
          ...(proposal ? { proposalId: proposal.id } : {}),
        };
        setWorking(next);
        setPreview(next);
      }}
    >
      {preview ? (
        <>
          <h4>
            {preview.manifest.title} · version {preview.manifest.version}
          </h4>
          <p>{preview.manifest.scope}</p>
          <p>{preview.manifest.acceptanceCriteria}</p>
          <p>
            Chain {project.chainId} · signing closes{" "}
            {new Date(
              Number(preview.manifest.signDeadline) * 1000,
            ).toLocaleString()}
            .
          </p>
          <p>
            {project.parties.length} fixed parties must sign. Votes remain
            advisory. Freezing moves no funds.
          </p>
          {preview.manifest.milestones.map((m) => (
            <section key={m.milestoneId} className="review-term">
              <h4>
                {m.title} · {units(m.budget)} {currency}
              </h4>
              <p>{m.scope}</p>
              <p>{m.acceptanceCriteria}</p>
              <p>
                Submission{" "}
                {new Date(Number(m.submissionDeadline) * 1000).toLocaleString()}{" "}
                · review {m.reviewSeconds}s · challenge {m.challengeSeconds}s ·
                resolution {m.resolutionSeconds}s
              </p>
              {m.allocations.map((a) => (
                <p key={a.payee}>
                  <code>{a.payee}</code> {units(a.amount)} {currency} · fallback
                  payee {Number(a.fallbackPayeeBps) / 100}%
                </p>
              ))}
            </section>
          ))}
          <button type="button" onClick={() => setPreview(undefined)}>
            Edit agreement
          </button>
          <Detail title="Technical JSON inspection">
            <Json value={preview.manifest} />
          </Detail>
        </>
      ) : (
        <>
          <p>
            Use reviewed milestone drafts. Existing funded obligations and
            shared scope remain fixed forever.
          </p>
          <label className="field">
            Reviewed scope-change proposal
            <select
              value={proposalId}
              onChange={(e) => setProposalId(e.target.value)}
            >
              <option value="">Build from authored milestones</option>
              {choices.map((p) => (
                <option value={p.id} key={p.id}>
                  {p.rationale.slice(0, 80)} · {p.status} (advisory)
                </option>
              ))}
            </select>
          </label>
          {proposal ? (
            <>
              <p>{proposal.changes.scope || active?.manifest.scope}</p>
              <p>
                {proposal.changes.acceptanceCriteria ||
                  active?.manifest.acceptanceCriteria}
              </p>
              <p>
                The frozen changes must match this reviewed proposal exactly.
              </p>
            </>
          ) : funded.size ? (
            <>
              <p>{active?.manifest.scope}</p>
              <p>{active?.manifest.acceptanceCriteria}</p>
              <p>
                Shared scope is locked because work has been funded. Change only
                unfunded milestone scope.
              </p>
            </>
          ) : (
            <>
              <Field
                name="scope"
                label="Agreed scope"
                type="textarea"
                value={working?.manifest.scope || active?.manifest.scope}
              />
              <Field
                name="criteria"
                label="Overall acceptance criteria"
                type="textarea"
                value={
                  working?.manifest.acceptanceCriteria ||
                  active?.manifest.acceptanceCriteria
                }
              />
            </>
          )}
          <Field
            name="deadline"
            label="Signing deadline (local time)"
            type="datetime-local"
            value={localTime(
              working?.manifest.signDeadline ||
                String(Math.floor(Date.now() / 1000) + 86400),
            )}
          />
          <h4>Milestones in this version</h4>
          {(proposal ? [...chosen.values()] : terms).map((m) => (
            <label className="choice-row" key={m.milestoneId}>
              <input
                type="checkbox"
                checked={chosen.has(m.milestoneId)}
                disabled={funded.has(m.milestoneId) || !!proposal}
                onChange={(e) =>
                  setExcluded((old) => {
                    const next = new Set(old);
                    if (e.target.checked) next.delete(m.milestoneId);
                    else next.add(m.milestoneId);
                    return next;
                  })
                }
              />
              <span>
                {m.title} · {units(m.budget)} {currency}{" "}
                {funded.has(m.milestoneId)
                  ? "· funded terms locked"
                  : "· prospective work"}
              </span>
            </label>
          ))}
          {!terms.length && (
            <p>Author a milestone in Project & milestones first.</p>
          )}
        </>
      )}
    </Form>
  );
}
