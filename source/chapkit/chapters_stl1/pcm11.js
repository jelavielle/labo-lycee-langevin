{
/* Première STL · PCM · Chapitre 11 · Ondes électromagnétiques */
//@use A chapters_premiere/ch05.js
window.CHAP={num:11,level:'stl1',fam:'pcm',drill:'stl1-pcm11',chip:'11',theme:'ondes',themeName:'Première STL · Physique-chimie et mathématiques',title:'Ondes électromagnétiques et photons',tabs:A.tabs.map(t=>({...t}))};

/* paillasses ajoutées dans les pages sources */
{const C=window.CHAP;{const t=STL.tab(A,'led');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='led'))C.tabs.splice(k+1,0,t)}}
}
