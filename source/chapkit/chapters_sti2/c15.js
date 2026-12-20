{
/* Terminale STI2D · Chapitre 15 · Énergie nucléaire */
//@include sti2kit.js
//@use A chapters/ch04.js
function fis(p){const n=(x,y)=>`<circle cx="${x}" cy="${y}" r="8" style="fill:${MUT}"/>`;let s='';
 if(p<.35){s+=n(60+p/.35*190,200)+`<circle cx="300" cy="200" r="46" style="fill:${C3};opacity:.85"/>`+T(300,206,'U 235',{s:15,b:1,c:'#fff'})}
 else{const q=Math.min(1,(p-.35)/.4);s+=`<circle cx="${300-110*q}" cy="${200-50*q}" r="32" style="fill:${C2};opacity:.9"/><circle cx="${300+110*q}" cy="${200+50*q}" r="30" style="fill:${ACC};opacity:.9"/>`;
  s+=n(300+200*q,200-90*q)+n(300+210*q,200+10*q)+n(300-190*q,200+90*q);
  s+=T(300,50,'1 neutron → 2 noyaux + 2 ou 3 neutrons + énergie',{s:15,b:1,c:AI})}
 if(p>.8)s+=T(300,360,'E = |Δm| × c²',{s:20,b:1});return s}
const NEW=[
 {title:'La fission',dur:12,html:'<p>Un neutron lent casse un noyau lourd (uranium 235) en deux noyaux plus légers. Les neutrons libérés peuvent provoquer d’autres fissions : c’est la <b>réaction en chaîne</b>, contrôlée dans une centrale.</p>',frame:fis},
 SF('Défaut de masse et énergie libérée','<p>La masse des produits est un peu plus faible que celle des réactifs. Cette perte de masse est convertie en énergie (Einstein) :</p>',['E = |Δm| × c²','c = 3,00 × 10⁸ m/s','1 MeV = 1,60 × 10⁻¹³ J']),
 SF('La fusion','<p>Deux noyaux légers (isotopes de l’hydrogène) fusionnent en un noyau plus lourd. C’est la source d’énergie des étoiles ; elle exige des températures de l’ordre de 10⁸ K.</p>',['²H + ³H → ⁴He + ¹n + 17,6 MeV']),
 SF('La centrale nucléaire','<p>L’énergie de fission chauffe l’eau du circuit primaire ; la vapeur du circuit secondaire fait tourner une turbine couplée à un alternateur.</p>',['nucléaire → thermique → mécanique → électrique','rendement global ≈ 33 %'])];
window.CHAP=S2D({n:15,th:'energie',t:'Énergie nucléaire',cours:[...STL.sl(A,'cours',0,1),...NEW],tabs:RN(A)});
}
