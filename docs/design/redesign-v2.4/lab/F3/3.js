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
  small{font:700 15px/1.4 DM,Arial,sans-serif;letter-spacing:0}
  header small,aside small{color:#dfff59}
  section{padding:clamp(12px,3.2vw,48px) 0;border-bottom:3px solid}
  h1,h2,dl,dd,p{margin:0}
  h1,h2{font:normal clamp(31px,6.4vw,80px)/1.06 Georgia,serif;letter-spacing:-.045em}
  h2{font:700 clamp(22px,2.5vw,32px)/1.2 DM,Arial,sans-serif;letter-spacing:-.035em;margin-bottom:12px}
  section svg{width:clamp(36px,9vw,104px);flex:none}
  .spread{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:clamp(24px,3vw,44px);padding:28px 0}
  dl div{padding:10px 0;border-bottom:1px solid #80968e75}
  dd{font-weight:650;text-align:right;font-variant-numeric:tabular-nums}
  .proof{margin-top:24px}
  button{background:#145944;color:white;font:700 16px DM,Arial,sans-serif;min-height:48px;border:0;padding:0 16px;width:100%;margin:24px 0 0;cursor:pointer}
  button:hover,button[aria-expanded=true]{background:#112f29;color:#dfff59}
  button:focus-visible{outline:3px solid #145944;outline-offset:3px}
  button:after{content:'+';font:24px Arial}
  button[aria-expanded=true]:after{content:'−'}
  #allocation{border:1px solid #112f29;border-top:0;background:#fffef8;overflow-wrap:anywhere}
  .warning{padding:10px 12px;border-left:5px solid #935100;background:#ffedc9;color:#4a2a00}
  .warning strong{display:block;font-size:17px;letter-spacing:-.02em}
  .receipt{padding:10px 16px}
  .receipt code{user-select:all;margin:4px 0 0;line-height:1.45}
  .proof div:first-child{color:#145944}
  aside dl div:nth-child(-n+2){padding-left:12px;border-left:2px solid #80968e}
  aside dl div:nth-child(2),aside dl div:last-child{border-bottom:0}
  aside dl div:nth-child(n+3) dd{font-weight:500}
  aside p{font-variant-numeric:tabular-nums;display:flex;gap:12px;align-items:baseline;flex-wrap:wrap}
  aside small{font-size:17px}
  .terms dt{padding-left:10px;border-left:3px solid #145944}
  .terms div+div dt{border-left:3px dotted #536661}
  .portion{display:grid;grid-template-columns:5fr 1fr;gap:2px;height:12px;margin-top:12px}
  .portion:before,.portion:after,.pending:before{content:'';background:#dfff59}
  .pending:before{display:inline-block;width:12px;height:12px;margin-right:8px}
  code{display:block;margin:6px 0;font-size:14px}
  aside{padding:clamp(14px,3vw,36px);align-self:start}
  aside p{font-size:clamp(32px,4vw,54px);font-weight:650;letter-spacing:-.045em;line-height:1.2}
  aside span{font-size:15px;letter-spacing:0}
  aside dl{margin-top:16px}
  aside dl div:nth-child(3){border-top:3px double #b9cec3;margin-top:16px}
  .portion:after,.dispute:before{background:repeating-linear-gradient(-55deg,#ffbf65 0 3px,#112f29 3px 5px)}
  .dispute:before{content:'';display:inline-block;width:12px;height:12px;margin-right:8px}
  @media(max-width:690px){
    header div{height:46px;font-size:19px}
    .spread{grid-template-columns:100%;gap:12px;padding:12px 0}
    dl div{padding:4px 0}
    h2{margin-bottom:4px}
    .proof,button{margin-top:10px}
    aside dl,aside dl div:nth-child(3),.portion{margin-top:6px}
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
        <dl class="terms"><div><dt>Signed</dt><dd>Public PDF</dd></div><div><dt>Proposed</dt><dd>CSV</dd></div></dl>
        <dl class="proof"><div><dt>PR #42</dt><dd>Source verified</dd></div><div><dt>Inclusion</dt><dd>Unknown</dd></div><div><dt>Acceptance</dt><dd>Pending</dd></div></dl>
        <button type="button" data-demo aria-controls="allocation" aria-expanded="false">Review allocation</button>
        <div id="allocation" hidden><p class="warning"><strong>Missing review details</strong>Refresh before acceptance.</p><div class="receipt"><small>M1 · Payee</small><code>0x4444444444444444444444444444444444444444</code></div></div>
      </div>
      <aside aria-label="Funds in tUSD8"><small>Outstanding</small><p>1.800000 <span>tUSD8</span></p>
        <div class="portion" aria-hidden="true"></div><dl><div><dt class="pending">Pending</dt><dd>1.500000</dd></div><div><dt class="dispute">Disputed</dt><dd>0.300000</dd></div>

        <div><dt>Funded</dt><dd>3.000000</dd></div><div><dt>Paid</dt><dd>1.200000</dd></div><div><dt>Refunded</dt><dd>0.000000</dd></div></dl>
      </aside>
    </div>
  </article>`
  const action = root.querySelector('[data-demo]')
  const details = root.querySelector('#allocation')
  action.onclick = () => {
    details.hidden = !details.hidden
    action.textContent = details.hidden ? 'Review allocation' : 'Close allocation review'
    action.setAttribute('aria-expanded', String(!details.hidden))
  }
})()
