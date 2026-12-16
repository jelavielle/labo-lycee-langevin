{
const {fr,sig}=Lab;
const S={Vb:0,Va:10,Vw:40,Ca:0.1015,Cb:0.100,pKa:4.76,dropT:0,pts:[],Vtot:50,meter:'',color:null,started:true};
const pHtrue=()=>Chem.pH({Ca:S.Ca,Va:S.Va,pKa:S.pKa,Cb:S.Cb,Vb:S.Vb,Vw:S.Vw});
let pHr=pHtrue();
function add(v){if(S.Vb+v>25.0001){C.api.readout('La burette est vide : clique sur « Recommencer ».');return}S.Vb=+(S.Vb+v).toFixed(2);S.dropT=.35;pHr=pHtrue()+Chem.noise(.01);S.pts.push([S.Vb,pHr]);}
function reset(){S.Vb=0;S.pts=[[0,pHtrue()+Chem.noise(.01)]];pHr=S.pts[0][1];C.api&&C.api.clearCur()}
S.pts=[[0,pHtrue()]];
function deriv(){const p=S.pts,o=[];for(let i=1;i<p.length;i++){const dv=p[i][0]-p[i-1][0];if(dv>0)o.push([(p[i][0]+p[i-1][0])/2,(p[i][1]-p[i-1][1])/dv])}return o}
const C={id:'titrage-ph',kicker:'Terminale spécialité · Méthodes d’analyse chimique · Titrage',
title:'Labo : titrage pH-métrique d’un vinaigre',
lead:'Verse la soude goutte à goutte, suis le pH, repère l’équivalence et déduis-en le degré d’acidité du vinaigre.',
legend:'Bécher : 10,0 mL de vinaigre dilué 10 fois + 40 mL d’eau distillée. Burette : soude (Na⁺ + HO⁻) à 0,100 mol/L. Chaque ajout est enregistré automatiquement.',
scene:Chem.titrScene({state:()=>({...S,Vtot:S.Va+S.Vw+S.Vb,meter:fr(pHr,2),color:{c:[200,215,235],a:.35}}),probe:true,meterName:'pH-mètre',burLabel:'Soude',beakLabel:'Vinaigre dilué',alt:'Montage de titrage : burette de soude au-dessus d’un bécher de vinaigre dilué, électrode de pH reliée à un pH-mètre'}),
meters:[{label:'Volume versé V<sub>B</sub>',fn:()=>fr(S.Vb,2)+' mL'},{label:'pH',fn:()=>fr(pHr,2)},{label:'Points enregistrés',fn:()=>String(S.pts.length)},{label:'Concentration de la soude',fn:()=>'0,100 mol/L'}],
graph:{xl:'V_B (mL)',yl:'pH',y2l:'dpH/dV (mL⁻¹)',xs:'V_B',xu:'mL',ys:'pH',xr:()=>[0,25],yr:()=>[0,14],
  series:()=>{const s=[{pts:S.pts,mode:'both',w:1.6}];if(C.api.tool('tDer')&&S.pts.length>2)s.push({pts:deriv(),axis:2,light:true,cursor:false,label:'dpH/dV'});return s},
  tools:[{id:'tDer',label:'Courbe dérivée dpH/dV'}],
  info:()=>''},
note:{cols:['V<sub>B</sub> (mL)','pH','Commentaire'],label:'Noter ce point dans mon tableau',row:()=>[fr(S.Vb,2),fr(pHr,2),S.Vb===0?'avant ajout':''],empty:'Note les points importants : départ, demi-équivalence, équivalence.'},
controls:[
 {legend:'Burette',items:[{type:'row',items:[{id:'a05',label:'+ 0,05 mL',on:()=>add(.05)},{id:'a02',label:'+ 0,2 mL',on:()=>add(.2)}]},{type:'row',items:[{id:'a5',label:'+ 0,5 mL',on:()=>add(.5)},{id:'a1',label:'+ 1 mL',on:()=>add(1)},{id:'a2',label:'+ 2 mL',on:()=>add(2)}]},
   {type:'info',id:'iB',fn:()=>'Reste dans la burette : '+fr(25-S.Vb,2)+' mL'}]},
 {legend:'Expérience',items:[{id:'bRe',label:'Recommencer (nouveau bécher, burette remplie)',ghost:true,on:reset},{type:'info',id:'iT',fn:()=>'Conseil : verse vite loin de l’équivalence, puis goutte à goutte quand le pH varie vite.'}]},
 {legend:'Données',items:[{type:'html',html:'<p class="info">Équation support du titrage :<br><b>CH₃COOH + HO⁻ → CH₃COO⁻ + H₂O</b></p><p class="info">M(CH₃COOH) = 60,0 g/mol<br>ρ(vinaigre) ≈ 1,01 g/mL<br>Degré d’acidité : masse (en g) d’acide acétique dans 100 g de vinaigre.</p>'}]}],
idea:`<div class="card"><h3>Le titrage</h3><p>On fait réagir l’espèce à doser avec un réactif titrant de concentration connue, par une réaction rapide et totale.</p><p class="f">À l’équivalence : n(acide)<sub>initial</sub> = n(HO⁻)<sub>versé</sub></p><p class="f">C<sub>A</sub> × V<sub>A</sub> = C<sub>B</sub> × V<sub>E</sub></p></div>
<div class="card"><h3>Repérer l’équivalence</h3><p>Le pH varie brutalement autour de l’équivalence : c’est le saut de pH.</p><p>Méthode de la dérivée : V<sub>E</sub> correspond au maximum de dpH/dV.</p><p class="small">On peut aussi utiliser la méthode des tangentes parallèles.</p></div>
<div class="card"><h3>La demi-équivalence</h3><p>Pour V<sub>B</sub> = V<sub>E</sub>/2, la moitié de l’acide a réagi : [CH₃COOH] = [CH₃COO⁻].</p><p class="f">pH = pK<sub>A</sub></p><p class="small">Le pH à l’équivalence est supérieur à 7 : acide faible titré par une base forte.</p></div>`,
obs:['Loin de l’équivalence, le pH varie lentement : on peut verser par 1 ou 2 mL.','Près de l’équivalence, une seule goutte fait bondir le pH : resserre les ajouts.','Le pic de la courbe dérivée est d’autant plus net que les points sont serrés autour de V<sub>E</sub>.','À la demi-équivalence, la courbe présente une zone où le pH varie peu : c’est une solution tampon.'],
defis:[
 {q:'Réalise le titrage complet et détermine le volume équivalent V<sub>E</sub>.',u:'mL',a:10.15,tol:.03,h:'Resserre les ajouts entre 9 et 11 mL, puis affiche la courbe dérivée : V<sub>E</sub> est l’abscisse de son maximum.'},
 {q:'Détermine le pH lu à la demi-équivalence. Qu’en déduis-tu ?',u:'',a:4.76,tol:.03,h:'Place le curseur à V<sub>E</sub>/2 et lis le pH : c’est le pK<sub>A</sub> du couple CH₃COOH / CH₃COO⁻.'},
 {q:'Calcule la concentration C<sub>A</sub> en acide acétique du vinaigre <b>dilué</b>.',u:'mol/L',a:.1015,tol:.03,h:'C<sub>A</sub> = C<sub>B</sub> × V<sub>E</sub> / V<sub>A</sub> avec V<sub>A</sub> = 10,0 mL. L’eau ajoutée ne change pas la quantité d’acide.'},
 {q:'Déduis-en la concentration C<sub>0</sub> du vinaigre commercial.',u:'mol/L',a:1.015,tol:.03,h:'Le vinaigre a été dilué 10 fois.'},
 {q:'Calcule le degré d’acidité du vinaigre (masse d’acide pour 100 g de vinaigre ; M(CH₃COOH) = 60,0 g/mol ; masse volumique du vinaigre : 1 010 g/L).',u:'°',a:6.03,tol:.04,h:'Masse d’acide dans 1 L : C<sub>0</sub> × M. Masse de 1 L de vinaigre : 1010 g. Degré = masse d’acide pour 100 g de vinaigre.'},
 {q:'Le pH à l’équivalence est…',ch:['égal à 7, comme pour tout titrage','supérieur à 7, car l’ion acétate est une base','inférieur à 7, car il reste de l’acide'],a:1,h:'À l’équivalence, le bécher contient des ions CH₃COO⁻ et Na⁺. Quel est le caractère de CH₃COO⁻ ?',ok:'Exact : la solution contient la base conjuguée CH₃COO⁻.'}],
cr:{obj:'Ex. : déterminer le degré d’acidité d’un vinaigre par titrage pH-métrique.',prot:'Schéma du montage, volumes prélevés, verrerie utilisée, stratégie d’ajout de la soude.',exp:'Valeur de V_E et méthode utilisée, calcul de C_A puis C_0, puis du degré. pKa lu à la demi-équivalence.',conc:'Comparer au degré indiqué sur l’étiquette (6°) : écart relatif, sources d’erreur.'}};
window.LABCFG=C;
}
