{
/* Terminale STL · PCM · Chapitre 6 · Mouvements et interactions */
//@include stl2kit.js
//@use A chapters/ch07.js
//@use B chapters_stl1/pcm08.js
const NEW=[
 SF('Le champ électrostatique','<p>Entre deux plaques parallèles chargées, séparées de d et soumises à la tension U, le <b>champ électrostatique</b> est uniforme :</p>',[{p:['E = ',{f:['U','d']}],n:'E en V/m'},'F⃗ = q E⃗','particule chargée : mouvement analogue à une chute dans un champ de pesanteur uniforme'])];
window.CHAP=ST2({n:6,f:'pcm',th:'mouvement',t:'Mouvements et interactions',cours:[...CRS(A),...NEW],tabs:[...A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo'),TB(B,'frottements'),TB(B,'viscosite')]});
}
