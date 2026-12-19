{
/* Terminale STL · SPCL · Chapitre 11 · Fluides et distillation */
//@include stl2kit.js
//@use A chapters/ch17.js
//@use C chapters_stl1/spcl02.js
function binaire(p){const X=x=>90+x*420,Y=t=>320-(t-60)/45*250;const eb=x=>100-22*x+.0*x,ro=x=>100-22*Math.pow(x,.45);let s=`<rect x="90" y="70" width="420" height="250" style="fill:var(--card);stroke:var(--line)"/>`;
 let d1='',d2='';for(let i=0;i<=50;i++){const x=i/50;const te=100-22*x-8*x*(1-x),tr=100-22*x+8*x*(1-x);d1+=(i?'L':'M')+X(x)+' '+Y(te);d2+=(i?'L':'M')+X(x)+' '+Y(tr)}s+=`<path d="${d1}" style="fill:none;stroke:${ACC};stroke-width:3"/>`;if(p>.3)s+=`<path d="${d2}" style="fill:none;stroke:${C2};stroke-width:3"/>`;
 s+=T(300,350,'fraction molaire en éthanol x',{s:13,b:1})+T(85,62,'T (°C)',{s:13,b:1,a:'start'})+T(95,Y(100)+5,'100',{s:12,a:'end',c:MUT})+T(505,Y(78)+5,'78',{s:12,a:'start',c:MUT});
 if(p>.5)s+=T(250,150,'vapeur',{s:15,b:1})+T(380,290,'liquide',{s:15,b:1})+T(470,Y(85),'courbe de rosée',{s:12,b:1,c:C2,a:'end'})+T(160,Y(98),'courbe d’ébullition',{s:12,b:1,c:ACC,a:'start'});
 if(p>.75)s+=T(300,30,'la vapeur est plus riche que le liquide en composé le plus volatil',{s:14,b:1,c:AI});return s}
const NEW=[
 SF('Débit et conservation','<p>Le <b>débit volumique</b> d’un fluide incompressible se conserve le long d’une canalisation :</p>',['D_{v} = S × v (m³/s)','S₁ v₁ = S₂ v₂ : là où la section diminue, la vitesse augmente']),
 SF('La relation de Bernoulli','<p>Pour un fluide parfait incompressible en écoulement permanent, le long d’une ligne de courant :</p>',[{p:['p + ',{f:['1','2']},' ρ v² + ρ g z = constante']},'effet Venturi : là où v augmente, p diminue']),
 SF('Les pompes','<p>Une pompe fournit de l’énergie au fluide. Sa puissance hydraulique et son rendement :</p>',['P_{hydraulique} = D_{v} × Δp',{p:['η = ',{f:['P_{hydraulique}','P_{électrique}']}]}]),
 {title:'Diagramme binaire liquide-vapeur',dur:15,html:'<p>Pour un mélange de deux liquides miscibles, la courbe d’<b>ébullition</b> et la courbe de <b>rosée</b> délimitent les domaines liquide, vapeur et liquide + vapeur. La vapeur qui se forme est plus riche en constituant le plus volatil : c’est le principe de la <b>distillation fractionnée</b>.</p>',frame:binaire}];
window.CHAP=ST2({n:11,f:'spcl',th:'mouvement',t:'Fluides et distillation',cours:[...CRS(A),...NEW.slice(0,3),NEW[3],...CRS(C).filter(s=>/distill/i.test(s.title||''))],tabs:[...A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo')]});
}
