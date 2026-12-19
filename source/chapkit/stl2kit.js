/* Terminale STL : outils communs (inclus dans chaque chapitre) */
//@include btskit.js
const D=MG.D,box=MG.box;
const ST2=o=>({num:o.n,level:'stl2',fam:o.f,drill:'stl2-'+o.f+o.n,chip:String(o.n),theme:o.th,themeName:'Terminale STL · '+(o.f==='pcm'?'Physique-chimie et mathématiques':'Sciences physiques et chimiques en laboratoire'),title:o.t,tabs:[{id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:o.cours},...(o.tabs||[])]});
const CRS=(C,id)=>STL.sl(C,id||'cours');
const TB=(C,id,o)=>STL.tab(C,id,o);
const has=(C,id)=>C.tabs.some(t=>t.id===id);
/* diapo « formules » rapide */
const SF=(title,html,lines,o={})=>({title,dur:o.dur||12,html,frame:D(lines.map(l=>typeof l==='string'?{p:[l]}:l),{fs:o.fs||20,x:o.x||30})});
