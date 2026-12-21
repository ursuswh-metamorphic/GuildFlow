(() => {
  const style = document.createElement('style');
  style.textContent = `
    *{box-sizing:border-box}
    body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.4 DM,Arial,sans-serif;font-variant-numeric:tabular-nums}
    header,.row,button,h1{display:flex;align-items:center;justify-content:space-between;gap:6px}
    header{background:#1b2c29;color:white;padding:12px max(16px,calc(50% - 530px));font-size:18px}
    header b{display:flex;align-items:center;gap:8px}
    small{font:600 11px/1.4 monospace;text-transform:uppercase;letter-spacing:.07em}
    article{max-width:1124px;padding:clamp(16px,4vw,32px);margin:auto}
    h1{font:normal clamp(27px,5.5vw,58px)/1.1 Georgia,serif;letter-spacing:-.045em;margin:0 0 20px}
    section{display:grid;grid-template-columns:1fr 1.1fr;gap:32px}
    aside{background:#1b2c29;color:white;padding:24px}
    .record{border-top:3px solid;padding-top:14px}
    h2{font-size:22px;margin:0 0 12px;letter-spacing:-.03em}
    .row{padding:5px 0}
    .record .row{border-top:1px solid #bcc9bf;padding:9px 0}
    .record small{color:#145944;display:block;margin:18px 0 6px}
    button{background:#dfff59;font:inherit;font-weight:bold;color:#192a27;border:1px solid;padding:0 16px;min-height:46px;width:100%;margin-top:18px;cursor:pointer}
    button:hover{background:#eafaab}
    button:focus-visible{outline:3px solid #145944;outline-offset:2px}
    #detail{overflow-wrap:anywhere;padding:12px;background:#ffedcc}
    code{display:block;margin:6px 0}
    .scale{height:42px;display:grid;grid-template-columns:repeat(10,1fr);margin:14px 0 6px}
    i{box-shadow:inset -2px 0 #1b2c29}
    .paid{background:#dfff59}
    .pending{background:#aac9b9}
    .disputed{background:repeating-linear-gradient(-55deg,#ffc778 0 4px,#784214 4px 6px)}
    .refunded{border:1px solid #bcc9bf}
    .bracket{width:60%;margin-left:auto;text-align:center}
    .bracket:before{content:"";display:block;border:1px solid #aac9b9;border-top:none;height:7px;margin-bottom:6px}
    strong{font-size:clamp(22px,3vw,32px);display:block;letter-spacing:-.035em}
    .key{border-top:1px solid #637972;margin-top:14px;padding-top:8px}
    span i{display:inline-block;width:13px;height:11px;margin-right:8px}
    @media(max-width:700px){
      section{grid-template-columns:1fr;gap:14px}
      aside{padding:12px 16px}
      .record{padding-top:8px}
      .record .row,.row{padding:3px 0}
      h1{margin-bottom:12px}
      h2{margin-bottom:6px;font-size:19px}
      .record small,button{margin-top:10px}
      .scale{height:28px;margin-top:8px}
      .key{margin-top:8px;padding-top:4px}
    }
  `;
  document.head.append(style);
  const main = document.querySelector('main');
  const groups = [['Paid',4],['Pending',5],['Disputed',1],['Refunded',0]];
  main.innerHTML = `
    <header><b><svg aria-hidden="true" width="25" height="27" viewBox="0 0 26 28" fill="#dfff59"><path d="M13 0 26 7 13 14 0 7ZM0 9 12 16V28L0 21ZM26 9 14 16V28L26 21Z"/></svg>GuildFlow</b><small>Testnet</small></header>
    <article><h1>Northstar launch</h1>
    <section>
      <div class="record">
        <h2>Delivery · v2</h2>
        <div class="row">Signed <b>Public PDF</b></div>
        <div class="row">Proposed <b>CSV</b></div>
        <small>Evidence / PR #42</small>
        <div class="row">Source <b>Verified</b></div>
        <div class="row">Inclusion <b>Unknown</b></div>
        <div class="row">Acceptance <b>Pending</b></div>
        <button data-demo aria-expanded="false" aria-controls="detail">Review allocation <span aria-hidden="true">+</span></button>
        <div hidden id="detail"><b>M1 · Payee</b><code>0x${'4'.repeat(40)}</code>Missing review details. Refresh before acceptance.</div>
      </div>
      <aside aria-label="Funding in tUSD8">
        <div class="row"><small>Funded</small><b>3.000000 tUSD8</b></div>
        <div class="scale" aria-hidden="true">${groups.map(([name,count]) => ('<i class="'+name.toLowerCase()+'"></i>').repeat(count)).join('')}</div>
        <div class="bracket"><small>Outstanding</small><strong>1.800000</strong></div>
        <div class="key">${groups.map(([name,count]) => `
          <div class="row"><span><i class="${name.toLowerCase()}"></i>${name}</span><b>${(count*300000/1e6).toFixed(6)}</b></div>`).join('')}</div>
      </aside>
    </section></article>`;
  const button = main.querySelector('button');
  const detail = main.querySelector('#detail');
  button.onclick = () => {
    detail.hidden = !detail.hidden;
    button.setAttribute('aria-expanded', String(!detail.hidden));
    button.querySelector('span').textContent = detail.hidden ? '+' : '−';
  };
})();
