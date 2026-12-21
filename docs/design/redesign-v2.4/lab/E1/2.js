(() => {
  const scenes = [
    ["From terms to review","Signed|Public PDF","PR #42|Source verified","Acceptance|Pending","Check the delivery against the signed PDF before accepting."],
    ["What still needs review?","Signed|Public PDF","Source verified|PR #42","Pending|1.500000 tUSD8","Source verification leaves acceptance to the client."],
    ["Find your first review","Project|Northstar launch","Milestone|M1","Delivery|PR #42","Open the evidence and compare it with Delivery · v2."],
    ["Read the agreement","Version|Delivery · v2","Signed|Public PDF","Proposed|CSV","The CSV proposal leaves signed terms unchanged."],
    ["Trace PR #42","Source|Verified","Inclusion|Unknown","Acceptance|Pending","Inspect the batch proof separately from the client decision."],
    ["Where AI stops","Source|Conversation","AI role|Summarize","Human role|Sign terms","Check suggestions against the original conversation. AI cannot sign or release funds."],
    ["Check the scope","Public PDF|Signed","CSV|Proposed","Active terms|Delivery · v2","A vote cannot amend the funded agreement."],
    ["Who decides?","Contributor|Submit work","Client|Review delivery","Resolver|Handle disputes","Check the assigned role before acting on M1."],
    ["Follow the funding","Funded|3.000000 tUSD8","Paid|1.200000 tUSD8","Outstanding|1.800000 tUSD8","Refunded 0.000000 tUSD8. Outstanding includes disputes."],
    ["Reconcile settlement","Pending|1.500000 tUSD8","Disputed|0.300000 tUSD8","Outstanding|1.800000 tUSD8","The disputed share is already included in outstanding funds."],
    ["Before acceptance","Milestone|M1","Review details|Missing","Next step|Refresh","Wait for the review details before acceptance. Missing data does not mean zero."]
  ]
  const id = Number(new URLSearchParams(location.search).get("scene"))
  const [title,...facts] = scenes[id] || scenes[0]
  const result = facts.pop()
  const style = document.createElement("style")
  style.textContent = `
    body{margin:0;background:#f7f6ef;color:#192a27;font:15px DM,Arial,sans-serif}
    main{max-width:1056px;margin:auto;padding:clamp(12px,3vw,32px)}
    header,article,footer,section{display:flex;align-items:center;justify-content:space-between;gap:8px}
    header,footer{background:#102f29;color:white;padding:14px 16px}
    header strong{display:flex;gap:8px;align-items:center;font-size:19px}
    small{font:12px monospace;letter-spacing:.04em}
    aside{padding:16px 0;border-bottom:2px solid;display:flex;justify-content:space-between;font-size:14px}
    section{display:block;background:#c9e1d4;padding:16px clamp(10px,3vw,32px)}
    h1{font:normal clamp(32px,4.5vw,56px)/1.04 Georgia;letter-spacing:-.05em;margin:0 0 18px}
    article{display:grid;align-items:center;position:relative;grid-template-columns:clamp(62px,16vw,144px) 1fr;gap:12px;font-variant-numeric:tabular-nums;min-height:76px}
    article+article:before{content:"";position:absolute;left:clamp(31px,8vw,72px);height:36px;top:-18px;border-left:1px dashed}
    .plate{position:relative;width:100%;fill:#fffdf5;overflow:visible}
    article span{position:relative;display:flex;align-items:center;justify-content:space-between;gap:6px;grid-column:2/-1;background:#fffdf5;border-bottom:2px solid #102f29;padding:14px 12px}
    article span:before{top:50%;left:12px;content:"";position:absolute;margin-left:-24px;width:12px;border-bottom:1px solid}
    article b{text-align:right}
    article.active .plate{fill:#dfff59;transform:translateY(-4px)}
    article.active span{background:#dfff59;transform:translateY(-4px);box-shadow:0 4px #102f29}
    @media(prefers-reduced-motion:no-preference){
      .plate,article span{transition:transform .18s ease-out}
    }    footer{gap:20px;justify-content:start}
    button{background:#dfff59;border:none;color:#102f29;font:700 15px DM,Arial;min-height:46px;padding:0 18px;cursor:pointer;white-space:nowrap}
    button:focus-visible{outline:3px solid white;outline-offset:4px}
    p{margin:0;line-height:1.45}
    .done p{color:#dfff59}
    @media(max-width:650px){
      article{font-size:14px;min-height:68px}
      article span{padding:12px 6px}
      article span:before{margin-left:-24px}
      footer{align-items:start;flex-direction:column;gap:12px}
      aside{font-size:13px}
      button{width:100%}
    }
    @media(max-width:360px){
      article span{display:grid;gap:2px}
      article b{text-align:left}
    }
  `
  document.head.append(style)
  const main = document.querySelector("main")
  main.innerHTML = `
    <header><strong><svg width="26" height="26" aria-hidden="true" fill="#dfff59"><path d="M0 7 13 0 26 7 13 14ZM0 10 12 17V26L0 19ZM26 10 14 17V26L26 19Z"/></svg>GuildFlow</strong><small>Testnet · Demo</small></header>
    <aside><b>Northstar launch</b>Delivery · v2</aside>
    <section><div><h1>${title}</h1>${facts.map((fact,i)=>{
      const [label,value]=fact.split("|")
      return `<article>
        <svg class="plate" aria-hidden="true" viewBox="0 0 120 64" stroke="#102f29">
          <defs><pattern id="lines${i}" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(32)"><path d="M0 0V4"/></pattern></defs>
          <path fill="#102f29" d="M0 29v6l60 29 60-29v-6Z"/>
          <path d="M0 29 60 0 120 29 60 58Z"/>
          <path fill="url(#lines${i})" fill-rule="evenodd" d="M0 29 60 0 120 29 60 58ZM18 29 60 9 102 29 60 49Z"/>
          <text x="60" y="37" font-family="monospace" font-size="23" text-anchor="middle" fill="#102f29">0${i+1}</text>
        </svg>
        <span>${label}<b>${value}</b></span>
      </article>`
    }).join("")}</div></section>
    <footer><button data-demo>▶ Trace steps</button><p>${result}</p></footer>`
  const button = main.querySelector("button")
  const rows = [...main.querySelectorAll("article")]
  const reduced = matchMedia("(prefers-reduced-motion: reduce)")
  let timer
  function show(step) {
    clearTimeout(timer)
    rows.forEach((row,i)=>row.classList.toggle("active",i===step))
    const done = step===2
    main.classList.toggle("done",done)
    button.textContent = done ? "↻ Replay steps" : "↻ Restart steps"
    if(!done) timer=setTimeout(()=>show(step+1),1000)
  }
  button.onclick = () => show(reduced.matches ? 2 : 0)
  reduced.onchange = () => {
    if(reduced.matches && timer) show(2)
  }
})()
