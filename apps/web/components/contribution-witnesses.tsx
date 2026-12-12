"use client";
import { useState } from "react";
import { api, type Schema } from "../lib/api";
import { Detail, Feedback, Json } from "./ui";

export function ContributionWitnesses({ base, row, witnesses, selected, onSelection, refresh, invalidate }: {
  base: string;
  row?: Schema<"EvidenceMatrixRow">;
  witnesses: Schema<"WitnessView">[];
  selected: string[];
  onSelection: (ids: string[]) => void;
  refresh: () => Promise<void>;
  invalidate: () => void;
}) {
  const [recordId, setRecordId] = useState("");
  const [environment, setEnvironment] = useState("");
  const [testId, setTestId] = useState("");
  const [summary, setSummary] = useState("");
  const [result, setResult] = useState("INCOMPLETE");
  const [started, setStarted] = useState("");
  const [finished, setFinished] = useState("");
  const [exitCode, setExitCode] = useState("0");
  const [error, setError] = useState<unknown>();
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [reviewId, setReviewId] = useState("");
  const [reviewDecision, setReviewDecision] = useState("INSUFFICIENT");
  const [reviewNote, setReviewNote] = useState("");
  const reports = witnesses.filter(w => w.report.kind === "TEST_REPORT" &&
    w.report.obligationId === row?.obligationId && w.report.agreementVersion === row?.agreementVersion);
  async function save() {
    const record = row?.evidence.find(r => r.id === recordId);
    if (!record || !row) return;
    setBusy(true); setError(undefined); setNotice("");
    try {
      await api(base + "/witnesses", "POST", {
        obligationId: row.obligationId, agreementVersion: row.agreementVersion,
        evidenceId: record.id, contentHash: record.contentHash, sourceRevision: record.sourceRevision,
        artifactHash: record.contentHash, environmentId: environment, testIds: [testId], result,
        exitCode: Number(exitCode), startedAt: new Date(started).toISOString(),
        finishedAt: new Date(finished).toISOString(), summary,
      });
      setNotice("Report recorded as a claim, without trusted execution attestation.");
      invalidate(); await refresh();
    } catch (reason) { setError(reason); }
    finally { setBusy(false); }
  }
  return <section className="review-term" style={{overflowWrap:"anywhere"}}>
    <h3>Functional verification witnesses</h3>
    <p>Reports link a claimed test to an exact snapshot and signed criterion. A reported pass
      is separate from verified execution, human acceptance and payment.</p>
    <Feedback error={error} />{notice && <p role="status">{notice}</p>}
    {reports.length === 0 && <p>No mapped functional report. This means evidence is missing; it does not mean the work failed.</p>}
    {reports.map(w => <article className="review-term" key={w.id}>
      <h4>{String(w.report.result)} · {String(w.report.environmentId)}</h4>
      <p>{String(w.report.summary)}</p><p>Trust: {w.trust === "AUTHENTICATED_EXECUTION_RECORD"
        ? "Execution record authenticated at collection. Criterion quality and human acceptance remain separate."
        : "User reported, not attested."}</p>
      <label className="check"><input type="checkbox" checked={selected.includes(w.id)}
        onChange={event => { onSelection(event.target.checked ? [...selected, w.id] : selected.filter(id => id !== w.id)); invalidate(); }} />
        <span>Include this report in the exact disclosure preview</span></label>
      <p>Human reviews: {witnesses.filter(r => r.report.witnessId === w.id).map(r => String(r.report.decision)).join(", ") || "None recorded"}</p>
      <button disabled={busy} type="button" onClick={async () => {
        setBusy(true); setError(undefined);
        try { await api(base + "/witness-reviews", "POST", {witnessId:w.id,
          decision:"INSUFFICIENT", note:"Request exact trusted CI readback and criterion mapping."});
          invalidate(); await refresh(); }
        catch (reason) { setError(reason); }
        finally { setBusy(false); }
      }}>Record that trusted verification is missing</button>
      <Detail title="Inspect exact report and review identity"><Json value={w} /></Detail>
    </article>)}
    {reports.length > 0 && <Detail title="Record a human witness review">
      <fieldset disabled={busy}>
        <legend>Your review of the report · separate from financial acceptance</legend>
        <label>Report<select aria-label="Report to review" value={reviewId} onChange={e => setReviewId(e.target.value)}>
          <option value="">Choose a report</option>
          {reports.map((w,i) => <option key={w.id} value={w.id}>Report {i+1} · {String(w.report.result)}</option>)}
        </select></label>
        <label>Review decision<select aria-label="Witness review decision" value={reviewDecision} onChange={e => setReviewDecision(e.target.value)}>
          <option value="INSUFFICIENT">Evidence is insufficient</option>
          <option value="CORROBORATES">My review corroborates this report</option>
          <option value="CHALLENGES">My review challenges this report</option>
        </select></label>
        <label>Review note<textarea aria-label="Witness review note" value={reviewNote} maxLength={2000} onChange={e => setReviewNote(e.target.value)} /></label>
        <button type="button" disabled={!reviewId || !reviewNote.trim()} onClick={async () => {
          setBusy(true); setError(undefined);
          try { await api(base + "/witness-reviews", "POST", {witnessId:reviewId,decision:reviewDecision,note:reviewNote});
            setNotice("Your review was recorded separately. No work acceptance or payment was authorized.");
            invalidate(); await refresh(); }
          catch (reason) { setError(reason); }
          finally { setBusy(false); }
        }}>Record my witness review</button>
      </fieldset>
    </Detail>}
    {row && <Detail title="Record a test report">
      <fieldset disabled={busy}>
        <legend>Claimed execution metadata · no code will run</legend>
        <label>Exact snapshot<select aria-label="Exact snapshot" value={recordId} onChange={e => setRecordId(e.target.value)}>
          <option value="">Choose a verified snapshot</option>
          {row.evidence.filter(r => r.integrity === "VERIFIED_SNAPSHOT_AND_RECORD").map((r,i) =>
            <option key={r.id} value={r.id}>Evidence {i+1} · {r.id.slice(0,14)}…</option>)}
        </select></label>
        <label>Execution environment<input value={environment} maxLength={160} onChange={e => setEnvironment(e.target.value)} /></label>
        <label>Test or criterion mapping ID<input value={testId} maxLength={160} onChange={e => setTestId(e.target.value)} /></label>
        <label>Reported result<select aria-label="Reported result" value={result} onChange={e => setResult(e.target.value)}>
          <option value="INCOMPLETE">Incomplete</option><option value="PASS">Pass</option><option value="FAIL">Fail</option>
        </select></label>
        <label>Exit code<input type="number" min={0} max={255} value={exitCode} onChange={e => setExitCode(e.target.value)} /></label>
        <label>Started (your local time)<input type="datetime-local" value={started} onChange={e => setStarted(e.target.value)} /></label>
        <label>Finished (your local time)<input type="datetime-local" value={finished} onChange={e => setFinished(e.target.value)} /></label>
        <label>What was exercised?<textarea aria-label="What was exercised?" value={summary} maxLength={2000} onChange={e => setSummary(e.target.value)} /></label>
        <button type="button" disabled={!recordId || !environment || !testId || !started || !finished || !summary}
          onClick={() => void save()}>Record claimed test result</button>
      </fieldset>
    </Detail>}
  </section>;
}
