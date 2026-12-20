//@include stl2kit.js
const S2D=o=>Object.assign(ST2(Object.assign({f:'c'},o)),{level:'sti2',fam:'c',drill:'sti2-c'+o.n,themeName:'Terminale STI2D'});
const OK=t=>t.id!=='cours'&&t.id!=='labo'&&t.id!=='maths';
const RN=(A,pre)=>A.tabs.filter(OK).map(t=>pre?STL.tab(A,t.id,{id:pre+t.id}):t);
