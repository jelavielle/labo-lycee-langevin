{
const fr=(x,d)=>{if(!isFinite(x))return '—';const s=(Math.abs(x)<0.5*10**-d?0:x).toFixed(d);return s.replace('.',',').replace('-','−')};
const sig=(x,n=3)=>{if(!x||!isFinite(x))return fr(0,n-1);const e=Math.floor(Math.log10(Math.abs(x)));return fr(x,Math.max(0,Math.min(6,n-1-e)))};
const sci=(x,n=2)=>{if(!x||!isFinite(x))return '0';const e=Math.floor(Math.log10(Math.abs(x))),m=x/10**e;return fr(m,n-1)+'×10'+String(e).split('').map(c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c]||(c==='-'?'⁻':c)).join('')};
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const num=s=>parseFloat(String(s).replace(',','.').replace(/\s/g,''));
function store(k){return{get(n,d){try{const v=localStorage.getItem(k+'.'+n);return v==null?d:JSON.parse(v)}catch(e){return d}},set(n,v){try{localStorage.setItem(k+'.'+n,JSON.stringify(v))}catch(e){}}}}
function ticks(a,b,n){const sp=(b-a)||1,s0=sp/n,m=10**Math.floor(Math.log10(s0)),r=s0/m,st=(r<1.5?1:r<3.5?2:r<7.5?5:10)*m,t=[];for(let v=Math.ceil(a/st-1e-9)*st;v<=b+st*1e-6;v+=st)t.push(+v.toPrecision(12));return{t,st}}
function linfit(p,origin){const n=p.length;if(n<2)return null;let sx=0,sy=0,sxx=0,sxy=0,syy=0;for(const[x,y]of p){sx+=x;sy+=y;sxx+=x*x;sxy+=x*y;syy+=y*y}
  let a,b;if(origin){a=sxy/sxx;b=0}else{const d=n*sxx-sx*sx;if(!d)return null;a=(n*sxy-sx*sy)/d;b=(sy-a*sx)/n}
  const my=sy/n;let ssr=0,sst=0;for(const[x,y]of p){ssr+=(y-a*x-b)**2;sst+=(y-my)**2}return{a,b,r2:sst?1-ssr/sst:1}}
function nice(lo,hi){if(hi-lo<1e-12){hi=lo+1}const{st}=ticks(lo,hi,6);return[Math.floor(lo/st+1e-9)*st,Math.ceil(hi/st-1e-9)*st]}

