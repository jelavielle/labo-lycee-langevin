{
const Chem={};
/* pH d'un mélange acide HA (Ca, Va, pKa) + soude (Cb, Vb) + eau Vw — volumes en mL */
Chem.pH=function({Ca,Va,pKa,Cb,Vb,Vw=0}){const V=Va+Vb+Vw,ca=Ca*Va/V,cb=Cb*Vb/V,Ka=10**-pKa,Kw=1e-14;
  const f=h=>cb+h-Kw/h-ca*Ka/(Ka+h);let lo=-14,hi=1;for(let i=0;i<60;i++){const m=(lo+hi)/2;f(10**m)>0?hi=m:lo=m}return-(lo+hi)/2};
Chem.noise=(s)=>s*(Math.random()+Math.random()+Math.random()-1.5)*1.15;
Chem.mix=(c1,c2,f)=>c1.map((v,i)=>Math.round(v+(c2[i]-v)*f));
Chem.rgba=(c,a=1)=>`rgba(${c[0]},${c[1]},${c[2]},${a})`;
/* indicateurs colorés : [nom, pKi, couleur acide, couleur basique, zone] */
Chem.IND={
  hel:{n:'Hélianthine',pK:3.7,a:[214,40,40],b:[240,200,40],z:[3.1,4.4]},
  bbt:{n:'Bleu de bromothymol',pK:7.1,a:[230,205,40],b:[40,80,200],z:[6.0,7.6]},
  phe:{n:'Phénolphtaléine',pK:9.4,a:[255,255,255],b:[220,40,160],z:[8.2,10.0],clearAcid:true}};
Chem.indColor=function(k,pH){const I=Chem.IND[k],f=1/(1+10**(I.pK-pH));return{c:Chem.mix(I.a,I.b,f),a:I.clearAcid?0.12+0.6*f:0.7}};

/* scène de titrage : burette, bécher, agitateur, sonde + appareil */
Chem.titrScene=function(o){
  const probe=o.probe!==false;
  const svg=`
<rect x="40" y="380" width="170" height="10" rx="2" class="w" style="fill:var(--soft)"/>
<line x1="70" y1="380" x2="70" y2="20" class="w" style="stroke-width:5"/>
<line x1="70" y1="70" x2="230" y2="70" class="w" style="stroke-width:3"/>
<rect x="214" y="62" width="32" height="16" rx="3" class="w" style="fill:var(--bg)"/>
<rect x="222" y="20" width="16" height="250" rx="3" class="w" style="fill:var(--bg);stroke-width:2"/>
<rect id="bLiq" x="224" y="30" width="12" height="238" style="fill:var(--mut);opacity:.35"/>
<g id="bTicks" style="stroke:var(--ink);stroke-width:1"></g>
<path d="M226 270h8v10h-8z" class="w" style="fill:var(--bg);stroke-width:1.5"/><rect x="214" y="273" width="32" height="5" rx="2" class="dot"/>
<path d="M228 280l2 18l2-18" class="w" style="stroke-width:1.5"/>
<circle id="drop" cx="230" cy="300" r="3.5" style="fill:var(--mut);display:none"/>
<text x="254" y="34" class="mu">0 mL</text><text x="254" y="268" class="mu">25 mL</text>
<text x="160" y="36" class="sm" text-anchor="end">${o.burLabel||''}</text>
<rect x="150" y="372" width="160" height="22" rx="4" class="w" style="fill:var(--soft)"/><circle cx="292" cy="383" r="4" class="ct"/>
<path id="beakLiq" d="" />
<path d="M170 300v66q0 6 6 6h108q6 0 6-6v-66" class="w" style="stroke-width:2.5"/>
<line x1="165" y1="300" x2="295" y2="300" class="w" style="stroke-width:1.2;opacity:.4"/>
<rect id="stir" x="214" y="362" width="32" height="5" rx="2.5" class="dot"/>
<text x="230" y="414" text-anchor="middle" class="mu">${o.beakLabel||''}</text>
${probe?`<path d="M268 330V130" class="w" style="stroke-width:7;stroke-linecap:butt"/><path d="M268 130q0-40 60-50h40" class="w" style="stroke-width:2"/>
<rect x="368" y="50" width="150" height="90" rx="8" class="w" style="fill:var(--soft)"/>
<rect x="380" y="62" width="126" height="44" rx="4" class="w" style="fill:var(--bg);stroke-width:1.5"/>
<text id="mtr" x="500" y="94" text-anchor="end" style="fill:var(--ink);font:700 24px Arial,'Helvetica Neue',Helvetica,sans-serif;font-variant-numeric:tabular-nums">—</text>
<text x="443" y="128" text-anchor="middle" class="mu">${o.meterName||''}</text>`:''}
`;
  let els,phase=0,drops=[];
  return{viewBox:'0 0 540 430',ratio:'540/430',svg,alt:o.alt,
    init(s){els={liq:s.querySelector('#bLiq'),beak:s.querySelector('#beakLiq'),stir:s.querySelector('#stir'),drop:s.querySelector('#drop'),mtr:s.querySelector('#mtr')};
      const tk=s.querySelector('#bTicks');let h='';for(let v=0;v<=25;v++){const y=30+v*238/25;h+=`<line x1="222" y1="${y}" x2="${v%5?227:231}" y2="${y}"/>`}tk.innerHTML=h},
    update(dt){const S=o.state();const y=30+Math.min(25,S.Vb)/25*238;els.liq.setAttribute('y',y);els.liq.setAttribute('height',Math.max(0,268-y));
      const Vt=S.Vtot,lev=370-Math.min(66,10+Vt*0.55);
      els.beak.setAttribute('d',`M171 ${lev}V366q0 5 5 5h108q5 0 5-5V${lev}z`);const c=S.color||{c:[180,200,230],a:.35};els.beak.setAttribute('style',`fill:${Chem.rgba(c.c,c.a)}`);
      phase+=dt*9;const w=Math.abs(Math.cos(phase))*28+4;els.stir.setAttribute('x',230-w/2);els.stir.setAttribute('width',w);
      if(S.dropT>0){S.dropT-=dt;const k=1-S.dropT/0.35;els.drop.style.display='';els.drop.setAttribute('cy',300+k*(lev-300))}else els.drop.style.display='none';
      if(els.mtr)els.mtr.textContent=S.meter||'—'}};
};

/* pH d'une solution d'acide (type 'a') ou de base (type 'b') de concentration c, couple de pKa donné ; fort si pKa null */
Chem.pHsol=function(c,type,pKa){const Kw=1e-14,Ka=pKa==null?(type==='a'?1e4:1e-18):10**-pKa;
  const f=type==='a'?h=>h-Kw/h-c*Ka/(Ka+h):h=>h+c*h/(h+Ka)-Kw/h;let lo=-15,hi=1;for(let i=0;i<70;i++){const m=(lo+hi)/2;f(10**m)>0?hi=m:lo=m}return-(lo+hi)/2};
Chem.F=96500;
/* appareil à afficheur : x,y,w,h, id du texte, légende */
Chem.meter=(x,y,w,h,id,name)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8" class="w" style="fill:var(--soft)"/><rect x="${x+10}" y="${y+10}" width="${w-20}" height="${h-38}" rx="4" class="w" style="fill:var(--bg);stroke-width:1.5"/><text id="${id}" x="${x+w-16}" y="${y+10+(h-38)/2+9}" text-anchor="end" style="fill:var(--ink);font:700 24px Arial,'Helvetica Neue',Helvetica,sans-serif;font-variant-numeric:tabular-nums">—</text><text x="${x+w/2}" y="${y+h-10}" text-anchor="middle" class="mu">${name}</text>`;
Chem.beaker=(x,y,w,h,id)=>`<path id="${id}" d="M${x+2} ${y+h*0.35}V${y+h-4}q0 3 3 3h${w-10}q3 0 3-3V${y+h*0.35}z" style="fill:var(--mut);opacity:.2"/><path d="M${x} ${y}v${h-6}q0 6 6 6h${w-12}q6 0 6-6v-${h-6}" class="w" style="stroke-width:2.5"/>`;
window.Chem=Chem;
}
{
const {fr,sig}=Lab;
Chem.cinLab=function(MODE){
  const S={T:20,I:0.1,cat:false,run:null,t:0,speed:1,runs:[],gm:MODE==='suivi'?'A':'C'};
  const C0=2.0,el=0.5,k=()=>Math.log(2)/60*Math.exp(-56000/8.314*(1/(S.T+273.15)-1/293.15))*(S.I/0.1)*(S.cat?4:1);
  const conc=(r,t)=>C0*(1-Math.exp(-r.k*t));
  let A=0,acc=0;
  function start(){const r={k:k(),pts:[],label:(MODE==='facteurs'?S.T+' °C, '+fr(S.I,2)+' mol/L'+(S.cat?', cat.':''):''),next:0};S.run=r;S.t=0;if(MODE==='facteurs'){S.runs.push(r);if(S.runs.length>5)S.runs.shift()}else S.runs=[r];C.api.clearCur()}
  const yv=(c)=>S.gm==='A'?el*c:S.gm==='C'?c:Math.log((C0-c)*1e-3);
  const tan=()=>{const cu=C.api.cur();if(!cu||!S.run||MODE!=='suivi'||S.gm==='L')return null;const t=cu.x,c=conc(S.run,t),v=S.run.k*(C0-c);return{t,c,v}};
  const C={id:'cinetique-'+MODE,kicker:'Terminale spécialité · Évolution temporelle d’une transformation chimique',
  title:MODE==='suivi'?'Labo : suivi cinétique d’une transformation':'Labo : les facteurs cinétiques',
  lead:MODE==='suivi'?'Les ions iodure sont oxydés par l’eau oxygénée : le diiode formé colore la solution. Suis son apparition au spectrophotomètre, détermine le temps de demi-réaction et teste une loi de vitesse d’ordre 1.':'Même réaction, mais c’est toi qui règles la température, la concentration en ions iodure et la présence d’un catalyseur. Compare les courbes.',
  legend:'Réaction : H₂O₂ + 2 I⁻ + 2 H⁺ → I₂ + 2 H₂O. L’eau oxygénée (2,0 mmol/L dans le mélange) est le réactif limitant. Mesures à λ = 470 nm, couleur du diiode conservée.',
  scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Spectrophotomètre mesurant l’absorbance d’une cuve dont la couleur brune s’intensifie, et chronomètre',svg:`
  ${Chem.meter(40,30,220,96,'dA','spectrophotomètre (A à 470 nm)')}${Chem.meter(290,30,210,96,'dT','chronomètre')}
  <rect x="120" y="170" width="300" height="120" rx="12" class="w" style="fill:var(--soft)"/><line x1="110" y1="230" x2="430" y2="230" style="stroke:var(--mut);stroke-width:3;stroke-dasharray:6 4"/>
  <rect x="250" y="190" width="40" height="80" class="w" style="fill:var(--bg);stroke-width:2"/><rect id="cv" x="252" y="205" width="36" height="63" style="fill:rgba(150,90,20,0)"/>
  <text x="270" y="310" text-anchor="middle" class="mu">cuve dans le spectrophotomètre</text>
  <text id="dTh" x="270" y="350" text-anchor="middle" class="sm"></text><text id="dSt" x="270" y="378" text-anchor="middle" class="mu"></text>`,
    init(s){this.s=s},update(dt){const s=this.s,r=S.run;if(r){S.t+=dt*S.speed;while(r.next<=S.t&&r.next<=600){r.pts.push([r.next,conc(r,r.next)*(1+Chem.noise(.003))]);r.next+=MODE==='suivi'?10:5}}
      const c=r?conc(r,S.t):0;acc+=dt;if(acc>.25){acc=0;A=el*c+Chem.noise(.002)}
      s.querySelector('#dA').textContent=fr(Math.max(0,A),3);s.querySelector('#dT').textContent=r?fr(Math.min(S.t,9999),0)+' s':'—';
      s.querySelector('#cv').setAttribute('style','fill:rgba(150,90,20,'+Math.min(.85,c/C0*.8)+')');
      s.querySelector('#dTh').textContent='θ = '+S.T+' °C · [I⁻] = '+fr(S.I,2)+' mol/L'+(S.cat?' · catalyseur Fe³⁺':'');s.querySelector('#dSt').textContent=r?(S.t>600?'Enregistrement terminé (10 min)':'Enregistrement en cours…'):'Clique sur « Mélanger et lancer »'}},
  meters:[{label:'Temps t',fn:()=>S.run?fr(S.t,0)+' s':'—'},{label:'Absorbance A',fn:()=>fr(Math.max(0,A),3)},{label:'[I₂] formé',fn:()=>fr(Math.max(0,A)/el,2)+' mmol/L'},{label:'Vitesse de simulation',fn:()=>'×'+S.speed}],
  graph:{xl:'t (s)',get yl(){return S.gm==='A'?'A':S.gm==='C'?'[I₂] (mmol/L)':'ln([H₂O₂]/c°)'},xs:'t',xu:'s',get ys(){return S.gm==='A'?'A':S.gm==='C'?'[I₂]':'ln[H₂O₂]'},get yu(){return S.gm==='C'?'mmol/L':''},
    xr:()=>[0,MODE==='suivi'?600:300],yr:()=>S.gm==='A'?[0,1.2]:S.gm==='C'?[0,2.4]:null,
    series:()=>{const out=S.runs.map((r,i)=>({pts:(r.pts.length?r.pts:[[0,NaN]]).filter(p=>S.gm!=='L'||p[1]<C0*.995).map(p=>[p[0],yv(p[1])]),mode:MODE==='suivi'?'dots':'line',label:r.label,light:MODE==='facteurs'&&i<S.runs.length-1,cursor:i===S.runs.length-1}));
      const tg=tan();if(C.api.tool('tTan')&&tg){const f=S.gm==='A'?el:1,t1=tg.t-60,t2=tg.t+60;out.push({pts:[[t1,f*(tg.c+tg.v*(t1-tg.t))],[t2,f*(tg.c+tg.v*(t2-tg.t))]],light:true,cursor:false})}
      if(C.api.tool('tHalf')&&S.gm!=='L'){const f=S.gm==='A'?el:1;out.push({pts:[[0,f*C0/2],[600,f*C0/2]],dash:true,light:true,cursor:false,label:'x_max / 2'},{pts:[[0,f*C0],[600,f*C0]],dash:true,light:true,cursor:false})}
      if(!out.length)out.push({pts:[[0,NaN]]});return out},
    tools:MODE==='suivi'?[{id:'tTan',label:'Tangente au curseur'},{id:'tHalf',label:'Niveaux final et moitié'}]:[{id:'tHalf',label:'Niveaux final et moitié'}],
    info:()=>{const tg=tan();if(C.api.tool('tTan')&&tg)return'Vitesse volumique d’apparition de I₂ à t = '+fr(tg.t,0)+' s : v = '+sig(tg.v,3)+' mmol·L⁻¹·s⁻¹';if(S.gm==='L'&&S.run&&S.run.pts.length>3){const p=S.run.pts.filter(p=>p[1]<C0*.95).map(p=>[p[0],Math.log((C0-p[1])*1e-3)]),f=C.api.fit(p);return f?'Modèle affine : pente = '+sig(f.a,3)+' s⁻¹ ; R² = '+fr(f.r2,4):''}return MODE==='facteurs'?'Les 5 dernières expériences sont superposées ; la plus récente est en trait plein.':''}},
  note:{cols:['Conditions','t (s)','[I₂] (mmol/L)'],label:'Noter le point du curseur',row:()=>{const cu=C.api.cur();if(!cu||!S.run)return'Place d’abord le curseur sur une courbe.';return[S.T+' °C, '+fr(S.I,2)+' mol/L'+(S.cat?', cat.':''),fr(cu.x,0),fr(conc(S.run,cu.x),2)]}},
  controls:[
   {legend:'Expérience',items:[{id:'bGo',label:'Mélanger et lancer (t = 0)',on:start},{type:'slider',id:'sSp',label:'Vitesse de simulation',min:0,max:3,step:1,value:0,fmt:v=>'×'+[1,2,5,10][v],on:v=>{S.speed=[1,2,5,10][v]}},{type:'info',id:'iE',fn:()=>MODE==='facteurs'?'Modifie un seul facteur à la fois, puis relance.':'Mesure automatique toutes les 10 s.'}]},
   MODE==='suivi'?{legend:'Graphique',items:[{type:'radio',id:'gm',value:'A',opts:[['A','Absorbance A(t)'],['C','Concentration [I₂](t)'],['L','ln([H₂O₂]/c°) en fonction de t']],on:v=>{S.gm=v;C.api.clearCur()}},{type:'html',html:'<p class="info">[I₂] = A / (ε·ℓ) avec ε·ℓ = 0,50 L·mmol⁻¹<br>[H₂O₂] = 2,0 mmol/L − [I₂]</p>'}]}
   :{legend:'Facteurs cinétiques',items:[{type:'slider',id:'sT',label:'Température θ',min:10,max:50,step:10,value:20,fmt:v=>v+' °C',on:v=>{S.T=v}},{type:'slider',id:'sI',label:'[I⁻] dans le mélange',min:0,max:2,step:1,value:1,fmt:v=>fr([.05,.1,.2][v],2)+' mol/L',on:v=>{S.I=[.05,.1,.2][v]}},{type:'check',id:'cCat',label:'Ajouter quelques gouttes de Fe³⁺ (catalyseur)',on:b=>{S.cat=b}},{id:'bClr',label:'Effacer les courbes',ghost:true,on:()=>{S.runs=[];S.run=null}}]},
   {legend:'Données',items:[{type:'html',html:'<p class="info">Temps de demi-réaction t<sub>1/2</sub> : durée au bout de laquelle l’avancement atteint la moitié de sa valeur finale.</p><p class="info">Loi d’ordre 1 : v = k [H₂O₂], et alors ln[H₂O₂] = ln[H₂O₂]₀ − k t, t<sub>1/2</sub> = ln 2 / k.</p>'}]}],
  idea:`<div class="card"><h3>Suivre une transformation</h3><p>Le diiode est la seule espèce colorée : l’absorbance est proportionnelle à sa concentration (Beer-Lambert), donc à l’avancement.</p><p class="f">[I₂](t) = A(t) / (ε ℓ)</p></div>
  <div class="card"><h3>Vitesse et t<sub>1/2</sub></h3><p class="f">v = d[I₂]/dt</p><p>C’est la pente de la tangente. Elle diminue au cours du temps car le réactif s’épuise.</p><p>t<sub>1/2</sub> : l’avancement atteint la moitié de sa valeur finale.</p></div>
  <div class="card"><h3>Facteurs cinétiques</h3><p>Une transformation est plus rapide si la température augmente, si la concentration des réactifs augmente, ou en présence d’un catalyseur.</p><p class="small">Le catalyseur accélère sans changer l’état final.</p></div>`,
  obs:MODE==='suivi'?['La pente de la courbe est maximale au début : la vitesse diminue ensuite.','La courbe tend vers une valeur limite : l’eau oxygénée est entièrement consommée.','En traçant ln[H₂O₂] en fonction de t, les points sont alignés : la loi est d’ordre 1.','t<sub>1/2</sub> ne dépend pas de la concentration initiale pour une loi d’ordre 1.']:['À 40 °C, la réaction est environ 4 fois plus rapide qu’à 20 °C.','Doubler [I⁻] divise t<sub>1/2</sub> par 2.','Le catalyseur accélère fortement, mais la valeur finale de [I₂] ne change pas.','Refroidir et diluer brusquement un prélèvement bloque presque la réaction : c’est la trempe.'],
  defis:MODE==='suivi'?[
   {q:'Quelle est l’absorbance finale A<sub>∞</sub> ?',u:'',a:1.0,tol:.03,h:'Laisse la réaction se terminer (vitesse ×10), puis lis le palier.'},
   {q:'Détermine le temps de demi-réaction t<sub>1/2</sub>.',u:'s',a:60,tol:.08,h:'Active « Niveaux final et moitié » et lis l’abscisse du point où la courbe atteint la moitié du palier.'},
   {q:'Détermine la vitesse volumique initiale d’apparition du diiode.',u:'mmol·L⁻¹·s⁻¹',a:.0231,tol:.1,h:'Passe en concentration, place le curseur à t = 0 et active la tangente.'},
   {q:'Comment évolue la vitesse au cours du temps ?',ch:['Elle reste constante','Elle diminue, car la concentration du réactif diminue','Elle augmente'],a:1,h:'Compare la pente de la tangente au début et à t = 120 s.'},
   {q:'Trace ln([H₂O₂]/c°) en fonction de t. Les points sont alignés : la loi est d’ordre 1. Donne la constante de vitesse k.',u:'s⁻¹',a:.01155,tol:.06,h:'La pente de la droite vaut −k. Tu peux aussi utiliser k = ln 2 / t<sub>1/2</sub>.'}]
  :[
   {q:'Mesure t<sub>1/2</sub> à 20 °C, avec [I⁻] = 0,10 mol/L et sans catalyseur.',u:'s',a:60,tol:.08,h:'Lance, active « Niveaux final et moitié », place le curseur.'},
   {q:'Mesure t<sub>1/2</sub> à 40 °C, toutes choses égales par ailleurs.',u:'s',a:13.8,tol:.12,h:'Ne change que la température, puis relance.'},
   {q:'À 20 °C, double [I⁻] (0,20 mol/L). Que vaut t<sub>1/2</sub> ?',u:'s',a:30,tol:.1,h:'Ne change que la concentration.'},
   {q:'À 20 °C avec [I⁻] = 0,10 mol/L, ajoute le catalyseur. Que vaut t<sub>1/2</sub> ?',u:'s',a:15,tol:.12,h:'Coche le catalyseur puis relance.'},
   {q:'Le catalyseur modifie…',ch:['la quantité finale de diiode','seulement la vitesse de la transformation','le réactif limitant'],a:1,h:'Compare les paliers des courbes avec et sans catalyseur.'}],
  cr:MODE==='suivi'?{obj:'Ex. : suivre la formation du diiode et déterminer t1/2 et l’ordre de la réaction.',prot:'Préparation du mélange, déclenchement du chronomètre, réglage du spectrophotomètre (λ, blanc), fréquence des mesures.',exp:'Courbes A(t) et [I2](t), t1/2, vitesse initiale par la tangente, test de l’ordre 1 avec ln[H2O2].',conc:'Ordre de la réaction, valeur de k, cohérence avec t1/2.'}
   :{obj:'Ex. : étudier l’influence de la température, de la concentration et d’un catalyseur.',prot:'Facteur modifié à chaque expérience, autres paramètres gardés constants.',exp:'Tableau des t1/2 selon les conditions, comparaison des courbes.',conc:'Influence de chaque facteur ; applications (conservation au froid, catalyseurs industriels, trempe).'}};
  return C};
}
