{
/* Terminale STI2D · Chapitre 7 · Transformation chimique et générateurs électriques */
//@include sti2kit.js
//@use A chapters_stl2/pcm03.js
const NEW=[SF('Piles et accumulateurs','<p>Une <b>pile</b> convertit l’énergie chimique en énergie électrique jusqu’à épuisement d’un réactif. Un <b>accumulateur</b> se recharge : la transformation est forcée en sens inverse (électrolyse).</p>',['capacité : Q = I × Δt (en A·h ou C)','énergie stockée : E = U × Q','1 A·h = 3 600 C'])];
window.CHAP=S2D({n:7,th:'matiere',t:'Transformation chimique et générateurs électriques',cours:[...CRS(A),...NEW],tabs:RN(A)});
}
