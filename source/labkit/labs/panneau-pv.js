{
const {fr,sig,num}=Lab;
const NVT=1.2023,I0=3/(Math.exp(21/NVT)-1),AREA=0.30;
const S={E:1000,Ri:30,gm:'IV'};
const RV=[];for(let i=0;i<=60;i++)RV.push(+(0.5*10**(i/15)).toPrecision(2));
const Isc=()=>3.0*S.E/1000,Iv=V=>Isc()-I0*(Math.exp(V/NVT)-1);
const Voc=()=>NVT*Math.log(Isc()/I0+1);
function op(){const R=RV[S.Ri];let lo=0,hi=Voc();for(let k=0;k<60;k++){const m=(lo+hi)/2;Iv(m)-m/R>0?lo=m:hi=m}const V=(lo+hi)/2;return{V,I:V/R}}
const curve=()=>{const p=[],v=Voc();for(let i=0;i<=120;i++){const V=v*i/120;p.push([V,Math.max(0,Iv(V))])}return p};
const pmax=()=>{let b=0,bv=0;for(let i=0;i<=2000;i++){const V=Voc()*i/2000,P=V*Iv(V);if(P>b){b=P;bv=V}}return{P:b,V:bv}};
let acc=1,R={V:0,I:0};
const C={id:'panneau-pv',kicker:'Terminale spécialité · Ondes et signaux · La lumière : un flux de photons',
title:'Labo : caractéristique d’un panneau photovoltaïque',
lead:'Branche une résistance variable aux bornes d’un panneau solaire éclairé, relève la tension et l’intensité, trace la caractéristique I(U) et trouve le point de puissance maximale et le rendement.',
legend:'Panneau de 36 cellules, surface S = 0,30 m², à 25 °C. L’éclairement est réglable (soleil d’été à midi ≈ 1 000 W/m²).',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Panneau solaire sous une lampe, relié à une résistance variable, un voltmètre et un ampèremètre',svg:`<g id="sun"></g><g transform="translate(40,150) skewX(-12)"><rect width="220" height="140" rx="4" class="w" style="fill:var(--soft)"/><g style="stroke:var(--line)">${Array.from({length:9},(_,i)=>`<line x1="${(i+1)*22}" y1="0" x2="${(i+1)*22}" y2="140"/>`).join('')}${Array.from({length:3},(_,i)=>`<line x1="0" y1="${(i+1)*35}" x2="220" y2="${(i+1)*35}"/>`).join('')}</g></g>
<path d="M245 200h70v-40h40M245 260h70v60h40" class="w" style="stroke-width:2"/><rect x="355" y="140" width="34" height="40" rx="2" class="w" style="fill:var(--bg)"/><path d="M350 190l50-60" class="w" style="stroke-width:1.5"/><text x="402" y="128" class="mu">R</text>
${Chem.meter(400,200,130,80,'dU','voltmètre')}${Chem.meter(400,295,130,80,'dI','ampèremètre')}`,
  init(s){this.s=s},update(dt){const s=this.s;acc+=dt;if(acc>.3){acc=0;const o=op();R={V:o.V*(1+Chem.noise(.002)),I:o.I*(1+Chem.noise(.002))}}
    s.querySelector('#dU').textContent=fr(R.V,2)+' V';s.querySelector('#dI').textContent=fr(R.I,3)+' A';const k=S.E/1000;
    s.querySelector('#sun').innerHTML=`<circle cx="130" cy="60" r="${22+10*k}" style="fill:var(--ink);opacity:${.15+.6*k}"/>`+[0,1,2,3,4].map(i=>`<line x1="${100+i*18}" y1="${95+10*k}" x2="${80+i*30}" y2="150" style="stroke:var(--ink);stroke-width:1.5;opacity:${.2+.6*k};stroke-dasharray:6 6"/>`).join('')}},
meters:[{label:'Tension U',fn:()=>fr(R.V,2)+' V'},{label:'Intensité I',fn:()=>fr(R.I,3)+' A'},{label:'Puissance P = U × I',fn:()=>fr(R.V*R.I,2)+' W'},{label:'Puissance lumineuse reçue',fn:()=>fr(S.E*AREA,0)+' W'}],
graph:{get xl(){return 'U (V)'},get yl(){return S.gm==='IV'?'I (A)':'P (W)'},xs:'U',xu:'V',get ys(){return S.gm==='IV'?'I':'P'},get yu(){return S.gm==='IV'?'A':'W'},xr:()=>[0,24],yr:()=>S.gm==='IV'?[0,3.5]:[0,60],
  series:()=>{const p=C.api.notes().filter(n=>n[0]===String(S.E)).map(n=>[num(n[2]),S.gm==='IV'?num(n[3]):num(n[2])*num(n[3])]).filter(q=>isFinite(q[0])&&isFinite(q[1])).sort((a,b)=>a[0]-b[0]);
    const s=[{pts:p.length?p:[[0,NaN]],mode:'both',w:1.2}];if(C.api.tool('tTh'))s.push({pts:curve().map(q=>[q[0],S.gm==='IV'?q[1]:q[0]*q[1]]),light:true,cursor:false});s.push({pts:[[R.V,S.gm==='IV'?R.I:R.V*R.I]],mode:'dots',hollow:true,cursor:false});return s},
  tools:[{id:'tTh',label:'Caractéristique complète (contrôle)'}],info:()=>'Le cercle indique le point de fonctionnement actuel. Points tracés pour l’éclairement choisi.'},
note:{cols:['E (W/m²)','R (Ω)','U (V)','I (A)'],label:'Noter U et I',row:()=>[String(S.E),String(RV[S.Ri]).replace('.',','),fr(R.V,2),fr(R.I,3)]},
controls:[
 {legend:'Circuit',items:[{type:'slider',id:'sR',label:'Résistance de charge R',min:0,max:60,step:1,value:30,fmt:v=>String(RV[v]).replace('.',',')+' Ω',on:v=>{S.Ri=v;acc=1}},{type:'info',id:'iR',fn:()=>'Fais varier R de la plus petite à la plus grande valeur et note U et I à chaque fois.'}]},
 {legend:'Éclairement',items:[{type:'slider',id:'sE',label:'Éclairement E',min:200,max:1000,step:100,value:1000,fmt:v=>v+' W/m²',on:v=>{S.E=v;acc=1}},{type:'radio',id:'gm',value:'IV',opts:[['IV','Caractéristique I(U)'],['PV','Puissance P(U)']],on:v=>{S.gm=v;C.api.clearCur()}}]},
 {legend:'Formules',items:[{type:'html',html:'<p class="info">P<sub>électrique</sub> = U × I<br>P<sub>lumineuse</sub> = E × S</p><p class="info">Rendement : η = P<sub>max</sub> / (E × S)</p>'}]}],
idea:`<div class="card"><h3>La cellule photovoltaïque</h3><p>Chaque photon absorbé dans le semi-conducteur peut libérer un électron : la lumière est convertie directement en énergie électrique.</p><p class="small">Le photon doit avoir une énergie supérieure au « gap » du semi-conducteur (1,1 eV pour le silicium).</p></div>
<div class="card"><h3>La caractéristique</h3><p>Court-circuit (R ≈ 0) : intensité maximale I<sub>cc</sub>, tension nulle.</p><p>Circuit ouvert (R très grande) : tension maximale U<sub>co</sub>, intensité nulle.</p></div>
<div class="card"><h3>La puissance maximale</h3><p>Entre les deux, P = U I passe par un maximum : c’est le point de fonctionnement idéal, recherché par les onduleurs.</p><p class="f">η = P<sub>max</sub> / (E S)</p></div>`,
obs:['Pour les petites résistances, l’intensité est presque constante (le panneau se comporte comme une source de courant).','Pour les grandes résistances, la tension plafonne vers 21 V.','La puissance est maximale au « coude » de la caractéristique.','Diviser l’éclairement par deux divise presque par deux l’intensité de court-circuit, mais change peu la tension à vide.'],
defis:[
 {q:'À 1 000 W/m², quelle est la tension à vide U<sub>co</sub> du panneau ?',u:'V',a:21.0,tol:.02,h:'Prends la plus grande résistance : I est presque nulle.'},
 {q:'Quelle est l’intensité de court-circuit I<sub>cc</sub> ?',u:'A',a:3.0,tol:.02,h:'Prends la plus petite résistance.'},
 {q:'Quelle est la puissance électrique maximale fournie ?',u:'W',a:49.7,tol:.03,h:'Trace P(U) et cherche le sommet, en resserrant les mesures autour.'},
 {q:'Calcule le rendement du panneau à 1 000 W/m².',u:'%',a:16.6,tol:.04,h:'η = P<sub>max</sub> / (E × S) avec S = 0,30 m².'},
 {q:'Si l’éclairement est divisé par 2, l’intensité de court-circuit…',ch:['est divisée par 2','ne change pas','est multipliée par 2'],a:0,h:'Le nombre de photons reçus est divisé par 2.'}],
cr:{obj:'Ex. : tracer la caractéristique d’un panneau photovoltaïque et déterminer son rendement.',prot:'Montage (voltmètre, ampèremètre, résistance variable), éclairement, mesures.',exp:'Courbes I(U) et P(U), Ucc, Icc, Pmax, rendement.',conc:'Point de fonctionnement optimal, influence de l’éclairement.'}};
window.LABCFG=C;
}
