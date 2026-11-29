"use client";
import { useState } from "react";
import type { Schema } from "../lib/api";
import { Detail, Field, Form, Json, text } from "./ui";

export function PartyManager({
  project,
  agreements,
  save,
  invite,
}: {
  project: Schema<"ProjectView">;
  agreements: Schema<"AgreementView">[];
  save: (parties: Schema<"PartyInput">[]) => Promise<unknown>;
  invite: (email: string, role: string) => Promise<unknown>;
}) {
  const [rows, setRows] = useState<Schema<"PartyInput">[]>(project.parties);
  const locked =
    project.status !== "DRAFT" ||
    project.activeVersion !== "0" ||
    agreements.some(
      (a) =>
        a.confirmedTx ||
        a.historicalConfirmation ||
        (["SIGNING", "SUBMITTED"].includes(a.status) &&
          Number(a.manifest.signDeadline) * 1000 > Date.now()),
    );
  return (
    <section>
      <h3>Project parties</h3>
      <p>
        One client, two to five contributors including the lead, and an
        independent resolver. Each uses a distinct verified wallet.
      </p>
      {locked ? (
        <p role="status">
          Signing or activated parties are locked. A reorg never unlocks the
          original party identities.
        </p>
      ) : (
        <p>
          Invite by email below. Accepted invitations supply verified identities
          and bound wallets; no JSON or user IDs are required.
        </p>
      )}
      <Form
        title="Review fixed roles"
        confirmation
        disabled={locked}
        onSubmit={async () => {
          if (locked) throw Error("Fixed parties cannot be replaced.");
          if (
            rows.filter((p) => p.role === "CLIENT").length !== 1 ||
            rows.filter((p) => p.role === "RESOLVER").length !== 1 ||
            rows.filter((p) => p.role === "CONTRIBUTOR").length < 2 ||
            rows.filter((p) => p.role === "CONTRIBUTOR").length > 5
          )
            throw Error(
              "Choose one client, two to five contributors, and one independent resolver.",
            );
          await save(rows);
        }}
      >
        <fieldset disabled={locked}>
          {rows.map((p, index) => (
            <div className="party-row" key={p.userId}>
              <p>
                {p.userId === project.leadUserId
                  ? "Team lead"
                  : "Participant " + (index + 1)}
              </p>
              <code>{p.walletAddress}</code>
              <label className="field">
                Financial role
                <select
                  value={p.role}
                  disabled={p.userId === project.leadUserId}
                  onChange={(e) =>
                    setRows(
                      rows.map((r) =>
                        r.userId === p.userId
                          ? {
                              ...r,
                              role: e.target
                                .value as Schema<"PartyInput">["role"],
                            }
                          : r,
                      ),
                    )
                  }
                >
                  <option value="CLIENT">Client</option>
                  <option value="CONTRIBUTOR">Contributor</option>
                  <option value="RESOLVER">Independent resolver</option>
                </select>
              </label>
              {p.userId !== project.leadUserId && (
                <button
                  type="button"
                  onClick={() =>
                    setRows(rows.filter((r) => r.userId !== p.userId))
                  }
                >
                  Remove draft participant
                </button>
              )}
            </div>
          ))}
        </fieldset>
        <Detail title="Technical identity inspection">
          <Json value={project.parties} />
        </Detail>
      </Form>
      {!locked && (
        <Form
          title="Invite a project participant"
          submit="Send targeted invitation"
          onSubmit={(d) => invite(text(d, "email"), text(d, "role"))}
        >
          <Field name="email" label="Participant email" type="email" />
          <Field name="role" label="Invited role" value="CONTRIBUTOR">
            <option value="CONTRIBUTOR">Contributor</option>
            <option value="CLIENT">Client</option>
            <option value="RESOLVER">Independent resolver</option>
          </Field>
          <p>
            The recipient must sign in with the invited email and bind their own
            wallet. Guild membership alone grants no project access.
          </p>
        </Form>
      )}
    </section>
  );
}