window.Lab=function(C){
  const st=store('lab.'+C.id),$=s=>document.querySelector(s);
  const ctl=[];
  const item=it=>{ctl.push(it);switch(it.type){
    case 'slider':return `<div class="sl"><label for="${it.id}">${it.label}</label><output id="${it.id}_o"></output><input id="${it.id}" type="range" min="${it.min}" max="${it.max}" step="${it.step}" value="${it.value}"></div>`;
    case 'button':return `<button id="${it.id}"${it.ghost?' class="ghost"':''}>${it.label}</button>`;
    case 'row':it.items.forEach(x=>ctl.push(x));return `<div class="btnrow">${it.items.map(x=>`<button id="${x.id}"${x.ghost?' class="ghost"':''}>${x.label}</button>`).join('')}</div>`;
    case 'check':return `<label class="chk"><input type="checkbox" id="${it.id}"${it.value?' checked':''}>${it.label}</label>`;
    case 'radio':return `${it.label?`<p class="lab">${it.label}</p>`:''}<div class="radios">${it.opts.map(([v,l])=>`<label class="chk"><input type="radio" name="${it.id}" value="${v}"${v==it.value?' checked':''}>${l}</label>`).join('')}</div>`;
    case 'info':return `<p class="info" id="${it.id}"></p>`;
    case 'html':return it.html;
    default:return `<button id="${it.id}"${it.ghost?' class="ghost"':''}>${it.label}</button>`;}};
  const groups=C.controls.map(g=>`<fieldset><legend>${g.legend}</legend><div class="seg">${g.items.map(item).join('')}</div></fieldset>`).join('');
  const G=C.graph,gt=(G.tools||[]).map(t=>`<label class="chk"><input type="checkbox" id="${t.id}"${t.value?' checked':''}>${t.label}</label>`).join('');
  const LC=window.LABCH||{n:'',th:'matiere'};document.documentElement.style.setProperty('--acc',`var(--${LC.th})`);
  const win=(id,title,inner)=>`<div class="ov" id="w-${id}" role="dialog" aria-modal="true"><div class="win"><div class="wh"><h2>${title}</h2><button class="x" data-close="${id}">Fermer ✕</button></div>${inner}</div></div>`;
  document.body.insertAdjacentHTML('afterbegin',`<div class="app">
<header class="top"><a class="home" href="../index.html">← Chapitres</a><span class="chip">${LC.n}</span><div class="ttl"><small>${C.kicker}</small><b>${(t=>t[0].toUpperCase()+t.slice(1))(C.title.replace('Labo : ',''))}</b></div>
<nav class="wins"><button data-w="idee">L’idée</button><button data-w="defis">Défis <span id="dsc"></span></button><button data-w="mes">Mes mesures <span id="nsc"></span></button><button data-w="cr">Compte rendu</button></nav></header>
<main class="lab3" id="labo">
 <div class="col col1"><div id="view" class="fig"></div><p class="legend">${C.legend||''}</p></div>
 <div class="col col2"><div class="gbox"><div class="gwrap"><canvas id="graph" aria-label="Graphique des mesures ; cliquer pour placer un curseur"></canvas></div><div class="gtools">${gt}</div><p class="fitinfo" id="fitinfo"></p></div>
  <div class="meters">${C.meters.map((m,i)=>`<div class="m"><span>${m.label}</span><b id="m${i}">—</b></div>`).join('')}</div>
  <p id="readout" class="readout">Clique sur le graphique pour placer un curseur.</p>
  ${C.note.button!==false?`<button id="bNote" class="pri">${C.note.label||'Noter la mesure'}</button>`:''}</div>
 <div class="col col3"><div class="controls">${groups}</div></div>
</main></div>
<i id="probe" aria-hidden="true" style="position:absolute;width:0;height:0;overflow:hidden;color:var(--ink);background:var(--card);border:1px solid var(--line);outline:1px solid var(--mut);caret-color:var(--acc)"></i>
${win('idee','L’idée en bref',`<div class="cards">${C.idea}</div><h3 style="margin-top:18px">À observer sur le poste</h3><ul class="obs">${C.obs.map(o=>`<li>${o}</li>`).join('')}</ul>`)}
${win('defis','Défis',`<p class="score" id="score"></p><ol class="defis" id="defList"></ol>`)}
${win('mes','Mes mesures',`<table class="stack"><thead><tr>${C.note.cols.map(c=>`<th>${c}</th>`).join('')}<th></th></tr></thead><tbody id="notesBody"></tbody></table><div class="btnrow" style="max-width:420px"><button id="bClearNotes" class="ghost">Effacer toutes les mesures</button></div>`)}
${win('cr','Compte rendu',`<p class="lead" style="margin-bottom:16px">Tes réponses restent dans ce navigateur. Les mesures notées sont ajoutées automatiquement. Copie le tout pour le rendre.</p>
<div class="cr"><div><label for="crNom">Nom et classe</label><input type="text" id="crNom" autocomplete="name"></div>
${[['crObj','Objectif',C.cr.obj],['crProt','Protocole',C.cr.prot],['crExp','Exploitation des mesures',C.cr.exp],['crConc','Conclusion',C.cr.conc]].map(([i,l,p])=>`<div><label for="${i}">${l}</label><textarea id="${i}" placeholder="${esc(p)}"></textarea></div>`).join('')}
<div class="row"><button id="bCopy" class="pri">Copier le compte rendu</button><button id="bClear" class="ghost">Tout effacer</button><span id="copyMsg" class="small" aria-live="polite"></span></div>
<textarea id="crOut" readonly aria-label="Texte du compte rendu à copier"></textarea></div>`)}`);
  let lastBtn=null;const openW=id=>{document.getElementById('w-'+id).classList.add('on');const x=document.querySelector(`#w-${id} .x`);x&&x.focus()},closeW=()=>{document.querySelectorAll('.ov.on').forEach(o=>o.classList.remove('on'));lastBtn&&lastBtn.focus()};
  document.querySelectorAll('[data-w]').forEach(b=>b.onclick=()=>{lastBtn=b;openW(b.dataset.w)});
  document.querySelectorAll('[data-close]').forEach(b=>b.onclick=closeW);
  document.querySelectorAll('.ov').forEach(o=>o.onclick=e=>{if(e.target===o)closeW()});document.addEventListener('keydown',e=>{if(e.key==='Escape')closeW()});

  /* scène */
  const view=$('#view');view.innerHTML=`<svg viewBox="${C.scene.viewBox}" role="img" aria-label="${esc(C.scene.alt||'Schéma de l’expérience')}">${C.scene.svg}</svg>`;
  C.scene.init&&C.scene.init(view.querySelector('svg'));

  /* commandes */
  const refresh=()=>{for(const it of ctl){const e=document.getElementById(it.id);
    if(it.type==='slider'){const o=$('#'+it.id+'_o');o.textContent=it.fmt?it.fmt(+e.value):e.value;if(it.disabled)e.disabled=it.disabled()}
    if(it.type==='button'||it.type===undefined&&e&&e.tagName==='BUTTON'){if(it.pressed)e.setAttribute('aria-pressed',!!it.pressed());if(it.disabled)e.disabled=!!it.disabled();if(it.text)e.textContent=it.text()}
    if(it.type==='info')e.innerHTML=it.fn()}};
  for(const it of ctl){
    if(it.type==='slider'){const e=document.getElementById(it.id);e.oninput=()=>{it.on(+e.value);refresh()};}
    else if(it.type==='check'){const e=document.getElementById(it.id);e.onchange=()=>{it.on(e.checked);refresh()}}
    else if(it.type==='radio'){for(const r of document.querySelectorAll(`input[name="${it.id}"]`))r.onchange=()=>{it.on(r.value);refresh()}}
    else if(it.id&&it.on&&it.type!=='row'){const e=document.getElementById(it.id);if(e)e.onclick=()=>{it.on();refresh()}}}
  for(const t of G.tools||[]){const e=document.getElementById(t.id);e.onchange=()=>{t.on&&t.on(e.checked)};}
  const tool=id=>{const e=document.getElementById(id);return !!(e&&e.checked)};

  /* graphe */
  const cv=$('#graph'),cx=cv.getContext('2d');let col={},cur=null,box=null;
  const colors=()=>{const p=getComputedStyle($('#probe'));col={ink:p.color,bg:p.backgroundColor,line:p.borderTopColor,mut:p.outlineColor,acc:p.caretColor||p.color}};
  function range(ser,axis,given){if(given)return given;let lo=Infinity,hi=-Infinity;for(const s of ser)if((s.axis||1)===axis)for(const p of s.pts){const v=p[axis===0?0:1];if(isFinite(v)){lo=Math.min(lo,v);hi=Math.max(hi,v)}}
    if(lo===Infinity)return[0,1];if(lo>0&&lo<(hi-lo)*.6)lo=0;return nice(lo,hi)}
  function rtext(t,x,y){t=String(t);if(!/_|\^\{/.test(t)){cx.fillText(t,x,y);return}const parts=[];
    t.replace(/([^\s_{(])_(\{[^}]*\}|[^\s{}(),;:=+−/·]+)|\^\{([^}]*)\}|(?:(?![^\s_{(]_)[^_^])+|[_^]/g,(m,b,sb,sp)=>{if(b!==undefined){parts.push([b,0]);parts.push([sb.replace(/^\{|\}$/g,''),1])}else if(sp!==undefined)parts.push([sp,2]);else parts.push([m,0]);return m});
    const f0=typeof cx.font==='string'?cx.font:'12px sans-serif',mm=f0.match(/([\d.]+)px/),size=mm?parseFloat(mm[1]):12,small=f0.replace(/([\d.]+)px/,(size*.72).toFixed(1)+'px');
    const w=parts.reduce((a,[s,k])=>{cx.font=k?small:f0;return a+cx.measureText(s).width},0);cx.font=f0;const al=cx.textAlign;let x0=al==='center'?x-w/2:(al==='right'||al==='end')?x-w:x;cx.textAlign='left';
    for(const[s,k]of parts){cx.font=k?small:f0;cx.fillText(s,x0,y+(k===1?size*.28:k===2?-size*.4:0));x0+=cx.measureText(s).width}cx.font=f0;cx.textAlign=al}
  function draw(){
    const r=cv.getBoundingClientRect();if(!r.width)return;const dpr=Math.min(2,devicePixelRatio||1),W=Math.round(r.width*dpr),H=Math.round(r.height*dpr);
    if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}const d=W/r.width;
    const ser=G.series(),has2=ser.some(s=>s.axis===2);
    const X0=nice(...(()=>{const xr=G.xr&&G.xr();if(xr)return xr;let lo=Infinity,hi=-Infinity;for(const s of ser)for(const p of s.pts)if(isFinite(p[0])){lo=Math.min(lo,p[0]);hi=Math.max(hi,p[0])}return lo===Infinity?[0,1]:[Math.min(0,lo),hi]})());
    const Y1=(G.yr&&G.yr())||range(ser,1),Y2=has2?((G.y2r&&G.y2r())||range(ser,2)):null;
    const pl=52*d,pr=(has2?52:16)*d,pt=22*d,pb=40*d,gw=W-pl-pr,gh=H-pt-pb;box={pl,pt,gw,gh,X0,Y1,d};
    const X=x=>pl+(x-X0[0])/(X0[1]-X0[0])*gw,Y=(y,a)=>{const R=a===2?Y2:Y1;return pt+gh-(y-R[0])/(R[1]-R[0])*gh};
    cx.fillStyle=col.bg;cx.fillRect(0,0,W,H);cx.font=(12*d)+'px Arial,"Helvetica Neue",Helvetica,sans-serif';
    const tx=ticks(X0[0],X0[1],7).t,ty=ticks(Y1[0],Y1[1],6).t;
    cx.strokeStyle=col.line;cx.lineWidth=d;cx.beginPath();for(const v of tx){cx.moveTo(X(v),pt);cx.lineTo(X(v),pt+gh)}for(const v of ty){cx.moveTo(pl,Y(v));cx.lineTo(pl+gw,Y(v))}cx.stroke();
    cx.strokeStyle=col.mut;cx.lineWidth=1.5*d;cx.strokeRect(pl,pt,gw,gh);
    cx.fillStyle=col.mut;cx.textAlign='center';cx.textBaseline='top';const dx=ticks(X0[0],X0[1],7).st;
    for(const v of tx)cx.fillText(fr(v,Math.max(0,-Math.floor(Math.log10(dx)+1e-9))),X(v),pt+gh+5*d);
    cx.textAlign='right';cx.textBaseline='middle';const dy=ticks(Y1[0],Y1[1],6).st;for(const v of ty)cx.fillText(fr(v,Math.max(0,-Math.floor(Math.log10(dy)+1e-9))),pl-6*d,Y(v));
    if(has2){cx.textAlign='left';const t2=ticks(Y2[0],Y2[1],6);for(const v of t2.t)cx.fillText(fr(v,Math.max(0,-Math.floor(Math.log10(t2.st)+1e-9))),pl+gw+6*d,Y(v,2))}
    cx.fillStyle=col.ink;cx.font='700 '+(13*d)+'px Arial,"Helvetica Neue",Helvetica,sans-serif';cx.textAlign='left';cx.textBaseline='bottom';rtext(G.yl,pl,pt-5*d);
    if(has2){cx.textAlign='right';rtext(G.y2l||'',pl+gw,pt-5*d)}cx.textAlign='right';cx.textBaseline='bottom';rtext(G.xl,pl+gw,H-4*d);
    cx.save();cx.beginPath();cx.rect(pl,pt,gw,gh);cx.clip();
    for(const s of ser){const a=s.axis||1;cx.strokeStyle=s.light?col.mut:col.acc;cx.fillStyle=s.light?col.mut:col.acc;cx.lineWidth=(s.w||2.2)*d;cx.setLineDash(s.dash?[6*d,5*d]:[]);
      if(s.mode!=='dots'&&s.pts.length>1){cx.beginPath();s.pts.forEach((p,i)=>{const x=X(p[0]),y=Y(p[1],a);i?cx.lineTo(x,y):cx.moveTo(x,y)});cx.stroke()}
      cx.setLineDash([]);if(s.mode==='dots'||s.mode==='both')for(const p of s.pts){const x=X(p[0]),y=Y(p[1],a);if(s.hollow){cx.beginPath();cx.arc(x,y,4*d,0,7);cx.lineWidth=1.6*d;cx.stroke()}else{cx.beginPath();cx.moveTo(x-4*d,y-4*d);cx.lineTo(x+4*d,y+4*d);cx.moveTo(x+4*d,y-4*d);cx.lineTo(x-4*d,y+4*d);cx.lineWidth=1.8*d;cx.stroke()}}
      if(s.label&&s.pts.length){const p=s.pts[s.pts.length-1];cx.font=(12*d)+'px Arial,"Helvetica Neue",Helvetica,sans-serif';cx.textAlign='right';cx.textBaseline='bottom';rtext(s.label,Math.min(X(p[0]),pl+gw-4*d),Y(p[1],a)-4*d)}}
    if(cur!=null){const x=X(cur.x);cx.strokeStyle=col.ink;cx.lineWidth=d;cx.beginPath();cx.moveTo(x,pt);cx.lineTo(x,pt+gh);if(cur.y!=null){cx.moveTo(pl,Y(cur.y));cx.lineTo(pl+gw,Y(cur.y))}cx.stroke()}
    cx.restore();
  }
  function readAt(x){const s=G.series().find(s=>s.cursor!==false&&(s.axis||1)===1&&s.pts.length);if(!s)return null;const p=s.pts;
    if(s.mode==='dots'){let b=p[0];for(const q of p)if(Math.abs(q[0]-x)<Math.abs(b[0]-x))b=q;return{x:b[0],y:b[1]}}
    for(let i=1;i<p.length;i++)if((p[i-1][0]-x)*(p[i][0]-x)<=0){const f=(x-p[i-1][0])/((p[i][0]-p[i-1][0])||1);return{x,y:p[i-1][1]+f*(p[i][1]-p[i-1][1])}}return{x,y:null}}
  function pick(e){if(!box)return;const r=cv.getBoundingClientRect(),x=(e.clientX-r.left)*box.d;let v=box.X0[0]+(x-box.pl)/box.gw*(box.X0[1]-box.X0[0]);v=Math.max(box.X0[0],Math.min(box.X0[1],v));
    const q=readAt(v);cur=q||{x:v,y:null};$('#readout').textContent='Curseur : '+G.xs+' = '+sig(cur.x,3)+(G.xu?' '+G.xu:'')+(cur.y!=null?'   ;   '+G.ys+' = '+sig(cur.y,3)+(G.yu?' '+G.yu:''):'')}
  let drag=false;cv.addEventListener('pointerdown',e=>{drag=true;cv.setPointerCapture(e.pointerId);pick(e)});cv.addEventListener('pointermove',e=>{if(drag)pick(e)});cv.addEventListener('pointerup',()=>drag=false);

  /* mesures */
  let notes=st.get('notes',[]);
  const renderNotes=()=>{$('#nsc').textContent=notes.length?'('+notes.length+')':'';const tb=$('#notesBody');tb.innerHTML=notes.length?notes.map((n,i)=>`<tr>${n.map(c=>`<td>${esc(c)}</td>`).join('')}<td><button data-del="${i}">Retirer</button></td></tr>`).join(''):`<tr><td colspan="${C.note.cols.length+1}" class="small">${C.note.empty||'Aucune mesure notée pour l’instant.'}</td></tr>`;
    for(const b of tb.querySelectorAll('[data-del]'))b.onclick=()=>{notes.splice(+b.dataset.del,1);st.set('notes',notes);C.note.changed&&C.note.changed(api);renderNotes()}};
  const addNote=row=>{notes.push(row.map(String));st.set('notes',notes);renderNotes()};
  if($('#bNote'))$('#bNote').onclick=()=>{const r=C.note.row(api);if(typeof r==='string'){$('#readout').textContent=r;return}addNote(r);C.note.changed&&C.note.changed(api)};
  $('#bClearNotes').onclick=()=>{const b=$('#bClearNotes');if(!b.dataset.sure){b.dataset.sure=1;b.textContent='Confirmer l’effacement';return}notes=[];st.set('notes',notes);delete b.dataset.sure;b.textContent='Effacer toutes les mesures';C.note.changed&&C.note.changed(api);renderNotes()};

  /* défis */
  const D=C.defis;let solved=st.get('defis',{});
  const score=()=>{$('#score').textContent=Object.keys(solved).length+' défi(s) réussi(s) sur '+D.length;$('#dsc').textContent=Object.keys(solved).length+'/'+D.length};
  $('#defList').innerHTML=D.map((d,i)=>`<li class="defi${solved[i]?' ok':''}" id="df${i}"><p class="q"><b>Défi ${i+1}.</b>${d.q}</p>`+
   (d.ch?`<div class="ch">${d.ch.map((c,j)=>`<label class="chk"><input type="radio" name="r${i}" value="${j}">${c}</label>`).join('')}</div><div class="row"><button data-chk="${i}">Vérifier</button></div>`
        :`<div class="row"><input type="text" inputmode="decimal" class="num" id="in${i}" aria-label="Réponse au défi ${i+1}"><span>${d.u}</span><button data-chk="${i}">Vérifier</button></div>`)+
   `<p class="fb" id="fb${i}" aria-live="polite">${solved[i]?'Réussi.':''}</p><details><summary>Coup de pouce</summary><p>${d.h}</p></details></li>`).join('');
  for(const b of document.querySelectorAll('[data-chk]'))b.onclick=()=>{const i=+b.dataset.chk,d=D[i],fb=$('#fb'+i);let ok=false,msg='';
    if(d.ch){const r=document.querySelector(`input[name=r${i}]:checked`);if(!r){fb.textContent='Choisis une réponse.';return}ok=+r.value===d.a;msg=ok?(d.ok||'Exact !'):(d.ko||'Non, relis le coup de pouce.')}
    else{const v=num($('#in'+i).value);if(!isFinite(v)){fb.textContent='Écris un nombre (virgule acceptée).';return}const e=(v-d.a)/d.a;ok=Math.abs(e)<=d.tol;
      msg=ok?'C’est bon. Valeur attendue : '+sig(d.a,3)+' '+d.u+'.'+(d.ok?' '+d.ok:''):'Pas encore : ta valeur est trop '+(e>0?'grande':'petite')+' ('+fr(Math.abs(e)*100,0)+' % d’écart).'}
    fb.textContent=msg;$('#df'+i).classList.toggle('ok',ok);if(ok){solved[i]=1;st.set('defis',solved)}score()};score();

  /* compte rendu */
  const CRF=['crNom','crObj','crProt','crExp','crConc'];for(const id of CRF){const e=$('#'+id);e.value=st.get(id,'');e.oninput=()=>st.set(id,e.value)}
  const crText=()=>{const v=id=>$('#'+id).value.trim()||'(à compléter)';const rows=notes.map(n=>'  '+n.map((c,j)=>C.note.cols[j].replace(/<[^>]+>/g,'')+' : '+c).join(' | ')).join('\n')||'  (aucune mesure notée)';
    return `COMPTE RENDU — ${C.title.replace(/<[^>]+>/g,'')} (${C.kicker.replace(/<[^>]+>/g,'')})\nNom : ${v('crNom')}\n\nObjectif :\n${v('crObj')}\n\nProtocole :\n${v('crProt')}\n\nMesures :\n${rows}\n\nExploitation :\n${v('crExp')}\n\nConclusion :\n${v('crConc')}\n`};
  $('#bCopy').onclick=async()=>{const t=crText(),o=$('#crOut');try{await navigator.clipboard.writeText(t);$('#copyMsg').textContent='Copié ! Colle-le dans ton ENT ou un traitement de texte.';o.style.display='none'}catch(e){o.value=t;o.style.display='block';o.focus();o.select();$('#copyMsg').textContent='Copie automatique impossible ici : sélectionne le texte ci-dessous et copie-le.'}};
  $('#bClear').onclick=()=>{const b=$('#bClear');if(!b.dataset.sure){b.dataset.sure=1;b.textContent='Confirmer l’effacement';return}for(const id of CRF){$('#'+id).value='';st.set(id,'')}delete b.dataset.sure;b.textContent='Tout effacer'};

  const api={notes:()=>notes,addNote,tool,refresh,cur:()=>cur,clearCur:()=>{cur=null},readout:t=>$('#readout').textContent=t,fit:linfit};
  C.api=api;
  /* boucle */
  let last=performance.now(),cf=0;
  function loop(now){const dt=Math.min(.05,Math.max(0,(now-last)/1000));last=now;if(cf++%30===0)colors();
    try{C.tick&&C.tick(dt,api);C.scene.update&&C.scene.update(dt,api);C.meters.forEach((m,i)=>{const e=document.getElementById('m'+i);const t=m.fn();if(e.textContent!==t)e.textContent=t});
      $('#fitinfo').textContent=G.info?G.info(api):'';for(const it of ctl)if(it.type==='info'){const e=document.getElementById(it.id),h=it.fn();if(e.innerHTML!==h)e.innerHTML=h}draw()}catch(e){console.error(e)}
    requestAnimationFrame(loop)}
  colors();renderNotes();refresh();C.init&&C.init(api);requestAnimationFrame(loop);
};
Object.assign(window.Lab,{fr,sig,sci,esc,linfit,num});
}
