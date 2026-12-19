{
/* Terminale STL · PCM · Chapitre 7 · Énergie mécanique */
//@include stl2kit.js
//@use A chapters_premiere/ch11.js
const NEW=[
 SF('Puissance et rendement','<p>La <b>puissance</b> est l’énergie transférée par unité de temps. Le <b>rendement</b> d’un convertisseur compare l’énergie utile à l’énergie reçue.</p>',[{p:['P = ',{f:['W','Δt']}],n:'en watts'},'P = F × v (force constante, colinéaire)',{p:['η = ',{f:['W_{utile}','W_{reçue}']}]}]),
 SF('Énergie mécanique non conservée','<p>Quand des frottements agissent, l’énergie mécanique diminue : la variation d’énergie mécanique est égale au travail des forces non conservatives.</p>',['ΔE_{m} = W(f⃗) < 0','l’énergie perdue est transférée sous forme thermique'])];
window.CHAP=ST2({n:7,f:'pcm',th:'energie',t:'Énergie mécanique',cours:[...CRS(A),...NEW],tabs:A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo')});
}
