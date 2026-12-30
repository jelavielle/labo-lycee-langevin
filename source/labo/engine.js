{
const $=s=>document.querySelector(s);
const fr=(x,d)=>x.toFixed(d).replace('.',',').replace('-','−');
const fT=s=>s<1?fr(s*1000,s<0.01?2:s<0.1?1:0)+' ms':fr(s,2)+' s';
const RV=[1,2.2,4.7,10,22,47,100],CV=[1,2.2,4.7,10,22,47,100,220,470,1000],BV=[1,2,5,10,20,50,100,200,500,1000,2000],VV=[0.5,1,2,5];
const CM=68;
const S={E:6,Ri:3,Ci:6,mys:false,pos:'ouvert',segs:[{ts:0,u0:0,uf:0,tau:Infinity}],T:0,bi:8,vi:1,cur:null,aid:{tan:false,lev:false,tau:false},notes:[]};
const R=()=>RV[S.Ri]*1e3,C=()=>(S.mys?CM:CV[S.Ci])*1e-6,tau=()=>R()*C(),sweep=()=>BV[S.bi]/100;
const segAt=t=>{let g=S.segs[0];for(const s of S.segs)if(s.ts<=t)g=s;return g};
const u=t=>{const g=segAt(t);return isFinite(g.tau)?g.uf+(g.u0-g.uf)*Math.exp(-(t-g.ts)/g.tau):g.u0};
const uNow=()=>u(S.T);
const tgt=()=>S.pos==='charge'?S.E:0;
const iNow=()=>S.pos==='ouvert'?0:(tgt()-uNow())/R();
function seg(reset){const u0=uNow();if(reset){S.T=0;S.segs=[]}const o=S.pos==='ouvert';S.segs.push({ts:S.T,u0,uf:o?u0:tgt(),tau:o?Infinity:tau()})}
function setPos(p){S.pos=p;S.cur=null;seg(true);ui()}
function cycle(){setPos(S.pos==='charge'?'decharge':'charge')}
function reset0(){S.pos='ouvert';S.T=0;S.segs=[{ts:0,u0:0,uf:0,tau:Infinity}];S.cur=null;ui()}
function mkPath(pts){const c=[0];for(let i=1;i<pts.length;i++){let d=0;for(let k=0;k<pts[i].length;k++)d+=(pts[i][k]-pts[i-1][k])**2;c.push(c[i-1]+Math.sqrt(d))}return{pts,c,L:c[c.length-1]}}
function at(P,s){s=((s%P.L)+P.L)%P.L;let i=1;while(i<P.c.length-1&&P.c[i]<s)i++;const a=P.pts[i-1],b=P.pts[i],f=(s-P.c[i-1])/((P.c[i]-P.c[i-1])||1);return{p:a.map((v,k)=>v+(b[k]-v)*f),seg:i-1}}
const store={get(k,d){try{const v=localStorage.getItem('labRC.'+k);return v==null?d:JSON.parse(v)}catch(e){return d}},set(k,v){try{localStorage.setItem('labRC.'+k,JSON.stringify(v))}catch(e){}}};
window.LAB={S,u,uNow,iNow,R,C,setPos,cycle,mkPath,at,fr,view:null};

/* ---------- commandes ---------- */
const sE=$('#sE'),sR=$('#sR'),sC=$('#sC'),sB=$('#sB'),sV=$('#sV');
function ui(){
  $('#lE').textContent=fr(S.E,1)+' V';
  $('#lR').textContent=fr(RV[S.Ri],1).replace(',0','')+' kΩ';
  $('#lC').textContent=S.mys?'? µF':fr(CV[S.Ci],1).replace(',0','')+' µF';
  $('#lB').textContent=(BV[S.bi]>=1000?fr(BV[S.bi]/1000,0)+' s':BV[S.bi]+' ms')+'/div';
  $('#lV').textContent=fr(VV[S.vi],1).replace(',0','')+' V/div';
  sC.disabled=S.mys;
  $('#bMys').setAttribute('aria-pressed',S.mys);
  $('#bMys').textContent=S.mys?'Revenir au condensateur réglable':'Condensateur mystère';
  for(const b of document.querySelectorAll('[data-k]'))b.setAttribute('aria-pressed',b.dataset.k===S.pos);
  $('#lTau').textContent=S.aid.tau?(S.mys?'τ = RC : capacité inconnue':'τ = RC = '+fT(tau())):'';
}
sE.oninput=()=>{S.E=+sE.value;seg(false);ui()};
sR.oninput=()=>{S.Ri=+sR.value;seg(false);ui()};
sC.oninput=()=>{S.Ci=+sC.value;seg(false);ui()};
sB.oninput=()=>{S.bi=+sB.value;S.cur=null;ui()};
sV.oninput=()=>{S.vi=+sV.value;ui()};
for(const b of document.querySelectorAll('[data-k]'))b.onclick=()=>setPos(b.dataset.k);
$('#bZero').onclick=reset0;
$('#bMys').onclick=()=>{S.mys=!S.mys;seg(false);ui()};
for(const k of ['tan','lev','tau']){const c=$('#a_'+k);c.onchange=()=>{S.aid[k]=c.checked;ui()}}

/* ---------- oscilloscope ---------- */
const cv=$('#scope'),cx=cv.getContext('2d');
let col={ink:'#111',mut:'#666',line:'#ccc',bg:'#fff'},cf=0;
function colors(){const p=getComputedStyle($('#probe'));col={ink:p.color,bg:p.backgroundColor,line:p.borderTopColor,mut:p.outlineColor}}
function geo(){const W=cv.width,H=cv.height,d=W/(cv.getBoundingClientRect().width||W),p=14*d,gw=W-2*p,gh=H-2*p;return{W,H,d,p,gw,gh,dx:gw/10,dy:gh/8}}
function drawScope(){
  const r=cv.getBoundingClientRect();if(!r.width)return;
  const dpr=Math.min(2,devicePixelRatio||1),w=Math.round(r.width*dpr),h=Math.round(r.height*dpr);
  if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}
  const{W,H,d,p,gw,gh,dx,dy}=geo(),sw=sweep(),vd=VV[S.vi],y0=p+gh-dy;
  const X=t=>p+t/sw*gw,Y=v=>y0-v/vd*dy;
  cx.fillStyle=col.bg;cx.fillRect(0,0,W,H);
  cx.strokeStyle=col.line;cx.lineWidth=1*d;cx.beginPath();
  for(let i=0;i<=10;i++){cx.moveTo(p+i*dx,p);cx.lineTo(p+i*dx,p+gh)}
  for(let j=0;j<=8;j++){cx.moveTo(p,p+j*dy);cx.lineTo(p+gw,p+j*dy)}
  cx.stroke();
  cx.strokeStyle=col.mut;cx.lineWidth=1.5*d;cx.beginPath();cx.moveTo(p,y0);cx.lineTo(p+gw,y0);cx.stroke();
  cx.fillStyle=col.mut;cx.font=(12*d)+'px Arial,"Helvetica Neue",Helvetica,sans-serif';cx.textBaseline='bottom';
  cx.fillText('0 V',p+4*d,y0-3*d);
  cx.save();cx.beginPath();cx.rect(p,p,gw,gh);cx.clip();
  const g=S.segs[0];
  if(isFinite(g.tau)&&Math.abs(g.uf-g.u0)>1e-6){
    cx.setLineDash([6*d,5*d]);cx.lineWidth=1.5*d;cx.strokeStyle=col.mut;cx.fillStyle=col.mut;
    if(S.aid.tan){const t1=Math.min(sw,g.tau*1.25);cx.beginPath();cx.moveTo(X(0),Y(g.u0));cx.lineTo(X(t1),Y(g.u0+(g.uf-g.u0)*t1/g.tau));cx.stroke();
      cx.beginPath();cx.moveTo(X(g.tau),Y(g.uf));cx.lineTo(X(g.tau),y0);cx.stroke();cx.textBaseline='top';cx.fillText('τ ?',X(g.tau)+4*d,y0+3*d);}
    if(S.aid.lev){const up=g.uf>g.u0,l=g.u0+0.632*(g.uf-g.u0);cx.textBaseline='bottom';
      cx.beginPath();cx.moveTo(p,Y(g.uf));cx.lineTo(p+gw,Y(g.uf));cx.stroke();cx.fillText(up?'valeur finale E':'valeur finale 0',p+gw-130*d,Y(g.uf)-3*d);
      cx.beginPath();cx.moveTo(p,Y(l));cx.lineTo(p+gw,Y(l));cx.stroke();cx.fillText(up?'63 % de E':'37 % de U₀',p+gw-130*d,Y(l)-3*d);}
    cx.setLineDash([]);
  }
  const tm=Math.min(S.T,sw);
  if(tm>0){cx.strokeStyle=col.ink;cx.lineWidth=2.4*d;cx.beginPath();const N=Math.max(2,Math.ceil(500*tm/sw));
    for(let k=0;k<=N;k++){const t=tm*k/N,x=X(t),y=Y(u(t));k?cx.lineTo(x,y):cx.moveTo(x,y)}cx.stroke();
    cx.fillStyle=col.ink;cx.beginPath();cx.arc(X(tm),Y(u(tm)),3.5*d,0,7);cx.fill();}
  if(S.cur){const t=S.cur.t,x=X(t),y=Y(u(t));cx.strokeStyle=col.ink;cx.lineWidth=1*d;cx.beginPath();cx.moveTo(x,p);cx.lineTo(x,p+gh);cx.moveTo(p,y);cx.lineTo(p+gw,y);cx.stroke();
    cx.beginPath();cx.arc(x,y,5*d,0,7);cx.stroke();}
  cx.restore();
}
function pick(e){const r=cv.getBoundingClientRect(),{d,p,gw}=geo(),x=(e.clientX-r.left)*d,sw=sweep(),lim=Math.min(S.T,sw);
  if(lim<=0){$('#readout').textContent='Bascule d’abord l’interrupteur pour lancer une acquisition.';return}
  S.cur={t:Math.max(0,Math.min(lim,(x-p)/gw*sw))};showCur()}
