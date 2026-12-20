"use client";
import { eventLink } from "./activity";
import { useRef, useCallback, useEffect, useState } from "react";
import { api, units, type Schema } from "../lib/api";
import { Detail, Feedback, Field, Form, Json, Panel, text } from "./ui";
import { ScopeWizard } from "./scope-wizard";
import { tokenLabel } from "../lib/token-display";
import { AlignmentReview } from "./alignment-review";
import { ExecutionReview } from "./execution-review";

type S<
  K extends keyof import("../../../packages/shared/api").components["schemas"],
> = Schema<K>;

function CapturedSource({project,analysis,id}:{project:string;analysis:string;id:string}) {
  const [source,setSource]=useState<S<"Source">>();
  const [error,setError]=useState<unknown>();
  return <>
    <button type="button" onClick={async()=>{
      setError(undefined);
      try { setSource(await api<S<"Source">>("/projects/"+project+"/citation?"+
        new URLSearchParams({analysis,sourceId:id}))); } catch(e) { setError(e); }
    }}>Read captured source</button>
    <Feedback error={error}/>
    {source && <blockquote style={{whiteSpace:"pre-wrap"}}>{source.body}</blockquote>}
  </>;
}

export function IntelligenceWorkspace({
  project,
  initialIssue="",
  userId,
  agreements,
  drafts,
  tasks,
  evidence,
  proposals,
  settlement,
  onProposalSubmitted,
  onEvidenceReview,
}: {
  project: S<"ProjectView">;
  initialIssue?:string;
  userId: string;
  agreements: S<"AgreementView">[];
  drafts: S<"MilestoneView">[];
  tasks: S<"TaskView">[];
  evidence: S<"EvidenceView">[];
  proposals: S<"ProposalView">[];
  settlement?: S<"SettlementView">;
  onProposalSubmitted: () => void;
  onEvidenceReview: () => void;
}) {
  const [data, setData] = useState<S<"IntelligenceView"> | null>(null);
  const [issueId, setIssueId] = useState(initialIssue);
  const generation=useRef(0);
  const activeIssue=useRef(issueId);
  activeIssue.current=issueId;
  const [earlier,setEarlier]=useState<S<"DiscussionView">[]>([]);
  const [exhausted,setExhausted]=useState(false);
  const [reading,setReading]=useState(false);
  const [error, setError] = useState<unknown>();
  const [context, setContext] = useState<{key: string; snapshot: unknown}>();
  const [originals, setOriginals] = useState<Record<string, S<"Requirement">>>({});
  const [notice, setNotice] = useState("");
  const [reviewId, setReviewId] = useState("");
  const [sharing, setSharing] = useState(false);
  const [autoAnalyze, setAutoAnalyze] = useState(false);
  const [message, setMessage] = useState("");
  const [claims, setClaims] = useState<S<"ClaimRecommendations">>();
  const [preferenceHistory, setPreferenceHistory] = useState<{analysisId:string;rows:Record<string,unknown>[]}>();
  const [evidenceMatrix, setEvidenceMatrix] = useState<S<"EvidenceMatrix">>();
  const [matrixError, setMatrixError] = useState<unknown>();
  const [matrixRevision, setMatrixRevision] = useState(0);
  const [freshness, setFreshness] = useState<S<"AnalysisFreshness">>();
  const base = `/projects/${project.id}/intelligence`;
  const currency = tokenLabel(project);
  type Link = NonNullable<S<"DiscussionCreate">["link"]>;
  const sources: { label: string; link: Link }[] = [
    ...tasks.map(t => ({label: "Task / " + t.title, link: {kind: "TASK" as const, targetId: t.id}})),
    ...drafts.map(m => ({label: "Milestone / " + m.milestone.title + " r" + m.revision, link: {kind: "MILESTONE" as const, targetId: m.id}})),
    ...evidence.map(e => ({label: "Evidence / " + (e.record.summary || e.id), link: {kind: "EVIDENCE" as const, targetId: e.id}})),
    ...proposals.map(p => ({label: "Proposal / " + p.rationale.slice(0, 80), link: {kind: "PROPOSAL" as const, targetId: p.id}})),
    {label: "Request project completion", link: {kind: "REQUEST_COMPLETION"}},
    {label: "Request project cancellation", link: {kind: "REQUEST_CANCELLATION"}},
  ];
  function linkKey(link: Link) {
    return link.kind + ("targetId" in link ? "/" + link.targetId : "");
  }
  const contextKey = [issueId, data?.nextSequence, project.activeVersion].join("/");
  function reference(link: Link, eventId: string) {
    if (link.kind === "REQUIREMENT") {
      const analysis = data?.analyses.find(a => a.id === link.targetId);
      const original = originals[eventId] ?? analysis?.result?.analysis.requirements.find(r => r.id === link.requirementId);
      return <Detail title={link.decision + " / " + link.requirementId + " (advisory)"}>
        {original ? <>
          <blockquote>{original.statement}</blockquote>
          {original.citations.map((citation, index) =>
            <p key={index}>{sourceLabel(citation.sourceId)} / {citation.quote}</p>)}
        </> : <button onClick={() => void action(async () => {
          const saved = await api<S<"Requirement">>(base + "/discussion/" + eventId + "/original");
          setOriginals(previous => ({...previous, [eventId]: saved}));
        })}>Read original suggestion and sources</button>}
        <code>{link.targetId}</code>
      </Detail>;
    }
    const label = sources.find(s => linkKey(s.link) === linkKey(link))?.label;
    return <p>{label || link.kind} {"targetId" in link && <code>{link.targetId}</code>}</p>;
  }
  function eventRow(e: S<"DiscussionView">) {
    return <li key={e.id}>
      <p className="kicker">Event {e.sequence} / {personLabel(e.participantId)} / version {e.baseVersion}
        {e.baseVersion !== project.activeVersion && " (earlier agreement)"}</p>
      {e.link && reference(e.link, e.id)}
      <p>{e.message}</p><a href={eventLink(project.id,"discussion/"+e.id)}>Open event</a>
      <small>{new Date(e.observedAt).toLocaleString()}</small>
    </li>;
  }
  const refresh = useCallback(async () => {
    if(activeIssue.current!==issueId)return;
    const request=++generation.current;
    try {
      const snapshot=await api<S<"IntelligenceView">>(base+(issueId?"?issueId="+issueId:""));
      if(request!==generation.current || activeIssue.current!==issueId)return;
      setData(snapshot);
      setEarlier([]); setExhausted(snapshot.events.length<100);
      setError(undefined);
    } catch (e) {
      setError(e);
    }
  }, [base,issueId]);
  useEffect(() => {
    void refresh();
  }, [refresh]);
  useEffect(() => {
    setEvidenceMatrix(undefined);
    setMatrixError(undefined);
    let current = true;
    api<S<"EvidenceMatrix">>(base + "/evidence-matrix")
      .then((value) => { if (current) setEvidenceMatrix(value); })
      .catch((reason) => { if (current) setMatrixError(reason); });
    return () => { current = false; };
  }, [base,project.activeVersion,matrixRevision]);
  const pending = data?.analyses.some((a) =>
    ["QUEUED", "RUNNING"].includes(a.status),
  );
  useEffect(() => {
    if (!pending) return;
    const timer = setInterval(() => void refresh(), 5000);
    return () => clearInterval(timer);
  }, [pending, refresh]);
  useEffect(() => {
    setContext(undefined);
    setSharing(false);
    setAutoAnalyze(false);
  }, [issueId, project.activeVersion, data?.nextSequence]);
  const selected = data?.issues.find((i) => i.id === issueId);
  const job = data?.analyses.find((a) => a.issueId === issueId);
  const result = job?.result;
  const latest=data?.events.filter(e=>e.issueId===issueId).at(-1);
  const [origin,setOrigin]=useState<string>();

  useEffect(() => {
    setFreshness(undefined);
    if (!job || job.status !== "SUCCEEDED") return;
    let current = true;
    const id = job.id;
    const check = async () => {
      try {
        const value = await api<S<"AnalysisFreshness">>(`/intelligence/analyses/${id}/freshness`);
        if (current) setFreshness(value);
      } catch {
        if (current) setFreshness({analysisId:id,state:"UNAVAILABLE",actionable:false});
      }
    };
    void check();
    const timer = setInterval(() => void check(), 30000);
    return () => { current = false; clearInterval(timer); };
  }, [job?.id, data, project.activeVersion]);
  const active = agreements.find(
    (a) => a.status === "ACTIVE" && a.version === project.activeVersion,
  );
  const stale =
    job && job.status === "SUCCEEDED" &&
    (job.baseVersion !== project.activeVersion ||
      job.sequence !== data?.nextSequence ||
      freshness?.analysisId !== job.id || freshness?.actionable !== true);
  const draftChanged=!!origin && (origin!==job?.id || !!stale);
  const canPropose = project.parties.some(
    (p) => p.userId === userId && p.role !== "RESOLVER",
  );
  const financialStateReady =
    project.activeVersion === "0" || (!!active && !!settlement);
  function personLabel(id: string) {
    const party = project.parties.find((p) => p.userId === id);
    if (!party) return "Project participant " + id.slice(0, 8);
    if (id === project.leadUserId) return "Team lead";
    return (
      party.role.toLowerCase() +
      " · " +
      party.walletAddress.slice(0, 8) +
      "…" +
      party.walletAddress.slice(-4)
    );
  }
  function sourceLabel(id: string) {
    if (id.startsWith("agreement:"))
      return id.endsWith(":criteria")
        ? "Signed acceptance criteria"
        : "Signed project scope";
    if (id.startsWith("party:")) return personLabel(id.slice(6));
    if (id.startsWith("task:"))
      return (
        tasks.find((t) => t.id === id.slice(5))?.title ||
        "Project task " + id.slice(5, 13)
      );
    if (id.startsWith("milestone:"))
      return (
        active?.manifest.milestones.find((m) => m.milestoneId === id.slice(10))
          ?.title || "Signed milestone"
      );
    if (id.startsWith("event:"))
      return (
        "Discussion event " +
        (data?.events.find((e) => e.id === id.slice(6))?.sequence ||
          id.slice(6, 14))
      );
    return id;
  }
  async function action(task: () => Promise<unknown>) {
    setError(undefined);
    setNotice("");
    try {
      await task();
      await refresh();
    } catch (e) {
      setError(e);
    }
  }
  async function requestAnalysis(expectedSequence: number) {
    return api<S<"AnalysisView">>(
      base + "/analyses",
      "POST",
      {
        issueId,
        expectedSequence,
        baseVersion: project.activeVersion,
        shareAuthorizedText: true,
      },
      crypto.randomUUID(),
    );
  }
  const openQuestions = [...new Set([
    ...(result?.analysis.questions ?? []),
    ...(result?.analysis.requirements.flatMap(r=>r.uncertainties) ?? []),
  ])].filter(q=>q.trim());
  function draftQuestion(q:string) {
    if(draftChanged || stale || !job || job.status!=="SUCCEEDED")return;
    setOrigin(job?.id);
    setAutoAnalyze(false);
    setMessage(old=>[old,"Could we clarify the following? "+q].filter(Boolean).join("\n"));
    document.querySelector<HTMLTextAreaElement>('textarea[name="message"]')?.focus();
  }
  if (!data)
    return (
      <Panel title="Agreement intelligence">
        <Feedback error={error} />
        <p role="status">Reading authorized project records…</p>
        <button onClick={() => void refresh()}>Retry read</button>
      </Panel>
    );
  return (
    <>
      <div className="intelligence-discussion issue-tools">
        <label className="field">
          Negotiation issue
          <select
            value={issueId}
            onChange={(e) => {
              if(message.trim() && !window.confirm("Discard this unsent reply and switch issues?"))return;
              setIssueId(e.target.value);
              setReviewId("");
              setContext(undefined);
              setSharing(false);
              setAutoAnalyze(false);
              setMessage("");setOrigin(undefined);
            }}
          >
            <option value="">Choose an issue</option>
            {data.issues.map((i) => (
              <option key={i.id} value={i.id}>
                {i.title}
              </option>
            ))}
          </select>
        </label>

        <Detail title="Start a new issue">
        <Form
          title="Open a negotiation issue"
          submit="Create issue"
          onSubmit={async (d) => {
            if(message.trim() && !window.confirm("Discard this unsent reply and start a new issue?"))throw Error("Your reply is still here.");
            const issue = await api<S<"IssueView">>(base + "/issues", "POST", {
              title: text(d, "title"),
            });
            setIssueId(issue.id);
            setMessage('');setOrigin(undefined);
            setReviewId('');
            setContext(undefined);
            setSharing(false);
            setAutoAnalyze(false);
            await refresh();
          }}
        >
          <Field label="Issue title" name="title" />
        </Form>

        </Detail>
      </div>
      {!selected && <p className="notice">Select a request to check its sources and reply, or start a new issue. You can discuss changes without AI.</p>}
      {selected && <section className="negotiation" aria-label="Negotiation brief">
        <div>
          <div className="kicker">Discussion · not signed</div>
          <h3>{selected.title}</h3>
          {latest && <><small>Latest · {personLabel(latest.participantId)}</small>
            <p className="narrative-text">{latest.message}</p></>}
          <div className="thread-tools"><a href="#discussion-log">Read conversation</a>
          <button type="button" className="quiet update-thread" onClick={()=>void refresh()}>Check for updates</button></div>
        </div>
        <div>
          <div className="kicker">Signed scope · {active?"v"+active.version:"—"}</div>
          <p className="narrative-text">{active?.manifest.scope || (project.activeVersion==="0"?"No active scope yet.":"Active terms not loaded.")}</p>
          <a href="#obligations">Check signed criteria</a>
        </div>
        {job && <div className="clarify">
          <div className="kicker">{data.providerConfigured?"AI advice":"Saved AI advice"} · {stale?"Unverified context":!result?"No result": "Based on v"+job.baseVersion}</div>
          {stale ? <p role="status">This analysis may be out of date. Discuss manually until it can be verified.</p> :
            result && <><h3>{result.analysis.scope.label.replaceAll("_"," ")}</h3><p>{result.analysis.scope.explanation}</p></>}
          {!data.providerConfigured && <p>Analysis offline. Manual replies available.</p>}

          {result && result.analysis.requirements.map((r,i)=>
            <article key={r.id} className="decision-item">
              <strong>{stale?"Saved reading · ":""}{r.id} · {r.classification.replaceAll("_"," ")}</strong>
              <p>{r.statement}</p>
              {r.citations[0] ? <blockquote>“<span>{r.citations[0].quote}</span>”
                <cite>{sourceLabel(r.citations[0].sourceId)}</cite></blockquote>
                : <p>No quoted source. Ask for confirmation.</p>}
              {r.uncertainties.map(q=><p key={q}>Unresolved · {q}</p>)}
              {result.analysis.relations.filter(rel=>rel.source===r.id||rel.target===r.id).map((rel,j)=>
                <p key={j}>{rel.kind} · {rel.explanation}</p>)}
              <a href={"#candidate-"+i}>{stale?"Inspect historical sources":"Review sources or correct wording"}</a>
            </article>)}
          {draftChanged && <p className="notice">Review your existing draft before adding a new suggestion.</p>}
          {!stale && job.status==="SUCCEEDED" && project.status!=="ARCHIVED" &&
            openQuestions.map(q=><div className="citation-row" key={q}><span>{q}
              {message.includes("Could we clarify the following? "+q)
                ? <small>Added to your draft · not posted</small>
                : message.length+q.length+34>8000 && <small>Shorten the draft to add this question.</small>}
              </span>
              <button type="button" disabled={draftChanged || message.length+q.length+34>8000 || message.includes("Could we clarify the following? "+q)}
                onClick={()=>draftQuestion(q)}>Draft question</button></div>)}
          <a href="#ai-review">Read the full analysis</a>
          <p>Confirm wording with the team. Only signed, activated terms change obligations.</p>

        </div>}
      </section>}
      {selected && <div className="reply-box">
            <Form
              key={issueId}
              title={"Reply to · "+selected.title}
              disabled={project.status === "ARCHIVED"}
              submit="Post to discussion"
              onSubmit={async (d) => {
                if(draftChanged)throw Error("Review the changed context before posting.");
                if(!message.trim()) throw Error("Write a question or response before posting.");
                const choice = text(d, "reference");
                const source = sources.find(s => linkKey(s.link) === choice);
                if (choice && !source) throw new Error("Refresh and select a current reference.");
                const posted = await api<S<"DiscussionView">>(
                  base + "/discussion",
                  "POST",
                  {
                    expectedSequence: data.nextSequence,
                    baseVersion: project.activeVersion,
                    issueId,
                    message,
                    link: source?.link,
                  },
                );
                setMessage("");setOrigin(undefined);
                await refresh();
                if (
                  autoAnalyze &&
                  sharing &&
                  data.providerConfigured &&
                  !pending
                ) {
                  await action(async () => {
                    await requestAnalysis(posted.sequence);
                  });
                }
              }}
            >
              <label className="field">
                Attach a record or request (optional)
                <select name="reference">
                  <option value="">No additional reference</option>
                  {sources.map(({label, link}) => <option key={linkKey(link)} value={linkKey(link)}>
                    {label} {"targetId" in link && link.targetId.slice(0,10)}
                  </option>)}
                </select>
              </label>
              <small>Posting asks the team. Signed terms stay in force.</small>
              {draftChanged && <div className="notice" role="alert">The analysis changed. Your text is still here. Check the current conversation before posting.
                <button type="button" onClick={()=>setOrigin(undefined)}>Keep as my manual draft</button>
                <button type="button" onClick={()=>{setOrigin(undefined);setMessage("");}}>Clear draft</button>
              </div>}
              <label className="field">
                Your message · {selected.title}
                <textarea
                  name="message"
                  required
                  maxLength={8000}
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                />
              </label>
            </Form>

      </div>}
      <div className="intelligence-workspace">
      <Panel id="discussion-log" title="Project discussion" className="intelligence-discussion">
        <div className="notice">{data.providerConfigured?"Optional analysis · review every source":"AI unavailable · manual discussion stays open. Saved advice may still be reviewed."}</div>
        <p>
          Requests, evidence and suggestions stay separate from signed
          commitments. Silence never counts as approval.
        </p>
        <a href={eventLink(project.id,"")}>Find older issues and records in Activity</a>
        <Detail title={"Discussion history (" + (data.events.length+earlier.length) + " loaded)"}>
          <p>Loaded messages, oldest first. Requests and reviews do not close the project, change escrow or cast votes.</p>
          <ol className="discussion-records">{[...earlier,...data.events].map(eventRow)}</ol>
        </Detail>
        {!exhausted && data.events.length>0 && <button disabled={reading} onClick={async()=>{
          const seq=(earlier[0]||data.events[0]).sequence;
          const request=generation.current;
          setReading(true);
          try {
            const older=await api<S<"IntelligenceView">>(base+"?before="+seq+(issueId?"&issueId="+issueId:""));
            if(request===generation.current){
              setEarlier(v=>[...older.events,...v]);setExhausted(older.events.length<100);
            }
          }catch(e){setError(e);}finally{setReading(false);}
        }}>Load earlier messages</button>}
        {selected && (
          <>
            <ol
              className="discussion-records"
              aria-label="Authenticated project discussion"
            >
              {[...earlier,...data.events]
                .filter((e) => e.issueId === issueId)
                .map(eventRow)}
            </ol>
            <Detail title="Review the context shared with the model">
              <p>
                Only authorized agreement prose, task metadata, discussion,
                governance and evidence metadata are included. Private evidence
                bytes, credentials and signatures are withheld. The configured
                provider receives this text only after your explicit request.
              </p>
              <button
                onClick={() =>
                  void action(async () =>
                    setContext({key: contextKey, snapshot: await api(base + "/context?issueId=" + issueId)}),
                  )
                }
              >
                Load exact context
              </button>
              {context?.key === contextKey && <Json value={context.snapshot} />}
            </Detail>
            <label className="choice-row">
              <input
                type="checkbox"
                checked={sharing}
                onChange={(e) => {setSharing(e.target.checked); if (!e.target.checked) setAutoAnalyze(false);}}
              />
              I authorize sharing this project text with the configured model
              for advisory analysis.
            </label>
            <label className="choice-row">
              <input
                type="checkbox"
                checked={autoAnalyze}
                disabled={!sharing || !data.providerConfigured}
                onChange={(e) => setAutoAnalyze(e.target.checked)}
              />
              Request bounded analysis after my new messages. The mediator
              chooses whether to intervene; owner-configured request limits
              apply.
            </label>
            <button
              className="primary"
              disabled={
                !data.providerConfigured ||
                !sharing ||
                !!pending ||
                data.nextSequence === 0
              }
              onClick={() =>
                void action(async () => {
                  const next = await requestAnalysis(data.nextSequence);
                  setNotice(
                    `Analysis ${next.status.toLowerCase()}. No proposal, vote or transaction was submitted.`,
                  );
                })
              }
            >
              {pending ? "Analysis in progress…" : "Analyze scope and impacts"}
            </button>
          </>
        )}
        {!data.providerConfigured && (
          <p role="status">
            Model provider unavailable. Discussion remains available; analysis
            requires owner configuration.
          </p>
        )}
      </Panel>
      {job && (
        <Panel
          title="AI agreement intelligence"
          id="ai-review" className="intelligence-analysis"
        >
          <p className="kicker">
            Saved AI advisory · {job.status} · base version{" "}
            {job.baseVersion}
          </p>
          <Detail title="Analysis provenance"><p>Model {job.model || "unconfigured"} · prompt {job.promptVersion}</p></Detail>
          {stale && (
            <p role="alert" className="error">
              {freshness?.state === "UNAVAILABLE"
                ? "Current project and chain state cannot be verified. Actions remain disabled."
                : !freshness ? "Checking current project and chain state before enabling actions."
                : data.providerConfigured ? "Project context changed. Refresh and request a new analysis before acting."
                : "Project context changed. This saved analysis is out of date. Continue in discussion while the provider is offline."}
            </p>
          )}
          {job.errorCode && (
            <>
              <p role="alert">
                {job.errorCode === "CONTEXT_LIMIT"
                  ? "Analysis stopped before the next model request exceeded its input or output budget."
                  : job.errorCode === "INVENTED_GOVERNANCE_AUTHORITY"
                    ? "A recommendation claimed authority the project does not grant."
                    : job.errorCode === "MODEL_ASSERTED_PARTICIPANT_CONSENT"
                      ? "A recommendation claimed participant consent without verified decisions."
                      : job.trace.lastHttpStatus === 413
                        ? "The model provider rejected the request size or token budget."
                        : "The analysis could not be verified."}{" "}
                No complete recommendation was accepted. Review the shared context and remaining
                authorized request allowance before requesting another analysis.
              </p>
              <Detail title="Technical failure details">
                <p>{job.errorCode}{job.trace.lastHttpStatus ? ` · HTTP ${job.trace.lastHttpStatus}` : ""}</p>
              </Detail>
            </>
          )}
          {!result && job.stageResults?.analysis && (
            <Detail title="Recorded preliminary stages">
              <p>
                This analysis is incomplete. These observations cannot be used for
                preferences, proposal submission, agreement approval or payment.
                A new analysis requires a new explicit request and allowance.
              </p>
              <p>
                Extraction recorded · {job.stageResults.analysis.requirements.length}{" "}
                candidate requirements. Grounding{" "}
                {job.stageResults.grounding ? "recorded" : "not completed"};
                mediation timing {job.stageResults.when ? "recorded" : "not completed"};
                composition {job.stageResults.mediation ? "recorded" : "not completed"}.
              </p>
              {job.stageResults.analysis.requirements.map((requirement) => (
                <section className="review-term" key={requirement.id}>
                  <strong>{requirement.id} · Preliminary candidate</strong>
                  <p>{requirement.statement}</p>
                  <p>Human review required; no accepted obligation.</p>
                </section>
              ))}
            </Detail>
          )}
          {result && (
            <>
              <h3>{result.analysis.scope.label.replaceAll("_", " ")}</h3>
              <p>{result.analysis.scope.explanation}</p>
              {result.analysis.scope.agreementCitations.map((c, i) => (
                <blockquote key={i}>
                  <p>{c.quote}</p>
                  <CapturedSource key={job.id+c.sourceId} project={project.id} analysis={job.id} id={c.sourceId}/>
                  <cite>
                    {sourceLabel(c.sourceId)} · characters {c.start}–{c.end}
                  </cite>
                </blockquote>
              ))}
              <h3>Candidate requirements</h3><p>Compare each suggestion with the quoted source before recording your review.</p>
              {result.analysis.requirements.map((r,i) => (
                <section tabIndex={-1} id={"candidate-"+i} className="review-term" key={job.id + r.id}>
                  <strong>
                    {r.id} · {r.classification.replaceAll("_", " ")}
                  </strong>
                  <p>{r.statement}</p>
                  <p className="kicker">
                    Grounding:{" "}
                    {result.grounding.assessments.find(
                      (g) => g.requirementId === r.id,
                    )?.status || "Insufficient"}{" "}
                    · Human review required
                  </p>
                  {r.citations.map((c, i) => (
                    <Detail
                      title={`Source ${i + 1}: ${sourceLabel(c.sourceId)}`}
                      key={i}
                    >
                      <blockquote>{c.quote}</blockquote>
                      <code>{c.sourceId}</code>
                      <CapturedSource key={job.id+c.sourceId} project={project.id} analysis={job.id} id={c.sourceId}/>
                      {(() => {
                        const [type,id]=c.sourceId.split(":");
                        if(!id)return null;
                        const prefix=type==="event"?"discussion":type;
                        if(!["discussion","agreement","evidence","proposal"].includes(prefix))return null;
                        return <p><a href={eventLink(project.id,prefix+"/"+id)}>Open cited record</a></p>;
                      })()}
                      <p>
                        Exact characters {c.start}–{c.end}; agreement version{" "}
                        {job.baseVersion}.
                      </p>
                    </Detail>
                  ))}
                  {job.baseVersion === project.activeVersion && (
                    <Detail title="Record a human review">
                      <p>Review this wording only. Your statement stays in discussion and does not authorize a vote, agreement or payment.</p>
                      <Form title={"Review " + r.id} submit="Record review"
                        disabled={project.status === "ARCHIVED"}
                        onSubmit={async d => {
                          await api(base + "/discussion", "POST", {
                            issueId, expectedSequence: data.nextSequence, baseVersion: project.activeVersion,
                            message: text(d, "reason"),
                            link: {kind: "REQUIREMENT", targetId: job.id, requirementId: r.id,
                              decision: text(d, "decision")},
                          });
                          await refresh();
                        }}>
                        <label className="field">Decision
                          <select required name="decision" defaultValue="">
                            <option value="">Choose a response</option>
                            <option value="CORRECT">Suggest corrected wording</option>
                            <option value="REJECT">Reject suggestion</option>
                            <option value="APPROVE">Approve wording only</option>
                          </select>
                        </label>
                        <label className="field">Correction or reason
                          <textarea required maxLength={8000} name="reason" />
                        </label>
                      </Form>
                    </Detail>
                  )}
                  {r.uncertainties.map((q) => (
                    <p key={q}>Uncertainty: {q}</p>
                  ))}
                </section>
              ))}
              <h3>Dependencies & conflicts</h3>
              {result.analysis.relations.length ? (
                result.analysis.relations.map((r, i) => (
                  <p key={i}>
                    {sourceLabel(r.source)} → {sourceLabel(r.target)} · {r.kind}
                    : {r.explanation} <small>AI candidate relationship</small>
                  </p>
                ))
              ) : (
                <p>
                  No candidate relationships reported. This is not proof of
                  completeness.
                </p>
              )}
              <h3>Impact paths</h3>
              {result.impacts.map((i) => (
                <p key={i.sourceId}>
                  <strong>{i.level.toLowerCase()}: </strong>
                  {sourceLabel(i.sourceId)}
                  <br />
                  <small>
                    {i.path
                      .map(
                        (e) =>
                          `${sourceLabel(e.source)} → ${e.kind.replaceAll("_", " ").toLowerCase()} → ${sourceLabel(e.target)} (${e.provenance === "MODEL_CANDIDATE" ? "AI candidate link" : "stored project link"})`,
                      )
                      .join(" / ")}
                  </small>
                </p>
              ))}
              <p>
                Cost, schedule and workload estimates: unknown. No funded terms
                or contributor allocations were changed.
              </p>
              {result.analysis.questions.map((q) => (
                <p key={q}>Clarify: {q}</p>
              ))}
              <p>
                Evidence provenance is separate from semantic alignment,
                functional verification and client acceptance. Private snapshots
                were withheld from this analysis.
              </p>
            </>
          )}
          <Detail title="Technical analysis record">
            <Json value={job} />
          </Detail>
        </Panel>
      )}
      <Panel id="obligations" title="Requirement & evidence matrix">
        <button type="button" onClick={() => setMatrixRevision(value => value+1)}>Refresh criteria and evidence</button>
        <p>
          Source, integrity, semantic relevance, functional verification and human
          acceptance are separate. This read-only review makes no model request
          and shares no private snapshot bytes.
        </p>
        <Feedback error={matrixError} />
        {!evidenceMatrix && !matrixError && <p>Loading signed criteria and evidence…</p>}
        {evidenceMatrix?.rows.length === 0 && <p>No active signed milestone criteria yet.</p>}
        {evidenceMatrix?.rows.map((row) => (
          <section className="review-term" key={row.obligationId}>
            <h3>Signed criterion · agreement v{row.agreementVersion}</h3>
            <p>{row.acceptanceCriterion}</p>
            {row.evidence.length === 0 && <p>Missing evidence: no record in this milestone scope.</p>}
            {row.evidence.map((record,index) => (
              <div className="review-term" key={record.id}>
                <h4>Evidence {index+1} · {record.sourceAuthentication.replaceAll("_", " ")}</h4>
                <p>Integrity: {record.integrity.replaceAll("_", " ").toLowerCase()}.</p>
                <Detail title={`Evidence ${index+1} exact identity and revision`}>
                  <p className="hash">Record {record.id}</p>
                  <p className="hash">Content {record.contentHash}</p>
                  <p>Source revision {record.sourceRevision}</p>
                </Detail>
              </div>
            ))}
            <p>Semantic reviews and claimed functional reports appear below. Human acceptance stays in the separate settlement record.</p>
            <p>Uncertainty remains. Source verification, a merged PR or a hash is not proof of quality.</p>
          </section>
        ))}
        <button type="button" onClick={onEvidenceReview}>Review source evidence and proofs</button>
      </Panel>
      <AlignmentReview key={project.id} projectId={project.id} matrix={evidenceMatrix}
        providerConfigured={data?.providerConfigured ?? false} userId={userId} />
      {job && result && (
        <Panel title="Proactive mediator" className="intelligence-mediator">
          <p className="kicker">
            AI-generated advisory / {result.when.decision.replaceAll("_", " ")}
          </p>
          <p>{result.when.explanation}</p>
          {result.mediation && (
            <>
              <p>{result.mediation.message}</p>
              {result.mediation.questions.map((q) => (
                <p key={q}>{q}</p>
              ))}
              {result.mediation.options.map((option) => {
                const decisions = (selected?.preferences || []).filter(
                  (p) => p.analysisId === job.id && p.optionId === option.id,
                );
                const unresolved = project.parties.filter(
                  (p) =>
                    !decisions.some(
                      (d) =>
                        d.participantId === p.userId &&
                        ["APPROVE", "DISAGREE"].includes(String(d.decision)),
                    ),
                );
                return (
                  <section key={option.id} className="review-term">
                    <h3>{option.title}</h3>
                    <p>{option.description}</p>
                    <p>
                      {unresolved.length} explicit decisions unresolved.
                      Preferences and approvals here are advisory.
                    </p>
                    {decisions.map((d) => (
                      <p key={String(d.participantId)}>
                        {personLabel(d.participantId)} · {d.decision}{" "}
                        {String(d.note || "")}
                      </p>
                    ))}
                    <Form
                      title={`Your response to ${option.title}`}
                      submit="Record my decision"
                      disabled={!!stale}
                      onSubmit={async (d) => {
                        await api(
                          `/intelligence/analyses/${job.id}/preferences`,
                          "POST",
                          {
                            analysisId: job.id,
                            optionId: option.id,
                            decision: text(d, "decision"),
                            note: text(d, "note"),
                          },
                        );
                        await refresh();
                      }}
                    >
                      <Field label="Decision" name="decision">
                        <option value="PREFER">Prefer · not approval</option>
                        <option value="APPROVE">
                          Explicit approval of this option
                        </option>
                        <option value="DISAGREE">Disagree</option>
                        <option value="WITHDRAW">Withdraw my decision</option>
                      </Field>
                      <Field label="Note" name="note" required={false} />
                    </Form>
                  </section>
                );
              })}
              <Detail title="Recorded preference history">
                <p>New observations are append-only. Earlier latest decisions are shown separately; missing history is not reconstructed.</p>
                <button type="button" onClick={() => void action(async () => {
                  const rows=await api<Record<string,unknown>[]>(`/intelligence/analyses/${job.id}/preference-history`);
                  setPreferenceHistory({analysisId:job.id,rows});
                })}>Read preference observations</button>
                {preferenceHistory?.analysisId === job.id && (preferenceHistory.rows.length ? preferenceHistory.rows.map(row =>
                  <article className="review-term" key={String(row.id)}>
                    <p>{String(row.decision)} · option {String(row.optionId)} · agreement v{String(row.agreementVersion)}</p>
                    <p>Participant {String(row.participantId)} · observed {new Date(String(row.observedAt)).toLocaleString()}</p>
                    <p>{String(row.note)}</p>
                  </article>) : <p>No append-only preference observations recorded.</p>)}
              </Detail>
              {canPropose && (
                <>
                  <button
                    disabled={!!stale || !financialStateReady}
                    onClick={() => setReviewId(reviewId ? "" : job.id)}
                  >
                    Review an agreement-change proposal
                  </button>
                  {!financialStateReady && (
                    <p role="status">
                      Read the confirmed agreement and funding state before
                      reviewing prospective changes.
                    </p>
                  )}
                  <button
                    disabled={!!stale}
                    onClick={() =>
                      void action(async () => {
                        await api(
                          `/intelligence/analyses/${job.id}/reviews`,
                          "POST",
                          {
                            expectedContextHash: job.contextHash,
                            decision: "REJECT",
                            reviewed: true,
                          },
                        );
                        setNotice(
                          "Draft rejected. Signed agreements and funds remain unchanged.",
                        );
                      })
                    }
                  >
                    Reject draft
                  </button>
                </>
              )}
            </>
          )}
          {reviewId === job.id && !stale && financialStateReady && (
            <>
              <div className="diff">
                <section>
                  <h3>Signed scope</h3>
                  <p>{active?.manifest.scope || "No active signed scope"}</p>
                  <p>{active?.manifest.acceptanceCriteria}</p>
                </section>
                <section>
                  <h3>AI draft for review</h3>
                  <p>
                    {result.mediation?.proposal?.changes.scope ||
                      "No shared-scope rewrite proposed"}
                  </p>
                  <p>{result.mediation?.proposal?.rationale}</p>
                  <p>
                    Budget and allocations require reviewed milestone drafts.
                    Existing funded commitments stay fixed.
                  </p>
                </section>
              </div>
              <ScopeWizard
                key={job.id}
                project={project}
                active={active?.manifest}
                drafts={drafts}
                settlement={settlement}
                initial={result.mediation?.proposal || undefined}
                save={async (proposal) => {
                  const saved = await api<S<"ProposalView">>(
                    `/intelligence/analyses/${job.id}/reviews`,
                    "POST",
                    {
                      expectedContextHash: job.contextHash,
                      decision: "SUBMIT",
                      reviewed: true,
                      proposal,
                    },
                  );
                  setReviewId("");
                  setNotice(
                    `Advisory proposal ${saved.id} created. Continue in Agreement center; no signatures or payments were authorized.`,
                  );
                  onProposalSubmitted();
                  await refresh();
                }}
              />
            </>
          )}
        </Panel>
      )}
      <Feedback error={error} />
      {notice && <p role="status">{notice}</p>}
      <Panel
        title="Verified settlement review"
        className="intelligence-settlement"
      >
        <p>
          Read-only claim eligibility uses confirmed contract state. AI cannot
          sign, submit or release funds.
        </p>
        <button
          onClick={() =>
            void action(async () =>
              setClaims(
                await api<S<"ClaimRecommendations">>(
                  base + "/claim-recommendations",
                ),
              ),
            )
          }
        >
          Check confirmed claim eligibility
        </button>
        {claims && (
          <>
            <p>
              Chain {claims.chainId} · confirmed block {claims.confirmedBlock}
            </p>
            <p className="hash">Canonical block {claims.blockHash}</p>
            <p className="hash">Verified escrow {claims.escrow}</p>
            <p className="hash">Token {claims.token}</p>
            {claims.items.length ? (
              claims.items.map((c) => (
                <p key={c.milestoneId + c.payee}>
                  {sourceLabel("milestone:" + c.milestoneId)} · funded agreement v{c.agreementVersion} · fixed payee{" "}
                  {c.payee} · {units(c.payeeUnits)} {currency} award /{" "}
                  {units(c.refundUnits)} {currency} refund. {c.state === "ACCEPTED"
                    ? `Accepted challenge window elapsed at ${new Date(Number(c.relevantDeadline) * 1000).toLocaleString()}.`
                    : "Resolved award is final; no remaining challenge deadline."}{" "}
                  Review in Escrow ledger before authorizing with your wallet.
                </p>
              ))
            ) : (
              <p>No eligible unpaid claims at this confirmed block.</p>
            )}
          </>
        )}
        <ExecutionReview projectId={project.id} claims={claims} currency={currency} />
      </Panel>
    </div>
    </>
  );
}
