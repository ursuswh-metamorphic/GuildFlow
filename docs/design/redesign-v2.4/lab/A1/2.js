(() => {
const style = document.createElement('style')
style.textContent = `
*{box-sizing:border-box}
body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.4 DM,Arial,sans-serif;font-variant-numeric:tabular-nums}
main{width:min(1120px,100% - 32px);margin:auto}
header,article,footer,li,button{display:flex;align-items:center;justify-content:space-between;gap:8px}
header{padding:14px 0;border-bottom:3px solid}
header strong{display:flex;align-items:center;gap:8px;font-size:20px;letter-spacing:-1px}
small,h2{font:600 11px/1.4 monospace;text-transform:uppercase;letter-spacing:.09em;margin:0}
article{padding:16px 0}
h1{font:normal clamp(28px,6vw,72px)/1.1 Georgia;letter-spacing:-.055em;margin:6px 0 0}
article svg{width:clamp(68px,16vw,174px);flex:none}
section{display:grid;grid-template-columns:1.2fr 1fr;align-items:start;border-top:2px solid}
aside{background:#132f29;color:#f7f6ef;padding:clamp(16px,3vw,36px)}
div,aside{min-width:0}
ul{padding:0;margin:0;list-style:none}
li{padding:9px 0;border-bottom:1px solid #83978f80}
li b{text-align:right}
.left{padding:32px 48px 32px 0}
.left h2{color:#145944}
.proof{margin-top:24px}
button{background:#dfff59;color:#132f29;width:100%;padding:11px 16px;border:1px solid;font:700 16px DM,Arial,sans-serif;cursor:pointer;margin-top:20px}
button:hover{background:#c3ed32}
button:focus-visible{outline:3px solid #145944;outline-offset:3px}
button:after{content:'+';font:18px monospace}
button[aria-expanded=true]:after{content:'−'}
p{margin:0}
#allocation{background:#fff0cf;border-left:4px solid #a04a0c;padding:10px 12px}
#allocation p+p{margin-top:6px;font-size:14px}
.parts{border-left:2px solid #dfff59;padding-left:12px;margin:6px 0 0 5px}
.parts li{border:0;padding:4px 0}
footer{color:#dfff59}
code{display:block;overflow-wrap:anywhere;font-size:14px}
footer{padding-top:18px;align-items:baseline}
footer b{font-size:clamp(21px,3vw,34px);letter-spacing:-.04em}



.stripe{display:inline-block;width:12px;height:12px;margin-right:6px}
@media(max-width:850px){
section{display:block}
.left{padding:8px 0}
.proof{margin-top:10px}
li{padding:5px 0}
button{margin-top:12px}
header{padding:9px 0}
article{padding:10px 0}
aside{padding:10px 16px}

footer{padding-top:8px}
}
`
document.head.append(style)
document.querySelector('main').innerHTML = `
<header><strong><svg aria-hidden="true" width="26" height="28" viewBox="0 0 26 28" fill="currentColor"><path d="M1 7L13 1L25 7L13 13Z M1 9L12 15V27L1 21Z M14 15L25 9V21L14 27Z"/></svg>GuildFlow</strong><b style="font-size:12px">Testnet · No real value</b></header>
<article><div><small>Delivery · v2</small><h1>Northstar launch</h1></div>
<svg viewBox="0 0 160 118" aria-hidden="true" stroke="#192a27" stroke-width="1.5">
<defs><g id="leaf"><path fill="#192a27" d="M4 34L80 1L156 34V40L80 73L4 40Z"/><path d="M4 34L80 1L156 34L80 67Z"/></g></defs>
<use href="#leaf" y="44" fill="#f7f6ef"/><use href="#leaf" y="22" fill="#dfff59"/><use href="#leaf" fill="#f7f6ef"/>
<path fill="#192a27" d="M80 10L91 28L132 34L91 40L80 58L69 40L28 34L69 28Z"/></svg></article>
<section><div class="left">
<ul><li>Signed <b>Public PDF</b></li><li>Proposed <b>CSV</b></li></ul>
<div class="proof"><b>PR #42 · Source verified</b><br>Inclusion unknown · Acceptance pending</div>
<button data-demo aria-expanded="false" aria-controls="allocation">Review allocation</button>
<div id="allocation" hidden><p><b>M1 · Payee</b><code>0x4444444444444444444444444444444444444444</code></p><p>Missing review details. Refresh before acceptance.</p></div>
</div><aside>
<ul><li>Funded <b>3.000000 tUSD8</b></li><li>Paid <b>1.200000</b></li><li>Refunded <b>0.000000</b></li></ul>
<footer>Outstanding <b>1.800000</b></footer>
<ul class="parts"><li>Pending <b>1.500000</b></li><li><span><i class="stripe"></i>Disputed</span><b>0.300000</b></li></ul>
</aside></section>`
const button = document.querySelector('[data-demo]')
button.onclick = () => {
  const detail = document.getElementById('allocation')
  detail.hidden = !detail.hidden
  button.setAttribute('aria-expanded', String(!detail.hidden))
}
})()
