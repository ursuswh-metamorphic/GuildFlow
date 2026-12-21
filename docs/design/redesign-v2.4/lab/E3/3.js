(() => {
const chapters = [
 ['Welcome','Trace a delivery','Signed terms|Public PDF','PR #42|Source verified','Acceptance|Pending','Compare PR #42 with the signed PDF before accepting.'],
 ['Value','Three separate checks','Source|Verified','Inclusion|Unknown','Acceptance|Pending','Review PR #42 for quality separately from its verified source.'],
 ['Getting started','Find your brief','Project|Northstar launch','Work|Delivery · v2','Milestone|M1','Match the project, version and milestone before reviewing evidence.'],
 ['Agreement','Read the signed terms','Version|Delivery · v2','Signed|Public PDF','Proposed|CSV','Follow the signed PDF requirement while CSV remains a proposal.'],
 ['Evidence','Trace PR #42','Source|Verified','Inclusion|Unknown','Acceptance|Pending','Check the batch proof separately. It cannot establish quality.'],
 ['AI assistance','Keep decisions human','Reference|Delivery · v2','AI role|Advisory','Acceptance|Pending','Check suggestions against the original conversation. AI cannot sign or release funds.'],
 ['Scope','Compare the change','Signed|Public PDF','Proposed|CSV','Active|Delivery · v2','Collect every signature before changing terms. Votes are advisory.'],
 ['Team','Review allocation','Milestone|M1','Payee|0x'+'4'.repeat(40),'Review details|Missing','Refresh before acceptance. Check the recipient against the signed terms.'],
 ['Funding','Follow the funds','Funded|3.000000','Paid|1.200000','Outstanding|1.800000','Subtract paid and refunded amounts from funding. Refunds total 0.000000 tUSD8.'],
 ['Settlement','Outstanding funds','Pending|1.500000','Disputed|0.300000','Outstanding|1.800000','Add pending and disputed shares once to find the outstanding balance.'],
 ['Loading','Waiting for details','Milestone|M1','Review details|Missing','Allocation|Unknown','Refresh before acceptance. Keep unavailable amounts marked unknown.']
]
const n = Number(new URLSearchParams(location.search).get('scene'))
const [label,title,...items] = chapters[n] || chapters[0]
const note = items.pop()
const style = document.createElement('style')
style.textContent = `
*{box-sizing:border-box}body{margin:0;background:#f7f6ef;color:#102f29;font:15px/1.45 DM,Arial,sans-serif}
header,article,footer,.line,figure{display:flex;align-items:center;justify-content:space-between}
header{background:#102f29;color:white;padding:12px 5%;font-size:13px}
header b{display:flex;align-items:center;gap:8px;font-size:20px;letter-spacing:-.7px}
section{width:min(90%,1080px);margin:clamp(20px,6vh,68px) auto}
small,i{font:600 12px monospace;text-transform:uppercase;letter-spacing:1px}
h1{font:normal clamp(32px,5vw,70px)/1 Georgia;letter-spacing:-.045em;margin:12px 0 24px}
article{border:1px solid;background:#cbe2d6}figure{margin:0;width:43%;justify-content:center;background:radial-gradient(#102f2930 .7px,transparent 1px) 0 0/9px 9px}
figure svg{width:85%;height:clamp(280px,30vw,380px)}
aside{width:57%;background:#fffef8;align-self:stretch;padding:4%;display:grid;align-content:center;border-left:1px solid}
.line{gap:8px;border-top:1px solid #9eb2a8;padding:16px 0;font-variant-numeric:tabular-nums}
.line b{margin-left:auto;text-align:right;overflow-wrap:anywhere;min-width:0}
i{background:#102f29;color:white;padding:5px;font-style:normal}
footer{background:#102f29;color:white;padding:24px 4%;gap:20px}
button{background:#dfff59;font:700 15px DM,Arial;color:#102f29;border:0;padding:0 18px;min-height:46px;white-space:nowrap;cursor:pointer}
button:focus-visible{outline:3px solid white;outline-offset:3px}
p{margin:0;max-width:54ch}
@media(max-width:680px){article,footer{display:block}figure,aside{width:100%}aside{border:0;border-top:1px solid;padding:10px 14px}figure svg{height:146px}h1{margin:6px 0 14px}.line{padding:8px 0;font-size:14px}.line:first-child{border:0}footer{padding:14px;font-size:14px}button{margin-top:12px;width:100%}section{margin:18px auto}small{font-size:10px}}
`
style.textContent += `
.controls{display:flex;align-items:center;gap:14px;justify-content:space-between}
.controls output{font:600 12px monospace;white-space:nowrap}
.controls button{width:156px;margin:0}
@media(max-width:680px){.controls{margin-top:12px;gap:8px}.controls button{max-width:60%;padding-inline:6px;font-size:14px}figure svg{height:132px}}
.disputed b:before{content:"";display:inline-block;width:10px;height:12px;margin-right:5px;background:repeating-linear-gradient(120deg,#92490c 0 2px,#ffefcf 2px 4px)}aside small{margin-bottom:10px}
.line{padding-inline:8px}
.line.active{background:#dfff59;box-shadow:inset 4px 0 #102f29}
.line.active i:before{content:"▶ ";font-size:10px}
.line i{min-width:40px;text-align:center}
.total{border-top:3px double #102f29;font-weight:bold}
.plate.active path:nth-child(2){fill:#dfff59}
.plate.active{transform:translateX(22px)}
@media(prefers-reduced-motion:no-preference){.plate{transition:transform .28s ease-out}}
@media(max-width:680px){.line{gap:5px}.line i{min-width:36px;padding:4px 2px;white-space:nowrap}.line b{max-width:55%}}
`
document.head.append(style)
const main = document.querySelector('main')
main.innerHTML = `<header><b><svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true"><path fill="#dfff59" d="M1 7L14 0 27 7 14 14ZM1 10L12 16V28L1 22ZM16 16L27 10V22L16 28Z"/></svg>GuildFlow</b>Testnet · Synthetic</header>
<section><small>Northstar launch / ${label}</small><h1>${title}</h1>
<article><figure><svg aria-hidden="true" viewBox="-145 -56 290 250" fill="#102f29" stroke="#102f29">
<defs><pattern id="hatch" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(26)"><path d="M0 0V4"/></pattern></defs>
<path d="M-110 0V136M110 0V136M0 50V180" stroke-dasharray="2 3"/>
${[2,1,0].map(j=>`<g transform="translate(0 ${j*65})"><g class="plate">
<path d="M-110 0L0 49 110 0V9L0 58 -110 9Z"/>
<path fill="#fffef8" d="M-110 0L0 -49 110 0 0 49Z"/>
<path fill="url(#hatch)" fill-rule="evenodd" d="M-110 0L0 -49 110 0 0 49ZM-72 0L0 -32 72 0 0 32Z"/>
<path fill="none" stroke-width="4" d="M-56 0L0 -24 56 0 0 24Z"/>
<text stroke="none" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="22" y="7">0${j+1}</text></g></g>`).join('')}</svg></figure>
<aside><small>Delivery · v2 ${[8,9].includes(n)?'/ tUSD8':''}</small>
${items.map((s,j)=>{const [k,v]=s.split('|');return `<div class="line${j===1&&n===9?" disputed":""}${j===2&&[8,9].includes(n)?" total":""}"><i>0${j+1}</i>${k}<b>${j===1&&n===9?"+ ":j===1&&n===8?"− ":j===2&&[8,9].includes(n)?"= ":""}${v}</b></div>`}).join('')}</aside></article>
<footer><p>${note}</p><div class="controls"><output aria-label="Guide progress">3 steps</output><button data-demo>▶ Walk through</button></div></footer></section>`
const button=main.querySelector('button')
const reduce=matchMedia('(prefers-reduced-motion: reduce)')
const rows=[...main.querySelectorAll('.line')]
const plates=[...main.querySelectorAll('.plate')].reverse()
let timer
function mark(step){
 rows.forEach((row,j)=>{
  row.classList.toggle('active',j===step)
  plates[j].classList.toggle('active',j===step)
  if(j===step) row.setAttribute('aria-current','step')
  else row.removeAttribute('aria-current')
 })
}
const progress=main.querySelector('output')
let current=-1
function show(step){
 clearTimeout(timer)
 current=step
 mark(step)
 progress.textContent=step<0?'3 steps':'Step '+(step+1)+' of 3'
 button.textContent=step===2?'↻ Replay guide':reduce.matches?(step<0?'First step':'Next step'):step<0?'▶ Walk through':'↻ Restart'
 if(!reduce.matches&&step>=0&&step<2) timer=setTimeout(()=>show(step+1),820)
}
reduce.addEventListener('change',()=>show(-1))
button.onclick=()=>show(reduce.matches?(current+1)%3:0)
show(-1)
})()
