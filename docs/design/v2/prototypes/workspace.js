"use strict";
const $ = (id) => document.getElementById(id);
const screens = {
  landing: "Landing",
  workspace: "Workspace",
  project: "Project detail",
  agreement: "Agreement",
  evidence: "Evidence",
  escrow: "Escrow",
  client: "Client review",
  dispute: "Resolution",
  mood: "Moodboard",
};
const editions = {
  studio: {
    name: "Collaborative Studio",
    title: "Studio desk",
    cover: "Project in focus",
    hero: "Make room for good work.",
    icon: "◒",
    mark: "Northline Studio",
    tag: "Landscape study · no. 01",
  },
  ledger: {
    name: "Editorial Fintech",
    title: "The working ledger",
    cover: "Current commission",
    hero: "Good work deserves clear terms.",
    icon: "✳",
    mark: "Northline Studio",
    tag: "Engraving · Field Atlas",
  },
  assembly: {
    name: "Modern Guild",
    title: "Dispatch board",
    cover: "Active commission",
    hero: "An assembly for independent work.",
    icon: "▧",
    mark: "Northline Studio",
    tag: "Terrain model · M1",
  },
};
const now = { dir: "studio", screen: "workspace", condition: "ready" };
const initial = () => ({
  persona: "lead",
  vote: false,
  accepted: false,
  elapsed: false,
  paid: false,
  award: null,
  resolvedPaid: false,
  evidenceFilter: "All",
  projectTab: "Milestones",
  version: "Compare",
  notes: "",
});
let model = initial();
const peer = {
  mira: ["Mira Vale", "MV", "Lead & contributor", "0x" + "1".repeat(40)],
  jules: ["Jules Park", "JP", "Contributor", "0x" + "2".repeat(40)],
  rowan: ["Rowan Bell", "RB", "Client · Arbor Press", "0x" + "3".repeat(40)],
  inez: ["Inez Cole", "IC", "Assigned resolver", "0x" + "4".repeat(40)],
};
const records = [
  {
    id: "PR-42",
    title: "Field guide navigation",
    owner: "mira",
    source: "GitHub PR",
    date: "28 Nov · 14:20",
    fact: "Source verified",
    detail:
      "The captured PR author matched Mira’s connected GitHub identity. The client reviews the delivered field guide separately.",
    task: "Field guide prototype",
  },
  {
    id: "EV-18",
    title: "Delivery walkthrough",
    owner: "mira",
    source: "Private upload",
    date: "28 Nov · 10:05",
    fact: "Recorded",
    detail:
      "Mira attached a text walkthrough. Its contents were recorded with the task. Independent source attribution is unavailable.",
    task: "Field guide prototype",
  },
  {
    id: "EV-16",
    title: "Map legend handoff",
    owner: "jules",
    source: "Private upload",
    date: "27 Nov · 16:40",
    fact: "Recorded",
    detail:
      "Jules submitted the map legend checklist. Arbor Press requested a revision to the print contrast. Both accounts belong in the case file.",
    task: "Print legend",
  },
];
const money = (n) =>
  Number(n).toLocaleString("en-US", {
    minimumFractionDigits: 6,
    maximumFractionDigits: 6,
  });
const amount = (n) =>
  `<span class="amount">${money(n)} <small>tUSD8</small></span>`;
const action = (label, cmd, style = "btn") =>
  `<button type="button" class="${style}" data-do="${cmd}">${label}</button>`;
const link = (label, screen, cls = "jump") =>
  `<a class="${cls}" href="?concept=${now.dir}&screen=${screen}" data-go="${screen}">${label}</a>`;
const person = (k) =>
  `<span class="person"><span aria-hidden="true" class="avatar ${k}">${peer[k][1]}</span><span>${peer[k][0]}<small>${peer[k][2]}</small></span></span>`;
const ledgerRow = (left, right) =>
  `<div class="line"><span>${left}</span><strong>${right}</strong></div>`;
const eyebrow = (s) => `<div class="kicker">${s}</div>`;
const technical = (title, html) =>
  `<details><summary>${title}</summary><div class="details-body">${html}</div></details>`;
