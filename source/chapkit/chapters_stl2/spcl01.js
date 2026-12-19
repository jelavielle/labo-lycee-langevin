{
/* Terminale STL · SPCL · Chapitre 1 · Dosages : pH-métrie, conductimétrie, potentiométrie */
//@include stl2kit.js
//@use A chapters/ch03.js
function pot(p){const pts=[];for(let i=0;i<=200;i++){const v=i/10;const x=v/10;let E;if(x<1){const r=Math.max(1e-4,x)/Math.max(1e-4,1-x);E=.77+.059*Math.log10(r)}else{const r=Math.max(1e-4,x-1);E=1.44+.059*Math.log10(r)}pts.push([v,Math.min(1.6,Math.max(.5,E))])}
 let s=plot(90,60,420,250,[0,20],[.5,1.6],[{pts:pts.slice(0,Math.max(2,Math.round(201*ease(seg(p,0,.6))))),c:ACC}],'V (mL)','E (V)',{tx:[0,5,10,15,20],ty:[.6,.8,1,1.2,1.4]});if(p>.7)s+=T(300,370,'titrage des ions Fe²⁺ par Ce⁴⁺ : saut de potentiel à l’équivalence',{s:15,b:1,c:AI});return s}
const NEW=[
 SF('Potentiel d’électrode : la loi de Nernst','<p>Une électrode plongeant dans une solution contenant un couple Ox/Red prend un <b>potentiel</b> qui dépend des concentrations (à 25 °C) :</p>',[{p:['E = E° + ',{f:['0,059','n']},' log ',{f:['[Ox]','[Red]']}]},'E° : potentiel standard du couple','n : nombre d’électrons échangés']),
 SF('Mesurer un potentiel','<p>On mesure une différence de potentiel entre une <b>électrode de mesure</b> (platine, argent) et une <b>électrode de référence</b> (calomel saturé, Ag/AgCl) de potentiel constant, avec un voltmètre de grande résistance.</p>',['U = E_{mesure} − E_{réf}','électrode au calomel saturé : E_{réf} = 0,244 V']),
 {title:'Titrage potentiométrique',dur:13,html:'<p>Lors d’un titrage d’oxydoréduction, le potentiel varie peu avant et après l’équivalence, et présente un <b>saut</b> à l’équivalence. On repère V<sub>E</sub> par la méthode des tangentes ou de la dérivée, comme en pH-métrie.</p>',frame:pot},
 SF('Choisir la méthode de suivi','<p>pH-métrie : réaction acide-base. Conductimétrie : réaction qui modifie les ions en solution (même sans saut de pH). Potentiométrie : réaction d’oxydoréduction ou de précipitation.</p>',['acide-base : pH-mètre ou conductimètre','oxydoréduction : électrode de platine + référence','précipitation des halogénures : électrode d’argent'])];
window.CHAP=ST2({n:1,f:'spcl',th:'matiere',t:'Dosages : pH-métrie, conductimétrie, potentiométrie',cours:[...CRS(A),...NEW],tabs:A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo')});
}
