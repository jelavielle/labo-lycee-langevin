{
/* Terminale STL · PCM · Chapitre 8 · Énergie chimique */
//@include stl2kit.js
//@use A chapters_premiere/ch12.js
//@use B chapters/ch13.js
function hess(p){let s='';const y={r:90,i:300,p:190};s+=BK.box(40,y.r-25,150,50,'réactifs','')+BK.box(410,y.p-25,150,50,'produits','')+BK.box(220,y.i-25,160,50,'atomes séparés','');
 if(p>.3)s+=arrow(190,y.r+10,250,y.i-25,C3)+T(170,200,'Σ E(liaisons rompues)',{s:13,b:1,c:C3,a:'end'});if(p>.5)s+=arrow(350,y.i-25,450,y.p+25,C2)+T(450,270,'− Σ E(liaisons formées)',{s:13,b:1,c:C2,a:'start'});if(p>.7)s+=arrow(190,y.r,410,y.p,ACC)+T(300,120,'Δ_{r}H',{s:16,b:1,c:ACC});
 if(p>.85)s+=T(300,380,'loi de Hess : Δ_{r}H ne dépend pas du chemin suivi',{s:15,b:1,c:AI});return s}
const NEW=[
 SF('Changements d’état','<p>Un changement d’état à pression constante s’accompagne d’un transfert thermique proportionnel à la masse :</p>',[{p:['Q = m × L'],n:'L : énergie massique de changement d’état (J/kg)'},'fusion, vaporisation : L > 0 (reçu)','solidification, liquéfaction : Q < 0 (cédé)']),
 SF('Enthalpie de réaction','<p>À pression constante, le transfert thermique d’une transformation est sa variation d’<b>enthalpie</b> ΔH. Δ<sub>r</sub>H < 0 : réaction exothermique ; Δ<sub>r</sub>H > 0 : endothermique.</p>',['Q_{p} = ΔH = ξ × Δ_{r}H','Δ_{r}H en kJ/mol']),
 {title:'Énergies de liaison et loi de Hess',dur:14,html:'<p>On estime Δ<sub>r</sub>H en passant par les atomes séparés : on rompt toutes les liaisons des réactifs, puis on forme celles des produits.</p><p class="f">Δ_{r}H ≈ ΣE_{rompues} − ΣE_{formées}</p>',frame:hess},
 SF('Pouvoir calorifique','<p>Le <b>pouvoir calorifique</b> d’un combustible est l’énergie libérée par la combustion complète d’un kilogramme (ou d’un litre) de combustible.</p>',[{p:['PC = ',{f:['|Δ_{r}H|','M']}],n:'en kJ/kg'},'méthane : 50 MJ/kg ; éthanol : 30 MJ/kg'])];
window.CHAP=ST2({n:8,f:'pcm',th:'energie',t:'Énergie chimique',cours:[...CRS(A),...NEW],tabs:[...A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo'),TB(B,'calo',{label:'Calorimétrie 🖐'})]});
}
