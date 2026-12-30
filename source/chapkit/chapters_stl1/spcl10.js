{
/* Première STL · SPCL · Chapitre 10 · Instruments et chaîne de mesure */
const {t:T,ease,seg,arrow}=G;const plot=(...a)=>G.plot(...a).svg;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',');
function multi(p){let s=`<rect x="190" y="40" width="220" height="320" rx="20" style="fill:#f2c94c;stroke:var(--ink);stroke-width:2"/><rect x="215" y="70" width="170" height="70" rx="6" style="fill:#cfe3c8;stroke:var(--ink)"/>`+T(300,120,'12,47',{s:36,b:1,c:'#222'})+T(370,135,'V',{s:14,b:1,c:'#222'});
  s+=`<circle cx="300" cy="230" r="55" style="fill:#333"/><line x1="300" y1="230" x2="${300+45*Math.cos(-2.2+p*1.2)}" y2="${230+45*Math.sin(-2.2+p*1.2)}" style="stroke:#fff;stroke-width:6"/>`+T(300,320,'calibre 20 V',{s:14,b:1,c:'#222'});
  if(p>.4)s+=T(110,100,'étendue',{s:14,b:1,a:'end'})+T(110,120,'(calibre)',{s:13,a:'end'});if(p>.55)s+=T(490,100,'résolution',{s:14,b:1,a:'start'})+T(490,120,'(0,01 V)',{s:13,a:'start'});if(p>.7)s+=T(490,200,'temps de',{s:14,b:1,a:'start'})+T(490,220,'réponse',{s:14,b:1,a:'start'});
  if(p>.85)s+=T(300,395,'notice : ± (0,5 % de la lecture + 2 digits)',{s:15,b:1,c:'var(--acc-ink)'});return s}
function chaine(p){let s='';const B=[['grandeur','température'],['capteur','thermistance'],['conditionneur','pont diviseur'],['CAN','n bits'],['traitement','microcontrôleur']];
  B.forEach(([a,b],i)=>{if(p<i*.13)return;const x=20+i*118;s+=`<rect x="${x}" y="150" width="100" height="80" rx="12" style="fill:${i===0?'var(--soft)':'var(--acc-soft)'};stroke:var(--acc)"/>`+T(x+50,185,a,{s:14,b:1})+T(x+50,207,b,{s:12,c:'var(--mut)'});if(i)s+=arrow(x-16,190,x-2,190,'var(--ink)')});
  if(p>.7){s+=T(178,270,'R (Ω)',{s:13,b:1,c:'var(--energie)'})+T(296,270,'U (V)',{s:13,b:1,c:'var(--energie)'})+T(414,270,'nombre N',{s:13,b:1,c:'var(--energie)'})}
  if(p>.85)s+=T(300,340,'chaque bloc a une grandeur d’entrée et une grandeur de sortie',{s:15,b:1,c:'var(--acc-ink)'});return s}
function transfert(p){const pts=[];for(let T0=0;T0<=60;T0+=2)pts.push([T0,.5+T0*.05]);const k=ease(seg(p,0,.6));let s=plot(90,50,420,270,[0,60],[0,4],[{pts:pts.slice(0,Math.max(2,Math.round(pts.length*k))),c:'var(--acc)'}],'θ (°C)','U (V)',{tx:[0,20,40,60],ty:[0,1,2,3,4]});
  if(p>.7){s+=`<line x1="${90+20/60*420}" x2="${90+40/60*420}" y1="${320-1.5/4*270}" y2="${320-1.5/4*270}" style="stroke:var(--mouvement);stroke-width:2"/><line x1="${90+40/60*420}" x2="${90+40/60*420}" y1="${320-1.5/4*270}" y2="${320-2.5/4*270}" style="stroke:var(--mouvement);stroke-width:2"/>`+T(300,380,'sensibilité s = ΔU ÷ Δθ = 1,0 V ÷ 20 °C = 0,050 V/°C',{s:15,b:1,c:'var(--acc-ink)'})}return s}
