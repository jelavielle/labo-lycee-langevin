//@include stl2kit.js
const S1D=o=>Object.assign(ST2(Object.assign({f:'c'},o)),{level:'sti1',fam:'c',drill:'sti1-c'+o.n,themeName:'Première STI2D'});
const OK=t=>t.id!=='cours'&&t.id!=='labo'&&t.id!=='maths';
const RN=(A,pre)=>A.tabs.filter(OK).map(t=>pre?STL.tab(A,t.id,Object.assign({id:pre+t.id},t.id==='exercice'?{label:'Exercice guidé 2'}:{})):t);
