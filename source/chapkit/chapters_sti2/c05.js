{
/* Terminale STI2D · Chapitre 5 · Énergie mécanique et rotation */
//@include sti2kit.js
//@use A chapters_premiere/ch11.js
function roue(p){const a=p*Math.PI*4,cx=300,cy=200,R=120,x=cx+R*Math.cos(a),y=cy-R*Math.sin(a);
 let s=`<circle cx="${cx}" cy="${cy}" r="${R}" style="fill:var(--soft);stroke:${INK};stroke-width:2"/><circle cx="${cx}" cy="${cy}" r="5" style="fill:${INK}"/><line x1="${cx}" y1="${cy}" x2="${x}" y2="${y}" style="stroke:${MUT};stroke-width:2"/>`;
 const vx=-Math.sin(a)*70,vy=-Math.cos(a)*70;s+=arrow(x,y,x+vx,y+vy,ACC)+`<circle cx="${x}" cy="${y}" r="7" style="fill:${C3}"/>`+T(cx+R*0.5*Math.cos(a)+14,cy-R*0.5*Math.sin(a),'R',{s:14,b:1});
 s+=T(300,30,'v = R × ω',{s:20,b:1,c:AI})+T(300,370,'ω en rad/s ; ω = 2π × n (n en tr/s)',{s:14,c:MUT});return s}
const NEW=[
 {title:'Vitesse angulaire',dur:12,html:'<p>Dans une rotation, tous les points tournent du même angle par seconde : c’est la <b>vitesse angulaire</b> ω. Un point situé à la distance R de l’axe a une vitesse v = R ω.</p>',frame:roue},
 SF('Énergie cinétique de rotation','<p>Un solide qui tourne stocke une énergie qui dépend de son <b>moment d’inertie</b> J (en kg·m²) : la masse loin de l’axe compte davantage.</p>',[{p:['E_{c} = ',{f:['1','2']},' × J × ω²']},'volant d’inertie : stockage d’énergie mécanique']),
 SF('Couple et puissance','<p>Un moteur exerce un <b>couple</b> C (en N·m). La puissance mécanique transmise à l’arbre vaut :</p>',['P = C × ω','C = 20 N·m, ω = 150 rad/s ⇒ P = 3 kW'])];
window.CHAP=S2D({n:5,th:'mouvement',t:'Énergie mécanique et rotation',cours:[...CRS(A),...NEW],tabs:RN(A)});
}
