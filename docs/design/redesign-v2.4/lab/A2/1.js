(() => {
const style=document.createElement('style')
style.textContent=`
*{box-sizing:border-box}
body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.4 DM,Arial,sans-serif}
main{--night:#1b2c29;--lime:#dfff59;--pad:clamp(16px,3vw,32px);max-width:1160px;margin:auto;padding:0 var(--pad)}
header,header b,.line,button,.folio{display:flex;align-items:center;justify-content:space-between;gap:8px}
header{background:var(--night);color:white;margin:0 calc(-1 * var(--pad));padding:10px var(--pad);font-size:13px}
header b{font-size:20px;letter-spacing:-.05em}
.folio{padding:clamp(16px,4vw,44px) 0;border-bottom:3px solid}
h1,h2{margin:0;font:normal clamp(29px,6.4vw,72px)/1.08 Georgia,serif;letter-spacing:-.05em}
h2{font-size:clamp(24px,3vw,36px);margin:0 0 12px}
small{font:600 12px/1.4 monospace;letter-spacing:.06em;text-transform:uppercase}
.folio svg{width:clamp(50px,12vw,144px);flex:none}
section{display:grid;gap:var(--pad);padding-top:var(--pad)}
article,aside{min-width:0}
.line{padding:6px 0;border-top:1px solid #a7b5ad}
.line b{text-align:right}
.proof{margin:12px 0;color:#145944}
.proof span{display:block;color:#192a27;font-size:14px}
button{width:100%;min-height:46px;background:var(--lime);color:var(--night);border:1px solid;font:700 16px DM,Arial,sans-serif;cursor:pointer;padding:8px 16px}
button:hover{background:#c8ec36}
button:focus-visible{outline:3px solid #145944;outline-offset:3px}
button:after{content:'+';font:24px monospace}
button[aria-expanded=true]:after{content:'−'}
#review{padding:12px;background:#ffefcd;overflow-wrap:anywhere}
code{display:block;font-size:13px}
aside{background:var(--night);color:white;padding:var(--pad);font-variant-numeric:tabular-nums;align-self:start}
aside .line{border-color:#61766e}
aside .line:first-child{border:none;padding-top:0}
.total{font-size:clamp(16px,2.6vw,24px);font-weight:700;color:var(--lime)}
.group{border-left:2px solid var(--lime);padding-left:12px}
.group .line{border:none;padding:3px 0}
.dispute:before{content:'';display:inline-block;width:12px;height:12px;margin-right:6px;background:repeating-linear-gradient(120deg,#ffda95 0 3px,#764015 3px 6px)}
@media(min-width:720px){section{grid-template-columns:1fr 1fr}article{padding:12px 0}.line{padding:12px 0}.proof{margin:22px 0}.proof span{margin-top:6px}}
@media(max-width:359px){.proof span{font-size:13px}}
`
document.head.append(style)
const main=document.querySelector('main')
main.innerHTML=`
<header><b><svg aria-hidden="true" width="26" height="26" viewBox="0 0 26 26" fill="#dfff59"><path d="M0 6 13 0 26 6 13 12ZM0 9 12 15V26L0 20ZM26 9 14 15V26L26 20Z"/></svg>GuildFlow</b>Testnet · No real value</header>
<div class="folio"><h1>Northstar launch</h1>
<svg aria-hidden="true" viewBox="0 0 120 80" stroke="#192a27" fill="#f7f6ef">
<defs><pattern id="cut" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 4 4 0"/></pattern>
<g id="leaf"><path d="M4 27 60 1 116 27V31L60 57 4 31Z" fill="#192a27"/><path d="M4 27 60 1 116 27 60 53Z" fill="inherit"/></g></defs>
<use href="#leaf" y="22"/><use href="#leaf" y="11" fill="#dfff59"/><use href="#leaf"/><path d="M4 27 60 1 116 27 60 53Z" fill="url(#cut)"/><path d="M60 5 67 23 103 27 67 31 60 49 53 31 17 27 53 23Z"/><path d="M60 5V49M17 27H103"/>
</svg></div>
<section><article><h2>Delivery · v2</h2>
<div class="line">Signed<b>Public PDF</b></div>
<div class="line">Proposed<b>CSV</b></div>
<div class="proof"><b>PR #42 · Source verified</b><span>Inclusion unknown · Acceptance pending</span></div>
<button type="button" data-demo aria-controls="review" aria-expanded="false">Review allocation</button>
<div id="review" hidden><b>M1 · Payee</b><code>0x4444444444444444444444444444444444444444</code>Missing review details. Refresh before acceptance.</div>
</article>
<aside aria-label="Escrow amounts in tUSD8">
<div class="line"><small>Funded</small><b>3.000000 tUSD8</b></div>
<div class="line">Paid<b>1.200000</b></div>
<div class="line">Refunded<b>0.000000</b></div>
<div class="line total">Outstanding<b>1.800000</b></div>
<div class="group"><div class="line">Pending<b>1.500000</b></div><div class="line"><span class="dispute">Disputed</span><b>0.300000</b></div></div>
</aside></section>`
const btn=main.querySelector('button'), detail=main.querySelector('#review')
btn.onclick=()=>{
 detail.hidden=!detail.hidden
 btn.setAttribute('aria-expanded',String(!detail.hidden))
}
})()