function pont(p){let s='';s+=`<rect x="120" y="80" width="30" height="80" rx="4" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/><rect x="120" y="220" width="30" height="80" rx="4" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/>`+T(100,125,'R(θ)',{s:15,b:1,a:'end'})+T(100,265,'R',{s:15,b:1,a:'end'});
  s+=`<line x1="135" y1="40" x2="135" y2="80" style="stroke:var(--ink);stroke-width:2"/><line x1="135" y1="160" x2="135" y2="220" style="stroke:var(--ink);stroke-width:2"/><line x1="135" y1="300" x2="135" y2="340" style="stroke:var(--ink);stroke-width:2"/>`+T(135,30,'+ E',{s:15,b:1})+T(135,360,'0 V',{s:14});
  s+=`<line x1="135" y1="190" x2="250" y2="190" style="stroke:var(--ink);stroke-width:2"/><circle cx="250" cy="190" r="5" style="fill:var(--ink)"/>`;if(p>.3)s+=arrow(270,330,270,195,'var(--energie)')+T(285,265,'U',{s:16,b:1,a:'start',c:'var(--energie)'});
  if(p>.55)s+=T(430,170,'U = E × R ÷ (R + R(θ))',{s:19,b:1});if(p>.8)s+=T(430,230,'loi d’Ohm + loi des mailles',{s:14,c:'var(--mut)'})+T(430,255,'(courant de sortie négligeable)',{s:14,c:'var(--mut)'});return s}
function can(p,n=3){let s='';const N=2**n;const X=u=>90+u/5*420,Y=k=>330-k/N*260;s+=`<line x1="90" x2="520" y1="330" y2="330" style="stroke:var(--ink)"/><line x1="90" x2="90" y1="60" y2="330" style="stroke:var(--ink)"/>`;
  let d='';const m=Math.round(400*ease(seg(p,0,.6)));for(let i=0;i<=m;i++){const u=i/400*5;const k=Math.min(N-1,Math.floor(u/(5/N)));d+=(i?'L':'M')+X(u).toFixed(1)+' '+Y(k).toFixed(1)}s+=`<path d="${d}" style="fill:none;stroke:var(--acc);stroke-width:3"/>`;
  s+=T(520,355,'U (V)',{s:13,a:'end',b:1})+T(80,55,'N',{s:13,b:1,a:'end'})+T(300,40,n+' bits : '+N+' valeurs',{s:16,b:1});if(p>.7)s+=T(300,390,'quantum q = E(pleine échelle) ÷ 2ⁿ = '+fr(5/N,3)+' V',{s:16,b:1,c:'var(--acc-ink)'});return s}
const SL=[
 {title:'Choisir un instrument',dur:11,html:`<p>On choisit un instrument d’après son <b>étendue de mesure</b> (calibre), sa <b>résolution</b> (plus petite variation affichée) et son <b>temps de réponse</b>.</p><p>La notice donne sa précision, par exemple ± (0,5 % de la lecture + 2 digits).</p>`,frame:multi},
 {title:'Incertitude d’un appareil numérique',dur:10,html:`<p>La notice donne une tolérance ± a. L’incertitude-type de type B vaut :</p><p class="f">u = \\frac{a}{√3}</p><p>Exemple : 12,47 V affiché, ± (0,5 % + 2 digits) → a = 0,062 + 0,02 = 0,082 V, u ≈ 0,05 V.</p>`,frame:multi},
 {title:'La chaîne de mesure',dur:11,html:`<p>Une <b>chaîne de mesure</b> transforme une grandeur physique en nombre : capteur, conditionneur, convertisseur analogique-numérique (CAN), traitement.</p>`,frame:chaine},
 {title:'Caractéristique de transfert',dur:11,html:`<p>La <b>caractéristique de transfert</b> donne la grandeur de sortie en fonction de la grandeur d’entrée. Sa pente est la <b>sensibilité</b> :</p><p class="f">s = \\frac{ΔU}{Δθ}</p>`,frame:transfert},
 {title:'Le conditionneur : pont diviseur',dur:12,html:`<p>Un capteur résistif (thermistance, photorésistance) est placé dans un <b>pont diviseur de tension</b> pour obtenir une tension :</p><p class="f">U = E × \\frac{R}{R + R(θ)}</p><p>On choisit R pour que la sensibilité soit maximale dans la plage utile.</p>`,frame:pont},
 {title:'Le convertisseur analogique-numérique',dur:12,html:`<p>Un CAN de n bits code la tension en 2ⁿ valeurs. Le <b>quantum</b> est la plus petite variation de tension détectable :</p><p class="f">q = \\frac{E_{PE}}{2ⁿ}</p><p>La résolution en température vaut alors q / s.</p>`,frame:p=>can(p)}];

