(() => {
  const style = document.createElement('style')
  style.textContent = `
    *{box-sizing:border-box}
    body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.4 DM,Arial,sans-serif;font-variant-numeric:tabular-nums}
    main{--g:clamp(16px,4vw,48px);max-width:1240px;margin:auto;padding:0 var(--g)}
    header,.line,dl,button{display:flex;align-items:center;justify-content:space-between;gap:8px}
    header{background:#1b2c29;color:#f7f6ef;margin:0 calc(-1 * var(--g));padding:12px var(--g)}
    header b{display:flex;align-items:center;gap:8px;font-size:19px;letter-spacing:-.05em}
    header small{font:600 14px DM,Arial,sans-serif}
    h1{font:normal clamp(35px,6.6vw,84px)/1.08 Georgia,serif;letter-spacing:-.055em;margin:clamp(12px,3vw,36px) 0}
    article{display:grid;gap:var(--g);align-items:start}
    section{border-top:3px solid;padding-top:12px}
    h2{margin:0;font-size:clamp(22px,3vw,32px);letter-spacing:-.04em}
    dl{margin:0;border-bottom:1px solid #bdc9bd;padding:5px 0}
    dd{margin:0;font-weight:650}
    .proof{margin-top:12px;color:#145944;border-bottom:1px solid #bdc9bd;padding-bottom:5px}
    button{width:100%;min-height:48px;padding:12px 16px;color:#dfff59;background:#1b2c29;border:0;font:700 16px DM,Arial,sans-serif;cursor:pointer;margin-top:16px}
    button:hover{background:#145944}
    button:focus-visible{outline:3px solid #145944;outline-offset:3px}
    button:after{content:'+';font:22px/1 monospace}
    button[aria-expanded=true]:after{content:'−'}
    #review{padding:10px 12px;background:#ffefcc}
    code{display:block;overflow-wrap:anywhere;margin:4px 0;font-size:13px}
    aside{background:#cae1d4;border-top:3px solid;padding:12px 16px}
    aside dl{padding:3px 0;border:none}
    aside dd{white-space:nowrap;font-size:16px}
    aside span{display:inline-block;font-size:13px;font-weight:500;margin-left:6px}
    .due{display:block;padding:0}
    .due dt{font-size:17px;font-weight:700}
    .due dd{font-size:clamp(32px,6vw,52px);letter-spacing:-.04em;line-height:1.1}
    .due span{font-size:16px;letter-spacing:0;font-weight:700}
    .parts{border-left:2px solid #145944;padding-left:10px;margin:8px 0}
    .history{padding-top:6px;border-top:1px solid #729286}
    .stripe:before{content:"";display:inline-block;width:12px;height:12px;margin-right:6px;background:repeating-linear-gradient(120deg,#ffefcc 0 3px,#924409 3px 5px)}
    @media(min-width:740px){
      article{grid-template-columns:1fr 1fr}
      dl{padding:12px 0}
      .proof,button{margin-top:24px}
      section{min-width:0}
      aside{padding:20px clamp(16px,2.5vw,32px)}
      aside dl{padding:8px 0}
      aside dd{font-size:19px}
      .parts{margin:16px 0}
      .history{padding-top:12px}
    }
    @media(max-width:739px){main{max-width:540px}}
  `
  document.head.append(style)
  const root = document.querySelector('main')
  root.innerHTML = `
    <header><b><svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="#dfff59"><path d="M1 6 12 0 23 6 12 12ZM1 8 11 14V24L1 18ZM23 8 13 14V24L23 18Z"/></svg>GuildFlow</b><small>Testnet</small></header>
    <h1>Northstar launch</h1>
    <article>
      <section>
        <h2>Delivery · v2</h2>
        <dl><dt>Signed</dt><dd>Public PDF</dd></dl>
        <dl><dt>Proposed</dt><dd>CSV</dd></dl>
        <div class="proof line"><b>PR #42</b><b>Source verified</b></div>
        <dl><dt>Inclusion</dt><dd>Unknown</dd></dl>
        <dl><dt>Acceptance</dt><dd>Pending</dd></dl>
        <button type="button" data-demo aria-expanded="false" aria-controls="review">Review allocation</button>
        <div id="review" hidden><b>M1 · Payee</b><code>0x4444444444444444444444444444444444444444</code>Missing review details. Refresh before acceptance.</div>
      </section>
      <aside aria-label="Funds in tUSD8">
        <dl class="due"><dt>Outstanding</dt><dd>1.800000 <span>tUSD8</span></dd></dl>
        <div class="parts">
          <dl><dt>Pending</dt><dd>1.500000 <span>tUSD8</span></dd></dl>
          <dl><dt class="stripe">Disputed</dt><dd>0.300000 <span>tUSD8</span></dd></dl>
        </div>
        <div class="history">
          <dl><dt>Funded</dt><dd>3.000000 <span>tUSD8</span></dd></dl>
          <dl><dt>Paid</dt><dd>1.200000 <span>tUSD8</span></dd></dl>
          <dl><dt>Refunded</dt><dd>0.000000 <span>tUSD8</span></dd></dl>
        </div>
      </aside>
    </article>`
  const trigger = root.querySelector('[data-demo]')
  const review = root.querySelector('#review')
  trigger.onclick = () => {
    review.hidden = !review.hidden
    trigger.setAttribute('aria-expanded', String(!review.hidden))
  }
})()
