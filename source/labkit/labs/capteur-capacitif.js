{
const {fr,sig,sci}=Lab;
const C0=50e-12,R=100e3,E=5;
const MED={air:['Air',1],sec:['Terre sèche',4],pot:['Terre du pot de fleurs',12],sat:['Terre saturée d’eau',30],eau:['Eau',80]};
const S={m:'air',base:1};
const Cap=()=>C0*MED[S.m][1],tau=()=>R*Cap();
const BV=[2,5,10,20,50,100,200,500];/* µs/div */
const C={id:'capteur-capacitif',kicker:'Terminale spécialité · Dynamique d’un système électrique · Capteurs capacitifs',
title:'Labo : un capteur d’humidité capacitif',
lead:'Deux électrodes plantées dans la terre forment un condensateur dont la capacité dépend de l’humidité. En mesurant le temps de charge à travers une résistance connue, on remonte à la capacité, donc à l’humidité du sol.',
legend:'Capteur de capacité C₀ = 50 pF dans l’air, chargé sous E = 5,0 V à travers R = 100 kΩ. La capacité est proportionnelle à la permittivité relative ε<sub>r</sub> du milieu entre les électrodes.'.replace(/<[^>]+>/g,''),
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Capteur à deux électrodes planté dans un pot de terre, relié à un circuit RC',svg:`<path d="M90 230l20 150h160l20-150z" class="w" style="fill:var(--soft)"/><path id="soil" d="M96 250l16 126h156l16-126z" style="fill:var(--mut);opacity:.3"/>
<rect x="160" y="150" width="14" height="190" rx="2" style="fill:var(--ink)"/><rect x="206" y="150" width="14" height="190" rx="2" style="fill:var(--ink)"/><g id="dots"></g>
<path d="M167 150v-80h80M213 150v-50h34" class="w" style="stroke-width:2"/><rect x="247" y="58" width="60" height="24" rx="2" class="w" style="fill:var(--bg)"/><text x="277" y="50" text-anchor="middle" class="mu">R = 100 kΩ</text>
<path d="M307 70h50v40M247 100h-0" class="w" style="stroke-width:2"/><rect x="330" y="110" width="54" height="40" rx="4" class="w" style="fill:var(--soft)"/><text x="357" y="135" text-anchor="middle" class="sm">5 V</text><path d="M357 150v40h-110v-90" class="w" style="stroke-width:2"/>
<text id="nm" x="190" y="398" text-anchor="middle" class="sm"></text>${Chem.meter(400,200,130,80,'dC','capacité (calculée)')}<text x="465" y="300" text-anchor="middle" class="mu">masquée en mode mystère</text>`,
  init(s){this.s=s},update(){const s=this.s,er=MED[S.m][1];s.querySelector('#soil').style.opacity=S.m==='air'?0:.12+Math.min(.6,er/80*.6);s.querySelector('#nm').textContent=MED[S.m][0];
    s.querySelector('#dC').textContent=S.m==='pot'?'?':sig(Cap()*1e12,3)+' pF';s.querySelector('#dots').innerHTML=S.m==='air'?'':Array.from({length:Math.round(er/3)},(_,i)=>`<circle cx="${120+(i*37)%140}" cy="${270+(i*53)%100}" r="3" style="fill:var(--ink);opacity:.5"/>`).join('')}},
meters:[{label:'Milieu',fn:()=>MED[S.m][0]},{label:'Résistance R',fn:()=>'100 kΩ'},{label:'Base de temps',fn:()=>BV[S.base]+' µs/div'},{label:'Tension finale',fn:()=>'5,0 V'}],
graph:{xl:'t (µs)',yl:'u_C (V)',xs:'t',xu:'µs',ys:'u_C',yu:'V',xr:()=>[0,BV[S.base]*10],yr:()=>[0,6],
  series:()=>{const T=BV[S.base]*10,p=[];for(let i=0;i<=300;i++){const t=T*i/300;p.push([t,E*(1-Math.exp(-t*1e-6/tau()))+.012*Math.sin(i*12.9898+i*i*.7)])}const s=[{pts:p,w:1.8}];if(C.api.tool('t63'))s.push({pts:[[0,E*.632],[T,E*.632]],dash:true,light:true,cursor:false,label:'63 % de E'});return s},
  tools:[{id:'t63',label:'Niveau 63 % de E'}],info:()=>'Choisis une base de temps adaptée : la charge doit occuper une bonne partie de l’écran.'},
note:{cols:['Milieu','τ lu (µs)','C = τ/R (pF)','ε<sub>r</sub> = C/C₀'],label:'Noter τ (curseur sur 63 %)',row:()=>{const c=C.api.cur();if(!c)return'Place le curseur à l’endroit où u_C = 63 % de E.';const Cc=c.x*1e-6/R;return[MED[S.m][0],fr(c.x,1),fr(Cc*1e12,0),fr(Cc/C0,1)]}},
controls:[
 {legend:'Milieu autour des électrodes',items:[{type:'radio',id:'m',value:'air',opts:Object.entries(MED).map(([k,v])=>[k,v[0]+(k==='pot'?' (inconnu)':' · ε_r = '+v[1])]),on:v=>{S.m=v;C.api.clearCur()}}]},
 {legend:'Oscilloscope',items:[{type:'slider',id:'sB',label:'Base de temps',min:0,max:7,step:1,value:1,fmt:v=>BV[v]+' µs/div',on:v=>{S.base=v;C.api.clearCur()}}]},
 {legend:'Étalonnage du capteur',items:[{type:'html',html:'<p class="info">Terre sèche : ε<sub>r</sub> = 4 → 0 % d’humidité<br>Terre saturée : ε<sub>r</sub> = 30 → 100 %<br>Entre les deux, on suppose une variation linéaire.</p><p class="info">C = ε₀ ε<sub>r</sub> S / d, donc C = ε<sub>r</sub> × C₀</p>'}]}],
idea:`<div class="card"><h3>Capacité et milieu</h3><p class="f">C = ε₀ ε<sub>r</sub> S / d</p><p>La capacité est proportionnelle à la permittivité relative du milieu entre les armatures : 1 pour l’air, 80 pour l’eau.</p></div>
<div class="card"><h3>Mesurer C</h3><p>On charge le capteur à travers une résistance R connue et on mesure le temps caractéristique :</p><p class="f">τ = R C, donc C = τ / R</p></div>
<div class="card"><h3>D’autres capteurs capacitifs</h3><p>Écrans tactiles (le doigt modifie la capacité locale), accéléromètres des smartphones, capteurs de niveau, claviers…</p></div>`,
obs:['Dans l’air, la charge est très rapide : quelques microsecondes.','Plus la terre est humide, plus la charge est lente.','Dans l’eau, τ est 80 fois plus grand que dans l’air.','La tension finale est toujours 5,0 V : seule la durée de charge change.'],
defis:[
 {q:'Dans l’air, mesure le temps caractéristique τ.',u:'µs',a:5,tol:.06,h:'Base de temps 2 µs/div, curseur au niveau 63 % de E.'},
 {q:'Dans la terre du pot de fleurs, mesure τ.',u:'µs',a:60,tol:.05,h:'Adapte la base de temps pour voir toute la charge.'},
 {q:'Déduis-en la capacité du capteur planté dans le pot.',u:'pF',a:600,tol:.05,h:'C = τ / R avec τ en s et R = 1,00×10⁵ Ω.'},
 {q:'Quelle est la permittivité relative de cette terre ?',u:'',a:12,tol:.05,h:'ε<sub>r</sub> = C / C₀ avec C₀ = 50 pF.'},
 {q:'D’après l’étalonnage, quel est le taux d’humidité de la terre du pot ?',u:'%',a:30.8,tol:.08,h:'Humidité = (ε<sub>r</sub> − 4) / (30 − 4) × 100.'}],
cr:{obj:'Ex. : utiliser la charge d’un condensateur pour mesurer l’humidité d’un sol.',prot:'Montage RC, réglage de l’oscilloscope, mesure de τ.',exp:'τ pour chaque milieu, calcul de C et ε_r, humidité du pot.',conc:'Principe du capteur, limites de l’étalonnage linéaire.'}};
window.LABCFG=C;
}
