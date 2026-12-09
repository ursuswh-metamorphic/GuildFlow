"use client";
import type { Schema } from "../lib/api";
import { Field, Form, text } from "./ui";
import { tokenLabel } from "../lib/token-display";
function amount(value: string) {
  if (!/^\d+(\.\d{1,6})?$/.test(value))
    throw Error("Use a positive amount with at most six decimal places.");
  const [whole, fraction = ""] = value.split(".");
  return (
    BigInt(whole) * 1000000n +
    BigInt(fraction.padEnd(6, "0"))
  ).toString();
}
export function MilestoneEditor({
  project,
  save,
}: {
  project: Schema<"ProjectView">;
  save: (milestone: Schema<"Milestone">) => Promise<unknown>;
}) {
  return (
    <Form
      title="Define a milestone"
      confirmation
      onSubmit={async (d) => {
        const allocations = project.parties
          .filter((p) => p.role === "CONTRIBUTOR")
          .map((p) => ({
            payee: p.walletAddress,
            amount: amount(text(d, p.walletAddress)),
            fallbackPayeeBps: text(d, p.walletAddress + "-fallback"),
          }))
          .filter((a) => BigInt(a.amount) > 0n)
          .sort((a, b) => a.payee.localeCompare(b.payee));
        if (!allocations.length)
          throw Error(
            "Set the project contributors and allocate a positive share.",
          );
        const id =
          "0x" +
          Array.from(crypto.getRandomValues(new Uint8Array(32)), (b) =>
            b.toString(16).padStart(2, "0"),
          ).join("");
        if (!project.token)
          throw Error(
            "Configure and verify the project token before authoring terms.",
          );
        await save({
          milestoneId: id,
          title: text(d, "title"),
          scope: text(d, "scope"),
          acceptanceCriteria: text(d, "criteria"),
          token: project.token,
          budget: allocations
            .reduce((n, a) => n + BigInt(a.amount), 0n)
            .toString(),
          submissionDeadline: Math.floor(
            new Date(text(d, "deadline")).getTime() / 1000,
          ).toString(),
          reviewSeconds: text(d, "review"),
          challengeSeconds: text(d, "challenge"),
          resolutionSeconds: text(d, "resolution"),
          allocations,
        });
      }}
    >
      <Field name="title" label="Milestone title" />
      <Field name="scope" label="Delivery scope" type="textarea" />
      <Field name="criteria" label="Acceptance criteria" type="textarea" />
      <Field
        name="deadline"
        label="Submission deadline (your local time)"
        type="datetime-local"
      />
      <div className="form-grid">
        <Field
          name="review"
          label="Review period (seconds)"
          type="number"
          value="172800"
        />
        <Field
          name="challenge"
          label="Challenge period (seconds)"
          type="number"
          value="86400"
        />
        <Field
          name="resolution"
          label="Resolution period (seconds)"
          type="number"
          value="259200"
        />
      </div>
      <h3>Fixed shares</h3>
      {project.parties
        .filter((p) => p.role === "CONTRIBUTOR")
        .map((p) => (
          <div className="tranche" key={p.walletAddress}>
            <code>{p.walletAddress}</code>
            <Field
              name={p.walletAddress}
              label={"Allocation in " + tokenLabel(project)}
              value="0"
            />
            <Field
              name={p.walletAddress + "-fallback"}
              label="Timeout payee award (basis points)"
              type="number"
              value="5000"
            />
          </div>
        ))}
      <p>
        The client receives the remainder on resolver timeout. Every party signs
        these terms before funding.
      </p>
    </Form>
  );
}
