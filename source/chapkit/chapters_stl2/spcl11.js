{
/* Terminale STL · SPCL · Chapitre 11 · Fluides et distillation */
//@include stl2kit.js
//@use A chapters/ch17.js
//@use C chapters_stl1/spcl02.js
function binaire(p){const CE='#c0392b',CR='#1e8449';const X=x=>90+x*420,Y=t=>320-(t-75)/30*250;const te=x=>100-22*x-8*x*(1-x),tr=x=>100-22*x+8*x*(1-x);let s=`<rect x="90" y="70" width="420" height="250" style="fill:var(--card);stroke:var(--line)"/>`;
 for(let k=0;k<=5;k++){const x=k/5;s+=`<line x1="${X(x)}" y1="320" x2="${X(x)}" y2="326" style="stroke:var(--ink)"/>`+T(X(x),342,fr(x,1),{s:12})}
 for(let t=75;t<=105;t+=5){s+=`<line x1="84" y1="${Y(t)}" x2="90" y2="${Y(t)}" style="stroke:var(--ink)"/>`+T(80,Y(t)+4,String(t),{s:12,a:'end'})}
 let d1='',d2='';for(let i=0;i<=50;i++){const x=i/50;d1+=(i?'L':'M')+X(x)+' '+Y(te(x));d2+=(i?'L':'M')+X(x)+' '+Y(tr(x))}
 s+=`<path d="${d1}" style="fill:none;stroke:${CE};stroke-width:3"/>`;if(p>.3)s+=`<path d="${d2}" style="fill:none;stroke:${CR};stroke-width:3"/>`;
 s+=T(300,368,'fraction molaire en éthanol x (0 : eau pure ; 1 : éthanol pur)',{s:13,b:1})+T(95,62,'θ (°C)',{s:13,b:1,a:'start'});
 s+=T(X(.38)-6,Y(te(.38))+22,'courbe d’ébullition',{s:13,b:1,c:CE,a:'end'});if(p>.3)s+=T(X(.55)+8,Y(tr(.55))-12,'courbe de rosée',{s:13,b:1,c:CR,a:'start'});
 if(p>.5)s+=T(X(.25),Y(102.5),'vapeur',{s:15,b:1})+T(X(.72),Y(77),'liquide',{s:15,b:1})+`<line x1="${X(.66)}" y1="${Y(99)}" x2="${X(.5)}" y2="${Y((te(.5)+tr(.5))/2)}" style="stroke:var(--mut)"/><circle cx="${X(.5)}" cy="${Y((te(.5)+tr(.5))/2)}" r="3" style="fill:var(--mut)"/>`+T(X(.66)+4,Y(99)-4,'liquide + vapeur',{s:13,b:1,c:'var(--mut)',a:'start'});
 if(p>.75)s+=T(300,30,'la vapeur est plus riche que le liquide en composé le plus volatil',{s:14,b:1,c:AI});return s}
const NEW=[
 SF('Débit et conservation','<p>Le <b>débit volumique</b> d’un fluide incompressible se conserve le long d’une canalisation :</p>',['D_{v} = S × v (m³/s)','S₁ v₁ = S₂ v₂ : là où la section diminue, la vitesse augmente']),
 SF('La relation de Bernoulli','<p>Pour un fluide parfait incompressible en écoulement permanent, le long d’une ligne de courant :</p>',[{p:['p + ',{f:['1','2']},' ρ v² + ρ g z = constante']},'effet Venturi : là où v augmente, p diminue']),
 SF('Les pompes','<p>Une pompe fournit de l’énergie au fluide. Sa puissance hydraulique et son rendement :</p>',['P_{hydraulique} = D_{v} × Δp',{p:['η = ',{f:['P_{hydraulique}','P_{électrique}']}]}]),
 {title:'Diagramme binaire liquide-vapeur',dur:15,html:'<p>Pour un mélange de deux liquides miscibles, la courbe d’<b>ébullition</b> et la courbe de <b>rosée</b> délimitent les domaines liquide, vapeur et liquide + vapeur. La vapeur qui se forme est plus riche en constituant le plus volatil : c’est le principe de la <b>distillation fractionnée</b>.</p>',frame:binaire}];
window.CHAP=ST2({n:11,f:'spcl',th:'mouvement',t:'Fluides et distillation',cours:[...CRS(A),...NEW.slice(0,3),NEW[3],...CRS(C).filter(s=>/distill/i.test(s.title||''))],tabs:[...A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo')]});
}
