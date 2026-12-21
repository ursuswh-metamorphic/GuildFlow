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

    button{background:#dfff59;font:inherit;font-weight:bold;color:#192a27;border:1px solid;padding:0 16px;min-height:46px;width:100%;margin-top:18px;cursor:pointer}
    button:hover{background:#eafaab}
    button:focus-visible{outline:3px solid #145944;outline-offset:2px}
    #detail{overflow-wrap:anywhere;padding:12px;background:#ffedcc}
    code{display:block;margin:6px 0}
    .scale{height:30px;display:grid;grid-template-columns:4fr 5fr 1fr;gap:2px;margin:12px 0}
    .paid{background:#aac9b9}
    .pending{background:#dfff59}
    .disputed{background:repeating-linear-gradient(-55deg,#ffc778 0 4px,#784214 4px 6px)}
    i{display:inline-block;width:11px;height:11px;margin-right:6px}
    .scale i{width:auto;height:auto;margin:0}
    .settled{display:flex;justify-content:space-between;border-bottom:1px solid #657b75;padding-bottom:12px;margin-bottom:10px}
    .settled b{display:block;font-size:17px}
    .settled div:last-child{text-align:right}
    aside .row:not(.sum) b{font-size:18px}
    .sum{border-top:1px solid #aac9b9;margin-top:6px;color:#dfff59}
    .sum b{font-size:18px}
    .op{display:inline-block;width:17px;text-align:left}
    @media(max-width:700px){
      header{padding:8px 16px}
      article{padding:12px 16px}
      section{grid-template-columns:1fr;gap:10px}
      aside{padding:10px 14px}
      .record{padding-top:6px}
      .record .row,.row{padding:2px 0}
      h1{margin-bottom:10px}
      h2{margin-bottom:4px;font-size:18px}
      button{margin-top:8px;min-height:44px}
      .scale{height:20px;margin:6px 0}
      .settled{padding-bottom:6px;margin-bottom:4px}
      .sum{margin-top:3px}
      .settled b,aside .row:not(.sum) b{font-size:16px}
      .sum b{font-size:16px}
      #detail{padding:8px;font-size:14px}
      code{margin:2px 0;font-size:13px}
    }
  `;
  document.head.append(style);
  const main = document.querySelector('main');

  main.innerHTML = `
    <header><b><svg aria-hidden="true" width="25" height="27" viewBox="0 0 26 28" fill="#dfff59"><path d="M13 0 26 7 13 14 0 7ZM0 9 12 16V28L0 21ZM26 9 14 16V28L26 21Z"/></svg>GuildFlow</b><small>Testnet · Synthetic</small></header>
    <article><h1>Northstar launch</h1>
    <section>
      <div class="record">
        <h2>Delivery · v2</h2>
        <div class="row">Signed <b>Public PDF</b></div>
        <div class="row">Proposed <b>CSV</b></div>

        <div class="row"><b>PR #42</b> <b>Source verified</b></div>
        <div class="row">Inclusion <b>Unknown</b></div>
        <div class="row">Acceptance <b>Pending</b></div>
        <button data-demo aria-expanded="false" aria-controls="detail">Review allocation <span aria-hidden="true">+</span></button>
        <div hidden id="detail"><b>M1 · Payee</b><code>0x${'4'.repeat(40)}</code>Missing review details. Refresh before acceptance.</div>
      </div>
      <aside aria-label="Funding in tUSD8">
        <div class="row"><small>Funded</small><b>3.000000 tUSD8</b></div>
        <div class="scale" aria-hidden="true"><i class="paid"></i><i class="pending"></i><i class="disputed"></i></div>
        <div class="settled">
          <div><i class="paid"></i>Paid<b>1.200000</b></div>
          <div>Refunded<b>0.000000</b></div>
        </div>
        <div class="row"><span><i class="pending"></i>Pending</span><b>1.500000</b></div>
        <div class="row"><span><i class="disputed"></i>Disputed</span><b><span class="op">+</span>0.300000</b></div>
        <div class="row sum"><span>Outstanding</span><b><span class="op">=</span>1.800000</b></div>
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
