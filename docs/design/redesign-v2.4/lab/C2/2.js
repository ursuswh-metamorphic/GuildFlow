(() => {
 const css = document.createElement('style');
 css.textContent = `
 *{box-sizing:border-box}
 body{margin:0;background:#f7f6ef;color:#192a27;font:15px/1.4 DM,Arial,sans-serif;font-variant-numeric:tabular-nums}
 header{background:#1b2c29;color:#f7f6ef}
 header div,article{max-width:1064px;margin:auto;padding:0 16px}
 header div,section>div:first-child,section p,aside p,figure,button{display:flex;align-items:center;justify-content:space-between;gap:6px}
 header div{min-height:50px}
 header strong{display:flex;align-items:center;gap:8px;font-size:19px;letter-spacing:-.6px}
 small,figure{font:11px/1.45 monospace;text-transform:uppercase;letter-spacing:.05em}
 header small{color:#dfff59}
 h1{font:normal clamp(34px,6vw,62px)/1.08 Georgia,serif;letter-spacing:-.05em;margin:clamp(18px,4vw,48px) 0 20px}
 figure,h2,p{margin:0}
 h2{font-size:21px;letter-spacing:-.04em}
 section{border-top:3px solid;min-width:0}
 section>div:first-child{padding:12px 0}
 section>div small{font-weight:bold;color:#145944}
 .terms{margin:0}
 .terms p{padding:5px 0;gap:10px;flex-wrap:wrap}
 .terms p+p{border-top:1px solid #bac6bd}
 .terms b{margin-right:auto}
 .terms strong{font-size:15px}
 .terms p:first-child strong{color:#145944}
 .terms svg{width:23px;height:25px;flex:none}
 .terms p+p svg{color:#5f5137} section>p{border-top:1px solid #bac6bd;padding:7px 0;flex-wrap:wrap}
 section>p:first-of-type{margin-top:6px;border-top:2px solid}
 em{font-style:normal;font-weight:bold;color:#145944}
 button{background:#dfff59;border:1px solid;color:#192a27;width:100%;min-height:46px;padding:0 14px;font:700 16px DM,Arial,sans-serif;cursor:pointer;margin-top:10px}
 button:hover{background:#eaff94}
 button:focus-visible{outline:3px solid #145944;outline-offset:3px}
 #info{padding:12px;background:#fff0d1;overflow-wrap:anywhere}
 code{display:block;font-size:13px;margin:4px 0 8px}
 aside{background:#1b2c29;color:#f7f6ef;padding:20px;margin-top:18px}
 figure{color:#cce2d6;text-transform:none;font:inherit}figure b{font-size:18px}
 aside p{margin-top:10px}
 aside p b{font-size:17px}
 aside div{display:flex;height:12px;margin:12px 0 14px;gap:2px}
 i{background:#dfff59;flex:4}
 i+i{background:#b3cfc2;flex:5}
 i+i+i{background:repeating-linear-gradient(-55deg,#ffcb74 0 3px,#63441a 3px 5px);flex:1}
 aside span{display:flex;align-items:center;gap:8px}
 span i{width:10px;height:10px;flex:none}
 aside p:nth-of-type(3){border-top:1px solid #728780;padding-top:10px}
 aside p:nth-of-type(3) b{font-size:23px}aside p:nth-last-child(-n+2) span:before{content:"";width:9px;height:1px;background:#91a69f;margin-left:-14px}
 aside p:nth-last-child(-n+2){border-left:1px solid #91a69f;padding:4px 0 0 14px;margin:0}
 aside p:nth-last-child(2) i{background:#b3cfc2}
 aside p:last-child i{background:repeating-linear-gradient(-55deg,#ffcb74 0 3px,#63441a 3px 5px)}
 @media(min-width:740px){article{padding:0 24px;display:grid;grid-template-columns:1fr 1fr;gap:24px;align-items:start}h1{grid-column:1/-1;margin-bottom:4px}aside{margin:0;padding:26px}aside p{margin-top:16px}.terms p{padding:10px 0}section>p{padding:10px 0}}
 @media(max-width:739px){aside{padding:14px 16px}aside p{margin-top:5px}aside div{margin:8px 0}aside p:nth-of-type(3){padding-top:5px}section>div:first-child{padding:8px 0}h1{margin:16px 0}section>p:first-of-type{margin-top:4px}}
 `;
 document.head.append(css);
 const main = document.querySelector('main');
 main.innerHTML = `
 <header><div><strong><svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="#dfff59"><path d="M1 6 12 1 23 6 12 11ZM1 8 11 13V23L1 18ZM13 13 23 8V18L13 23Z"/></svg>GuildFlow</strong><small>Testnet · Demo</small></div></header>
 <article><h1>Northstar launch</h1>
 <section><div><h2>Delivery · v2</h2><small>Terms</small></div>
  <div class="terms">
 <p><svg aria-hidden="true" viewBox="0 0 24 26"><path fill="#145944" d="M2 1h13l7 7v17H2Z"/><path fill="#cce2d6" d="M15 1v7h7Z"/><path fill="none" stroke="white" stroke-width="2" d="m6 15 4 4 7-8"/></svg><b>Public PDF</b><strong>Signed</strong></p>
 <p><svg aria-hidden="true" viewBox="0 0 24 26"><path fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="3 2" d="M20 21v4H2V1h12l6 6"/><path fill="currentColor" d="m8 21 1-5L20 5l4 4-11 11Z"/></svg><b>CSV</b><strong>Proposed</strong></p>
 </div>
 <p><b>PR #42</b><em>✓ Source verified</em></p>
 <p>Inclusion <strong>Unknown</strong></p>
 <p>Acceptance <strong>Pending</strong></p>
 <button data-demo aria-expanded="false" aria-controls="info">Review allocation <span aria-hidden="true">＋</span></button>
 <div id="info" hidden><b>M1 · Missing review details</b><br>Payee<code>0x4444444444444444444444444444444444444444</code>Refresh before acceptance.</div></section>
 <aside aria-label="Funding in tUSD8"><figure>Funded · tUSD8 <b>3.000000</b></figure>
 <div aria-hidden="true"><i></i><i></i><i></i></div>
 <p><span><i></i>Paid</span><b>1.200000</b></p>
 <p>Refunded <b>0.000000</b></p>
 <p>Outstanding <b>1.800000</b></p>
 <p><span><i></i>Pending</span><b>1.500000</b></p>
 <p><span><i></i>Disputed</span><b>0.300000</b></p></aside></article>`;
 const button = main.querySelector('button'), info = main.querySelector('#info');
 button.onclick = () => {
   info.hidden = !info.hidden;
   button.setAttribute('aria-expanded', String(!info.hidden));
   button.querySelector('span').textContent = info.hidden ? '＋' : '−';
 };
})();