const EXO={vars:()=>({u1:RND(.8,1.4,2),ds:PICK([.04,.05,.08,.1]),E:5,R:PICK([4.7,10,22]),Rt:PICK([6.8,8.2,12,15]),n:PICK([8,10,12])}),stages:[
 {title:'Lire la caractéristique',kind:'num',html:v=>`<p>Un capteur délivre U = ${fr(v.u1,2)} V à 20 °C et ${fr(v.u1+20*v.ds,2)} V à 40 °C. La caractéristique est linéaire.</p>`,q:'Sensibilité s (en V/°C) ?',u:'V/°C',a:v=>v.ds,tol:.02,hints:['s = ΔU / Δθ.'],frame:transfert},
 {title:'Le pont diviseur',kind:'num',html:v=>`<p>E = 5,0 V ; R = ${fr(v.R,1)} kΩ ; la thermistance vaut R(θ) = ${fr(v.Rt,1)} kΩ.</p>`,q:'Tension de sortie U (en V) ?',u:'V',a:v=>5*v.R/(v.R+v.Rt),tol:.01,hints:['U = E × R / (R + R(θ)).'],frame:pont},
 {title:'Le quantum',kind:'num',html:v=>`<p>CAN de ${v.n} bits, pleine échelle 5,0 V.</p>`,q:'Quantum q (en mV) ?',u:'mV',a:v=>5000/2**v.n,tol:.01,hints:['q = 5,0 V / 2ⁿ, puis en mV.'],frame:(p,c,v)=>can(1,3)},
 {title:'La résolution en température',kind:'num',html:v=>`<p>q = ${fr(5000/2**v.n,2)} mV ; s = ${fr(v.ds,2)} V/°C.</p>`,q:'Plus petite variation de température détectable (en °C) ?',u:'°C',a:v=>5/2**v.n/v.ds,tol:.02,hints:['Δθ = q / s, avec q en volts.'],frame:transfert},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Décrire une chaîne de mesure et ses blocs.</li><li>Calculer une sensibilité, une tension de pont diviseur, un quantum.</li><li>Évaluer la résolution d’une chaîne.</li></ul></div><p>Dans <b>Manipuler</b>, conçois une chaîne de mesure de température.</p>`,frame:chaine}]};

/* paillasse : concevoir une chaîne de mesure */
const RS=[1,4.7,10,47,100],BITS=[8,10,12];
const Rth=th=>10*Math.exp(3950*(1/(th+273.15)-1/298.15));
const Us=(R,th)=>5*R/(R+Rth(th));
const sens=R=>(Us(R,35)-Us(R,25))/10;
const res=(R,n)=>5/2**n/sens(R);
const DEF={title:'Concevoir une chaîne de mesure de température',kick:'Paillasse virtuelle : capteur et CAN',
mission(){return{tg:PICK([.1,.2,.5])}},
init(){return{R:1,n:8,traced:false,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un aquarium doit être surveillé entre 25 et 35 °C avec une résolution de <b>${fr(M.tg,1)} °C</b> ou mieux. La thermistance CTN (10 kΩ à 25 °C) est placée dans un pont diviseur alimenté en 5,0 V.</p><ol><li>Choisis R et le nombre de bits du CAN, puis trace la caractéristique.</li><li>Calcule la sensibilité s entre 25 et 35 °C, puis la résolution q / s.</li><li>Valide la chaîne : la résolution doit être atteinte avec le CAN <b>le moins cher</b> (le moins de bits).</li></ol>`,
objs(){return[]},
draw(S,M){let s='';const pts=[];for(let th=0;th<=60;th+=2)pts.push([th,Us(S.R,th)]);s+=plot(80,40,330,260,[0,60],[0,5],S.traced?[{pts,c:'var(--acc)'}]:[],'θ (°C)','U (V)',{tx:[0,20,40,60],ty:[0,1,2,3,4,5]});
  if(S.traced){[25,35].forEach(th=>{const X=80+th/60*330,Y=300-Us(S.R,th)/5*260;s+=`<circle cx="${X}" cy="${Y}" r="6" style="fill:var(--mouvement)"/>`+T(X+8,Y-10,fr(Us(S.R,th),3)+' V',{s:13,b:1,a:'start'})})}
  s+=`<rect x="440" y="40" width="140" height="260" rx="12" style="fill:var(--soft)"/>`+T(510,75,'R = '+fr(S.R,1)+' kΩ',{s:15,b:1})+T(510,105,'CAN '+S.n+' bits',{s:15,b:1})+T(510,135,'E = 5,0 V',{s:14});
  s+=`<rect x="495" y="160" width="30" height="50" rx="4" style="fill:var(--card);stroke:var(--ink)"/>`+T(510,190,'CTN',{s:11,b:1})+`<rect x="495" y="230" width="30" height="50" rx="4" style="fill:var(--card);stroke:var(--ink)"/>`+T(510,260,'R',{s:12,b:1});
  s+=T(250,350,'cible : '+fr(M.tg,1)+' °C',{s:15,b:1,c:'var(--acc-ink)'});return s},
controls(){return[{label:'Résistance R',items:RS.map(r=>({t:fr(r,1)+' kΩ',a:'R'+r}))},{label:'CAN',items:BITS.map(n=>({t:n+' bits',a:'n'+n})).concat([{t:'Tracer la caractéristique',a:'tr'}])},{label:'Calculs',items:[{inp:'s',ph:'s =',u:'V/°C'},{inp:'r',ph:'résolution =',u:'°C'},{t:'Vérifier',a:'check'}]},{label:'Conception',items:[{t:'Valider la chaîne',a:'ok'}]}]},
act(a,S,M,E){if(a[0]==='R'){S.R=+a.slice(1);S.traced=false;S.ans={};return true}if(a[0]==='n'){S.n=+a.slice(1);S.ans.r=false;return true}if(a==='tr'){S.traced=true;return E.say('Caractéristique tracée : lis U à 25 °C et à 35 °C.')}
  if(a==='check'){if(!S.traced)return E.err('Trace d’abord la caractéristique.','tr');const s0=sens(S.R),r0=res(S.R,S.n);const s=E.inp('s'),r=E.inp('r');S.ans.s=E.cmp(s,s0,Math.abs(s-s0)<=.03*s0);S.ans.r=S.ans.s&&E.cmp(r,r0,Math.abs(r-r0)<=.04*r0);
   if(!S.ans.s)return E.err('s = (U(35 °C) − U(25 °C)) / 10 °C.','s');if(!S.ans.r)return E.err('Résolution = q / s, avec q = 5,0 V / 2ⁿ.','r');return E.ok('Correct : s = '+fr(s0,4)+' V/°C, résolution = '+fr(r0,3)+' °C.')}
  if(a==='ok'){if(!S.ans.r)return E.err('Vérifie d’abord tes calculs pour ce réglage.','calc');const r0=res(S.R,S.n);if(r0>M.tg)return E.err('Résolution insuffisante ('+fr(r0,2)+' °C) : augmente la sensibilité (choix de R) ou le nombre de bits.','tg');
   const mn=Math.min(...BITS.filter(n=>RS.some(R=>res(R,n)<=M.tg)));S.ans.ok=S.n===mn;return S.ans.ok?E.ok('Chaîne validée : '+S.n+' bits suffisent avec R = '+fr(S.R,1)+' kΩ.'):E.err('La cible est atteinte, mais un CAN de '+mn+' bits suffirait avec un meilleur choix de R.','cher')}},
hint(S){return 'La sensibilité est maximale quand R est proche de la résistance de la thermistance au milieu de la plage (environ 8 kΩ à 30 °C).'},
bilan(S,M){return{items:[[!!S.ans.s,'Sensibilité calculée',''],[!!S.ans.r,'Résolution calculée','q / s'],[!!S.ans.ok,'Chaîne optimale','cible '+fr(M.tg,1)+' °C']],html:'<p class="small">La sensibilité d’un pont diviseur est maximale quand R ≈ R(θ) au milieu de la plage.</p>'}},
demo:[['f',(S,M,B)=>{let best=null;BITS.forEach(n=>RS.forEach(R=>{if(!best&&res(R,n)<=M.tg)best={R,n}}));B.act('R'+best.R);B.act('n'+best.n);B.act('tr');B.input('s',fr(sens(best.R),5));B.input('r',fr(res(best.R,best.n),4));B.act('check');B.act('ok')}]]};

window.CHAP={num:10,level:'stl1',fam:'spcl',drill:'stl1-spcl10',chip:'10',theme:'energie',themeName:'Première STL · Sciences physiques et chimiques en laboratoire',title:'Instruments et chaîne de mesure',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'can',label:'Le CAN en 8 bits',type:'slides',kick:'Animation',slides:[{title:'Un CAN de 3 bits',dur:8,html:'<p>Avec 3 bits, seulement 8 valeurs : la conversion est grossière.</p>',frame:p=>can(p,3)},{title:'Un CAN de 8 bits',dur:8,html:'<p>Avec 8 bits, 256 valeurs : le quantum est 32 fois plus petit.</p>',frame:p=>can(p,8)}]},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
{/* paillasse ajoutée : étalonner un capteur de pression */
//@include tpkit.js
ADD('pression','Étalonner un capteur de pression',{title:'Étalonner un capteur de pression',kick:'Paillasse virtuelle : seringue, manomètre et voltmètre',
views:[{id:'graph',t:()=>'📈 U = f(P)',empty:'Note au moins 3 mesures.',draw:S=>S.pts.length<3?'':plot(80,40,440,290,[60,200],[0,4.5],[{pts:S.pts,dots:1,c:'var(--energie)'}],'P (kPa)','U (V)',{tx:[60,100,140,180],ty:[0,1,2,3,4]}).svg}],
mission(){return{a:PICK([.02,.022,.025]),b:PICK([.1,.2]),px:PICK([85,125,160])}},init(){return{P:100,pts:[],ans:{}}},
missionHTML:()=>`<p><b>Mission :</b> la tension U délivrée par le capteur est une fonction affine de la pression : U = a × P + b. Fais varier la pression avec la seringue, relève U et P (manomètre de référence), détermine a, puis mesure la pression inconnue d’un ballon.</p>`,
objs(){return[]},
draw(S,M){return`<rect x="60" y="150" width="200" height="40" rx="6" style="fill:var(--card);stroke:var(--ink)"/><rect x="${60+(200-S.P)*1.2}" y="152" width="12" height="36" style="fill:#888"/>`+T(160,215,'seringue',{s:13})+`<rect x="300" y="90" width="120" height="60" rx="8" style="fill:#333"/>`+T(360,128,fr(S.P,0)+' kPa',{s:16,b:1,c:'#ffd23f'})+T(360,170,'manomètre',{s:12})+`<rect x="440" y="90" width="120" height="60" rx="8" style="fill:#333"/>`+T(500,128,fr(M.a*S.P+M.b,3)+' V',{s:16,b:1,c:'#7fffb0'})+T(500,170,'capteur',{s:12})+LOG(S.pts.map(p=>fr(p[0],0)+' kPa : '+fr(p[1],3)+' V'),300,220,6)},
controls(){return[{label:'Seringue',items:[{t:'Comprimer (+20 kPa)',a:'p'},{t:'Détendre (−20 kPa)',a:'m'},{t:'Noter (P ; U)',a:'note'}]},{label:'Étalonnage',items:[{inp:'a',ph:'a =',u:'V/kPa'},{t:'Valider a',a:'va'}]},{label:'Ballon',items:[{t:'Brancher le ballon',a:'x'},{inp:'px',ph:'P =',u:'kPa'},{t:'Valider',a:'vx'}]}]},
act(a,S,M,E){if(a==='p'){S.P=Math.min(200,S.P+20);return true}if(a==='m'){S.P=Math.max(60,S.P-20);return true}if(a==='note'){S.pts=S.pts.filter(p=>p[0]!==S.P);S.pts.push([S.P,Math.round((M.a*S.P+M.b)*1000)/1000]);S.pts.sort((x,y)=>x[0]-y[0]);return true}
 if(a==='va'){if(S.pts.length<4)return E.err('Fais au moins quatre mesures.','peu');const x=E.inp('a');if(!E.cmp(x,M.a,Math.abs(x-M.a)<=M.a*.04))return E.err('a est la pente de la droite U = f(P).','a');S.ans.a=1;return E.ok('a = '+fr(M.a,3)+' V/kPa ; b = '+fr(M.b,1)+' V.')}
 if(a==='x'){if(!S.ans.a)return E.say('Termine d’abord l’étalonnage.');S.ux=M.a*M.px+M.b;return E.say('Avec le ballon : U = '+fr(S.ux,3)+' V.')}
 if(a==='vx'){if(!S.ux)return E.say('Branche d’abord le ballon.');const x=E.inp('px');S.ans.px=x;if(!E.cmp(x,M.px,Math.abs(x-M.px)<=2))return E.err('P = (U − b) ÷ a.','px');return E.ok('P(ballon) = '+M.px+' kPa.')}},
hint(){return 'Relève au moins quatre couples (P ; U).'},
bilan(S,M,E){return{items:[[!!S.ans.a,'Courbe d’étalonnage exploitée'],[S.ans.px!=null&&Math.abs(S.ans.px-M.px)<=2,'Pression du ballon',M.px+' kPa']]}},
demo:[['a','m'],['a','m'],['a','note'],['a','p'],['a','note'],['a','p'],['a','note'],['a','p'],['a','note'],['a','p'],['a','note'],['i','a',(S,M)=>fr(M.a,3)],['a','va'],['a','x'],['i','px',(S,M)=>String(M.px)],['a','vx']]});
}
