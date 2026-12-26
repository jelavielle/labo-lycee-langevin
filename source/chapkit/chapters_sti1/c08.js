{
/* Première STI2D · Chapitre 8 · Énergie mécanique */
//@include sti1kit.js
//@use A chapters_premiere/ch11.js
const NEW=[
 SF('Travail d’une force constante','<p>Une force constante dont le point d’application se déplace de A à B effectue un <b>travail</b>. Il est moteur s’il est positif, résistant s’il est négatif.</p>',['W_{AB}(F⃗) = F⃗ · AB⃗ = F × AB × cos α','W en joule (J)']),
 SF('Puissance moyenne','<p>La puissance moyenne d’une force est le travail qu’elle fournit par unité de temps.</p>',[{p:['P = ',{f:['W','Δt']}]},'P en watt (W)']),
 SF('Énergies potentielles','<p>Un solide possède une énergie potentielle de pesanteur liée à son altitude ; un ressort déformé stocke une énergie potentielle élastique.</p>',['E_{pp} = m × g × z','E_{pe} = ½ × k × (ℓ − ℓ₀)²']),
 SF('Conservation et dissipation','<p>L’énergie mécanique est la somme des énergies cinétique et potentielles. Sans frottement, elle se conserve ; avec frottements, elle diminue et l’énergie perdue est dissipée en énergie thermique.</p>',['E_m = E_c + E_p ; E_c = ½ m v²','ΔE_m = W(forces de frottement) < 0'])];
window.CHAP=S1D({n:8,th:'mouvement',t:'Énergie mécanique',cours:[...CRS(A),...NEW],tabs:RN(A)});
}
