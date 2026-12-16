{
const {fr,sig,linfit}=Lab;const g=Mech.g;
const DT=.20,ZH=.30;
const S={h0:.5,dh:5,h:.5,t:0,run:false,pts:[],gm:'h',speed:10};
const ratio=()=>(DT/(S.dh/1000))**2;
const v=()=>Math.sqrt(2*g*Math.max(0,S.h));
function reset(){S.h=S.h0;S.t=0;S.run=false;S.pts=[[0,S.h0]];C.api&&C.api.clearCur()}
const C={id:'vidange-bernoulli',kicker:'Terminale spécialité · Mécanique des fluides',
title:'Labo : vidange d’un réservoir, relation de Bernoulli',
lead:'Un réservoir se vide par un petit orifice. La relation de Bernoulli donne la vitesse du jet (formule de Torricelli). Vérifie-la par la portée du jet et par la durée de la vidange.',
legend:'Réservoir cylindrique de diamètre 20 cm. Orifice à 30 cm au-dessus du sol. Fluide supposé parfait et incompressible, écoulement quasi permanent ; g = 9,81 m/s².',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Réservoir d’eau qui se vide par un orifice latéral, avec un jet parabolique',svg:`<line x1="20" y1="380" x2="530" y2="380" class="w" style="stroke-width:2"/>
<rect x="60" y="230" width="140" height="150" style="fill:var(--soft);stroke:var(--line)"/><path d="M80 30v200h100v-200" class="w" style="stroke-width:2.5"/><rect id="wat" x="82" y="100" width="96" height="128" style="fill:var(--mut);opacity:.3"/>
<path id="jet" style="fill:none;stroke:var(--mut);stroke-width:4;opacity:.7"/><g id="sc"></g><text id="dH" x="70" y="90" text-anchor="end" class="sm"></text><text id="dD" x="300" y="372" class="sm"></text>
${Chem.meter(330,30,190,92,'dV','vitesse du jet')}`,
  init(s){this.s=s},update(dt){const s=this.s;if(S.run&&S.h>0){let h=dt*S.speed;while(h>0){const d=Math.min(h,.05);S.h-=v()/ratio()*d;S.t+=d;h-=d;if(S.h<=0){S.h=0;S.run=false;break}}const last=S.pts[S.pts.length-1];if(S.t-last[0]>=10)S.pts.push([+S.t.toFixed(1),S.h])}
    const k=200/1.0,yb=228,zh=380-ZH*k*.5;/* échelle verticale réservoir : 1 m = 200 px */const wy=yb-S.h*k*.95;s.querySelector('#wat').setAttribute('y',wy);s.querySelector('#wat').setAttribute('height',Math.max(0,yb-wy));
    const sy=k*.5,ox=180,oy=yb-6;let d='';if(S.h>0.002){const vv=v(),D=2*Math.sqrt(S.h*ZH);for(let i=0;i<=20;i++){const x=D*i/20,t=x/vv,y=g*t*t/2;d+=(i?'L':'M')+(ox+x*sy).toFixed(1)+' '+(oy+y*sy*(152/(ZH*sy))).toFixed(1)}
      s.querySelector('#dD').textContent='portée ≈ '+fr(D*100,0)+' cm';s.querySelector('#dD').setAttribute('x',ox+D*sy-30)}else s.querySelector('#dD').textContent='';
    s.querySelector('#jet').setAttribute('d',d);s.querySelector('#dH').textContent='h = '+fr(S.h*100,1)+' cm';s.querySelector('#dH').setAttribute('y',wy+5);s.querySelector('#dV').textContent=fr(v(),2)+' m/s'}},
meters:[{label:'Hauteur d’eau h',fn:()=>fr(S.h*100,1)+' cm'},{label:'Vitesse du jet v',fn:()=>fr(v(),2)+' m/s'},{label:'Débit volumique Q',fn:()=>fr(Math.PI*(S.dh/2000)**2*v()*1e6,1)+' mL/s'},{label:'Temps écoulé',fn:()=>fr(S.t,0)+' s'}],
graph:{xl:'t (s)',get yl(){return S.gm==='h'?'h (m)':'√h (m^½)'},xs:'t',xu:'s',get ys(){return S.gm==='h'?'h':'√h'},
  series:()=>{const p=S.pts.map(q=>[q[0],S.gm==='h'?q[1]:Math.sqrt(q[1])]);const s=[{pts:p,mode:'both',w:1.2}];if(C.api.tool('tFit')&&p.length>2&&S.gm==='r'){const f=linfit(p),x=Math.max(...p.map(q=>q[0]));s.push({pts:[[0,f.b],[x,f.a*x+f.b]],light:true,cursor:false})}return s},
  tools:[{id:'tFit',label:'Modéliser √h(t) par une droite'}],info:()=>{if(!C.api.tool('tFit')||S.gm!=='r'||S.pts.length<3)return'';const f=linfit(S.pts.map(q=>[q[0],Math.sqrt(q[1])]));return'√h = '+sig(f.a,3)+' × t + '+fr(f.b,3)+'   ;   R² = '+fr(f.r2,4)}},
note:{cols:['h (cm)','v (m/s)','portée (cm)'],label:'Noter h, v et la portée',row:()=>S.h<=0?'Le réservoir est vide.':[fr(S.h*100,1),fr(v(),2),fr(200*Math.sqrt(S.h*ZH),0)]},
controls:[
 {legend:'Réservoir',items:[{type:'slider',id:'sH',label:'Hauteur initiale h₀',min:.1,max:.8,step:.05,value:.5,fmt:v=>fr(v*100,0)+' cm',on:v=>{S.h0=v;reset()}},{type:'slider',id:'sD',label:'Diamètre de l’orifice',min:2,max:10,step:1,value:5,fmt:v=>v+' mm',on:v=>{S.dh=v;reset()}}]},
 {legend:'Expérience',items:[{id:'bGo',label:'Ouvrir / boucher l’orifice',on:()=>{if(S.h<=0)reset();S.run=!S.run},pressed:()=>S.run},{id:'bRe',label:'Remplir à nouveau',ghost:true,on:reset},{type:'slider',id:'sSp',label:'Accélération',min:0,max:2,step:1,value:1,fmt:v=>'×'+[1,10,50][v],on:v=>{S.speed=[1,10,50][v]}}]},
 {legend:'Graphique et données',items:[{type:'radio',id:'gm',value:'h',opts:[['h','h(t)'],['r','√h en fonction de t']],on:v=>{S.gm=v;C.api.clearCur()}},{type:'html',html:'<p class="info">Bernoulli : P + ½ ρ v² + ρ g z = constante le long d’une ligne de courant.</p><p class="info">Conservation du débit : S<sub>réservoir</sub> |dh/dt| = s<sub>orifice</sub> v</p>'}]}],
idea:`<div class="card"><h3>La relation de Bernoulli</h3><p>Pour un fluide parfait incompressible en écoulement permanent :</p><p class="f">P + ½ρv² + ρgz = cte</p></div>
<div class="card"><h3>Formule de Torricelli</h3><p>Entre la surface libre (vitesse quasi nulle, pression atmosphérique) et l’orifice (pression atmosphérique) :</p><p class="f">v = √(2 g h)</p><p class="small">Comme une chute libre de hauteur h.</p></div>
<div class="card"><h3>Débit et vidange</h3><p class="f">Q = s × v</p><p>La hauteur diminue de moins en moins vite. On montre que √h décroît linéairement avec le temps.</p></div>`,
obs:['Le jet porte de moins en moins loin à mesure que le niveau baisse.','Un orifice deux fois plus large vide le réservoir quatre fois plus vite.','La vitesse du jet ne dépend pas de la taille de l’orifice, seulement de h.','√h en fonction du temps donne une droite.'],
defis:[
 {q:'Pour h = 50 cm, quelle est la vitesse du jet ?',u:'m/s',a:3.13,tol:.02,h:'v = √(2 g h).'},
 {q:'L’orifice est à 30 cm du sol. Quelle est la portée du jet quand h = 50 cm ?',u:'cm',a:77.5,tol:.03,h:'Le jet part horizontalement : chute libre de 30 cm. On trouve D = 2√(h × 0,30).'},
 {q:'Avec h₀ = 50 cm et un orifice de 5 mm, combien de temps dure la vidange complète ?',u:'s',a:511,tol:.04,h:'Lance la vidange en accéléré et lis la durée. Théorie : t = (S/s) √(2h₀/g).'},
 {q:'Quelle grandeur varie linéairement avec le temps pendant la vidange ?',ch:['h','√h','h²'],a:1,h:'Trace les deux graphiques proposés.'},
 {q:'Si on double le diamètre de l’orifice, la durée de vidange est…',ch:['divisée par 2','divisée par 4','inchangée'],a:1,h:'La section de l’orifice varie comme le carré du diamètre.'}],
init(){reset()},
cr:{obj:'Ex. : vérifier la formule de Torricelli lors de la vidange d’un réservoir.',prot:'Mesures de h au cours du temps, de la portée du jet, conditions de l’expérience.',exp:'Vitesse calculée et déduite de la portée, courbe √h = f(t), durée de vidange.',conc:'Validité du modèle du fluide parfait ; sources d’écart en réalité (viscosité, contraction du jet).'}};
window.LABCFG=C;
}
