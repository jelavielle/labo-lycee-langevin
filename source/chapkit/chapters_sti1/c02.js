{
/* Première STI2D · Chapitre 2 · L’énergie et ses enjeux */
//@include sti1kit.js
//@use A chapters_bts_src/elec05.js
const NEW=[
 SF('Les formes d’énergie','<p>L’énergie se présente sous plusieurs <b>formes</b> : cinétique, potentielle, chimique, électrique, thermique (interne), rayonnante, nucléaire. Elle ne se crée pas : elle se <b>convertit</b> d’une forme à une autre.</p>',['énergie en joule (J) ; 1 kWh = 3,6 × 10⁶ J']),
 SF('Énergie, puissance et durée','<p>La <b>puissance</b> est l’énergie transférée par unité de temps.</p>',['E = P × Δt','E en J, P en W, Δt en s (ou E en kWh, P en kW, Δt en h)','ordres de grandeur : LED 5 W ; bouilloire 2 kW ; voiture 50 kW ; réacteur nucléaire 1 GW']),
 SF('Chaîne énergétique et rendement','<p>Un <b>convertisseur</b> reçoit de l’énergie, en restitue une partie sous forme utile et dissipe le reste. Pour un système isolé, l’énergie totale se <b>conserve</b>.</p>',[{p:['η = ',{f:['E_{utile}','E_{reçue}']},' = ',{f:['P_{utile}','P_{reçue}']}]},'E_{reçue} = E_{utile} + E_{dissipée} ; 0 < η < 1']),
 SF('Stockage et ressources','<p>Une ressource est dite <b>renouvelable</b> si elle se reconstitue à l’échelle humaine (soleil, vent, eau, biomasse). On <b>stocke</b> l’énergie pour l’utiliser plus tard : batteries, volants d’inertie, supercondensateurs, barrages, hydrogène.</p>',['volant d’inertie : énergie cinétique de rotation','supercondensateur : charge rapide (bus électriques)'])];
window.CHAP=S1D({n:2,th:'energie',t:'L’énergie et ses enjeux',cours:[...NEW,...CRS(A)],tabs:RN(A)});
}
