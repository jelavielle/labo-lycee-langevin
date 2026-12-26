{
/* Première STI2D · Chapitre 3 · Énergie chimique et combustions */
//@include sti1kit.js
//@use A chapters_premiere/ch12.js
const NEW=[
 SF('Effets thermiques d’une transformation','<p>Une transformation chimique qui <b>libère</b> de l’énergie thermique vers l’extérieur est <b>exothermique</b> ; une transformation qui en <b>absorbe</b> est <b>endothermique</b>.</p>',['combustion : exothermique','dissolution du nitrate d’ammonium : endothermique']),
 SF('Combustibles et familles organiques','<p>Combustibles <b>fossiles</b> (gaz naturel, pétrole, charbon) et <b>agrocarburants</b> (bioéthanol, biodiesel). On reconnaît les alcanes, les alcènes et les alcools.</p>',['alcane : CₙH_{2n+2} (méthane CH₄)','alcène : C=C (éthène C₂H₄)','alcool : groupe –OH (éthanol C₂H₅OH)']),
 SF('Combustion complète ou incomplète','<p>Avec assez de dioxygène, la combustion est <b>complète</b> : elle donne CO₂ et H₂O. En manque de dioxygène, elle est <b>incomplète</b> et produit du monoxyde de carbone CO (toxique) et des suies.</p>',['CH₄ + 2 O₂ → CO₂ + 2 H₂O','2 CH₄ + 3 O₂ → 2 CO + 4 H₂O (incomplète)']),
 SF('Réactif limitant','<p>Le <b>réactif limitant</b> est celui qui est entièrement consommé en premier ; il fixe les quantités de produits formés.</p>',['CH₄ + 2 O₂ → CO₂ + 2 H₂O : n(O₂) < 2 n(CH₄) ⇒ O₂ limitant'])];
window.CHAP=S1D({n:3,th:'matiere',t:'Énergie chimique et combustions',cours:[...CRS(A),...NEW],tabs:RN(A)});
}
