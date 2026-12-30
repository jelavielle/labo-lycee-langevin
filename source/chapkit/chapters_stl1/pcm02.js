{
/* Première STL · PCM · Chapitre 2 · Structure des molécules et interactions */
//@use A chapters_premiere/ch07.js
//@use B chapters_premiere/ch13.js
window.CHAP={num:2,level:'stl1',fam:'pcm',drill:'stl1-pcm2',chip:'2',theme:'matiere',themeName:'Première STL · Physique-chimie et mathématiques',title:'Structure des molécules et interactions',tabs:[
 STL.tab(A,'cours'),
 STL.tab(B,'cours',{id:'cohesion',label:'Interactions et cohésion',kick:'Animation'}),
 STL.tab(A,'exercice'),
 STL.tab(B,'exercice',{id:'exercice2',label:'Exercice : solubilité'}),
 STL.tab(A,'paillasse'),
 STL.tab(B,'paillasse',{id:'extraction',label:'Extraction 🖐'})]};

/* paillasses ajoutées dans les pages sources */
{const C=window.CHAP;{const t=STL.tab(A,'filet');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='filet'))C.tabs.splice(k+1,0,t)}{const t=STL.tab(B,'dissolution');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='dissolution'))C.tabs.splice(k+1,0,t)}}
}
