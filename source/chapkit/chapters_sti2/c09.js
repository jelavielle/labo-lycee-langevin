{
/* Terminale STI2D · Chapitre 9 · Combustion et énergie thermique */
//@include sti2kit.js
//@use A chapters_premiere/ch12.js
const NEW=[SF('PCS et PCI','<p>Le <b>pouvoir calorifique</b> est l’énergie libérée par la combustion complète d’un kilogramme (ou d’un m³) de combustible. Le PCS compte l’énergie récupérée en condensant l’eau formée ; le PCI ne la compte pas.</p>',['Q = m × PCI','PCS > PCI (chaudière à condensation)','méthane : PCI ≈ 50 MJ/kg'])];
window.CHAP=S2D({n:9,th:'matiere',t:'Combustion et énergie thermique',cours:[...CRS(A),...NEW],tabs:RN(A)});
}
