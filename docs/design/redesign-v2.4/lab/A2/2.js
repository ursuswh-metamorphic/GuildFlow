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
.folio svg{width:clamp(68px,18vw,154px);flex:none}
section{display:grid;gap:var(--pad);padding-top:var(--pad)}
article,aside{min-width:0}
.line{padding:6px 0;border-top:1px solid #a7b5ad}
.line b{text-align:right}
.proof{margin:4px 0 8px;border-top:2px solid;padding-top:10px}
.proof h2{display:flex;align-items:center;justify-content:space-between;margin-bottom:4px}.proof strong{font:700 15px DM,Arial,sans-serif;color:#145944;letter-spacing:0}.proof .line:first-of-type{border:0}
button{width:100%;min-height:46px;background:var(--lime);color:var(--night);border:1px solid;font:700 16px DM,Arial,sans-serif;cursor:pointer;padding:8px 16px}
button:hover{background:#c8ec36}
button:focus-visible{outline:3px solid #145944;outline-offset:3px}
button:after{content:'+';font:24px monospace}
button[aria-expanded=true]:after{content:'−'}
#review{padding:12px;background:#ffefcd;overflow-wrap:anywhere}
hr{border:0;border-top:1px solid #b89a62}code{display:block;font-size:13px}
aside{background:var(--night);color:white;padding:var(--pad);font-variant-numeric:tabular-nums;align-self:start}
aside .line{border-color:#61766e}
aside .line:first-child{border:none;padding-top:0}
.total{font-size:clamp(16px,2.6vw,24px);font-weight:700;color:var(--lime)}
.group{border-left:2px solid var(--lime);padding-left:12px}
.group .line{border:none;padding:3px 0}
.dispute:before{content:'';display:inline-block;width:12px;height:12px;margin-right:6px;background:repeating-linear-gradient(120deg,#ffda95 0 3px,#764015 3px 6px)}
@media(min-width:720px){section{grid-template-columns:1fr 1fr}article{padding:12px 0}.line{padding:12px 0}.proof{margin:22px 0}.proof h2{margin-bottom:12px}}
@media(max-width:359px){.folio{padding:12px 0}.line{padding:4px 0}}
`
document.head.append(style)
const main=document.querySelector('main')
main.innerHTML=`
<header><b><svg aria-hidden="true" width="26" height="26" viewBox="0 0 26 26" fill="#dfff59"><path d="M0 6 13 0 26 6 13 12ZM0 9 12 15V26L0 20ZM26 9 14 15V26L26 20Z"/></svg>GuildFlow</b>Testnet · No real value</header>
<div class="folio"><div><small>Delivery · v2</small><h1>Northstar launch</h1></div>
<svg aria-hidden="true" viewBox="0 0 120 80" stroke="#192a27" fill="#f7f6ef">
<g stroke-width="3" stroke-linejoin="round">
<path d="M4 48 60 23 116 48 60 78Z"/>
<path d="M4 38 60 13 116 38 60 67Z" fill="#dfff59"/>
<path d="M4 28 60 2 116 28 60 56Z" fill="#192a27"/>
</g>
<path stroke="none" d="M60 5 Q66 24 102 28 Q66 32 60 52 Q54 32 18 28 Q54 24 60 5Z"/>
</svg></div>
<section><article>
<div class="line">Signed<b>Public PDF</b></div>
<div class="line">Proposed<b>CSV</b></div>
<div class="proof"><h2>PR #42 <strong>Source verified</strong></h2><div class="line">Inclusion<b>Unknown</b></div><div class="line">Acceptance<b>Pending</b></div></div>
<button type="button" data-demo aria-controls="review" aria-expanded="false">Review allocation</button>
<div id="review" hidden><b>Missing review details</b><br>Refresh before acceptance.<hr>M1 · Payee<code>0x4444444444444444444444444444444444444444</code></div>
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
