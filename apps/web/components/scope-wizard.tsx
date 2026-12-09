"use client";
import { useState } from "react";
import { units, type Schema } from "../lib/api";
import { milestoneSet } from "../lib/authoring";
import { Form, Detail, Json } from "./ui";
import { tokenLabel } from "../lib/token-display";

export function ScopeWizard({
  project,
  active,
  drafts,
  settlement,
  save,
  initial,
}: {
  project: Schema<"ProjectView">;
  active?: Schema<"AgreementManifest">;
  drafts: Schema<"MilestoneView">[];
  settlement?: Schema<"SettlementView">;
  save: (body: Schema<"ProposalCreate">) => Promise<unknown>;
  initial?: Schema<"ProposalCreate">;
}) {
  const [step, setStep] = useState(0),
    [rationale, setRationale] = useState(initial?.rationale || "");
  const [scope, setScope] = useState(
      initial?.changes.scope || active?.scope || "",
    ),
    [criteria, setCriteria] = useState(
      initial?.changes.acceptanceCriteria || active?.acceptanceCriteria || "",
    );
  const [include, setInclude] = useState<Set<string>>(new Set()),
    [remove, setRemove] = useState<Set<string>>(new Set());
  const funded = new Set(settlement?.milestones.map((m) => m.milestoneId));
  const currency = tokenLabel(project);
  const terms = milestoneSet(active, drafts, funded);
  const changes: Schema<"ProposalChanges"> = {
    milestones: terms.filter((m) => include.has(m.milestoneId)),
    removeMilestoneIds: [...remove].sort(),
    ...(!funded.size && scope !== active?.scope && scope ? { scope } : {}),
    ...(!funded.size && criteria !== active?.acceptanceCriteria && criteria
      ? { acceptanceCriteria: criteria }
      : {}),
  };
  const body: Schema<"ProposalCreate"> = {
    type: "AMENDMENT",
    baseVersion: project.activeVersion,
    rationale,
    changes,
  };
  function toggle(id: string, kind: "include" | "remove", checked: boolean) {
    const setter = kind === "include" ? setInclude : setRemove,
      other = kind === "include" ? setRemove : setInclude;
    setter((old) => {
      const next = new Set(old);
      if (checked) next.add(id);
      else next.delete(id);
      return next;
    });
    if (checked)
      other((old) => {
        const next = new Set(old);
        next.delete(id);
        return next;
      });
  }
  return (
    <Form
      title="Propose prospective scope"
      submit={step < 2 ? "Continue to review" : "Open advisory proposal"}
      successMessage={false}
      onSubmit={async () => {
        if (!rationale.trim()) throw Error("Explain why the change is needed.");
        if (project.activeVersion !== "0" && (!active || !settlement))
          throw Error("Verified agreement and funding state are required.");
        if (step < 2) {
          setStep(step + 1);
          return;
        }
        if (
          !changes.milestones?.length &&
          !changes.removeMilestoneIds?.length &&
          !changes.scope &&
          !changes.acceptanceCriteria
        )
          throw Error("Select a prospective change.");
        await save(body);
        setStep(0);
        setInclude(new Set());
        setRemove(new Set());
      }}
    >
      <ol className="wizard-steps" aria-label="Scope change progress">
        {["Describe", "Select work", "Review"].map((label, i) => (
          <li key={label} aria-current={i === step ? "step" : undefined}>
            {i + 1}. {label}
          </li>
        ))}
      </ol>
      {step === 0 ? (
        <>
          <label className="field">
            Reason for the change
            <textarea
              required
              value={rationale}
              maxLength={16000}
              onChange={(e) => setRationale(e.target.value)}
            />
          </label>
          {funded.size ? (
            <p>
              Shared scope is locked. Author new or unfunded milestone revisions
              in Project & milestones, then select them next.
            </p>
          ) : (
            <>
              <label className="field">
                Prospective shared scope
                <textarea
                  value={scope}
                  onChange={(e) => setScope(e.target.value)}
                />
              </label>
              <label className="field">
                Prospective acceptance criteria
                <textarea
                  value={criteria}
                  onChange={(e) => setCriteria(e.target.value)}
                />
              </label>
            </>
          )}
        </>
      ) : step === 1 ? (
        <>
          <p>
            Choose reviewed draft terms. Funded work cannot be edited, removed
            or reallocated.
          </p>
          {terms.map((m) => (
            <section className="review-term" key={m.milestoneId}>
              <h4>
                {m.title} · {units(m.budget)} {currency}
              </h4>
              <p>{m.scope}</p>
              {funded.has(m.milestoneId) ? (
                <p>Funded obligation · locked</p>
              ) : (
                <>
                  <label className="choice-row">
                    <input
                      type="checkbox"
                      checked={include.has(m.milestoneId)}
                      onChange={(e) =>
                        toggle(m.milestoneId, "include", e.target.checked)
                      }
                    />
                    Use these prospective terms
                  </label>
                  {active?.milestones.some(
                    (a) => a.milestoneId === m.milestoneId,
                  ) && (
                    <label className="choice-row">
                      <input
                        type="checkbox"
                        checked={remove.has(m.milestoneId)}
                        onChange={(e) =>
                          toggle(m.milestoneId, "remove", e.target.checked)
                        }
                      />
                      Remove this unfunded milestone
                    </label>
                  )}
                </>
              )}
            </section>
          ))}
        </>
      ) : (
        <>
          <p>{rationale}</p>
          {changes.scope && <p>Shared scope: {changes.scope}</p>}
          {changes.acceptanceCriteria && (
            <p>Criteria: {changes.acceptanceCriteria}</p>
          )}
          {changes.milestones?.map((m) => (
            <section className="review-term" key={m.milestoneId}>
              <h4>
                Add/revise {m.title} · {units(m.budget)} {currency}
              </h4>
              <p>{m.scope}</p>
              <p>Acceptance: {m.acceptanceCriteria}</p>
              {m.allocations.map((a) => (
                <p key={a.payee}>
                  <code>{a.payee}</code>
                  {units(a.amount)} {currency} · signed timeout award{" "}
                  {a.fallbackPayeeBps}/10,000 basis points
                </p>
              ))}
            </section>
          ))}
          {changes.removeMilestoneIds?.map((id) => (
            <p key={id}>
              Remove unfunded work:{" "}
              {active?.milestones.find((m) => m.milestoneId === id)?.title ||
                id}
            </p>
          ))}
          <p>
            Base version {project.activeVersion}. Votes are advisory; every
            fixed party must sign a matching agreement before activation. No
            funds move here.
          </p>
          <Detail title="Technical JSON inspection">
            <Json value={body} />
          </Detail>
        </>
      )}
      {step > 0 && (
        <button type="button" onClick={() => setStep(step - 1)}>
          Back
        </button>
      )}
    </Form>
  );
}