function showCur(){if(!S.cur)return;$('#readout').textContent='Curseur : t = '+fT(S.cur.t)+'   ;   uC = '+fr(u(S.cur.t),2)+' V'}
let drag=false;
cv.addEventListener('pointerdown',e=>{drag=true;cv.setPointerCapture(e.pointerId);pick(e)});
cv.addEventListener('pointermove',e=>{if(drag)pick(e)});
cv.addEventListener('pointerup',()=>{drag=false});

/* ---------- mesures notées ---------- */
const POS={charge:'1 (charge)',decharge:'2 (décharge)',ouvert:'ouvert'};
S.notes=store.get('notes',[]);
function renderNotes(){
  const tb=$('#notesBody');
  tb.innerHTML=S.notes.length?S.notes.map((n,i)=>`<tr><td>${POS[n.k]||''}</td><td>${fr(n.E,1)}</td><td>${fr(n.R,1).replace(',0','')}</td><td>${n.C==null?'?':fr(n.C,1).replace(',0','')}</td><td>${fT(n.t)}</td><td>${fr(n.u,2)}</td><td><button data-del="${i}" aria-label="Supprimer la mesure">Retirer</button></td></tr>`).join(''):'<tr><td colspan="7" class="small">Aucune mesure notée pour l’instant : place un curseur sur l’écran puis clique sur « Noter la mesure ».</td></tr>';
  for(const b of tb.querySelectorAll('[data-del]'))b.onclick=()=>{S.notes.splice(+b.dataset.del,1);store.set('notes',S.notes);renderNotes()};
}
$('#bNote').onclick=()=>{if(!S.cur){$('#readout').textContent='Place d’abord un curseur en cliquant sur l’écran de l’oscilloscope.';return}
  const k=S.segs[0].uf>S.segs[0].u0?'charge':S.segs[0].uf<S.segs[0].u0?'decharge':S.pos;
  S.notes.push({k,E:S.E,R:RV[S.Ri],C:S.mys?null:CV[S.Ci],t:S.cur.t,u:u(S.cur.t)});store.set('notes',S.notes);renderNotes()};

