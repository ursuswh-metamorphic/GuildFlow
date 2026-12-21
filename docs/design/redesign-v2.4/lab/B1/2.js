// Lucide Icons and Contributors · see LICENSE-lucide.txt
(() => {
const paths = [
  '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
  '<path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"/><path d="M14 2v5a1 1 0 0 0 1 1h5M10 9H8m8 4H8m8 4H8"/>',
  '<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M13 6h3a2 2 0 0 1 2 2v7M6 9v12"/>',
  '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
  '<path d="M12 3v18m7-13l3 8a5 5 0 0 1-6 0zV7"/><path d="M3 7h1a17 17 0 0 0 8-2a17 17 0 0 0 8 2h1M5 8l3 8a5 5 0 0 1-6 0zV7m2 14h10"/>',
  '<rect width="8" height="4" x="8" y="2" rx="1" ry="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2m4 7h4m-4 5h4m-8-5h.01M8 16h.01"/>',
  '<path d="M3 12a9 9 0 0 1 9-9a9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5m5 4a9 9 0 0 1-9 9a9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>'
]
const icon = i => `<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${paths[i]}</svg>`
const style = document.createElement('style')
style.textContent = `
body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.4 DM,Arial,sans-serif}
header,.pair{display:flex;align-items:center;justify-content:space-between;gap:8px}
header{background:#1b2c29;color:white;padding:13px max(16px,calc(50% - 440px))}
b,h2,button,.hint{display:flex;align-items:center;gap:9px}
header svg{color:#dfff59}
article{max-width:880px;margin:auto;padding:18px 16px}
small{font:12px monospace;text-transform:uppercase;letter-spacing:.06em}
h1{font:normal clamp(30px,5vw,52px)/1.1 Georgia;margin:7px 0 16px}
section{border-top:2px solid;padding:9px 0}
h2{margin:0 0 6px;font-size:17px}
section svg,.hint svg{color:#145944}
p{margin:2px 0 2px 30px}
aside{background:#1b2c29;color:white;padding:16px;font-variant-numeric:tabular-nums}
aside h2{color:#dfff59}
strong{font-size:26px}
.pair{padding:4px 0}
.total{border-top:1px solid #82938c;margin-top:5px}
.case{color:#ffda96}
.case b:after{content:"";width:24px;height:12px;background:repeating-linear-gradient(-55deg,currentColor 0 2px,transparent 2px 5px)}
button{justify-content:center;background:#dfff59;color:#192a27;font:inherit;font-weight:bold;cursor:pointer;width:100%;border:none;min-height:46px;margin-top:0}
button:focus-visible{outline:3px solid #145944;outline-offset:3px}
#review{background:#fff1cf;padding:14px;color:#192a27;margin-top:0}
code{display:block;overflow-wrap:anywhere;margin:6px 0 12px}
.hint{margin-top:6px}
svg{flex:none}
.action{margin:4px 0 16px;border:1px solid}
button{justify-content:flex-start;padding:0 14px}
button span:last-child{margin-left:auto;font-size:22px}
button[aria-expanded=true]{background:#1b2c29;color:white}
#review b{margin-bottom:8px}
.hint{font-weight:bold}
.breakdown{border-left:2px solid #82938c;padding-left:12px}
.breakdown small{font-size:11px}
@media(min-width:680px){article{padding-top:40px}.spread{display:grid;grid-template-columns:1fr 1fr;gap:32px}section,aside{padding-block:22px}aside{padding-inline:24px}strong{font-size:32px}section p{margin-top:8px}}
`
document.head.append(style)
document.querySelector('main').innerHTML = `
<header><b><svg aria-hidden="true" width="24" height="24" fill="currentColor" viewBox="0 0 24 24"><path d="M0 6 12 0 24 6 12 12ZM0 9 11 14.5V24L0 18ZM24 9 13 14.5V24L24 18Z"/></svg>GuildFlow</b><small>Testnet</small></header>
<article>
<div class="pair"><b>${icon(0)} Project</b><small>Delivery · v2</small></div>
<h1>Northstar launch</h1>
<div class="spread"><div>
<section><h2>${icon(1)} Terms</h2><p>Signed · Public PDF</p><p>Proposed · CSV</p></section>
<section><h2>${icon(2)} Evidence</h2><p>PR #42 · Source verified</p><p>Inclusion unknown</p><p>Acceptance pending</p></section>
<div class="action">
<button data-demo aria-expanded="false" aria-controls="review">${icon(5)} <span>Review allocation</span><span aria-hidden="true">+</span></button>
<div id="review" hidden><b>M1 · Missing review details</b>Payee<code>0x4444444444444444444444444444444444444444</code><div class="hint">${icon(6)} Refresh before acceptance</div></div>
</div>
</div>
<aside><h2>${icon(3)} Funds · tUSD8</h2>
<div class="pair">Funded<span>3.000000</span></div>
<div class="pair">Paid<span>1.200000</span></div>
<div class="pair">Refunded<span>0.000000</span></div>
<div class="pair total">Outstanding<strong>1.800000</strong></div>
<div class="breakdown"><small>Included in outstanding</small><div class="pair">Pending<span>1.500000</span></div>
<div class="pair case"><b>${icon(4)} Disputed</b>0.300000</div></div>

</aside></div></article>`
const button = document.querySelector('[data-demo]')
const review = document.querySelector('#review')
button.onclick = () => {
  review.hidden = !review.hidden
  button.setAttribute('aria-expanded', String(!review.hidden))
  button.querySelector('span').textContent = review.hidden ? 'Review allocation' : 'Close review'
  button.lastElementChild.textContent = review.hidden ? '+' : '−'
  if (!review.hidden) review.scrollIntoView({block:'nearest'})
}
})()
