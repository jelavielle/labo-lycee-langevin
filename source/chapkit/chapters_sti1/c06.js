{
/* Première STI2D · Chapitre 6 · Énergie interne et transferts thermiques */
//@include sti1kit.js
//@use A chapters/ch13.js
const NEW=[
 SF('Température','<p>La <b>température</b> traduit l’agitation des entités microscopiques : plus elles s’agitent, plus la température est élevée. Au zéro absolu, l’agitation est minimale.</p>',['T (K) = θ (°C) + 273,15','0 K = −273,15 °C']),
 SF('Capacité thermique massique','<p>Pour élever la température d’un corps sans changement d’état, il faut lui transférer une énergie proportionnelle à sa masse et à la variation de température.</p>',['ΔU = m × c × ΔT','c en J·kg⁻¹·K⁻¹ ; eau : c = 4 180 J·kg⁻¹·K⁻¹']),
 SF('Changement d’état','<p>Pendant un changement d’état d’un corps pur, la température reste constante. L’énergie échangée dépend de la masse et de l’<b>énergie massique de changement d’état</b> (chaleur latente).</p>',['Q = m × L','fusion de la glace : L = 334 kJ/kg ; vaporisation de l’eau : L = 2 260 kJ/kg']),
 SF('Les trois modes de transfert','<p><b>Conduction</b> : de proche en proche dans la matière. <b>Convection</b> : par déplacement d’un fluide. <b>Rayonnement</b> : par ondes électromagnétiques, même dans le vide.</p>',['le transfert va toujours du corps chaud vers le corps froid','régime permanent : puissance reçue = puissance perdue'])];
window.CHAP=S1D({n:6,th:'energie',t:'Énergie interne et transferts thermiques',cours:[...NEW,...CRS(A).filter(s=>!/gaz parfait|Mariotte|Résistances en série/i.test(s.title||''))],tabs:RN(A).filter(t=>t.id!=='gaz')});
}
