{
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const num=s=>parseFloat(String(s).replace(',','.').replace(/\s/g,'').replace('×10^','e').replace('x10^','e'));
const fr=(x,d)=>{if(!isFinite(x))return '—';return (Math.abs(x)<.5*10**-d?0:x).toFixed(d).replace('.',',').replace('-','−')};
const sig=(x,n=3)=>{if(!x||!isFinite(x))return fr(0,n-1);const e=Math.floor(Math.log10(Math.abs(x)));return fr(x,Math.max(0,Math.min(6,n-1-e)))};
const store=k=>({get(n,d){try{const v=localStorage.getItem(k+'.'+n);return v==null?d:JSON.parse(v)}catch(e){return d}},set(n,v){try{localStorage.setItem(k+'.'+n,JSON.stringify(v))}catch(e){}}});
function linfit(p,origin){const n=p.length;if(n<2)return null;let sx=0,sy=0,sxx=0,sxy=0;for(const[x,y]of p){sx+=x;sy+=y;sxx+=x*x;sxy+=x*y}
  let a,b;if(origin){a=sxy/sxx;b=0}else{const d=n*sxx-sx*sx;if(!d)return null;a=(n*sxy-sx*sy)/d;b=(sy-a*sx)/n}
  const my=sy/n;let r=0,t=0;for(const[x,y]of p){r+=(y-a*x-b)**2;t+=(y-my)**2}return{a,b,r2:t?1-r/t:1}}
const COMP={APP:'S’approprier',ANA:'Analyser – Raisonner',REA:'Réaliser',VAL:'Valider',COM:'Communiquer'};
const LV=['A','B','C','D'],LVT={A:'Maîtrisé',B:'Plutôt maîtrisé',C:'Fragile',D:'Non maîtrisé'};

/* ---------- icônes du matériel (viewBox 0 0 70 70) ---------- */
const S1='style="fill:none;stroke:currentColor;stroke-width:2.2;stroke-linejoin:round;stroke-linecap:round"',LQ='style="fill:var(--liq,#8fc3ee);opacity:.75"';
const ICON={
 becher:`<path d="M18 16v38q0 4 4 4h26q4 0 4-4V16" ${S1}/><path d="M20 36h30v18q0 2-2 2H22q-2 0-2-2z" ${LQ}/><path d="M14 16h8M24 26h6M24 36h6" ${S1}/>`,
 erlen:`<path d="M28 10h14M30 10v16L16 54q-2 4 3 4h32q5 0 3-4L40 26V10" ${S1}/><path d="M22 44h26l5 10q1 3-2 3H19q-3 0-2-3z" ${LQ}/>`,
 fiole:`<path d="M31 6h8v26q14 4 14 16a18 14 0 0 1-36 0q0-12 14-16z" ${S1}/><path d="M28 14h14" ${S1}/><path d="M20 46q0 12 15 12t15-12z" ${LQ}/>`,
 pipj:`<path d="M35 4v18M31 22h8v22h-8zM35 44v20" ${S1}/><path d="M30 12h10" ${S1}/><path d="M32 28h6v14h-6z" ${LQ}/>`,
 pipg:`<path d="M31 4h8v58l-4 4-4-4z" ${S1}/><path d="M31 12h4M31 20h4M31 28h4M31 36h4M31 44h4M31 52h4" ${S1}/><path d="M32 30h6v30l-3 3-3-3z" ${LQ}/>`,
 eprouv:`<path d="M28 6v50h14V6M24 6h22M20 60h30" ${S1}/><path d="M28 12h4M28 22h4M28 32h4M28 42h4" ${S1}/><path d="M29 30h12v25H29z" ${LQ}/>`,
 burette:`<path d="M31 2h8v52h-8zM35 54v4M30 58h10M35 58v8" ${S1}/><path d="M32 14h6v39h-6z" ${LQ}/><path d="M31 10h4M31 20h4M31 30h4M31 40h4" ${S1}/>`,
 propip:`<circle cx="35" cy="26" r="15" ${S1}/><path d="M30 41h10v24H30z" ${S1}/><circle cx="35" cy="26" r="5" ${S1}/>`,
 pissette:`<path d="M22 22h26l3 36q0 4-4 4H23q-4 0-4-4z" ${S1}/><path d="M32 22v-6h6v6M35 16q0-12 16-10" ${S1}/><path d="M22 34h26l3 24q0 2-2 2H21q-2 0-2-2z" style="fill:#cfe6f7;opacity:.8"/>`,
 phmetre:`<rect x="8" y="12" width="38" height="46" rx="6" ${S1}/><rect x="14" y="18" width="26" height="14" rx="2" ${S1}/><text x="27" y="29" text-anchor="middle" style="font:700 9px sans-serif;fill:currentColor">pH</text><path d="M46 30q12 0 12 12v18" ${S1}/><rect x="54" y="44" width="8" height="20" rx="3" style="fill:currentColor"/>`,
 conducti:`<rect x="8" y="12" width="38" height="46" rx="6" ${S1}/><rect x="14" y="18" width="26" height="14" rx="2" ${S1}/><text x="27" y="29" text-anchor="middle" style="font:700 8px sans-serif;fill:currentColor">mS</text><path d="M46 30q12 0 12 12v6" ${S1}/><rect x="52" y="46" width="12" height="18" rx="2" ${S1}/><path d="M55 56v6M61 56v6" ${S1}/>`,
 spectro:`<rect x="4" y="18" width="62" height="36" rx="6" ${S1}/><rect x="10" y="24" width="24" height="12" rx="2" ${S1}/><rect x="44" y="12" width="12" height="16" rx="2" ${S1}/><circle cx="20" cy="46" r="3" style="fill:currentColor"/><circle cx="30" cy="46" r="3" style="fill:currentColor"/>`,
 cuve:`<path d="M27 12h16v46H27z" ${S1}/><path d="M28 28h14v29H28z" ${LQ}/>`,
 agitateur:`<rect x="8" y="44" width="54" height="14" rx="4" ${S1}/><circle cx="54" cy="51" r="3" style="fill:currentColor"/><path d="M24 36h22" style="stroke:currentColor;stroke-width:5;stroke-linecap:round"/>`,
 balance:`<rect x="8" y="40" width="54" height="20" rx="4" ${S1}/><rect x="16" y="44" width="22" height="10" rx="2" ${S1}/><path d="M20 34h30v6H20z" ${S1}/>`,
 entonnoir:`<path d="M12 14h46L39 38v24h-8V38z" ${S1}/>`,
 thermo:`<path d="M31 6a4 4 0 0 1 8 0v42a9 9 0 1 1-8 0z" ${S1}/><path d="M35 20v34" style="stroke:#e4572e;stroke-width:4;stroke-linecap:round"/><circle cx="35" cy="56" r="5" style="fill:#e4572e"/>`,
 chrono:`<circle cx="35" cy="38" r="22" ${S1}/><path d="M35 38V24M31 10h8M35 10v6" ${S1}/>`,
 generateur:`<rect x="8" y="16" width="54" height="40" rx="6" ${S1}/><text x="35" y="34" text-anchor="middle" style="font:700 10px sans-serif;fill:currentColor">E</text><circle cx="22" cy="46" r="4" style="fill:#e4572e"/><circle cx="48" cy="46" r="4" style="fill:currentColor"/>`,
 pile:`<rect x="16" y="20" width="38" height="34" rx="3" ${S1}/><path d="M24 20v-6h6v6M40 20v-6h6v6" ${S1}/><text x="35" y="42" text-anchor="middle" style="font:700 10px sans-serif;fill:currentColor">9 V</text>`,
 resistance:`<path d="M4 35h16M50 35h16" ${S1}/><rect x="20" y="27" width="30" height="16" rx="2" ${S1}/>`,
 condo:`<path d="M4 35h26M40 35h26M30 18v34M40 18v34" style="fill:none;stroke:currentColor;stroke-width:3.5"/>`,
 interrupteur:`<path d="M4 44h18M48 44h18M22 44l24-14" ${S1}/><circle cx="22" cy="44" r="3" style="fill:currentColor"/><circle cx="48" cy="44" r="3" style="fill:currentColor"/>`,
 fils:`<path d="M8 50q14-36 28-8t26-24" ${S1}/><path d="M8 58q20-20 30-4t24-10" style="fill:none;stroke:#e4572e;stroke-width:2.2"/>`,
 interface:`<rect x="6" y="18" width="58" height="34" rx="5" ${S1}/><path d="M12 44l8-14 8 8 8-16 8 20 8-6" ${S1}/><circle cx="58" cy="26" r="2.5" style="fill:currentColor"/>`,
 multimetre:`<rect x="16" y="6" width="38" height="58" rx="6" ${S1}/><rect x="22" y="12" width="26" height="12" rx="2" ${S1}/><circle cx="35" cy="40" r="8" ${S1}/><circle cx="26" cy="56" r="2.5" style="fill:currentColor"/><circle cx="44" cy="56" r="2.5" style="fill:#e4572e"/>`,
 oscillo:`<rect x="4" y="12" width="62" height="44" rx="5" ${S1}/><rect x="10" y="18" width="34" height="30" rx="2" ${S1}/><path d="M12 40q6-18 12-8t12-10" ${S1}/><circle cx="54" cy="26" r="3" ${S1}/><circle cx="54" cy="40" r="3" ${S1}/>`,
 laser:`<rect x="6" y="28" width="38" height="14" rx="3" ${S1}/><path d="M44 35h22" style="stroke:#e4572e;stroke-width:2.5"/>`,
 fente:`<rect x="16" y="10" width="38" height="50" rx="3" ${S1}/><path d="M35 18v34" style="stroke:currentColor;stroke-width:1.2"/><path d="M28 18v34M42 18v34" ${S1} style="opacity:.4"/>`,
 ecran:`<rect x="12" y="10" width="46" height="44" rx="2" ${S1}/><path d="M35 54v8M24 62h22" ${S1}/><path d="M22 32h26" style="stroke:#e4572e;stroke-width:3;stroke-dasharray:4 3"/>`,
 regle:`<rect x="4" y="28" width="62" height="14" rx="2" ${S1}/><path d="M10 28v6M16 28v4M22 28v6M28 28v4M34 28v6M40 28v4M46 28v6M52 28v4M58 28v6" ${S1}/>`,
 metre:`<rect x="12" y="18" width="34" height="34" rx="8" ${S1}/><path d="M46 44h20v6H46" ${S1}/><circle cx="29" cy="35" r="6" ${S1}/>`,
 cheveu:`<path d="M10 58q10-30 24-26t26-24" style="fill:none;stroke:#7a4a1e;stroke-width:2"/><rect x="8" y="8" width="54" height="54" rx="4" ${S1} style="opacity:.35"/>`,
 webcam:`<circle cx="35" cy="30" r="16" ${S1}/><circle cx="35" cy="30" r="7" ${S1}/><path d="M26 46l-4 14h26l-4-14" ${S1}/>`,
 balle:`<circle cx="35" cy="35" r="18" ${S1}/><path d="M20 26q15 10 30 0M20 44q15-10 30 0" ${S1}/>`,
 lampe:`<path d="M24 36a11 11 0 1 1 22 0q0 6-5 10v6H29v-6q-5-4-5-10z" ${S1}/><path d="M29 58h12" ${S1}/>`,
 flacon:`<path d="M24 18h22v42q0 4-4 4H28q-4 0-4-4zM28 18v-8h14v8" ${S1}/><rect x="27" y="34" width="16" height="16" rx="2" style="fill:var(--card,#fff);stroke:currentColor;stroke-width:1.5"/><path d="M25 26h20v34q0 2-2 2H27q-2 0-2-2z" ${LQ}/>`,
 tube:`<path d="M29 6v52a6 6 0 0 0 12 0V6M25 6h20" ${S1}/><path d="M30 34h10v24a5 5 0 0 1-10 0z" ${LQ}/>`,
 cg:`<path d="M31 30h8v24l-4 8-4-8z" ${S1}/><path d="M30 30q-4-22 5-22t5 22" ${S1}/>`,
 verre:`<path d="M10 40q25 14 50 0" ${S1}/><path d="M10 40q25 4 50 0" ${S1}/>`,
 spatule:`<path d="M10 56L52 14" style="stroke:currentColor;stroke-width:3;stroke-linecap:round"/><ellipse cx="56" cy="10" rx="6" ry="4" transform="rotate(-45 56 10)" ${S1}/>`,
 potence:`<path d="M14 62h30M22 62V8M22 18h32M48 14v8" ${S1}/><rect x="44" y="22" width="8" height="10" rx="2" ${S1}/>`,
 papierph:`<rect x="14" y="10" width="42" height="50" rx="3" ${S1}/><path d="M20 20h30M20 28h30" style="stroke:#e89a1c;stroke-width:5"/><path d="M20 36h30" style="stroke:#139f94;stroke-width:5"/><path d="M20 44h30" style="stroke:#2e6fdb;stroke-width:5"/>`,
 ordi:`<rect x="10" y="12" width="50" height="34" rx="3" ${S1}/><path d="M4 56h62l-6-10H10z" ${S1}/><path d="M16 38l8-10 8 6 8-12 10 8" ${S1}/>`,
 sonometre:`<rect x="20" y="20" width="30" height="44" rx="6" ${S1}/><circle cx="35" cy="12" r="8" ${S1}/><rect x="25" y="28" width="20" height="10" rx="2" ${S1}/>`,
 calorimetre:`<path d="M14 18h42v40q0 4-4 4H18q-4 0-4-4z" ${S1}/><path d="M20 24h30v30H20z" ${S1}/><path d="M14 14h42" style="stroke:currentColor;stroke-width:4"/><path d="M40 8v26" ${S1}/>`,
 bainmarie:`<rect x="8" y="30" width="54" height="30" rx="4" ${S1}/><path d="M10 40q6-4 12 0t12 0 12 0 12 0" style="fill:none;stroke:#2e6fdb;stroke-width:2"/><circle cx="54" cy="54" r="2.5" style="fill:#e4572e"/>`,
 lentille:`<path d="M35 6q10 29 0 58q-10-29 0-58z" ${S1}/><path d="M10 35h50" ${S1} style="opacity:.4"/>`,
 banc:`<path d="M4 50h62M10 50v10M60 50v10" ${S1}/><path d="M18 50V28M52 50V28" ${S1}/>`
};
window.ECEICON=ICON;

window.ECE=function(X){
  document.documentElement.style.setProperty('--acc','var(--ece)');
  const st=store('ece.'+X.id),$=s=>document.querySelector(s);
  const M=Object.fromEntries(X.materiel.map(m=>[m.id,m]));
  let k=st.get('k',0),log=st.get('log',{}),ctx=st.get('ctx',{mat:[],data:{},fit:{}}),el=st.get('time',0),paused=false,warned=false;
  if(k>=X.parts.length)k=X.parts.length-1;ctx.mat=ctx.mat||[];ctx.data=ctx.data||{};ctx.fit=ctx.fit||{};
  const save=()=>{st.set('k',k);st.set('log',log);st.set('ctx',ctx)};
  const V=x=>typeof x==='function'?x(ctx):x;
  const setup=()=>{if(X.rand){if(!ctx.P){ctx.P=X.rand()}X.setup&&X.setup(ctx.P)}};setup();save();window.__ECECTX=()=>ctx;
  const L=i=>log[i]||(log[i]={err:0,hint:0,aide:0,done:0,self:null});
  const win=(id,title,inner)=>`<div class="ov" id="w-${id}" role="dialog" aria-modal="true"><div class="win"><div class="wh"><h2>${title}</h2><button class="x" data-close>Fermer ✕</button></div>${inner}</div></div>`;
  document.body.innerHTML=`<div class="app"><header class="top"><a class="home" href="index.html">← Sujets d’ECE</a><span class="chip num">${X.n}</span><div class="ttl"><small>ECE · ${X.theme}</small><b>${X.title}</b></div>
  <nav class="wins"><button data-w="sujet">Sujet et documents</button><button data-w="grille">Grille</button><button class="timer" id="tm" title="Mettre en pause">60:00</button></nav></header>
  <main class="panel on"><div class="stagebox"><svg viewBox="0 0 600 420" role="img" aria-label="Paillasse"></svg><div class="shelf" hidden></div></div>
  <div class="side"><p class="kick"></p><ul class="steps">${X.parts.map(p=>`<li title="${COMP[p.comp]||''}"></li>`).join('')}</ul><div class="hd"><span class="comp"></span><h2></h2></div><div class="scroll"></div>
  <div class="ctrl"><button class="b-hint">Coup de pouce</button><button class="b-back" aria-label="Étape précédente">◀</button><button class="b-go pri" style="margin-left:auto">Valider</button></div></div></main></div>
  ${win('sujet','Sujet : '+X.title,`<div class="ctx" id="sctx"></div><div class="docs" id="sdocs"></div>`)}
  ${win('grille','Grille d’évaluation',`<div id="gr"></div><div class="row" style="margin-top:14px"><button id="bReset" class="ghost">Recommencer le sujet</button></div>`)}`;
  const renderDocs=()=>{$('#sctx').innerHTML=V(X.contexte);$('#sdocs').innerHTML=X.docs.map(d=>`<section class="doc"><h3>${d.t}</h3>${V(d.html)}</section>`).join('')};renderDocs();
  let lastB=null;const openW=id=>{if(id==='grille')grid($('#gr'));document.getElementById('w-'+id).classList.add('on');$(`#w-${id} .x`).focus()},closeW=()=>{document.querySelectorAll('.ov.on').forEach(o=>o.classList.remove('on'));lastB&&lastB.focus()};
  document.querySelectorAll('[data-w]').forEach(b=>b.onclick=()=>{lastB=b;openW(b.dataset.w)});document.querySelectorAll('[data-close]').forEach(b=>b.onclick=closeW);
  document.querySelectorAll('.ov').forEach(o=>o.onclick=e=>{if(e.target===o)closeW()});document.addEventListener('keydown',e=>{if(e.key==='Escape')closeW()});
  $('#bReset').onclick=()=>{const b=$('#bReset');if(!b.dataset.sure){b.dataset.sure=1;b.textContent='Confirmer : tout effacer';return}k=0;log={};ctx={mat:[],data:{},fit:{}};setup();renderDocs();el=0;save();st.set('time',0);delete b.dataset.sure;b.textContent='Recommencer le sujet';closeW();render()};
  const tm=$('#tm');tm.onclick=()=>{paused=!paused;tm.classList.toggle('pause',paused);tm.title=paused?'Reprendre':'Mettre en pause'};
  const showT=()=>{const r=X.dur*60-el,a=Math.abs(r);tm.textContent=(r<0?'+':'')+String(Math.floor(a/60)).padStart(2,'0')+':'+String(Math.floor(a%60)).padStart(2,'0')+(paused?' ⏸':'');tm.classList.toggle('late',r<0);tm.classList.toggle('soon',r>=0&&r<600)};
  const svg=$('svg'),shelf=$('.shelf'),q=s=>$('.side '+s);let solved=false,hints=0,ap=0,anim=false,picked=[],tries=0,shown=null,tphase=0;

  /* ---------- rendu d’une étape ---------- */
  function render(){const S=X.parts[k],lg=L(k);solved=!!lg.done&&S.kind!=='end';hints=0;ap=0;anim=false;picked=[];tries=0;tphase=0;
    q('.kick').textContent='Étape '+(k+1)+' / '+X.parts.length+(S.kind==='appel'?' · APPEL':'');q('h2').innerHTML=S.title;q('.comp').textContent=S.comp?S.comp+' · '+COMP[S.comp]:'';q('.comp').hidden=!S.comp;
    document.querySelectorAll('.steps li').forEach((l,j)=>l.className=L(j).done?'done':j===k?'cur':'');
    shelf.hidden=S.kind!=='mat';svg.style.visibility=S.kind==='mat'?'hidden':'visible';
    const refs=new Set(S.docs||[]);if(!S.nodoc)String((V(S.html)||'')+' '+(V(S.q)||'')).replace(/docs?\s*(\d)(?:\s*(?:et|,)\s*(\d))?/gi,(m,a,c)=>{refs.add(+a);if(c)refs.add(+c)});
    let b=[...refs].sort().map(n=>X.docs[n-1]?`<details class="docin" open><summary>📄 ${X.docs[n-1].t}</summary>${V(X.docs[n-1].html)}</details>`:'').join('')+`<div>${V(S.html)||''}</div>`;
    if(S.kind==='num')b+=`<div class="q"><p class="lab">${V(S.q)}</p><div class="row"><input type="text" inputmode="decimal" class="ans" aria-label="Réponse"><span>${V(S.u)||''}</span></div>${S.fmt?`<p class="small">${V(S.fmt)}</p>`:''}</div>`;
    if(S.kind==='choice')b+=`<div class="q"><p class="lab">${V(S.q)}</p>${V(S.opts).map((o,j)=>`<label class="opt"><input type="radio" name="ch" value="${j}"><span>${o}</span></label>`).join('')}</div>`;
    if(S.kind==='mat'){b+=`<div class="q"><p class="lab">${V(S.q)||'Clique sur le matériel de l’étagère pour le poser sur ta paillasse.'}</p><p id="mc" class="small"></p></div>`;shelfHTML(S)}
    if(S.kind==='order'){ctx.ord=S.steps.map((s,j)=>j).sort(()=>Math.random()-.5);b+=`<div class="q"><p class="lab">${V(S.q)}</p><div class="order">${ctx.ord.map(j=>`<button data-j="${j}">${S.steps[j]}</button>`).join('')}</div></div>`}
    if(S.kind==='do')b+=`<div class="q"><p class="lab">${V(S.q)||'Réalise la manipulation.'}</p></div>`;
    if(S.kind==='appel')b+=`<div class="appel"><p class="lab">📣 Appelle l’examinateur</p><p>${V(S.ask)}</p><p class="small">Avant d’appeler, vérifie que tu es prêt :</p>${V(S.check).map((c,j)=>`<label class="opt"><input type="checkbox" class="ck" value="${j}"><span>${c}</span></label>`).join('')}</div><div class="resp" hidden></div>`;
    if(S.kind==='measure')b+=measureHTML(S);
    if(S.kind==='text')b+=`<div class="q"><p class="lab">${V(S.q)}</p><textarea class="txt" rows="5" aria-label="Ta réponse">${esc(st.get('txt'+k,''))}</textarea></div><div class="model" hidden><p class="lab">Exemple de réponse attendue</p><div>${V(S.model)}</div><p class="lab" style="margin-top:10px">Ma réponse contient :</p>${S.crit.map((c,j)=>`<label class="opt"><input type="checkbox" class="cr" value="${j}"><span>${c}</span></label>`).join('')}</div>`;
    if(S.kind==='end')b+=`<div id="endg"></div>`;
    b+=`<p class="fb" aria-live="polite"></p>${(V(S.hints)||[]).map((h,j)=>`<p class="hint" data-h="${j}"><b>Coup de pouce : </b>${h}</p>`).join('')}<div class="aide" hidden></div>`;
    q('.scroll').innerHTML=b;q('.scroll').scrollTop=0;
    q('.b-hint').style.display=(V(S.hints)||[]).length?'':'none';q('.b-back').disabled=k===0;
    const go=q('.b-go');go.disabled=false;go.textContent={do:'Lancer la manipulation',end:'Voir la grille',order:'Continuer',appel:'J’appelle l’examinateur',measure:'J’ai fini mes mesures',text:'Comparer avec la réponse attendue',mat:'Vérifier mon choix'}[S.kind]||'Valider';
    if(S.kind==='order'){go.disabled=true;document.querySelectorAll('.order button').forEach(bt=>bt.onclick=()=>{const j=+bt.dataset.j;if(j===picked.length){picked.push(j);bt.classList.add('done');bt.disabled=true;fb('Bien !',true);if(picked.length===S.steps.length)done()}else{lg.err++;save();fb(S.wrong?S.wrong(picked.length,j):'Pas encore cette étape : que faut-il faire avant ?',false);tries++;if(tries===3)offerAide(S,()=>{document.querySelectorAll('.order button').forEach(x=>{x.classList.add('done');x.disabled=true});done(true)})}})}
    if(S.kind==='appel'){const cks=[...document.querySelectorAll('.ck')],upd=()=>go.disabled=!cks.every(c=>c.checked)&&!solved;cks.forEach(c=>c.onchange=upd);upd()}
    if(S.kind==='measure')measureBind(S);
    if(S.kind==='mat')matCount(S);
    if(S.kind==='end'){L(k).done=1;save();grid($('#endg'))}
    if(solved)done(true)}
  function fb(t,good){const e=q('.fb');e.innerHTML=t;e.className='fb '+(good?'ok':'ko')}
  function done(silent){const S=X.parts[k];solved=true;L(k).done=1;save();if(!silent)fb(V(S.ok)||'Bravo, c’est juste !',true);
    const go=q('.b-go');go.disabled=false;go.textContent=k<X.parts.length-1?'Continuer ▶':'Voir la grille';document.querySelectorAll('.steps li')[k].className='done'}
  function offerAide(S,apply){const a=q('.aide');if(!a.hidden)return;a.hidden=false;a.innerHTML=`<p><b>Tu bloques ?</b> À l’ECE, tu peux demander de l’aide à l’examinateur. Elle est donnée, mais elle compte dans l’évaluation.</p><button class="ghost" id="bAide">Demander une aide à l’examinateur</button>`;
    $('#bAide').onclick=()=>{L(k).aide++;save();a.innerHTML=`<p class="exam"><b>L’examinateur :</b> ${V(S.aide)||'Voici la réponse attendue.'}</p>`;apply()}}

  /* ---------- étagère ---------- */
  function shelfHTML(S){const ids=S.items||X.materiel.map(m=>m.id);
    shelf.innerHTML=`<div class="shh"><b>Étagère du laboratoire</b><span class="small">Clique pour poser ou reprendre un objet</span></div><div class="shg">${ids.map(id=>{const m=M[id];return`<button class="it${ctx.mat.includes(id)?' on':''}" data-id="${id}" aria-pressed="${ctx.mat.includes(id)}"><svg viewBox="0 0 70 70" aria-hidden="true">${ICON[m.icon]||''}</svg><span>${m.name}</span></button>`}).join('')}</div>
    <div class="bench"><b>Ma paillasse</b><div class="bl"></div></div>`;
    shelf.querySelectorAll('.it').forEach(b=>b.onclick=()=>{if(solved)return;const id=b.dataset.id,i=ctx.mat.indexOf(id);if(i<0)ctx.mat.push(id);else ctx.mat.splice(i,1);b.classList.toggle('on',i<0);b.setAttribute('aria-pressed',i<0);save();matCount(S)})}
  function matCount(S){const bl=shelf.querySelector('.bl');if(bl)bl.innerHTML=ctx.mat.length?ctx.mat.map(id=>`<span class="tag"><svg viewBox="0 0 70 70" aria-hidden="true">${ICON[M[id].icon]||''}</svg>${M[id].name}</span>`).join(''):'<span class="small">Rien pour l’instant.</span>';
    const mc=$('#mc');if(mc)mc.textContent=ctx.mat.length+' objet(s) sur la paillasse.'}
  function checkMat(S){const need=X.materiel.filter(m=>m.good&&(!S.items||S.items.includes(m.id))),bad=ctx.mat.filter(id=>!M[id].good),miss=need.filter(m=>!ctx.mat.includes(m.id));
    if(!bad.length&&!miss.length){done();return}
    L(k).err++;tries++;save();let t='';
    if(bad.length)t+=bad.slice(0,2).map(id=>`<span class="why">✗ <b>${M[id].name}</b> : ${M[id].why}</span>`).join('');
    if(miss.length)t+=`<span class="why">Il manque encore <b>${miss.length}</b> élément${miss.length>1?'s':''} indispensable${miss.length>1?'s':''}.${tries>=2&&miss[0].hint?' Indice : '+miss[0].hint:''}</span>`;
    fb(t,false);shelf.querySelectorAll('.it').forEach(b=>b.classList.toggle('bad',bad.includes(b.dataset.id)));
    if(tries>=2)offerAide(S,()=>{ctx.mat=need.map(m=>m.id);save();shelfHTML(S);matCount(S);done(true);fb('L’examinateur a complété ta paillasse.',true)})}

  /* ---------- mesures ---------- */
  function measureHTML(S){const P=S.param,D=ctx.data[S.key]||[];
    const ctl=P.values?`<select class="pv" aria-label="${P.label}">${P.values.map(v=>`<option value="${v}">${P.show?P.show(v):sig(v,3)} ${P.unit}</option>`).join('')}</select>`:`<input type="range" class="pv" min="${P.min}" max="${P.max}" step="${P.step}" value="${P.value??P.min}" aria-label="${P.label}"><output class="po"></output>`;
    return`<div class="q"><p class="lab">${P.label}</p><div class="row">${ctl}<button class="b-m pri">${S.btn||'Mesurer'}</button></div><p class="small" id="mn"></p></div>
    <table class="mt"><thead><tr><th>${S.cols[0]}</th><th>${S.cols[1]}</th><th></th></tr></thead><tbody></tbody></table>
    ${S.fit?`<div class="row"><button class="b-fit ghost">Modéliser (${S.fit==='prop'?'droite passant par l’origine':'droite affine'})</button></div><p class="f fitr" hidden></p>`:''}`}
  function measureBind(S){const P=S.param,pv=$('.pv'),po=$('.po'),tb=$('.mt tbody');ctx.data[S.key]=ctx.data[S.key]||[];
    const sh=v=>P.show?P.show(v):sig(v,3);
    if(po){const u=()=>po.textContent=sh(+pv.value)+' '+P.unit;pv.oninput=u;u()}
    const draw=()=>{const D=ctx.data[S.key];tb.innerHTML=D.map((r,i)=>`<tr><td>${sh(r[0])}</td><td>${S.showY?S.showY(r[1]):sig(r[1],3)}</td><td><button class="mini" data-d="${i}" aria-label="Retirer">✕</button></td></tr>`).join('');
      tb.querySelectorAll('[data-d]').forEach(b=>b.onclick=()=>{D.splice(+b.dataset.d,1);delete ctx.fit[S.key];save();draw()});
      const n=D.length,need=S.min||5;$('#mn').textContent=n+' mesure(s)'+(n<need?' · il en faut au moins '+need:'')+(S.need&&n>=need&&!S.need(D)?' · '+V(S.needMsg):'');
      const f=ctx.fit[S.key],fr2=$('.fitr');if(fr2){fr2.hidden=!f;if(f)fr2.innerHTML=S.fitText?S.fitText(f):`Modèle : y = ${sig(f.a,3)} x${S.fit==='prop'?'':' '+(f.b<0?'− ':'+ ')+sig(Math.abs(f.b),3)} · R² = ${fr(f.r2,4)}`}};
    $('.b-m').onclick=()=>{const v=+pv.value,D=ctx.data[S.key];if(S.once!==false&&D.some(r=>Math.abs(r[0]-v)<1e-12)){fb('Tu as déjà fait cette mesure.',false);return}
      const y=S.run(v,ctx);if(y==null){fb(S.runErr||'Impossible pour cette valeur.',false);return}D.push([v,y]);D.sort((a,b)=>a[0]-b[0]);delete ctx.fit[S.key];save();fb('',true);draw()};
    const bf=$('.b-fit');if(bf)bf.onclick=()=>{const D=ctx.data[S.key];if(D.length<3){fb('Il faut au moins 3 mesures pour modéliser.',false);return}const pts=S.xy?D.map(S.xy):D;ctx.fit[S.key]=linfit(pts,S.fit==='prop');save();draw()};
    draw()}

  /* ---------- grille ---------- */
  function levels(){const out={};for(const c of Object.keys(COMP)){let n=0,p=0,any=false;X.parts.forEach((S,i)=>{if(S.comp!==c||S.kind==='end'||S.kind==='do')return;any=true;const g=L(i);if(!g.done)return;n++;
      if(S.kind==='text'&&g.self!=null)p+=(1-g.self)*3+g.hint*.5+g.aide*2;else p+=Math.min(3,g.err)*.8+g.hint*.4+g.aide*2});
      if(!any){out[c]=null;continue}if(!n){out[c]='—';continue}const r=p/n;out[c]=r<.3?'A':r<1.1?'B':r<2.2?'C':'D'}return out}
  function grid(box){const lv=levels(),W=X.bareme||{APP:2,ANA:4,REA:8,VAL:4,COM:2},F={A:1,B:.75,C:.45,D:.15};let tot=0,max=0;
    const nd=X.parts.filter((p,i)=>L(i).done).length,fin=nd>=X.parts.length;
    const rows=Object.keys(COMP).filter(c=>lv[c]!==null).map(c=>{const v=lv[c];if(v!=='—'){tot+=W[c]*F[v];max+=W[c]}const ai=X.parts.map((p,i)=>p.comp===c?L(i).aide:0).reduce((a,b)=>a+b,0);
      return`<tr><th>${c}<small>${COMP[c]}</small></th><td>${v==='—'?'<span class="small">pas encore évalué</span>':`<span class="lv lv${v}">${v}</span> ${LVT[v]}`}</td><td>${ai?ai+' aide(s) examinateur':'—'}</td></tr>`}).join('');
    box.innerHTML=`<p>Étapes terminées : <b>${nd} / ${X.parts.length}</b> · temps utilisé : <b>${Math.floor(el/60)} min</b>${el>X.dur*60?' (dépassement)':''}</p>
    <table class="gt"><thead><tr><th>Compétence</th><th>Niveau estimé</th><th>Aides</th></tr></thead><tbody>${rows}</tbody></table>
    ${max?`<p class="note">Note indicative : <b>${fr(tot/max*20,1)} / 20</b>${fin?'':' <span class="small">(sur les compétences déjà évaluées)</span>'}</p>`:''}<p class="small">Estimation automatique à partir de tes erreurs, coups de pouce et aides demandées. À l’examen, c’est l’examinateur qui évalue, en particulier pendant les appels.</p>`}

  /* ---------- boutons ---------- */
  q('.b-hint').onclick=()=>{const hs=document.querySelectorAll('.hint');if(hints<hs.length){hs[hints++].classList.add('on');L(k).hint=Math.max(L(k).hint,hints);save()}};
  q('.b-back').onclick=()=>{if(k>0){k--;save();render()}};
  q('.b-go').onclick=()=>{const S=X.parts[k],g=L(k);
    if(solved){if(k<X.parts.length-1){k++;save();render()}else openW('grille');return}
    if(S.kind==='num'){const v=num($('.ans').value);if(!isFinite(v)){fb('Écris un nombre (virgule acceptée, ex. 2,5e-3).',false);return}const a=typeof S.a==='function'?S.a(ctx):S.a;const e=(v-a)/a;
      if(Math.abs(e)<=(S.tol||.03))done();else{g.err++;tries++;save();fb((S.ko&&S.ko(v,a))||('Pas encore : ta valeur est trop '+(e>0?'grande':'petite')+'.'),false);if(tries>=3)offerAide(S,()=>{$('.ans').value=sig(a,3);done(true);fb('Valeur attendue : '+sig(a,3)+' '+(S.u||''),true)})}
      if(solved&&S.okf)fb(S.okf(v,ctx),true)}
    if(S.kind==='choice'){const r=document.querySelector('input[name=ch]:checked');if(!r){fb('Choisis une réponse.',false);return}if(+r.value===V(S.a))done();else{g.err++;tries++;save();fb((V(S.why)&&V(S.why)[+r.value])||'Non, relis les documents.',false);if(tries>=2)offerAide(S,()=>{document.querySelectorAll('input[name=ch]')[V(S.a)].checked=true;done(true)})}}
    if(S.kind==='mat')checkMat(S);
    if(S.kind==='do'){anim=true;ap=0;q('.b-go').disabled=true;fb('Manipulation en cours…',true)}
    if(S.kind==='appel'){const r=$('.resp');r.hidden=false;r.innerHTML=`<p class="exam"><b>L’examinateur :</b> ${typeof S.resp==='function'?S.resp(log,ctx):S.resp}</p>`;done(true)}
    if(S.kind==='measure'){const D=ctx.data[S.key]||[];if(D.length<(S.min||5)){fb('Fais au moins '+(S.min||5)+' mesures.',false);return}if(S.need&&!S.need(D)){g.err++;save();fb(V(S.needMsg),false);return}if(S.fit&&!ctx.fit[S.key]){fb('Modélise tes mesures avant de continuer.',false);return}done()}
    if(S.kind==='text'){if(!tphase){const t=$('.txt').value.trim();if(t.length<20){fb('Rédige une réponse un peu plus complète.',false);return}st.set('txt'+k,t);$('.model').hidden=false;tphase=1;fb('Compare ta réponse au modèle et coche ce qu’elle contient.',true);q('.b-go').textContent='Valider mon auto-évaluation';return}
      const c=document.querySelectorAll('.cr'),n=[...c].filter(x=>x.checked).length;g.self=n/c.length;done(true);fb('Auto-évaluation enregistrée : '+n+' / '+c.length+' critères.',true)}
    if(S.kind==='end')openW('grille')};

  /* ---------- boucle ---------- */
  render();let last=performance.now(),acc=0;
  (function loop(now){const dt=Math.min(.05,(now-last)/1000);last=now;
    if(!paused&&!document.hidden){el+=dt;acc+=dt;if(acc>2){acc=0;st.set('time',el)}}showT();
    const S=X.parts[k];if(anim){ap=Math.min(1,ap+dt/(S.dur||6));if(ap>=1){anim=false;done()}}
    if(S.kind!=='mat'){try{const p=S.kind==='do'?ap:(solved?1:0);const h=S.frame?S.frame(p,ctx):(X.bench?X.bench(S,ctx,p):'');if(h!==shown){svg.innerHTML=h;shown=h}}catch(e){console.error(e)}}
    requestAnimationFrame(loop)})(last);
};
Object.assign(window.ECE,{fr,sig,linfit,ICON});
}
