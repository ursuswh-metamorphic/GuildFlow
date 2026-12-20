"use client";
import { Exact } from "./exact";
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { api, APIError, setCSRF, units, type Schema } from "../lib/api";
import {
  account,
  agreementSigningPayload,
  walletRequest,
  sendTransaction,
  verifyAgreement,
  verifyEvidenceIntegrity,
} from "../lib/wallet";
import { Detail, Dialog, Feedback, Field, Form, Json, Panel, text } from "./ui";
import { Dispatch, Allocation, DisputeWindow, Recent, Status, type Destination } from "./dispatch";
import { Mark } from "./art";
import { PrintDemo, Plates } from "./plates";
import { VersionComparison } from "./version-comparison";
import { MilestoneManager } from "./milestone-manager";
import { AgreementBuilder } from "./agreement-builder";
import { ScopeWizard } from "./scope-wizard";
import { ProposalReview } from "./proposal-review";
import { PartyManager } from "./party-manager";
import { CaseNarratives } from "./case-narratives";
import { Activity, History } from "./activity";
import { IntelligenceWorkspace } from "./intelligence-workspace";
import { CaseFields, CaseRecord } from "./case-fields";
import { SignatureProgress } from "./terms-impact";
import { tokenUnits } from "../lib/authoring";
import { tokenLabel } from "../lib/token-display";
type S<
  K extends keyof import("../../../packages/shared/api").components["schemas"],
> = Schema<K>;
type Page<T> = { items: T[]; nextCursor?: string | null };
type Section =
  | "activity" | "inbox"
  | "workspace"
  | "project"
  | "agreement"
  | "evidence"
  | "escrow"
  | "client"
  | "dispute"
  | "intelligence"
  | "settings";
const sectionPaths: Record<Section,string> = {
  workspace:"M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  project:"M2 6h8l2 3h10v11H2z M3 6V4h7l2 2h8v3",
  agreement:"M5 2h10l4 4v16H5z M14 2v5h5 M8 11h8 M8 15h5",
  intelligence:"M3 4h18v13H9l-6 4z M7 9h10 M7 13h6",
  evidence:"M10 5h10v16H4V5h4 M8 3h8v5H8z M8 14l3 3 5-6",
  escrow:"M3 6l14-4v4 M3 6h18v14H3z M21 11h-6v4h6",
  dispute:"M12 3v17 M6 21h12 M2 6h20 M6 6l-4 9h8z M18 6l-4 9h8z",
  client:"M21 11v9H3V3h12 M8 11l4 4L22 4",
  activity:"M1 12h6l3-8 4 16 3-8h6",
  inbox:"M3 13l3-9h12l3 9v7H3z M3 13h5l2 3h4l2-3h5",
  settings:"M2 7h5m4 0h11 M2 17h11m4 0h5 M7 4h4v6H7z M13 14h4v6h-4z"
};
const guidance: Partial<Record<Section,string>> = {
  agreement:"Compare the active version with proposed changes. Votes are advisory. Each party signs the exact terms.",
  project:"Assign the work and track delivery. Completing a task does not release funds.",
  evidence:"Source verification checks provenance. Inspect inclusion and acceptance separately.",
  escrow:"Follow each share under its funding version. A wallet request is not a confirmed settlement.",
  client:"Match the submission to its funded criteria before reviewing acceptance.",
  dispute:"Compare each party’s statement with the submitted records. Only the disputed share is at issue.",
  intelligence:"Trace suggestions back to the conversation. A human review records feedback without amending signed terms.",
  settings:"Bind a wallet, join or create a guild, then open the guild to start a project.",
  activity:"Follow an update back to its original record.",
  inbox:"Your private updates across projects. Marking a message read does not approve it."
};
const labels: Record<Section, string> = {
  activity: "Activity", inbox: "Notifications",
  workspace: "Overview",
  project: "Project & milestones",
  agreement: "Agreement center",
  evidence: "Evidence center",
  escrow: "Escrow ledger",
  client: "Client acceptance",
  dispute: "Resolution file",
  intelligence: "Agreement intelligence",
  settings: "Settings & integrations",
};
type Resources = {
  milestones: Page<S<"MilestoneView">>;
  tasks: Page<S<"TaskView">>;
  agreements: Page<S<"AgreementView">>;
  proposals: Page<S<"ProposalView">>;
  evidence: S<"EvidencePage">;
  settlement: S<"SettlementView">;
  disputes: S<"DisputePage">;
  integrations: Page<S<"GithubConnectionView">>;
  sync: S<"SyncView">;
};
type Transaction = {
  tx: S<"WalletTransaction">;
  intent?: S<"IntentView">;
  agreementId?: string;
  hash?: string;
  status?: string;
  replacementOf?: string;
};
function ProjectName({name, picker}:{
  name:string; picker:React.RefObject<HTMLSelectElement | null>
}) {
  const [shortened,setShortened]=useState(false);
  useEffect(()=>{
    const select=picker.current;
    const ctx=document.createElement("canvas").getContext("2d");
    if(!select || !ctx)return;
    function measure(){
      if(!select || !ctx)return;
      const style=getComputedStyle(select);
      ctx.font=style.fontWeight+" "+style.fontSize+" "+style.fontFamily;
      const available=select.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight)-20;
      setShortened(ctx.measureText(name).width>available);
    }
    const observer=new ResizeObserver(measure);
    observer.observe(select);
    document.fonts.addEventListener("loadingdone",measure);
    return ()=>{
      observer.disconnect();
      document.fonts.removeEventListener("loadingdone",measure);
    };
  },[name,picker]);
  return shortened?<details className="project-name"><summary>Full project name</summary>{name}</details>:null;
}

