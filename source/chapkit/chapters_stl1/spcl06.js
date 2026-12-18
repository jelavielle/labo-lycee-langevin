{
/* Première STL · SPCL · Chapitre 6 · Dosages directs par titrage */
//@use A chapters/ch03.js
//@use B chapters/ch10.js
window.CHAP={num:6,level:'stl1',fam:'spcl',drill:'stl1-spcl6',chip:'6',theme:'matiere',themeName:'Première STL · Sciences physiques et chimiques en laboratoire',title:'Dosages par titrage',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:[...STL.sl(A,'cours'),...STL.sl(B,'cours',3)]},
 STL.tab(A,'burette',{kick:'Animation'}),
 STL.tab(A,'titrage',{kick:'Animation'}),
 STL.tab(A,'exercice'),
 STL.tab(A,'paillasse'),
 STL.tab(A,'labo')]};
}
