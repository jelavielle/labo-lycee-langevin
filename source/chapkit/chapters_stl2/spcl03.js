{
/* Terminale STL · SPCL · Chapitre 3 · Synthèses, chimie verte et spectroscopies */
//@include stl2kit.js
//@include mecakit.js
//@use A chapters/ch12.js
//@use B chapters_stl1/spcl04.js
//@use C chapters_stl1/spcl02.js
function rmn(p){const pk=[[1.2,3,3],[2.0,3,1],[4.1,2,4]];let s=`<line x1="60" y1="300" x2="540" y2="300" style="stroke:${INK};stroke-width:1.6"/>`;const X=d=>540-d/5*480;[0,1,2,3,4,5].forEach(d=>{s+=T(X(d),322,String(d),{s:12,c:MUT})});s+=T(300,350,'δ (ppm)',{s:13,b:1});
 pk.forEach(([d,h,m],i)=>{if(p<i*.25)return;for(let k=0;k<m;k++){const bin=[1,3,3,1].slice(0,m);const hh=m===1?120:[40,120,120,40][k]*(m===4?1:m===3?[.5,1,.5][k]/[40,120,120][k]*120:1);const x=X(d)+(k-(m-1)/2)*7;s+=`<line x1="${x}" y1="300" x2="${x}" y2="${300-(m===1?110:m===3?[55,110,55][k]:[35,105,105,35][k])*h/3}" style="stroke:${ACC};stroke-width:2"/>`}s+=T(X(d),300-120*h/3-10,['triplet 3H','singulet 3H','quadruplet 2H'][i],{s:12,b:1,c:AI})});
 if(p>.8)s+=T(300,40,'éthanoate d’éthyle : CH₃−COO−CH₂−CH₃',{s:15,b:1});return s}
const NEW=[
 SF('Chimie verte','<p>Les 12 principes de la chimie verte visent à limiter déchets, dangers et énergie. Indicateurs : <b>rendement</b>, <b>économie d’atomes</b>, facteur environnemental.</p>',[{p:['économie d’atomes = ',{f:['M(produit)','Σ M(réactifs)']}]},'solvants moins toxiques, catalyseurs, chauffage par micro-ondes']),
 SF('Spectroscopie UV-visible','<p>Une espèce absorbe dans l’UV-visible si elle possède des doubles liaisons <b>conjuguées</b>. Plus la conjugaison est étendue, plus λ<sub>max</sub> est grande : au-delà de 400 nm, l’espèce est colorée.</p>',['loi de Beer-Lambert : A = ε ℓ c','couleur perçue : complémentaire de la couleur absorbée']),
 {title:'Spectroscopie de RMN du proton',dur:16,html:'<p>Chaque groupe de protons équivalents donne un signal :</p><ul><li>son <b>déplacement chimique</b> δ renseigne sur l’environnement (proche d’un O : δ élevé) ;</li><li>son <b>intégration</b> donne le nombre de protons ;</li><li>sa <b>multiplicité</b> suit la règle des n + 1 : n protons voisins donnent n + 1 pics.</li></ul>',frame:rmn}];
window.CHAP=ST2({n:3,f:'spcl',th:'matiere',t:'Synthèses, chimie verte et spectroscopies',cours:[...CRS(C),...NEW],tabs:[TB(A,'synthese'),MECASL.esterTab,TB(C,'ester'),TB(B,'ir'),TB(C,'exercice2')]});
}
