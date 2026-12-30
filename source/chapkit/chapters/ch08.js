{
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const stars=()=>{let s='<rect width="600" height="420" style="fill:var(--card)"/>';for(let i=0;i<40;i++)s+=`<circle cx="${(i*137)%600}" cy="${(i*89)%420}" r="1.2" style="fill:var(--mut);opacity:.5"/>`;return s};
/* position képlérienne : anomalie moyenne M -> (x,y) */
function kep(M,a,e){let E=M;for(let i=0;i<20;i++)E=E-(E-e*Math.sin(E)-M)/(1-e*Math.cos(E));return[a*(Math.cos(E)-e),a*Math.sqrt(1-e*e)*Math.sin(E)]}
function orbit(p,e,mode){let s=stars();const a=200,b=a*Math.sqrt(1-e*e),cx=300,cy=210,fx=cx+a*e;s+=`<ellipse cx="${cx}" cy="${cy}" rx="${a}" ry="${b}" style="fill:none;stroke:var(--line);stroke-width:2"/>`;
  const P=M=>{const q=kep(M,a,e);return[cx+q[0]+a*e*0+a*e,cy-q[1]]};
  const Mn=p*2*Math.PI*(mode==='areas'?1:1.5);
  if(mode==='areas'){for(let k=0;k<3;k++){const m0=[0,2.6,4.6][k],m1=Math.min(Mn,m0+.5);if(m1<=m0)continue;const pts=[];for(let j=0;j<=24;j++){const q=P(m0+(m1-m0)*j/24);pts.push(q.map(v=>v.toFixed(1)).join(' '))}s+=`<path d="M${fx} ${cy}L${pts.join('L')}z" style="fill:var(--acc);opacity:.45"/>`;if(Mn>=m0+.5){const c=P(m0+.25);s+=T(fx+(c[0]-fx)*.62,cy+(c[1]-cy)*.62+5,'Δt',{b:1,s:13})}}
    const qq=P(Mn);s+=`<line x1="${fx}" y1="${cy}" x2="${qq[0]}" y2="${qq[1]}" style="stroke:var(--ink);stroke-width:1.5;stroke-dasharray:5 4"/>`;if(p>.84)s+=bubble(150,370,300,'trois aires égales, balayées en des durées égales Δt')}
  const q=P(Mn);s+=`<circle cx="${fx}" cy="${cy}" r="16" style="fill:var(--energie)"/>`+`<circle cx="${q[0]}" cy="${q[1]}" r="9" style="fill:var(--mouvement)"/>`;
  if(mode==='foci'){s+=`<circle cx="${cx-a*e}" cy="${cy}" r="4" style="fill:var(--mut)"/>`+T(fx,cy+36,'Soleil (foyer)',{b:1,s:13})+T(cx-a*e,cy+22,'autre foyer',{s:12,c:'var(--mut)'})}
  if(mode==='force'){const dx=fx-q[0],dy=cy-q[1],r=Math.hypot(dx,dy),rp=a*(1-e),L=Math.max(9,95*(rp/r)**2);s+=arrow(q[0],q[1],q[0]+dx/r*L,q[1]+dy/r*L,'var(--ink)')+T(q[0]+dx/r*L/2+(dy/r)*16,q[1]+dy/r*L/2-(dx/r)*16+5,'F⃗',{b:1})}return s}
function third(p,ex){if(ex!==undefined)p=1;const PL=[['Mercure',.387,.241],['Vénus',.723,.615],['Terre',1,1],['Mars',1.524,1.881],['Jupiter',5.2,11.86]];const pts=PL.filter((q,i)=>p>i*.15&&!(ex&&q[0]===ex.pl)).map(q=>[q[1]**3,q[2]**2]);const P=plot(80,40,460,290,[0,150],[0,150],[{pts,dots:1}],'a³ (ua³)','T² (an²)',{tx:[0,50,100,150],ty:[0,50,100,150]});let s=P.svg;
  if(p>.8&&(ex===undefined||ex.solved))s+=`<line x1="${P.X(0)}" y1="${P.Y(0)}" x2="${P.X(150)}" y2="${P.Y(150)}" style="stroke:var(--acc);stroke-width:3"/>`+bubble(120,60,260,'T²/a³ identique pour toutes');return s}
function circ(p){let s=stars();const c=[300,210],R=150;s+=`<circle cx="${c[0]}" cy="${c[1]}" r="60" style="fill:var(--mouvement);opacity:.8"/>`+T(300,215,'Terre',{b:1,c:'#fff'})+`<circle cx="${c[0]}" cy="${c[1]}" r="${R}" style="fill:none;stroke:var(--line);stroke-width:2;stroke-dasharray:6 5"/>`;
  const a=p*Math.PI*2,x=c[0]+R*Math.cos(a),y=c[1]-R*Math.sin(a);s+=`<rect x="${x-10}" y="${y-6}" width="20" height="12" style="fill:var(--ink)"/><rect x="${x-24}" y="${y-3}" width="12" height="6" style="fill:var(--energie)"/><rect x="${x+12}" y="${y-3}" width="12" height="6" style="fill:var(--energie)"/>`;
  s+=arrow(x,y,x-70*Math.sin(a),y-70*Math.cos(a),'var(--acc)')+T(x-80*Math.sin(a),y-80*Math.cos(a),'v⃗',{b:1})+arrow(x,y,x+(c[0]-x)*.35,y+(c[1]-y)*.35,'var(--ink)')+T(x+(c[0]-x)*.45,y+(c[1]-y)*.45,'a⃗',{b:1})+G.frenet(x,y,Math.atan2(-Math.cos(a),-Math.sin(a)),c[0],c[1],{c:'var(--energie)',L:40});return s}
const SL_C=[
 {title:'Première loi : les orbites sont des ellipses',dur:8,html:`<p>Dans le référentiel héliocentrique, l’orbite d’une planète est une <b>ellipse</b> dont le Soleil occupe l’un des foyers.</p><p class="small">Les orbites des planètes sont presque circulaires ; celles des comètes très allongées.</p>`,frame:p=>orbit(p,.5,'foci')},
 {title:'Deuxième loi : la loi des aires',dur:9,html:`<p>Le segment Soleil-planète balaie des <b>aires égales pendant des durées égales</b>.</p><p>Conséquence : la planète va plus vite près du Soleil.</p>`,frame:p=>orbit(p,.55,'areas')},
 {title:'Troisième loi : la loi des périodes',dur:8,html:`<p class="f">T² / a³ = constante</p><p>Le rapport est le même pour toutes les planètes du Système solaire (a : demi-grand axe).</p>`,frame:third},
 {title:'Le satellite en orbite circulaire',dur:8,html:`<p><b>Système</b> : le satellite, de masse m. <b>Référentiel</b> : géocentrique, supposé galiléen.</p><p>Il n’est soumis qu’à la force de gravitation exercée par la Terre, dirigée vers son centre :</p><p class="f">F = \\frac{G M m}{R²}</p><p>On étudie le mouvement dans le repère de Frenet (u⃗<sub>t</sub> ; u⃗<sub>n</sub>).</p>`,frame:circ},
 {title:'La vitesse du satellite',dur:14,html:`<p>On applique la 2ᵉ loi de Newton, puis on projette dans le repère de Frenet.</p><ul><li>Selon u⃗<sub>t</sub> : dv/dt = 0, la valeur de la vitesse est constante : le mouvement est <b>circulaire uniforme</b>.</li><li>Selon u⃗<sub>n</sub> : v²/R = GM/R².</li></ul><p class="f">v = √(\\frac{G M}{R})</p><p class="small">La vitesse ne dépend pas de la masse du satellite.</p>`,frame:p=>MK.deriv([
   {p:'m a⃗ = F⃗',n:'2ᵉ loi de Newton'},
   {p:'m a⃗ = \\frac{G M m}{R²} u⃗_{n}',n:'la force est dirigée vers le centre'},
   {p:'a⃗ = \\frac{G M}{R²} u⃗_{n}',n:'on simplifie par m'},
   {p:'a_{t} = \\frac{dv}{dt} = 0',n:'v constante : mouvement uniforme'},
   {p:'a_{n} = \\frac{v²}{R} = \\frac{G M}{R²}',n:'accélération normale',h:68},
   {p:'v = √(\\frac{G M}{R})',n:'on multiplie par R, racine carrée'}],p,{y:52})},
 {title:'Démontrer la troisième loi de Kepler',dur:14,html:`<p>Pendant une période T, le satellite parcourt une fois le cercle, de longueur 2πR, à la vitesse v.</p><p>On élève T au carré et on remplace v² par son expression GM/R :</p><p class="f">T² / R³ = 4π² / (G M)</p><p>Ce rapport ne dépend que de la masse M de l’astre attracteur : il est <b>le même pour tous ses satellites</b>. C’est la 3ᵉ loi de Kepler.</p>`,frame:p=>MK.deriv([
   {p:'T = \\frac{2π R}{v}',n:'longueur du cercle / vitesse'},
   {p:'T² = \\frac{4π² R²}{v²}',n:'on élève au carré'},
   {p:'v² = \\frac{G M}{R}',n:'vitesse établie à l’étape précédente'},
   {p:'T² = 4π² R² × \\frac{R}{G M} = \\frac{4π² R³}{G M}',n:'on remplace v²'},
   {p:'\\frac{T²}{R³} = \\frac{4π²}{G M}',n:'3ᵉ loi de Kepler'}],p,{y:62})}];
function speed(p){const a=200,e=.5;let s=orbit(p,e,'force');const q=kep(p*2*Math.PI*1.5,a,e);const r=Math.hypot(q[0],q[1]),rp=a*(1-e);s+=bubble(8,10,160,'R = '+fr(r/a,2)+' a')+bubble(8,54,160,'F = '+fr((rp/r)**2,2)+' F_{max}');return s}
const SL_A=[
 {title:'La force de gravitation',dur:7,html:`<p>La force exercée par le Soleil est toujours dirigée vers lui ; sa valeur vaut :</p><p class="f">F = \\frac{G M m}{R²}</p><p>Elle varie comme 1/R² : quand la distance double, la force est divisée par 4. Plus la planète est proche du Soleil, plus la force est grande.</p>`,frame:speed},
 {title:'Satellite en orbite circulaire',dur:7,html:`<p>La vitesse est constante en valeur, mais sa direction change : l’accélération pointe vers le centre de la Terre.</p>`,frame:circ}];
const EXO={kick:'Exercice guidé',vars:()=>{const pl=PICK([['Mars',1.52],['Jupiter',5.20],['Saturne',9.54],['Vénus',0.723],['Mercure',0.387],['Cérès',2.77]]),h=PICK([350,400,420,500,550,700,800]);return{pl:pl[0],a:pl[1],h}},stages:[
 {title:'La loi des aires',kind:'choice',html:`<p>Une comète a une orbite très allongée autour du Soleil.</p>`,q:'Où va-t-elle le plus vite ?',opts:['Au plus loin du Soleil','Au plus près du Soleil','Sa vitesse est constante'],a:1,frame:p=>orbit(.8,.55,'areas')},
 {title:v=>v.pl,kind:'num',html:v=>`<p>Pour la Terre : a = 1,00 ua et T = 1,00 an. ${v.pl} a un demi-grand axe a = ${fr(v.a,v.a<1?3:2)} ua.</p>`,q:v=>`Calcule la période de révolution de ${v.pl}.`,u:'an',a:v=>v.a**1.5,tol:.02,hints:v=>['T²/a³ est le même pour la Terre et '+v.pl+'.','T = a<sup>3/2</sup> avec a en ua et T en années.'],frame:(p,c,v)=>third(1,{solved:!!p,pl:v.pl})},
 {title:'Un satellite en orbite basse',kind:'num',html:v=>`<p>Un satellite est en orbite circulaire à ${v.h} km d’altitude : R = ${(6371+v.h).toLocaleString('fr-FR')} km. G M<sub>T</sub> = 3,99×10¹⁴ m³·s⁻².</p>`,q:'Calcule sa vitesse (en km/s).',u:'km/s',a:v=>Math.sqrt(3.99e14/((6371+v.h)*1e3))/1000,tol:.02,hints:['v = √(G M<sub>T</sub> / R), avec R en mètres.'],frame:p=>circ(.3)},
 {title:'Sa période',kind:'num',html:v=>`<p>v = ${fr(Math.sqrt(3.99e14/((6371+v.h)*1e3))/1000,2)} km/s ; R = ${(6371+v.h).toLocaleString('fr-FR')} km.</p>`,q:'Calcule la durée d’un tour (en minutes).',u:'min',a:v=>2*Math.PI*(6371+v.h)*1e3/Math.sqrt(3.99e14/((6371+v.h)*1e3))/60,tol:.02,hints:['T = 2πR / v.'],frame:p=>circ(.6)},
 {title:'Le satellite géostationnaire',kind:'choice',html:`<p>Un satellite géostationnaire reste toujours au-dessus du même point de l’équateur.</p>`,q:'Sa période de révolution est…',opts:['1 heure','environ 24 h (un jour sidéral : 23 h 56 min)','1 an'],a:1,frame:p=>circ(.9)},
 {title:'Son altitude',kind:'num',html:`<p>T = 86 164 s ; G M<sub>T</sub> = 3,99×10¹⁴ m³·s⁻² ; R<sub>T</sub> = 6 371 km.</p>`,q:'Calcule son altitude (en km).',u:'km',a:35800,tol:.01,hints:['R³ = G M<sub>T</sub> T² / (4π²).','Altitude = R − R<sub>T</sub>.'],frame:p=>circ(.2)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Énoncer et utiliser les trois lois de Kepler.</li><li>Calculer la vitesse et la période d’un satellite.</li><li>Déterminer l’altitude d’un satellite géostationnaire.</li></ul></div>`,frame:p=>third(1)}]};
window.CHAP={num:8,theme:'mouvement',themeName:'Mouvement et interactions',title:'Lois de Kepler',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'grav',label:'Gravitation en action',type:'slides',kick:'Animation',slides:SL_A},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Lance des planètes, mesure leurs périodes, retrouve la masse du Soleil.',items:[{t:'Orbites et lois de Kepler',d:'Loi des aires, T² = k a³, satellites.',href:'../labs/kepler.html'}]}]};
}
