{
/* Première spécialité · Chapitre 16 · Aspects énergétiques des phénomènes électriques */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
/* circuit rectangulaire générique */
const wire=(pts,c='var(--ink)')=>`<path d="M${pts.map(p=>p.join(' ')).join(' L')}" style="fill:none;stroke:${c};stroke-width:3"/>`;
const resistor=(x,y,lab='R')=>`<rect x="${x-30}" y="${y-12}" width="60" height="24" style="fill:#fff;stroke:var(--ink);stroke-width:2.5"/>`+T(x,y-20,lab,{s:14,b:1});
const pile=(x,y)=>`<line x1="${x-6}" x2="${x-6}" y1="${y-22}" y2="${y+22}" style="stroke:var(--ink);stroke-width:3"/><line x1="${x+6}" x2="${x+6}" y1="${y-11}" y2="${y+11}" style="stroke:var(--ink);stroke-width:6"/>`+T(x-14,y-26,'P',{s:12,b:1})+T(x+16,y-26,'N',{s:12,b:1});
/* 1. porteurs de charge */
function porteurs(p){let s=wire([[120,80],[275,80]])+wire([[325,80],[480,80],[480,260],[120,260],[120,80]]);s+=`<line x1="294" x2="294" y1="56" y2="104" style="stroke:var(--ink);stroke-width:3"/><line x1="306" x2="306" y1="68" y2="92" style="stroke:var(--ink);stroke-width:6"/>`+T(280,50,'P',{s:13,b:1})+T(320,50,'N',{s:13,b:1});
  s+=resistor(480,170).replace('width="60" height="24"','width="24" height="60"').replace(/x="450" y="158"/,'x="468" y="140"');s+=T(505,176,'R',{s:15,b:1,a:'start'});const t=p*4;for(let i=0;i<14;i++){const u=((i/14)+t*.15)%1;const L=2*(360+180);let d=u*L,x,y;if(d<360){x=120+d;y=80}else if(d<540){x=480;y=80+(d-360)}else if(d<900){x=480-(d-540);y=260}else{x=120;y=260-(d-900)}
   if(y===80&&x>270&&x<330)continue;s+=`<circle cx="${x}" cy="${y}" r="5" style="fill:var(--acc)"/>`}
  s+=arrow(250,290,350,290,'var(--mouvement)')+T(300,315,'sens conventionnel du courant I',{s:13,b:1,c:'var(--mouvement)'})+arrow(350,230,250,230,'var(--acc)')+T(300,222,'électrons',{s:13,b:1,c:'var(--acc-ink)'});
  if(p>.6)s+=bubble(110,350,380,'dans un métal, les électrons vont du − vers le + (hors du générateur)');return s}
/* 2. intensité : débit de charges */
function debit(p){let s=`<rect x="60" y="150" width="480" height="80" rx="10" style="fill:#f1ede4;stroke:var(--ink);stroke-width:2"/><ellipse cx="300" cy="190" rx="16" ry="40" style="fill:var(--acc-soft);stroke:var(--acc);stroke-width:2"/>`;
  const t=p*6;let n=0;for(let i=0;i<22;i++){const x=((i*26+t*60)%480)+60;const y=165+((i*37)%50);s+=`<circle cx="${x}" cy="${y}" r="5" style="fill:var(--acc)"/>`;}n=Math.floor(t*60/26*1);
  s+=T(300,120,'section',{s:13,b:1,c:'var(--acc-ink)'});s+=`<rect x="400" y="270" width="170" height="54" rx="8" style="fill:#111"/>`+T(485,305,'N = '+n,{s:20,b:1,c:'#7fffb0'})+T(160,300,'Δt = '+fr(t,1)+' s',{s:18,b:1});
  if(p>.6)s+=T(300,380,'I = Q / Δt  avec Q = N × e',{s:20,b:1,c:'var(--acc-ink)'});return s}
/* 3. source réelle */
function source(p,E0=4.5,r=1.5){let s=`<rect x="40" y="70" width="170" height="120" rx="10" style="fill:none;stroke:var(--mut);stroke-dasharray:6 4"/>`+T(125,60,'pile réelle',{s:13,b:1,c:'var(--mut)'});
  s+=`<circle cx="80" cy="130" r="18" style="fill:#fff;stroke:var(--ink);stroke-width:2.5"/>`+T(80,136,'E',{s:15,b:1})+resistor(160,130,'r')+wire([[98,130],[130,130]])+wire([[62,130],[30,130],[30,230],[250,230],[250,130],[190,130]]);s+=T(140,260,'U_{PN} = E − r I',{s:18,b:1});
  const I=lerp(0,2.4,ease(seg(p,.2,.9)));const pts=[];for(let i=0;i<=40;i++){const x=i/40*I;pts.push([x,E0-r*x])}const P=plot(300,50,270,250,[0,3],[0,5],[{pts,c:'var(--energie)',w:3}],'I (A)','U_PN (V)',{tx:[0,1,2,3],ty:[0,1,2,3,4,5]});s+=P.svg;
  if(p>.85)s+=T(P.X(0)+10,P.Y(E0)-10,'E (à vide)',{s:12,b:1,a:'start'})+T(P.X(2),P.Y(1.6),'pente : −r',{s:13,b:1,c:'var(--energie)'});return s}
/* 4. puissance et énergie : kWh */
function puissance(p){let s='';const D=[['bouilloire',2000],['radiateur',1500],['télévision',100],['lampe LED',8]];D.forEach(([n,P],i)=>{const k=ease(seg(p,i*.12,i*.12+.4));const y=70+i*60;s+=T(150,y+18,n,{s:15,b:1,a:'end'})+`<rect x="160" y="${y}" width="${Math.max(3,P/2000*360*k)}" height="28" rx="5" style="fill:var(--energie);opacity:${.9-i*.15}"/>`+(k>.9?T(170+Math.max(3,P/2000*360),y+19,P+' W',{s:13,b:1,a:'start'}):'')});
  if(p>.6)s+=T(300,330,'E = P × Δt',{s:22,b:1})+T(300,362,'1 kWh = 1 000 W × 3 600 s = 3,6 × 10⁶ J',{s:16,b:1,c:'var(--acc-ink)'});return s}
/* 5. effet Joule */
function joule(p){let s=wire([[80,200],[220,200]])+wire([[380,200],[520,200]]);const heat=ease(seg(p,.1,.7));s+=`<rect x="220" y="175" width="160" height="50" rx="6" style="fill:rgb(${200+55*heat},${200-120*heat},${200-150*heat});stroke:var(--ink);stroke-width:2.5"/>`+T(300,160,'conducteur ohmique R',{s:14,b:1});
  for(let i=0;i<6;i++){const y=165-((p*120+i*18)%70);if(heat>.3)s+=`<path d="M${235+i*26} ${y+10} q 6 -8 0 -16 q -6 -8 0 -16" style="fill:none;stroke:#d97a3a;stroke-width:2;opacity:${heat}"/>`}
  if(p>.6)s+=T(300,290,'P_{J} = R I² = U² / R',{s:22,b:1})+T(300,330,'énergie électrique → énergie thermique',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 6. bilan de puissance et rendement */
function bilan(p,eta=.75,lab=['moteur','électrique','mécanique']){let s='';const k=ease(seg(p,0,.5));const W=360,H=70;s+=`<rect x="60" y="160" width="${80*k}" height="${H}" style="fill:var(--energie)"/>`+T(100,150,'P reçue',{s:14,b:1})+T(100,250,lab[1],{s:12,c:'var(--mut)'});
  s+=`<rect x="250" y="120" width="140" height="150" rx="14" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`+T(320,200,lab[0],{s:16,b:1});if(k>.99){s+=`<rect x="140" y="160" width="110" height="${H}" style="fill:var(--energie);opacity:.7"/>`}
  const k2=ease(seg(p,.5,.9));if(k2>0){s+=`<rect x="390" y="160" width="${150*k2}" height="${H*eta}" style="fill:var(--matiere)"/>`+T(470,150,'P utile',{s:14,b:1})+T(470,175+H*eta,lab[2],{s:12,c:'var(--mut)'});s+=`<path d="M320 270 L320 ${270+60*k2}" style="stroke:var(--mouvement);stroke-width:${H*(1-eta)}"/>`+T(330,345,'pertes (effet Joule)',{s:13,b:1,a:'start',c:'var(--mouvement)'})}
  if(p>.92)s+=T(300,60,'η = P_{utile} / P_{reçue} = '+Math.round(eta*100)+' %',{s:20,b:1,c:'var(--acc-ink)'});return s}

const SL_C=[
 {title:'Les porteurs de charge',dur:9,html:`<p>Le courant électrique est un déplacement d’ensemble de porteurs de charge :</p><ul><li>dans les métaux, les <b>électrons libres</b>, en sens opposé au sens conventionnel du courant ;</li><li>dans les solutions, les <b>ions</b> : cations dans le sens du courant, anions en sens inverse.</li></ul>`,frame:porteurs},
 {title:'Intensité et débit de charges',dur:9,html:`<p>L’intensité est le débit de charges à travers une section du conducteur :</p><p class="f">I = \\frac{Q}{Δt}</p><p>I en A, Q en C, Δt en s. Pour N électrons : Q = N × e, avec e = 1,6 × 10⁻¹⁹ C.</p>`,frame:debit},
 {title:'Modèle d’une source réelle',dur:11,html:`<p>Une source réelle = source idéale (force électromotrice E) en série avec une résistance interne r :</p><p class="f">U_{PN} = E − r × I</p><p>À vide (I = 0), U<sub>PN</sub> = E. Plus elle débite, plus sa tension diminue.</p>`,frame:p=>source(p)},
 {title:'Puissance et énergie électriques',dur:9,html:`<p class="f">P = U × I     E = P × Δt</p><p>P en W, E en J. Unité pratique : le kilowattheure, 1 kWh = 3,6 × 10⁶ J.</p>`,frame:puissance},
 {title:'L’effet Joule',dur:9,html:`<p>Un conducteur ohmique convertit toute l’énergie électrique reçue en énergie thermique :</p><p class="f">P_{J} = R × I² = \\frac{U²}{R}</p><p>Utile (radiateur, bouilloire, fusible) ou perte (câbles, moteurs).</p>`,frame:joule},
 {title:'Bilan de puissance et rendement',dur:11,html:`<p class="f">P_{reçue} = P_{utile} + P_{pertes}     η = \\frac{P_{utile}}{P_{reçue}}</p><p>Pour une source réelle : E I = U<sub>PN</sub> I + r I². Pour une chaîne de convertisseurs : η = η₁ × η₂ × …</p>`,frame:p=>bilan(p)}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>{const E=PICK([4.5,6,9,12]),r=PICK([.5,1,1.5,2]),I=PICK([.2,.4,.5,.8]);const P=PICK([800,1200,2000]),h=PICK([1.5,2,3]),N=PICK([3,5,7.5]);return{E,r,I,U:E-r*I,P,h,N}},stages:[
 {title:'Intensité',kind:'num',html:v=>`<p>En Δt = 2,0 s, N = ${fr(v.N,1)} × 10¹⁸ électrons traversent une section d’un fil.</p>`,q:'Calcule l’intensité du courant.',u:'A',a:v=>v.N*1e18*1.6e-19/2,tol:.02,hints:['Q = N × e, puis I = Q / Δt.'],frame:p=>debit(.6)},
 {title:'Tension aux bornes',kind:'num',html:v=>`<p>Une pile a pour f.é.m. E = ${fr(v.E,1)} V et pour résistance interne r = ${fr(v.r,1)} Ω. Elle débite I = ${fr(v.I,1)} A.</p>`,q:'Calcule la tension U<sub>PN</sub>.',u:'V',a:v=>v.U,tol:.01,hints:['U<sub>PN</sub> = E − r I.'],frame:(p,c,v)=>source(1,v.E>5?4.5:v.E,1.5)},
 {title:'Pertes dans la pile',kind:'num',html:v=>`<p>Même pile : r = ${fr(v.r,1)} Ω, I = ${fr(v.I,1)} A.</p>`,q:'Calcule la puissance perdue par effet Joule dans la pile.',u:'W',a:v=>v.r*v.I*v.I,tol:.02,hints:['P<sub>J</sub> = r I².'],frame:p=>joule(1)},
 {title:'Rendement de la pile',kind:'num',html:v=>`<p>E = ${fr(v.E,1)} V, U<sub>PN</sub> = ${fr(v.U,2)} V.</p>`,q:'Calcule le rendement de la pile (en %).',u:'%',a:v=>v.U/v.E*100,tol:.01,hints:['η = U<sub>PN</sub> I / (E I) = U<sub>PN</sub> / E.'],frame:(p,c,v)=>bilan(1,v.U/v.E,['pile','chimique','électrique'])},
 {title:'Énergie consommée',kind:'num',html:v=>`<p>Un appareil de puissance ${v.P} W fonctionne ${fr(v.h,1)} h.</p>`,q:'Énergie consommée, en kWh ?',u:'kWh',a:v=>v.P/1000*v.h,tol:.01,hints:['E = P × Δt avec P en kW et Δt en h.'],frame:puissance},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Relier intensité et débit de charges.</li><li>Utiliser le modèle U<sub>PN</sub> = E − r I.</li><li>Faire un bilan de puissance et calculer un rendement.</li></ul></div><p>Dans <b>Manipuler</b>, trace la caractéristique d’une pile.</p>`,frame:p=>bilan(1)}]};

/* paillasse : caractéristique d’une pile */
const DEF={views:[{id:'graph',t:()=>'📈 U = f(I)',empty:'Relève au moins 2 points de mesure.',draw:(S,M)=>S.pts.length<2?'':plot(80,40,470,310,[0,1.2],[0,8],[{pts:S.pts.map(q=>[q[0],q[1]]),dots:1,c:'var(--energie)'}],'I (A)','U_PN (V)',{tx:[0,.2,.4,.6,.8,1,1.2],ty:[0,2,4,6,8]}).svg}],
title:'Tracer la caractéristique d’une pile',kick:'Paillasse virtuelle : source réelle',
mission(){return{E:PICK([4.5,4.8,6.0,7.2]),r:PICK([1.2,1.8,2.5,3.2])}},
init(){return{R:20,pts:[],open:false,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> la pile alimente un rhéostat R. Fais varier R, relève U<sub>PN</sub> et I pour plusieurs réglages, puis détermine la <b>force électromotrice E</b> et la <b>résistance interne r</b> de la pile.</p><p class="small">Ouvre l’onglet graphique pour voir tes points.</p>`,
objs(){return[]},
meas(S,M){if(S.open)return[0,M.E];const I=M.E/(S.R+M.r);return[I,M.E-M.r*I]},
draw(S,M,E){const [I,U]=DEF.meas(S,M);let s=wire([[100,100],[100,60],[480,60],[480,300],[100,300],[100,180]]);s+=pile(100,140);s+=S.open?`<line x1="300" x2="330" y1="300" y2="285" style="stroke:var(--ink);stroke-width:3"/><rect x="296" y="292" width="40" height="16" style="fill:#fff"/>`:'';
  s+=`<rect x="440" y="150" width="80" height="40" style="fill:#fff;stroke:var(--ink);stroke-width:2.5"/><line x1="430" y1="200" x2="530" y2="140" style="stroke:var(--ink);stroke-width:2"/>`+T(560,175,'R = '+S.R+' Ω',{s:13,b:1});
  s+=`<circle cx="230" cy="60" r="20" style="fill:#fff;stroke:var(--ink);stroke-width:2.5"/>`+T(230,66,'A',{s:16,b:1});s+=`<rect x="160" y="320" width="150" height="52" rx="8" style="fill:#111"/>`+T(235,354,fr(I,3)+' A',{s:20,b:1,c:'#7fffb0'});
  s+=wire([[100,110],[30,110],[30,250]])+wire([[100,170],[60,170],[60,250]])+`<circle cx="45" cy="270" r="22" style="fill:#fff;stroke:var(--ink);stroke-width:2.5"/>`+T(45,276,'V',{s:16,b:1});s+=`<rect x="330" y="320" width="150" height="52" rx="8" style="fill:#111"/>`+T(405,354,fr(U,2)+' V',{s:20,b:1,c:'#7fffb0'});
  return s},
controls(S,M){return[{label:'Rhéostat',items:[{t:'R − 5 Ω',a:'m5'},{t:'R − 1 Ω',a:'m1'},{t:'R + 1 Ω',a:'p1'},{t:'R + 5 Ω',a:'p5'},{t:S.open?'Fermer l’interrupteur':'Ouvrir l’interrupteur',a:'sw'}]},{label:'Mesures',items:[{t:'Noter ce point',a:'note'}]},{label:'Résultats',items:[{inp:'E',ph:'E =',u:'V'},{inp:'r',ph:'r =',u:'Ω'},{t:'Vérifier',a:'check'}]}]},
act(a,S,M,E){const st={m5:-5,m1:-1,p1:1,p5:5}[a];if(st!=null){S.R=Math.max(2,Math.min(50,S.R+st));return true}if(a==='sw'){S.open=!S.open;return true}
  if(a==='note'){const q=DEF.meas(S,M);if(S.pts.some(z=>Math.abs(z[0]-q[0])<1e-6))return E.say('Ce point est déjà noté : change R.');S.pts.push(q);return E.say('Point noté : I = '+fr(q[0],3)+' A, U = '+fr(q[1],2)+' V.')}
  if(a==='check'){if(S.pts.length<4)return E.say('Relève au moins 4 points bien répartis.');const e=E.inp('E'),r=E.inp('r');S.ans={e,r};const ok1=E.cmp(e,M.E,Math.abs(e-M.E)<=.04*M.E),ok2=E.cmp(r,M.r,Math.abs(r-M.r)<=.08*M.r);S.ans.ok=ok1&&ok2;return S.ans.ok?E.ok('Exact : E = '+fr(M.E,1)+' V et r = '+fr(M.r,1)+' Ω.'):E.err(ok1?'r est l’opposé de la pente de la droite U = f(I).':'E est l’ordonnée à l’origine (tension à vide, I = 0).','calc')}},
hint(S,M){if(S.pts.length<4)return 'Note plusieurs points pour des valeurs de R très différentes (et à vide, interrupteur ouvert).';return 'La droite U = E − r I : ordonnée à l’origine E, pente −r.'},
bilan(S,M,E){return{items:[[S.pts.length>=4,'Au moins 4 points relevés'],[S.ans.e!=null&&Math.abs(S.ans.e-M.E)<=.04*M.E,'f.é.m. trouvée','E = '+fr(M.E,1)+' V'],[S.ans.r!=null&&Math.abs(S.ans.r-M.r)<=.08*M.r,'Résistance interne trouvée','r = '+fr(M.r,1)+' Ω']],html:'<p class="small">Une pile idéale aurait r = 0 : sa tension ne dépendrait pas du courant débité.</p>'}},
demo:[['a','note'],['a','m5'],['a','note'],['a','m5'],['a','note'],['a','m5'],['a','note'],['i','E',(S,M)=>fr(M.E,2)],['i','r',(S,M)=>fr(M.r,2)],['a','check']]};

window.CHAP={num:16,level:'premiere',chip:'16',theme:'energie',themeName:'Première spé · L’énergie : conversions et transferts',title:'Énergie électrique',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Étudie un convertisseur d’énergie réel.',items:[{t:'Panneau photovoltaïque',d:'Caractéristique et puissance maximale.',href:'../labs/panneau-pv.html'}]}]};
}
