{
/* Première STI2D · Chapitre 10 · Matériaux et organisation de la matière */
//@include sti1kit.js
//@use A chapters_premiere/ch07.js
const EXO={id:'exercice',label:'Exercice guidé',type:'exo',kick:'Exercice',vars:()=>({}),stages:[
 {title:'Familles de matériaux',kind:'choice',html:`<p>Une raquette de tennis est faite de fibres de carbone noyées dans une résine.</p>`,q:'À quelle famille appartient ce matériau ?',opts:['composite','métallique','minéral'],a:0},
 {title:'Choisir un matériau',kind:'choice',html:`<p>Le cahier des charges d’un câble électrique impose une âme très bonne conductrice et une gaine isolante.</p>`,q:'Quel couple convient ?',opts:['âme en cuivre, gaine en PVC','âme en verre, gaine en aluminium','âme en bois, gaine en cuivre'],a:0},
 {title:'Schéma de Lewis de l’eau',kind:'num',html:`<p>Dans la molécule d’eau H₂O, l’atome d’oxygène forme deux liaisons simples.</p>`,q:'Combien de doublets non liants porte l’atome d’oxygène ?',u:'',a:()=>2,tol:.001,hints:['L’oxygène a 6 électrons de valence.','2 électrons sont engagés dans les liaisons : il en reste 4, soit 2 doublets.']},
 {title:'Le dioxyde de carbone',kind:'choice',html:`<p>Dans CO₂, l’atome de carbone est lié aux deux atomes d’oxygène.</p>`,q:'Quelles liaisons ?',opts:['deux liaisons doubles C=O','deux liaisons simples C–O','une liaison triple et une simple'],a:0},
 {title:'Groupes caractéristiques',kind:'choice',html:`<p>L’acide éthanoïque (vinaigre) a pour formule CH₃–COOH.</p>`,q:'Quel groupe caractéristique porte-t-il ?',opts:['carboxyle –COOH (acide carboxylique)','hydroxyle –OH (alcool)','aucun'],a:0},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Classer un matériau dans sa famille.</li><li>Choisir un matériau d’après ses propriétés.</li><li>Lire un schéma de Lewis et un groupe caractéristique.</li></ul></div>`}]};
const NEW=[
 SF('Familles de matériaux','<p>On distingue quatre grandes familles : les matériaux <b>métalliques</b> (acier, aluminium), <b>organiques</b> (bois, plastiques), <b>minéraux</b> (verre, céramique, béton) et <b>composites</b> (fibre de carbone, béton armé).</p>',['un composite associe au moins deux matériaux non miscibles']),
 SF('Propriétés et choix d’un matériau','<p>On choisit un matériau d’après un <b>cahier des charges</b> : propriétés électriques (conducteur, isolant), thermiques, mécaniques (dureté, élasticité), optiques, magnétiques et chimiques (résistance à la corrosion), sans oublier son <b>cycle de vie</b> (fabrication, usage, recyclage).</p>',['cuivre : bon conducteur électrique et thermique','PVC : isolant électrique']),
 SF('Molécules et macromolécules','<p>Le schéma de Lewis montre les doublets liants et non liants. Une <b>macromolécule</b> (polymère) est formée par la répétition d’un motif.</p>',['H₂O, O₂, CO₂, HCl : écrire leur schéma de Lewis','alcool : groupe –OH ; acide carboxylique : groupe –COOH'])];
window.CHAP=S1D({n:10,th:'matiere',t:'Matériaux et organisation de la matière',cours:[...NEW,...CRS(A).filter(s=>!/VSEPR|géométrie|électronégativité|polaris|polaire/i.test(s.title||''))],tabs:[EXO,...RN(A).filter(t=>t.id!=='exercice'&&t.id!=='filet')]});
}
