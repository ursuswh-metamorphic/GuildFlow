// Tabler Icons, MIT, Copyright (c) 2020-2026 Paweł Kuna. See 1.md.
(()=>{
const [folder,file,pr,clipboard,coins,refresh]=[
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\" d=\"M5 4h4l3 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2\"/></svg>\n",
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\"><path d=\"M14 3v4a1 1 0 0 0 1 1h4\"/><path d=\"M17 21H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7l5 5v11a2 2 0 0 1-2 2\"/></g></svg>",
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\"><path d=\"M4 18a2 2 0 1 0 4 0a2 2 0 1 0-4 0M4 6a2 2 0 1 0 4 0a2 2 0 1 0-4 0m12 12a2 2 0 1 0 4 0a2 2 0 1 0-4 0M6 8v8\"/><path d=\"M11 6h5a2 2 0 0 1 2 2v8\"/><path d=\"m14 9l-3-3l3-3\"/></g></svg>\n",
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\"><path d=\"M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2\"/><path d=\"M9 5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2\"/></g></svg>",
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><g fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\"><path d=\"M9 14c0 1.657 2.686 3 6 3s6-1.343 6-3s-2.686-3-6-3s-6 1.343-6 3\"/><path d=\"M9 14v4c0 1.656 2.686 3 6 3s6-1.344 6-3v-4M3 6c0 1.072 1.144 2.062 3 2.598s4.144.536 6 0S15 7.072 15 6s-1.144-2.062-3-2.598s-4.144-.536-6 0S3 4.928 3 6\"/><path d=\"M3 6v10c0 .888.772 1.45 2 2\"/><path d=\"M3 11c0 .888.772 1.45 2 2\"/></g></svg>\n",
  "<svg aria-hidden=\"true\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><path fill=\"none\" stroke=\"currentColor\" stroke-linecap=\"round\" stroke-linejoin=\"round\" stroke-width=\"2\" d=\"M20 11A8.1 8.1 0 0 0 4.5 9M4 5v4h4m-4 4a8.1 8.1 0 0 0 15.5 2m.5 4v-4h-4\"/></svg>\n"
]
const style=document.createElement('style')
style.textContent=`
body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.35 DM,Arial,sans-serif}
main{max-width:1040px;margin:auto;padding:0 clamp(16px,4vw,48px) 20px}
.line,.pair,button{display:flex;align-items:center;gap:8px}
.line{justify-content:space-between}
svg{width:22px;height:22px;flex:none}
small{font:11px monospace;letter-spacing:.035em}
.bar{background:#1b2c29;color:#fff;padding:10px 14px;font-size:19px}
.bar svg{color:#dfff59}
.context{margin:10px 0 2px;color:#145944}
h1{font:normal clamp(30px,6vw,48px)/1.08 Georgia,serif;margin:0 0 12px;letter-spacing:-.035em}
.grid{display:grid;gap:12px}
h2{font-size:16px;margin:0;border-top:2px solid;padding:6px 0 2px}
h2 svg{color:#145944}
.info .line{padding:2px 0;margin-left:30px}
.info .line+h2{margin-top:6px}
button{margin-top:10px;background:#dfff59;color:#192a27;padding:10px 14px;font:inherit;font-weight:bold;border:1px solid;min-height:46px;width:100%;cursor:pointer}
button:focus-visible{outline:3px solid #145944;outline-offset:2px}
button:hover{background:#cdf045}
button:after{content:'+';margin-left:auto;font-size:19px}
button[aria-expanded=true]{background:#145944;color:white}
button[aria-expanded=true]:after{content:'−'}
#allocation{background:#ffefcb;padding:12px;overflow-wrap:anywhere}
code{display:block;margin:5px 0 8px;font-size:13px;line-height:1.5}
.money{background:#1b2c29;color:#f7f6ef;padding:14px 16px;font-variant-numeric:tabular-nums}
.money .line{padding:3px 0}
.amount{font-size:21px}
.meter{height:14px;display:grid;grid-template-columns:4fr 5fr 1fr;gap:2px;margin:8px 0}
.paid{background:#b6d9ca}
.pending{background:#dfff59}
.dispute{background:repeating-linear-gradient(-55deg,#ffcf86 0 3px,#714728 3px 5px)}
i{display:block;width:11px;height:11px;box-sizing:border-box}
.zero{border:1px solid}
.money .part,.money .total{border-top:1px solid #74847d;padding-top:6px;margin-top:5px}
.money .total{color:#dfff59}
@media(min-width:720px){.grid{grid-template-columns:1fr 1fr;gap:28px;align-items:start}.money{padding:22px}.money .line{padding:8px 0}.meter{height:24px;margin:14px 0}.context{margin-top:28px}.info .line{padding:5px 0}h2{padding-top:10px}h1{margin-bottom:24px}}
`
document.head.append(style)
const main=document.querySelector('main')
main.innerHTML=`
<div class="line bar"><strong class="pair"><svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M12 0 23 6 12 12 1 6ZM1 8l10 6v10L1 18ZM23 8 13 14v10l10-6Z"/></svg>GuildFlow</strong><small>Testnet · Synthetic</small></div>
<div class="line context"><strong class="pair">${folder}Project</strong><small>Delivery · v2</small></div>
<h1>Northstar launch</h1>
<div class="grid"><section class="info">
<h2 class="pair">${file}Terms</h2>
<div class="line">Public PDF<b>Signed</b></div>
<div class="line">CSV<span>Proposed</span></div>
<h2 class="pair">${pr}Evidence</h2>
<div class="line">PR #42<b>Source verified</b></div>
<div class="line">Inclusion<span>Unknown</span></div>
<div class="line">Acceptance<span>Pending</span></div>
<button data-demo aria-expanded="false" aria-controls="allocation">${clipboard}Review allocation</button>
<div id="allocation" hidden><b>M1 · Missing review details</b><br>Payee<code>0x4444444444444444444444444444444444444444</code><strong class="pair">${refresh}Refresh before acceptance</strong></div>
</section>
<section class="money" aria-label="Funds in tUSD8">
<div class="line"><strong class="pair">${coins}Funded</strong><span><b class="amount">3.000000</b> tUSD8</span></div>
<div class="meter" aria-hidden="true"><span class="paid"></span><span class="pending"></span><span class="dispute"></span></div>
<div class="line"><span class="pair"><i class="paid"></i>Paid</span><b>1.200000</b></div>
<div class="line"><span class="pair"><i class="zero"></i>Refunded</span><b>0.000000</b></div>
<div class="line part"><span class="pair"><i class="pending"></i>Pending</span><b>1.500000</b></div>
<div class="line"><span class="pair"><i class="dispute"></i>Disputed</span><b>+  0.300000</b></div>
<div class="line total">Outstanding<b class="amount">= 1.800000</b></div>
</section></div>`
const button=main.querySelector('[data-demo]'), panel=main.querySelector('#allocation')
button.onclick=()=>{panel.hidden=!panel.hidden;button.setAttribute('aria-expanded',String(!panel.hidden))}
})()
