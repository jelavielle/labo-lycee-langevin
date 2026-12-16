{
const {fr,sig}=Lab;
const K=4,NV=[.5,1,2,3];
const S={a:1,b:1,cat:true,heat:true,ds:false,run:null,t:0,speed:5,runs:[]};
const k=()=>0.0004*(S.cat?50:1)*(S.heat?10:1);
function start(){const r={a:S.a,b:S.b,k:k(),ds:S.ds,x:0,pts:[[0,0]],label:`${fr(S.a,1)}:${fr(S.b,1)}${S.cat?' cat.':''}${S.heat?' reflux':''}${S.ds?' Dean-Stark':''}`};S.run=r;S.t=0;S.runs.push(r);if(S.runs.length>4)S.runs.shift();C.api.clearCur()}
const yieldOf=r=>100*r.x/Math.min(r.a,r.b);
function step(r,h){for(let i=0;i<20;i++){const w=r.ds?r.x*.01:r.x;const v=r.k*((r.a-r.x)*(r.b-r.x)-r.x*w/K);r.x=Math.max(0,Math.min(Math.min(r.a,r.b),r.x+v*h/20))}}
const C={id:'synthese-ester',kicker:'Terminale spécialité · Structure et optimisation en chimie organique',
title:'Labo : optimiser la synthèse d’un ester',
lead:'L’acide éthanoïque et l’alcool isoamylique donnent l’arôme de banane, mais la réaction est lente et limitée. Joue sur les proportions, le catalyseur, le chauffage et le montage Dean-Stark pour améliorer vitesse et rendement.',
legend:'Réaction : acide éthanoïque + alcool isoamylique ⇄ éthanoate d’isoamyle + eau. Constante d’équilibre K = 4. Le rendement est calculé par rapport au réactif limitant.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Montage de chauffage à reflux : ballon, chauffe-ballon et réfrigérant, avec un appareil de Dean-Stark optionnel',svg:`
<path d="M150 360q-60 0-60-60t60-60h0q60 0 60 60t-60 60z" class="w"/><path id="liq" d="M96 310q4 46 54 46t54-46z" style="fill:var(--mut);opacity:.25"/>
<path id="hb" d="M80 330q0 50 70 50t70-50" style="fill:none;stroke:var(--ink);stroke-width:10;opacity:.25"/>
<path d="M142 242v-30h16v30" class="w" style="stroke-width:2"/><g id="dsg"><path d="M150 212v-20h70v110" class="w" style="stroke-width:2"/><rect x="210" y="230" width="20" height="74" rx="4" class="w" style="fill:var(--bg);stroke-width:2"/><rect id="dsw" x="212" y="300" width="16" height="0" style="fill:var(--mut);opacity:.5"/><text x="240" y="300" class="mu">eau</text></g>
<g id="rf"><rect x="138" y="40" width="24" height="150" rx="8" class="w" style="fill:var(--bg);stroke-width:2"/><path d="M142 60q16 10 0 20t0 20q16 10 0 20t0 20q16 10 0 20" style="fill:none;stroke:var(--mut);stroke-width:2"/><text x="172" y="60" class="mu">réfrigérant</text></g>
<g id="bubs" style="fill:none;stroke:var(--ink);stroke-width:1"></g>
${Chem.meter(330,40,190,92,'dY','rendement')}${Chem.meter(330,150,190,92,'dT','durée')}
<text x="150" y="396" text-anchor="middle" class="mu" id="dH"></text>`,
  init(s){this.s=s},update(dt){const s=this.s,r=S.run;if(r&&S.t<240){const h=dt*S.speed;step(r,h);S.t+=h;const last=r.pts[r.pts.length-1];if(S.t-last[0]>=2)r.pts.push([S.t,yieldOf(r)])}
    s.querySelector('#dY').textContent=r?fr(yieldOf(r),1)+' %':'—';s.querySelector('#dT').textContent=r?fr(Math.min(S.t,240),0)+' min':'—';
    s.querySelector('#dsg').style.display=S.ds?'':'none';s.querySelector('#rf').setAttribute('transform',S.ds?'translate(70,0)':'');
    s.querySelector('#dsw').setAttribute('height',r&&r.ds?Math.min(70,r.x*60):0);s.querySelector('#dsw').setAttribute('y',300-(r&&r.ds?Math.min(70,r.x*60):0));
    s.querySelector('#hb').style.opacity=S.heat?.6:.15;s.querySelector('#dH').textContent=S.heat?'chauffe-ballon allumé':'chauffe-ballon éteint';
    s.querySelector('#bubs').innerHTML=S.heat&&r?Array.from({length:6},()=>`<circle cx="${(110+Math.random()*80).toFixed(0)}" cy="${(300+Math.random()*50).toFixed(0)}" r="2.5"/>`).join(''):''}},
meters:[{label:'Rendement',fn:()=>S.run?fr(yieldOf(S.run),1)+' %':'—'},{label:'Durée',fn:()=>S.run?fr(Math.min(S.t,240),0)+' min':'—'},{label:'n(ester)',fn:()=>S.run?fr(S.run.x,3)+' mol':'—'},{label:'Réactif limitant',fn:()=>S.a<S.b?'acide':S.b<S.a?'alcool':'aucun (proportions stœchiométriques)'}],
graph:{xl:'t (min)',yl:'rendement (%)',xs:'t',xu:'min',ys:'rendement',yu:'%',xr:()=>[0,240],yr:()=>[0,100],series:()=>S.runs.length?S.runs.map((r,i)=>({pts:r.pts,label:r.label,light:i<S.runs.length-1,cursor:i===S.runs.length-1})):[{pts:[[0,NaN]]}],tools:[],info:()=>'Les 4 dernières synthèses sont superposées ; la plus récente est en trait plein.'},
note:{cols:['Conditions','t (min)','Rendement (%)'],label:'Noter le rendement actuel',row:()=>S.run?[S.run.label,fr(S.t,0),fr(yieldOf(S.run),1)]:'Lance d’abord une synthèse.'},
controls:[
 {legend:'Réactifs',items:[{type:'slider',id:'sA',label:'Acide éthanoïque',min:0,max:3,step:1,value:1,fmt:v=>fr(NV[v],1)+' mol',on:v=>{S.a=NV[v]}},{type:'slider',id:'sB',label:'Alcool isoamylique',min:0,max:3,step:1,value:1,fmt:v=>fr(NV[v],1)+' mol',on:v=>{S.b=NV[v]}}]},
 {legend:'Conditions',items:[{type:'check',id:'cCat',label:'Catalyseur : quelques gouttes d’acide sulfurique',value:true,on:b=>{S.cat=b}},{type:'check',id:'cH',label:'Chauffage à reflux',value:true,on:b=>{S.heat=b}},{type:'check',id:'cDS',label:'Montage Dean-Stark (élimine l’eau)',on:b=>{S.ds=b}}]},
 {legend:'Expérience',items:[{id:'bGo',label:'Lancer la synthèse',on:start},{type:'slider',id:'sSp',label:'Accélération',min:0,max:2,step:1,value:1,fmt:v=>['1 s = 1 min','1 s = 5 min','1 s = 20 min'][v],on:v=>{S.speed=[1,5,20][v]}},{id:'bClr',label:'Effacer les courbes',ghost:true,on:()=>{S.runs=[];S.run=null}}]}],
idea:`<div class="card"><h3>Une transformation limitée</h3><p>L’estérification et l’hydrolyse se compensent : le système atteint un état d’équilibre avec K = 4.</p><p>Avec des quantités égales, le rendement plafonne à 67 %.</p></div>
<div class="card"><h3>Améliorer la vitesse</h3><p>Le chauffage à reflux (température élevée sans perte de matière) et un catalyseur accélèrent la réaction.</p><p class="small">Ils ne changent pas l’état final.</p></div>
<div class="card"><h3>Améliorer le rendement</h3><p>Mettre un réactif en excès ou éliminer un produit (l’eau, avec un Dean-Stark) déplace l’équilibre : Q<sub>r</sub> reste inférieur à K, la réaction continue.</p></div>`,
obs:['Sans catalyseur ni chauffage, il ne se passe presque rien en 4 heures.','Le catalyseur et le chauffage rendent la courbe plus raide, mais le palier ne change pas.','Avec un excès d’acide, le palier monte.','Avec le Dean-Stark, l’eau est retirée : le rendement approche 100 %.'],
defis:[
 {q:'Avec 1 mol de chaque réactif, catalyseur et reflux, quel est le rendement final ?',u:'%',a:66.7,tol:.03,h:'Laisse la synthèse atteindre son palier.'},
 {q:'Avec 3 mol d’acide pour 1 mol d’alcool, quel rendement obtiens-tu ?',u:'%',a:90.3,tol:.03,h:'Le palier monte : vérifie avec K = x² / ((3 − x)(1 − x)) = 4.'},
 {q:'Le rôle du catalyseur est…',ch:['d’augmenter le rendement','d’accélérer la réaction sans modifier l’état final','d’éliminer l’eau'],a:1,h:'Compare deux synthèses avec et sans catalyseur : regarde la pente puis le palier.'},
 {q:'Avec le Dean-Stark et des quantités égales, quel rendement obtiens-tu au bout de 4 h ?',u:'%',a:95,tol:.04,h:'L’eau éliminée ne peut plus hydrolyser l’ester.'},
 {q:'Pourquoi chauffe-t-on à reflux plutôt que dans un récipient ouvert ?',ch:['Pour augmenter la température sans perdre de réactifs ni de produits par évaporation','Pour éliminer l’eau','Pour refroidir le mélange'],a:0,h:'Le réfrigérant condense les vapeurs qui retombent dans le ballon.'}],
cr:{obj:'Ex. : optimiser la vitesse et le rendement de la synthèse de l’éthanoate d’isoamyle.',prot:'Conditions testées (proportions, catalyseur, chauffage, Dean-Stark), un seul paramètre modifié à la fois.',exp:'Tableau des rendements et des durées pour atteindre le palier selon les conditions.',conc:'Distinguer les leviers de vitesse et les leviers de rendement.'}};
window.LABCFG=C;
}
