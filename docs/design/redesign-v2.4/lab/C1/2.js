(() => {
  const style = document.createElement('style');
  style.textContent = `
  * {box-sizing:border-box}
  body {margin:0;background:#f7f6ef;color:#192a27;font:15px/1.4 DM,Arial,sans-serif;font-variant-numeric:tabular-nums}
  header, .row, button {display:flex;align-items:center;justify-content:space-between;gap:6px}
  header {background:#1b2c29;color:white;padding:12px max(16px,50% - 510px)}
  header strong {display:flex;gap:8px;align-items:center;font-size:20px;letter-spacing:-1px}
  small {display:block;font: bold 15px/1.3 DM,Arial,sans-serif}
  header small {color:#dfff59}
  article {max-width:1060px;margin:auto;padding:clamp(16px,4vw,40px) 16px}
  h1 {font:normal clamp(32px,6vw,60px)/1.12 Georgia;letter-spacing:-.045em;margin:3px 0 18px}
  .spread {display:grid;gap:14px;align-items:start}
  section {border-top:2px solid;padding-top:12px}
  .terms {display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px}
  .terms div {padding:10px;border:1px solid;position:relative;background:#cde3d6}
  .terms div+div {background:transparent;border-style:dashed}
  .terms b {display:block;font-size:clamp(19px,3vw,26px);letter-spacing:-.04em}
  .terms div:after {content:'';position:absolute;right:-1px;top:-1px;border:8px solid #192a27;border-top-color:#f7f6ef;border-right-color:#f7f6ef}
  section .row {border-top:1px solid #b3bdb5;padding:5px 0}
  .terms small {margin-bottom:2px}
  .verified {color:#145944}
  button {background:#dfff59;color:inherit;border:1px solid;min-height:46px;width:100%;font:inherit;font-weight:bold;padding:0 14px;cursor:pointer;margin-top:10px}
  button:hover {background:#eaff97}
  button:focus-visible {outline:3px solid #145944;outline-offset:3px}
  button:after {content:'+';font-size:22px}
  button[aria-expanded=true]:after {content:'−'}
  #review {background:#ffefc9;padding:12px; border-left:3px solid #9e520f}
  code {display:block;overflow-wrap:anywhere;margin:0;user-select:all;font-size:14px}
  aside {background:#1b2c29;color:#fff;padding:16px}
  aside .row {padding:3px 0}
  #review small {margin-top:8px}
  .sum {border-top:1px solid #8da69b;margin-top:8px;color:#dfff59;font-size:18px;font-weight:bold}
  .branch {margin:0 0 0 4px;border-left:1px solid #91a69c;padding-left:14px}
  .branch .row:before {content:'';width:10px;margin-left:-14px;border-top:1px solid #91a69c}
  .branch b {margin-left:auto}
  .case {display:inline-block;width:12px;height:12px;background:repeating-linear-gradient(120deg,#ffbf74 0 2px,transparent 2px 4px);margin-right:6px}
  @media(max-width:739px){
    .funding {display:grid;grid-template-columns:auto auto auto;justify-content:space-between;gap:4px}
    .funding .row {display:block;font-size:14px}
    .funding b {display:block;font-size:clamp(15px,4vw,18px)}
    .funding .row:last-child {text-align:right}
    aside {padding:12px}
    article {padding-block:12px}
    h1 {margin-bottom:12px}
    .terms div {padding:8px}
    #review {padding:8px 10px}
  }
  @media(max-width:350px){
    .funding .row {font-size:13px}
    .funding b {font-size:14px}
  }
  @media(max-width:310px){.funding {display:block}.funding .row{display:flex}}
  @media(min-width:740px){.spread{grid-template-columns:1.2fr 1fr;gap:4vw}aside{padding:22px}aside .row{padding:7px 0}.terms div{padding:16px}section .row{padding:9px 0}}
  `;
  document.head.append(style);
  document.querySelector('main').innerHTML = `
    <header><strong><svg aria-hidden="true" width="26" height="26" viewBox="0 0 26 26" fill="#dfff59"><path d="M13 0 26 7 13 14 0 7ZM0 9 12 16V26L0 19ZM26 9 14 16V26L26 19Z"/></svg>GuildFlow</strong><small>Testnet</small></header>
    <article><small>Delivery · v2</small><h1>Northstar launch</h1>
    <div class="spread">
      <section aria-label="Delivery review">
        <div class="terms"><div><small>Signed</small><b>Public PDF</b></div><div><small>Proposed</small><b>CSV</b></div></div>
        <div class="row"><b>PR #42</b><b class="verified">✓ Source verified</b></div>
        <div class="row">Inclusion <b>Unknown</b></div>
        <div class="row">Acceptance <b>Pending</b></div>
        <button data-demo aria-controls="review" aria-expanded="false">Review allocation</button>
        <div id="review" hidden><b>M1 · Missing review details</b><br>Refresh before acceptance.<small>Payee</small><code>0x4444444444444444444444444444444444444444</code></div>
      </section>
      <aside aria-label="Escrow statement"><div class="funding">
        <div class="row"><span>Funded · tUSD8</span> <b>3.000000</b></div>
        <div class="row">Paid <b>1.200000</b></div>
        <div class="row">Refunded <b>0.000000</b></div></div>
        <div class="row sum">Outstanding <b>1.800000</b></div>
        <div class="branch"><div class="row">Pending <b>1.500000</b></div>
        <div class="row"><span><i class="case"></i>Disputed</span><b>0.300000</b></div></div>
      </aside>
    </div></article>`;
  const toggle = document.querySelector('[data-demo]');
  const review = document.getElementById('review');
  toggle.onclick = () => {
    review.hidden = !review.hidden;
    toggle.setAttribute('aria-expanded', String(!review.hidden));
  };
})();
