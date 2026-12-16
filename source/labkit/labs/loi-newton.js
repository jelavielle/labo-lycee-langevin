{
const {fr,sig,linfit}=Lab;
const S={T0:80,Te:20,lid:false,fan:false,t:0,run:false,pts:[],gm:'T',speed:60};
const tau=()=>900*(S.lid?1.6:1)*(S.fan?.5:1);
const T=t=>S.Te+(S.T0-S.Te)*Math.exp(-t/tau());
function reset(){S.t=0;S.run=false;S.pts=[[0,S.T0]];C.api&&C.api.clearCur()}
let Tr=80,acc=1;
const C={id:'loi-newton',kicker:'Terminale spécialité · L’énergie : conversions et transferts · Transferts thermiques',
title:'Labo : refroidissement d’un café, loi de Newton',
lead:'Une tasse de 200 g d’eau chaude refroidit dans la pièce. La loi phénoménologique de Newton prévoit une décroissance exponentielle de l’écart de température. Vérifie-la et mesure le temps caractéristique.',
legend:'Tasse contenant 200 g d’eau (c = 4 180 J·kg⁻¹·K⁻¹). Surface d’échange avec l’air S = 0,020 m². Le thermomètre plonge dans l’eau ; un enregistrement est fait toutes les 30 s.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Tasse d’eau chaude avec thermomètre, couvercle et ventilateur optionnels',svg:`<path d="M120 180v150q0 30 30 30h120q30 0 30-30v-150" class="w" style="stroke-width:3"/><path d="M300 210q50 0 50 40t-50 40" class="w" style="stroke-width:3"/><rect id="wat" x="123" y="200" width="174" height="157" rx="20" style="fill:var(--mut);opacity:.25"/>
<rect id="lid" x="110" y="168" width="200" height="12" rx="4" style="fill:var(--ink)"/><g id="st" style="fill:none;stroke:var(--mut);stroke-width:2"></g><line x1="240" y1="60" x2="240" y2="330" class="w" style="stroke-width:6"/><circle cx="240" cy="335" r="7" class="dot"/>
<g id="fan"><circle cx="440" cy="270" r="50" class="w" style="stroke-width:2"/><g id="bl"><path d="M440 270l0-42q22 10 0 42zM440 270l36 21q-20 14-36-21zM440 270l-36 21q-2-24 36-21z" style="fill:var(--ink);opacity:.6"/></g><line x1="440" y1="320" x2="440" y2="380" class="w"/></g>
${Chem.meter(330,30,190,92,'dT','thermomètre')}`,
  init(s){this.s=s;this.r=0},update(dt){const s=this.s;if(S.run){S.t+=dt*S.speed;while(S.pts[S.pts.length-1][0]+30<=S.t)S.pts.push([S.pts[S.pts.length-1][0]+30,T(S.pts[S.pts.length-1][0]+30)+Chem.noise(.05)]);if(S.t>3600)S.run=false}
    acc+=dt;if(acc>.3){acc=0;Tr=T(S.t)+Chem.noise(.05)}s.querySelector('#dT').textContent=fr(Tr,1)+' °C';s.querySelector('#lid').style.display=S.lid?'':'none';s.querySelector('#fan').style.display=S.fan?'':'none';
    this.r+=dt*(S.fan?600:0);s.querySelector('#bl').setAttribute('transform',`rotate(${this.r%360} 440 270)`);
    const k=(T(S.t)-S.Te)/60;s.querySelector('#st').innerHTML=S.lid?'':[150,190,230].map((x,i)=>`<path d="M${x} 160q-10-20 0-40t0-40" style="opacity:${Math.max(0,k*.9)}" transform="translate(0,${(performance.now()/40+i*20)%20-10})"/>`).join('')}},
meters:[{label:'Température θ',fn:()=>fr(Tr,1)+' °C'},{label:'Temps écoulé',fn:()=>fr(S.t/60,1)+' min'},{label:'Écart θ − θ<sub>air</sub>',fn:()=>fr(T(S.t)-S.Te,1)+' °C'},{label:'Température de l’air',fn:()=>fr(S.Te,0)+' °C'}],
graph:{xl:'t (min)',get yl(){return S.gm==='T'?'θ (°C)':'ln[(θ − θ_air)/(θ₀ − θ_air)]'},xs:'t',xu:'min',get ys(){return S.gm==='T'?'θ':'ln'},get yu(){return S.gm==='T'?'°C':''},xr:()=>[0,60],
  series:()=>{const p=S.pts.map(q=>[q[0]/60,S.gm==='T'?q[1]:Math.log(Math.max(1e-3,(q[1]-S.Te)/(S.T0-S.Te)))]);const s=[{pts:p,mode:'both',w:1.2}];if(S.gm==='T')s.push({pts:[[0,S.Te],[60,S.Te]],dash:true,light:true,cursor:false,label:'θ air'});
    if(C.api.tool('tFit')&&S.gm==='L'&&p.length>3){const f=linfit(p),x=p[p.length-1][0];s.push({pts:[[0,f.b],[x,f.a*x+f.b]],light:true,cursor:false})}return s},
  tools:[{id:'tFit',label:'Modéliser par une droite (mode ln)'}],info:()=>{if(!C.api.tool('tFit')||S.gm!=='L'||S.pts.length<4)return'';const f=linfit(S.pts.map(q=>[q[0]/60,Math.log((q[1]-S.Te)/(S.T0-S.Te))]));return'pente = '+sig(f.a,3)+' min⁻¹   →   τ = '+fr(-1/f.a,1)+' min'}},
note:{cols:['Conditions','τ mesuré (min)'],label:'Noter τ (pente du mode ln)',row:()=>{if(S.pts.length<5)return'Enregistre d’abord quelques minutes.';const f=linfit(S.pts.map(q=>[q[0]/60,Math.log((q[1]-S.Te)/(S.T0-S.Te))]));return[(S.lid?'couvercle':'sans couvercle')+(S.fan?', ventilateur':''),fr(-1/f.a,1)]}},
controls:[
 {legend:'Conditions',items:[{type:'slider',id:'sT0',label:'Température initiale θ₀',min:50,max:90,step:5,value:80,fmt:v=>v+' °C',on:v=>{S.T0=v;reset()}},{type:'slider',id:'sTe',label:'Température de l’air',min:5,max:30,step:1,value:20,fmt:v=>v+' °C',on:v=>{S.Te=v;reset()}},{type:'check',id:'cL',label:'Couvercle',on:b=>{S.lid=b;reset()}},{type:'check',id:'cF',label:'Ventilateur (convection forcée)',on:b=>{S.fan=b;reset()}}]},
 {legend:'Enregistrement',items:[{id:'bGo',label:'Démarrer / pause',on:()=>{S.run=!S.run},pressed:()=>S.run},{id:'bRe',label:'Nouvelle tasse chaude',ghost:true,on:reset},{type:'slider',id:'sSp',label:'Accélération',min:0,max:2,step:1,value:1,fmt:v=>'1 s = '+['10 s','1 min','3 min'][v],on:v=>{S.speed=[10,60,180][v]}},{type:'radio',id:'gm',value:'T',opts:[['T','θ(t)'],['L','ln[(θ − θ_air)/(θ₀ − θ_air)] en fonction de t']],on:v=>{S.gm=v;C.api.clearCur()}}]},
 {legend:'Modèle',items:[{type:'html',html:'<p class="info">Loi de Newton : flux thermique Φ = h S (θ − θ<sub>air</sub>)</p><p class="info">Bilan : m c dθ/dt = −h S (θ − θ<sub>air</sub>)<br>θ(t) = θ<sub>air</sub> + (θ₀ − θ<sub>air</sub>) e<sup>−t/τ</sup>, τ = m c / (h S)</p><p class="info">c(eau) = 4 180 J·kg⁻¹·K⁻¹</p>'}]}],
idea:`<div class="card"><h3>La loi phénoménologique de Newton</h3><p>Le flux thermique cédé par un corps à l’air est proportionnel à l’écart de température :</p><p class="f">Φ = h S (θ − θ<sub>air</sub>)</p><p class="small">h : coefficient d’échange conducto-convectif (W·m⁻²·K⁻¹).</p></div>
<div class="card"><h3>L’équation différentielle</h3><p>Le premier principe appliqué à l’eau donne :</p><p class="f">dθ/dt = −(θ − θ<sub>air</sub>) / τ</p><p>Même forme que la décharge d’un condensateur !</p></div>
<div class="card"><h3>La solution</h3><p class="f">θ(t) = θ<sub>air</sub> + (θ₀ − θ<sub>air</sub>) e<sup>−t/τ</sup></p><p>Au bout de τ, l’écart a été divisé par e ; au bout de 5τ, l’équilibre est pratiquement atteint.</p></div>`,
obs:['Le café refroidit vite au début, puis de plus en plus lentement.','La courbe tend vers la température de l’air.','Le couvercle ralentit le refroidissement ; le ventilateur l’accélère.','En mode ln, les points sont alignés : la loi de Newton est vérifiée.'],
defis:[
 {q:'Sans couvercle ni ventilateur, mesure le temps caractéristique τ.',u:'min',a:15,tol:.05,h:'Passe en mode ln et modélise par une droite : τ = −1/pente.'},
 {q:'Avec θ₀ = 80 °C et θ<sub>air</sub> = 20 °C, quelle est la température au bout de 30 min ?',u:'°C',a:28.1,tol:.02,h:'30 min = 2τ : l’écart est divisé par e² ≈ 7,4.'},
 {q:'Calcule le coefficient d’échange h.',u:'W·m⁻²·K⁻¹',a:46.4,tol:.06,h:'h = m c / (S τ) avec τ en secondes.'},
 {q:'Le ventilateur…',ch:['augmente τ','diminue τ : il augmente les échanges par convection','ne change rien'],a:1,h:'Mesure τ avec et sans ventilateur.'},
 {q:'Au bout de combien de temps le café passe-t-il de 80 °C à 50 °C (air à 20 °C) ?',u:'min',a:10.4,tol:.04,h:'L’écart passe de 60 à 30 °C : il est divisé par 2, donc t = τ ln 2.'}],
init(){reset()},
cr:{obj:'Ex. : vérifier la loi phénoménologique de Newton lors du refroidissement d’un liquide.',prot:'Conditions de l’expérience, fréquence des mesures, durée.',exp:'Courbe θ(t), linéarisation, valeur de τ puis de h, effet du couvercle et du ventilateur.',conc:'La loi est-elle vérifiée ? Applications (isolation, conservation des aliments).'}};
window.LABCFG=C;
}
