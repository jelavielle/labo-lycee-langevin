{
const {fr}=Lab;
const S={Vb:0,Va:10,Vw:20,Cox:0.0200,Cred:0.0893,dropT:0,flash:0};
const Veq=()=>S.Cred*S.Va/(2.5*S.Cox);
function add(v){if(S.Vb+v>25.0001){C.api.readout('La burette est vide : clique sur « Recommencer ».');return}S.Vb=+(S.Vb+v).toFixed(2);S.dropT=.35;S.flash=1}
function color(){const ex=Math.max(0,S.Vb-Veq());if(ex>0)return{c:[150,30,140],a:Math.min(.8,.2+ex*.35)};return{c:[150,30,140],a:.03+.25*S.flash*(S.Vb/Veq())}}
const C={id:'titrage-redox',kicker:'Terminale spécialité · Méthodes d’analyse chimique · Titrage',
title:'Labo : titrage colorimétrique d’une eau oxygénée',
lead:'Les ions permanganate violets sont décolorés tant qu’il reste de l’eau oxygénée. À l’équivalence, la première goutte en excès colore durablement la solution : le réactif titrant est son propre indicateur.',
legend:'Bécher : 10,0 mL d’eau oxygénée diluée 10 fois + 20 mL d’eau + acide sulfurique. Burette : permanganate de potassium à 2,00×10⁻² mol/L. Couleur violette des ions MnO₄⁻ conservée. Équation : 2 MnO₄⁻ + 5 H₂O₂ + 6 H⁺ → 2 Mn²⁺ + 5 O₂ + 8 H₂O.',
scene:Chem.titrScene({state:()=>({...S,Vtot:S.Va+S.Vw+S.Vb,color:color()}),probe:false,burLabel:'Permanganate',beakLabel:'Eau oxygénée diluée',alt:'Titrage : burette de permanganate violet au-dessus d’un bécher d’eau oxygénée'}),
tick(dt){S.flash=Math.max(0,S.flash-dt*1.2)},
meters:[{label:'Volume versé V',fn:()=>fr(S.Vb,2)+' mL'},{label:'Couleur du bécher',fn:()=>S.Vb>Veq()?'violet persistant':S.flash>.2?'rose fugace…':'incolore'},{label:'Reste dans la burette',fn:()=>fr(25-S.Vb,2)+' mL'},{label:'C(MnO₄⁻)',fn:()=>'2,00×10⁻² mol/L'}],
graph:{xl:'V (mL)',yl:'n(MnO₄⁻) en excès (µmol)',xs:'V',xu:'mL',ys:'n excès',yu:'µmol',xr:()=>[0,25],yr:()=>[0,200],
  series:()=>C.api.tool('tCtl')?[{pts:[[0,0],[Veq(),0],[25,(25-Veq())*S.Cox*1000]]},{pts:[[S.Vb,0],[S.Vb,200]],light:true,cursor:false}]:[{pts:[[S.Vb,NaN]],cursor:false}],
  tools:[{id:'tCtl',label:'Afficher la quantité de MnO₄⁻ en excès (contrôle)'}],info:()=>C.api.tool('tCtl')?'':'Graphique masqué : repère l’équivalence à l’œil, comme en TP.'},
note:{cols:['Titrage','V à l’équivalence (mL)'],label:'Noter le volume à l’équivalence',row:()=>S.Vb===0?'Verse d’abord le permanganate.':[(C.api.notes().length?'précis':'rapide'),fr(S.Vb,2)]},
controls:[
 {legend:'Burette',items:[{type:'row',items:[{id:'a05',label:'+ 0,05 mL',on:()=>add(.05)},{id:'a02',label:'+ 0,2 mL',on:()=>add(.2)}]},{type:'row',items:[{id:'a5',label:'+ 0,5 mL',on:()=>add(.5)},{id:'a1',label:'+ 1 mL',on:()=>add(1)},{id:'a2',label:'+ 2 mL',on:()=>add(2)}]}]},
 {legend:'Expérience',items:[{id:'bRe',label:'Recommencer (nouveau bécher)',ghost:true,on:()=>{S.Vb=0}},{type:'info',id:'iT',fn:()=>'Fais un titrage rapide pour encadrer V<sub>E</sub>, puis un titrage précis goutte à goutte.'}]},
 {legend:'Données',items:[{type:'html',html:'<p class="info">2 MnO₄⁻ + 5 H₂O₂ + 6 H⁺ → 2 Mn²⁺ + 5 O₂ + 8 H₂O</p><p class="info">Seuls les ions MnO₄⁻ sont colorés (violet).<br>« Titre en volumes » : volume de O₂ (en L) libéré par 1 L d’eau oxygénée, avec V<sub>m</sub> = 22,4 L/mol et 2 H₂O₂ → 2 H₂O + O₂.</p>'}]}],
idea:`<div class="card"><h3>Un titrage d’oxydoréduction</h3><p>Le permanganate (oxydant) réagit avec l’eau oxygénée (réductrice). La réaction est rapide et totale.</p><p class="small">Tant que H₂O₂ est en excès, MnO₄⁻ est consommé : la goutte violette se décolore.</p></div>
<div class="card"><h3>Repérer l’équivalence</h3><p>À l’équivalence, les réactifs ont été introduits dans les proportions stœchiométriques. La goutte suivante reste violette.</p><p class="f">n(H₂O₂)/5 = n(MnO₄⁻)<sub>versé</sub>/2</p></div>
<div class="card"><h3>Exploiter</h3><p class="f">C<sub>red</sub> = 5 C<sub>ox</sub> V<sub>E</sub> / (2 V<sub>red</sub>)</p><p class="small">Attention aux nombres stœchiométriques 2 et 5 : c’est l’erreur la plus fréquente.</p></div>`,
obs:['Avant l’équivalence, chaque goutte fait apparaître un rose fugace qui disparaît.','Près de l’équivalence, le rose met plus longtemps à disparaître.','Une seule goutte après l’équivalence suffit à colorer durablement la solution.','Pas besoin d’indicateur : le réactif titrant joue ce rôle.'],
defis:[
 {q:'Réalise le titrage et détermine le volume équivalent V<sub>E</sub>.',u:'mL',a:17.86,tol:.02,h:'Titrage rapide par 1 mL pour encadrer, puis titrage précis goutte à goutte : V<sub>E</sub> est le volume de la première goutte qui colore durablement.'},
 {q:'Calcule la concentration de l’eau oxygénée diluée.',u:'mol/L',a:.0893,tol:.03,h:'C = 5 × C<sub>ox</sub> × V<sub>E</sub> / (2 × 10,0 mL).'},
 {q:'Déduis-en la concentration de l’eau oxygénée commerciale.',u:'mol/L',a:.893,tol:.03,h:'Elle a été diluée 10 fois.'},
 {q:'Calcule son « titre en volumes » : volume de dioxygène (en L) libéré par 1 L d’eau oxygénée selon 2 H₂O₂ → 2 H₂O + O₂, avec V<sub>m</sub> = 22,4 L/mol.',u:'volumes',a:10,tol:.04,h:'1 L contient n(H₂O₂) = C ; il libère n(O₂) = C/2, soit un volume C/2 × 22,4 L.'},
 {q:'Avant l’équivalence, la solution reste incolore car…',ch:['le permanganate n’est pas coloré','le permanganate versé est entièrement consommé par H₂O₂','la burette est vide'],a:1,h:'Quel réactif est en excès avant l’équivalence ?'}],
cr:{obj:'Ex. : vérifier le titre en volumes d’une eau oxygénée commerciale.',prot:'Dilution, prélèvement, acidification, titrage rapide puis précis.',exp:'V_E, calcul de C diluée, C commerciale, titre en volumes.',conc:'Comparer à l’étiquette (10 volumes) et discuter les sources d’erreur.'}};
window.LABCFG=C;
}
