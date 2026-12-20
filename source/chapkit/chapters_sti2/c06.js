{
/* Terminale STI2D · Chapitre 6 · PFD et forces de frottement */
//@include sti2kit.js
//@use A chapters/ch07.js
//@use B chapters_stl1/pcm08.js
window.CHAP=S2D({n:6,th:'mouvement',t:'Principe fondamental de la dynamique et forces de frottement',cours:[...CRS(A),...CRS(B).filter(s=>/frott|stokes|visc/i.test(s.title||''))],tabs:[...RN(A),...B.tabs.filter(t=>/frott|visc/.test(t.id))]});
}
