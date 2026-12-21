(() => {
  const css = document.createElement('style')
  css.textContent = `
  *{box-sizing:border-box}
  body{margin:0;background:#f7f6ef;color:#132e29;font:15px/1.4 DM,Arial,sans-serif;font-variant-numeric:tabular-nums}
  header,article,h1{padding-inline:clamp(16px,4vw,48px);max-width:1200px;margin:auto}
  nav,section,button{background:#102f2a;color:#f7f6ef}
  header,.row,button{display:flex;align-items:center;justify-content:space-between;gap:8px}
  header{height:52px;font-weight:bold;font-size:20px;letter-spacing:-.7px}
  svg{vertical-align:middle;margin-right:8px}
  small,h2{font:600 11px/1.4 monospace;text-transform:uppercase;letter-spacing:.08em;margin:0}
  h1{font:normal clamp(32px,5vw,62px)/1 Georgia;letter-spacing:-.045em;padding-block:clamp(16px,3vw,40px)}
  article{display:grid;gap:20px;align-items:start;padding-bottom:24px}
  aside{border-top:3px solid}
  h2{margin:12px 0 6px}
  .line{border-bottom:1px solid #bcc8be;padding:6px 0}
  .signed{border-left:4px solid #145944;padding-left:10px}
  .proposal{border-left:4px dotted #81928a;padding-left:10px}
  em{font-style:normal;color:#145944;font-weight:bold}
  button{width:100%;padding:0 16px;min-height:46px;font:700 15px DM,Arial,sans-serif;cursor:pointer;border:none;margin-top:14px}
  button span{color:#dfff59;font-size:22px}
  button:hover{background:#145944}
  button:focus-visible{outline:3px solid #145944;outline-offset:3px}
  #review{padding:12px;background:#fff0cd;border-left:3px solid #ad620a}
  code{display:block;overflow-wrap:anywhere;margin:6px 0}
  section{padding:clamp(16px,3vw,32px)}
  strong{font-size:clamp(24px,4vw,40px);letter-spacing:-.035em}
  .total{border-bottom:1px solid #55716a;padding-bottom:10px;margin-bottom:12px}


  .plot{display:grid;position:relative;grid-template-columns:4fr 5fr 1fr;height:32px;margin-bottom:10px}

  .paid{background:#c5e3d3}.pending{background:#dfff59}.disputed{background:repeating-linear-gradient(120deg,#ffce86 0 3px,#804213 3px 6px)}.refunded{border:1px solid}
  i{display:inline-block;width:11px;height:11px;margin-right:8px}
  section .row:not(.total){padding:5px 0}

  .delivery{display:flex;justify-content:space-between;align-items:center;font:700 18px DM,Arial,sans-serif;text-transform:none;letter-spacing:-.03em}
  .delivery small{color:#486459}
  .split{display:grid;grid-template-columns:2fr 3fr;text-align:center;align-items:start;padding-bottom:8px;border-bottom:1px solid #55716a;margin-bottom:4px}
  .split div:before{content:"";display:block;border:1px solid currentColor;border-top:none;height:5px;margin-bottom:4px}
  .split div:first-child{margin-right:3px;color:#c5e3d3}
  .split div:last-child{color:#dfff59}
  .split b{display:block;font-size:clamp(18px,2.5vw,26px);line-height:1.2}
  .split span{font-size:12px;color:white;display:block}
  section .plot{height:22px;margin:0 0 3px}
  section .row.total{padding-bottom:0;border:0;margin-bottom:8px}
  button{background:#dfff59;color:#102f2a;border:1px solid}
  button span{color:inherit}button:hover{color:white}
  @media(max-width:699px){
    article{gap:12px}section{padding:12px 14px}
    .delivery{margin-top:7px}section .row.row:not(.total){padding:2px 0}
    header small{font-size:10px;letter-spacing:.02em}
    h1{padding-block:12px}
  }
  @media(min-width:700px){article{grid-template-columns:1fr 1.2fr;gap:4vw} .line{padding-block:10px}section .row:not(.total){padding:10px 0;border-bottom:1px solid #45605a}}
  @media(max-width:699px){header{height:46px}.line{padding-block:4px}section .row:not(.total){padding:3px 0}.plot{height:26px;margin-bottom:6px}.measure{margin-top:6px}.total{padding-bottom:6px;margin-bottom:6px}} @media(max-width:370px){.measure{font-size:13px}body{font-size:14px}article{gap:14px}}
  `
  document.head.append(css)
  document.querySelector('main').innerHTML = `
    <nav><header><div><svg width="26" height="28" viewBox="0 0 26 28" fill="#dfff59" aria-hidden="true"><path d="M0 7 13 0 26 7 13 14ZM0 10 12 17V28L0 21ZM26 10 14 17V28L26 21Z"/></svg>GuildFlow</div><small>Testnet · No real value</small></header></nav>
    <h1>Northstar launch</h1>
    <article>
      <aside>
        <h2 class="delivery">Delivery · v2 <small>Synthetic</small></h2>
        <div class="row line signed"><b>Public PDF</b><em>Signed</em></div>
        <div class="row line proposal"><b>CSV</b>Proposed</div>
        <h2>Evidence</h2>
        <div class="row line"><b>PR #42</b><em>Source verified</em></div>
        <div class="row line">Inclusion <b>Unknown</b></div>
        <div class="row line">Acceptance <b>Pending</b></div>
        <button data-demo aria-expanded="false" aria-controls="review">Review allocation<span aria-hidden="true">+</span></button>
        <div id="review" hidden><b>M1 · Payee</b><code>0x4444444444444444444444444444444444444444</code>Missing review details. Refresh before acceptance.</div>
      </aside>
      <section aria-label="Funds in tUSD8">
        <div class="row total"><small>Funded</small><div><strong>3.000000</strong> tUSD8</div></div>

        <div class="plot" aria-hidden="true"><div class="paid"></div><div class="pending"></div><div class="disputed"></div></div>
        <div class="split"><div>Paid<b>1.200000</b></div><div>Outstanding<b>1.800000</b><span>Pending + disputed</span></div></div>
        ${[['Paid','1.200000'],['Pending','1.500000'],['Disputed','0.300000'],['Refunded','0.000000']].map(([label,value])=>`<div class="row"><div><i class="${label.toLowerCase()}"></i>${label}</div><b>${value} tUSD8</b></div>`).join('')}
      </section>
    </article>`
  const button = document.querySelector('[data-demo]')
  const review = document.getElementById('review')
  button.onclick = () => {
    review.hidden = !review.hidden
    button.setAttribute('aria-expanded', String(!review.hidden))
    button.firstElementChild.textContent = review.hidden ? '+' : '−'
  }
})()