const art = (caption = true) =>
  `<figure class="art"><canvas role="img" aria-label="${{ studio: "Original layered violet hills beneath a vermilion sun", ledger: "Original engraved green rosette enclosing a landscape", assembly: "Original isometric survey model in slate blue and citron" }[now.dir]}"></canvas>${caption ? `<figcaption>${editions[now.dir].tag}</figcaption>` : ""}</figure>`;
const marStatus = () =>
  model.paid
    ? "Settled"
    : model.elapsed
      ? "Ready to claim"
      : model.accepted
        ? "Challenge window"
        : "Submitted";
const disputed = () =>
  model.resolvedPaid
    ? "Settled"
    : model.award !== null
      ? "Resolved"
      : "Disputed";
const totals = () => {
  const paid = (model.paid ? 3000 : 0) + (model.resolvedPaid ? model.award : 0),
    refund = model.resolvedPaid ? 1800 - model.award : 0;
  return { paid, refund, outstanding: 4800 - paid - refund };
};
const notice = (t) => {
  $("notice").textContent = t;
};
function renderNav() {
  if (now.screen === "dispute")
    return '<a aria-current="page" href="#main">Assigned case</a><a data-go="workspace" href="?screen=workspace">Exit role preview ↗</a>';
  const nav = [
    "workspace",
    "project",
    "agreement",
    "evidence",
    "escrow",
    "client",
    "dispute",
  ];
  return nav
    .map(
      (s, i) =>
        `<a data-go="${s}" href="?concept=${now.dir}&screen=${s}" ${now.screen === s ? 'aria-current="page"' : ""}><span aria-hidden="true" class="nav-icon">${["▦", "◇", "≡", "≣", "◫", "☑", "⚖"][i]}</span>${screens[s]}</a>`,
    )
    .join("");
}
function pageHead(title, sub, over = "Field Atlas / Milestone 01") {
  return `<header class="page-head"><div>${now.screen === "workspace" ? "" : eyebrow(over)}<h1>${title}</h1><p>${sub}</p></div></header>`;
}
const mast = () =>
  `<div class="mast"><span>Northline Studio <b>/</b> ${screens[now.screen]}</span><span class="sim"><i></i> Aevum testnet · Simulation</span></div>`;
