(() => {
const css = document.createElement('style')
css.textContent = `
*{box-sizing:border-box}
body{margin:0;background:#f7f6ef;color:#112f29;font:15px/1.4 DM,Arial,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1120px;margin:auto;padding:0 4vw}
header,h2,.row,button{display:flex;align-items:center;justify-content:space-between}
header{background:#112f29;color:white;padding:12px 16px;font-size:18px;letter-spacing:-.6px}
header b{display:flex;gap:8px;align-items:center}
small,h2{font:12px monospace;text-transform:uppercase;letter-spacing:.07em}
header small{color:#dfff59}
h1{font:normal clamp(32px,6vw,58px)/1.1 Georgia;letter-spacing:-.045em;margin:24px 0}
section{display:grid;grid-template-columns:1.15fr 1fr;align-items:start}
article{border-top:3px solid;padding-right:28px}
h2{margin:0;padding:16px 0 8px;font-weight:bold}
dl,dd{margin:0}
dd{font-weight:bold}
.terms>div{display:grid;grid-template-columns:36% 1fr;align-items:center;padding:9px 12px;border-left:4px solid #145944;background:#cce3d7}
.terms>div+div{background:transparent;border-left:4px dashed #687972}
.terms dd{font-size:18px}
.proof{display:grid;grid-template-columns:1.35fr 1fr 1.1fr;border-block:1px solid #83968d;padding:14px 0;margin-top:10px}
.proof div+div{padding-left:9px;border-left:1px solid #adbbb5}
.proof dt{font-size:13px;margin-bottom:3px}
.proof div:first-child dd{color:#145944}
.proof div:nth-child(2) dd{border-bottom:2px dotted;width:fit-content}
@media(max-width:850px){
.terms>div{padding:5px 10px}
.terms dd{font-size:16px}
.proof{padding:9px 0;margin-top:5px;font-size:14px}
}
@media(max-width:370px),(min-width:851px) and (max-width:925px){
.proof{font-size:13px;letter-spacing:-.025em}
.proof div+div{padding-left:5px}
.proof dt{font-size:12px}
}
button{background:#dfff59;color:inherit;padding:10px 16px;border:1px solid;min-height:46px;font:inherit;font-weight:bold;cursor:pointer;width:100%;margin:16px 0 0}
button:hover{background:#d1ef55}
button:focus-visible{outline:3px solid #145944;outline-offset:3px}
button:after{content:'+';font:22px monospace}
button[aria-expanded=true]:after{content:'−'}
#review{background:#ffefce;border-left:3px solid #994400;padding:9px;font-size:14px}
code{font-size:13px;overflow-wrap:anywhere}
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
h2{padding:10px 0 6px}
aside{margin-top:14px;padding:10px 16px}
.row{padding:4px 0}
.total{margin-top:6px;padding-top:8px}
button{margin-top:12px}
}`
document.head.append(css)
const main = document.querySelector('main')
main.innerHTML = `<header><b><svg width="25" height="26" viewBox="0 0 26 26" aria-hidden="true"><path fill="#dfff59" d="M0 7 13 0 26 7 13 14ZM0 10 12 16V26L0 20ZM26 10 14 16V26L26 20Z"/></svg>GuildFlow</b><small>Testnet</small></header>
<h1>Northstar launch</h1>
<section><article><h2>Delivery · v2</h2>
<dl class="terms">
<div><dt>Signed</dt><dd>Public PDF</dd></div>
<div><dt>Proposed</dt><dd>CSV</dd></div>
</dl>
<dl class="proof" aria-label="Evidence and review">
<div><dt>PR #42</dt><dd>Source verified</dd></div>
<div><dt>Inclusion</dt><dd>Unknown</dd></div>
<div><dt>Acceptance</dt><dd>Pending</dd></div>
</dl>
<button type="button" data-demo aria-expanded="false" aria-controls="review">Review allocation</button>
<div hidden id="review"><b>M1 · Missing review details</b><br>Payee <code>0x4444444444444444444444444444444444444444</code><br>Refresh before acceptance.</div>
</article><aside aria-label="Funds in tUSD8">
<div class="row"><b>Funded · tUSD8</b><b>3.000000</b></div>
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
