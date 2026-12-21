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

/* paillasses ajoutées dans les pages sources */
{const C=window.CHAP;{const t=STL.tab(B,'dissolution',{id:'solide'});let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='solide'))C.tabs.splice(k+1,0,t)}}
}
