"use client";
import { useCallback, useEffect, useId, useRef, useState } from "react";
import { api, type Schema } from "../lib/api";
import { Detail, Feedback, Json, Panel } from "./ui";
import { ContributionWitnesses } from "./contribution-witnesses";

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

function WitnessDisclosure({ text }: { text: string }) {
  let report: Record<string,unknown>;
  try { report=JSON.parse(text) as Record<string,unknown>; }
  catch { return <blockquote>{text}</blockquote>; }
  return <>
    <p><strong>{String(report.result)}</strong> · {String(report.summary)}</p>
    <p>Environment: {String(report.environmentId)} · exit code {String(report.exitCode)}</p>
    <p>Mapped tests: {Array.isArray(report.testIds) ? report.testIds.map(String).join(", ") : "Not supplied"}</p>
    <p>Agreement v{String(report.agreementVersion)} · source revision {String(report.sourceRevision)}</p>
    <p>Recorded execution: {String(report.startedAt)} → {String(report.finishedAt)}</p>
    {report.issuerId && <p>Execution issuer: {String(report.issuerId)} · run {String(report.runId)}</p>}
    <Detail title="Inspect the exact serialized report and artifact IDs"><pre>{text}</pre></Detail>
  </>;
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
  const [includeContent, setIncludeContent] = useState(false);
  const [spanRecord, setSpanRecord] = useState("");
  const [spanStart, setSpanStart] = useState("0");
  const [spanEnd, setSpanEnd] = useState("0");
  const [witnesses, setWitnesses] = useState<Schema<"WitnessView">[]>([]);
  const [witnessIds, setWitnessIds] = useState<string[]>([]);
  const [snapshotText, setSnapshotText] = useState("");
  const requestKey = useRef(crypto.randomUUID());
  const criterionId = useId();
  useEffect(() => {
    setPreview(undefined); setSharing(false); requestKey.current=crypto.randomUUID();
  },[matrix?.contextHash]);
  const row = matrix?.rows.find(r => r.obligationId === criterion);
  const refresh = useCallback(async () => {
    try {
      const [jobs, reports] = await Promise.all([
        api<Schema<"AssessmentView">[]>(base),
        api<Schema<"WitnessView">[]>(`/projects/${projectId}/intelligence/witnesses`),
      ]);
      setHistory(jobs); setWitnesses(reports);
    }
    catch (reason) { setError(reason); }
  }, [base, projectId]);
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
  function selection() {
    const record = row?.evidence.find(r => r.id === spanRecord && selected.includes(r.id));
    return {obligationId:criterion, evidenceIds:selected, witnessIds,
      selectedSpans: includeContent && record ? [{evidenceId:record.id,
        contentHash:record.contentHash, sourceRevision:record.sourceRevision,
        start:Number(spanStart), end:Number(spanEnd)}] : []};
  }
  async function readSnapshot() {
    if (!spanRecord || !selected.includes(spanRecord)) return;
    setBusy(true); setError(undefined); setSnapshotText(""); invalidate();
    try {
      const response = await fetch(`/api/v1/evidence/${spanRecord}/snapshot`, {credentials:"same-origin", cache:"no-store"});
      if (!response.ok || !response.body) throw new Error("Snapshot is unavailable. Refresh source access before retrying.");
      const reader = response.body.getReader(); const chunks: Uint8Array[] = []; let size = 0;
      try {
        while (true) {
          const next = await reader.read(); if (next.done) break;
          size += next.value.byteLength;
          if (size > 256 * 1024) throw new Error("Select a UTF-8 snapshot smaller than 256 KiB.");
          chunks.push(next.value);
        }
      } finally { await reader.cancel(); }
      const bytes = new Uint8Array(size); let cursor = 0;
      chunks.forEach(chunk => { bytes.set(chunk, cursor); cursor += chunk.byteLength; });
      setSnapshotText(new TextDecoder("utf-8", {fatal:true}).decode(bytes));
      setSpanStart("0"); setSpanEnd("0");
    } catch (reason) { setError(reason); }
    finally { setBusy(false); }
  }
  async function review() {
    setBusy(true); setError(undefined); setSharing(false);
    try {
      setPreview(await api<Schema<"AssessmentPreview">>(base + "/preview", "POST", {
        ...selection(),
      }));
    } catch (reason) { setError(reason); setPreview(undefined); }
    finally { setBusy(false); }
  }
  async function submit() {
    if (!preview || !sharing || busy) return;
    setBusy(true); setError(undefined);
    try {
      await api<Schema<"AssessmentView">>(base, "POST", {
        ...selection(), shareSelectedContent: preview.privateBytesShared,
        previewHash: preview.previewHash, shareReviewedMetadata: true,
      }, requestKey.current);
      setNotice("Assessment queued. One provider request maximum; no automatic retry.");
      setPreview(undefined); setSharing(false); requestKey.current = crypto.randomUUID();
      await refresh();
    } catch (reason) { setError(reason); }
    finally { setBusy(false); }
  }
  return <Panel title="Review contribution evidence" className="alignment-review">
    <p>Compare selected sources with one signed criterion. This advisory review cannot
      establish functional correctness, human acceptance or payment entitlement.</p>
    <Feedback error={error} />
    {notice && <p role="status">{notice}</p>}
    <label htmlFor={criterionId}>Signed criterion</label>
      <select id={criterionId} value={criterion} disabled={busy} onChange={event => {
        setCriterion(event.target.value); setSelected([]); setWitnessIds([]);
        setIncludeContent(false); setSpanRecord(""); setSnapshotText(""); invalidate();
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
      <label className="check"><input type="checkbox" checked={includeContent} disabled={busy}
        onChange={e => {setIncludeContent(e.target.checked); invalidate();}} />
        <span>Select an exact private text excerpt for review</span></label>
      {includeContent && <fieldset disabled={busy}>
        <legend>Choose an excerpt · at most 8000 characters</legend>
        <label>Selected snapshot<select aria-label="Selected snapshot" value={spanRecord} onChange={e => {setSpanRecord(e.target.value); setSnapshotText(""); invalidate();}}>
          <option value="">Choose from checked evidence</option>
          {row.evidence.filter(r => selected.includes(r.id)).map((r,i) => <option key={r.id} value={r.id}>
            Evidence {i+1} · revision {r.sourceRevision}</option>)}
        </select></label>
        <button type="button" disabled={!spanRecord} onClick={() => void readSnapshot()}>Read snapshot locally</button>
        <p>Reading here stays in your browser. Drag across the text to select the exact excerpt for the disclosure preview.</p>
        {snapshotText && <label>Select relevant text<textarea aria-label="Select relevant text" readOnly value={snapshotText} rows={9}
          onSelect={event => {
            const target = event.currentTarget;
            setSpanStart(String(Array.from(snapshotText.slice(0,target.selectionStart)).length));
            setSpanEnd(String(Array.from(snapshotText.slice(0,target.selectionEnd)).length)); invalidate();
          }} /></label>}
        <p>{Math.max(0,Number(spanEnd)-Number(spanStart))} characters selected.</p>
        <Detail title="Advanced source offsets"><label>Start character (inclusive)<input type="number" min={0} value={spanStart}
          onChange={e => {setSpanStart(e.target.value); invalidate();}} /></label>
        <label>End character (exclusive)<input type="number" min={1} value={spanEnd}
          onChange={e => {setSpanEnd(e.target.value); invalidate();}} /></label></Detail>
        <p>Only the exact excerpt shown in the next preview may be disclosed. Review it for secrets.</p>
      </fieldset>}
      <ContributionWitnesses base={`/projects/${projectId}/intelligence`} row={row} witnesses={witnesses}
        selected={witnessIds} onSelection={setWitnessIds} refresh={refresh} invalidate={invalidate} />
      <button type="button" disabled={busy || selected.length === 0 ||
        (includeContent && (!selected.includes(spanRecord) || Number(spanEnd) <= Number(spanStart) || Number(spanEnd)-Number(spanStart) > 8000))}
        onClick={() => void review()}>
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
      {preview.privateBytesShared ? <><h4>Exact selected content to disclose</h4>
        {(preview.selectedSources ?? []).map((source,i) => <article key={i}>
          <p>{String(source.kind)} · {String(source.trust)}</p><code>{String(source.id)}</code>
          {source.kind === "FUNCTIONAL_WITNESS" ? <WitnessDisclosure text={String(source.text)} /> :
            <blockquote style={{whiteSpace:"pre-wrap"}}>{String(source.text)}</blockquote>}
        </article>)}
        <p>Sensitive-data filters are incomplete. Review every character before consenting.</p>
      </> : <p>Private snapshot bytes, code diffs and test reports are excluded. Metadata alone may be insufficient.</p>}
      <p>Existing GitHub grants are not reauthorized by this review.</p>
      <Detail title="Inspect exact technical payload"><Json value={preview.payload} /></Detail>
      <label className="check"><input type="checkbox" checked={sharing} disabled={busy}
        onChange={event => setSharing(event.target.checked)} />
        <span>I allow this signed criterion and the exact {preview.privateBytesShared ? "selected private content" : "metadata"} above to be sent once to this provider.</span>
      </label>
      <button type="button" disabled={busy || !sharing || !providerConfigured} onClick={() => void submit()}>
        Request advisory assessment
      </button>
      <button type="button" disabled={busy} onClick={() => {
        invalidate(); setNotice("Preview cleared. Review again before sharing.");
      }}>Clear disclosure preview</button>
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
