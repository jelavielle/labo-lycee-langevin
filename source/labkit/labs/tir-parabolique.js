{
const {fr,sig,linfit}=Lab;const g=Mech.g,TAU=.1;
const S={v0:10,al:45,run:false,t:0,pts:[],gm:'vx',sv:true};
const ca=()=>Math.cos(S.al*Math.PI/180),sa=()=>Math.sin(S.al*Math.PI/180);
const pos=t=>[S.v0*ca()*t,S.v0*sa()*t-g*t*t/2];
const T=()=>2*S.v0*sa()/g;
function reset(){S.run=false;S.t=0;S.pts=[];C.api&&C.api.clearCur()}
const span=()=>Math.max(4,Math.ceil(S.v0*S.v0/g/5)*5+2);
const C={id:'tir-parabolique',kicker:'Terminale spécialité · Forces et champ uniforme · Mouvement dans le champ de pesanteur',
title:'Labo : le tir parabolique',
lead:'Un ballon est lancé avec une vitesse v₀ et un angle α. Dans le champ de pesanteur uniforme, sa trajectoire est une parabole : décompose le mouvement et prédis portée et hauteur maximale.',
legend:'Frottements de l’air négligés ; g = 9,81 m/s². Positions repérées toutes les 100 ms. Quadrillage adapté automatiquement à la portée.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Trajectoire parabolique d’un ballon avec ses positions successives et vecteurs vitesse',svg:`<g id="gr"></g><g id="tr"></g><g id="vec"></g><g id="ball"></g><text id="sc" x="520" y="392" text-anchor="end" class="mu"></text>`,
  init(s){this.s=s},update(dt){const s=this.s;if(S.run){S.t+=dt*.7;while((S.pts.length)*TAU<=Math.min(S.t,T())+1e-9)S.pts.push(pos(S.pts.length*TAU));if(S.t>=T()){S.t=T();S.run=false}}
    const W=span(),k=480/W,X=x=>30+x*k,Y=y=>370-y*k;s.querySelector('#gr').innerHTML=Mech.grid(30,10,480,360,k*(W>30?5:W>12?2:1))+`<line x1="30" y1="370" x2="510" y2="370" class="w" style="stroke-width:2"/>`+Mech.rep(30,370,{lx:500,ly:355});
    s.querySelector('#sc').textContent='1 carreau = '+(W>30?5:W>12?2:1)+' m';
    let path='';for(let i=0;i<=60;i++){const p=pos(T()*i/60);path+=(i?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)}
    s.querySelector('#tr').innerHTML=(C.api.tool('tPred')?`<path d="${path}" style="fill:none;stroke:var(--mut);stroke-width:1.5;stroke-dasharray:5 4"/>`:'')+S.pts.map(p=>`<circle cx="${X(p[0]).toFixed(1)}" cy="${Y(p[1]).toFixed(1)}" r="3.2" class="dot"/>`).join('');
    let v='';if(S.sv)S.pts.forEach((p,i)=>{if(i%2)return;const t=i*TAU,vx=S.v0*ca(),vy=S.v0*sa()-g*t;v+=Mech.arrow(X(p[0]),Y(p[1]),X(p[0])+vx*3,Y(p[1])-vy*3,1.6)});
    if(C.api.tool('tA')&&S.pts.length)S.pts.forEach((p,i)=>{if(i%4)return;v+=Mech.arrow(X(p[0]),Y(p[1]),X(p[0]),Y(p[1])+g*3,1.6,true)});
    s.querySelector('#vec').innerHTML=v;const b=pos(S.t);s.querySelector('#ball').innerHTML=`<circle cx="${X(b[0])}" cy="${Y(Math.max(0,b[1]))}" r="7" class="w" style="fill:var(--bg)"/>`+(S.t===0?Mech.arrow(30,370,30+ca()*60,370-sa()*60,2.5)+`<text x="${36+ca()*60}" y="${366-sa()*60}" class="sm">v₀</text>`:'')}},
meters:[{label:'Temps t',fn:()=>fr(S.t,2)+' s'},{label:'Position (x ; y)',fn:()=>{const p=pos(S.t);return'('+fr(p[0],2)+' ; '+fr(Math.max(0,p[1]),2)+') m'}},{label:'v<sub>x</sub> ; v<sub>y</sub>',fn:()=>fr(S.v0*ca(),2)+' ; '+fr(S.v0*sa()-g*S.t,2)+' m/s'},{label:'Durée du vol',fn:()=>S.pts.length&&!S.run&&S.t>0?fr(T(),2)+' s':'—'}],
graph:{get xl(){return S.gm==='y(x)'?'x (m)':'t (s)'},get yl(){return{x:'x (m)',y:'y (m)',vx:'v_x (m/s)',vy:'v_y (m/s)','y(x)':'y (m)'}[S.gm]},get xs(){return S.gm==='y(x)'?'x':'t'},get ys(){return S.gm},
  series:()=>{const p=S.pts.map((q,i)=>{const t=i*TAU;return S.gm==='x'?[t,q[0]]:S.gm==='y'?[t,q[1]]:S.gm==='vx'?[t,S.v0*ca()]:S.gm==='vy'?[t,S.v0*sa()-g*t]:[q[0],q[1]]});const s=[{pts:p.length?p:[[0,NaN]],mode:'both',w:1.2}];
    if(C.api.tool('tFitG')&&p.length>2&&S.gm!=='y(x)'&&S.gm!=='y'){const f=linfit(p);s.push({pts:[[0,f.b],[p[p.length-1][0],f.a*p[p.length-1][0]+f.b]],light:true,cursor:false})}return s},
  tools:[{id:'tPred',label:'Trajectoire prévue'},{id:'tA',label:'Vecteurs accélération'},{id:'tFitG',label:'Modéliser par une droite'}],
  info:()=>{if(!C.api.tool('tFitG')||S.pts.length<3||S.gm==='y(x)'||S.gm==='y')return'';const p=S.pts.map((q,i)=>{const t=i*TAU;return[t,S.gm==='x'?q[0]:S.gm==='vx'?S.v0*ca():S.v0*sa()-g*t]});const f=linfit(p);return'pente = '+fr(f.a,2)+' ; ordonnée à l’origine = '+fr(f.b,2)}},
note:{cols:['v₀ (m/s)','α (°)','portée (m)','hauteur max (m)','durée (s)'],label:'Noter ce tir',row:()=>!S.pts.length||S.run?'Attends la fin du tir.':[fr(S.v0,1),String(S.al),fr(S.v0*S.v0*Math.sin(2*S.al*Math.PI/180)/g,2),fr((S.v0*sa())**2/(2*g),2),fr(T(),2)]},
controls:[
 {legend:'Lancer',items:[{type:'slider',id:'sV',label:'Vitesse initiale v₀',min:3,max:20,step:.5,value:10,fmt:v=>fr(v,1)+' m/s',on:v=>{S.v0=v;reset()}},{type:'slider',id:'sA',label:'Angle α',min:5,max:85,step:1,value:45,fmt:v=>v+'°',on:v=>{S.al=v;reset()}},{id:'bGo',label:'Lancer le ballon',on:()=>{reset();S.run=true}}]},
 {legend:'Affichage',items:[{type:'check',id:'cV',label:'Vecteurs vitesse',value:true,on:b=>{S.sv=b}},{type:'radio',id:'gm',value:'vx',opts:[['x','x(t)'],['y','y(t)'],['vx','v<sub>x</sub>(t)'],['vy','v<sub>y</sub>(t)'],['y(x)','trajectoire y(x)']],on:v=>{S.gm=v;C.api.clearCur()}}]},
 {legend:'Équations horaires',items:[{type:'html',html:'<p class="info">a⃗ = g⃗ (seul le poids agit)</p><p class="info">x(t) = v₀ cos α · t<br>y(t) = −½ g t² + v₀ sin α · t</p><p class="info">g = 9,81 m/s²</p>'}]}],
idea:`<div class="card"><h3>La deuxième loi de Newton</h3><p>Seul le poids agit : m a⃗ = m g⃗, donc a⃗ = g⃗, vertical vers le bas et constant.</p><p class="small">Le mouvement ne dépend pas de la masse.</p></div>
<div class="card"><h3>Deux mouvements en un</h3><p>Horizontalement : a<sub>x</sub> = 0, v<sub>x</sub> = v₀ cos α constante.</p><p>Verticalement : a<sub>y</sub> = −g, v<sub>y</sub> = −g t + v₀ sin α.</p></div>
<div class="card"><h3>La trajectoire</h3><p class="f">y = −g x² / (2 v₀² cos² α) + x tan α</p><p>Portée : v₀² sin(2α) / g, maximale pour α = 45°.</p><p>Hauteur max : (v₀ sin α)² / (2g).</p></div>`,
obs:['La composante horizontale de la vitesse ne change jamais.','Au sommet, la vitesse est horizontale (v<sub>y</sub> = 0) mais pas nulle.','Le vecteur accélération est toujours le même : g⃗.','Deux angles complémentaires (30° et 60°) donnent la même portée.'],
defis:[
 {q:'Avec v₀ = 10 m/s et α = 45°, quelle est la portée du tir ?',u:'m',a:10.19,tol:.03,h:'Lance et lis la position d’arrivée, ou calcule v₀² sin(2α) / g.'},
 {q:'Avec les mêmes réglages, quelle est la hauteur maximale atteinte ?',u:'m',a:2.55,tol:.03,h:'Au sommet, v<sub>y</sub> = 0 : h = (v₀ sin α)² / (2g).'},
 {q:'Quelle est la durée du vol ?',u:'s',a:1.44,tol:.03,h:'y(t) = 0 pour t = 2 v₀ sin α / g.'},
 {q:'Trace v<sub>x</sub>(t) puis v<sub>y</sub>(t). La pente de v<sub>y</sub>(t) vaut…',u:'m/s²',a:-9.81,tol:.02,h:'Modélise v<sub>y</sub>(t) par une droite.'},
 {q:'Pour v₀ fixée, quel angle donne la plus grande portée ?',u:'°',a:45,tol:.02,h:'Essaie plusieurs angles et note les portées.'},
 {q:'Au sommet de la trajectoire, la vitesse du ballon…',ch:['est nulle','est horizontale et vaut v₀ cos α','est verticale'],a:1,h:'Regarde le vecteur vitesse au point le plus haut.'}],
init(){reset()},
cr:{obj:'Ex. : étudier le mouvement d’un projectile dans le champ de pesanteur.',prot:'Réglages de v0 et α, enregistrement des positions, graphiques tracés.',exp:'Équations horaires vérifiées (vx constante, vy affine de pente −g), portée et flèche mesurées et calculées.',conc:'Influence de l’angle sur la portée ; limites du modèle (frottements de l’air).'}};
window.LABCFG=C;
}
