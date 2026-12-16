{
const {fr,sig}=Lab;const c=340;
const S={f0:440,v:20,x:-120,run:false,t:0,pts:[],d:8};
function fobs(x){const r=Math.hypot(x,S.d),cs=-x/r;return S.f0*c/(c-S.v*cs)}
function reset(){S.x=-120;S.t=0;S.run=false;S.pts=[];C.api&&C.api.clearCur()}
let fr_=440,acc=1;
const C={id:'doppler',kicker:'Terminale spécialité · Ondes et signaux · Effet Doppler',
title:'Labo : l’effet Doppler',
lead:'Une voiture munie d’une sirène passe devant un micro. Le son paraît plus aigu à l’approche, plus grave ensuite. Mesure le décalage de fréquence et déduis-en la vitesse de la voiture.',
legend:'Le micro est à 8 m de la route. L’analyseur affiche la fréquence reçue. Célérité du son dans l’air : c = 340 m/s.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Route, voiture émettant des ondes sonores circulaires, micro au bord de la route',svg:`<rect x="0" y="230" width="540" height="60" style="fill:var(--soft)"/><line x1="0" y1="260" x2="540" y2="260" style="stroke:var(--mut);stroke-width:2;stroke-dasharray:18 14"/>
<g id="waves" style="fill:none;stroke:var(--mut);stroke-width:1.4"></g><g id="car"><rect x="-26" y="-14" width="52" height="22" rx="6" class="w" style="fill:var(--bg)"/><rect x="-14" y="-24" width="28" height="12" rx="3" class="w" style="fill:var(--bg)"/><circle cx="-14" cy="9" r="6" class="dot"/><circle cx="14" cy="9" r="6" class="dot"/></g>
<g transform="translate(270,340)"><rect x="-6" y="-16" width="12" height="22" rx="6" class="dot"/><line x1="0" y1="6" x2="0" y2="40" class="w"/><text x="12" y="0" class="mu">micro</text></g>
${Chem.meter(330,30,190,92,'dF','analyseur de fréquence')}<text id="dV" x="20" y="40" class="sm"></text>`,
  init(s){this.s=s;this.W=[];this.em=0},update(dt){const s=this.s,k=270/120;if(S.run){S.t+=dt;S.x+=S.v*dt*.6;if(S.x>120)S.run=false;const f=fobs(S.x);S.pts.push([S.t,f*(1+Chem.noise(.0006))])}
    this.em+=dt;if(S.run&&this.em>.12){this.em=0;this.W.push({x:S.x,r:0})}this.W.forEach(w=>w.r+=dt*c*.6*.25);this.W=this.W.filter(w=>w.r<160);
    s.querySelector('#waves').innerHTML=this.W.map(w=>`<circle cx="${(270+w.x*k).toFixed(1)}" cy="250" r="${(w.r*k).toFixed(1)}" style="opacity:${(1-w.r/160).toFixed(2)}"/>`).join('');
    s.querySelector('#car').setAttribute('transform',`translate(${270+S.x*k},250)`);acc+=dt;if(acc>.15){acc=0;fr_=S.run||S.t>0?fobs(S.x)*(1+Chem.noise(.0006)):S.f0}
    s.querySelector('#dF').textContent=fr(fr_,1)+' Hz';s.querySelector('#dV').textContent='v = '+fr(S.v,0)+' m/s ('+fr(S.v*3.6,0)+' km/h)'}},
meters:[{label:'Fréquence émise f₀',fn:()=>fr(S.f0,0)+' Hz'},{label:'Fréquence reçue f',fn:()=>fr(fr_,1)+' Hz'},{label:'Décalage Δf = f − f₀',fn:()=>(fr_-S.f0>=0?'+':'')+fr(fr_-S.f0,1)+' Hz'},{label:'Vitesse de la voiture',fn:()=>S.hide?'cachée':fr(S.v,0)+' m/s'}],
graph:{xl:'t (s)',yl:'f (Hz)',xs:'t',xu:'s',ys:'f',yu:'Hz',series:()=>[{pts:S.pts.length?S.pts:[[0,NaN]]},{pts:[[0,S.f0],[Math.max(1,S.t),S.f0]],dash:true,light:true,cursor:false,label:'f₀'}],tools:[],info:()=>S.pts.length?'Le plateau haut correspond à l’approche, le plateau bas à l’éloignement.':''},
note:{cols:['v (m/s)','f approche (Hz)','f éloignement (Hz)'],label:'Noter les deux plateaux',row:()=>{if(S.pts.length<20||S.run)return'Fais passer la voiture en entier.';return[S.hide?'?':fr(S.v,0),fr(S.pts[2][1],1),fr(S.pts[S.pts.length-1][1],1)]}},
controls:[
 {legend:'Voiture',items:[{type:'slider',id:'sV',label:'Vitesse v',min:5,max:60,step:1,value:20,fmt:v=>S.hide?'cachée':v+' m/s',on:v=>{S.v=v;reset()},disabled:()=>S.hide},{type:'slider',id:'sF',label:'Fréquence de la sirène f₀',min:200,max:1000,step:20,value:440,fmt:v=>v+' Hz',on:v=>{S.f0=v;reset()}},{id:'bGo',label:'Faire passer la voiture',on:()=>{reset();S.run=true}}]},
 {legend:'Mystère',items:[{id:'bM',label:'Voiture à vitesse inconnue',on:()=>{S.hide=!S.hide;S.v=S.hide?33:20;document.getElementById('sV').value=S.v;reset()},pressed:()=>!!S.hide},{type:'info',id:'iM',fn:()=>S.hide?'Mesure f à l’approche et à l’éloignement pour trouver v.':''}]},
 {legend:'Formules',items:[{type:'html',html:'<p class="info">Source qui s’approche : f = f₀ × c / (c − v)<br>Source qui s’éloigne : f = f₀ × c / (c + v)</p><p class="info">Si v ≪ c : |Δf| / f₀ ≈ v / c</p>'}]}],
idea:`<div class="card"><h3>L’effet Doppler</h3><p>Quand une source sonore se déplace, les fronts d’onde sont resserrés devant elle et espacés derrière.</p><p>Le récepteur perçoit une fréquence différente de la fréquence émise.</p></div>
<div class="card"><h3>Le décalage</h3><p>Approche : f &gt; f₀ (plus aigu).</p><p>Éloignement : f &lt; f₀ (plus grave).</p><p class="f">f = f₀ c / (c ∓ v)</p></div>
<div class="card"><h3>Applications</h3><p>Radars routiers, échographie Doppler (vitesse du sang), astrophysique : le décalage vers le rouge des galaxies révèle l’expansion de l’Univers.</p></div>`,
obs:['Sur les fronts d’onde dessinés, on voit le resserrement devant la voiture.','Plus la voiture va vite, plus l’écart entre les deux plateaux est grand.','Le basculement se fait au moment où la voiture passe devant le micro.','À 5 m/s, l’effet est à peine audible : Δf/f₀ ≈ 1,5 %.'],
defis:[
 {q:'Avec v = 20 m/s et f₀ = 440 Hz, quelle fréquence perçoit-on à l’approche ?',u:'Hz',a:467.5,tol:.005,h:'Lis le plateau haut, ou calcule f₀ c / (c − v).'},
 {q:'Et à l’éloignement ?',u:'Hz',a:415.6,tol:.005,h:'Plateau bas : f₀ c / (c + v).'},
 {q:'Active la voiture mystère et détermine sa vitesse.',u:'m/s',a:33,tol:.05,h:'Depuis f à l’approche : v = c (1 − f₀/f). Ou combine les deux plateaux.'},
 {q:'Convertis cette vitesse en km/h.',u:'km/h',a:118.8,tol:.05,h:'1 m/s = 3,6 km/h.'},
 {q:'La lumière d’une galaxie lointaine est décalée vers le rouge. Cela signifie que la galaxie…',ch:['s’approche de nous','s’éloigne de nous','est immobile'],a:1,h:'Vers le rouge : longueur d’onde plus grande, fréquence plus faible.'}],
cr:{obj:'Ex. : mesurer la vitesse d’un véhicule par effet Doppler.',prot:'Réglages, mesures des fréquences à l’approche et à l’éloignement.',exp:'Calcul de v à partir des mesures, comparaison à la valeur réglée.',conc:'Précision de la méthode, applications.'}};
window.LABCFG=C;
}