/* ---------- boucle ---------- */
let last=performance.now();
function loop(now){
  const dr=Math.min(.05,Math.max(0,(now-last)/1000));last=now;
  const sw=sweep(),sl=Math.max(1,4/sw);S.T+=dr/sl;
  if(++cf%30===1)colors();
  drawScope();
  const uc=uNow(),i=iNow();
  $('#mU').textContent=fr(uc,2)+' V';
  $('#mI').textContent=Math.abs(i)<1e-4&&i!==0?fr(i*1e6,1)+' µA':fr(i*1000,3)+' mA';
  $('#mQ').textContent=S.mys?'? µC':fr(C()*uc*1e6,1)+' µC';
  $('#mT').textContent=fT(S.T);
  $('#scSlow').textContent=sl>1.5?'Ralenti ×'+Math.round(sl):'Temps réel';
  $('#scState').textContent=S.pos==='ouvert'?'Interrupteur ouvert':S.T<sw?'Acquisition en cours…':'Écran rempli';
  if(S.cur)showCur();
  if(window.LAB.view)try{window.LAB.view.frame(dr)}catch(e){console.error(e)}
  requestAnimationFrame(loop);
}

/* ---------- défis ---------- */
const D=[
 {q:'Règle E = 6 V, R = 10 kΩ et C = 100 µF. Bascule K en position 1, puis mesure le temps caractéristique τ avec le curseur.',u:'ms',a:1000,tol:.1,h:'τ est la date à laquelle uC atteint 63 % de sa valeur finale. Choisis une base de temps qui montre environ 5τ sur l’écran (500 ms/div convient). L’aide « niveaux 63 % » peut t’y aider.'},
 {q:'Passe à R = 22 kΩ sans changer C. Prévois le nouveau τ par le calcul, puis vérifie-le à l’oscilloscope.',u:'ms',a:2200,tol:.1,h:'τ = R × C : si R est multipliée par 2,2, que devient τ ?'},
 {q:'Pendant une charge, à la date t = τ, quel pourcentage de E la tension uC a-t-elle atteint ?',u:'%',a:63,tol:.05,h:'Lis uC au curseur à t = τ et divise par E. Ou calcule 1 − e^(−1).'},
 {q:'Charge complètement le condensateur, puis bascule K en position 2. À t = τ, quel pourcentage de la tension initiale U₀ reste-t-il ?',u:'%',a:37,tol:.06,h:'En décharge, uC(t) = U₀ × e^(−t/τ). Que vaut e^(−1) ?'},
 {q:'Juste après la fermeture de K en position 1 (t = 0), l’intensité du courant est…',ch:['nulle, car le condensateur est vide','maximale, égale à E / R','égale à E / (R × C)'],a:1,h:'À t = 0, uC = 0 : toute la tension E se retrouve aux bornes de R. Observe l’ampèremètre juste après la bascule (ralentis avec une petite base de temps).'},
 {q:'Active le condensateur mystère, règle R = 10 kΩ, et détermine sa capacité C.',u:'µF',a:68,tol:.1,h:'Mesure τ à l’oscilloscope, puis C = τ / R. Attention aux unités : τ en s et R en Ω donnent C en F.'}
];
let solved=store.get('defis',{});
function score(){$('#score').textContent=Object.keys(solved).length+' défi(s) réussi(s) sur '+D.length}
$('#defList').innerHTML=D.map((d,i)=>`<li class="defi${solved[i]?' ok':''}" id="df${i}"><p class="q"><b>Défi ${i+1}.</b>${d.q}</p>`+
 (d.ch?`<div class="ch">${d.ch.map((c,j)=>`<label class="chk"><input type="radio" name="r${i}" value="${j}">${c}</label>`).join('')}</div><div class="row"><button data-chk="${i}">Vérifier</button></div>`
      :`<div class="row"><input type="text" inputmode="decimal" class="num" id="in${i}" aria-label="Réponse au défi ${i+1}"><span>${d.u}</span><button data-chk="${i}">Vérifier</button></div>`)+
 `<p class="fb" id="fb${i}" aria-live="polite">${solved[i]?'Réussi.':''}</p><details><summary>Coup de pouce</summary><p>${d.h}</p></details></li>`).join('');
