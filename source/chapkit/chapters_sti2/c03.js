{
/* Terminale STI2D · Chapitre 3 · Changements d'état et transferts thermiques */
//@include sti2kit.js
//@use A chapters_stl2/pcm08.js
const NEW=[SF('La pompe à chaleur','<p>Un fluide frigorigène s’évapore en prélevant de l’énergie à l’extérieur, puis se condense en la cédant à l’intérieur. Les changements d’état transportent l’énergie.</p>',['évaporation : Q = m × L_{vap} reçue','condensation : Q = m × L_{vap} cédée',{p:['COP = ',{f:['Q_{cédée}','W']}]}])];
window.CHAP=S2D({n:3,th:'energie',t:'Changements d’état et transferts thermiques',cours:[...CRS(A),...NEW],tabs:RN(A)});
}
