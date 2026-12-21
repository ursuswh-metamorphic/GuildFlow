(() => {
  const style = document.createElement('style')
  style.textContent = `
    *{box-sizing:border-box}
    body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.4 DM,Arial,sans-serif;font-variant-numeric:tabular-nums}
    main{--g:clamp(16px,4vw,48px);max-width:1240px;margin:auto;padding:0 var(--g)}
    header,.line,dl,button{display:flex;align-items:center;justify-content:space-between;gap:8px}
    header{background:#1b2c29;color:#f7f6ef;margin:0 calc(-1 * var(--g));padding:12px var(--g)}
    header b{display:flex;align-items:center;gap:8px;font-size:19px;letter-spacing:-.05em}
    small{font:600 11px/1.4 monospace;letter-spacing:.075em;text-transform:uppercase}
    h1{font:normal clamp(35px,6.6vw,84px)/1.08 Georgia,serif;letter-spacing:-.055em;margin:var(--g) 0}
    article{display:grid;gap:var(--g);align-items:start}
    section{border-top:3px solid;padding-top:12px}
    h2{margin:0;font-size:clamp(22px,3vw,32px);letter-spacing:-.04em}
    dl{margin:0;border-bottom:1px solid #bdc9bd;padding:6px 0}
    dd{margin:0;font-weight:650}
    .proof{margin-top:16px;color:#145944}
    button{width:100%;min-height:48px;padding:12px 16px;color:#dfff59;background:#1b2c29;border:0;font:700 16px DM,Arial,sans-serif;cursor:pointer;margin-top:16px}
    button:hover{background:#145944}
    button:focus-visible{outline:3px solid #145944;outline-offset:3px}
    button:after{content:'+';font:22px/1 monospace}
    button[aria-expanded=true]:after{content:'−'}
    #review{padding:12px 16px;background:#ffefcc}
    code{display:block;overflow-wrap:anywhere;margin:4px 0;font-size:13px}
    aside{padding:clamp(16px,3vw,32px);background:#cae1d4}
    aside dl{border-color:#9bb7a8}
    aside dd{font-size:17px}
    .due{margin-top:12px;border-top:2px solid;padding-top:12px}
    strong{display:block;font-size:clamp(32px,4vw,48px);letter-spacing:-.035em;line-height:1.15}
    .part{padding-left:12px;border-left:2px solid #145944;border-bottom:none;padding-block:3px}
    .part:first-of-type{margin-top:8px}
    .stripe:before{content:"";display:inline-block;width:12px;height:12px;margin-right:6px;background:repeating-linear-gradient(120deg,#ffefcc 0 3px,#924409 3px 5px)}
    @media(min-width:740px){article{grid-template-columns:1fr 1fr}dl{padding:12px 0}.proof,button{margin-top:28px}section{min-width:0}}
    @media(max-width:739px){main{max-width:540px}aside dl{padding-block:3px}.due{display:flex;justify-content:space-between;align-items:center;padding-top:8px;margin:8px 0}strong{font-size:24px}}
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
        <div class="proof line"><b>PR #42</b><small>Source verified</small></div>
        <dl><dt>Inclusion</dt><dd>Unknown</dd></dl>
        <dl><dt>Acceptance</dt><dd>Pending</dd></dl>
        <button type="button" data-demo aria-expanded="false" aria-controls="review">Review allocation</button>
        <div id="review" hidden><b>M1 · Payee</b><code>0x4444444444444444444444444444444444444444</code>Missing review details. Refresh before acceptance.</div>
      </section>
      <aside aria-label="Funds in tUSD8">
        <div class="line"><h2>Funds</h2><b>tUSD8</b></div>
        <dl><dt>Funded</dt><dd>3.000000</dd></dl>
        <dl><dt>Paid</dt><dd>1.200000</dd></dl>
        <dl><dt>Refunded</dt><dd>0.000000</dd></dl>
        <div class="due"><small>Outstanding</small><strong>1.800000</strong></div>
        <div><dl class="part"><dt>Pending</dt><dd>1.500000</dd></dl>
        <dl class="part"><dt class="stripe">Disputed</dt><dd>0.300000</dd></dl></div>
      </aside>
    </article>`
  const trigger = root.querySelector('[data-demo]')
  const review = root.querySelector('#review')
  trigger.onclick = () => {
    review.hidden = !review.hidden
    trigger.setAttribute('aria-expanded', String(!review.hidden))
  }
})()
