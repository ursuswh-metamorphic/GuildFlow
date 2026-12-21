(() => {
const scenes = [
 ['Landing','Trace a delivery','Signed|Public PDF','PR #42|Source verified','Acceptance|Pending','Check delivery against the signed PDF before accepting a share.'],
 ['Value','What remains open?','Paid|1.200000','Pending|1.500000','Disputed|0.300000','Outstanding includes both pending and disputed funds.'],
 ['Onboarding','Find your brief','Project|Northstar launch','Terms|Delivery · v2','Milestone|M1','Read the signed Public PDF requirement before collecting evidence.'],
 ['Agreement','Read the terms','Version|Delivery · v2','Signed|Public PDF','Proposed|CSV','A proposal leaves the signed PDF requirement in place.'],
 ['Proof','Inspect PR #42','Source|Verified','Inclusion|Unknown','Acceptance|Pending','Check the inclusion proof separately. A verified source cannot establish quality.'],
 ['AI','Check the suggestion','AI role|Advisory','Signed|Public PDF','Proposed|CSV','Compare suggestions with the original discussion. AI cannot sign or release funds.'],
 ['Scope','Compare formats','Delivery · v2|Public PDF','Proposal|CSV','Signed scope|Public PDF','Keep the PDF in scope. Changes require agreement from all parties.'],
 ['Team','Who decides?','Contributor|Submit proof','Client|Review share','Team vote|Advisory','A vote cannot replace a signature. Acceptance is pending.'],
 ['Funding','Follow the funds','Funded|3.000000','Paid|1.200000','Outstanding|1.800000','Refunded 0.000000 tUSD8. Outstanding includes 0.300000 tUSD8 in dispute.'],
 ['Settlement','Review allocation','Milestone|M1','Review details|Missing','Acceptance|Pending','Payee 0x4444444444444444444444444444444444444444 · Refresh before acceptance.'],
 ['Loading','Wait for the record','While loading|Wait','If unavailable|Retry','If empty|No records','An unavailable read leaves the balance unknown. Never assume zero.']
]
const raw = new URLSearchParams(location.search).get('scene')
const i = /^(10|[0-9])$/.test(raw) ? Number(raw) : 0
const [topic,title,...items] = scenes[i], note = items.pop()
const style = document.createElement('style')
style.textContent = `
*{box-sizing:border-box}body{margin:0;background:#f7f6ef;color:#102e28;font:16px DM,Arial,sans-serif;font-variant-numeric:tabular-nums}
main{max-width:1096px;margin:auto;padding:0 clamp(12px,4vw,40px)}
header,nav,li,button{display:flex;align-items:center;justify-content:space-between}
header{background:#102e28;color:white;padding:14px 16px;font-size:13px}
strong{font-size:20px;display:flex;align-items:center;gap:8px}
nav,small{font:12px monospace;text-transform:uppercase;letter-spacing:.05em}
nav{margin:28px 0 12px;border-top:2px solid;padding-top:10px}
h1{font:normal clamp(30px,6vw,72px)/1 Georgia;letter-spacing:-.045em;margin:0 0 24px}
article{display:grid;grid-template-columns:44% 56%;background:#cbe2d6;border:1px solid}
figure{margin:0;display:grid;place-items:center;background:radial-gradient(#98baab .8px,transparent 1px) 0 0/10px 10px}
figure svg{width:100%;height:322px}
section{padding:28px;background:#102e28;color:white;min-width:0}
small{color:#dfff59}ol{padding:0;margin:16px 0 20px}
li{padding:14px 4px;border-top:1px solid #78968a;gap:8px}
li span{margin-right:auto}li b{text-align:right}
em{font:12px monospace;border:1px solid;padding:3px}
button{font:inherit;font-weight:bold;cursor:pointer;background:#dfff59;color:#102e28;border:0;min-height:46px;padding:0 16px;gap:24px}
button:focus-visible{outline:3px solid white;outline-offset:3px}
output{display:block;overflow-wrap:anywhere;line-height:1.45;font-size:15px}
output:not(:empty){margin-top:14px}
@media(max-width:720px){article{display:block}figure svg{height:174px}section{padding:16px}nav{margin:16px 0 10px;font-size:11px}h1{margin-bottom:14px}li{font-size:14px;padding:9px 0;gap:6px}ol{margin:10px 0 14px}header{padding:10px}small{font-size:11px}}
`
document.head.append(style)
const main=document.querySelector('main')
main.innerHTML=`<header><strong><svg width="26" height="26" fill="#dfff59" aria-hidden="true"><path d="M0 6L13 0 26 6 13 12ZM0 9L12 15V26L0 20ZM26 9L14 15V26L26 20Z"/></svg>GuildFlow</strong>Testnet · Demo</header>
<nav>Northstar launch <span>${String(i+1).padStart(2,'0')} / ${topic}</span></nav>
<h1>${title}</h1><article><figure aria-hidden="true"><svg viewBox="0 0 300 252">
<defs><pattern id="etch" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(26)"><path stroke="#102e28" d="M0 0V4"/></pattern></defs>
<path stroke="#102e28" stroke-dasharray="3 4" d="M42 74V185M258 74V185M150 30V232"/>
${[2,1,0].map(j=>`<g transform="translate(150 ${74+j*51})"><g data-layer="${j}" stroke="#102e28">
<path fill="#102e28" d="M-108 0L0 -48 108 0V9L0 57 -108 9Z"/>
<path fill="${j===1?'#dfff59':'#fffef7'}" d="M-108 0L0 -48 108 0 0 48Z"/>
<path fill="url(#etch)" fill-rule="evenodd" d="M-108 0L0 -48 108 0 0 48ZM-78 0L0 -35 78 0 0 35Z"/>
<path fill="none" stroke-width="6" d="M-53 0L0 -23 53 0 0 23Z"/>
<path d="M108 0H124"/><circle cx="130" r="13" fill="#102e28"/><text x="130" y="5" text-anchor="middle" stroke="none" fill="white" font-size="15">${j+1}</text></g></g>`).join('')}
</svg></figure><section><small>Delivery · v2${[1,8].includes(i)?' / tUSD8':''}</small>
<ol>${items.map((s,k)=>{const [a,b]=s.split('|');return `<li><em>${k+1}</em><span>${a}</span><b>${b}</b></li>`}).join('')}</ol>
<button data-demo>${i===9?'Review allocation':'Explain this view'} <span aria-hidden="true">→</span></button><output></output></section></article>`
const btn=main.querySelector('button')
btn.onclick=()=>{
 main.getAnimations({subtree:true}).forEach(a=>a.cancel())
 btn.textContent='Replay explanation ↻'
 const out=main.querySelector('output')
 out.textContent=note
 if(matchMedia('(prefers-reduced-motion: reduce)').matches)return
 main.querySelectorAll('li').forEach((row,k)=>{
 const timing={duration:900,delay:k*770,easing:'ease-in-out'}
 main.querySelector('[data-layer="'+k+'"]').animate({transform:['none','translateY(-15px)','translateY(-15px)','none']},timing)
 row.animate([{},{background:'#dfff59',color:'#102e28'},{background:'#dfff59',color:'#102e28'},{}],timing)
 })
 out.animate([{opacity:0},{opacity:1}],{delay:2200,duration:250,fill:'backwards'})
}
})()
