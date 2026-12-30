{
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');const g=9.81;
const ground=`<rect x="0" y="360" width="600" height="60" style="fill:var(--soft)"/><line x1="0" y1="360" x2="600" y2="360" style="stroke:var(--line);stroke-width:2"/>`;
const ball=(x,y)=>`<circle cx="${x}" cy="${y}" r="11" style="fill:var(--acc);stroke:var(--ink);stroke-width:2"/>`;
function newton(p){let s=ground+G.rep(60,340,{lx:80,ly:80})+`<rect x="230" y="290" width="140" height="70" rx="8" style="fill:var(--acc);opacity:.85"/>`+T(300,332,'système',{b:1,c:'#fff'});const k=ease(seg(p,.1,.5));
  s+=arrow(300,325,300,325+80*k,'var(--ink)')+T(312,410,'P⃗',{b:1})+arrow(300,290,300,290-80*k,'var(--ink)')+T(312,205,'R⃗',{b:1});if(p>.5)s+=arrow(370,325,370+lerp(0,120,seg(p,.5,.8)),325,'var(--mouvement)')+T(500,320,'F⃗ (traction)',{b:1});
  if(p>.8)s+=bubble(80,40,440,'Σ F⃗ = m a⃗ : a⃗ a le sens de la force résultante');return s}
function freefall(p,v0=12,al=55,bare){let s=ground+G.rep(60,360,{lx:520,ly:bare?100:330});const ca=Math.cos(al*Math.PI/180),sa=Math.sin(al*Math.PI/180),T0=2*v0*sa/g,k=22;const X=x=>60+x*k,Y=y=>360-y*k;
  for(let i=0;i<=Math.floor(p*12);i++){const t=T0*i/12,x=v0*ca*t,y=v0*sa*t-g*t*t/2;s+=ball(X(x),Y(y)).replace('r="11"','r="7"');if(i%2===0){s+=arrow(X(x),Y(y),X(x)+v0*ca*3,Y(y)-(v0*sa-g*t)*3,'var(--ink)');s+=arrow(X(x),Y(y),X(x),Y(y)+g*3,'var(--mouvement)')}}
  if(bare)return s;if(p>.9)s+=bubble(320,40,240,'a⃗ = g⃗ partout');s+=T(500,400,'v⃗ (noir), g⃗ (bleu)',{s:13,c:'var(--mut)'});return s}
function eqs(p){const L=['a_x = 0  ;  a_y = −g','v_x = v₀ cos α  ;  v_y = −g t + v₀ sin α','x = v₀ cos α · t','y = −½ g t² + v₀ sin α · t','y = −g x² / (2 v₀² cos²α) + x tan α'];let s='';L.forEach((l,i)=>{if(p>i*.18)s+=`<rect x="60" y="${40+i*66}" width="480" height="50" rx="12" style="fill:var(--acc-soft)"/>`+T(300,72+i*66,l,{b:1,s:18})});return s}
function plates(p){let s=G.rep(120,200,{lx:400,ly:105,u:30})+`<rect x="120" y="70" width="360" height="12" style="fill:var(--ink)"/><rect x="120" y="320" width="360" height="12" style="fill:var(--ink)"/>`+T(500,82,'+',{s:28,b:1})+T(500,336,'−',{s:28,b:1});for(let i=0;i<6;i++)s+=arrow(150+i*60,90,150+i*60,310,'var(--line)');s+=T(560,200,'E⃗',{b:1,s:20});
  const k=ease(p);const x=lerp(40,560,k),xx=Math.max(0,Math.min(1,(x-120)/360)),y=x<120?200:x<480?200-90*xx*xx:200-90-180*(x-480)/360;s+=ball(x,y).replace('var(--acc)','var(--mouvement)');s+=T(x,y+5,'−',{b:1,c:'#fff'});
  if(p>.6)s+=bubble(60,350,480,'électron : F⃗ = q E⃗ opposée à E⃗, dévié vers la plaque +');return s}
const SL_C=[
 {title:'La deuxième loi de Newton',dur:7,html:`<p>Dans un référentiel galiléen, la somme des forces appliquées à un système est égale au produit de sa masse par son accélération :</p><p class="f">Σ F⃗ = m a⃗</p><p>Méthode : système, référentiel, bilan des forces, projection.</p>`,frame:newton},
 {title:'Le mouvement dans le champ de pesanteur',dur:8,html:`<p>Si le poids est la seule force (frottements négligés) : m a⃗ = m g⃗, donc <b>a⃗ = g⃗</b>.</p><p>Le mouvement ne dépend pas de la masse. La trajectoire est une parabole (une droite verticale si v⃗₀ est vertical).</p>`,frame:p=>freefall(p)},
 {title:'Les équations horaires',dur:9,html:`<p>On intègre a⃗ deux fois, en utilisant les conditions initiales (v₀, α, départ à l’origine).</p><p>Horizontalement, le mouvement est uniforme ; verticalement, uniformément accéléré.</p>`,frame:eqs},
 {title:'Le champ électrique uniforme',dur:7,html:`<p>Entre deux plaques parallèles sous la tension U : E = U / d, de la plaque + vers la plaque −.</p><p class="f">F⃗ = q E⃗ ⇒ a⃗ = q E⃗ / m</p><p>Le poids est négligeable devant la force électrique : une particule entrant avec une vitesse perpendiculaire à E⃗ a un mouvement parabolique, comme dans le champ de pesanteur.</p>`,frame:plates}];

/* animation : établir l’équation de la trajectoire pas à pas */
function demo(t){const ph=Math.min(3,Math.floor(t)),f=Math.min(1,t-ph);let s='';const B=(y,txt,on)=>on?`<rect x="40" y="${y}" width="520" height="48" rx="12" style="fill:var(--acc-soft)"/>`+T(300,y+31,txt,{b:1,s:17}):'';
  if(ph===0){s+=B(40,'Système : ballon · Référentiel terrestre (supposé galiléen)',f>.1)+B(100,'Bilan : poids P⃗ = m g⃗ (frottements négligés)',f>.4)+B(160,'2ᵉ loi : m a⃗ = m g⃗  ⇒  a⃗ = g⃗',f>.7)}
  if(ph===1){s+=B(40,'a⃗ = g⃗ : a_x = 0 ; a_y = −g',f>.1)+B(100,'v_x = cte = v₀ cos α',f>.35)+B(160,'v_y = −g t + v₀ sin α',f>.6)+B(220,'(on intègre et on utilise v⃗(0) = v⃗₀)',f>.8)}
  if(ph===2){s+=B(40,'x(t) = v₀ cos α · t',f>.1)+B(100,'y(t) = −½ g t² + v₀ sin α · t',f>.4)+B(160,'(on intègre et on utilise OM⃗(0) = 0⃗)',f>.7)}
  if(ph===3){s+=B(40,'t = x / (v₀ cos α)',f>.1)+B(100,'on remplace dans y(t) :',f>.35)+B(160,'y = −g x² / (2 v₀² cos²α) + x tan α',f>.6)+B(220,'parabole tournée vers le bas',f>.85)}
  return s+freefall(Math.min(1,t/4),12,55,true).replace(ground,'')}
const SL_D=[
 {title:'Appliquer la deuxième loi',dur:6,html:`<p>On précise le système et le référentiel, on fait le bilan des forces et on applique la 2ᵉ loi de Newton.</p>`,frame:p=>demo(p)},
 {title:'Trouver les coordonnées de v⃗',dur:7,html:`<p>v⃗ est une primitive de a⃗. Les constantes sont fixées par la vitesse initiale.</p>`,frame:p=>demo(1+p)},
 {title:'Trouver les équations horaires',dur:6,html:`<p>OM⃗ est une primitive de v⃗. Les constantes sont fixées par la position initiale.</p>`,frame:p=>demo(2+p)},
 {title:'Éliminer le temps',dur:7,html:`<p>On exprime t en fonction de x et on remplace dans y(t) : on obtient l’équation de la trajectoire.</p>`,frame:p=>demo(3+p)}];

const tirFrame=(p,c,v)=>{let s=ground+G.rep(60,360,{lx:520,ly:330});const v0=v?v.v0:10,al=v?v.al:45,ca=Math.cos(al*Math.PI/180),sa=Math.sin(al*Math.PI/180),T0=2*v0*sa/g,k=Math.min(40,480/(v0*v0*Math.sin(2*al*Math.PI/180)/g),290/(v0*v0*sa*sa/(2*g)));const X=x=>60+x*k,Y=y=>360-y*k;let d='';for(let i=0;i<=40;i++){const t=T0*i/40;d+=(i?'L':'M')+X(v0*ca*t)+' '+Y(v0*sa*t-g*t*t/2)}s+=`<path d="${d}" style="fill:none;stroke:var(--acc);stroke-width:3"/>`+arrow(60,360,60+ca*80,360-sa*80,'var(--ink)')+T(130,300,'v₀ = '+fr(v0,1)+' m/s, α = '+al+'°',{a:'start',b:1});return s};
const EXO={kick:'Exercice guidé',vars:()=>({v0:PICK([8,9,10,11,12]),al:PICK([30,40,45,50,60])}),stages:[
 {title:'Un ballon de basket',kind:'choice',html:v=>`<p>Un ballon est lancé avec v₀ = ${v.v0} m/s sous un angle α = ${v.al}°. On néglige les frottements de l’air.</p>`,q:'Quelle(s) force(s) agi(ssen)t sur le ballon pendant le vol ?',opts:['Le poids et la force de lancer','Le poids seulement','Aucune force'],a:1,why:['La force de lancer n’agit plus une fois le ballon lâché.','','Le ballon retombe : une force agit.'],frame:tirFrame},
 {title:'L’accélération',kind:'choice',html:`<p>On applique la 2ᵉ loi de Newton.</p>`,q:'Le vecteur accélération du ballon est…',opts:['nul','égal à g⃗ : vertical, vers le bas, de valeur 9,81 m/s²','dirigé selon la vitesse'],a:1,frame:tirFrame},
 {title:'La vitesse horizontale',kind:'num',html:v=>`<p>v₀ = ${v.v0} m/s ; α = ${v.al}°. a<sub>x</sub> = 0, donc v<sub>x</sub> reste égale à sa valeur initiale.</p>`,q:'Calcule v<sub>x</sub>.',u:'m/s',a:v=>v.v0*Math.cos(v.al*Math.PI/180),tol:.02,hints:['v<sub>x</sub> = v₀ cos α.'],frame:tirFrame},
 {title:'La durée du vol',kind:'num',html:v=>`<p>y(t) = −½ g t² + v₀ sin α · t, avec v₀ = ${v.v0} m/s, α = ${v.al}° et g = 9,81 m/s².</p>`,q:'Au bout de combien de temps le ballon retombe-t-il à sa hauteur de départ ?',u:'s',a:v=>2*v.v0*Math.sin(v.al*Math.PI/180)/9.81,tol:.03,hints:['y = 0 pour t = 0 ou t = 2 v₀ sin α / g.'],frame:tirFrame},
 {title:'La portée',kind:'num',html:v=>`<p>Le ballon retombe au bout de ${fr(2*v.v0*Math.sin(v.al*Math.PI/180)/9.81,2)} s ; v<sub>x</sub> = ${fr(v.v0*Math.cos(v.al*Math.PI/180),2)} m/s.</p>`,q:'Quelle distance horizontale a-t-il parcourue ?',u:'m',a:v=>v.v0**2*Math.sin(2*v.al*Math.PI/180)/9.81,tol:.03,hints:['x = v<sub>x</sub> × t.'],frame:tirFrame},
 {title:'La hauteur maximale',kind:'num',html:v=>`<p>Au sommet, v<sub>y</sub> = 0. Données : v₀ = ${v.v0} m/s ; α = ${v.al}° ; g = 9,81 m/s².</p>`,q:'Quelle hauteur maximale le ballon atteint-il ?',u:'m',a:v=>(v.v0*Math.sin(v.al*Math.PI/180))**2/(2*9.81),tol:.03,hints:v=>['v<sub>y</sub> = 0 pour t = v₀ sin α / g = '+fr(v.v0*Math.sin(v.al*Math.PI/180)/9.81,2)+' s.','h = (v₀ sin α)² / (2g).'],frame:tirFrame},
 {title:'Et un électron ?',kind:'choice',html:`<p>Un électron entre horizontalement entre deux plaques chargées (champ E⃗ uniforme, vertical vers le bas).</p>`,q:'Sa trajectoire entre les plaques est…',opts:['rectiligne','parabolique, déviée vers le haut (vers la plaque +)','parabolique, déviée vers le bas'],a:1,why:['Une force constante perpendiculaire à v⃗₀ courbe la trajectoire.','','q < 0 : la force est opposée à E⃗.'],frame:p=>plates(.9)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Faire un bilan des forces et appliquer la 2ᵉ loi de Newton.</li><li>Établir les équations horaires d’un projectile.</li><li>Calculer durée de vol, portée et hauteur maximale.</li><li>Transposer au cas d’une particule chargée.</li></ul></div>`,frame:tirFrame}]};
window.CHAP={num:7,theme:'mouvement',themeName:'Mouvement et interactions',title:'Forces et champ uniforme',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'demo',label:'Établir les équations',type:'slides',kick:'Animation',slides:SL_D},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'labo',label:'Labos libres',type:'labs',kick:'Labos libres',title:'Expérimente librement',html:'Trois situations à explorer toi-même.',items:[{t:'Plan incliné',d:'Deuxième loi de Newton, frottements.',href:'../labs/plan-incline.html'},{t:'Tir parabolique',d:'Équations horaires, portée, flèche.',href:'../labs/tir-parabolique.html'},{t:'Particule chargée',d:'Accélération et déviation dans un champ électrique.',href:'../labs/particule-chargee.html'}]}]};
}