function shell(body) {
  const brand = link(
    `<span class="logomark" aria-hidden="true">${editions[now.dir].icon}</span> GuildFlow`,
    now.screen === "dispute" ? "dispute" : "landing",
    "brand",
  );
  if (now.screen === "landing")
    return `<div class="public-page"><div class="public-mast">${brand}<span>Independent team workspace</span>${link("Enter workspace →", "workspace", "jump")}</div><main id="main" tabindex="-1">${body}</main><footer>GuildFlow · Design exploration<span>Aevum testnet simulation · no real value</span></footer></div>`;
  return `<div class="shell"><aside class="navside">${brand}<button class="menutoggle" data-do="menu" aria-controls="navigation" aria-expanded="false">Menu ☰</button><div class="navbody" id="navigation"><div class="guild">${eyebrow("Guild workspace")}<strong>Northline Studio</strong></div><nav aria-label="Workspace">${renderNav()}</nav><div class="navfoot">${link("Visual moodboard ↗", "mood")}<small>Design exploration · v2</small></div></div></aside><div class="body">${mast()}<main id="main" tabindex="-1">${body}</main><footer><span>Northline Studio / Arbor Press</span><span>Synthetic project · no real value</span></footer></div></div>`;
}
function projectCover() {
  return `<section class="cover"><div class="cover-copy">${eyebrow(editions[now.dir].cover)}<h2>Field Atlas<span>.</span></h2><p>A field guide and map system for Arbor Press.</p>${link("Open project ↗", "project", "cover-link")}</div>${art()}</section>`;
}
function queue() {
  if (model.persona === "jules")
    return `<section class="queue"><div class="section-title"><h2>Your next steps</h2><span>Contributor</span></div>${link("<span><strong>Review the handoff amendment</strong><small>Compare M2 and cast an advisory vote.</small></span><b>→</b>", "agreement", "queue-row")}${link("<span><strong>Inspect delivered evidence</strong><small>Check the recorded print legend.</small></span><b>→</b>", "evidence", "queue-row")}</section>`;
  if (model.persona === "rowan")
    return `<section class="queue"><div class="section-title"><h2>Client inbox</h2><span>Arbor Press</span></div>${link(`<span><strong>${model.accepted ? "Check payment status" : "Review Mira’s field guide"}</strong><small>Fixed share · 3,000.000000 tUSD8</small></span><b>→</b>`, model.accepted ? "escrow" : "client", "queue-row")}${link("<span><strong>Read signed commitments</strong><small>Milestone 01 · Agreement v1</small></span><b>→</b>", "agreement", "queue-row")}</section>`;
  const first = model.paid
    ? "View settlement"
    : model.accepted
      ? "Review payment"
      : "Review submission";
  return `<section class="queue"><div class="section-title"><h2>Needs attention</h2><span>Milestone 01</span></div>${link(`<span class="queue-icon" aria-hidden="true">↗</span><span><strong>${first}</strong><small>Mira Vale · ${marStatus()}</small></span><b>→</b>`, model.accepted ? "escrow" : "client", "queue-row")}${link(`<span class="queue-icon violet">≋</span><span><strong>Map legend case</strong><small>Jules Park · ${disputed()}</small></span><b>→</b>`, "dispute", "queue-row")}${link('<span class="queue-icon green">±</span><span><strong>Compare scope change</strong><small>Unfunded handoff · Proposed v2</small></span><b>→</b>', "agreement", "queue-row")}</section>`;
}
function miniLedger() {
  const t = totals();
  return `<section class="fund"><div class="section-title"><h2>Milestone funds</h2>${link("Review ↗", "escrow")}</div>${eyebrow("Funded under agreement v1")}<div class="big-money">${amount(4800)}</div><div class="allocation" aria-label="Mira 3000, Jules 1800"><i></i><i></i></div><div class="split-key"><span>Mira · 62.5%</span><span>Jules · 37.5%</span></div>${ledgerRow("Outstanding", amount(t.outstanding))}${ledgerRow("Paid", amount(t.paid))}${ledgerRow("Refunded", amount(t.refund))}</section>`;
}
function evidenceList(list) {
  return list
    .map(
      (r) =>
        `<button class="record" data-do="record:${r.id}"><span class="file-icon" aria-hidden="true">${r.source === "GitHub PR" ? "⌘" : "▤"}</span><span><strong>${r.title}</strong><small>${r.owner === "mira" ? "Mira Vale" : "Jules Park"} · ${r.source} · ${r.date}</small></span><span class="fact">${r.fact}</span><b>↗</b></button>`,
    )
    .join("");
}
function recent() {
  return `<section class="recent"><div class="section-title"><h2>Latest evidence</h2>${link("View all ↗", "evidence")}</div>${evidenceList(records.slice(0, 2))}</section>`;
}
function workspace() {
  const roleChoices = Object.keys(peer)
    .map(
      (k) =>
        `<option value="${k}" ${(model.persona === "lead" ? "mira" : model.persona) === k ? "selected" : ""}>${{ mira: "Team lead", jules: "Contributor", rowan: "Client", inez: "Resolver" }[k]}</option>`,
    )
    .join("");
  const head = `<div class="desk-heading">${pageHead(editions[now.dir].title, "Sunday, 29 November 2026")}<label class="role-select">Role preview<select id="role-picker">${roleChoices}</select></label></div>`;
  if (now.dir === "ledger")
    return (
      head +
      `<div class="folio"><div>${projectCover()}${recent()}</div><aside>${miniLedger()}${queue()}</aside></div>`
    );
  if (now.dir === "assembly")
    return (
      head +
      `<div class="dispatch">${projectCover()}${queue()}</div><div class="lower">${recent()}${miniLedger()}</div>`
    );
  return (
    head +
    projectCover() +
    `<div class="desk"><div>${queue()}${recent()}</div>${miniLedger()}</div>`
  );
}
function landing() {
  return `<section class="landing">${eyebrow("GuildFlow / Independent teams")}<h1>${editions[now.dir].hero}</h1><p>Agree on the work, collect the evidence and see exactly who gets paid.</p><div class="landing-actions">${action("Walk through setup →", "setup:0", "primary")}${link("Visit sample project", "project")}</div>${art()}</section><div class="steps">${[
    [
      "01",
      "Agree on terms",
      "Review commitments and fixed shares before anyone funds the work.",
    ],
    [
      "02",
      "Show the work",
      "Keep task evidence with its source, owner and submission.",
    ],
    [
      "03",
      "Settle each share",
      "Review one contributor’s work and payment at a time.",
    ],
  ]
    .map(
      ([n, t, b]) => `<section>${eyebrow(n)}<h2>${t}</h2><p>${b}</p></section>`,
    )
    .join("")}</div>`;
}
function tabs(labels, current, prefix) {
  return `<div class="tabs" aria-label="${prefix} options">${labels.map((l) => `<button aria-pressed="${current === l}" data-do="${prefix}:${l}">${l}</button>`).join("")}</div>`;
}
function project() {
  let content;
  if (model.projectTab === "People")
    content = `<div class="people">${Object.keys(peer).map(person).join("")}</div>`;
  else if (model.projectTab === "Tasks")
    content = `${ledgerRow("Field guide prototype", "Mira · Submitted")}${ledgerRow("Print legend", "Jules · In review")}${link("Inspect delivery records ↗", "evidence")}`;
  else
    content = `${ledgerRow("M1 · Field guide & map", "Funded · v1")}${ledgerRow("M2 · Handoff", "Unfunded · proposed change")}${link("Review terms and scope →", "agreement")}`;
  return (
    pageHead(
      "Field Atlas",
      "A field guide and map system for Arbor Press.",
      "Project / Arbor Press",
    ) +
    `<div class="project-band">${art()}<div>${eyebrow("Delivery brief")}<h2>Field guide &amp; map</h2><p>Deliver a navigable guide and a legible two-color print legend. Arbor Press reviews each contributor’s submission individually.</p>${person("rowan")}</div></div><section class="paper">${tabs(["Milestones", "Tasks", "People"], model.projectTab, "projectTab")}${content}</section>`
  );
}
function agreement() {
  const display = model.version;
  return (
    pageHead(
      "Agreement review",
      "Review the proposed handoff against the active commitment.",
    ) +
    `<div class="read-grid"><article class="paper">${eyebrow("Prospective amendment")}<h2>Handoff session</h2>${tabs(["Compare", "Active v1", "Proposed v2"], display, "version")}<div class="diff">${display !== "Proposed v2" ? `<section>${eyebrow("Current · v1")}<h3>Written handoff</h3><p>One written delivery guide for the unfunded second milestone. Budget ${amount(1200)}.</p></section>` : ""}${display !== "Active v1" ? `<section>${eyebrow("Proposed · v2")}<h3>Add a live walkthrough</h3><p>Include one 30-minute team session alongside the guide. M2 budget stays at ${amount(1200)}.</p></section>` : ""}</div>${ledgerRow("M1 · funded and pinned", amount(4800))}<p>Mira’s and Jules’s funded shares, delivery criteria and timers stay fixed under v1.</p>${technical("Binding signatures and timers", `<p>Active v1 signed by Mira, Jules, Rowan and Inez. Proposed v2 has 0 of 4 signatures. Activation requires all four. M1 review 48h · challenge 24h · resolution 72h.</p><p>Simulation · Aevum 44005 · AgreementRegistry fixture. No signature bytes or transaction exist.</p>`)}</article><aside class="paper">${eyebrow("Contributor preview")}${person("jules")}<h2>Advisory vote</h2>${ledgerRow("Support", model.vote ? "2 of 2" : "1 of 2")}<p>${model.vote ? "The proposal has majority support. Collect all four signatures before activation." : "Mira supports the proposal. Jules can add a vote to the discussion."}</p>${action(model.vote ? "Withdraw demo vote" : "Support proposal", "vote", "primary")}</aside></div>`
  );
}
function evidence() {
  const list = records.filter(
    (r) => model.evidenceFilter === "All" || r.fact === model.evidenceFilter,
  );
  return (
    pageHead(
      "Evidence center",
      "Inspect the record, its source and the submission it supports.",
    ) +
    `<div class="read-grid"><section class="paper"><div class="section-title"><h2>Delivery records</h2><span>${list.length} records</span></div>${tabs(["All", "Source verified", "Recorded"], model.evidenceFilter, "evidenceFilter")}${evidenceList(list)}</section><aside class="note">${eyebrow("Reading the record")}<h2>Three separate facts</h2><p><b>Recorded</b> preserves the submitted bytes.</p><p><b>Source verified</b> links a collected account to its contributor.</p><p><b>Accepted</b> records the client’s decision on one submission.</p></aside></div>`
  );
}
function setupStep(step) {
  const steps = [
    [
      "Choose a demo identity",
      person("mira") +
        "<p>The live journey verifies email and binds a wallet with a signed challenge. This walkthrough uses Mira’s synthetic identity.</p>",
      "Continue as Mira",
    ],
    [
      "Create the guild",
      ledgerRow("Guild name", "Northline Studio") +
        ledgerRow("Members", "Mira Vale · Jules Park") +
        "<p>A guild is the team’s home. Private project access is granted separately.</p>",
      "Use this guild",
    ],
    [
      "Set up Field Atlas",
      ledgerRow("Client", "Rowan Bell · Arbor Press") +
        ledgerRow("Contributors", "Mira Vale · Jules Park") +
        ledgerRow("Designated resolver", "Inez Cole") +
        "<p>Milestone 01 covers a navigable field guide and a legible two-color map key.</p>",
      "Review agreement",
    ],
    [
      "Read agreement v1",
      ledgerRow("Mira’s fixed share", amount(3000)) +
        ledgerRow("Jules’s fixed share", amount(1800)) +
        "<p>All four parties must sign the same version. The sample agreement includes a 48-hour review, 24-hour challenge and 72-hour resolution window.</p>",
      "Preview client funding",
    ],
    [
      "Review sample funding",
      person("rowan") +
        ledgerRow("Milestone 01 total", amount(4800)) +
        ledgerRow("Network", "Aevum testnet · simulation") +
        "<p>The example opens with v1 active and both shares funded. No wallet connection or signature is requested.</p>",
      "Open funded example",
    ],
  ];
  const [title, body, cta] = steps[step];
  const content =
    eyebrow("Setup walkthrough · " + (step + 1) + " of 5") +
    body +
    action(cta, step === 4 ? "enter" : "setup:" + (step + 1), "primary");
  if (!$("sheet").open) {
    sheet(title, content);
    return;
  }
  $("sheet-title").textContent = title;
  const top = $("sheet").querySelector(".sheet-top").outerHTML;
  $("sheet").innerHTML =
    top + '<h2 id="sheet-title" tabindex="-1">' + title + "</h2>" + content;
  $("sheet-title").focus();
}
function proof(k) {
  return technical(
    "Wallet and network · " + peer[k][0],
    `<p>Fixed wallet · ${peer[k][0]}</p><code>${peer[k][3]}</code><p>Aevum testnet · chain 44005 · tUSD8 (6 decimals). Demo contract alias GF-ESCROW. Simulated gas cost 0. No network request, receipt, block confirmation or live Merkle proof.</p>`,
  );
}
function escrow() {
  const t = totals();
  return (
    pageHead(
      "Escrow ledger",
      "Field guide & map · Funded milestone · Agreement v1",
    ) +
    `<div class="read-grid"><section class="paper">${eyebrow("Fixed recipient allocations")}<h2>Distribution</h2>${[
      ["mira", 3000, marStatus(), "client"],
      ["jules", 1800, disputed(), "dispute"],
    ]
      .map(
        ([k, n, state, dest]) =>
          `<div class="pay-row">${person(k)}<div>${amount(n)}<small>${state}</small></div>${link("Review ↗", dest)}</div>`,
      )
      .join(
        "",
      )}${proof("mira")}${proof("jules")}<p>Funded = outstanding + paid + refunded. Disputed and claimable shares are included in outstanding until a claim executes.</p></section>${miniLedger()}</div><section class="paper action-strip"><div><h2>Mira’s payment</h2><p>${model.paid ? "Simulation receipt · fixed recipient Mira Vale." : model.elapsed ? "The simulated 24-hour challenge window has elapsed." : model.accepted ? "Acceptance recorded. Wait until the challenge window ends." : "Client acceptance is required for this submitted share."}</p></div>${model.paid ? amount(3000) : model.elapsed ? action("Review fixed payout", "claim", "primary") : model.accepted ? action("Advance demo clock 24h", "advance", "primary") : link("Open client review →", "client", "primary")}</section>`
  );
}
function client() {
  return (
    pageHead("Client acceptance", "Rowan Bell · Client for Arbor Press") +
    `<div class="read-grid"><article class="paper">${eyebrow("Submission for review")}<h2>Field guide prototype</h2><p>The guide must open each region from the contents page and preserve the reader’s location when navigating back.</p>${evidenceList(records.slice(0, 2))}${proof("mira")}</article><aside class="receipt">${eyebrow("Fixed recipient")}${person("mira")}<small>Wallet 0x1111…1111</small><div class="big-money">${amount(3000)}</div>${ledgerRow("Signed version", "v1")}${ledgerRow("State", marStatus())}${ledgerRow("Challenge period", "24 hours")}<p>${model.accepted ? "Acceptance was recorded in this simulation. Inspect the escrow ledger for the next step." : "Acceptance opens the challenge window. The fixed payee receives funds only after a separate claim."}</p>${model.accepted ? link("View payment status →", "escrow", "primary") : action("Review acceptance", "accept", "primary")}</aside></div>`
  );
}
function dispute() {
  return (
    pageHead("Resolution file", "Assigned case · Print legend · Jules Park") +
    `<div class="read-grid"><article class="paper">${eyebrow("Case GF–014")}<h2>Print legend contrast</h2><blockquote>“Two map symbols still read as the same tone in print.”<cite>Rowan Bell · Client statement</cite></blockquote><blockquote>“The delivery includes a revised key and a monochrome proof.”<cite>Jules Park · Contributor statement</cite></blockquote>${evidenceList([records[2]])}${technical("Signed resolution policy", "<p>Resolution window 72 hours. On timeout, the signed 50/50 fallback assigns 900.000000 tUSD8 each to Jules and Rowan. Other tranches continue independently.</p>")}</article><aside class="receipt">${eyebrow("Assigned case only · resolver preview")}${person("inez")}<h2>${disputed()} share</h2><div class="big-money">${amount(1800)}</div>${model.award === null ? `<p>Review both statements before assigning a bounded award. Only Jules’s share is frozen.</p>${action("Review award", "award", "primary")}` : `${ledgerRow("Jules · award", amount(model.award))}${ledgerRow("Rowan · refund", amount(1800 - model.award))}${model.resolvedPaid ? "<p>Split executed · simulated receipt.</p>" : action("Review split payout", "split", "primary")}`}${proof("jules")}${proof("rowan")}</aside></div>`
  );
}
const boardInfo = {
  studio: [
    "Orchard ink",
    "Apricot paper",
    "Lilac ridge",
    "Ember sun",
    "Bricolage Grotesque",
    "Warm project covers, room for the people doing the work.",
  ],
  ledger: [
    "Ledger ink",
    "Book paper",
    "Security sage",
    "Seal green",
    "Instrument Serif",
    "A signed folio with a reading column and a separate money margin.",
  ],
  assembly: [
    "Night ink",
    "Survey blue",
    "Grid steel",
    "Signal citron",
    "Barlow Condensed",
    "A shared dispatch surface organized around the next decision.",
  ],
};
function mood() {
  const b = boardInfo[now.dir];
  return (
    pageHead(editions[now.dir].name, b[5], "Visual direction / Moodboard") +
    `<div class="mood">${art()}<div class="type-card">${eyebrow("Display specimen")}<h2>Aa Gg<br>0123</h2><p>${b[4]}</p></div></div><div class="swatches">${b
      .slice(0, 4)
      .map((l, i) => `<div class="swatch sw${i}"><span>${l}</span></div>`)
      .join(
        "",
      )}</div><section class="paper"><h2>Working components</h2>${person("mira")}${ledgerRow("Fixed share", amount(3000))}${link("Compare the workspace →", "workspace")}</section>`
  );
}
function stateView() {
  const cfg = {
    loading: [
      "Reading project data",
      "Waiting for the simulated read. Financial actions remain unavailable.",
      "Finish demo read",
    ],
    empty: [
      "No records in this view",
      "This fixture contains no matching entries. Open the populated example to review the workflow.",
      "Show sample records",
    ],
    error: [
      "Couldn’t confirm the latest state",
      "The read failed. Review actions are paused until the record is available.",
      "Retry read",
    ],
  }[now.condition];
  return (
    pageHead(screens[now.screen], "Northline Studio · Scenario preview") +
    `<section class="state paper" role="status">${eyebrow("Simulation / " + now.condition)}<div class="state-symbol">${now.condition === "error" ? "!" : now.condition === "loading" ? "···" : "∅"}</div><h2>${cfg[0]}</h2><p>${cfg[1]}</p>${action(cfg[2], "ready", "primary")}</section>`
  );
}
const pages = {
  landing,
  workspace,
  project,
  agreement,
  evidence,
  escrow,
  client,
  dispute,
  mood,
};
function render() {
  document.body.dataset.edition = now.dir;
  document.body.dataset.screen = now.screen;
  $("direction").value = now.dir;
  $("screen").value = now.screen;
  $("condition").value = now.condition;
  let content = now.condition === "ready" ? pages[now.screen]() : stateView();
  if (now.condition === "ready" && ["client", "dispute"].includes(now.screen)) {
    const isClient = now.screen === "client";
    const summary =
      '<div class="mobile-receipt">' +
      eyebrow(
        isClient
          ? "Client review · fixed share"
          : "Resolution · affected share",
      ) +
      "<span>" +
      peer[isClient ? "mira" : "jules"][0] +
      "</span>" +
      amount(isClient ? 3000 : 1800) +
      "</div>";
    content = content.replace(
      '<div class="read-grid">',
      summary + '<div class="read-grid">',
    );
  }
  $("app").innerHTML = shell(content);
  document.querySelectorAll("canvas").forEach((c) => drawPrint(c, now.dir));
  document.title = `${screens[now.screen]} · ${editions[now.dir].name} · GuildFlow`;
}
function address() {
  const p = new URLSearchParams(location.search);
  now.dir = Object.hasOwn(editions, p.get("concept"))
    ? p.get("concept")
    : "studio";
  now.screen = Object.hasOwn(pages, p.get("screen"))
    ? p.get("screen")
    : "workspace";
  now.condition = ["loading", "empty", "error"].includes(p.get("state"))
    ? p.get("state")
    : "ready";
}
function move(change, focus = true) {
  Object.assign(now, change);
  const p = new URLSearchParams({
    concept: now.dir,
    screen: now.screen,
    state: now.condition,
  });
  history.pushState(null, "", "?" + p);
  render();
  if (focus) {
    $("main").focus();
    window.scrollTo(0, 0);
  }
}
let opener;
function sheet(title, body) {
  opener = document.activeElement;
  $("sheet").innerHTML =
    `<div class="sheet-top">${eyebrow("Northline Studio / Simulation")}${action("Close ×", "close", "quiet")}</div><h2 id="sheet-title">${title}</h2>${body}`;
  $("sheet").showModal();
}
$("sheet").addEventListener("close", () => {
  if (opener?.isConnected) opener.focus();
  else $("main").focus();
});
function record(id) {
  const r = records.find((v) => v.id === id);
  sheet(
    r.title,
    `${person(r.owner)}${ledgerRow("Source", r.source)}${ledgerRow("Provenance", r.fact)}${ledgerRow("Task", r.task)}${ledgerRow("Recorded", r.date)}<p>${r.detail}</p>${ledgerRow("Submission acceptance", r.owner === "mira" && model.accepted ? "Accepted by Rowan" : "No acceptance recorded")}${technical("Canonical record and Merkle inclusion", `<p>Synthetic record ${r.id} · batch M1-${r.owner.toUpperCase()}. The fixture represents an anchored submission. There are no real proof bytes, hashes or block receipts. Inclusion alone establishes neither quality nor authorship.</p>`)}`,
  );
}
function finish(msg) {
  $("sheet").close();
  render();
  $("main").focus();
  notice(msg);
}
function command(cmd, button) {
  const [key, value] = cmd.split(":");
  if (["projectTab", "version", "evidenceFilter"].includes(key)) {
    model[key] = value;
    render();
    document.querySelector(`[data-do="${cmd}"]`)?.focus();
    return;
  }
  switch (key) {
    case "setup":
      setupStep(Number(value));
      break;
    case "enter":
      $("sheet").close();
      move({ screen: "workspace" });
      break;
    case "menu": {
      const open = $("navigation").classList.toggle("open");
      button.setAttribute("aria-expanded", String(open));
      break;
    }
    case "close":
      $("sheet").close();
      break;
    case "ready":
      move({ condition: "ready" });
      break;
    case "vote":
      model.vote = !model.vote;
      render();
      document.querySelector('[data-do="vote"]').focus();
      notice("Advisory vote updated");
      break;
    case "record":
      record(value);
      break;
    case "accept":
      if (!model.accepted)
        sheet(
          "Accept Mira’s submission?",
          `${ledgerRow("Client", "Rowan Bell")}${person("mira")}${ledgerRow("Fixed share", amount(3000))}<p>This simulated acceptance starts the 24-hour challenge period. Payment requires a later claim. Jules’s share is independent of this decision.</p>${action("Simulate acceptance", "yesAccept", "primary")}`,
        );
      break;
    case "yesAccept":
      model.accepted = true;
      finish("Acceptance simulated");
      break;
    case "advance":
      if (model.accepted) {
        model.elapsed = true;
        render();
        $("main").focus();
        notice("Demo clock advanced 24 hours");
      }
      break;
    case "claim":
      if (model.elapsed && !model.paid)
        sheet(
          "Confirm fixed payout",
          `${person("mira")}<small>Fixed wallet 0x1111…1111</small>${ledgerRow("Recipient receives", amount(3000))}${proof("mira")}<p>This simulated claim settles Mira’s share. Recipient and amount are fixed. No funds move on a network.</p>${action("Simulate payment", "yesClaim", "primary")}`,
        );
      break;
    case "yesClaim":
      if (model.elapsed && !model.paid) {
        model.paid = true;
        finish("Payment simulated");
      }
      break;
    case "award":
      if (model.award === null)
        sheet(
          "Review resolver award",
          `<p>Inez Cole · Resolver for Jules’s ${amount(1800)} disputed share. The remainder returns to Rowan Bell.</p><label class="award-input">Award to Jules (whole tUSD8 in this demo)<input id="award" type="number" min="0" max="1800" step="1" value="1200"></label><div id="award-preview"></div><p>The decision fixes the split. A separate claim executes it.</p>${action("Simulate resolution", "yesAward", "primary")}`,
        );
      previewAward();
      break;
    case "yesAward": {
      const field = $("award");
      if (
        field.value !== "" &&
        field.reportValidity() &&
        model.award === null
      ) {
        model.award = Number(field.value);
        finish("Resolution simulated");
      }
      break;
    }
    case "split":
      if (model.award !== null && !model.resolvedPaid)
        sheet(
          "Confirm both recipients",
          `${ledgerRow("Jules Park receives", amount(model.award))}${ledgerRow("Rowan Bell receives", amount(1800 - model.award))}<p>The two fixed transfers settle the disputed share together. This action is simulated.</p>${action("Simulate split payment", "yesSplit", "primary")}`,
        );
      break;
    case "yesSplit":
      if (model.award !== null && !model.resolvedPaid) {
        model.resolvedPaid = true;
        finish("Split payment simulated");
      }
      break;
  }
}
function previewAward() {
  const el = $("award");
  if (!el) return;
  el.required = true;
  const valid = el.checkValidity();
  $("award-preview").textContent = valid
    ? `Jules receives ${money(el.value)} tUSD8 · Rowan receives ${money(1800 - Number(el.value))} tUSD8`
    : "Enter a whole amount between 0 and 1,800.";
  document.querySelector('[data-do="yesAward"]').disabled = !valid;
}
document.addEventListener("change", (e) => {
  if (e.target.id !== "role-picker") return;
  if (e.target.value === "inez") {
    move({ screen: "dispute" });
    return;
  }
  model.persona = e.target.value;
  render();
  $("role-picker").focus();
  notice("Role preview updated");
});
document.addEventListener("input", (e) => {
  if (e.target.id === "award") previewAward();
});
document.addEventListener("click", (e) => {
  const el = e.target.closest("[data-go],[data-do]");
  if (!el) return;
  if (el.dataset.go) {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    move({ screen: el.dataset.go, condition: "ready" });
  } else command(el.dataset.do, el);
});
$("screen").innerHTML = Object.entries(screens)
  .map(([k, l]) => `<option value="${k}">${l}</option>`)
  .join("");
$("direction").onchange = (e) => move({ dir: e.target.value }, false);
$("screen").onchange = (e) => move({ screen: e.target.value }, false);
$("condition").onchange = (e) => move({ condition: e.target.value }, false);
$("reset").onclick = () => {
  model = initial();
  move({ condition: "ready" }, false);
  notice("All simulated changes reset");
};
window.onpopstate = () => {
  if ($("sheet").open) $("sheet").close();
  address();
  render();
};
address();
render();
