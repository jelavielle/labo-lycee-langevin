{
/* Terminale STI2D · Chapitre 11 · Ondes sonores */
//@include sti2kit.js
//@use A chapters_seconde/ch08.js
//@use B chapters_stl1/pcm10.js
window.CHAP=S2D({n:11,th:'ondes',t:'Ondes sonores',cours:[...CRS(A),...CRS(B).filter(s=>/décibel|niveau|intensit|atténu/i.test(s.title||''))],tabs:[...RN(A),...B.tabs.filter(t=>t.id==='decibels'||t.id==='oscillo')]});
}
