// Tabler Icons, MIT © 2020-2026 Paweł Kuna. See 1.md.
(() => {
const style = document.createElement('style')
style.textContent = `
body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.4 DM,Arial,sans-serif}
main{max-width:960px;margin:auto;padding:0 16px 24px}
header,h2,button,.line,.mark{display:flex;align-items:center;gap:8px}
header,.line{justify-content:space-between}
header,aside{background:#1b2c29;color:#f7f6ef;padding:12px 16px}
header{margin:0 -16px 16px}
.mark{font-size:18px}
header svg{color:#dfff59}
main>.line svg,article svg{color:#145944}
aside h2{color:#f7f6ef}
strong{color:#dfff59}
svg{width:22px;height:22px;flex:none}
small{font:600 12px monospace}
h1{font:normal clamp(31px,5vw,52px)/1.1 Georgia;margin:4px 0 16px;letter-spacing:-.045em}
h2,button{font:700 16px DM,Arial,sans-serif;margin:0}
article{border-top:2px solid;padding:10px 0 14px}
p{margin:4px 0 0}
article p{margin-left:30px}article p:has(span){display:flex;flex-wrap:wrap;column-gap:16px}
aside{font-variant-numeric:tabular-nums}
strong{font-size:24px}
.line{padding:3px 0;flex-wrap:wrap}
.flag{background:repeating-linear-gradient(-55deg,#ffce79 0 2px,transparent 2px 5px);width:12px;height:16px}
.warning{color:#ffce79}
button{background:#dfff59;color:#192a27;padding:0 14px;width:100%;border:1px solid #192a27;min-height:50px;cursor:pointer}
button:hover{background:#d2ed55}
button:focus-visible{outline:3px solid #192a27;outline-offset:3px}
button span{margin-left:auto;font-size:24px}
button span::after{content:'+';font-size:20px}
button[aria-expanded=true] span::after{content:'−'}
#details{padding:12px;background:#fff0d7;color:#64390a;overflow-wrap:anywhere}
code{display:block;font:13px/1.4 monospace;margin-bottom:10px}
#details .mark{font-weight:bold}
@media(max-width:699px){aside{margin-top:14px}article{padding:8px 0 10px}aside .line{padding:2px 0}}
@media(min-width:700px){section{display:grid;grid-template-columns:1fr 1fr;gap:28px}article{padding:16px 0}article p{margin-top:10px}aside{padding:18px 22px}.line{padding:6px 0}}
`
document.head.append(style)
const main = document.querySelector('main')
main.innerHTML = `
<header><b class="mark"><svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M1 6 12 0 23 6 12 12ZM1 8 11 14V24L1 18ZM13 14 23 8V18L13 24Z"/></svg>GuildFlow</b><small>Testnet</small></header>
<div class="line"><b class="mark"><svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 4h4l3 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2"/></svg> Project</b><small>Delivery · v2</small></div>
<h1>Northstar launch</h1>
<section><div>
<article><h2><svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"><path d="M14 3v4a1 1 0 0 0 1 1h4"/><path d="M17 21H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7l5 5v11a2 2 0 0 1-2 2M9 9h1m-1 4h6m-6 4h6"/></g></svg>Terms</h2><p><span>Signed · <b>Public PDF</b></span> <span>Proposed · <b>CSV</b></span></p></article>
<article><h2><svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"><path d="M4 18a2 2 0 1 0 4 0a2 2 0 1 0-4 0M4 6a2 2 0 1 0 4 0a2 2 0 1 0-4 0m12 12a2 2 0 1 0 4 0a2 2 0 1 0-4 0M6 8v8"/><path d="M11 6h5a2 2 0 0 1 2 2v8"/><path d="m14 9l-3-3l3-3"/></g></svg>Evidence</h2><p><b>PR #42</b> · Source verified<br>Inclusion unknown<br>Acceptance pending</p></article>
<button data-demo aria-expanded="false" aria-controls="details"><svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"><path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h4.5M19 11V7a2 2 0 0 0-2-2h-2"/><path d="M9 5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2m6 13a3 3 0 1 0 6 0a3 3 0 1 0-6 0m5.2 2.2L22 22"/></g></svg>Review allocation<span aria-hidden="true"></span></button>
<div id="details" hidden><b>M1 · Missing review details</b><p>Payee<code>0x4444444444444444444444444444444444444444</code></p><p class="mark" style="font-size:15px"><svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 11A8.1 8.1 0 0 0 4.5 9M4 5v4h4m-4 4a8.1 8.1 0 0 0 15.5 2m.5 4v-4h-4"/></svg>Refresh before acceptance.</p></div>
</div><div>
<aside><h2><svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"><path d="M9 14c0 1.657 2.686 3 6 3s6-1.343 6-3s-2.686-3-6-3s-6 1.343-6 3"/><path d="M9 14v4c0 1.656 2.686 3 6 3s6-1.344 6-3v-4M3 6c0 1.072 1.144 2.062 3 2.598s4.144.536 6 0S15 7.072 15 6s-1.144-2.062-3-2.598s-4.144-.536-6 0S3 4.928 3 6"/><path d="M3 6v10c0 .888.772 1.45 2 2"/><path d="M3 11c0 .888.772 1.45 2 2"/></g></svg>Outstanding funds</h2>
<div class="line"><strong>1.800000</strong> tUSD8</div>
<div class="line">Funded <b>3.000000</b></div>
<div class="line">Paid <b>1.200000</b></div>
<div class="line">Refunded <b>0.000000</b></div>
<div style="border-top:1px solid #81918c;margin-top:6px;padding-top:6px"><small>Included in outstanding</small></div>
<div class="line">Pending <b>1.500000</b></div>
<div class="line warning"><span class="mark" style="font-size:15px"><svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v4m-1.637-9.409L2.257 17.125a1.914 1.914 0 0 0 1.636 2.871h16.214a1.914 1.914 0 0 0 1.636-2.87L13.637 3.59a1.914 1.914 0 0 0-3.274 0M12 16h.01"/></svg>Disputed</span><b class="mark" style="font-size:15px"><i class="flag"></i>0.300000</b></div>
</aside>
</div></section>`
const button = main.querySelector('button')
const details = main.querySelector('#details')
button.onclick = () => {
  details.hidden = !details.hidden
  button.setAttribute('aria-expanded', String(!details.hidden))
  if (!details.hidden) details.scrollIntoView({block:'nearest'})
}
})()
