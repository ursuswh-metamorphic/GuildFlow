"use client";
import type { Schema } from "../lib/api";
import { Field, Form, text } from "./ui";
export function AgreementEditor({
  project,
  agreements,
  milestones,
  save,
}: {
  project: Schema<"ProjectView">;
  agreements: Schema<"AgreementView">[];
  milestones: Schema<"MilestoneView">[];
  save: (body: Schema<"FreezeRequest">) => Promise<unknown>;
}) {
  const active = agreements.find((a) => a.version === project.activeVersion);
  return (
    <Form
      title="Prepare the next agreement"
      confirmation
      submit="Freeze for all-party signing"
      onSubmit={async (d) => {
        if (!project.registry || !project.escrow || !project.chainProjectId)
          throw Error(
            "Set and validate all project parties and the deployment first.",
          );
        const client = project.parties.find((p) => p.role === "CLIENT"),
          resolver = project.parties.find((p) => p.role === "RESOLVER");
        if (!client || !resolver)
          throw Error("A client and separate resolver are required.");
        if (project.activeVersion !== "0" && !active)
          throw Error("Load the active immutable manifest before amending.");
        const byId = new Map(
          active?.manifest.milestones.map((m) => [m.milestoneId, m]),
        );
        for (const draft of milestones)
          if (!byId.has(draft.milestone.milestoneId))
            byId.set(draft.milestone.milestoneId, draft.milestone);
        const manifest: Schema<"AgreementManifest"> = {
          schemaVersion: "1",
          chainId: String(project.chainId),
          registry: project.registry,
          escrow: project.escrow,
          projectId: project.chainProjectId,
          version: (BigInt(project.activeVersion) + 1n).toString(),
          prevHash: active?.manifestHash || "0x" + "0".repeat(64),
          client: client.walletAddress,
          contributors: project.parties
            .filter((p) => p.role === "CONTRIBUTOR")
            .map((p) => p.walletAddress)
            .sort(),
          resolver: resolver.walletAddress,
          title: text(d, "title"),
          scope: text(d, "scope"),
          acceptanceCriteria: text(d, "criteria"),
          signDeadline: Math.floor(
            new Date(text(d, "deadline")).getTime() / 1000,
          ).toString(),
          milestones: [...byId.values()].sort((a, b) =>
            a.milestoneId.localeCompare(b.milestoneId),
          ),
        };
        await save({ baseVersion: project.activeVersion, manifest });
      }}
    >
      <p>
        Includes the active milestones and newly authored milestone IDs.
        Existing funded bodies stay pinned. Review the frozen readable version
        before signing.
      </p>
      <Field
        name="title"
        label="Agreement title"
        value={active?.manifest.title || project.name}
      />
      <Field
        name="scope"
        label="Agreed scope"
        type="textarea"
        value={active?.manifest.scope}
      />
      <Field
        name="criteria"
        label="Overall acceptance criteria"
        type="textarea"
        value={active?.manifest.acceptanceCriteria}
      />
      <Field
        name="deadline"
        label="Signing deadline (local time)"
        type="datetime-local"
      />
    </Form>
  );
}
