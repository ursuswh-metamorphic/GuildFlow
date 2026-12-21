// Tabler Icons, MIT, Copyright (c) 2020-2026 Paweł Kuna. See 1.md.
(()=>{
const [folder,file,pr,record,coins,scale,refresh]=[
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\" d=\"M5 4h4l3 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2\"/></svg>\n",
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\"><path d=\"M14 3v4a1 1 0 0 0 1 1h4\"/><path d=\"M17 21H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7l5 5v11a2 2 0 0 1-2 2M9 9h1m-1 4h6m-6 4h6\"/></g></svg>\n",
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\"><path d=\"M4 18a2 2 0 1 0 4 0a2 2 0 1 0-4 0M4 6a2 2 0 1 0 4 0a2 2 0 1 0-4 0m12 12a2 2 0 1 0 4 0a2 2 0 1 0-4 0M6 8v8\"/><path d=\"M11 6h5a2 2 0 0 1 2 2v8\"/><path d=\"m14 9l-3-3l3-3\"/></g></svg>\n",
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\"><path d=\"M14 3v4a1 1 0 0 0 1 1h4\"/><path d=\"M12 21H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7l5 5v4.5\"/><path d=\"M14 17.5a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0-5 0m4.5 2L21 22\"/></g></svg>",
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\"><path d=\"M9 14c0 1.657 2.686 3 6 3s6-1.343 6-3s-2.686-3-6-3s-6 1.343-6 3\"/><path d=\"M9 14v4c0 1.656 2.686 3 6 3s6-1.344 6-3v-4M3 6c0 1.072 1.144 2.062 3 2.598s4.144.536 6 0S15 7.072 15 6s-1.144-2.062-3-2.598s-4.144-.536-6 0S3 4.928 3 6\"/><path d=\"M3 6v10c0 .888.772 1.45 2 2\"/><path d=\"M3 11c0 .888.772 1.45 2 2\"/></g></svg>\n",
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\" d=\"M7 20h10M6 6l6-1l6 1m-6-3v17m-3-8L6 6l-3 6a3 3 0 0 0 6 0m12 0l-3-6l-3 6a3 3 0 0 0 6 0\"/></svg>",
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\" d=\"M20 11A8.1 8.1 0 0 0 4.5 9M4 5v4h4m-4 4a8.1 8.1 0 0 0 15.5 2m.5 4v-4h-4\"/></svg>\n"
]
const style=document.createElement('style')
style.textContent=`
body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.35 DM,Arial,sans-serif}
main{max-width:1040px;margin:auto;padding:0 clamp(16px,4vw,48px) 20px}
.b2,.b2 button,.b2 strong,.b2 span{display:flex;align-items:center;gap:8px}
.b2{justify-content:space-between}
.b2 svg{width:22px;height:22px;flex:none}
.b2 small{font:12px monospace;letter-spacing:.04em}
.b2bar{background:#1b2c29;color:#fff;padding:12px 16px;font-size:19px}
.b2bar svg{color:#dfff59}
.b2title{margin:14px 0 4px;color:#145944}
h1{font:normal clamp(31px,5vw,48px)/1.08 Georgia,serif;margin:0 0 16px;letter-spacing:-.03em}
.b2page{display:grid;gap:16px}
.b2row{border-top:2px solid;padding:8px 0}
.b2row strong{font-size:17px}
.b2row p{margin:4px 0 0 30px}
.b2 button{background:#dfff59;color:#192a27;padding:12px 16px;font:inherit;font-weight:bold;border:1px solid;justify-content:center;width:100%;cursor:pointer}
.b2 button:focus-visible{outline:3px solid #145944;outline-offset:2px}
.b2 button:hover{background:#cdf045}
.b2 button svg{width:25px;height:25px}.b2row svg{color:#145944}.b2 button:after{content:'+';margin-left:auto;font-size:20px}
.b2 button[aria-expanded=true]:after{content:'−'}
#allocation{background:#ffefcb;padding:12px;overflow-wrap:anywhere}
#allocation code{display:block;margin:4px 0 10px;font-size:13px;line-height:1.5}
.b2money{background:#1b2c29;color:#f7f6ef;padding:16px;font-variant-numeric:tabular-nums}
.b2money b{font-size:clamp(24px,4vw,32px)}
.b2money .b2{padding:3px 0}
.b2money .b2:first-child{border-bottom:1px solid #74847d;padding-bottom:10px;margin-bottom:5px}
.b2money .total{border-top:1px solid #74847d;margin-top:6px;padding-top:8px;color:#dfff59}
.b2money .part{margin-left:5px;border-left:2px solid #84988f;padding-left:10px}.b2money .case{color:#ffdc9b}
.case span:after{content:'';width:22px;height:10px;background:repeating-linear-gradient(-55deg,currentColor 0 2px,transparent 2px 5px)}
@media(min-width:720px){.b2page{grid-template-columns:1fr 1fr;gap:28px;align-items:start}.b2money{padding:22px}.b2money .b2{padding:7px 0}.b2row{padding:14px 0}.b2title{margin-top:32px}}
`
document.head.append(style)
const main=document.querySelector('main')
main.innerHTML=`
<div class="b2 b2bar"><strong><svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0 23 6 12 12 1 6ZM1 8l10 6v10L1 18ZM23 8 13 14v10l10-6Z"/></svg>GuildFlow</strong><small>Testnet</small></div>
<div class="b2 b2title"><strong>${folder}Project</strong><small>Delivery · v2</small></div>
<h1>Northstar launch</h1>
<div class="b2page"><section>
<div class="b2row"><div class="b2"><strong>${file}Terms</strong></div><p>Signed · <b>Public PDF</b><br>Proposed · <b>CSV</b></p></div>
<div class="b2row"><div class="b2"><strong>${pr}Evidence</strong></div><p><b>PR #42</b> source verified</p><p>Inclusion unknown<br>Acceptance pending</p></div>
<div class="b2"><button data-demo aria-expanded="false" aria-controls="allocation">${record}Review allocation</button></div>
<div id="allocation" hidden><b>M1 · Payee</b><code>0x4444444444444444444444444444444444444444</code><b>Missing review details</b><div class="b2"><strong>${refresh}Refresh before acceptance</strong></div></div>
</section><section class="b2money">
<div class="b2"><strong>${coins}Funds</strong><small>tUSD8</small></div>
<div class="b2">Funded<strong>3.000000</strong></div>
<div class="b2">Paid<strong>1.200000</strong></div>
<div class="b2">Refunded<strong>0.000000</strong></div>
<div class="b2 total">Outstanding<b>1.800000</b></div>
<div class="b2 part">Pending<strong>1.500000</strong></div>
<div class="b2 part case"><span>${scale}Disputed</span><strong>0.300000</strong></div>

</section></div>`
const button=main.querySelector('[data-demo]'), panel=main.querySelector('#allocation')
button.onclick=()=>{panel.hidden=!panel.hidden;button.setAttribute('aria-expanded',String(!panel.hidden))}
})()
