{
/* Première STI2D · Chapitre 13 · Notion d’onde */
//@include sti1kit.js
//@use A chapters_premiere/ch09.js
const NEW=[
 SF('Ondes mécaniques et électromagnétiques','<p>Une onde <b>mécanique</b> a besoin d’un milieu matériel (son, vague, onde sismique) ; une onde <b>électromagnétique</b> se propage aussi dans le vide (lumière, ondes radio). Une onde transporte de l’énergie, sans transport de matière.</p>',['onde transversale : la perturbation est perpendiculaire à la propagation','onde longitudinale : la perturbation est parallèle (son)']),
 SF('Ondes et information','<p>Une onde peut porter une <b>information</b> : on <b>module</b> son amplitude ou sa fréquence. À la rencontre d’un obstacle, une onde peut être <b>transmise</b>, <b>réfléchie</b> ou <b>absorbée</b>.</p>',['radio AM : modulation d’amplitude ; FM : modulation de fréquence','wifi, téléphonie mobile : ondes électromagnétiques'])];
window.CHAP=S1D({n:13,th:'ondes',t:'Notion d’onde',cours:[...NEW,...CRS(A)],tabs:RN(A)});
}
