(() => {
const css = document.createElement('style')
css.textContent = `
*{box-sizing:border-box}
body{margin:0;background:#f7f6ef;color:#112f29;font:15px/1.4 DM,Arial,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1120px;margin:auto;padding:0 4vw}
header,footer,.row,button{display:flex;align-items:center;justify-content:space-between}
header{background:#112f29;color:white;padding:12px 16px;font-size:18px;letter-spacing:-.6px}
header b{display:flex;gap:8px;align-items:center}
small,footer{font:12px monospace;text-transform:uppercase;letter-spacing:.07em}
header small{color:#dfff59}
h1{font:normal clamp(32px,6vw,58px)/1.1 Georgia;letter-spacing:-.045em;margin:24px 0}
section{display:grid;grid-template-columns:1.15fr 1fr;align-items:start}
article{border-top:3px solid;padding-right:28px}
footer{padding:16px 0 8px;font-weight:bold}
.sheet{display:grid;grid-template-columns:21% auto;align-items:center;padding:14px 0;border-bottom:1px solid #afbeb4}
.sheet svg{width:84%;max-width:88px;display:block}
.sheet b{font-size:19px;letter-spacing:-.04em}
.sheet span{display:block;color:#445c54}
button{background:#dfff59;color:inherit;padding:10px 16px;border:1px solid;min-height:46px;font:inherit;font-weight:bold;cursor:pointer;width:100%;margin:16px 0 0}
button:hover{background:#d1ef55}
button:focus-visible{outline:3px solid #145944;outline-offset:3px}
button:after{content:'+';font:22px monospace}
button[aria-expanded=true]:after{content:'−'}
#review{background:#ffefce;border-left:3px solid #994400;padding:12px}
code{overflow-wrap:anywhere}
aside{background:#112f29;color:white;padding:24px}
.row{padding:8px 0}
.total{border-top:1px solid #91a69b;margin-top:12px;padding-top:16px;font-weight:bold}
.total strong{font-size:22px}
.tree{border-left:1px solid #91a69b;margin-left:5px;padding-left:18px}
.tree .row{position:relative}
.tree .row:before{content:'';position:absolute;left:-18px;width:12px;border-top:1px solid #91a69b}
.tree .row:last-child{color:#ffdaab}
.tree .row:last-child span:before{content:'';display:inline-block;width:12px;height:12px;margin-right:6px;background:repeating-linear-gradient(120deg,#ffdaab 0 2px,transparent 2px 4px)}
@media(max-width:850px){
main{padding:0 16px;max-width:600px}
header{margin:0 -16px}
h1{margin:16px 0}
section{display:block}
article{padding:0}
footer{padding:10px 0 0}
.sheet{padding:8px 0;grid-template-columns:58px auto}
.sheet b{font-size:17px}
.sheet span{font-size:14px}
aside{margin-top:14px;padding:10px 16px}
.row{padding:4px 0}
.total{margin-top:6px;padding-top:8px}
button{margin-top:12px}
}`
document.head.append(css)
const plate = (i) => `<svg aria-hidden="true" viewBox="0 0 80 66" fill="#f7f6ef" stroke="#112f29" stroke-width="1.6">
<defs><pattern id="lines${i}" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M1 0V4" stroke-width="1"/></pattern></defs>
${[2,1,0].map(j=>`<g transform="translate(0 ${j*11})"><path d="M3 19v5l37 19 37-19v-5" fill="url(#lines${i})"/><path d="M3 19 40 1 77 19 40 38Z" fill="${j===i?'#dfff59':'#f7f6ef'}"/>${j===0?'<path d="M23 20 38 12M30 23 50 13M37 26 53 18"/>':''}</g>`).join('')}</svg>`
const main = document.querySelector('main')
main.innerHTML = `<header><b><svg width="25" height="26" viewBox="0 0 26 26" aria-hidden="true"><path fill="#dfff59" d="M0 7 13 0 26 7 13 14ZM0 10 12 16V26L0 20ZM26 10 14 16V26L26 20Z"/></svg>GuildFlow</b><small>Testnet</small></header>
<h1>Northstar launch</h1>
<section><article><footer>Delivery · v2</footer>
<div class="sheet">${plate(0)}<div><b>Public PDF · Signed</b><span>CSV · Proposed</span></div></div>
<div class="sheet">${plate(1)}<div><b>PR #42 · Source verified</b><span>Inclusion unknown</span></div></div>
<div class="sheet">${plate(2)}<b>Acceptance pending</b></div>
<button type="button" data-demo aria-expanded="false" aria-controls="review">Review allocation</button>
<div hidden id="review"><b>M1 · Missing review details</b><br>Payee <code>0x4444444444444444444444444444444444444444</code><br>Refresh before acceptance.</div>
</article><aside aria-label="Funds in tUSD8">
<div class="row"><b>Funded</b><b>3.000000 tUSD8</b></div>
<div class="row">Paid <span>1.200000</span></div>
<div class="row">Refunded <span>0.000000</span></div>
<div class="row total">Outstanding <strong>1.800000</strong></div>
<div class="tree"><div class="row">Pending <span>1.500000</span></div><div class="row"><span>Disputed</span>0.300000</div></div>
</aside></section>`
const button=main.querySelector('button')
const review=main.querySelector('#review')
button.onclick=()=>{
  review.hidden=!review.hidden
  button.setAttribute('aria-expanded',String(!review.hidden))
}
})()
