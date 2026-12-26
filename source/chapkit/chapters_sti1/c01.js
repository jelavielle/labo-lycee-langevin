{
/* Première STI2D · Chapitre 1 · Mesure et incertitudes */
//@include sti1kit.js
//@use A chapters_bts/c00.js
//@use B chapters_stl1/pcm01.js
const NEW=[
 SF('Justesse et fidélité','<p>Des mesures répétées se <b>dispersent</b>. Une série est <b>fidèle</b> si les valeurs sont resserrées, <b>juste</b> si leur moyenne est proche de la valeur de référence.</p>',['incertitude de type A : u(x) = σ / √n','moyenne x̄ = (x₁ + x₂ + … + xₙ) / n']),
 SF('Écrire et valider un résultat','<p>On écrit la valeur avec un nombre de chiffres significatifs adapté à l’incertitude-type, puis on la compare à la valeur de référence.</p>',['x = x̄ ; u(x) avec l’unité','écart normalisé : z = |x̄ − x_{ref}| / u(x)','z ≤ 2 : résultat compatible'])];
window.CHAP=S1D({n:1,th:'mouvement',t:'Mesure et incertitudes',cours:[...CRS(A),...NEW,...CRS(B)],tabs:[...RN(A),...RN(B,"b")]});
}
