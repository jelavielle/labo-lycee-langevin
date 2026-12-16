{
const {fr,sig}=Lab;const g=Mech.g;
const MV={
 mru:{n:'Rectiligne uniforme (palet sur coussin d’air)',tau:.2,N:20,p:t=>[.4+1.0*t,1.8]},
 chute:{n:'Chute libre verticale (bille lâchée)',tau:.05,N:16,p:t=>[2.6,3.4-g*t*t/2]},
 circ:{n:'Circulaire uniforme (point d’une roue)',tau:.1,N:21,p:t=>[2.6+1.4*Math.cos(Math.PI*t),1.8+1.4*Math.sin(Math.PI*t)]},
 para:{n:'Parabolique (ballon lancé)',tau:.06,N:18,p:t=>[.3+6.5*Math.cos(.87)*t,.4+6.5*Math.sin(.87)*t-g*t*t/2]}};
const S={mv:'chute',i:5,pts:[],sv:true,sa:false};
function make(){const M=MV[S.mv];S.pts=[];for(let k=0;k<M.N;k++){const p=M.p(k*M.tau);S.pts.push([p[0]+Chem.noise(.001),p[1]+Chem.noise(.001)])}S.i=Math.min(S.i,M.N-3);S.i=Math.max(1,S.i);C.api&&C.api.clearCur()}
const v=i=>{const P=S.pts,t=MV[S.mv].tau;if(i<1||i>P.length-2)return null;return[(P[i+1][0]-P[i-1][0])/(2*t),(P[i+1][1]-P[i-1][1])/(2*t)]};
const a=i=>{const t=MV[S.mv].tau,v1=v(i-1),v2=v(i+1);if(!v1||!v2)return null;return[(v2[0]-v1[0])/(2*t),(v2[1]-v1[1])/(2*t)]};
const X=x=>30+x*96,Y=y=>370-y*96;
const nrm=u=>u?Math.hypot(u[0],u[1]):NaN;
const C={id:'chronophotographie',kicker:'Terminale spécialité · Cinématique du point',
title:'Labo : chronophotographie, vecteurs vitesse et accélération',
lead:'Une chronophotographie donne les positions d’un point à intervalles de temps réguliers τ. Construis les vecteurs vitesse et accélération et reconnais chaque type de mouvement.',
legend:'Quadrillage : 1 carreau = 25 cm. Positions relevées par pointage (petite incertitude). Le point sélectionné est entouré.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Chronophotographie : positions successives d’un point avec vecteurs vitesse et accélération',svg:`${Mech.grid(30,10,480,360,24)}<g id="pp"></g><g id="vv"></g><text id="lbl" x="500" y="30" text-anchor="end" class="sm"></text>`,
  init(s){this.s=s;this.k=''},update(){const key=S.mv+S.i+S.sv+S.sa+S.pts.length+(S.pts[0]||[]).join();if(key===this.k)return;this.k=key;
    const P=S.pts;let h=P.map((p,k)=>`<circle cx="${X(p[0]).toFixed(1)}" cy="${Y(p[1]).toFixed(1)}" r="${k===S.i?6:3.5}" style="fill:${k===S.i?'none':'var(--ink)'};stroke:var(--ink);stroke-width:2"/><text x="${(X(p[0])+6).toFixed(0)}" y="${(Y(p[1])-6).toFixed(0)}" class="mu" style="font-size:11px">${k%2===0||k===S.i?'M'+k:''}</text>`).join('');
    this.s.querySelector('#pp').innerHTML=Mech.rep(X(0),Y(0),{lx:500,ly:355})+h;let w='';const sc=S.mv==='circ'?12:20;
    for(let k=1;k<P.length-1;k++){const u=v(k);if(S.sv&&u&&(k===S.i||C.api.tool('tAllv')))w+=Mech.arrow(X(P[k][0]),Y(P[k][1]),X(P[k][0])+u[0]*sc,Y(P[k][1])-u[1]*sc,2);
      const A=a(k);if(S.sa&&A&&(k===S.i||C.api.tool('tAllv')))w+=Mech.arrow(X(P[k][0]),Y(P[k][1]),X(P[k][0])+A[0]*4,Y(P[k][1])-A[1]*4,2,true)}
    this.s.querySelector('#vv').innerHTML=w;this.s.querySelector('#lbl').textContent='τ = '+fr(MV[S.mv].tau*1000,0)+' ms'}},
meters:[{label:'Point sélectionné',fn:()=>'M'+S.i+' · t = '+fr(S.i*MV[S.mv].tau,2)+' s'},{label:'Vitesse v',fn:()=>{const u=v(S.i);return u?fr(nrm(u),2)+' m/s':'—'}},{label:'Accélération a',fn:()=>{const A=a(S.i);return A?fr(nrm(A),1)+' m/s²':'—'}},{label:'Échelle des vecteurs',fn:()=>(S.mv==='circ'?'1 m/s ↔ 12 px':'1 m/s ↔ 20 px')+' · a : 1 m/s² ↔ 4 px'}],
graph:{get xl(){return 't (s)'},get yl(){return {x:'x (m)',y:'y (m)',v:'v (m/s)'}[C.api.gm||'v']},xs:'t',xu:'s',get ys(){return C.api.gm||'v'},
  series:()=>{const gm=C.api.gm||'v',t=MV[S.mv].tau;const p=gm==='v'?S.pts.map((_,k)=>{const u=v(k);return u?[k*t,nrm(u)]:null}).filter(Boolean):S.pts.map((q,k)=>[k*t,gm==='x'?q[0]:q[1]]);return[{pts:p,mode:'both',w:1.2}]},tools:[{id:'tAllv',label:'Vecteurs en tous les points'}],info:()=>''},
note:{cols:['Mouvement','Point','v (m/s)','a (m/s²)'],label:'Noter les valeurs au point sélectionné',row:()=>{const u=v(S.i),A=a(S.i);return[MV[S.mv].n.split(' (')[0],'M'+S.i,u?fr(nrm(u),2):'—',A?fr(nrm(A),1):'—']}},
controls:[
 {legend:'Mouvement',items:[{type:'radio',id:'mv',value:'chute',opts:Object.entries(MV).map(([k,m])=>[k,m.n]),on:x=>{S.mv=x;make()}},{id:'bNew',label:'Nouveau pointage',ghost:true,on:make}]},
 {legend:'Construction',items:[{type:'slider',id:'sI',label:'Point étudié',min:1,max:19,step:1,value:5,fmt:x=>'M'+Math.min(x,MV[S.mv].N-2),on:x=>{S.i=Math.min(x,MV[S.mv].N-2)}},{type:'check',id:'cV',label:'Vecteur vitesse (trait plein)',value:true,on:b=>{S.sv=b}},{type:'check',id:'cA',label:'Vecteur accélération (pointillés)',on:b=>{S.sa=b}}]},
 {legend:'Graphique',items:[{type:'radio',id:'gm',value:'v',opts:[['x','x(t)'],['y','y(t)'],['v','v(t)']],on:x=>{C.api.gm=x;C.api.clearCur()}},{type:'html',html:'<p class="info">v<sub>i</sub> ≈ M<sub>i−1</sub>M<sub>i+1</sub> / (2τ)<br>a<sub>i</sub> ≈ (v<sub>i+1</sub> − v<sub>i−1</sub>) / (2τ)</p>'}]}],
idea:`<div class="card"><h3>Le vecteur vitesse</h3><p class="f">v⃗ = dOM⃗/dt</p><p>Il est tangent à la trajectoire et orienté dans le sens du mouvement. On l’estime par M<sub>i−1</sub>M<sub>i+1</sub>/(2τ).</p></div>
<div class="card"><h3>Le vecteur accélération</h3><p class="f">a⃗ = dv⃗/dt</p><p>Il traduit la variation du vecteur vitesse : de sa valeur, mais aussi de sa direction.</p></div>
<div class="card"><h3>Reconnaître un mouvement</h3><p>Rectiligne uniforme : a⃗ = 0⃗.</p><p>Uniformément accéléré : a⃗ constant.</p><p>Circulaire uniforme : v constante mais a⃗ dirigé vers le centre, a = v²/R.</p></div>`,
obs:['Rectiligne uniforme : points équidistants, aucun vecteur accélération.','Chute libre : l’écart entre deux points augmente, l’accélération reste verticale et vaut environ 9,8 m/s².','Circulaire uniforme : la vitesse garde la même valeur, mais l’accélération pointe vers le centre.','Parabolique : la composante horizontale de la vitesse ne change pas.'],
defis:[
 {q:'Mouvement rectiligne uniforme : quelle est la vitesse du palet ?',u:'m/s',a:1.0,tol:.05,h:'Sélectionne ce mouvement et lis la vitesse en un point quelconque.'},
 {q:'Chute libre : quelle est la valeur de l’accélération ?',u:'m/s²',a:9.81,tol:.06,h:'Active le vecteur accélération et lis sa valeur. Elle est la même en tout point.'},
 {q:'Circulaire uniforme (roue de rayon R = 1,4 m) : quelle est la vitesse du point de la roue ?',u:'m/s',a:4.40,tol:.04,h:'Lis la vitesse : R = 1,4 m et la roue fait un tour en 2,0 s.'},
 {q:'Dans le mouvement circulaire uniforme, le vecteur accélération est…',ch:['nul, car la vitesse est constante','dirigé vers le centre du cercle','tangent à la trajectoire'],a:1,h:'Active « Vecteur accélération » et « Vecteurs en tous les points ».'},
 {q:'Calcule l’accélération du point de la roue (rayon R = 1,4 m) avec a = v²/R.',u:'m/s²',a:13.8,tol:.05,h:'R = 1,4 m.'},
 {q:'Dans le mouvement parabolique, la composante horizontale du vecteur vitesse…',ch:['augmente','diminue','reste constante'],a:2,h:'Trace x(t) : les points sont-ils alignés ?'}],
init(){make()},
cr:{obj:'Ex. : construire les vecteurs vitesse et accélération et identifier la nature de mouvements.',prot:'Méthode de construction des vecteurs, échelles choisies.',exp:'Valeurs de v et a pour chaque mouvement, graphiques x(t), y(t), v(t).',conc:'Classer les mouvements (uniforme, accéléré, circulaire) et justifier.'}};
window.LABCFG=C;
}
