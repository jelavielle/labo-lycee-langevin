{
const {t:T,arrow,bubble,ease,seg,lerp,plot,meter}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const W='stroke:var(--ink);stroke-width:3;fill:none';
function circuit(p,mode){const charge=mode!=='decharge';const u=charge?1-Math.exp(-p*5):Math.exp(-p*5);let s=`<path d="M80 320V100H200M260 100H400V170M400 230V320H80" style="${W}"/><rect x="200" y="88" width="60" height="24" style="fill:var(--card);stroke:var(--ink);stroke-width:3"/>`+T(230,78,'R',{b:1});
  s+=`<line x1="360" y1="170" x2="440" y2="170" style="stroke:var(--ink);stroke-width:5"/><line x1="360" y1="230" x2="440" y2="230" style="stroke:var(--ink);stroke-width:5"/>`+T(460,205,'C',{b:1,a:'start'});
  if(charge)s+=`<line x1="58" y1="200" x2="102" y2="200" style="stroke:var(--ink);stroke-width:3"/><line x1="68" y1="220" x2="92" y2="220" style="stroke:var(--ink);stroke-width:7"/>`+T(40,215,'E',{b:1});else s+=`<rect x="76" y="190" width="8" height="40" style="fill:var(--card)"/>`;
  const n=Math.round(u*7);for(let i=0;i<n;i++)s+=T(370+i*10,186,'+',{s:13,b:1,c:'var(--matiere)'})+T(370+i*10,224,'−',{s:13,b:1,c:'var(--mouvement)'});
  const I=charge?Math.exp(-p*5):-Math.exp(-p*5);for(let k=0;k<8;k++){const pos=((k/8-p*3*Math.sign(I))%1+1)%1*700;let x,y;if(pos<120){x=80;y=320-pos*1.83}else if(pos<440){x=80+(pos-120);y=100}else{x=400;y=100+(pos-440)*.27}if(Math.abs(I)>.05)s+=`<circle cx="${x}" cy="${y}" r="5" style="fill:var(--mouvement);opacity:${Math.min(1,Math.abs(I)*2)}"/>`}
  const pts=[];for(let q=0;q<=p;q+=.01)pts.push([q*5,(charge?1-Math.exp(-q*5):Math.exp(-q*5))*6]);s+=plot(470,250,110,110,[0,5],[0,6.5],[{pts,w:2}],'t/τ','u_C',{tx:[],ty:[]}).svg;return s}
function rel(p){let s='';s+=bubble(110,60,380,'q = C × u_C');if(p>.3)s+=bubble(110,120,380,'i = dq/dt = C × du_C/dt');if(p>.6)s+=bubble(110,180,380,'C en farads (F) : µF, nF, pF');if(p>.8)s+=T(300,300,'Plus C est grande, plus le condensateur stocke de charge sous une même tension',{s:14,b:1});return s}
function eqdiff(p){const L=['Loi des mailles : E = u_R + u_C','u_R = R i = R C du_C/dt','τ du_C/dt + u_C = E   avec τ = RC','u_C(t) = E (1 − e^{−t/τ})'];let s='';L.forEach((l,i)=>{if(p>i*.22)s+=`<rect x="60" y="${50+i*76}" width="480" height="56" rx="14" style="fill:var(--acc-soft)"/>`+T(300,86+i*76,l,{b:1,s:19})});return s}
function tau(p,E=6,ex){if(ex!==undefined)p=ex?1:.62;const pts=[];for(let t=0;t<=(ex!==undefined?5:lerp(0,5,ease(seg(p,0,.6))));t+=.05)pts.push([t,E*(1-Math.exp(-t))]);const P=plot(80,40,460,290,[0,5],[0,E*7/6],[{pts}],'t / τ','u_C (V)',{tx:[0,1,2,3,4,5],ty:E<=6?[0,2,4,6]:[0,3,6,9,12].filter(x=>x<=E*7/6)});let s=P.svg;
  if(p>.65)s+=`<path d="M${P.X(0)} ${P.Y(E*.632)}H${P.X(1)}V${P.Y(0)}" style="fill:none;stroke:var(--ink);stroke-width:2;stroke-dasharray:6 4"/><line x1="${P.X(0)}" y1="${P.Y(0)}" x2="${P.X(1)}" y2="${P.Y(E)}" style="stroke:var(--acc);stroke-width:2"/><line x1="${P.X(0)}" y1="${P.Y(E)}" x2="${P.X(5)}" y2="${P.Y(E)}" style="stroke:var(--mut);stroke-dasharray:5 4"/>`+bubble(P.X(1)+10,P.Y(E*.632)+10,190,'63 % de E à t = τ');return s}
const SL_C=[
 {title:'Le condensateur',dur:6,html:`<p>Deux armatures conductrices séparées par un isolant. En charge, elles portent des charges opposées +q et −q.</p>`,frame:p=>rel(p)},
 {title:'La charge d’un condensateur',dur:7,html:`<p>Avec un générateur, le condensateur se charge à travers R : le courant est maximal au début, puis s’annule ; u<sub>C</sub> tend vers E.</p>`,frame:p=>circuit(p,'charge')},
 {title:'L’équation différentielle',dur:8,html:`<p>La loi des mailles et i = C du<sub>C</sub>/dt donnent une équation différentielle du premier ordre, dont la solution est une exponentielle.</p>`,frame:eqdiff},
 {title:'Le temps caractéristique τ = RC',dur:7,html:`<p class="f">τ = R × C</p><p>À t = τ, u<sub>C</sub> atteint 63 % de E. Au-delà de 5τ, le condensateur est chargé. La tangente à l’origine coupe l’asymptote en t = τ.</p>`,frame:tau},
 {title:'La décharge',dur:7,html:`<p>Sans générateur, le condensateur se décharge dans R : u<sub>C</sub>(t) = E e<sup>−t/τ</sup>. Le courant change de sens.</p>`,frame:p=>circuit(p,'decharge')}];
function acq(t){const ph=Math.min(2,Math.floor(t)),f=Math.min(1,t-ph);let s=circuit(ph===0?0:ph===1?f:1,'charge');
  s+=`<rect x="460" y="40" width="120" height="70" rx="10" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`+T(520,70,'carte',{b:1,s:13})+T(520,90,"d’acquisition",{b:1,s:13})+`<path d="M440 200C500 200 520 150 520 110" style="fill:none;stroke:var(--mut);stroke-width:2"/>`;
  if(ph===0)s+=bubble(110,350,300,'voie de mesure sur u_C, durée adaptée à τ');if(ph===1)s+=bubble(110,350,300,'fermer l’interrupteur : t = 0');if(ph===2)s+=bubble(110,350,300,'lire τ à 63 % ou par la tangente');return s}
const SL_A=[
 {title:'Brancher l’acquisition',dur:4,html:`<p>On mesure u<sub>C</sub> avec une carte d’acquisition (ou un oscilloscope). La durée d’enregistrement doit couvrir environ 5τ.</p>`,frame:p=>acq(p)},
 {title:'Déclencher',dur:6,html:`<p>L’acquisition démarre à la fermeture de l’interrupteur.</p>`,frame:p=>acq(1+p)},
 {title:'Exploiter',dur:4,html:`<p>On lit τ sur la courbe (63 % de E, ou tangente à l’origine) et on compare à RC.</p>`,frame:p=>acq(2+p)}];
const EXO={kick:'Exercice guidé',vars:()=>({R:PICK([1,2.2,4.7,10,22,47]),C:PICK([10,22,47,100,220,470]),E:PICK([5,6,9,12]),R2:PICK([1,2.2,4.7,10]),t2:PICK([.05,.1,.2,.5,1])}),stages:[
 {title:'Le temps caractéristique',kind:'num',html:v=>`<p>R = ${fr(v.R,1)} kΩ ; C = ${v.C} µF.</p>`,q:'Calcule τ.',u:'s',a:v=>v.R*1e3*v.C*1e-6,tol:.01,hints:['τ = R × C, avec R en Ω et C en F.'],frame:(p,c,v)=>tau(p,v.E,!!p)},
 {title:'Charge complète',kind:'num',html:v=>`<p>τ = ${fr(v.R*v.C*1e-3,3)} s.</p>`,q:'Au bout de combien de temps le condensateur est-il pratiquement chargé ?',u:'s',a:v=>5*v.R*v.C*1e-3,hints:['Au bout de 5τ, la charge est terminée à 1 % près.'],tol:.01,frame:(p,c,v)=>tau(p,v.E,!!p)},
 {title:'À t = τ',kind:'num',html:v=>`<p>E = ${fr(v.E,1)} V.</p>`,q:'Que vaut u<sub>C</sub> à t = τ ?',u:'V',a:v=>v.E*(1-Math.exp(-1)),tol:.02,hints:['u<sub>C</sub>(τ) = E (1 − e<sup>−1</sup>) ≈ 0,63 E.'],frame:(p,c,v)=>tau(p,v.E,!!p)},
 {title:'L’intensité initiale',kind:'num',html:`<p>À t = 0, u<sub>C</sub> = 0 : toute la tension E est aux bornes de R.</p>`,q:v=>`Calcule i(0) (en mA) avec E = ${fr(v.E,1)} V et R = ${fr(v.R,1)} kΩ.`,u:'mA',a:v=>v.E/v.R,tol:.01,hints:['i(0) = E / R.'],frame:p=>circuit(.05,'charge')},
 {title:'Un condensateur inconnu',kind:'num',html:v=>`<p>Avec R = ${fr(v.R2,1)} kΩ, on mesure τ = ${fr(v.t2,2)} s.</p>`,q:'Quelle est la capacité C (en µF) ?',u:'µF',a:v=>v.t2/(v.R2*1e3)*1e6,tol:.02,hints:['C = τ / R.'],frame:(p,c,v)=>tau(p,v.E,!!p)},
 {title:'La décharge',kind:'choice',html:`<p>On décharge le condensateur dans la résistance.</p>`,q:'Pendant la décharge, le courant…',opts:['circule dans le même sens que pendant la charge','circule en sens inverse et décroît exponentiellement','est constant'],a:1,frame:p=>circuit(.3,'decharge')},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Relier q, C, u<sub>C</sub> et i.</li><li>Établir et résoudre l’équation de charge.</li><li>Calculer et mesurer τ = RC.</li><li>Décrire la décharge.</li></ul></div>`,frame:(p,c,v)=>tau(p,v.E,!!p)}]};
window.CHAP={num:14,theme:'ondes',themeName:'Ondes et signaux',title:'Dynamique d’un système électrique',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'acq',label:'Enregistrer une charge',type:'slides',kick:'Animation',slides:SL_A},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'labo',label:'Labos libres',type:'labs',kick:'Labos libres',title:'Expérimente librement',html:'Charge, décharge et capteur capacitif, en 2D ou en 3D.',items:[{t:'Charge d’un condensateur',d:'R et C au choix, oscilloscope, méthodes des 63 % et de la tangente.',href:'../labs/rc.html#charge'},{t:'Décharge d’un condensateur',d:'Méthode des 37 %, capacité inconnue.',href:'../labs/rc.html#decharge'},{t:'Paillasse en 3D',d:'Le même circuit, en relief.',href:'../labs/rc-3d.html#charge'},{t:'Capteur capacitif',d:'Mesurer l’humidité d’un sol.',href:'../labs/capteur-capacitif.html'}]}]};
}