for(const b of document.querySelectorAll('[data-chk]'))b.onclick=()=>{
  const i=+b.dataset.chk,d=D[i],fb=$('#fb'+i);let ok=false,msg='';
  if(d.ch){const r=document.querySelector(`input[name=r${i}]:checked`);if(!r){fb.textContent='Choisis une réponse.';return}ok=+r.value===d.a;msg=ok?'Exact : uR = E à t = 0, donc i = E / R, puis i décroît.':'Non : regarde l’ampèremètre juste après la bascule.'}
  else{const v=parseFloat($('#in'+i).value.replace(',','.').replace(/\s/g,''));if(!isFinite(v)){fb.textContent='Écris un nombre (virgule acceptée).';return}
    const e=(v-d.a)/d.a;ok=Math.abs(e)<=d.tol;msg=ok?'C’est bon. Valeur attendue : '+fr(d.a,0)+' '+d.u+' (écart '+fr(Math.abs(e)*100,0)+' %).':'Pas encore : ta valeur est trop '+(e>0?'grande':'petite')+' ('+fr(Math.abs(e)*100,0)+' % d’écart). Vérifie ta mesure ou ton calcul.'}
  fb.textContent=msg;$('#df'+i).classList.toggle('ok',ok);if(ok){solved[i]=1;store.set('defis',solved)}score()};
