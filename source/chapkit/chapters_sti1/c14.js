{
/* Première STI2D · Chapitre 14 · Ondes sonores */
//@include sti1kit.js
//@use A chapters_seconde/ch08.js
//@use B chapters_stl1/pcm10.js
const NEW=[
 SF('Sons et ultrasons','<p>Le son se propage dans un milieu matériel, d’autant plus vite que le milieu est rigide. L’oreille humaine perçoit les fréquences de 20 Hz à 20 kHz ; au-delà, ce sont des <b>ultrasons</b>.</p>',['v(air) ≈ 340 m/s ; v(eau) ≈ 1 500 m/s ; v(acier) ≈ 5 000 m/s']),
 SF('Mesurer une distance par écho','<p>Une salve d’ultrasons se réfléchit sur un obstacle ; on mesure la durée de l’aller-retour (sonar, télémètre, échographie).</p>',[{p:['d = ',{f:['v × Δt','2']}]}]),
 SF('Hauteur et intensité','<p>La <b>fréquence</b> fixe la hauteur du son (grave ou aigu) ; l’<b>amplitude</b> fixe son intensité (faible ou fort). L’intensité sonore est une puissance par unité de surface.</p>',['I = P / S (en W/m²)','L = 10 log(I / I₀) avec I₀ = 10⁻¹² W/m²'])];
window.CHAP=S1D({n:14,th:'ondes',t:'Ondes sonores',cours:[...CRS(A),...NEW,...CRS(B).filter(s=>/décibel|intensit/i.test(s.title||''))],tabs:[...RN(A),...B.tabs.filter(t=>t.id==='decibels'||t.id==='oscillo')]});
}
