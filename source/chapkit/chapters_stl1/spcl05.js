{
/* Première STL · SPCL · Chapitre 5 · Dosages par étalonnage */
//@use A chapters/ch02.js
//@use B chapters_premiere/ch02.js
window.CHAP={num:5,level:'stl1',fam:'spcl',drill:'stl1-spcl5',chip:'5',theme:'matiere',themeName:'Première STL · Sciences physiques et chimiques en laboratoire',title:'Dosages par étalonnage',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:STL.sl(A,'cours',0,1,2,5)},
 STL.tab(B,'dosage',{kick:'Animation'}),
 STL.tab(A,'gamme',{kick:'Animation'}),
 STL.tab(A,'spectro',{kick:'Animation'}),
 STL.tab(A,'exercice'),
 STL.tab(A,'paillasse'),
 STL.tab(A,'labo')]};
}
