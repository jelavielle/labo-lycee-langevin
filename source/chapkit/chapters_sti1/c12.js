{
/* Première STI2D · Chapitre 12 · Oxydoréduction, corrosion et piles */
//@include sti1kit.js
//@use A chapters_premiere/ch03.js
const EXO={id:'exercice',label:'Exercice guidé',type:'exo',kick:'Exercice',vars:()=>({}),stages:[
 {title:'Oxydant ou réducteur ?',kind:'choice',html:`<p>On considère la demi-équation Cu²⁺ + 2 e⁻ = Cu.</p>`,q:'Dans le couple Cu²⁺/Cu, l’oxydant est :',opts:['Cu²⁺, car il peut capter des électrons','Cu, car il peut capter des électrons'],a:0,frame:(p,c,v)=>D([{p:['oxydant + n e⁻ = réducteur']}],{fs:22})(1)},
 {title:'Électrons échangés',kind:'num',html:`<p>Le zinc s’oxyde : Zn = Zn²⁺ + n e⁻.</p>`,q:'Combien d’électrons (n) sont libérés par atome de zinc ?',u:'',a:()=>2,tol:.001,hints:['La charge doit être la même des deux côtés.']},
 {title:'La rouille',kind:'choice',html:`<p>Une grille en fer exposée à l’air humide se couvre de rouille.</p>`,q:'Que subit le fer ?',opts:['Une oxydation : il perd des électrons','Une réduction : il gagne des électrons','Une dissolution sans échange d’électrons'],a:0},
 {title:'Anode sacrificielle',kind:'choice',html:`<p>Pour protéger la coque en acier d’un bateau, on y fixe des blocs de zinc.</p>`,q:'Pourquoi ?',opts:['Le zinc, plus réducteur que le fer, s’oxyde à sa place','Le zinc rend l’acier inoxydable','Le zinc empêche l’eau de toucher la coque'],a:0},
 {title:'Les bornes d’une pile',kind:'choice',html:`<p>Dans la pile Daniell, le zinc s’oxyde et les ions Cu²⁺ sont réduits.</p>`,q:'Quelle électrode est la borne négative ?',opts:['L’électrode de zinc (anode)','L’électrode de cuivre (cathode)'],a:0},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Reconnaître oxydant et réducteur.</li><li>Expliquer la corrosion et la protection par anode sacrificielle.</li><li>Repérer les bornes d’une pile.</li></ul></div>`}]};
const NEW=[
 SF('Corrosion des métaux','<p>La <b>corrosion</b> est l’oxydation d’un métal par son environnement (dioxygène, eau, ions). Le fer rouille ; les métaux <b>nobles</b> (or, platine) et les aciers <b>inoxydables</b> résistent.</p>',['Fe → Fe²⁺ + 2 e⁻ (oxydation du fer)','O₂ + 2 H₂O + 4 e⁻ → 4 HO⁻']),
 SF('Se protéger de la corrosion','<p>On isole le métal (peinture, revêtement), on le recouvre d’un autre métal (galvanisation au zinc) ou on utilise une <b>anode sacrificielle</b> : un métal plus réducteur s’oxyde à la place de celui qu’on protège.</p>',['coque de bateau en acier : anodes en zinc']),
 SF('Fonctionnement d’une pile','<p>Dans une pile, l’oxydation a lieu à l’<b>anode</b> (borne −) et la réduction à la <b>cathode</b> (borne +). Les électrons circulent dans le circuit extérieur de l’anode vers la cathode.</p>',['pile Daniell : Zn → Zn²⁺ + 2 e⁻ ; Cu²⁺ + 2 e⁻ → Cu','les ions assurent le passage du courant dans le pont salin'])];
window.CHAP=S1D({n:12,th:'matiere',t:'Oxydoréduction, corrosion et piles',cours:[...CRS(A).filter(s=>!/titrage|équivalence/i.test(s.title||'')),...NEW],tabs:[EXO,...RN(A).filter(t=>t.id!=='titrage'&&t.id!=='exercice')]});
}
