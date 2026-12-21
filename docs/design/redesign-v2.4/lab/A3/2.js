const main = document.querySelector('main')
const style = document.createElement('style')
style.textContent = `
*{box-sizing:border-box}
body{margin:0;background:#f7f6ef;color:#102f29;font:15px/1.4 DM,Arial,sans-serif}
header,section,footer,article div,aside div,button{display:flex;align-items:center;justify-content:space-between}
header{background:#102f29;color:white;padding:12px 5%;font-size:13px}
header strong{display:flex;gap:8px;align-items:center;font-size:21px;letter-spacing:-1px}
section,figure{width:min(90%,1140px);margin:auto}
section{padding:32px 0}
h1,h2{font:normal clamp(34px,6vw,86px)/1.08 Georgia,serif;letter-spacing:-.055em;margin:6px 0}
small{font:bold 12px monospace;text-transform:uppercase;letter-spacing:.08em}
section svg{width:21%;max-width:200px}
figure{display:grid;align-items:start;grid-template-columns:1.15fr 1fr;border-top:4px solid}
article{padding:24px 8% 0 0}
article div,aside div{padding:9px 0;border-bottom:1px solid #90a398}
article div:first-child{padding-top:0}
h2{font-size:32px;margin:22px 0 4px}
p{margin:4px 0 18px}
button{background:#dfff59;color:inherit;border:1px solid;font:inherit;font-weight:bold;padding:12px 16px;cursor:pointer;width:100%;min-height:46px}
button:hover{background:#c3e638}
button:focus-visible{outline:3px solid #145944;outline-offset:3px}
address{font-style:normal;border:1px solid #90a398;border-top:0;padding:0 12px 9px}
address p{background:#ffefcb;border-left:4px solid #ab5000;margin:0 -12px 8px;padding:8px 10px;color:#632e04;line-height:1.35}
address code{display:block;font:14px/1.35 monospace;margin-top:2px}
button[aria-expanded=true]{background:#102f29;color:white}
@media(max-width:720px){
section svg circle,section svg g path:last-child{display:none}
section svg g path{stroke-width:3}

address{font-size:14px}
}
@media(max-width:360px){
header{padding-block:8px}
section svg{max-width:54px}
article+aside{padding-block:10px}
article+aside div{padding-block:4px}
article address p{padding-block:6px;margin-bottom:5px}
article address{padding-bottom:6px}
}
code{overflow-wrap:anywhere}
aside{background:#102f29;color:white;padding:24px 8%;font-variant-numeric:tabular-nums}
footer{font-size:18px;padding-bottom:12px;border-bottom:1px solid}
aside b{letter-spacing:.02em}
aside div:nth-child(4){font-size:19px;color:#dfff59;margin-top:12px;border:0}
aside div:nth-child(n+5){margin-left:12px;border:0;padding:4px 0 4px 14px;border-left:1px solid #dfff59}
i{display:inline-block;width:12px;height:12px;background:repeating-linear-gradient(120deg,#ffc377 0 2px,transparent 2px 6px);margin-right:6px}
@media(max-width:720px){
section{padding:clamp(6px,calc(10vw - 26px),12px) 0}
section svg{width:19%}
h1{font-size:8.7vw}
figure{display:block}
article{padding:0 0 14px}
article div,aside div{padding:5px 0}
article div:first-child{padding-top:6px}
h2{font-size:23px;margin:10px 0 0}
article>p{font-size:14px;margin:2px 0 10px}
aside{padding:14px}
footer{font-size:16px;padding-bottom:6px}
aside div:nth-child(4){font-size:17px;margin:0}
}
`
document.head.append(style)
main.innerHTML = `
<header><strong><svg width="26" height="28" viewBox="0 0 26 28" aria-hidden="true"><path fill="#dfff59" d="M0 7L13 0 26 7 13 14ZM0 10L12 16V28L0 22ZM26 10L15 16V28L26 22Z"/></svg>GuildFlow</strong>Testnet · No real value</header>
<section><div><small>Delivery · v2</small><h1>Northstar launch</h1></div>
<svg viewBox="-100 -78 200 156" aria-hidden="true" stroke="currentColor" fill="none">
<defs><pattern id="lines" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><path d="M0 0V4" stroke-width="2"/></pattern></defs>
<circle r="68" stroke-dasharray="1 3"/><circle r="54"/>
${[28,0,-28].map((y,i)=>`<g transform="translate(0 ${y})"><path d="M-92 0L0 46 92 0V6L0 52 -92 6Z" fill="currentColor"/><path d="M-92 0L0 -46 92 0 0 46Z" fill="${i===1?'#dfff59':'#f7f6ef'}"/><path fill="url(#lines)" d="M-92 0L0 -46 92 0 0 46Z M-74 0L0 37 74 0 0 -37Z"/></g>`).join('')}
<path fill="currentColor" d="M0 -60L9 -33 60 -28 9 -23 0 4 -9 -23 -60 -28 -9 -33Z"/></svg></section>
<figure>
<article><div>Signed <strong>Public PDF</strong></div><div>Proposed <strong>CSV</strong></div>
<h2>PR #42 · Source verified</h2><p>Inclusion unknown · Acceptance pending</p>
<button data-demo aria-expanded="false" aria-controls="allocation">Review allocation <span aria-hidden="true">＋</span></button>
<address id="allocation" hidden><p><strong>Missing review details.</strong><br>Refresh before acceptance.</p><strong>M1 · Payee</strong><br><code>0x4444444444444444444444444444444444444444</code></address>
</article>
<aside><footer>Funded <b>3.000000 tUSD8</b></footer>
<div>Paid <b>1.200000</b></div><div>Refunded <b>0.000000</b></div>
<div>Outstanding <b>1.800000</b></div>
<div>Pending <b>1.500000</b></div><div><span><i></i>Disputed</span><b>0.300000</b></div>
</aside></figure>`
const review = main.querySelector('button')
review.onclick = () => {
  const details = main.querySelector('address')
  details.hidden = !details.hidden
  review.setAttribute('aria-expanded', String(!details.hidden))
  review.firstElementChild.textContent = details.hidden ? '＋' : '−'
}
