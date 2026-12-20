{
/* Terminale STI2D · Chapitre 1 · Puissance et énergie */
//@include sti2kit.js
//@use A chapters_premiere/ch16.js
const NEW=[
 SF('Énergie et puissance','<p>La <b>puissance</b> mesure la vitesse à laquelle l’énergie est transférée ou convertie. Le kilowattheure est l’unité de la facture d’électricité.</p>',['E = P × Δt','E en J, P en W, Δt en s','1 kWh = 1 000 W × 3 600 s = 3,6 × 10⁶ J']),
 SF('Chaîne énergétique et rendement','<p>Un convertisseur reçoit une énergie, en restitue une partie sous forme <b>utile</b> et dissipe le reste (souvent par transfert thermique).</p>',[{p:['η = ',{f:['P_{utile}','P_{reçue}']},' = ',{f:['E_{utile}','E_{reçue}']}]},'η < 1 ; P_{dissipée} = P_{reçue} − P_{utile}']),
 SF('Les enjeux énergétiques','<p>Les sources <b>non renouvelables</b> (fossiles, uranium) s’épuisent ; les sources <b>renouvelables</b> (solaire, éolien, hydraulique) sont intermittentes. Stocker et économiser l’énergie est donc essentiel.</p>',['ordres de grandeur : LED 10 W ; four 2 kW ; voiture 50 kW ; centrale 1 GW'])];
window.CHAP=S2D({n:1,th:'energie',t:'Puissance et énergie',cours:[...NEW,...CRS(A)],tabs:RN(A)});
}