score();

/* ---------- compte rendu ---------- */
const CRF=['crNom','crObj','crProt','crExp','crConc'];
for(const id of CRF){const el=$('#'+id);el.value=store.get(id,'');el.oninput=()=>store.set(id,el.value)}
function crText(){
  const v=id=>$('#'+id).value.trim()||'(à compléter)';
  const rows=S.notes.map(n=>`  K en ${POS[n.k]} | E = ${fr(n.E,1)} V | R = ${fr(n.R,1)} kΩ | C = ${n.C==null?'?':fr(n.C,1)} µF | t = ${fT(n.t)} | uC = ${fr(n.u,2)} V`).join('\n')||'  (aucune mesure notée)';
  return `COMPTE RENDU — Charge et décharge d’un condensateur (Terminale spécialité, chapitre 14)\nNom : ${v('crNom')}\n\nObjectif :\n${v('crObj')}\n\nProtocole :\n${v('crProt')}\n\nMesures :\n${rows}\n\nExploitation :\n${v('crExp')}\n\nConclusion :\n${v('crConc')}\n`}
$('#bCopy').onclick=async()=>{const t=crText(),o=$('#crOut');try{await navigator.clipboard.writeText(t);$('#copyMsg').textContent='Copié ! Colle-le dans ton ENT ou un traitement de texte.';o.style.display='none'}catch(e){o.value=t;o.style.display='block';o.focus();o.select();$('#copyMsg').textContent='Copie automatique impossible ici : sélectionne le texte ci-dessous et copie-le.'}};
$('#bClear').onclick=()=>{if(!$('#bClear').dataset.sure){$('#bClear').dataset.sure=1;$('#bClear').textContent='Confirmer l’effacement';return}
  for(const id of CRF){$('#'+id).value='';store.set(id,'')}S.notes=[];store.set('notes',[]);renderNotes();delete $('#bClear').dataset.sure;$('#bClear').textContent='Tout effacer'};

const MODE=location.hash.slice(1);
if(MODE==='decharge'){S.E=6;sE.value=6;S.segs=[{ts:0,u0:6,uf:6,tau:Infinity}];$('h1').textContent='Labo : décharge d’un condensateur';
  $('.lead').innerHTML='Le condensateur est déjà chargé sous 6 V. Bascule K en position 2, observe le courant changer de sens et la tension décroître, puis mesure τ.'}
else if(MODE==='charge'){$('h1').textContent='Labo : charge d’un condensateur';}
ui();renderNotes();colors();requestAnimationFrame(loop);
}
