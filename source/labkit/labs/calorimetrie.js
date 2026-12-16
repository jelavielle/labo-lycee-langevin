{
const {fr,sig}=Lab;
const CE=4180,MU=25/1000*CE;/* capacité thermique du calorimètre : 104,5 J/K (valeur en eau 25 g) */
const MET={cu:['Cuivre',385],al:['Aluminium',897],fe:['Fer',449],x:['Métal inconnu',235]};
const S={mode:'mel',m1:.2,T1:20,m2:.2,T2:60,met:'cu',mm:.1,Tm:100,T:20,Teq:20,t:0,run:false,pts:[]};
function Teq(){if(S.mode==='mel')return (S.m1*CE*S.T1+MU*S.T1+S.m2*CE*S.T2)/(S.m1*CE+MU+S.m2*CE);const c=MET[S.met][1];return ((S.m1*CE+MU)*S.T1+S.mm*c*S.Tm)/(S.m1*CE+MU+S.mm*c)}
function reset(){S.T=S.T1;S.t=0;S.run=false;S.pts=[[0,S.T1]];C.api&&C.api.clearCur()}
function go(){reset();S.run=true;S.Teq=Teq()}
let Tr=20,acc=1;
const C={id:'calorimetrie',kicker:'Terminale spécialité · L’énergie : conversions et transferts · Premier principe',
title:'Labo : calorimétrie, méthode des mélanges',
lead:'Dans un calorimètre, les transferts thermiques ont lieu entre les corps introduits, sans échange avec l’extérieur. Détermine d’abord la capacité thermique du calorimètre, puis la capacité thermique massique d’un métal.',
legend:'Le calorimètre contient d’abord l’eau froide (m₁, θ₁). On y verse l’eau chaude ou on y plonge le bloc de métal chauffé dans l’eau bouillante. Agitation continue ; pertes négligées. c(eau) = 4 180 J·kg⁻¹·K⁻¹.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Calorimètre avec thermomètre et agitateur, bloc de métal ou eau chaude ajoutée',svg:`<path d="M120 120v230q0 20 20 20h160q20 0 20-20v-230" class="w" style="stroke-width:5"/><path d="M140 130v210q0 10 10 10h140q10 0 10-10v-210" class="w" style="stroke-width:1.5"/>
<rect id="wat" x="142" y="220" width="156" height="128" style="fill:var(--mut);opacity:.25"/><rect id="blk" x="190" y="290" width="40" height="40" rx="3" style="fill:var(--ink);opacity:.8;display:none"/>
<rect x="100" y="100" width="240" height="22" rx="6" class="w" style="fill:var(--soft)"/><line x1="270" y1="60" x2="270" y2="330" class="w" style="stroke-width:6"/><circle cx="270" cy="335" r="7" class="dot"/><line x1="190" y1="70" x2="190" y2="320" class="w" style="stroke-width:2"/><path id="ag" d="M175 320h30" class="w" style="stroke-width:3"/>
${Chem.meter(360,40,160,92,'dT','thermomètre')}<text x="270" y="52" text-anchor="middle" class="mu">thermomètre</text><text x="190" y="62" text-anchor="middle" class="mu">agitateur</text>`,
  init(s){this.s=s},update(dt){const s=this.s;if(S.run){S.t+=dt*2;S.T=S.Teq+(S.T1-S.Teq)*Math.exp(-S.t/12);if(S.t-S.pts[S.pts.length-1][0]>=2)S.pts.push([+S.t.toFixed(0),S.T]);if(S.t>120)S.run=false}
    acc+=dt;if(acc>.3){acc=0;Tr=S.T+Chem.noise(.05)}s.querySelector('#dT').textContent=fr(Tr,1)+' °C';s.querySelector('#ag').setAttribute('transform',`translate(0,${S.run?Math.sin(performance.now()/120)*12:0})`);
    const mw=S.m1+(S.mode==='mel'&&S.t>0?S.m2:0);s.querySelector('#wat').setAttribute('y',348-mw*300);s.querySelector('#wat').setAttribute('height',mw*300);s.querySelector('#blk').style.display=S.mode==='met'&&S.t>0?'':'none'}},
meters:[{label:'Température θ',fn:()=>fr(Tr,1)+' °C'},{label:'Temps',fn:()=>fr(S.t,0)+' s'},{label:'Eau froide',fn:()=>fr(S.m1*1000,0)+' g à '+fr(S.T1,1)+' °C'},{label:S.mode==='mel'?'Ajout':'Ajout',fn:()=>S.mode==='mel'?'eau : '+fr(S.m2*1000,0)+' g à '+fr(S.T2,1)+' °C':MET[S.met][0]+' : '+fr(S.mm*1000,0)+' g à '+fr(S.Tm,0)+' °C'}],
graph:{xl:'t (s)',yl:'θ (°C)',xs:'t',xu:'s',ys:'θ',yu:'°C',xr:()=>[0,120],series:()=>[{pts:S.pts,mode:'both',w:1.2}],tools:[],info:()=>!S.run&&S.t>0?'Équilibre thermique atteint : θ_f = '+fr(S.Teq,1)+' °C (lecture du thermomètre).':''},
note:{cols:['Expérience','m₁ (g)','θ₁ (°C)','ajout','θ_f (°C)'],label:'Noter la température finale',row:()=>S.t<60?'Attends l’équilibre thermique.':[S.mode==='mel'?'mélange d’eaux':MET[S.met][0],fr(S.m1*1000,0),fr(S.T1,1),S.mode==='mel'?fr(S.m2*1000,0)+' g à '+fr(S.T2,1)+' °C':fr(S.mm*1000,0)+' g à '+fr(S.Tm,0)+' °C',fr(Tr,1)]},
controls:[
 {legend:'Expérience',items:[{type:'radio',id:'mode',value:'mel',opts:[['mel','1. Mélange d’eau chaude et d’eau froide'],['met','2. Bloc de métal chauffé dans l’eau froide']],on:v=>{S.mode=v;reset()}},{id:'bGo',label:'Verser / plonger et agiter',on:go},{id:'bRe',label:'Vider et recommencer',ghost:true,on:reset}]},
 {legend:'Quantités',items:[{type:'slider',id:'s1',label:'Eau froide m₁',min:100,max:300,step:10,value:200,fmt:v=>v+' g',on:v=>{S.m1=v/1000;reset()}},{type:'slider',id:'s2',label:'Eau chaude m₂ (exp. 1)',min:100,max:300,step:10,value:200,fmt:v=>v+' g',on:v=>{S.m2=v/1000;reset()}},{type:'slider',id:'sT2',label:'Température de l’eau chaude θ₂',min:40,max:80,step:1,value:60,fmt:v=>v+' °C',on:v=>{S.T2=v;reset()}},{type:'slider',id:'sm',label:'Masse du bloc (exp. 2)',min:50,max:300,step:10,value:100,fmt:v=>v+' g',on:v=>{S.mm=v/1000;reset()}}]},
 {legend:'Métal et données',items:[{type:'radio',id:'met',value:'cu',opts:Object.entries(MET).map(([k,v])=>[k,v[0]]),on:v=>{S.met=v;reset()}},{type:'html',html:'<p class="info">θ₁ = 20,0 °C · bloc sorti de l’eau bouillante : 100 °C<br>c(eau) = 4 180 J·kg⁻¹·K⁻¹</p><p class="info">Q = m c Δθ ; dans un calorimètre : Σ Q = 0</p>'}]}],
idea:`<div class="card"><h3>Le transfert thermique</h3><p>Pour un corps de masse m qui passe de θ<sub>i</sub> à θ<sub>f</sub> sans changer d’état :</p><p class="f">Q = m c (θ<sub>f</sub> − θ<sub>i</sub>)</p><p class="small">c : capacité thermique massique en J·kg⁻¹·K⁻¹.</p></div>
<div class="card"><h3>Le calorimètre</h3><p>C’est une enceinte isolée : pas d’échange avec l’extérieur. Les transferts entre les corps se compensent :</p><p class="f">Σ Q<sub>i</sub> = 0</p><p class="small">Le calorimètre lui-même absorbe de l’énergie : sa capacité thermique C<sub>cal</sub> doit être connue.</p></div>
<div class="card"><h3>La méthode</h3><p>1. Eau chaude + eau froide → on en déduit C<sub>cal</sub>.</p><p>2. Métal chaud + eau froide → connaissant C<sub>cal</sub>, on en déduit c<sub>métal</sub>.</p></div>`,
obs:['Si le calorimètre ne captait aucune énergie, mélanger 200 g à 20 °C et 200 g à 60 °C donnerait 40 °C : on trouve un peu moins (38,8 °C).','La température évolue vite au début puis se stabilise.','Plus le bloc est lourd, plus l’eau se réchauffe.','À masse égale, l’aluminium réchauffe davantage l’eau que le cuivre : sa capacité thermique massique est plus grande.'],
defis:[
 {q:'Expérience 1 avec 200 g d’eau à 20 °C et 200 g à 60 °C : quelle est la température finale ?',u:'°C',a:38.8,tol:.01,h:'Attends l’équilibre et lis le thermomètre.'},
 {q:'Déduis-en la capacité thermique du calorimètre C<sub>cal</sub>.',u:'J/K',a:104.5,tol:.15,h:'m₂ c (θ_f − θ₂) + (m₁ c + C<sub>cal</sub>)(θ_f − θ₁) = 0.'},
 {q:'Expérience 2 avec 100 g de cuivre à 100 °C dans 200 g d’eau : quelle température finale ?',u:'°C',a:23.1,tol:.01,h:'Choisis le cuivre et l’expérience 2.'},
 {q:'Avec le métal inconnu (100 g, 100 °C, 200 g d’eau), détermine sa capacité thermique massique.',u:'J·kg⁻¹·K⁻¹',a:235,tol:.12,h:'m<sub>métal</sub> c (θ_f − 100) + (m₁ c<sub>eau</sub> + C<sub>cal</sub>)(θ_f − 20) = 0. C’est peut-être de l’argent !'},
 {q:'Le calorimètre est-il un système qui échange de l’énergie avec l’extérieur ?',ch:['Oui, par transfert thermique','Non : c’est un système isolé, la somme des transferts internes est nulle'],a:1,h:'C’est tout le principe de la méthode des mélanges.'}],
init(){reset()},
cr:{obj:'Ex. : déterminer la capacité thermique d’un calorimètre puis d’un métal.',prot:'Masses, températures initiales, ordre des opérations, agitation, lecture à l’équilibre.',exp:'Bilans énergétiques posés et résolus, valeurs de C_cal et c_métal.',conc:'Identifier le métal, sources d’erreur (pertes, lecture, temps de transfert).'}};
window.LABCFG=C;
}
