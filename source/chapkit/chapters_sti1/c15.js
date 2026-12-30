{
/* Première STI2D · Chapitre 15 · Ondes électromagnétiques */
//@include sti1kit.js
//@use A chapters_premiere/ch05.js
const EXO={id:'exercice',label:'Exercice guidé',type:'exo',kick:'Exercice',vars:()=>({fr_:PICK([88,95,100,104]),lam:PICK([450,532,589,650]),fw:PICK([2.4,5])}),stages:[
 {title:'Longueur d’onde d’une radio FM',kind:'num',html:v=>`<p>Une station de radio émet à la fréquence f = ${v.fr_} MHz. Dans l’air, l’onde se propage à c = 3,00 × 10⁸ m/s.</p>`,q:'Longueur d’onde (en m) ?',u:'m',a:v=>3e8/(v.fr_*1e6),tol:.02,hints:['λ = c / f.','1 MHz = 10⁶ Hz.'],frame:(p,c,v)=>D([{p:['λ = ',{f:['c','f']}]}],{fs:24})(1)},
 {title:'Le wifi',kind:'num',html:v=>`<p>Un réseau wifi utilise la fréquence ${fr(v.fw,1)} GHz.</p>`,q:'Longueur d’onde (en cm) ?',u:'cm',a:v=>100*3e8/(v.fw*1e9),tol:.02,hints:['λ = c / f, avec f en Hz.','1 GHz = 10⁹ Hz ; 1 m = 100 cm.']},
 {title:'Fréquence d’une lumière visible',kind:'num',html:v=>`<p>Un laser émet une lumière de longueur d’onde λ = ${v.lam} nm.</p>`,q:'Fréquence de cette lumière (en 10¹⁴ Hz) ?',u:'×10¹⁴ Hz',a:v=>3e8/(v.lam*1e-9)/1e14,tol:.02,hints:['f = c / λ.','1 nm = 10⁻⁹ m.']},
 {title:'Classer les domaines',kind:'choice',html:`<p>On range les ondes électromagnétiques par fréquence croissante.</p>`,q:'Quel classement est correct ?',opts:['radio, infrarouge, visible, ultraviolet, X','X, ultraviolet, visible, infrarouge, radio','visible, radio, X, infrarouge, ultraviolet'],a:0},
 {title:'Se protéger',kind:'choice',html:`<p>Un manipulateur en radiologie travaille près d’un appareil à rayons X.</p>`,q:'Quelle protection est adaptée ?',opts:['Un tablier et un écran en plomb, et un dosimètre','Des lunettes de soleil','Une crème solaire'],a:0},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Relier longueur d’onde et fréquence : λ = c / f.</li><li>Classer les domaines du spectre électromagnétique.</li><li>Choisir une protection adaptée.</li></ul></div>`}]};
const NEW=[
 SF('Le spectre électromagnétique','<p>Les ondes électromagnétiques se classent par fréquence croissante (longueur d’onde décroissante) : radio, micro-ondes, infrarouge, visible, ultraviolet, X, gamma. Elles se propagent toutes à la même vitesse dans le vide.</p>',['c = 3,00 × 10⁸ m/s ; λ = c / f','visible : de 400 nm (violet) à 800 nm (rouge)']),
 SF('Sources de lumière','<p>Le Soleil et les corps chauds émettent un spectre continu ; les lampes spectrales un spectre de raies ; les DEL et les lasers une lumière presque monochromatique ; les lampes UV des ultraviolets.</p>',['plus un corps est chaud, plus son spectre se décale vers le bleu']),
 SF('Dangers et protections','<p>Les UV abîment la peau et les yeux, les rayons X et gamma sont ionisants. On se protège par des écrans (lunettes, crème, plomb pour les rayons X), en limitant la durée d’exposition et en s’éloignant de la source. Une <b>cage de Faraday</b> arrête les ondes radio.</p>',['travailleurs exposés aux rayons X : dosimètre et écran de plomb'])];
window.CHAP=S1D({n:15,th:'ondes',t:'Ondes électromagnétiques',cours:[...CRS(A).filter(s=>!/photon|quantifi|absorption|émission/i.test(s.title||'')),...NEW],tabs:[EXO]});
}
