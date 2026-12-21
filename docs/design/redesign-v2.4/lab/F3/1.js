(() => {
  const css = document.createElement('style')
  css.textContent = `
  *{box-sizing:border-box}
  body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.4 DM,Arial,sans-serif}
  header,aside{background:#112f29;color:#fff}
  header div,article{max-width:1184px;margin:auto;padding:0 clamp(16px,4vw,32px)}
  header div,section,dl div,button{display:flex;align-items:center;justify-content:space-between;gap:8px}
  header div{height:56px;font-size:21px;letter-spacing:-1px}
  header b{display:flex;align-items:center;gap:9px}
  small{font:600 12px/1.4 monospace;text-transform:uppercase;letter-spacing:.07em}
  header small,aside small{color:#dfff59}
  section{padding:clamp(16px,4vw,52px) 0;border-bottom:3px solid}
  h1,h2,dl,dd,p{margin:0}
  h1,h2{font:normal clamp(31px,6.4vw,80px)/1.06 Georgia,serif;letter-spacing:-.045em}
  h2{font-size:clamp(26px,3vw,40px);margin-bottom:12px}
  section svg{width:clamp(36px,9vw,104px);flex:none}
  .spread{display:grid;grid-template-columns:1.1fr 1fr;gap:5vw;padding:32px 0}
  dl div{padding:10px 0;border-bottom:1px solid #80968e75}
  dd{font-weight:650;text-align:right;font-variant-numeric:tabular-nums}
  .proof{margin-top:24px}
  button{background:#145944;color:white;font:700 16px DM,Arial,sans-serif;min-height:48px;border:0;padding:0 16px;width:100%;margin:24px 0 0;cursor:pointer}
  button:hover,button[aria-expanded=true]{background:#112f29;color:#dfff59}
  button:focus-visible{outline:3px solid #145944;outline-offset:3px}
  button:after{content:'+';font:24px Arial}
  button[aria-expanded=true]:after{content:'−'}
  #allocation{background:#cbe3d6;padding:12px;overflow-wrap:anywhere}
  code{display:block;margin:6px 0;font-size:14px}
  aside{padding:clamp(16px,3vw,36px);align-self:start}
  aside p{font-size:clamp(32px,4vw,54px);font-weight:650;letter-spacing:-.045em;line-height:1.2}
  aside span{font-size:15px;letter-spacing:0}
  aside dl{margin-top:16px}
  aside dl div:nth-child(3){border-top:1px solid #fff;margin-top:14px}
  .dispute:before{content:'';display:inline-block;width:12px;height:12px;margin-right:8px;background:repeating-linear-gradient(-55deg,#ffbf65 0 3px,transparent 3px 5px)}
  @media(max-width:690px){
    header div{height:46px;font-size:19px}
    .spread{grid-template-columns:100%;gap:16px;padding:14px 0}
    dl div{padding:5px 0}
    h2{margin-bottom:4px}
    .proof,button{margin-top:12px}
    aside dl,aside dl div:nth-child(3){margin-top:6px}
    aside dl div:last-child{border:0;padding-bottom:0}
  }`
  document.head.append(css)
  const root = document.querySelector('main')
  root.innerHTML = `
  <header><div><b><svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true"><path fill="#dfff59" d="M0 7 14 0 28 7 14 14ZM0 10 12.5 16.5V28L0 21.5ZM28 10 15.5 16.5V28L28 21.5Z"/></svg>GuildFlow</b><small>Testnet</small></div></header>
  <article>
    <section><h1>Northstar launch</h1>
      <svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="35" fill="none" stroke="currentColor" stroke-dasharray="1 3"/>
      <path fill="currentColor" d="M50 0 60 39 100 50 60 61 50 100 40 61 0 50 40 39Z"/>
      <path fill="#dfff59" d="M50 7V50L41 40ZM93 50H50L60 41ZM50 93V50L59 60ZM7 50H50L40 59Z"/></svg>
    </section>
    <div class="spread">
      <div><h2>Delivery · v2</h2>
        <dl><div><dt>Signed</dt><dd>Public PDF</dd></div><div><dt>Proposed</dt><dd>CSV</dd></div></dl>
        <dl class="proof"><div><dt>PR #42</dt><dd>Source verified</dd></div><div><dt>Inclusion</dt><dd>Unknown</dd></div><div><dt>Acceptance</dt><dd>Pending</dd></div></dl>
        <button type="button" data-demo aria-controls="allocation" aria-expanded="false">Review allocation</button>
        <div id="allocation" hidden><b>M1 · Payee</b><code>0x4444444444444444444444444444444444444444</code>Missing review details. Refresh before acceptance.</div>
      </div>
      <aside aria-label="Funds in tUSD8"><small>Outstanding</small><p>1.800000 <span>tUSD8</span></p>
        <dl><div><dt>Pending</dt><dd>1.500000</dd></div><div><dt class="dispute">Disputed</dt><dd>0.300000</dd></div>

        <div><dt>Funded</dt><dd>3.000000</dd></div><div><dt>Paid</dt><dd>1.200000</dd></div><div><dt>Refunded</dt><dd>0.000000</dd></div></dl>
      </aside>
    </div>
  </article>`
  const action = root.querySelector('[data-demo]')
  const details = root.querySelector('#allocation')
  action.onclick = () => {
    details.hidden = !details.hidden
    action.setAttribute('aria-expanded', String(!details.hidden))
  }
})()
