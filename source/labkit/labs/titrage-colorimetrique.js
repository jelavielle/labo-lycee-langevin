{
const {fr}=Lab;
const S={Vb:0,Va:10,Vw:40,Ca:0.1015,Cb:0.100,pKa:4.76,dropT:0,ind:'bbt',curve:[]};
const pH=()=>Chem.pH({Ca:S.Ca,Va:S.Va,pKa:S.pKa,Cb:S.Cb,Vb:S.Vb,Vw:S.Vw});
function add(v){if(S.Vb+v>25.0001){C.api.readout('La burette est vide : clique sur « Recommencer ».');return}S.Vb=+(S.Vb+v).toFixed(2);S.dropT=.35}
function reset(){S.Vb=0}
const full=[];for(let v=0;v<=25.0001;v+=0.05)full.push([+v.toFixed(2),Chem.pH({Ca:S.Ca,Va:S.Va,pKa:S.pKa,Cb:S.Cb,Vb:v,Vw:S.Vw})]);
const I=()=>Chem.IND[S.ind];
const C={id:'titrage-colorimetrique',kicker:'Terminale spécialité · Méthodes d’analyse chimique · Titrage',
title:'Labo : titrage colorimétrique d’un vinaigre',
lead:'Sans pH-mètre : choisis un indicateur coloré, verse la soude et arrête-toi au changement de teinte. Le choix de l’indicateur fait toute la différence.',
legend:'Bécher : 10,0 mL de vinaigre dilué 10 fois + 40 mL d’eau + quelques gouttes d’indicateur. Burette : soude à 0,100 mol/L. Les couleurs de la solution sont celles de l’indicateur.',
scene:Chem.titrScene({state:()=>({...S,Vtot:S.Va+S.Vw+S.Vb,color:Chem.indColor(S.ind,pH())}),probe:false,burLabel:'Soude',beakLabel:'Vinaigre dilué + indicateur',alt:'Montage de titrage colorimétrique : burette de soude au-dessus d’un bécher dont la couleur dépend de l’indicateur'}),
meters:[{label:'Volume versé V<sub>B</sub>',fn:()=>fr(S.Vb,2)+' mL'},{label:'Indicateur',fn:()=>I().n},{label:'Zone de virage',fn:()=>fr(I().z[0],1)+' – '+fr(I().z[1],1)},{label:'Reste dans la burette',fn:()=>fr(25-S.Vb,2)+' mL'}],
graph:{xl:'V_B (mL)',yl:'pH',xs:'V_B',xu:'mL',ys:'pH',xr:()=>[0,25],yr:()=>[0,14],
  series:()=>{if(!C.api.tool('tCtl'))return[{pts:[[S.Vb,NaN]],cursor:false}];const z=I().z;return[{pts:full,w:2},{pts:[[0,z[0]],[25,z[0]]],dash:true,light:true,cursor:false},{pts:[[0,z[1]],[25,z[1]]],dash:true,light:true,cursor:false,label:'zone de virage'},{pts:[[S.Vb,0],[S.Vb,14]],light:true,cursor:false}]},
  tools:[{id:'tCtl',label:'Afficher la courbe pH-métrique de contrôle'}],
  info:()=>C.api.tool('tCtl')?'':'Courbe masquée : fais d’abord le titrage à l’œil, comme en TP.'},
note:{cols:['Indicateur','V au virage (mL)'],label:'Noter le volume au changement de couleur',row:()=>S.Vb===0?'Verse d’abord de la soude jusqu’au changement de couleur.':[I().n,fr(S.Vb,2)],empty:'Note le volume lu au moment où la couleur change durablement.'},
controls:[
 {legend:'Burette',items:[{type:'row',items:[{id:'a05',label:'+ 0,05 mL',on:()=>add(.05)},{id:'a02',label:'+ 0,2 mL',on:()=>add(.2)}]},{type:'row',items:[{id:'a5',label:'+ 0,5 mL',on:()=>add(.5)},{id:'a1',label:'+ 1 mL',on:()=>add(1)},{id:'a2',label:'+ 2 mL',on:()=>add(2)}]}]},
 {legend:'Indicateur coloré',items:[{type:'radio',id:'ind',value:'bbt',opts:[['hel','Hélianthine (virage 3,1 – 4,4)'],['bbt','Bleu de bromothymol (6,0 – 7,6)'],['phe','Phénolphtaléine (8,2 – 10,0)']],on:v=>{S.ind=v;reset()}},{type:'info',id:'iI',fn:()=>'Changer d’indicateur remet un bécher neuf.'}]},
 {legend:'Expérience',items:[{id:'bRe',label:'Recommencer (nouveau bécher)',ghost:true,on:reset},{type:'html',html:'<p class="info">Titrage : CH₃COOH + HO⁻ → CH₃COO⁻ + H₂O<br>pK<sub>A</sub>(CH₃COOH / CH₃COO⁻) = 4,8</p>'}]}],
idea:`<div class="card"><h3>Un indicateur coloré</h3><p>C’est un couple acide/base HInd / Ind⁻ dont les deux formes n’ont pas la même couleur.</p><p class="f">pH &lt; pK<sub>i</sub> − 1 : teinte acide</p><p class="f">pH &gt; pK<sub>i</sub> + 1 : teinte basique</p></div>
<div class="card"><h3>Bien le choisir</h3><p>La zone de virage de l’indicateur doit être <b>contenue dans le saut de pH</b> du titrage.</p><p class="small">Sinon, la couleur change trop tôt ou trop tard : V<sub>E</sub> est faux.</p></div>
<div class="card"><h3>Exploiter le virage</h3><p>Au changement de teinte, on considère que V<sub>B</sub> = V<sub>E</sub>.</p><p class="f">C<sub>A</sub> × V<sub>A</sub> = C<sub>B</sub> × V<sub>E</sub></p><p class="small">On fait d’abord un titrage rapide, puis un titrage précis goutte à goutte.</p></div>`,
obs:['Avec l’hélianthine, la couleur change bien avant l’équivalence.','Avec la phénolphtaléine, une seule goutte fait passer la solution d’incolore à rose.','Affiche la courbe de contrôle : compare la zone de virage au saut de pH.','Un titrage rapide (par 1 mL) donne un encadrement de V<sub>E</sub> ; le titrage précis se fait goutte à goutte.'],
defis:[
 {q:'Avec la phénolphtaléine, détermine le volume versé au changement de couleur.',u:'mL',a:10.15,tol:.03,h:'Verse rapidement jusqu’à 9 mL, puis goutte à goutte (0,05 mL) jusqu’à ce que le rose persiste.'},
 {q:'Avec l’hélianthine, la solution devient franchement jaune…',ch:['bien avant l’équivalence, vers 4 à 5 mL','à l’équivalence','après l’équivalence'],a:0,h:'Verse par 1 mL dès le départ et observe la couleur. Le pH initial du vinaigre dilué (≈ 3,2) est déjà dans la zone de virage.',ok:'Exact : la couleur change bien trop tôt, cet indicateur est inutilisable ici.'},
 {q:'Quel indicateur convient pour ce titrage ?',ch:['L’hélianthine','Le bleu de bromothymol','La phénolphtaléine'],a:2,h:'Affiche la courbe de contrôle : quelle zone de virage est entièrement contenue dans le saut de pH ?',ok:'Oui : sa zone 8,2 – 10,0 est dans le saut de pH, qui est centré vers 8,7.'},
 {q:'Avec le bleu de bromothymol, l’erreur sur V<sub>E</sub> est faible mais existe. Le virage (teinte verte) a lieu…',ch:['un peu avant l’équivalence','exactement à l’équivalence','un peu après l’équivalence'],a:0,h:'La teinte sensible du BBT apparaît vers pH 7. Le pH à l’équivalence vaut environ 8,7.'},
 {q:'Calcule la concentration du vinaigre dilué à partir du titrage à la phénolphtaléine.',u:'mol/L',a:.1015,tol:.03,h:'C<sub>A</sub> = C<sub>B</sub> × V<sub>E</sub> / V<sub>A</sub> avec V<sub>A</sub> = 10,0 mL.'}],
cr:{obj:'Ex. : choisir un indicateur coloré adapté et titrer un vinaigre.',prot:'Montage, volumes, indicateur choisi et justification, titrage rapide puis précis.',exp:'Volumes de virage obtenus avec chaque indicateur, comparaison à la courbe de contrôle, calcul de C_A.',conc:'Quel indicateur choisir et pourquoi ? Quelle précision par rapport au titrage pH-métrique ?'}};
window.LABCFG=C;
}
