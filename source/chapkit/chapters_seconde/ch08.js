{
/* Seconde · Chapitre 8 · Le son */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
/* 1. production : haut-parleur et tranches d’air */
function production(p){let s='';const t=p*8;const mem=8*Math.sin(t*8);s+=`<path d="M60 160 L100 160 L140 120 L140 300 L100 260 L60 260 Z" style="fill:#555"/><path d="M140 ${120} Q${150+mem} 210 140 300" style="fill:none;stroke:var(--ink);stroke-width:4"/>`;
  for(let i=0;i<34;i++)for(let j=0;j<7;j++){const x0=160+i*12;const dx=9*Math.sin(t*8-i*.6);s+=`<circle cx="${x0+dx}" cy="${135+j*25}" r="2.6" style="fill:var(--acc)"/>`}
  if(p>.4)s+=T(350,60,'la membrane vibre : compressions et dilatations de l’air',{s:15,b:1,c:'var(--acc-ink)'});if(p>.75)s+=T(350,350,'une onde sonore transporte de l’énergie, pas de matière',{s:14,b:1});return s}
/* 2. cloche à vide */
function vide(p){let s='';const air=1-ease(seg(p,.2,.8));s+=`<path d="M200 330 L200 160 Q200 80 300 80 Q400 80 400 160 L400 330 Z" style="fill:rgba(150,190,230,${.1+.35*air});stroke:var(--ink);stroke-width:3"/><rect x="170" y="330" width="260" height="16" style="fill:#555"/>`;
  s+=`<rect x="270" y="250" width="60" height="60" rx="6" style="fill:#e8e0cc;stroke:var(--ink)"/>`;for(let i=0;i<3;i++){const r=20+((p*200+i*35)%110);s+=`<circle cx="300" cy="260" r="${r}" style="fill:none;stroke:var(--acc);opacity:${air*(1-r/130)}"/>`}
  s+=T(500,200,air>.5?'on entend le réveil':air>.1?'le son faiblit':'plus aucun son',{s:15,b:1,c:air>.1?'var(--acc-ink)':'var(--mouvement)'})+T(100,200,'pompe',{s:13})+arrow(170,240,120,240,'var(--mut)');if(p>.85)s+=T(300,390,'le son ne se propage pas dans le vide',{s:16,b:1});return s}
/* 3. vitesse du son */
function vitesse(p){let s='';[['air',340],['eau',1500],['acier',5600]].forEach(([m,v],i)=>{const k=ease(seg(p,i*.2,i*.2+.4));const y=100+i*90;s+=T(120,y+6,m,{s:16,b:1,a:'end'})+`<rect x="140" y="${y-18}" width="${v/5600*380*k}" height="36" rx="6" style="fill:var(--acc);opacity:${.5+i*.2}"/>`+T(150+v/5600*380*k,y+6,k>.9?String(v).replace(/\B(?=(\d{3})+$)/,' ')+' m/s':'',{s:15,b:1,a:'start'})});
  if(p>.75)s+=T(300,360,'v = d / Δt : orage à 3 s → 3 × 340 ≈ 1 km',{s:16,b:1,c:'var(--acc-ink)'});return s}
/* 4. signal périodique sur un oscilloscope */
function oscillo(p,f=400,sens=.5){const X=60,Y=40,W=480,H=300;let s=`<rect x="${X}" y="${Y}" width="${W}" height="${H}" rx="6" style="fill:#0d1a12"/>`;for(let i=0;i<=10;i++)s+=`<line x1="${X+i*W/10}" x2="${X+i*W/10}" y1="${Y}" y2="${Y+H}" style="stroke:#2b4a36;stroke-width:${i===5?1.5:.8}"/>`;for(let j=0;j<=8;j++)s+=`<line x1="${X}" x2="${X+W}" y1="${Y+j*H/8}" y2="${Y+j*H/8}" style="stroke:#2b4a36;stroke-width:${j===4?1.5:.8}"/>`;
  const T0=1/f,div=sens*1e-3;let d='';const NS=Math.max(240,Math.ceil(10*div/T0*30));const n=Math.floor(NS*Math.min(1,p*1.4));for(let i=0;i<=n;i++){const tt=i/NS*10*div;const y=Math.sin(2*Math.PI*tt/T0)+.3*Math.sin(4*Math.PI*tt/T0+1);d+=(i?'L':'M')+(X+i/NS*W).toFixed(1)+' '+(Y+H/2-y*H/3).toFixed(1)}s+=`<path d="${d}" style="fill:none;stroke:#7fffb0;stroke-width:2.5"/>`;
  if(p>.7){const per=T0/div*W/10;s+=`<line x1="${X+W/10}" x2="${X+W/10+per}" y1="${Y+H-20}" y2="${Y+H-20}" style="stroke:#ffd86b;stroke-width:3"/>`+T(X+W/10+per/2,Y+H-28,'T',{s:16,b:1,c:'#ffd86b'})}
  s+=T(300,375,'balayage : '+fr(sens,1)+' ms par division',{s:14,b:1});return s}
/* 5. hauteur et timbre */
function timbre(p){let s='';const mk=(y,fn,c,lab)=>{let d='';for(let i=0;i<=200;i++){const x=i/200;d+=(i?'L':'M')+(140+x*400)+' '+(y-30*fn(x*6*Math.PI))}return `<path d="${d}" style="fill:none;stroke:${c};stroke-width:2.5"/>`+T(120,y+5,lab,{s:13,b:1,a:'end'})};
  s+=mk(80,Math.sin,'var(--acc)','diapason');if(p>.3)s+=mk(190,x=>.7*Math.sin(x)+.3*Math.sin(2*x)+.2*Math.sin(3*x+1),'var(--energie)','flûte');if(p>.55)s+=mk(300,x=>.5*Math.sin(x)+.4*Math.sin(3*x)+.3*Math.sin(5*x),'var(--mouvement)','violon');
  if(p>.8)s+=T(340,370,'même période (même note), formes différentes : timbres différents',{s:14,b:1,c:'var(--acc-ink)'});return s}
/* 6. niveau sonore */
function niveau(p){let s='';const L=[['seuil d’audibilité',0],['chuchotement',30],['conversation',60],['rue animée',80],['danger',85],['concert',105],['seuil de douleur',120]];s+=`<rect x="280" y="40" width="40" height="340" rx="8" style="fill:url(#gdB)"/><defs><linearGradient id="gdB" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#9fd39b"/><stop offset=".65" stop-color="#f3d36b"/><stop offset="1" stop-color="#e05a4a"/></linearGradient></defs>`;
  L.forEach(([n,v],i)=>{if(p<i*.12)return;const y=380-v/120*340;s+=`<line x1="270" x2="330" y1="${y}" y2="${y}" style="stroke:var(--ink);stroke-width:${v===85?3:1.5}"/>`+T(260,y+5,v+' dB',{s:13,b:1,a:'end'})+T(340,y+5,n,{s:13,a:'start',b:v===85?1:0,c:v===85?'var(--mouvement)':'var(--ink)'})});return s}

const SL_C=[
 {title:'Produire un son',dur:9,html:`<p>Un son est produit par un objet qui <b>vibre</b> (membrane, corde, cordes vocales). La vibration se transmet de proche en proche à l’air : c’est une <b>onde sonore</b>.</p><p>Un instrument comporte souvent une caisse de résonance qui amplifie le son.</p>`,frame:production},
 {title:'Un milieu matériel est nécessaire',dur:9,html:`<p>Le son a besoin d’un milieu matériel (air, eau, solide) pour se propager : il ne se propage pas dans le <b>vide</b>.</p>`,frame:vide},
 {title:'La vitesse du son',dur:9,html:`<p class="f">v = \\frac{d}{Δt}</p><p>Dans l’air à 20 °C : environ 340 m/s. Le son est plus rapide dans les liquides et les solides.</p>`,frame:vitesse},
 {title:'Signal périodique, période et fréquence',dur:12,html:`<p>Un signal <b>périodique</b> se répète identique à lui-même. Sa <b>période</b> T (en s) est la durée d’un motif. Sa <b>fréquence</b> :</p><p class="f">f = \\frac{1}{T}</p><p>f en hertz (Hz). Sur un oscilloscope : T = nombre de divisions × balayage.</p>`,frame:p=>oscillo(p)},
 {title:'Hauteur et timbre',dur:10,html:`<p>La <b>hauteur</b> d’un son est liée à sa fréquence : grave (basse fréquence) ou aigu (haute fréquence). L’oreille humaine entend de 20 Hz à 20 000 Hz (infrasons en dessous, ultrasons au-dessus).</p><p>Le <b>timbre</b> est lié à la forme du signal : deux instruments jouant la même note ont des timbres différents.</p>`,frame:timbre},
 {title:'Niveau sonore et risques',dur:10,html:`<p>Le <b>niveau d’intensité sonore</b> L, en décibels (dB), se mesure au sonomètre.</p><p>Au-delà de 85 dB, l’exposition prolongée est dangereuse ; 120 dB est le seuil de douleur. Se protéger : distance, durée, bouchons.</p>`,frame:niveau}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>({div:PICK([2,2.5,4,5]),sens:PICK([.5,1,.2]),dt:PICK([1.5,2,3,4.5]),L:PICK([40,70,90,110])}),stages:[
 {title:'Distance d’un orage',kind:'num',html:v=>`<p>On entend le tonnerre ${fr(v.dt,1)} s après avoir vu l’éclair. v<sub>son</sub> = 340 m/s.</p>`,q:'À quelle distance est l’orage ?',u:'m',a:v=>340*v.dt,tol:.01,hints:['d = v × Δt (la lumière arrive quasi instantanément).'],frame:vitesse},
 {title:'Période sur l’oscilloscope',kind:'num',html:v=>`<p>Un motif occupe ${fr(v.div,1)} divisions ; balayage : ${fr(v.sens,1)} ms/div.</p>`,q:'Période T, en ms ?',u:'ms',a:v=>v.div*v.sens,tol:.01,hints:['T = nombre de divisions × balayage.'],frame:(p,c,v)=>oscillo(1,1/(v.div*v.sens*1e-3),v.sens)},
 {title:'Fréquence',kind:'num',html:v=>`<p>T = ${fr(v.div*v.sens,2)} ms.</p>`,q:'Calcule la fréquence.',u:'Hz',a:v=>1000/(v.div*v.sens),tol:.01,hints:['f = 1 / T, avec T en secondes.'],frame:(p,c,v)=>oscillo(1,1/(v.div*v.sens*1e-3),v.sens)},
 {title:'Audible ?',kind:'choice',html:v=>`<p>Fréquence trouvée : ${fr(1000/(v.div*v.sens),0)} Hz.</p>`,q:'Ce son est-il audible par l’être humain ?',opts:['oui','non : infrason','non : ultrason'],a:0,hints:['Domaine audible : 20 Hz à 20 kHz.'],frame:timbre},
 {title:'Risque auditif',kind:'choice',html:v=>`<p>Un sonomètre indique ${v.L} dB.</p>`,q:'Une exposition prolongée est-elle dangereuse ?',opts:['oui','non'],a:v=>v.L>=85?0:1,hints:['Seuil de danger : 85 dB.'],frame:niveau},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Expliquer la production et la propagation d’un son.</li><li>Mesurer une période et calculer une fréquence.</li><li>Relier hauteur, timbre, niveau sonore.</li></ul></div><p>Dans <b>Manipuler</b>, identifie la note jouée par un diapason.</p>`,frame:niveau}]};

/* paillasse : oscilloscope et note */
const NOTES=[['do₄',262],['mi₄',330],['sol₄',392],['la₃',220],['la₄',440],['do₅',523]];
const DEF={title:'Identifier une note à l’oscilloscope',kick:'Paillasse virtuelle : oscilloscope',
mission(){return{N:PICK(NOTES)}},
init(){return{sens:2,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un micro capte la note jouée par un instrument. Règle le <b>balayage</b> de l’oscilloscope pour bien voir plusieurs motifs, mesure la période T, calcule la fréquence f et identifie la note.</p><table class="t">${NOTES.map(n=>`<tr><td>${n[0]}</td><td>${n[1]} Hz</td></tr>`).join('')}</table>`,
objs(){return[]},
draw(S,M,E){return oscillo(1,M.N[1],S.sens)},
controls(S,M){return[{label:'Balayage',items:[{t:'0,2 ms/div',a:'s0.2'},{t:'0,5 ms/div',a:'s0.5'},{t:'1 ms/div',a:'s1'},{t:'2 ms/div',a:'s2'},{t:'5 ms/div',a:'s5'}]},{label:'Mesures',items:[{inp:'T',ph:'T =',u:'ms'},{inp:'f',ph:'f =',u:'Hz'},{t:'Vérifier',a:'check'}]},{label:'Note',items:NOTES.map(n=>({t:n[0],a:'n'+n[1]}))}]},
act(a,S,M,E){if(a[0]==='s'){S.sens=+a.slice(1);return true}const T0=1000/M.N[1];
  if(a==='check'){const T=E.inp('T'),f=E.inp('f');S.ans.T=T;S.ans.f=f;const okT=E.cmp(T,T0,Math.abs(T-T0)<=.06*T0),okf=Math.abs(f-M.N[1])<=.06*M.N[1];if(okT&&okf){S.ans.ok1=true;return E.ok('Mesures correctes : T ≈ '+fr(T0,2)+' ms, f ≈ '+M.N[1]+' Hz.')}return E.err(okT?'f = 1 / T, avec T en secondes (1 ms = 0,001 s).':'Mesure plusieurs périodes d’un coup, puis divise : T = (divisions × balayage) / nombre de périodes.','mes')}
  if(a[0]==='n'){if(!S.ans.ok1)return E.say('Vérifie d’abord tes mesures.');S.ans.ok2=+a.slice(1)===M.N[1];return S.ans.ok2?E.ok('Exact : c’est un '+M.N[0]+'.'):E.err('Cherche la note dont la fréquence est la plus proche de ta mesure.','note')}},
hint(S,M){if(S.sens>2)return 'Les motifs sont trop serrés : diminue le balayage.';return 'Compte les divisions pour 2 ou 3 périodes, multiplie par le balayage, divise par le nombre de périodes.'},
bilan(S,M,E){return{items:[[!!S.ans.ok1,'Période et fréquence mesurées','f = '+M.N[1]+' Hz'],[!!S.ans.ok2,'Note identifiée',M.N[0]]],html:'<p class="small">Mesurer sur plusieurs périodes améliore la précision.</p>'}},
demo:[['a','s1'],['i','T',(S,M)=>fr(1000/M.N[1],3)],['i','f',(S,M)=>String(M.N[1])],['a','check'],['f',(S,M,B)=>B.act('n'+M.N[1])]]};

window.CHAP={num:8,level:'seconde',chip:'8',theme:'ondes',themeName:'Seconde · Ondes et signaux',title:'Le son',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
