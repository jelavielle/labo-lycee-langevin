{
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const grid=()=>{let s='';for(let x=40;x<=560;x+=40)s+=`<line x1="${x}" y1="20" x2="${x}" y2="380" style="stroke:var(--line)"/>`;for(let y=20;y<=380;y+=40)s+=`<line x1="40" y1="${y}" x2="560" y2="${y}" style="stroke:var(--line)"/>`;return s};
const dot=(x,y,lab,big)=>`<circle cx="${x}" cy="${y}" r="${big?7:5}" style="fill:var(--ink)"/>`+(lab?T(x+10,y-8,lab,{a:'start',s:12,c:'var(--mut)'}):'');
const ar=(x1,y1,x2,y2,c)=>arrow(x1,y1,x2,y2,c);
/* trajectoire courbe */
const traj=u=>[80+u*440,320-260*Math.sin(u*Math.PI*.9)*(1-u*.3)];
function slTraj(p){let s=grid();for(let u=0;u<=ease(p);u+=.01){const q=traj(u);s+=`<circle cx="${q[0]}" cy="${q[1]}" r="2" style="fill:var(--acc)"/>`}const q=traj(ease(p));s+=dot(q[0],q[1])+G.rep(40,380,{lx:530,ly:356})+ar(40,380,q[0],q[1],'var(--mut)')+T((40+q[0])/2-14,(380+q[1])/2,'OM⃗',{b:1});return s}
function slVit(p){let s=grid()+G.rep(40,380,{lx:530,ly:356});const u=lerp(.1,.85,p),q=traj(u),q2=traj(u+.01);const dx=(q2[0]-q[0])*9,dy=(q2[1]-q[1])*9;for(let k=0;k<=1;k+=.01){const r=traj(k);s+=`<circle cx="${r[0]}" cy="${r[1]}" r="1.6" style="fill:var(--mut)"/>`}s+=dot(q[0],q[1])+ar(q[0],q[1],q[0]+dx,q[1]+dy,'var(--acc)')+T(q[0]+dx+8,q[1]+dy,'v⃗',{a:'start',b:1,s:18});return s+bubble(330,30,230,'v⃗ tangent à la trajectoire')}
function slAcc(p){let s=grid()+G.rep(40,380,{lx:530,ly:356});const P=[[120,300],[200,250],[290,215],[390,200],[490,210]];P.forEach((q,i)=>s+=dot(q[0],q[1],'M'+i));const v1=[(P[2][0]-P[0][0])*.9,(P[2][1]-P[0][1])*.9],v3=[(P[4][0]-P[2][0])*.9,(P[4][1]-P[2][1])*.9];
  s+=ar(P[1][0],P[1][1],P[1][0]+v1[0],P[1][1]+v1[1])+T(P[1][0]+v1[0],P[1][1]+v1[1]-8,'v⃗₁',{b:1});if(p>.3)s+=ar(P[3][0],P[3][1],P[3][0]+v3[0],P[3][1]+v3[1])+T(P[3][0]+v3[0],P[3][1]+v3[1]-8,'v⃗₃',{b:1});
  if(p>.55){const o=[P[2][0],P[2][1]+60];s+=ar(o[0],o[1],o[0]+v3[0],o[1]+v3[1],'var(--mut)')+ar(o[0],o[1],o[0]+v1[0],o[1]+v1[1],'var(--mut)');if(p>.75)s+=ar(o[0]+v1[0],o[1]+v1[1],o[0]+v3[0],o[1]+v3[1],'var(--ink)')+T(o[0]+(v1[0]+v3[0])/2+10,o[1]+(v1[1]+v3[1])/2+18,'Δv⃗',{b:1})}
  return s+(p>.85?bubble(60,30,320,'a⃗₂ ≈ (v⃗₃ − v⃗₁) / 2τ'):'')}
function slTypes(p){let s='';const k=Math.min(2,Math.floor(p*3)),f=p*3-k;
  if(k===0){s+=G.rep(60,200,{lx:520,ly:70});for(let i=0;i<8;i++)s+=dot(60+i*65,200);for(let i=0;i<8;i++)if(i<f*8)s+=ar(60+i*65,200,110+i*65,200);s+=T(300,120,'rectiligne uniforme : v constante, a⃗ = 0⃗',{b:1,s:17})}
  if(k===1){s+=G.rep(60,200,{lx:520,ly:70});for(let i=0;i<8;i++){const x=60+5*i*i*1.4;s+=dot(x,200);if(i<f*8)s+=ar(x,200,x+10+i*14,200)}s+=T(300,120,'rectiligne accéléré : v augmente, a⃗ dans le sens du mouvement',{b:1,s:16})}
  if(k===2){const c=[300,220],R=130;s+=`<circle cx="${c[0]}" cy="${c[1]}" r="${R}" style="fill:none;stroke:var(--line);stroke-width:2"/>`;for(let i=0;i<8;i++){const a=i*Math.PI/4+f;const x=c[0]+R*Math.cos(a),y=c[1]+R*Math.sin(a);s+=dot(x,y)+ar(x,y,x-60*Math.sin(a),y+60*Math.cos(a))+ar(x,y,x-45*Math.cos(a),y-45*Math.sin(a),'var(--ink)')}{const a=f;s+=G.frenet(c[0]+R*Math.cos(a),c[1]+R*Math.sin(a),a+Math.PI/2,c[0],c[1],{c:'var(--energie)',L:38})}s+=T(300,50,'circulaire uniforme : a⃗ vers le centre, a = v²/R',{b:1,s:16})}return s}
const SL_C=[
 {title:'Référentiel, repère et trajectoire',dur:13,html:`<p>Un <b>référentiel</b> est un objet de référence par rapport auquel on étudie le mouvement d’un système. Il est défini par trois éléments :</p><ol><li>un <b>solide indéformable</b>, qui sert d’origine ;</li><li>un <b>espace</b> repéré par trois axes indépendants les uns des autres ;</li><li>une <b>horloge</b>, pour repérer les dates.</li></ol><p>On y associe un repère d’origine O.</p><p>La position du point M est donnée par le vecteur position OM⃗. L’ensemble des positions successives est la <b>trajectoire</b>.</p>`,frame:slTraj},
 {title:'Le vecteur vitesse',dur:6,html:`<p class="f">v⃗ = dOM⃗/dt</p><p>Il est tangent à la trajectoire, orienté dans le sens du mouvement. Sa norme v s’exprime en m/s.</p>`,frame:slVit},
 {title:'Le vecteur accélération',dur:7,html:`<p class="f">a⃗ = dv⃗/dt</p><p>Sur une chronophotographie, on l’estime par la variation du vecteur vitesse entre deux points encadrants : a⃗₂ ≈ (v⃗₃ − v⃗₁)/(2τ).</p>`,frame:slAcc},
 {title:'Mouvements particuliers',dur:12,html:`<p><b>Rectiligne uniforme</b> : a⃗ = 0⃗.</p><p><b>Rectiligne uniformément accéléré</b> : a⃗ constant.</p><p><b>Circulaire uniforme</b> : v constante mais a⃗ ≠ 0⃗, dirigé vers le centre, a = v²/R.</p>`,frame:slTypes}];

/* animation : pointage vidéo */
function video(t){const ph=Math.min(3,Math.floor(t)),f=Math.min(1,t-ph);let s=`<rect x="30" y="20" width="540" height="360" rx="10" style="fill:var(--soft)"/>`;const tau=.04,g=9.81,P=[];for(let i=0;i<12;i++)P.push([300,40+(g*(i*tau)**2/2)*210]);
  s+=`<rect x="520" y="40" width="10" height="210" style="fill:var(--energie)"/>`+T(500,150,'1,00 m',{a:'end',s:13,b:1})+(ph<3?G.rep(300,40,{ydown:1,lx:150,ly:300,jleft:1}):'');
  if(ph===0){const n=Math.floor(f*12);s+=`<circle cx="300" cy="${P[Math.min(11,n)][1]}" r="12" style="fill:var(--acc)"/>`+bubble(60,330,320,'filmer avec une règle étalon dans le plan')}
  if(ph>=1){const n=ph===1?Math.floor(f*12):12;for(let i=0;i<n;i++)s+=`<path d="M${290} ${P[i][1]}h20M300 ${P[i][1]-10}v20" style="stroke:var(--acc);stroke-width:2"/>`;if(ph===1)s+=bubble(60,330,320,'pointer le centre de la bille image par image')}
  if(ph===2){s+=bubble(60,330,420,'échelle : 1,00 m ↔ 210 px · τ = 0,04 s');const v=[];for(let i=1;i<11;i++)if(i<f*11){const vv=(P[i+1][1]-P[i-1][1])/210/(2*tau);s+=arrow(300,P[i][1],300+vv*14,P[i][1],'var(--ink)')}}
  if(ph===3){const pts=[];for(let i=1;i<11;i++)pts.push([i*tau,(P[i+1][1]-P[i-1][1])/210/(2*tau)]);s=plot(80,40,460,290,[0,.5],[0,5],[{pts:pts.filter((q,i)=>i<f*12),dots:1}],'t (s)','v (m/s)',{tx:[0,.1,.2,.3,.4,.5],ty:[0,1,2,3,4,5]}).svg;if(f>.7)s+=bubble(300,320,230,'droite : a = pente ≈ 9,8 m/s²')}
  return s}
const SL_V=[
 {title:'Filmer le mouvement',dur:5,html:`<p>On filme le mouvement (ici une bille qui tombe) avec une <b>règle étalon</b> placée dans le plan du mouvement, caméra fixe, son axe perpendiculaire au plan du mouvement.</p>`,frame:p=>video(p)},
 {title:'Pointer les positions',dur:6,html:`<p>Dans le logiciel de pointage, on repère image par image la position du centre de l’objet. τ est la durée entre deux images.</p>`,frame:p=>video(1+p)},
 {title:'Construire les vitesses',dur:6,html:`<p>Après l’étalonnage de l’échelle, on calcule v<sub>i</sub> ≈ M<sub>i−1</sub>M<sub>i+1</sub> / (2τ).</p>`,frame:p=>video(2+p)},
 {title:'Exploiter v(t)',dur:6,html:`<p>On trace v(t). Pour une chute libre, c’est une droite : le mouvement est uniformément accéléré, de pente g ≈ 9,8 m/s².</p>`,frame:p=>video(3+p)}];

const chrono=()=>{let s=grid()+G.rep(100,60,{ydown:1,lx:180,ly:316,jleft:1});for(let i=0;i<=8;i++){const y=60+400*4.905*(i*.04)**2;s+=dot(100,y,'M'+i)}s+=T(330,120,'τ = 40 ms',{b:1,s:18})+T(330,150,'échelle : 1 carreau = 10 cm',{s:15});
  const y5=60+400*4.905*(.2)**2,y7=60+400*4.905*(.28)**2;s+=`<line x1="160" y1="${y5}" x2="160" y2="${y7}" style="stroke:var(--acc);stroke-width:3"/>`+T(170,(y5+y7)/2+5,'M₅M₇ = 18,8 cm',{a:'start',b:1,c:'var(--acc-ink)'});return s};
const circ=()=>{let s='';const c=[300,210],R=140;s+=`<circle cx="${c[0]}" cy="${c[1]}" r="${R}" style="fill:none;stroke:var(--line);stroke-width:2"/>`;for(let i=0;i<12;i++){const a=i*Math.PI/6;s+=dot(c[0]+R*Math.cos(a),c[1]+R*Math.sin(a))}s+=G.rep(c[0],c[1],{lx:190,ly:190,nx:190,ny:190})+dot(c[0],c[1]);{const a=-Math.PI/3,x=c[0]+R*Math.cos(a),y=c[1]+R*Math.sin(a);s+=G.frenet(x,y,a+Math.PI/2,c[0],c[1],{c:'var(--energie)'})}return s};
const EXO={kick:'Exercice guidé',vars:()=>{const tau=PICK([.04,.05,.06]),g=RND(9.6,9.8,2);const d=Math.round(12*g*tau*tau*1000)/10;return{tau,g,d,v6:d/100/(2*tau),v2:Math.round(2*g*tau*100)/100,R:PICK([3,4,5,6]),T:PICK([6,8,10,12])}},stages:[
 {title:'Une bille qui tombe',kind:'num',html:v=>`<p>Voici la chronophotographie d’une bille lâchée sans vitesse initiale. τ = ${Math.round(v.tau*1000)} ms. La distance M₅M₇ vaut ${fr(v.d,1)} cm.</p>`,q:'Calcule la vitesse v₆ au point M₆.',u:'m/s',a:v=>v.v6,tol:.03,hints:v=>['v₆ ≈ M₅M₇ / (2τ).','2τ = '+fr(2*v.tau,3)+' s ; M₅M₇ = '+fr(v.d/100,3)+' m.'],frame:chrono},
 {title:'Une seconde vitesse',kind:'num',html:v=>`<p>On a trouvé v₆ = ${fr(v.v6,2)} m/s. De la même façon, on trouve v₂ = ${fr(v.v2,2)} m/s. Rappel : τ = ${fr(v.tau*1000,0)} ms entre deux images.</p>`,q:'Estime l’accélération entre M₂ et M₆.',u:'m/s²',a:v=>(v.v6-v.v2)/(4*v.tau),tol:.04,hints:v=>['a ≈ (v₆ − v₂) / (t₆ − t₂).','t₆ − t₂ = 4τ = '+fr(4*v.tau,2)+' s.'],ok:'Proche de g : c’est une chute (presque) libre.',frame:chrono},
 {title:'La nature du mouvement',kind:'choice',html:`<p>Les points s’écartent de plus en plus et l’accélération est constante.</p>`,q:'Le mouvement de la bille est…',opts:['rectiligne uniforme','rectiligne uniformément accéléré','circulaire uniforme'],a:1,frame:chrono},
 {title:'Un manège',kind:'choice',html:v=>`<p>Un point d’un manège tourne à vitesse constante sur un cercle de rayon ${fr(v.R,1)} m, en ${fr(v.T,1)} s par tour.</p>`,q:'Son vecteur accélération est…',opts:['nul, car la vitesse est constante','dirigé vers le centre du cercle','tangent au cercle'],a:1,why:['La direction de la vitesse change : a⃗ n’est pas nul.','','Une accélération tangentielle changerait la valeur de la vitesse.'],frame:circ},
 {title:'La vitesse du manège',kind:'num',html:v=>`<p>R = ${fr(v.R,1)} m ; un tour en ${fr(v.T,1)} s.</p>`,q:'Calcule v.',u:'m/s',a:v=>2*Math.PI*v.R/v.T,tol:.02,hints:['v = 2πR / T.'],frame:circ},
 {title:'L’accélération du manège',kind:'num',html:v=>`<p>v = ${fr(2*Math.PI*v.R/v.T,2)} m/s ; R = ${fr(v.R,1)} m.</p>`,q:'Calcule a.',u:'m/s²',a:v=>(2*Math.PI*v.R/v.T)**2/v.R,tol:.03,hints:['a = v² / R.'],frame:circ},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer une vitesse sur une chronophotographie.</li><li>Estimer une accélération.</li><li>Reconnaître la nature d’un mouvement.</li><li>Exploiter le mouvement circulaire uniforme.</li></ul></div>`,frame:p=>slTypes(.95)}]};
window.CHAP={num:6,theme:'mouvement',themeName:'Mouvement et interactions',title:'Cinématique du point',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'video',label:'Pointage vidéo',type:'slides',kick:'Animation',slides:SL_V},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Construis les vecteurs vitesse et accélération pour quatre mouvements.',items:[{t:'Chronophotographie',d:'Uniforme, chute libre, circulaire, parabolique.',href:'../labs/chronophotographie.html'}]}]};
}
