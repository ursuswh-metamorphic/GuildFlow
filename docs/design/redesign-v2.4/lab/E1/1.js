(() => {
  const scenes = [
    ["From terms to review","Signed|Public PDF","Submitted|PR #42","Acceptance|Pending","Check the delivery against the signed PDF before accepting."],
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
    section{background:#c9e1d4;padding:24px;display:grid;grid-template-columns:1fr 32%;gap:24px}
    h1{font:normal clamp(32px,4.5vw,56px)/1 Georgia;letter-spacing:-.05em;margin:0 0 24px}
    article{border-top:1px solid #7d9d8c;padding:15px 6px;font-variant-numeric:tabular-nums}
    article b{text-align:right}
    article span{display:flex;align-items:center;gap:10px}
    i{font:12px monospace;background:#102f29;color:white;padding:4px}
    svg.stack{width:100%;overflow:visible}
    footer{gap:20px;justify-content:start}
    button{background:#dfff59;border:none;color:#102f29;font:700 15px DM,Arial;min-height:46px;padding:0 18px;cursor:pointer;white-space:nowrap}
    button:focus-visible{outline:3px solid white;outline-offset:4px}
    p{margin:0;line-height:1.45}
    .done p{color:#dfff59}
    .done article:last-child{background:#dfff59}
    @media(max-width:650px){
      section{padding:16px;grid-template-columns:1fr 31%;gap:12px}
      section>div{display:contents}
      h1{grid-column:1;margin:0}
      .stack{grid-column:2;grid-row:1}
      article{grid-column:1/-1;font-size:14px;padding:12px 0}
      footer{align-items:start;flex-direction:column;gap:12px}
      article span{gap:6px}
      aside{font-size:13px}
    }
  `
  document.head.append(style)
  const main = document.querySelector("main")
  main.innerHTML = `
    <header><strong><svg width="26" height="26" aria-hidden="true" fill="#dfff59"><path d="M0 7 13 0 26 7 13 14ZM0 10 12 17V26L0 19ZM26 10 14 17V26L26 19Z"/></svg>GuildFlow</strong><small>Testnet · Demo</small></header>
    <aside><b>Northstar launch</b>Delivery · v2</aside>
    <section><div><h1>${title}</h1>${facts.map((fact,i)=>{
      const [label,value]=fact.split("|")
      return `<article><span><i>0${i+1}</i>${label}</span><b>${value}</b></article>`
    }).join("")}</div>
    <svg class="stack" aria-hidden="true" viewBox="0 0 220 210" stroke="#102f29">
      <defs><pattern id="lines" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(32)"><path d="M0 0V4"/></pattern></defs>
      <path d="M10 52V152M210 52V152" stroke-dasharray="2 3"/>
      ${[2,1,0].map(i=>`<g transform="translate(0 ${i*49})"><g class="plate" fill="${i===1?'#dfff59':'#fffdf5'}">
      <path fill="#102f29" d="M10 52v9l100 49 100-49v-9Z"/>
      <path d="M10 52 110 3 210 52 110 101Z"/>
      <path fill="url(#lines)" fill-rule="evenodd" d="M10 52 110 3 210 52 110 101ZM39 52 110 17 181 52 110 87Z"/>
      <path fill="none" stroke-width="4" d="M58 52 110 27 162 52 110 77Z"/>
      <text x="110" y="59" font-family="monospace" font-size="20" text-anchor="middle" fill="#102f29">0${i+1}</text></g></g>`).join("")}
    </svg></section>
    <footer><button data-demo>▶ Trace steps</button><p>${result}</p></footer>`
  const button = main.querySelector("button")
  const plates = [...main.querySelectorAll(".plate")].reverse()
  button.onclick = () => {
    main.getAnimations({subtree:true}).forEach(a=>a.cancel())
    main.classList.remove("done")
    const finish = () => {
      main.classList.add("done")
      button.textContent = "↻ Replay steps"
    }
    if(matchMedia("(prefers-reduced-motion: reduce)").matches) return finish()
    button.textContent = "↻ Restart steps"
    main.querySelectorAll("article").forEach((row,i)=>{
      const timing = {delay:i*950,duration:1100,easing:"ease-in-out"}
      plates[i].animate([{transform:"translateY(0)"},{transform:"translateY(-10px)",fill:"#dfff59",offset:.35},{transform:"translateY(0)"}],timing)
      const pulse = row.animate([{background:"transparent"},{background:"#dfff59",offset:.25},{background:"#dfff59",offset:.7},{background:"transparent"}],timing)
      if(i===2) pulse.onfinish = finish
    })
  }
})()
