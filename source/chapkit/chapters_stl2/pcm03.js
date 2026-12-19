{
/* Terminale STL · PCM · Chapitre 3 · Oxydoréduction et piles */
//@include stl2kit.js
//@use A chapters/ch09.js
const NEW=[
 SF('Capacité d’une pile','<p>La charge maximale qu’une pile peut débiter est liée à la quantité de matière d’électrons échangés :</p>',[{p:['Q_{max} = n(e⁻) × F'],n:'F = 96 500 C/mol'},'Q = I × Δt','Δt_{max} = Q_{max} ÷ I']),
 SF('Accumulateurs et électrolyse','<p>Un <b>accumulateur</b> est une pile rechargeable : pendant la charge, un générateur impose le sens inverse de la réaction spontanée. C’est une <b>électrolyse</b>, transformation forcée qui consomme de l’énergie électrique.</p>',['décharge : transformation spontanée (pile)','charge : transformation forcée (électrolyse)',{p:['m = ',{f:['I Δt M','n F']}],n:'masse déposée par électrolyse'}])];
window.CHAP=ST2({n:3,f:'pcm',th:'matiere',t:'Oxydoréduction et piles',cours:[...CRS(A),...NEW],tabs:A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo')});
}
