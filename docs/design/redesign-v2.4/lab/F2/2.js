(() => {
  const style = document.createElement("style");
  style.textContent = `
  *{box-sizing:border-box}
  body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.4 DM,Arial,sans-serif}
  header{background:#1b2c29;color:white}
  .wrap{width:min(1120px,100% - 32px);margin:auto}
  header .wrap,.title,.line,dl div,button{display:flex;align-items:center;justify-content:space-between;gap:8px}
  header .wrap{min-height:52px;font-size:18px}
  header b{display:flex;align-items:center;gap:8px}
  small,.label{font:600 11px/1.4 monospace;letter-spacing:.08em;text-transform:uppercase}
  header small{color:#dfff59}
  .title{padding:clamp(18px,4vw,52px) 0;flex-wrap:wrap;align-items:baseline}
  h1,h2,dl,dd,p{margin:0}
  h1,h2{font:400 clamp(32px,6vw,72px)/1.04 Georgia,serif;letter-spacing:-.045em}
  h2{font-size:clamp(24px,3vw,40px);margin:6px 0 12px}
  .spread{display:grid;gap:20px;align-items:start}
  article,aside{border-top:3px solid;padding-top:12px}
  .line,dl div{padding:7px 0;border-bottom:1px solid #bfc7bd;flex-wrap:wrap}
  .line strong{color:#145944}
  button{background:#dfff59;color:#192a27;font:inherit;font-weight:700;width:100%;border:1px solid #192a27;padding:10px 14px;min-height:46px;margin-top:14px;cursor:pointer}
  button:hover{background:#eaff98}
  button:focus-visible{outline:3px solid #145944;outline-offset:3px}
  button span{font:24px/1 monospace}
  [aria-expanded=true] span{transform:rotate(45deg)}
  #review{padding:14px;background:#e0ece4}
  code{display:block;overflow-wrap:anywhere;font-size:14px;margin:6px 0}
  aside{background:#1b2c29;color:#f7f6ef;padding:16px;font-variant-numeric:tabular-nums}
  dl div{border:0;padding:3px 0}
  dl div:first-child{margin-top:7px}
  dd{font-weight:600}
  .dispute:before{content:"";display:inline-block;background:repeating-linear-gradient(120deg,#ffc371 0 2px,transparent 2px 4px);width:12px;height:12px;margin-right:6px}
  .total{border-top:1px solid #81928b;margin-top:8px;padding-top:10px}
  @media(min-width:720px){
    .wrap{width:min(1120px,100% - 64px)}
    .spread{grid-template-columns:1.18fr 1fr;gap:clamp(24px,5vw,80px)}
    article,aside{padding-top:24px}
    aside{padding:24px}
    .line,dl div{padding:10px 0}
    button{margin-top:24px}
  }
  .title{padding:16px 0}
  article,aside{padding:0}
  h2{margin:12px 0}
  .terms{display:grid;grid-template-columns:1fr 1fr;border-block:1px solid #81928b}
  .terms .line{display:grid;gap:2px;border:0;padding:8px 0}
  .terms .line + .line{padding-left:16px;border-left:1px solid #81928b}
  .terms span{font:600 11px/1.4 monospace;letter-spacing:.07em;text-transform:uppercase}
  .terms b{font-size:18px}
  .line{padding:6px 0}
  .spread{gap:16px}
  aside{background:none;color:#192a27}
  .balance{padding:10px 16px;background:#1b2c29;color:#f7f6ef}
  .balance .label{color:#dfff59}
  .balance b{font-size:clamp(28px,3vw,40px);letter-spacing:-.035em;line-height:1.15}
  .balance strong{color:#f7f6ef}
  dl div{padding:4px 0}
  dl div:nth-child(-n+2){padding-left:12px;border-left:3px solid #145944}
  dl .dispute:before{background:repeating-linear-gradient(120deg,#8b4800 0 2px,transparent 2px 4px)}
  .total{border-top:3px double #192a27;padding-top:7px}
  #review{background:#ffefce}
  @media(min-width:720px){
    .title{padding:clamp(24px,4vw,52px) 0}
    .spread{gap:5vw}
    h2{margin:20px 0}
    .terms .line,.line,dl div{padding-block:10px}
    .balance{padding:20px}
  }
  `;
  document.head.append(style);
  const main = document.querySelector("main");
  main.innerHTML = `
    <header><div class="wrap"><b><svg width="24" height="26" viewBox="0 0 24 26" aria-hidden="true"><path fill="#dfff59" d="M12 0 24 6 12 12 0 6ZM0 8 11 14V26L0 20ZM13 14 24 8V20L13 26Z"/></svg>GuildFlow</b><small>Testnet</small></div></header>
    <div class="wrap">
      <div class="title"><h1>Northstar launch</h1></div>
      <div class="spread">
        <article>

          <h2>Delivery · v2</h2><div class="terms">
          <div class="line"><span>Signed</span><b>Public PDF</b></div>
          <div class="line"><span>Proposed</span><b>CSV</b></div>
          </div><div class="line"><b>PR #42</b><strong>Source verified</strong></div>
          <div class="line"><span>Inclusion</span><b>Unknown</b></div>
          <div class="line"><span>Acceptance</span><b>Pending</b></div><button data-demo aria-controls="review" aria-expanded="false">Review allocation <span aria-hidden="true">+</span></button>
          <div hidden id="review"><b>M1 · Payee</b><code>0x4444444444444444444444444444444444444444</code><p>Missing review details. Refresh before acceptance.</p></div>
        </article>
        <aside aria-label="Funds in tUSD8">
          <div class="balance"><div class="label">Outstanding</div><b>1.800000</b> <strong>tUSD8</strong></div>
          <dl>
            <div><dt>Pending</dt><dd>1.500000</dd></div>
            <div><dt class="dispute">Disputed</dt><dd>0.300000</dd></div>
            <div class="total"><dt>Funded</dt><dd>3.000000</dd></div>
            <div><dt>Paid</dt><dd>1.200000</dd></div>
            <div><dt>Refunded</dt><dd>0.000000</dd></div>
          </dl>
        </aside>
      </div>
    </div>`;
  const button = main.querySelector("[data-demo]");
  const details = main.querySelector("#review");
  button.onclick = () => {
    details.hidden = !details.hidden;
    button.setAttribute("aria-expanded", String(!details.hidden));
  };
})();