export default function Workspace() {
  const picker=useRef<HTMLSelectElement>(null);
  const [identity, setIdentity] = useState<S<"IdentityView"> | null>(null),
    [authLoading, setAuthLoading] = useState(true);
  const [section, setSection] = useState<Section>("workspace"),
    [menu, setMenu] = useState(false);
  const [recordKey,setRecordKey]=useState("");
  const [thread,setThread]=useState("");
  useEffect(()=>{
    if(!identity)return;
    function route(){
      const match=/^#activity\/([a-f0-9-]{36})\/([a-z0-9/-]*)$/.exec(location.hash);
      if(!match)return;
      setTransaction(null);setModal(null);setReviewed({});setMenu(false);
      setProjectId(match[1]);setRecordKey(match[2]);setSection("activity");
      document.getElementById("main")?.focus({preventScroll:true});
    window.scrollTo(0,0);
    }
    route();
    window.addEventListener("hashchange",route);
    return ()=>window.removeEventListener("hashchange",route);
  },[identity]);
  const [guilds, setGuilds] = useState<Page<S<"GuildView">>>({ items: [] }),
    [projects, setProjects] = useState<Page<S<"ProjectView">>>({ items: [] });
  const [projectId, setProjectId] = useState(""),
    [project, setProject] = useState<S<"ProjectView"> | null>(null);
  const [resources, setResources] = useState<Partial<Resources>>({}),
    [errors, setErrors] = useState<Record<string, unknown>>({});
  const currency = tokenLabel(project);
  const [version, setVersion] = useState(0),
    [loading, setLoading] = useState(false),
    [error, setError] = useState<unknown>(),
    [message, setMessage] = useState("");
  const [modal, setModal] = useState<{
      title: string;
      content: ReactNode;
    } | null>(null),
    [transaction, setTransaction] = useState<Transaction | null>(null);
  const [wallet, setWallet] = useState(""),
    [busy, setBusy] = useState(false),
    [filter, setFilter] = useState("ALL"),
    [reviewed, setReviewed] = useState<Record<string, boolean>>({});
  const refresh = () => setVersion((v) => v + 1);
  const me = useCallback(async () => {
    try {
      const user = await api<S<"IdentityView">>("/me");
      setCSRF(user.csrfToken);
      setIdentity(user);
    } catch (e) {
      if (!(e instanceof APIError && e.status === 401)) setError(e);
    } finally {
      setAuthLoading(false);
    }
  }, []);
  useEffect(() => {
    void me();
    const expire = () => {
      setIdentity(null);
      setProject(null);
      setResources({});
      setTransaction(null);
      setModal(null);
      setWallet("");
    };
    window.addEventListener("session-expired", expire);
    return () => window.removeEventListener("session-expired", expire);
  }, [me]);
  useEffect(() => {
    if (!identity) return;
    let active = true;
    setLoading(true);
    setError(undefined);
    Promise.all([
      api<Page<S<"GuildView">>>("/guilds"),
      api<Page<S<"ProjectView">>>("/projects"),
    ])
      .then(([g, p]) => {
        if (active) {
          setGuilds(g);
          setProjects(p);
        }
      })
      .catch((e) => {
        if (active) setError(e);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [identity, version]);
  useEffect(() => {
    setResources({});
    setErrors({});
    setProject(null);
    if (!identity || !projectId) return;
    let active = true;
    api<S<"ProjectView">>("/projects/" + projectId)
      .then((p) => {
        if (active) setProject(p);
      })
      .catch((e) => {
        if (active) setErrors((v) => ({ ...v, project: e }));
      });
    const names: Record<keyof Resources, string> = {
      milestones: "milestones",
      tasks: "tasks",
      agreements: "agreements",
      proposals: "proposals",
      evidence: "evidence",
      settlement: "settlement",
      disputes: "disputes",
      integrations: "integrations/github",
      sync: "sync",
    };
    Object.entries(names).forEach(([key, path]) => {
      api<unknown>("/projects/" + projectId + "/" + path)
        .then((value) => {
          if (active) setResources((v) => ({ ...v, [key]: value }));
        })
        .catch((e) => {
          if (active) setErrors((v) => ({ ...v, [key]: e }));
        });
    });
    return () => {
      active = false;
    };
  }, [identity, projectId, version]);
  async function run(job: () => Promise<unknown>) {
    setBusy(true);
    setError(undefined);
    setMessage("");
    try {
      await job();
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }
  async function mutate<T>(
    path: string,
    body: unknown,
    method = "POST",
    key?: string,
  ) {
    const data = await api<T>(path, method, body, key);
    refresh();
    return data;
  }
  const path = (suffix: string) => "/projects/" + projectId + "/" + suffix;
  const party = project?.parties.find((p) => p.userId === identity?.user.id);
  const lead = project?.leadUserId === identity?.user.id;
  const contributor = party?.role === "CONTRIBUTOR";
  const resolver = party?.role === "RESOLVER";
  const client = party?.role === "CLIENT";
  const owns = (address: string) =>
    identity?.wallets.some(
      (w) => w.address === address && w.chainId === project?.chainId,
    );
  function navigate(s: Section) {
    if(location.hash.startsWith("#activity/") || ["#review-data","#discussion-log","#ai-review","#obligations","#signin"].includes(location.hash))history.replaceState(null,"",location.pathname+location.search);
    setRecordKey("");setThread("");
    setSection(s);
    setMenu(false);
    setError(undefined);
    document.getElementById("main")?.focus({preventScroll:true});
    window.scrollTo(0,0);
  }
  function records<K extends keyof Resources>(
    key: K,
    render: (value: Resources[K]) => ReactNode,
  ) {
    if (errors[key])
      return (
        <>
          <Feedback error={errors[key]} />
          <button onClick={refresh}>Retry read</button>
        </>
      );
    const data = resources[key];
    if (!data) return <p role="status">Reading {key}…</p>;
    return render(data as Resources[K]);
  }
  async function more<T>(
    url: string,
    current: Page<T>,
    save: (p: Page<T>) => void,
  ) {
    const next = await api<Page<T>>(
      url +
        (url.includes("?") ? "&" : "?") +
        "cursor=" +
        encodeURIComponent(current.nextCursor!),
    );
    save({
      items: [...current.items, ...next.items],
      nextCursor: next.nextCursor,
    });
  }
  function paged<K extends keyof Resources>(key: K, items: Page<unknown>) {
    return items.nextCursor ? (
      <button disabled={busy}
        onClick={() =>
          void run(() =>
            more(path(key), items, (p) =>
              setResources((v) => ({ ...v, [key]: p })),
            ),
          )
        }
      >
        Load more {key}
      </button>
    ) : null;
  }
  function reviewDeadline(m:S<"MilestoneSnapshot">,t:S<"TrancheView">){
    if(t.state!=="SUBMITTED" || !/^0x[0-9a-f]{64}$/i.test(t.submissionRoot) ||
      BigInt(t.submissionRoot)===0n || !(Number(t.submittedAt)>0 && Number(m.reviewSeconds)>0)) return null;
    const end=new Date((Number(t.submittedAt)+Number(m.reviewSeconds))*1000);
    return Number.isFinite(end.valueOf())?end.toISOString():null;
  }
  async function prepare(input: S<"IntentCreate">) {
    if(input.action==="ACCEPT"){
      const m=resources.settlement?.milestones.find(row=>row.milestoneId===input.milestoneId);
      const t=m?.tranches.find(row=>row.payee.toLowerCase()===input.payee?.toLowerCase());
      if(!m || !t || !reviewDeadline(m,t)) throw Error("Refresh the submission root and deadline before acceptance.");
    }
    const intent = await api<S<"IntentView">>(
      path("tx-intents"),
      "POST",
      input,
      crypto.randomUUID(),
    );
    setTransaction({ tx: intent.transaction, intent });
    setError(undefined);
  }
  async function confirmTx(t: Transaction) {
    if (!t.hash) return;
    if (t.intent) {
      const v = await api<S<"IntentView">>(
        "/tx-intents/" +
          t.intent.id +
          (t.replacementOf ? "/replacement" : "/broadcast"),
        "POST",
        { txHash: t.hash },
      );
      setTransaction({
        ...t,
        intent: v,
        hash: v.txHash || t.hash,
        status: v.status,
        replacementOf: undefined,
      });
      if (v.status === "CONFIRMED") setVersion((v) => v + 1);
    } else {
      const v = await api<S<"ConfirmationView">>(
        "/agreements/" + t.agreementId + "/confirm",
        "POST",
        { txHash: t.hash },
      );
      setTransaction({ ...t, status: v.status });
      if (v.status === "confirmed") refresh();
    }
  }
  function inspect(title: string, content: ReactNode) {
    setModal({ title, content });
  }
  async function bindWallet(d: FormData) {
    const chainId = Number(text(d, "chainId"));
    const addr = await account(chainId);
    setWallet(addr);
    const challenge = await api<S<"WalletChallengeView">>(
      "/wallets/challenge",
      "POST",
      { chainId, address: addr },
    );
    inspect(
      "Bind this wallet",
      <>
        <p>
          Signing links this wallet to {identity?.user.email}. Review the exact
          domain, chain and nonce.
        </p>
        <pre>{challenge.message}</pre>
        <button
          className="primary"
          onClick={() =>
            void run(async () => {
              if ((await account(chainId)) !== addr)
                throw Error(
                  "Wallet account changed. Request a fresh challenge.",
                );
              const bytes = new TextEncoder().encode(challenge.message);
              const encoded =
                "0x" +
                Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join(
                  "",
                );
              const signature = await walletRequest({
                method: "personal_sign",
                params: [encoded, addr],
              });
              await api("/wallets/verify", "POST", {
                challengeId: challenge.id,
                message: challenge.message,
                signature,
              });
              await me();
              setModal(null);
              setMessage("Wallet binding verified.");
            })
          }
        >
          Sign binding challenge
        </button>
      </>,
    );
  }
  function roles() {
    return project ? (
      <div className="role-line">
        <span>Active version · {project.activeVersion==="0"?"None":"v"+project.activeVersion}</span>
        <span>
          {lead ? "Lead · " : ""}
          {party?.role.toLowerCase() || "Project participant"} <span className="wide-meta"> · Chain {project.chainId}</span>
        </span>
      </div>
    ) : null;
  }
  const nav: Section[] =
    projectId && !project
      ? ["workspace", "settings"]
      : resolver
        ? [
            "workspace",
            "agreement",
            "intelligence",
            "evidence",
            "dispute","activity","inbox",
            "settings",
          ]
        : [
            "workspace",
            "project",
            "agreement",
            "intelligence",
            "evidence",
            "escrow",
            ...(client ? ["client" as const] : []),
            "dispute",
            "activity","inbox","settings",
          ];
  const journey: Section[] = resolver
    ? ["workspace","agreement","intelligence","evidence","dispute"]
    : ["workspace","project","agreement","intelligence","evidence","escrow",...(client?["client" as const]:[]),"dispute"];
  const short:Partial<Record<Section,string>>={
    workspace:"Overview",project:"Work",intelligence:"Discuss",agreement:"Terms",
    evidence:"Evidence",client:"Review",escrow:"Funds",dispute:"Cases"
  };
  function landing() {
    return (
      <>
        <div className="public-mast">
          <a className="brand" href="/">
            <Mark/>GuildFlow
          </a>
          <span>Testnet · No real money</span>
          <a className="jump" href="#signin">
            Enter workspace →
          </a>
        </div>
        <main id="main" tabIndex={-1}>
          <section className="landing">
            <div className="print-lead"><div className="kicker"><span>Testnet · No real money</span></div>
            <h1>From signed <br/>scope to <br/><em>paid work.</em></h1>
            <p>A new request arrives mid-project. Trace it to the conversation, agree on what changes and protect each contributor’s share.</p>
            <a className="primary" href="#signin">Sign in with email ↗</a>
            </div>
            <PrintDemo />
          </section>
          <section className="role-guide" aria-label="Find your role">
            <h2>What are you here to do?</h2>
            <p>Your invitation determines your role. Explore the work each person can do.</p>
            {[
              ["Start a team","Bind a test wallet, choose or create a guild and create a project. Invite the client, contributors and resolver."],
              ["Hire a team","Join as the client. Agree on milestone prices, fund the signed work and review each delivery."],
              ["Deliver work","Check your share and deadline, raise scope questions and attach work to the agreed criteria."],
              ["Resolve a dispute","As the named resolver, compare funded terms, accounts and evidence before deciding a disputed share."]
            ].map(([role,hint])=><Detail key={role} title={role}><p>{hint}</p><a href="#signin">Continue with email →</a></Detail>)}
          </section>
          <details className="example-flow"><summary>Example · What if the client asks for another export?</summary>
            <div className="steps">
              <section><h3>Client request</h3><p>“Add a CSV export too.” The agreement covers PDF.</p></section>
              <section><h3>Advisory question</h3><p>Which fields are public? Confirm the deadline and price before proposing new scope.</p></section>
              <section><h3>Team decision</h3><p>Keep the funded PDF terms. Add a future CSV milestone only through a signed, activated change.</p></section>
            </div></details>
          <div className="steps">
            {[
              [
                "Clarify the change",
                "AI can flag unclear requests. Compare the original words with signed terms before anyone signs a revision.",
              ],
              [
                "Show the work",
                "Link a delivery to the signed criteria. Check its source and decide separately whether the work meets them.",
              ],
              [
                "Settle each share",
                "Escrow tracks each recipient separately. A disputed share can stay on hold while another is paid.",
              ],
            ].map(([t, p], i) => (
              <section key={t}>
                <div className="kicker">0{i+1}</div><h2>{t}</h2>
                <p>{p}</p>
              </section>
            ))}
          </div>
          <Panel title="Workspace sign-in" className="sign-in">
            <div id="signin" tabIndex={-1} className="read-grid">
              <Form
                title="1. Request a sign-in email"
                submit="Send link"
                onSubmit={(d) =>
                  api("/auth/login-request", "POST", {
                    email: text(d, "email"),
                  }).then(() =>
                    setMessage("Check your inbox for a one-time sign-in link."),
                  )
                }
              >
                <Field name="email" label="Email address" type="email" />
              </Form>
              <Form
                title="2. Use your one-time token"
                submit="Sign in"
                onSubmit={async (d) => {
                  const v = await api<S<"IdentityView">>(
                    "/auth/login-verify",
                    "POST",
                    { token: text(d, "token") },
                  );
                  setCSRF(v.csrfToken);
                  setIdentity(v);
                }}
              >
                <Field
                  name="token"
                  label="One-time token from your email"
                  type="password"
                />
              </Form>
            </div>
          </Panel>
        </main>
      </>
    );
  }
  function workspace() {
    const items: [Destination,string,ReactNode][]=[];
    if (!project) {
      if(projectId)return <p role="status">Reading project…</p>;
      items.push(["settings","Set up your workspace","Choose a project above. Open settings to connect a test wallet, accept an invitation or create your team."]);
    } else {
      const ledger = resources.settlement;
      const shares = ledger?.milestones.flatMap(m=>m.tranches) || [];
      const open = shares.filter(t=>t.state==="DISPUTED");
      if(open.length)items.push(["dispute",resolver?"Review assigned disputes":"Inspect disputed shares",open.length+" disputed · deadlines and statements"]);
      const submitted=shares.filter(t=>t.state==="SUBMITTED");
      if(client && submitted.length){
        const detail = submitted.length===1
          ? <><Exact value={submitted[0].amount}/> {currency} submitted</>
          : submitted.length+" submitted shares";
        items.unshift(["client","Review submitted work",<>{detail} · Check the evidence before accepting each share.</>]);
      }
      const signing=resources.agreements?.items.find(a=>a.status==="SIGNING");
      if(signing)items.push(["agreement","Review candidate v"+signing.version,signing.signatures.length+" signatures recorded · check the complete terms"]);
      if(resources.proposals?.items.some(p=>p.status==="OPEN"))
        items.push(["agreement","Review proposed changes","Open proposal · votes are advisory"]);
      if(resolver && !open.length)items.push(["dispute","Inspect resolution file","Check assigned cases and signed time limits."]);
      if(lead && project.activeVersion==="0"){
        items.unshift(["project","Prepare the first agreement","Confirm who is participating and define milestones before asking anyone to deliver."]);
      }else if(contributor){
        const task=resources.tasks?.items.filter(t=>t.assigneeId===identity?.user.id && ["TODO","IN_PROGRESS"].includes(t.status))
          .sort((a,b)=>(a.dueDate||"9999").localeCompare(b.dueDate||"9999"))[0];
        if(task)items.unshift(["project",task.title,task.status.replaceAll("_"," ")+(task.dueDate?" · Task due "+task.dueDate:" · No task date")]);
        items.push(["evidence","Prepare delivery","Record work against your assigned task"]);
      }
      if(client && !resources.evidence?.items.length)items.push(["evidence","Inspect delivery records","Check provenance and acceptance"]);
      items.push(["agreement","Check commitments","Compare versions, dates and allocations"]);
      if(!resolver)items.push(["project","Project obligations","Tasks and milestones"]);
    }
    return <>
      <Dispatch go={navigate} secondary={client && resources.evidence?.items.length ?
        <button className="inspect-link" onClick={()=>navigate("evidence")}>Inspect delivery records ↗</button> : null} role={party?.role || "Workspace"} items={items}
        funds={project?<Panel title="Milestone funds" className="statement">{errors.settlement ? <strong>Milestone funds unavailable</strong> : null}{settlementSummary()}
          <button className="jump" onClick={()=>navigate(resolver?"dispute":"escrow")}>{resolver?"View assigned cases":"Open escrow ledger"} →</button>
        </Panel>:null}/>
      {project && <>
        <p className="legend">Related work uses loaded records. Open each section for full history.</p>
        <div className="lower">
          <Recent key={project.id} id={project.id} revision={version}/>
          <Panel title="Latest evidence">
            {records("evidence",data=>data.items.length?data.items.slice(0,3).map(e=>
              <button key={e.id} className="index-row" onClick={()=>showEvidence(e)}>
                <span>{e.record.summary || "Evidence record"}<small>{e.record.verificationLevel.replaceAll("_"," ")} · Check acceptance on the funded share.</small></span>↗
              </button>):<p>No evidence has been recorded for this project.</p>)}
          </Panel>
        </div></>}
    </>;
  }
  function settlementSummary() {
    return records("settlement", (s) => (
      <>
        <div className="balance"><span>Outstanding</span><strong><Exact value={s.summary.outstanding}/> <small>{currency}</small></strong></div>
        <div className="funded-total">
          <span>Funded breakdown</span>
          <strong><Exact value={s.summary.budget}/> {currency}</strong>
        </div>
        <Allocation ledger={s} currency={currency}/>
        <Detail title="Token and escrow"><p>Confirmed block {s.confirmedBlock} · Chain {s.chainId}</p>
          <p>Token {s.token}</p>
          <p>Escrow {s.escrow}</p>
          <p>Block {s.blockHash}</p>
        </Detail>
      </>
    ));
  }

  function projectScreen() {
    return (
      <div className="read-grid">
        <div>
          <Panel title="Milestones">
            {records("milestones", (p) => (
              <>
                {p.items.length ? (
                  p.items.map((m) => (
                    <Detail
                      key={m.id}
                      title={m.milestone.title + " · revision " + m.revision}
                    >
                      <p>{m.milestone.scope}</p>
                      <p>{m.milestone.acceptanceCriteria}</p>
                      <strong><Exact value={m.milestone.budget}/> {currency}</strong>
                      <Detail title="Technical milestone record"><Json value={m.milestone} /></Detail>
                    </Detail>
                  ))
                ) : (
                  <p>No milestones authored yet.</p>
                )}
                {paged("milestones", p)}
              </>
            ))}
          </Panel>
          <Panel title="Work and acceptance criteria">
            {records("tasks", (p) => (
              <>
                {p.items.map((t) => (
                  <Detail key={t.id} title={t.title + " · " + t.status}>
                    <p>{t.acceptanceCriteria}</p>
                    <p>
                      Coordination status. Financial acceptance is reviewed
                      separately.
                    </p>
                    <p>{t.description} {t.dueDate && " · Due "+t.dueDate}</p>
                    <History key={t.revision} project={project!.id} task={t.id}/>
                    {lead && project!.status === "DRAFT" && (
                      <Form title="Edit unsigned task" onSubmit={d=>mutate("/tasks/"+t.id,{
                        expectedRevision:t.revision,title:text(d,"title"),description:text(d,"description"),
                        acceptanceCriteria:text(d,"criteria"),dueDate:text(d,"due")||null,assigneeId:text(d,"owner")
                      },"PATCH")}>
                        <Field label="Title" name="title" value={t.title}/>
                        <Field label="Description" name="description" value={t.description} required={false}/>
                        <Field label="Criteria" name="criteria" value={t.acceptanceCriteria}/>
                        <Field label="Coordination due date" name="due" type="date" value={t.dueDate||""} required={false}/>
                        <Field label="Assigned contributor" name="owner" value={t.assigneeId}>
                         {project!.parties.filter(p=>p.role==="CONTRIBUTOR").map(p=>
                           <option key={p.userId} value={p.userId}>{p.walletAddress}</option>)}
                        </Field>
                      </Form>)}
                    {identity?.user.id === t.assigneeId && project!.status!=="ARCHIVED" && (
                      <Form
                        title="Update work status"
                        onSubmit={(d) =>
                          mutate(
                            "/tasks/" + t.id,
                            {
                              expectedRevision: t.revision,
                              status: text(d, "status"),
                            },
                            "PATCH",
                          )
                        }
                      >
                        <Field
                          name="status"
                          label="Task status"
                          value={t.status}
                        >
                          {["TODO", "IN_PROGRESS", "SUBMITTED", "ACCEPTED"].map(
                            (s) => (
                              <option key={s}>{s}</option>
                            ),
                          )}
                        </Field>
                      </Form>
                    )}
                  </Detail>
                ))}
                {!p.items.length && <p>No tasks yet.</p>}
                {paged("tasks", p)}
              </>
            ))}
          </Panel>
        </div>
        {lead && (
          <div>
            <Panel title="Author project">
              <MilestoneManager
                project={project!}
                drafts={resources.milestones?.items || []}
                settlement={
                  errors.settlement ? undefined : resources.settlement
                }
                save={(body) => mutate(path("milestones"), body)}
              />
              <Form
                title="Add a task"
                onSubmit={(d) =>
                  mutate(path("tasks"), {
                    title: text(d, "title"),description:text(d,"description"),dueDate:text(d,"due")||null,
                    milestoneId: text(d, "milestone"),
                    assigneeId: text(d, "assignee"),
                    acceptanceCriteria: text(d, "criteria"),
                  })
                }
              >
                <Field label="Task title" name="title" />
                <Field label="Description" name="description" type="textarea" required={false}/>
                <Field label="Coordination due date" name="due" type="date" required={false}/>
                <Field label="Milestone" name="milestone">
                  {resources.milestones?.items.map((m) => (
                    <option value={m.milestone.milestoneId} key={m.id}>
                      {m.milestone.title}
                    </option>
                  ))}
                </Field>
                <Field label="Contributor" name="assignee">
                  {project?.parties
                    .filter((p) => p.role === "CONTRIBUTOR")
                    .map((p) => (
                      <option key={p.userId} value={p.userId}>
                        {p.walletAddress}
                      </option>
                    ))}
                </Field>
                <Field
                  label="Acceptance criteria"
                  name="criteria"
                  type="textarea"
                />
              </Form>
              <PartyManager
                key={projectId + ":" + JSON.stringify(project?.parties)}
                project={project!}
                agreements={resources.agreements?.items || []}
                save={(parties) => mutate(path("parties"), { parties }, "PUT")}
                invite={(email, role) =>
                  mutate(`/guilds/${project!.guildId}/invites`, {
                    email,
                    role,
                    projectId,
                  })
                }
              />
            </Panel>
          </div>
        )}
      </div>
    );
  }
  function agreementScreen() {
    return (
      <div className="read-grid">
        <div>
          <Panel title="Agreements by version">
            <VersionComparison active={project?.activeVersion} versions={resources.agreements?.items || []} />
            {records("agreements", (p) => (
              <>
                {p.items.map((a) => (
                  <article key={a.id} className="agreement">
                    <div className="section-title">
                      <h3>
                        {a.manifest.title} · v{a.version}
                      </h3>
                      <Status text={a.status}/>
                    </div>
                    <p>{a.manifest.scope}</p>
                    <p>{a.manifest.acceptanceCriteria}</p>
                    {a.manifest.milestones.map((m) => (
                      <Detail
                        key={m.milestoneId}
                        title={m.title + " · " + units(m.budget) + " " + currency}
                      >
                        <p>{m.scope}</p>
                        <p>{m.acceptanceCriteria}</p>
                        <p>
                          Deadline{" "}
                          {new Date(
                            Number(m.submissionDeadline) * 1000,
                          ).toISOString()}{" "}
                          · review {m.reviewSeconds}s · challenge{" "}
                          {m.challengeSeconds}s · resolution{" "}
                          {m.resolutionSeconds}s
                        </p>
                        {m.allocations.map((x) => (
                          <div key={x.payee}>
                            <code>{x.payee}</code>
                            <p>
                              <Exact value={x.amount}/> {currency} · timeout award{" "}
                              {x.fallbackPayeeBps} basis points
                            </p>
                          </div>
                        ))}
                      </Detail>
                    ))}
                    <p>
                      {a.signatures.length} {a.signatures.length===1?"signature":"signatures"} in this record. Every fixed
                      party, including client and resolver, must sign.
                    </p>
                    <SignatureProgress agreement={a}/>
                    <Detail title="Complete manifest and signature domain">
                      <Json value={a.manifest} />
                      <Json value={a.typedData} />
                    </Detail>
                    {a.status === "SIGNING" && (
                      <>
                        <label className="check">
                          <input
                            type="checkbox"
                            checked={!!reviewed[a.id]}
                            onChange={(e) =>
                              setReviewed((v) => ({
                                ...v,
                                [a.id]: e.target.checked,
                              }))
                            }
                          />
                          I reviewed this exact version, recipients, amounts,
                          dates and fallback.
                        </label>
                        <button
                          disabled={busy || !reviewed[a.id]}
                          className="primary"
                          onClick={() =>
                            void run(async () => {
                              const typed = agreementSigningPayload(
                                a,
                                project!,
                              );
                              const signer = await account(project!.chainId);
                              if (
                                !identity?.wallets.some(
                                  (w) =>
                                    w.address === signer &&
                                    w.chainId === project!.chainId,
                                )
                              )
                                throw Error("Bind the selected wallet first.");
                              const signature = await walletRequest({
                                method: "eth_signTypedData_v4",
                                params: [signer, JSON.stringify(typed)],
                              });
                              await mutate(
                                "/agreements/" + a.id + "/signatures",
                                { signer, signature },
                              );
                            })
                          }
                        >
                          Sign reviewed agreement
                        </button>
                        <button
                          disabled={busy}
                          onClick={() =>
                            void run(async () => {
                              verifyAgreement(a, project!);
                              const tx = await api<S<"ActivationView">>(
                                "/agreements/" + a.id + "/activation",
                              );
                              setTransaction({ tx, agreementId: a.id });
                            })
                          }
                        >
                          Prepare activation
                        </button>
                      </>
                    )}
                  </article>
                ))}
                {!p.items.length && <p>No agreement versions returned.</p>}
                {paged("agreements", p)}
              </>
            ))}
          </Panel>
          {lead && (
            <Panel title="Freeze a reviewed candidate">
              <AgreementBuilder
                key={projectId + ":" + project!.activeVersion}
                project={project!}
                agreements={resources.agreements?.items || []}
                milestones={resources.milestones?.items || []}
                proposals={resources.proposals?.items || []}
                settlement={
                  errors.settlement ? undefined : resources.settlement
                }
                save={(body) => mutate(path("agreements/freeze"), body)}
              />
            </Panel>
          )}
        </div>
        <Panel title="Scope-change governance">
          <p>Votes guide a proposal. Only a fully signed, activated agreement changes obligations.</p>
          {records("proposals", (p) => (
            <>
              {p.items.map((v) => (
                <Detail key={v.id} title={v.type + " · " + v.status + (p.items.length>1?" · "+v.rationale+" · "+v.id.slice(0,8):"")}>
                  <ProposalReview
                    proposal={v}
                    baseline={resources.agreements?.items.find(
                      (a) => a.version === v.baseVersion && a.status === "ACTIVE",
                    )?.manifest}
                    currency={currency}
                  />
                  {contributor && v.baseVersion===project!.activeVersion && !["APPLIED","STALE"].includes(v.status) && v.electorate.includes(identity!.user.id) && (
                    <Form
                      title="Cast your advisory vote"
                      onSubmit={(d) =>
                        mutate("/proposals/" + v.id + "/votes", {
                          vote: text(d, "vote"),
                          note: text(d, "note"),
                        })
                      }
                    >
                      <Field label="Vote" name="vote">
                        <option>YES</option>
                        <option>NO</option>
                      </Field>
                      <Field label="Note" name="note" required={false} />
                    </Form>
                  )}
                </Detail>
              ))}
              {!p.items.length && <p>No proposals yet.</p>}
              {paged("proposals", p)}
            </>
          ))}
          {(contributor || client) && (
            <ScopeWizard
              key={
                projectId +
                ":" +
                project!.activeVersion +
                ":" +
                (resources.agreements?.items.find((a) => a.status === "ACTIVE")
                  ?.manifestHash || "reading")
              }
              project={project!}
              active={
                resources.agreements?.items.find((a) => a.status === "ACTIVE")
                  ?.manifest
              }
              drafts={resources.milestones?.items || []}
              settlement={errors.settlement ? undefined : resources.settlement}
              save={(body) => mutate(path("proposals"), body)}
            />
          )}
        </Panel>
      </div>
    );
  }
  async function showEvidence(e: S<"EvidenceView">) {
    inspect(
      e.record.summary && e.record.summary.length<=65 ? e.record.summary : "Evidence detail",
      <>
        <p>Source mapping and inclusion do not establish quality or authorship.</p>
        {e.record.summary && e.record.summary.length>65 && <Detail title="Full record title"><p>{e.record.summary}</p></Detail>}
        <dl className="facts">
        <dt>Source</dt><dd>{e.record.sourceType} · {e.record.sourceId}</dd>
        <dt>Provenance</dt><dd>{e.record.verificationLevel.replaceAll("_"," ")}</dd>
        <dt>Contributor</dt><dd>{e.record.contributor}</dd>
        <dt>Task</dt><dd>{resources.tasks?.items.find(t=>t.id===e.record.taskId)?.title || e.record.taskId}</dd>
        <dt>Milestone</dt><dd>{e.record.milestoneId}</dd>
        <dt>Funding version</dt><dd>{resources.settlement?.milestones.find(m=>m.milestoneId===e.record.milestoneId)?.version || "Not verified"}</dd>
        <dt>Integrity</dt><dd>Verify record and batch below</dd>
        <dt>Quality</dt><dd>Requires human review</dd>
        </dl>
        <p>Check acceptance on the funded share.</p>

        <Detail title="Canonical record">
          <pre>{e.canonicalRecord}</pre>
          <p>Acceptance field · {e.acceptance}</p>
          <p>Record hash {e.recordHash}</p>
        </Detail>
        <a
          className="jump"
          href={"/api/v1/evidence/" + e.id + "/snapshot"}
          download
        >
          Download authorized snapshot
        </a>
        <button
          onClick={() =>
            void run(async () => {
              const batch = await api<S<"BatchView">>(
                "/evidence/" + e.id + "/proof",
              );
              verifyEvidenceIntegrity(batch);
              const bundles = [batch];
              inspect(
                "Evidence inclusion",
                <>
                  <p>
                    Local canonical hash and Merkle inclusion checks passed.
                    Anchor status remains a separate chain verification.
                  </p>
                  <Json value={bundles} />
                  {bundles.map((b) => (
                    <div key={b.id}>
                      <p>
                        Batch {b.id} · {b.status}
                      </p>
                      <button
                        onClick={() =>
                          void run(async () => {
                            const item = b.records.find((r) => r.id === e.id);
                            if (!item)
                              throw Error("Record missing from batch.");
                            const result = await api<S<"ProofResult">>(
                              "/evidence/verify",
                              "POST",
                              {
                                batchId: b.id,
                                record: e.record,
                                proof: item.proof,
                              },
                            );
                            inspect(
                              "Verification result",
                              <>
                                <p>
                                  Integrity {String(result.integrityValid)} ·
                                  anchor confirmed{" "}
                                  {String(result.anchorConfirmed)}
                                </p>
                                <p>
                                  Authorship and quality require separate
                                  review.
                                </p>
                              </>,
                            );
                          })
                        }
                      >
                        Verify inclusion and anchor
                      </button>
                    </div>
                  ))}
                </>,
              );
            })
          }
        >
          Inspect batch proofs
        </button>
      </>,
    );
  }
  function evidenceScreen() {
    return (
      <div className="read-grid">
        <Panel title="Delivery records"><p>Open a delivery to inspect its source and batch proof.</p>
          <label className="field">
            Provenance filter
            <select value={filter} onChange={(e) => setFilter(e.target.value)}>
              <option>ALL</option>
              <option>RECORDED</option>
              <option>SOURCE_VERIFIED</option>
            </select>
          </label>
          {records("evidence", (p) => (
            <>
              {p.items
                .filter(
                  (e) =>
                    filter === "ALL" || e.record.verificationLevel === filter,
                )
                .map((e) => (
                  <button
                    className="record"
                    key={e.id}
                    onClick={() => void showEvidence(e)}
                  >
                    <span>
                      <strong className="proof-name">{e.record.summary || e.record.sourceId}</strong>
                      <small className="proof-status">
                        {resources.tasks?.items.find(t=>t.id===e.record.taskId)?.title || e.record.sourceType.replaceAll("_"," ")} · <b>{e.record.verificationLevel.replaceAll("_"," ")}</b><br/>
                        {e.record.milestoneId ? "Milestone "+ e.record.milestoneId : "No milestone linked"}<br/>Inclusion · Inspect proof ↗<br/>Acceptance · Check funded share
                      </small>
                    </span>
                    <b>↗</b>
                  </button>
                ))}
              {!p.items.length ? <p>No evidence collected yet.</p> : filter!=="ALL" && !p.items.some(e=>e.record.verificationLevel===filter) && <p>No matches on loaded pages. Change the filter or load more records.</p>}
              {paged("evidence", p)}
            </>
          ))}
          <a
            className="jump"
            href={"/api/v1" + path("evidence/export")}
            download
          >
            Download private evidence package
          </a>
        </Panel>
        <div>
          {contributor && (
            <Panel title="Record your contribution">
              <Form
                title="Upload private text"
                submit="Record evidence"
                onSubmit={async (d) => {
                  await api(
                    path("evidence/upload"),
                    "POST",
                    d,
                    crypto.randomUUID(),
                  );
                  refresh();
                }}
              >
                <Field label="Assigned task" name="taskId">
                  {resources.tasks?.items
                    .filter((t) => t.assigneeId === identity?.user.id)
                    .map((t) => (
                      <option value={t.id} key={t.id}>
                        {t.title}
                      </option>
                    ))}
                </Field>
                <Field name="summary" label="Summary" required={false} />
                <label className="field">
                  UTF-8 text · maximum 64 KiB
                  <input
                    type="file"
                    name="file"
                    accept=".txt,text/plain"
                    required
                  />
                </label>
              </Form>
              <Form
                title="Import an authorized GitHub PR"
                onSubmit={(d) =>
                  mutate(
                    path("evidence/import"),
                    {
                      integrationId: text(d, "integration"),
                      pullNumber: Number(text(d, "number")),
                      taskId: text(d, "task"),
                      summary: text(d, "summary"),
                    },
                    "POST",
                    crypto.randomUUID(),
                  )
                }
              >
                <Field label="Repository connection" name="integration">
                  {resources.integrations?.items
                    .filter((i) => i.active)
                    .map((i) => (
                      <option key={i.id} value={i.id}>
                        {i.fullName}
                      </option>
                    ))}
                </Field>
                <Field
                  name="number"
                  type="number"
                  label="Pull request number"
                />
                <Field name="task" label="Your task ID" />
                <Field name="summary" label="Summary" required={false} />
              </Form>
              <Form
                title="Create immutable evidence batch"
                onSubmit={async (d) => {
                  const batch = await mutate<S<"BatchView">>(
                    path("evidence/batches"),
                    { recordIds: text(d, "ids").split(/\s*,\s*/) },
                    "POST",
                    crypto.randomUUID(),
                  );
                  setMessage(
                    "Batch created: " + batch.id + " · root " + batch.root,
                  );
                }}
              >
                <Field
                  label="Record IDs (comma separated, same milestone)"
                  name="ids"
                />
                <p>
                  Anchor this batch using its ID in the transaction workflow.
                  Submission of its root is a separate payee action.
                </p>
              </Form>
            </Panel>
          )}
          <Panel title="Read evidence precisely">
            <p>
              A verified source links a record to an account. It does not prove authorship, quality or acceptance.
            </p>
          </Panel>
        </div>
      </div>
    );
  }
  function transactionForm() {
    return (
      <Form
        title="Prepare a scoped transaction"
        submit="Prepare for wallet review"
        onSubmit={async (d) => {
          const action = text(d, "action") as S<"IntentCreate">["action"];
          const milestoneId = text(d, "milestone"),
            payee = text(d, "payee");
          let input: S<"IntentCreate">;
          if (action === "ANCHOR")
            input = { action, batchId: text(d, "batch") };
          else if (action === "APPROVE_TOKEN" || action === "FUND")
            input = { action, milestoneId };
          else if (action === "SUBMIT")
            input = { action, milestoneId, root: text(d, "root") };
          else if (action === "DISPUTE")
            input = {
              action,
              milestoneId,
              payee,
              reasonHash: text(d, "reason"),
            };
          else if (action === "RESOLVE")
            input = {
              action,
              milestoneId,
              payee,
              awardPayeeUnits: text(d, "award"),
              decisionHash: text(d, "decision"),
            };
          else input = { action, milestoneId, payee };
          await prepare(input);
        }}
      >
        <Field label="Action" name="action">
          {(resolver
            ? ["RESOLVE", "CLAIM", "TIMEOUT"]
            : client
              ? [
                  "APPROVE_TOKEN",
                  "FUND",
                  "ACCEPT",
                  "DISPUTE",
                  "CLAIM",
                  "TIMEOUT",
                ]
              : ["ANCHOR", "SUBMIT", "DISPUTE", "CLAIM", "TIMEOUT"]
          ).map((a) => (
            <option key={a}>{a}</option>
          ))}
        </Field>
        <Field
          list="known-milestones" label="Milestone ID (except anchor)"
          name="milestone"
          required={false}
        />
        <Field
          list="known-payees" label="Fixed payee (review, dispute or claim)"
          name="payee"
          required={false}
        />
        <datalist id="known-milestones">{resources.milestones?.items.map(({milestone:m})=>
          <option key={m.milestoneId} value={m.milestoneId}>{m.title}</option>)}</datalist>
        <datalist id="known-payees">{Array.from(new Set(resources.settlement?.milestones.flatMap(m=>m.tranches.map(t=>t.payee)))).map(p=>
          <option key={p} value={p}/>)}</datalist>
        <Detail title="Submission, anchor and case fields">
          <Field label="Batch ID (anchor)" name="batch" required={false} />
          <Field label="Submitted evidence root" name="root" required={false} />
          <Field label="Reason hash (dispute)" name="reason" required={false} />
          <Field
            label="Decision hash (resolution)"
            name="decision"
            required={false}
          />
          <Field
            label="Payee award in integer base units"
            name="award"
            required={false}
          />
        </Detail>
        <p>
          Preparation checks your authority, exact arguments and confirmed chain
          state before requesting a wallet.
        </p>
      </Form>
    );
  }
  function settlementScreen() {
    const firstMissing=client && section==="escrow" ? resources.settlement?.milestones
      .flatMap(m=>m.tranches.map(t=>({m,t})))
      .find(({m,t})=>t.state==="SUBMITTED" && !reviewDeadline(m,t)) : undefined;
    return (
      <div className="read-grid ledger-spread">
        <Panel
          title={
            section === "client"
              ? "Review by recipient"
              : "Fixed allocations"
          }
        >
          {records("settlement", (s) => (
            <>
              {s.milestones.map((m) => (
                <article className="agreement" key={m.milestoneId}>
                  <h3>
                    {resources.agreements?.items.find(a=>a.version===m.version && ["ACTIVE","SUPERSEDED"].includes(a.status))
                      ?.manifest.milestones.find(v=>v.milestoneId===m.milestoneId)?.title || <>Milestone {m.milestoneId} · funded title unavailable</>}
                  </h3>
                  <p>
                    Funded under v{m.version} · <Exact value={m.budget}/> {currency}
                  </p>
                  <Detail title="Funding terms and time limits"><p>Milestone {m.milestoneId} · Current agreement v{project?.activeVersion}</p><p>Review {m.reviewSeconds}s · challenge {m.challengeSeconds}s · resolution {m.resolutionSeconds}s</p></Detail>
                  {m.tranches.map((t) => (
                    <div className="tranche" key={t.payee}
                      id={firstMissing?.t===t ? "review-data" : undefined}
                      tabIndex={firstMissing?.t===t ? -1 : undefined}>
                      <code>{t.payee}</code>
                      <div className="line">
                        <strong><Exact value={t.amount}/> {currency}</strong>
                        <Status text={t.state}/>
                      </div>
                      <p>
                        Paid <Exact value={t.paid}/> · refunded <Exact value={t.refunded}/>{" "}
                        {currency}
                      </p>
                      {client && t.state==="SUBMITTED" && <section className="notice">
                        <strong>{reviewDeadline(m,t) ? "Review before "+reviewDeadline(m,t) : "Submission root or review time unavailable. Refresh before acceptance."}</strong>
                        <p>Compare the submission root against the evidence proof and v{m.version} criteria.</p>
                        <code>{t.submissionRoot}</code>
                        <div className="actions">
                          {!reviewDeadline(m,t) && <button onClick={refresh} disabled={loading || busy}>Refresh submission</button>}
                          <button onClick={()=>navigate("evidence")}>Inspect evidence</button>
                          <button onClick={()=>navigate("agreement")}>Read agreement</button>
                        </div>
                      </section>}
                      <Detail title="Submission and signed timeout policy">
                        <p>Root {t.submissionRoot}</p>
                        <p>
                          Accepted at {t.acceptedAt} · submitted at{" "}
                          {t.submittedAt} · disputed at {t.disputedAt}
                        </p>
                        <p>
                          Fallback payee share {t.fallbackPayeeBps} basis points
                        </p>
                      </Detail>
                      <div className="actions">
                        {client && t.state === "SUBMITTED" && (
                          <button
                            className="primary"
                            disabled={busy || !reviewDeadline(m,t)}
                            onClick={() =>
                              void run(() =>
                                prepare({
                                  action: "ACCEPT",
                                  milestoneId: m.milestoneId,
                                  payee: t.payee,
                                }),
                              )
                            }
                          >
                            Review acceptance
                          </button>
                        )}
                        {(t.state === "ACCEPTED" || t.state === "RESOLVED") && (
                          <button
                            disabled={busy}
                            onClick={() =>
                              void run(() =>
                                prepare({
                                  action: "CLAIM",
                                  milestoneId: m.milestoneId,
                                  payee: t.payee,
                                }),
                              )
                            }
                          >
                            Review fixed claim
                          </button>
                        )}
                        {(owns(t.payee) || client) &&
                          ["SUBMITTED", "ACCEPTED"].includes(t.state) && (
                            <button onClick={() => navigate("dispute")}>
                              Open dispute review
                            </button>
                          )}
                      </div>
                    </div>
                  ))}
                </article>
              ))}
              {!s.milestones.length && (
                <p>No funded milestones at this confirmed block.</p>
              )}
            </>
          ))}
        </Panel>
        <div>
          <Panel title="Reconciled funds" className="reconciled">
            {firstMissing && <a className="review-warning" href="#review-data">Missing review details · Check allocation ↓</a>}
            {settlementSummary()}
          </Panel>
          {resources.settlement && !errors.settlement && (
            <Panel title="Wallet actions">
              {transactionForm()}
              <Form
                title="Recover an existing wallet request"
                submit="Read verified status"
                onSubmit={async (d) => {
                  const intent = await api<S<"IntentView">>(
                    "/tx-intents/" + text(d, "intent"),
                  );
                  const supplied = text(d, "hash").trim().toLowerCase();
                  if (supplied && !/^0x[0-9a-f]{64}$/.test(supplied))
                    throw Error(
                      "Enter the full transaction hash from your wallet.",
                    );
                  const replacementOf =
                    supplied && intent.txHash && supplied !== intent.txHash
                      ? intent.txHash
                      : undefined;
                  if (
                    replacementOf &&
                    !["PENDING", "UNKNOWN"].includes(intent.status)
                  )
                    throw Error(
                      "Only a pending or unknown transaction can have a replacement recovered.",
                    );
                  setTransaction({
                    tx: intent.transaction,
                    intent,
                    hash: supplied || intent.txHash || undefined,
                    status: intent.status,
                    replacementOf,
                  });
                }}
              >
                <Field name="intent" label="Intent ID" />
                <Field
                  name="hash"
                  label="Transaction hash from your wallet (optional, including a speed-up)"
                  required={false}
                />
                <p>
                  A speed-up must keep the same sender, nonce and transaction
                  details. Recovery only checks an existing transaction; it does
                  not send one.
                </p>
              </Form>
            </Panel>
          )}
        </div>
      </div>
    );
  }
  function disputeScreen() {
    return (
      <div className="read-grid">
        <Panel title={resolver ? "Assigned disputes" : "Disputed shares"}>
          {records("disputes", (p) => (
            <>
              {p.items.map((d) => (
                <article
                  key={d.milestoneId + d.tranche.payee}
                  className="agreement"
                >
                  <h3>{d.tranche.state} · <Exact value={d.tranche.amount}/> {currency}</h3>
                  <p>Milestone <code>{d.milestoneId}</code> · Active v{project?.activeVersion}</p>
                  <p>Payee <code>{d.tranche.payee}</code></p>
                  <CaseRecord snapshot={resources.settlement?.milestones.find(m=>m.milestoneId===d.milestoneId)}
                    share={d.tranche} agreements={resources.agreements?.items || []}/>
                  <DisputeWindow ledger={resources.settlement} id={d.milestoneId} tranche={d.tranche}/>
                  <CaseNarratives
                    project={project!}
                    milestoneId={d.milestoneId}
                    tranche={d.tranche}
                    actor={party?.walletAddress}
                  />
                  <p>Paid <Exact value={d.tranche.paid}/> · Refunded <Exact value={d.tranche.refunded}/> {currency}</p>
                  <Detail title="Canonical chain facts">
                    <Json value={d.tranche} />
                  </Detail>
                  {d.id && (
                    <a href={"/api/v1/disputes/" + d.id + "/export"} download>
                      Download private case package
                    </a>
                  )}
                </article>
              ))}
              {!p.items.length && <p>No disputed shares.</p>}
            </>
          ))}
        </Panel>
        <div>
          <Panel
            title={
              resolver ? "Review bounded award" : "Prepare a dispute reason"
            }
          >
            <p>
              Only the affected share is frozen. Other contributors continue.
              The signed fallback applies after resolver timeout.
            </p>
            <Form
              title={
                resolver ? "Record decision rationale" : "Record your statement"
              }
              submit={resolver?"Save decision for review":"Save statement for review"}
              confirmation
              onSubmit={async (d) => {
                const body: S<"DisputeDraft"> & { evidenceIds: string[] } = {
                  milestoneId: text(d, "case").split("|")[0],
                  payee: text(d, "case").split("|")[1],
                  rationale: text(d, "rationale"),
                  evidenceIds: [...new Set([...d.getAll("citation").map(String), ...text(d, "evidence")
                    .split(",")
                    .map((x) => x.trim())
                    .filter(Boolean)])],
                  ...(resolver
                    ? { awardPayeeUnits: tokenUnits(text(d, "award")) }
                    : {}),
                };
                const selected=resources.settlement?.milestones.find(m=>m.milestoneId===body.milestoneId)
                  ?.tranches.find(t=>t.payee===body.payee);
                if(!selected || (body.awardPayeeUnits && BigInt(body.awardPayeeUnits)>BigInt(selected.amount)))
                  throw Error("Check the selected share and award before recording.");
                const doc = await mutate<S<"DocumentView">>(
                  path(resolver ? "disputes/decision-draft" : "disputes/draft"),
                  body,
                );
                inspect(
                  "Review case commitment",
                  <>
                    <p>
                      This document prepares the{" "}
                      {resolver ? "resolution" : "dispute"} transaction. No
                      financial action has executed.
                    </p>
                    <p>Milestone {body.milestoneId} · Payee <code>{body.payee}</code></p>
                    <p>Client <code>{resources.settlement?.milestones.find(m=>m.milestoneId===body.milestoneId)?.client || "Unavailable"}</code></p><p className="narrative-text">{body.rationale}</p>
                    {body.awardPayeeUnits && (
                      <p>Payee award <Exact value={body.awardPayeeUnits}/> · Client refund <Exact value={String(BigInt(selected.amount)-BigInt(body.awardPayeeUnits))}/> {currency}</p>
                    )}
                    <p>
                      Commitment <code>{doc.hash}</code>
                    </p>
                    <h4>Evidence cited · {body.evidenceIds.length}</h4>
                    {body.evidenceIds.length ? <ul>{body.evidenceIds.map(id=>{
                      const record=resources.evidence?.items.find(e=>e.id===id)?.record;
                      return <li key={id}>{record?.summary || "Record outside the loaded list"} <code>{id}</code></li>;
                    })}</ul> : <p>No evidence cited in this record.</p>}
                    <Form title="Continue to wallet review" submit="Check transaction details" successMessage={false}
                      onSubmit={async()=>{
                        const share={milestoneId:body.milestoneId,payee:body.payee};
                        await prepare(resolver
                          ? {...share,action:"RESOLVE",awardPayeeUnits:body.awardPayeeUnits!,decisionHash:doc.hash}
                          : {...share,action:"DISPUTE",reasonHash:doc.hash});
                        setModal(null);
                      }}>
                      <p>Check authority and current chain state. Review all recipients and amounts before signing in your wallet.</p>
                    </Form>
                    <Detail title="Technical document inspection">
                      <Json value={doc} />
                    </Detail>
                  </>,
                );
              }}
            >
              <CaseFields key={project!.id} resolver={resolver} currency={currency}
                evidence={resources.evidence?.items} more={!!resources.evidence?.nextCursor}
                inspect={showEvidence}
                choices={resources.settlement?.milestones.flatMap(m=>m.tranches
                  .filter(t=>resolver?t.state==="DISPUTED":(client || owns(t.payee)) && ["SUBMITTED","ACCEPTED"].includes(t.state))
                  .map(t=>({m,t}))) || []}/>
            </Form>
          </Panel>
          {resources.settlement && (
            <Panel title="Existing case commitment">
              <Detail title="Advanced · Enter a previously recorded commitment">{transactionForm()}</Detail>
            </Panel>
          )}
        </div>
      </div>
    );
  }
  function settings() {
    return (
      <div className="read-grid">
        <div>
          <Panel title="Identity and wallet"><p>Bind a test wallet to confirm ownership. Never enter a private key.</p>
            <p>
              {identity?.user.displayName} · {identity?.user.email}
            </p>
            <button
              onClick={() =>
                void run(async () => {
                  await api("/auth/logout", "POST");
                  setIdentity(null);
                  setProjectId("");
                  setCSRF("");
                })
              }
            >
              Sign out of this session
            </button>
            {identity?.wallets.map((w) => (
              <div key={w.id} className="tranche">
                <code>{w.address}</code>
                <p>Chain {w.chainId}</p>
                <button
                  onClick={() =>
                    void run(async () => {
                      if (
                        window.confirm(
                          "Revoke this wallet binding? Frozen financial parties remain fixed.",
                        )
                      ) {
                        await api("/wallets/" + w.id, "DELETE");
                        await me();
                      }
                    })
                  }
                >
                  Revoke binding
                </button>
              </div>
            ))}
            <Form
              title="Connect and bind your wallet"
              submit="Request challenge"
              onSubmit={bindWallet}
            >
              <Field label="Network" name="chainId">
                <option value="31337">Local Anvil · 31337</option>
                <option value="44005">Aevum Testnet · 44005</option>
              </Field>
            </Form>
            {wallet && <code>Selected {wallet}</code>}
          </Panel>
          <Panel title="Guild membership">
            <Form
              title="Create a guild"
              onSubmit={(d) => mutate("/guilds", { name: text(d, "name") })}
            >
              <Field name="name" label="Guild name" />
            </Form>
            <Form
              title="Accept an invitation"
              onSubmit={(d) =>
                mutate("/invites/accept", {
                  token: text(d, "token"),
                  ...(text(d, "wallet")
                    ? { walletAddress: text(d, "wallet") }
                    : {}),
                })
              }
            >
              <p>Joining a guild does not assign a project role. Use a bound wallet on the project network for project invitations.</p>
              <Field name="token" label="Invitation token" type="password" />
              <Field
                name="wallet"
                label="Bound wallet (project invitations)"
                required={false}
              />
            </Form>
            {guilds.items.map((g) => (
              <Detail key={g.id} title={g.name + " · " + g.role}>
                <Form
                  title="Start a project"
                  onSubmit={(d) =>
                    mutate("/guilds/" + g.id + "/projects", {
                      name: text(d, "name"),
                      chainId: Number(text(d, "chain")),
                      leadWalletAddress: text(d, "wallet"),
                    })
                  }
                >
                  <p>The project network stays fixed. Choose a lead wallet bound to that network.</p><Field name="name" label="Project name" />
                  <Field name="wallet" label="Lead’s bound wallet">
                    {identity?.wallets.map((w) => (
                      <option key={w.id} value={w.address}>
                        {w.address}
                      </option>
                    ))}
                  </Field>
                  <Field
                    name="chain"
                    label="Chain ID"
                    type="number"
                    value="31337"
                  />
                </Form>
                <Form
                  title="Invite a collaborator"
                  onSubmit={(d) =>
                    mutate("/guilds/" + g.id + "/invites", {
                      email: text(d, "email"),
                      role: text(d, "role"),
                      ...(text(d, "project")
                        ? { projectId: text(d, "project") }
                        : {}),
                    })
                  }
                >
                  <Field label="Email" name="email" type="email" />
                  <Field label="Role" name="role">
                    {["member", "CLIENT", "CONTRIBUTOR", "RESOLVER"].map(
                      (x) => (
                        <option key={x}>{x}</option>
                      ),
                    )}
                  </Field>
                  <Field
                    label="Project ID for financial parties"
                    name="project"
                    required={false}
                  />
                </Form>
              </Detail>
            ))}
            {guilds.nextCursor && (
              <button
                onClick={() =>
                  void run(() => more("/guilds", guilds, setGuilds))
                }
              >
                Load more guilds
              </button>
            )}
          </Panel>
        </div>
        <Panel title="GitHub integration">
          <p>
            Connect your identity, then grant a read-only installation and
            repository explicitly.
          </p>
          <button
            disabled={busy}
            onClick={() =>
              void run(async () => {
                const v = await api<S<"AuthorizationView">>(
                  "/integrations/github/identity",
                  "POST",
                );
                window.location.assign(v.authorizationURL);
              })
            }
          >
            Connect GitHub identity
          </button>
          {project && (
            <>
              <button
                onClick={() =>
                  void run(async () => {
                    const v = await api<S<"InstallationView">>(
                      path("integrations/github/install"),
                    );
                    window.location.assign(v.installationURL);
                  })
                }
              >
                Open official App installation
              </button>
              {lead && (
                <Form
                  title="Authorize an installed repository"
                  onSubmit={async (d) => {
                    const authorization = await api<S<"AuthorizationView">>(
                      path("integrations/github/authorize"),
                      "POST",
                      {
                        installationId: Number(text(d, "installation")),
                        repositoryId: Number(text(d, "repo")),
                      },
                    );
                    window.location.assign(authorization.authorizationURL);
                  }}
                >
                  <Field
                    label="Installation numeric ID"
                    name="installation"
                    type="number"
                  />
                  <Field
                    label="Repository numeric ID"
                    name="repo"
                    type="number"
                  />
                </Form>
              )}
              {records("integrations", (p) => (
                <>
                  {p.items.map((i) => (
                    <div key={i.id}>
                      <p>
                        {i.fullName} · {i.active ? "Connected" : "Disconnected"}
                      </p>
                      {lead && i.active && (
                        <button
                          onClick={() =>
                            void run(() =>
                              mutate(
                                path("integrations/github/" + i.id),
                                undefined,
                                "DELETE",
                              ),
                            )
                          }
                        >
                          Disconnect repository
                        </button>
                      )}
                    </div>
                  ))}
                </>
              ))}
            </>
          )}
        </Panel>
      </div>
    );
  }
  function financialReview() {
    if (!transaction?.intent) return null;
    const summary = transaction.tx.summary;
    const milestone = resources.settlement?.milestones.find(
      (m) => m.milestoneId === summary.milestoneId,
    );
    const tranche = milestone?.tranches.find((t) => t.payee === summary.payee);
    const value = summary.amountUnits || tranche?.amount;
    const split =
      tranche &&
      (tranche.state === "RESOLVED" ||
        ((tranche.state === "SETTLED" || tranche.state === "REFUNDED") &&
          BigInt(tranche.reasonHash) > 0n));
    const award =
      summary.awardPayeeUnits || (split ? tranche.awardPayee : undefined);
    const fundedTerms = resources.agreements?.items
      .find((a) => a.version === summary.version)
      ?.manifest.milestones.find((m) => m.milestoneId === summary.milestoneId);
    if (!value) return null;
    const action = transaction.intent.action;
    return (
      <section className="confirmation-summary">
        <div className="kicker">
          {action === "ACCEPT"
            ? "Acceptance opens the signed challenge window"
            : "Review the fixed financial commitment"}
        </div>
        <strong className="amount"><Exact value={value}/> {currency}</strong>
        {tranche && (
          <p>
            Fixed payee <code>{tranche.payee}</code>
          </p>
        )}
        {milestone && (
          <p>
            Client <code>{milestone.client}</code> · challenge{" "}
            {milestone.challengeSeconds} seconds
          </p>
        )}
        {award !== undefined && (
          <p>
            Payee award <Exact value={award}/> · client refund{" "}
            <Exact value={(BigInt(value) - BigInt(award)).toString()}/> {currency}
          </p>
        )}
        {fundedTerms?.allocations.map((a) => (
          <p key={a.payee}>
            Fixed payee <code>{a.payee}</code>
            <Exact value={a.amount}/> {currency}
          </p>
        ))}
      </section>
    );
  }
  if (authLoading)
    return (
      <main>
        <p className="session-check" role="status">Checking your session…</p>
      </main>
    );
  return (
    <>
      <a className="skip" href="#main">
        Skip to content
      </a>
      {!identity ? (
        <div className="public-page">{landing()}</div>
      ) : (
        <div className="shell">
          <aside className="navside" onKeyDown={e=>{
            if(menu && e.key==="Escape"){setMenu(false);e.currentTarget.querySelector<HTMLButtonElement>(".menutoggle")?.focus();}
          }}>
            <a href="/" className="brand">
              <Mark/><span>GuildFlow<small className="network-caption">Testnet · No real value</small></span>
            </a>
            <button
              className="menutoggle"
              aria-expanded={menu}
              aria-controls="navigation"
              onClick={() => setMenu(!menu)}
            >
              Menu ☰
            </button>
            <div className={"navbody" + (menu ? " open" : "")} id="navigation">
              <div className="guild">
                <div className="kicker">Your workspace</div>
                <strong>
                  {identity.user.displayName || identity.user.email}
                </strong>
              </div>
              <nav aria-label="Workspace">
                {nav.map((s) => (
                  <button
                    key={s}
                    data-section={s} aria-current={section === s ? "page" : undefined}
                    onClick={() => navigate(s)}
                  >
                    <svg className="section-icon" aria-hidden="true" viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinejoin="round"><path d={sectionPaths[s]}/></svg>{s === "workspace" ? "Workspace" : labels[s]}
                  </button>
                ))}
              </nav>
              <div className="navfoot">
                <button
                  onClick={() =>
                    void run(async () => {
                      await api("/auth/logout", "POST");
                      setIdentity(null);
                      setProjectId("");
                      setCSRF("");
                    })
                  }
                >
                  Sign out
                </button>
              </div>
            </div>
          </aside>
          <div className="body">
            <div className="mast">
              <span>GuildFlow / {labels[section]}</span>
              <span className="sim">Test assets · no real value</span>
            </div>
            <main id="main" tabIndex={-1} data-section={section}>
              <div className="project-picker">
                <label className="field">
                  <span className="project-label">Project</span>
                  <select ref={picker}
                    value={projectId}
                    onChange={(e) => {
                      navigate(section);
                      setProjectId(e.target.value);
                      setReviewed({});
                      setTransaction(null);
                      setModal(null);
                    }}
                  >
                    <option value="">Choose a private project</option>
                    {projects.items.map((p) => (
                      <option value={p.id} key={p.id}>
                        {p.name}
                      </option>
                    ))}
                  </select>
                </label>
                {projects.nextCursor && (
                  <button
                    onClick={() =>
                      void run(() => more("/projects", projects, setProjects))
                    }
                  >
                    Load more projects
                  </button>
                )}
                <button className="reload-project" aria-label="Refresh" title="Refresh" onClick={refresh} disabled={loading || busy}>
                  <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M20 10a8 8 0 1 0-.6 6M20 4v6h-6"/></svg>
                  <span>Refresh</span>
                </button>
              </div>
              {project && <ProjectName key={project.id} name={project.name} picker={picker}/>}
              {roles()}
              {project && (
                <div className="sync-state" data-attention={!!errors.sync || resources.sync?.status !== "CURRENT"} role="status">
                  {errors.sync
                    ? "Chain index unavailable. Financial reads still require independent canonical verification."
                    : resources.sync
                      ? <>{resources.sync.status==="CURRENT" ? "Index synced" : `Index · ${resources.sync.status}`}<span className="wide-meta">{resources.sync.confirmedThrough ? " · block "+resources.sync.confirmedThrough : ""}</span>{resources.sync.reorgCount ? " · reorgs "+resources.sync.reorgCount : ""}</>
                      : "Reading chain synchronization…"}
                  {resources.sync?.missingManifestVersions.length
                    ? ` · import missing immutable versions ${resources.sync.missingManifestVersions.join(", ")}`
                    : ""}
                </div>
              )}
              {project && ["intelligence","agreement","project","evidence","dispute"].includes(section) &&
                (["tasks","milestones","agreements","proposals","evidence"] as const).some(k=>resources[k]?.nextCursor) &&
                <Detail title="More records for selection">
                  {(["tasks","milestones","agreements","proposals","evidence"] as const).map(k=>{
                    const page=resources[k];return page?.nextCursor?<div key={k}>{paged(k,page)}</div>:null;
                  })}
                </Detail>}
              {project && <div className="journey" data-resolver={resolver} role="group" aria-label="Project shortcuts">
                {journey.filter(s=>nav.includes(s)).map(s=><button type="button" key={s}
                  data-destination={s} title={s==="workspace"?"Workspace":labels[s]}
                  aria-current={section===s?"page":undefined} onClick={()=>navigate(s)}>{short[s]}</button>)}
              </div>}
              <header className="page-head">
                {section!=="workspace" && <Plates compact selected={section==="evidence" || section==="project"?1:["escrow","dispute","client"].includes(section)?2:0}/>}
                <h1>{section==="workspace" && project ? <span className={project.name.length>50?"long-project project-heading":"project-heading"}>{project.name}</span> : labels[section]}</h1>
                {guidance[section] && <p>{guidance[section]}</p>}
              </header>
              {section==="inbox" ? <Activity key={identity.user.id} openIssue={()=>{}}/> : errors.project ? (
                <Feedback error={errors.project} />
              ) : section === "workspace" ? (
                workspace()
              ) : section === "settings" ? (
                settings()
              ) : !project ? (
                <Panel
                  title={projectId ? "Reading project…" : "Choose a project"}
                >
                  <p>
                    Select a project you have access to, or create one in
                    Settings.
                  </p>
                </Panel>
              ) : !nav.includes(section) ? (
                <Panel title="Project access">
                  <p>This view requires a different project role.</p>
                </Panel>
              ) : section === "activity" ? (
                <Activity key={project.id+recordKey} project={project} event={recordKey}
                  openIssue={id=>{navigate("intelligence");setThread(id);}}/>
              ) : section === "project" ? (
                projectScreen()
              ) : section === "agreement" ? (
                agreementScreen()
              ) : section === "intelligence" ? (
                <IntelligenceWorkspace
                  key={project.id+thread}
                  initialIssue={thread}
                  project={project}
                  userId={identity.user.id}
                  agreements={resources.agreements?.items || []}
                  drafts={resources.milestones?.items || []}
                  tasks={resources.tasks?.items || []}
                  evidence={resources.evidence?.items || []}
                  proposals={resources.proposals?.items || []}
                  settlement={resources.settlement}
                  onProposalSubmitted={refresh}
                  onEvidenceReview={() => navigate("evidence")}
                />
              ) : section === "evidence" ? (
                evidenceScreen()
              ) : section === "dispute" ? (
                disputeScreen()
              ) : (
                settlementScreen()
              )}
            </main>
            <footer>
              <span>GuildFlow / Shift book</span>
              <span>
                {project ? "Chain " + project.chainId : "Private workspace"}
              </span>
            </footer>
          </div>
        </div>
      )}
      <div className="feedback">
        <Feedback error={error} />
        {message && <p role="status">{message}</p>}
      </div>
      {modal && (
        <Dialog title={modal.title} close={() => setModal(null)}>
          {modal.content}
          <Feedback error={error} />
        </Dialog>
      )}
      {transaction && (
        <Dialog
          title="Review wallet transaction"
          close={() => setTransaction(null)}
        >
          <p>Request {transaction.intent?.id || transaction.agreementId}</p>
          <p>
            Chain {transaction.tx.chainId} ·{" "}
            {transaction.intent?.action || "Agreement activation"}
          </p>
          <p>
            Sender <code>{transaction.tx.expectedFrom}</code>
          </p>
          <p>
            Contract <code>{transaction.tx.to}</code>
          </p>
          {financialReview()}
          <p>
            {(
              {
                APPROVE_TOKEN:
                  "Authorize this escrow to spend exactly the reviewed token budget. This is not funding.",
                FUND: "Transfer the exact signed budget into immutable contributor tranches.",
                ANCHOR:
                  "Record a scoped evidence root. This does not prove authorship or authorize payment.",
                SUBMIT:
                  "Pin this evidence root to your share and start the signed review window.",
                ACCEPT:
                  "Accept only this contributor’s share and start its challenge window. Payment is a separate claim.",
                DISPUTE:
                  "Freeze only the selected share. Other contributors retain their independent claims.",
                RESOLVE:
                  "Commit the fixed resolver’s bounded award. A separate claim pays the immutable recipients.",
                CLAIM:
                  "Transfer the eligible award and refund to the fixed recipients. A terminal share cannot pay twice.",
                TIMEOUT:
                  "Apply the signed deadline rule. Deemed acceptance or fallback resolution may still need a separate claim.",
              } as Record<string, string>
            )[transaction.intent?.action || ""] ||
              "Activate the unanimously signed immutable agreement version. No token transfer occurs."}
          </p>
          <Detail title="Prepared action details">
            <Json value={transaction.tx.summary} />
          </Detail>
          <p>
            Gas estimate {transaction.tx.gasEstimate} units. Your wallet
            calculates the network fee. Fixed recipients and amounts are
            enforced by the contracts.
          </p>
          <Detail title="Exact transaction calldata">
            <code>{transaction.tx.data}</code>
          </Detail>
          {transaction.hash ? (
            <>
              {transaction.replacementOf && (
                <p role="status">
                  Verify this replacement of{" "}
                  <code>{transaction.replacementOf}</code>. The original request
                  and transaction history stay fixed.
                </p>
              )}
              <code>{transaction.hash}</code>
              <p role="status">
                {transaction.status ||
                  "Broadcast · awaiting backend confirmation"}
              </p>
              <button
                className="primary"
                disabled={busy}
                onClick={() => void run(() => confirmTx(transaction))}
              >
                {transaction.replacementOf
                  ? "Verify replacement receipt"
                  : "Check canonical receipt"}
              </button>
              {!!transaction.intent?.broadcasts?.length && (
                <Detail title="Transaction history">
                  {transaction.intent.broadcasts.map((item) => (
                    <p key={item.txHash}>
                      <code>{item.txHash}</code> · nonce {item.nonce}
                      {item.replacesHash && (
                        <>
                          {" "}
                          · replaces <code>{item.replacesHash}</code>
                        </>
                      )}
                    </p>
                  ))}
                </Detail>
              )}
            </>
          ) : (
            <button
              className="primary"
              disabled={busy}
              onClick={() =>
                void run(async () => {
                  if (
                    transaction.intent &&
                    Date.parse(transaction.intent.expiresAt) <= Date.now()
                  )
                    throw Error("Intent expired. Prepare again.");
                  const hash = await sendTransaction(transaction.tx);
                  setTransaction({ ...transaction, hash, status: "PENDING" });
                })
              }
            >
              Approve in wallet
            </button>
          )}
          <Feedback error={error} />
        </Dialog>
      )}
    </>
  );
}
