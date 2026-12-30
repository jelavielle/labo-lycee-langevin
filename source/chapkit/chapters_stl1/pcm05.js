{
/* Première STL · PCM · Chapitre 5 · Acides et bases */
//@use A chapters/ch01.js
//@use B chapters/ch10.js
const {t:T,ease,seg}=G;const plot=(...a)=>G.plot(...a).svg;
function tampon(p){const k=ease(seg(p,0,.7));const n=Math.max(2,Math.round(60*k));const eau=[],tam=[];for(let i=0;i<=n;i++){const v=i/60*10;eau.push([v,Math.min(7,7-Math.log10(1+v*40)*1.6)]);tam.push([v,4.8-Math.log10((1+v*.02)/(1-v*.02))])}
  let s=plot(80,50,440,270,[0,10],[2,8],[{pts:eau,c:'var(--mouvement)',label:'eau pure'},{pts:tam,c:'var(--acc)',label:'solution tampon'}],'volume d’acide ajouté (mL)','pH',{tx:[0,2,4,6,8,10],ty:[2,4,6,8]});
  if(p>.8)s+=G.t(300,385,'le pH d’une solution tampon varie très peu',{s:16,b:1,c:'var(--acc-ink)'});return s}
const TAMP={title:'Les solutions tampons',dur:11,html:`<p>Une <b>solution tampon</b> contient un acide faible et sa base conjuguée en quantités voisines : son pH reste proche du pK<sub>A</sub>.</p><p>Son pH varie peu par ajout modéré d’acide, de base, ou par dilution. Exemples : le sang (pH ≈ 7,4), les solutions d’étalonnage du pH-mètre.</p>`,frame:tampon};
window.CHAP={num:5,level:'stl1',fam:'pcm',drill:'stl1-pcm5',chip:'5',theme:'matiere',themeName:'Première STL · Physique-chimie et mathématiques',title:'Acides et bases',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:[...STL.sl(A,'cours'),...STL.sl(B,'cours',0,1,2),TAMP]},
 STL.tab(A,'ph',{kick:'Animation'}),
 STL.tab(A,'exercice'),
 STL.tab(B,'exercice',{id:'exercice2',label:'Exercice : prédominance'}),
 STL.tab(A,'paillasse'),
 STL.tab(B,'paillasse',{id:'pki',label:'Indicateur coloré 🖐'}),
 STL.tab(A,'labo')]};
}
