"use client";
import { useState } from "react";
import type { Schema } from "../lib/api";
import { duration, localTime, unixTime } from "../lib/authoring";
import {
  AllocationEditor,
  allocations,
  initialShares,
} from "./allocation-editor";
import { Field, Form, Detail, Json, text } from "./ui";
import { tokenLabel } from "../lib/token-display";

function DurationField({
  name,
  label,
  seconds,
  maximum,
}: {
  name: string;
  label: string;
  seconds: string;
  maximum: number;
}) {
  const multiplier =
    [86400, 3600, 60, 1].find((n) => BigInt(seconds) % BigInt(n) === 0n) || 1;
  return (
    <div className="duration-field">
      <Field
        name={name}
        label={label}
        type="number"
        value={(BigInt(seconds) / BigInt(multiplier)).toString()}
      />
      <Field
        name={name + "Unit"}
        label={label + " unit"}
        value={String(multiplier)}
      >
        <option value="86400">Days</option>
        <option value="3600">Hours</option>
        <option value="60">Minutes</option>
        <option value="1">Seconds · test windows</option>
      </Field>
      <small>Maximum {maximum} days</small>
    </div>
  );
}
export function MilestoneForm({
  project,
  initial,
  save,
  locked = false,
}: {
  project: Schema<"ProjectView">;
  initial?: Schema<"Milestone">;
  save: (m: Schema<"Milestone">) => Promise<unknown>;
  locked?: boolean;
}) {
  const [shares, setShares] = useState(() => initialShares(project, initial));
  const [preview, setPreview] = useState<Schema<"Milestone">>();
  const [working, setWorking] = useState(initial);
  return (
    <Form
      title={initial ? "Revise unfunded milestone" : "Define a milestone"}
      submit={preview ? "Save reviewed milestone" : "Review milestone"}
      successMessage={false}
      disabled={locked}
      onSubmit={async (d) => {
        if (locked)
          throw Error(
            "Funded terms are immutable, or their state is unavailable.",
          );
        if (preview) {
          await save(preview);
          setPreview(undefined);
          return;
        }
        if (!project.token)
          throw Error("A verified project token is required.");
        const split = allocations(shares);
        const next: Schema<"Milestone"> = {
          milestoneId:
            working?.milestoneId ||
            "0x" +
              Array.from(crypto.getRandomValues(new Uint8Array(32)), (b) =>
                b.toString(16).padStart(2, "0"),
              ).join(""),
          title: text(d, "title"),
          scope: text(d, "scope"),
          acceptanceCriteria: text(d, "criteria"),
          token: project.token,
          budget: split.reduce((n, a) => n + BigInt(a.amount), 0n).toString(),
          allocations: split,
          submissionDeadline: unixTime(text(d, "deadline")),
          reviewSeconds: duration(
            text(d, "review"),
            text(d, "reviewUnit"),
            2592000,
          ),
          challengeSeconds: duration(
            text(d, "challenge"),
            text(d, "challengeUnit"),
            2592000,
          ),
          resolutionSeconds: duration(
            text(d, "resolution"),
            text(d, "resolutionUnit"),
            7776000,
          ),
        };
        setWorking(next);
        setPreview(next);
      }}
    >
      {locked ? (
        <p role="status">
          Editing is locked. Funded terms stay immutable; wait for a verified
          settlement read if unavailable.
        </p>
      ) : preview ? (
        <>
          <h4>{preview.title}</h4>
          <p>{preview.scope}</p>
          <p>{preview.acceptanceCriteria}</p>
          <p>
            Submission by{" "}
            {new Date(
              Number(preview.submissionDeadline) * 1000,
            ).toLocaleString()}{" "}
            · review {preview.reviewSeconds}s · challenge{" "}
            {preview.challengeSeconds}s · resolution {preview.resolutionSeconds}
            s
          </p>
          <AllocationEditor rows={shares} change={setShares} locked symbol={tokenLabel(project)} />
          <p>
            This saves an unsigned draft. It does not amend an agreement or fund
            a payment.
          </p>
          <button type="button" onClick={() => setPreview(undefined)}>
            Edit details
          </button>
          <Detail title="Technical JSON inspection">
            <Json value={preview} />
          </Detail>
        </>
      ) : (
        <fieldset disabled={locked}>
          <Field name="title" label="Milestone title" value={working?.title} />
          <Field
            name="scope"
            label="Delivery scope"
            type="textarea"
            value={working?.scope}
          />
          <Field
            name="criteria"
            label="Acceptance criteria"
            type="textarea"
            value={working?.acceptanceCriteria}
          />
          <Field
            name="deadline"
            label="Submission deadline (your local time)"
            type="datetime-local"
            value={working ? localTime(working.submissionDeadline) : undefined}
          />
          <div className="form-grid">
            <DurationField
              name="review"
              label="Review period"
              seconds={working?.reviewSeconds || "172800"}
              maximum={30}
            />
            <DurationField
              name="challenge"
              label="Challenge period"
              seconds={working?.challengeSeconds || "86400"}
              maximum={30}
            />
            <DurationField
              name="resolution"
              label="Resolution period"
              seconds={working?.resolutionSeconds || "259200"}
              maximum={90}
            />
          </div>
          <AllocationEditor rows={shares} change={setShares} symbol={tokenLabel(project)} />
        </fieldset>
      )}
    </Form>
  );
}
export function MilestoneManager({
  project,
  drafts,
  settlement,
  save,
}: {
  project: Schema<"ProjectView">;
  drafts: Schema<"MilestoneView">[];
  settlement?: Schema<"SettlementView">;
  save: (body: Schema<"MilestoneCreate">) => Promise<unknown>;
}) {
  const [selected, setSelected] = useState("");
  const latest = new Map<string, Schema<"MilestoneView">>();
  for (const draft of drafts) {
    const old = latest.get(draft.milestone.milestoneId);
    if (!old || draft.revision > old.revision)
      latest.set(draft.milestone.milestoneId, draft);
  }
  const current = latest.get(selected);
  const funded = settlement?.milestones.some((m) => m.milestoneId === selected);
  const locked = !!selected && (!settlement || !!funded);
  return (
    <>
      <label className="field">
        Milestone to author
        <select value={selected} onChange={(e) => setSelected(e.target.value)}>
          <option value="">New milestone</option>
          {[...latest.values()].map((d) => (
            <option key={d.id} value={d.milestone.milestoneId}>
              {d.milestone.title} · revision {d.revision}
            </option>
          ))}
        </select>
      </label>
      <MilestoneForm
        key={selected + ":" + (current?.revision || 0)}
        project={project}
        initial={current?.milestone}
        locked={locked}
        save={(m) =>
          save({ milestone: m, expectedRevision: current?.revision || 0 })
        }
      />
    </>
  );
}
