"use client";
import { Exact } from "./exact";
import { useCallback, useEffect, useState } from "react";
import { api, type Schema } from "../lib/api";
import { Detail, Feedback, Json } from "./ui";

export function ExecutionReview({ projectId, claims, currency }: {
  projectId: string; claims?: Schema<"ClaimRecommendations">; currency: string;
}) {
  const base = `/projects/${projectId}/execution-reviews`;
  const [history, setHistory] = useState<Schema<"ExecutionReviewView">[]>([]);
  const [error, setError] = useState<unknown>();
  const [busy, setBusy] = useState(false);
  const refresh = useCallback(async () => {
    try { setHistory(await api<Schema<"ExecutionReviewView">[]>(base)); }
    catch (reason) { setError(reason); }
  }, [base]);
  useEffect(() => { void refresh(); }, [refresh]);
  return <section className="review-term" style={{overflowWrap:"anywhere"}}>
    <h3>Executor authorization review</h3>
    <p>Product execution is disabled. Reviews never reserve a nonce, sign or broadcast.
      A simulation is separate from authorization and confirmed payment.</p>
    <Detail title="Understand authorization and payment states">
      <dl>
        <dt>Recommended</dt><dd>A suggestion with no permission to execute.</dd>
        <dt>Authorized</dt><dd>A valid bounded principal mandate, checked against its current journal.</dd>
        <dt>Reserved</dt><dd>A durable original execution and nonce reservation; no second original is allowed.</dd>
        <dt>Pending</dt><dd>A broadcast or uncertain outcome, without verified finality. Never automatically resend.</dd>
        <dt>Confirmed</dt><dd>A canonical successful receipt and reconciled fixed-recipient accounting.</dd>
        <dt>Failed</dt><dd>A denial or verified revert; it does not authorize another execution.</dd>
        <dt>Revoked or expired</dt><dd>No fresh send is allowed. A previously sent transaction still requires readback.</dd>
      </dl>
      <p>This review surface can show awaiting authorization or simulation only. The separate operator journal controls execution.</p>
    </Detail>
    <Feedback error={error} />
    {claims?.items.map(item => <article key={item.milestoneId + item.payee}>
      <p>Fixed beneficiary {item.payee}</p>
      <p><Exact value={item.payeeUnits}/> {currency} payout · <Exact value={item.refundUnits}/> {currency} client refund</p>
      <p>{item.eligibilityReason.replaceAll("_", " ")} · agreement v{item.agreementVersion}</p>
      <button type="button" disabled={busy} onClick={async () => {
        setBusy(true); setError(undefined);
        try { await api(base, "POST", {milestoneId:item.milestoneId, payee:item.payee}, crypto.randomUUID());
          await refresh(); }
        catch (reason) { setError(reason); }
        finally { setBusy(false); }
      }}>Prepare authorization review</button>
    </article>)}
    {history.length === 0 && <p>No execution reviews recorded. A fresh bounded mandate and durable journal are required before any separately approved execution.</p>}
    {history.map(review => <article className="review-term" key={review.id}>
      <h4>{review.state.replaceAll("_", " ")}</h4>
      <p>Observed {new Date(review.createdAt).toLocaleString()} · historical review, refresh chain eligibility before acting.</p>
      <p>{review.observations.map(item => String(item.state).replaceAll("_", " ")).join(" → ")}</p>
      {review.mandate ? <>
        <p>Principal {String(review.mandate.principal)} · executor {String(review.mandate.executor)}</p>
        <p>Amount cap {String(review.mandate.amountCap)} base units · fee cap {String(review.mandate.feeCap)} native base units</p>
        <p>Expires {new Date(Number(review.mandate.expiresAt)*1000).toLocaleString()} · estimated fee {String(review.mandate.estimatedFee)} native base units</p>
        <p>Journal revocation and remaining authorization must be checked by the separate local operator. This review grants no execution permission.</p>
      </> : <p>No signed mandate reviewed. No authorization remains available through this product surface.</p>}
      <p>Required approval: separate fresh executor authorization and durable journal.</p>
      <button type="button" disabled>Execution disabled</button>
      <Detail title="Inspect canonical state and exact dry-run intent"><Json value={review} /></Detail>
    </article>)}
  </section>;
}
