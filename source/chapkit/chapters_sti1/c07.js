{
/* Première STI2D · Chapitre 7 · Mouvements et forces */
//@include sti1kit.js
//@use A chapters_premiere/ch10.js
//@use B chapters_seconde/ch04.js
const NEW=[
 SF('Vitesse moyenne et vitesse instantanée','<p>On étudie un solide en <b>translation</b> par le mouvement de son centre de masse, dans un <b>référentiel</b> choisi.</p>',[{p:['vitesse moyenne : v = ',{f:['d','Δt']}]},{p:['vitesse instantanée : v(t) = ',{f:['dx','dt']},' ; accélération : a(t) = ',{f:['dv','dt']}]}]),
 SF('Les forces usuelles','<p>Le <b>poids</b> est vertical vers le bas ; la <b>réaction</b> d’un support lui est perpendiculaire sans frottement ; la <b>force élastique</b> d’un ressort s’oppose à sa déformation ; les <b>frottements fluides</b> s’opposent au mouvement.</p>',['P = m × g (g = 9,81 N/kg)','F = k × |ℓ − ℓ₀|'])];
window.CHAP=S1D({n:7,th:'mouvement',t:'Mouvements et forces',cours:[...CRS(A),...NEW,...CRS(B)],tabs:[...RN(A),...RN(B,"b")]});
}
