(() => {
  const main = document.querySelector('main')
  const style = document.createElement('style')
  style.textContent = `
    *{box-sizing:border-box}
    body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.35 DM,Arial,sans-serif;font-variant-numeric:tabular-nums}
    header,.row,button{display:flex;align-items:center;justify-content:space-between;gap:6px}
    header{background:#1b2c29;color:white;padding:10px max(16px,(100% - 1060px)/2)}
    header b{display:flex;align-items:center;gap:7px;font-size:19px;letter-spacing:-.8px}
    small{font:11px/1.35 monospace}
    header small{text-align:right;color:#dfff59}
    article{width:min(1060px,100% - 32px);margin:clamp(14px,3vw,44px) auto}
    h1{font:clamp(32px,5vw,62px)/1.07 Georgia;letter-spacing:-.045em;margin:4px 0 14px}
    section{display:grid;gap:16px}
    figure{margin:0;background:#1b2c29;color:white;padding:clamp(14px,3vw,32px)}
    strong{font-size:clamp(21px,3vw,32px);letter-spacing:-.04em}
    .chart{display:grid;grid-template-columns:repeat(10,1fr);gap:3px;margin:12px 0 4px}
    i{display:inline-block;width:11px;height:11px;border:1px solid #a8c1b7;margin-right:7px}
    .chart i{width:100%;height:clamp(36px,6vw,76px);margin:0;border:0}
    .paid{background:#dfff59;border-color:#dfff59}
    .pending{background:#a4cbbd}
    .case{background:repeating-linear-gradient(120deg,#ffda94 0 3px,#824413 3px 5px);border-color:#ffda94}
    .bracket{margin-left:40%;text-align:center;padding-top:7px;position:relative;color:#fff}
    .bracket:before{content:'';position:absolute;inset:0 0 auto;height:6px;border:1px solid #a4cbbd;border-top:0}
    .bracket b{display:block;color:#dfff59;font-size:20px}
    .ledger{margin-top:10px;border-top:1px solid #617670;padding-top:7px}
    .ledger .row{padding:2px 0}
    aside{border-top:3px solid;padding-top:8px}
    h2{font-size:22px;letter-spacing:-.04em;margin:0 0 8px}
    aside .row{padding:6px 0;border-top:1px solid #bdc8be;flex-wrap:wrap}
    .proposal{border-bottom:1px dashed}
    button{font:inherit;font-weight:bold;border:1px solid;color:#192a27;background:#dfff59;margin-top:10px;padding:10px 14px;width:100%;min-height:46px;cursor:pointer}
    button:focus-visible{outline:3px solid #145944;outline-offset:3px}
    button:hover{background:#c8e749}
    #review{padding:12px;background:#ffefcd;border-left:3px solid #984700}
    code{display:block;overflow-wrap:anywhere;margin:4px 0 8px}
    @media(min-width:720px){section{grid-template-columns:1.1fr 1fr;gap:clamp(20px,4vw,52px)}aside .row{padding:14px 0}h2{margin:10px 0 20px;font-size:28px}button{margin-top:24px}}
    .bracket{font-size:14px;line-height:1.25}
    .bracket b{display:inline;font-size:15px}
    .bracket small{display:block;margin-top:3px}
    .chart{margin-top:8px;gap:2px}
    .chart i{height:clamp(26px,4vw,56px)}
    .ledger{margin-top:8px;padding-top:6px}
    .scale{float:left;margin-top:10px;color:#c5e5db}
    .scale small{display:block}
    aside .proof{border-top:2px solid #192a27}
    aside .row b{font-weight:500}
    aside .row span{font-weight:700}
    figure{align-self:start}
    @media(max-width:719px){
      article{margin:12px auto}
      h1{margin:2px 0 10px}
      h2{margin:0 0 5px;font-size:19px}
      section{gap:12px}
      aside .row{padding:4px 0}
      button{margin-top:8px}
      figure{padding:12px 14px}
    }
    @media(max-width:360px){
      header small{max-width:108px}
      aside .row{font-size:14px}
      .bracket{font-size:13px}
      .bracket b{font-size:14px}
    }
  `
  document.head.append(style)
  main.innerHTML = `
    <header><b><svg aria-hidden="true" viewBox="0 0 26 26" width="25" fill="#dfff59"><path d="M13 0 26 7 13 14 0 7ZM0 10l12 6v10L0 20ZM26 10l-12 6v10l12-6Z"/></svg>GuildFlow</b><small>Testnet · No real value</small></header>
    <article><small>SYNTHETIC PROJECT</small><h1>Northstar launch</h1>
    <section>
      <aside><h2>Delivery · v2</h2>
        <div class="row"><b>Public PDF</b><span>Signed</span></div>
        <div class="row"><b>CSV</b><span class="proposal">Proposed</span></div>
        <div class="row proof"><b>PR #42</b><span>Source verified</span></div>
        <div class="row"><b>Inclusion</b><span>Unknown</span></div>
        <div class="row"><b>Acceptance</b><span>Pending</span></div>
        <button data-demo aria-expanded="false" aria-controls="review">Review allocation<span aria-hidden="true">+</span></button>
        <div id="review" hidden><b>M1 · Payee</b><code>0x4444444444444444444444444444444444444444</code>Missing review details. Refresh before acceptance.</div>
      </aside>
      <figure aria-label="Funding breakdown in tUSD8">
        <div class="row"><b>Funded</b><span><strong>3.000000</strong> tUSD8</span></div>
        <div class="chart" aria-hidden="true">${['paid','pending','case'].map((name,n)=>('<i class="'+name+'"></i>').repeat([4,5,1][n])).join('')}</div>
        <div class="scale"><small>1 division</small><small>0.300000 tUSD8</small></div><div class="bracket">Outstanding <b>1.800000</b><small>Pending + disputed</small></div>
        <div class="ledger">${[['paid','Paid','1.200000'],['pending','Pending','1.500000'],['case','Disputed','0.300000'],['','Refunded','0.000000']].map(([key,label,value])=>`<div class="row"><span><i class="${key}"></i>${label}</span><b>${value}</b></div>`).join('')}</div>
      </figure>
    </section></article>`
  const button = main.querySelector('button')
  const review = main.querySelector('#review')
  button.onclick = () => {
    review.hidden = !review.hidden
    button.setAttribute('aria-expanded', String(!review.hidden))
    button.lastElementChild.textContent = review.hidden ? '+' : '−'
    if (!review.hidden) review.scrollIntoView({block:'nearest'})
  }
})()
