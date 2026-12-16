{
const {fr,sig,sci,linfit,num}=Lab;
const GM=4*Math.PI*Math.PI;
const PL=[['Mercure',.387,.206],['Vénus',.723,.007],['Terre',1,.017],['Mars',1.524,.093],['Jupiter',5.20,.049],['Comète (modèle)',3,.75]];
const S={a:1,e:.017,name:'Terre',x:0,y:0,vx:0,vy:0,t:0,run:true,trail:[],marks:[],lastAng:0,T:null,laps:0,lapT0:0,sect:false};
function reset(){const a=S.a,e=S.e;S.x=a*(1-e);S.y=0;S.vx=0;S.vy=Math.sqrt(GM*(1+e)/(a*(1-e)));S.t=0;S.trail=[];S.marks=[[S.x,S.y]];S.T=null;S.lastAng=0;S.laps=0;S.lapT0=0;S.yPrev=0;C.api&&C.api.clearCur()}
function stepSim(h){const n=40,d=h/n;for(let i=0;i<n;i++){let r=Math.hypot(S.x,S.y),ax=-GM*S.x/r**3,ay=-GM*S.y/r**3;S.vx+=ax*d/2;S.vy+=ay*d/2;S.x+=S.vx*d;S.y+=S.vy*d;r=Math.hypot(S.x,S.y);ax=-GM*S.x/r**3;ay=-GM*S.y/r**3;S.vx+=ax*d/2;S.vy+=ay*d/2;
  const tp=S.t;S.t+=d;const Tth=S.a**1.5;if(S.marks.length<13&&Math.floor(S.t/(Tth/12))>Math.floor(tp/(Tth/12)))S.marks.push([S.x,S.y]);
  if(S.yPrev<0&&S.y>=0&&S.x>0){S.T=S.t-(S.lapT0||0);S.lapT0=S.t;S.laps++}S.yPrev=S.y}}
const C={id:'kepler',kicker:'Terminale spécialité · Mouvement dans un champ de gravitation',
title:'Labo : les lois de Kepler',
lead:'Lance une planète autour du Soleil : vérifie qu’elle balaie des aires égales en des durées égales, mesure sa période et retrouve la troisième loi de Kepler, puis la masse du Soleil.',
legend:'Simulation newtonienne (attraction gravitationnelle du Soleil seul). Unités : unité astronomique (ua) et année. Le Soleil occupe un foyer de l’ellipse.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Orbite elliptique d’une planète autour du Soleil avec secteurs d’aires égales',svg:`<g id="sec"></g><path id="orb" style="fill:none;stroke:var(--mut);stroke-width:1.2;stroke-dasharray:4 4"/><path id="trl" style="fill:none;stroke:var(--ink);stroke-width:2"/>
<circle id="sun" r="11" style="fill:var(--ink)"/><circle id="pl" r="6" class="w" style="fill:var(--bg)"/><g id="vec"></g><text id="nm" x="16" y="28" class="sm"></text><text id="sc" x="524" y="390" text-anchor="end" class="mu"></text>`,
  init(s){this.s=s},update(dt){const s=this.s,T=S.a**1.5;if(S.run){stepSim(dt*T/8);S.trail.push([S.x,S.y]);if(S.trail.length>900)S.trail.shift()}
    const a=S.a,e=S.e,b=a*Math.sqrt(1-e*e),k=Math.min(240/a,170/b),cx=270+a*e*k*0,ox=270+a*e*k,P=(x,y)=>[(ox+x*k).toFixed(1),(200-y*k).toFixed(1)];
    s.querySelector('#sun').setAttribute('cx',ox);s.querySelector('#sun').setAttribute('cy',200);
    s.querySelector('#orb').setAttribute('d',`M${P(a*(1-e),0)} A${a*k} ${b*k} 0 1 0 ${P(-a*(1+e),0)} A${a*k} ${b*k} 0 1 0 ${P(a*(1-e),0)}`);
    s.querySelector('#trl').setAttribute('d',S.trail.length?'M'+S.trail.map(p=>P(p[0],p[1]).join(' ')).join('L'):'');
    const q=P(S.x,S.y);s.querySelector('#pl').setAttribute('cx',q[0]);s.querySelector('#pl').setAttribute('cy',q[1]);
    let sc='';if(S.sect&&S.marks.length>1){for(let i=0;i<S.marks.length-1;i++){if(i%2)continue;const A=S.marks[i],B=S.marks[i+1];const pts=[];for(let j=0;j<=10;j++){const th1=Math.atan2(A[1],A[0]),th2=Math.atan2(B[1],B[0]);let th=th1+((th2-th1+2*Math.PI)%(2*Math.PI))*j/10;const r=a*(1-e*e)/(1+e*Math.cos(th));pts.push(P(r*Math.cos(th),r*Math.sin(th)).join(' '))}sc+=`<path d="M${ox} 200L${pts.join('L')}z" style="fill:var(--mut);opacity:.35"/>`}}
    s.querySelector('#sec').innerHTML=sc;
    let v='';if(C.api.tool('tV')){const vs=Math.hypot(S.vx,S.vy);v+=Mech.arrow(+q[0],+q[1],+q[0]+S.vx/vs*Math.min(80,vs*6),+q[1]-S.vy/vs*Math.min(80,vs*6),2)}
    if(C.api.tool('tF')){const r=Math.hypot(S.x,S.y);v+=Mech.arrow(+q[0],+q[1],+q[0]-S.x/r*40,+q[1]+S.y/r*40,2,true)}s.querySelector('#vec').innerHTML=v;
    s.querySelector('#nm').textContent=S.name+' · a = '+fr(a,3)+' ua · e = '+fr(e,3);s.querySelector('#sc').textContent='t = '+fr(S.t,2)+' an(s)'}},
meters:[{label:'Temps écoulé',fn:()=>fr(S.t,3)+' an'},{label:'Période mesurée T',fn:()=>S.T?fr(S.T,3)+' an':'orbite en cours…'},{label:'Distance au Soleil r',fn:()=>fr(Math.hypot(S.x,S.y),3)+' ua'},{label:'Vitesse v',fn:()=>fr(Math.hypot(S.vx,S.vy)*4.74,1)+' km/s'}],
graph:{get xl(){return 'a³ (ua³)'},yl:'T² (an²)',xs:'a³',xu:'ua³',ys:'T²',yu:'an²',
  series:()=>{const p=C.api.notes().map(n=>[num(n[1])**3,num(n[3])**2]).filter(q=>isFinite(q[0])&&isFinite(q[1]));const s=[{pts:p.length?p:[[0,NaN]],mode:'dots'}];if(C.api.tool('tFit')&&p.length>=2){const f=linfit(p,true),xm=Math.max(...p.map(q=>q[0]));s.push({pts:[[0,0],[xm,f.a*xm]],light:true,cursor:false})}return s},
  tools:[{id:'tFit',label:'Modéliser T² = k a³'},{id:'tV',label:'Vecteur vitesse'},{id:'tF',label:'Force de gravitation'}],
  info:()=>{const p=C.api.notes().map(n=>[num(n[1])**3,num(n[3])**2]).filter(q=>isFinite(q[0])&&isFinite(q[1]));if(!C.api.tool('tFit')||p.length<2)return'Note la période de plusieurs planètes pour tracer T² en fonction de a³.';const f=linfit(p,true);return'T² / a³ = '+fr(f.a,3)+' an²/ua³'}},
note:{cols:['Objet','a (ua)','e','T mesurée (an)'],label:'Noter la période mesurée',row:()=>S.T?[S.name,fr(S.a,3),fr(S.e,3),fr(S.T,3)]:'Attends qu’une orbite complète soit faite.'},
controls:[
 {legend:'Choisir un objet',items:[{type:'radio',id:'obj',value:'2',opts:PL.map((p,i)=>[String(i),p[0]+' (a = '+fr(p[1],3)+' ua)']),on:v=>{const p=PL[+v];S.name=p[0];S.a=p[1];S.e=p[2];document.getElementById('sa').value=S.a;document.getElementById('se').value=S.e;reset()}}]},
 {legend:'Orbite libre',items:[{type:'slider',id:'sa',label:'Demi-grand axe a',min:.3,max:6,step:.01,value:1,fmt:v=>fr(v,2)+' ua',on:v=>{S.a=v;S.name='Objet libre';reset()}},{type:'slider',id:'se',label:'Excentricité e',min:0,max:.85,step:.01,value:.017,fmt:v=>fr(v,2),on:v=>{S.e=v;S.name='Objet libre';reset()}},{type:'check',id:'cS',label:'Secteurs balayés en T/12 (2ᵉ loi)',on:b=>{S.sect=b}},{id:'bP',label:'Pause / reprise',on:()=>{S.run=!S.run},pressed:()=>!S.run}]},
 {legend:'Données',items:[{type:'html',html:'<p class="info">1 ua = 1,496×10¹¹ m · 1 an = 3,156×10⁷ s<br>G = 6,67×10⁻¹¹ N·m²·kg⁻²</p><p class="info">Terre : M<sub>T</sub> = 5,97×10²⁴ kg, R<sub>T</sub> = 6 371 km<br>Jour sidéral : 86 164 s</p>'}]}],
idea:`<div class="card"><h3>Première loi</h3><p>L’orbite d’une planète est une ellipse dont le Soleil occupe l’un des foyers.</p><p class="small">Excentricité e = 0 : cercle ; plus e est grande, plus l’ellipse est aplatie.</p></div>
<div class="card"><h3>Deuxième loi : loi des aires</h3><p>Le segment Soleil-planète balaie des aires égales pendant des durées égales.</p><p>La planète va donc plus vite près du Soleil (périhélie).</p></div>
<div class="card"><h3>Troisième loi</h3><p class="f">T² / a³ = 4π² / (G M<sub>Soleil</sub>)</p><p>Le rapport est le même pour toutes les planètes du Système solaire.</p><p class="small">Pour un mouvement circulaire : v = √(GM/r).</p></div>`,
obs:['Avec la comète, les secteurs sont très allongés loin du Soleil et très courts près de lui : leurs aires restent égales.','La planète accélère en s’approchant du Soleil.','La force de gravitation est toujours dirigée vers le Soleil.','T² en fonction de a³ donne une droite passant par l’origine, de pente 1 an²/ua³.'],
defis:[
 {q:'Mesure la période de Mars.',u:'an',a:1.88,tol:.02,h:'Choisis Mars et attends une orbite complète.'},
 {q:'Où la planète va-t-elle le plus vite ?',ch:['Loin du Soleil (aphélie)','Près du Soleil (périhélie)','Sa vitesse est constante'],a:1,h:'Choisis la comète et observe la vitesse, ou les secteurs d’aires égales.'},
 {q:'Note les périodes de quatre planètes et donne la valeur de T²/a³.',u:'an²/ua³',a:1.0,tol:.03,h:'Trace T² en fonction de a³ et modélise par une droite passant par l’origine.'},
 {q:'Déduis-en la masse du Soleil (en ×10³⁰ kg). Données : G = 6,67×10⁻¹¹ SI ; 1 ua = 1,496×10¹¹ m ; 1 an = 3,156×10⁷ s.',u:'×10³⁰ kg',a:1.99,tol:.03,h:'M = 4π² a³ / (G T²) avec a = 1,496×10¹¹ m et T = 3,156×10⁷ s pour la Terre.'},
 {q:'À quelle altitude doit être un satellite géostationnaire (T = 86 164 s) ? Données : G = 6,67×10⁻¹¹ SI ; M<sub>T</sub> = 5,97×10²⁴ kg ; R<sub>T</sub> = 6 371 km.',u:'km',a:35790,tol:.01,h:'Applique la 3ᵉ loi autour de la Terre : r³ = G M<sub>T</sub> T² / (4π²), puis retire le rayon terrestre.'}],
init(){reset()},
cr:{obj:'Ex. : vérifier les trois lois de Kepler et déterminer la masse du Soleil.',prot:'Objets étudiés, mesure des périodes, construction des secteurs.',exp:'Observation des aires, tableau (a, T), courbe T² = f(a³), calcul de M_Soleil.',conc:'Les lois de Kepler sont-elles vérifiées ? Application aux satellites terrestres.'}};
window.LABCFG=C;
}
