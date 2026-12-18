{
/* Première STL · PCM · Chapitre 4 · Solvants et solutés */
//@use A chapters_premiere/ch01.js
//@use B chapters_premiere/ch13.js
window.CHAP={num:4,level:'stl1',fam:'pcm',drill:'stl1-pcm4',chip:'4',theme:'matiere',themeName:'Première STL · Physique-chimie et mathématiques',title:'Solvants, solutés et solutions',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:[...STL.sl(A,'cours'),...STL.sl(B,'cours',2,3,4,5)]},
 STL.tab(A,'dissolution',{kick:'Animation'}),
 STL.tab(A,'exercice'),
 STL.tab(B,'exercice',{id:'exercice2',label:'Exercice : dissolution'}),
 STL.tab(A,'paillasse'),
 STL.tab(A,'prelever')]};
}
