"use client";
import { useCallback, useEffect, useId, useRef, useState } from "react";
import { api, type Schema } from "../lib/api";
import { Detail, Feedback, Json, Panel } from "./ui";

function readableSpan(quote: string) {
  try {
    const value: unknown = JSON.parse(quote);
    if (value && typeof value === "object" && "summary" in value &&
        "limitation" in value && typeof value.summary === "string" &&
        typeof value.limitation === "string") {
      return value.summary + " " + value.limitation;
    }
  } catch { /* Plain text spans already have a readable representation. */ }
  return quote;
}

export function AlignmentReview({ projectId, matrix, providerConfigured, userId }: {
  projectId: string;
  matrix?: Schema<"EvidenceMatrix">;
  providerConfigured: boolean;
  userId: string;
}) {
  const base = `/projects/${projectId}/intelligence/assessments`;
  const [criterion, setCriterion] = useState("");
  const [selected, setSelected] = useState<string[]>([]);
  const [preview, setPreview] = useState<Schema<"AssessmentPreview">>();
  const [sharing, setSharing] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>();
  const [history, setHistory] = useState<Schema<"AssessmentView">[]>([]);
  const [notice, setNotice] = useState("");
  const requestKey = useRef(crypto.randomUUID());
  const criterionId = useId();
  const row = matrix?.rows.find(r => r.obligationId === criterion);
  const refresh = useCallback(async () => {
    try { setHistory(await api<Schema<"AssessmentView">[]>(base)); }
    catch (reason) { setError(reason); }
  }, [base]);
  const pending = history.some(job => ["QUEUED", "RUNNING"].includes(job.status));
  useEffect(() => {
    void refresh();
    const timer = setInterval(() => void refresh(), pending ? 5000 : 30000);
    return () => clearInterval(timer);
  }, [pending, refresh]);
  function invalidate() {
    setPreview(undefined); setSharing(false); setNotice("");
    requestKey.current = crypto.randomUUID();
  }
  async function review() {
    setBusy(true); setError(undefined); setSharing(false);
    try {
      setPreview(await api<Schema<"AssessmentPreview">>(base + "/preview", "POST", {
        obligationId: criterion, evidenceIds: selected,
      }));
    } catch (reason) { setError(reason); setPreview(undefined); }
    finally { setBusy(false); }
  }
  async function submit() {
    if (!preview || !sharing || busy) return;
    setBusy(true); setError(undefined);
    try {
      await api<Schema<"AssessmentView">>(base, "POST", {
        obligationId: criterion, evidenceIds: selected,
        previewHash: preview.previewHash, shareReviewedMetadata: true,
      }, requestKey.current);
      setNotice("Assessment queued. One provider request maximum; no automatic retry.");
      setPreview(undefined); setSharing(false); requestKey.current = crypto.randomUUID();
      await refresh();
    } catch (reason) { setError(reason); }
    finally { setBusy(false); }
  }
  return <Panel title="Review selected evidence metadata" className="alignment-review">
    <p>Compare recorded metadata with one signed criterion. This advisory review cannot
      establish functional correctness, human acceptance or payment entitlement.</p>
    <Feedback error={error} />
    {notice && <p role="status">{notice}</p>}
    <label htmlFor={criterionId}>Signed criterion</label>
      <select id={criterionId} value={criterion} disabled={busy} onChange={event => {
        setCriterion(event.target.value); setSelected([]); invalidate();
      }}>
        <option value="">Choose a signed milestone criterion</option>
        {matrix?.rows.map((item, index) => <option key={item.obligationId} value={item.obligationId}>
          Milestone {index + 1} · agreement v{item.agreementVersion}
        </option>)}
      </select>
    {row && <>
      <p>{row.acceptanceCriterion}</p>
      <fieldset disabled={busy}>
        <legend>Select up to eight immutable evidence records</legend>
        {row.evidence.length === 0 && <p>No evidence recorded for this criterion.</p>}
        {row.evidence.map((record, index) => <label className="check" key={record.id}>
          <input type="checkbox" checked={selected.includes(record.id)}
            disabled={record.integrity !== "VERIFIED_SNAPSHOT_AND_RECORD" ||
              (!selected.includes(record.id) && selected.length >= 8)}
            onChange={event => {
              setSelected(event.target.checked ? [...selected, record.id] : selected.filter(id => id !== record.id));
              invalidate();
            }} />
          <span>Evidence {index + 1}<small className="metadata-key">
            {record.id.slice(0,14)}…{record.id.slice(-8)} · {record.sourceAuthentication.replaceAll("_", " ")}
          </small></span>
        </label>)}
      </fieldset>
      <button type="button" disabled={busy || selected.length === 0} onClick={() => void review()}>
        Review data to share
      </button>
    </>}
    {preview && <section className="review-term" style={{overflowWrap:"anywhere"}}>
      <h3>Review this disclosure</h3>
      <p>Destination: {preview.providerEndpoint || "No provider configured"}</p>
      <p>Model: {preview.model || "Not configured"} · agreement v{preview.agreementVersion}</p>
      <p>Signed criterion: {preview.acceptanceCriterion}</p>
      {preview.metadata.map(record => <article key={record.evidenceId}>
        <h4>Recorded summary</h4><p>{record.summary || "No summary recorded"}</p>
        <p>Source: {record.sourceId} · revision {record.sourceRevision}</p>
        <p>Authentication at collection: {record.sourceAuthentication.replaceAll("_", " ")}</p>
        <code>{record.recordHash}</code>
      </article>)}
      <p>Private snapshot bytes, code diffs and test reports are excluded. Metadata alone
        may be insufficient. Existing GitHub grants are not reauthorized by this review.</p>
      <Detail title="Inspect exact technical payload"><Json value={preview.payload} /></Detail>
      <label className="check"><input type="checkbox" checked={sharing} disabled={busy}
        onChange={event => setSharing(event.target.checked)} />
        <span>I allow this signed criterion and selected metadata to be sent once to the provider above.</span>
      </label>
      <button type="button" disabled={busy || !sharing || !providerConfigured} onClick={() => void submit()}>
        Request advisory assessment
      </button>
      {!providerConfigured && <p>The owner-configured provider is disabled. No request will be sent.</p>}
    </section>}
    <h3>Assessment history</h3>
    {history.length === 0 && <p>No saved metadata assessments.</p>}
    {history.map(job => <article className="review-term" key={job.id} style={{overflowWrap:"anywhere"}}>
      <h4>Agreement v{job.agreementVersion} · {job.status.replaceAll("_", " ")}</h4>
      <p>Freshness: {job.freshness.toLowerCase()} · {job.model} · {new Date(job.createdAt).toLocaleString()}</p>
      {job.errorCode && <p>Assessment stopped: {job.errorCode.replaceAll("_", " ")}. No automatic retry.</p>}
      {job.result?.findings.map(finding => <div key={finding.obligationId}>
        <p><strong>{finding.judgement.replaceAll("_", " ")}</strong> · {finding.acceptanceCriterion}</p>
        {finding.missingEvidence.map((item, i) => <p key={`missing-${i}`}>Missing evidence: {item}</p>)}
        {finding.judgement === "INSUFFICIENT_EVIDENCE" && finding.missingEvidence.length === 0 &&
          <p>The model did not enumerate a missing-evidence checklist. Review its uncertainty and source records.</p>}
        {finding.uncertainty.map((item, i) => <p key={`uncertain-${i}`}>Uncertainty: {item}</p>)}
        {finding.citations.map((citation, i) =>
          <blockquote key={`source-${i}`}><p>Source span: {readableSpan(citation.quote)}</p><cite>{citation.sourceId}</cite></blockquote>)}
        {finding.contradictoryEvidence.map((citation, i) =>
          <blockquote key={`conflict-${i}`}><p>Conflicting span: {readableSpan(citation.quote)}</p><cite>{citation.sourceId}</cite></blockquote>)}
        <p>Human review: {finding.recommendedHumanReview}</p>
      </div>)}
      <p>Functional verification: not assessed. Human acceptance: check the separate settlement record.</p>
      {job.status === "QUEUED" && job.createdBy === userId && <button type="button" disabled={busy}
        onClick={async () => {
          setBusy(true); setError(undefined);
          try { await api(base + `/${job.id}/cancel`, "POST"); await refresh(); }
          catch (reason) { setError(reason); }
          finally { setBusy(false); }
        }}>Cancel before disclosure</button>}
      {job.status === "RUNNING" && <p>Review has started; data already sent cannot be recalled.</p>}
      <Detail title="Inspect saved advisory result"><Json value={job} /></Detail>
    </article>)}
  </Panel>;
}
