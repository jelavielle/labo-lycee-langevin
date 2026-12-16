{
const {fr,sig,linfit}=Lab;
const L={Na:5.01,Cl:7.63,Ag:6.19,NO3:7.14};/* mS·m²/mol */
const S={Vb:0,Vs:10,Vw:200,Cs:0.154,Cb:0.100,dropT:0,pts:[]};
function sigma(){const V=(S.Vs+S.Vw+S.Vb)*1e-6,nCl0=S.Cs*S.Vs*1e-3,nAg=S.Cb*S.Vb*1e-3,Cl=Math.max(0,nCl0-nAg),Ag=Math.max(0,nAg-nCl0);
  const s=(L.Na*nCl0+L.Cl*Cl+L.Ag*Ag+L.NO3*nAg)*1e-3/V;/* S/m */return s*10;/* mS/cm */}
let sr=sigma();
function add(v){if(S.Vb+v>25.0001){C.api.readout('La burette est vide : clique sur « Recommencer ».');return}S.Vb=+(S.Vb+v).toFixed(2);S.dropT=.35;sr=sigma()*(1+Chem.noise(.002));S.pts.push([S.Vb,sr])}
function reset(){S.Vb=0;sr=sigma();S.pts=[[0,sr]];C.api.clearCur()}
S.pts=[[0,sr]];
function twoLines(){const p=S.pts;if(p.length<6)return null;let best=null;for(let k=3;k<=p.length-3;k++){const a=linfit(p.slice(0,k)),b=linfit(p.slice(k));if(!a||!b)continue;
  let r=0;for(const q of p.slice(0,k))r+=(q[1]-a.a*q[0]-a.b)**2;for(const q of p.slice(k))r+=(q[1]-b.a*q[0]-b.b)**2;if(!best||r<best.r)best={r,a,b}}
  if(!best||Math.abs(best.a.a-best.b.a)<1e-9)return null;const x=(best.b.b-best.a.b)/(best.a.a-best.b.a);return{...best,x,y:best.a.a*x+best.a.b}}
const C={id:'titrage-conductimetrique',kicker:'Terminale spécialité · Méthodes d’analyse chimique · Titrage',
title:'Labo : titrage conductimétrique du sérum physiologique',
lead:'Les ions chlorure du sérum précipitent avec les ions argent versés. La conductivité change de pente à l’équivalence : à toi de la trouver.',
legend:'Bécher : 10,0 mL de sérum physiologique + environ 200 mL d’eau distillée (pour négliger la dilution). Burette : nitrate d’argent (Ag⁺ + NO₃⁻) à 0,100 mol/L. Chaque ajout est enregistré automatiquement. Conductivités molaires ioniques (mS·m²/mol) : Cl⁻ 7,63 ; NO₃⁻ 7,14 ; Ag⁺ 6,19 ; Na⁺ 5,01.',
scene:Chem.titrScene({state:()=>({...S,Vtot:60,meter:sig(sr,3),color:{c:[225,225,225],a:Math.min(.85,.25+S.Vb*.03)}}),probe:true,meterName:'conductimètre (mS/cm)',burLabel:'Nitrate d’argent',beakLabel:'Sérum + eau',alt:'Montage de titrage conductimétrique : burette de nitrate d’argent, bécher de sérum, cellule de conductimétrie reliée au conductimètre'}),
meters:[{label:'Volume versé V',fn:()=>fr(S.Vb,2)+' mL'},{label:'Conductivité σ',fn:()=>sig(sr,3)+' mS/cm'},{label:'Points enregistrés',fn:()=>String(S.pts.length)},{label:'Précipité AgCl',fn:()=>S.Vb>0?'blanc, il s’épaissit':'aucun'}],
graph:{xl:'V (mL)',yl:'σ (mS/cm)',xs:'V',xu:'mL',ys:'σ',yu:'mS/cm',xr:()=>[0,25],
  series:()=>{const s=[{pts:S.pts,mode:'dots'}];if(C.api.tool('tFit')){const t=twoLines();if(t){s.push({pts:[[0,t.a.b],[t.x*1.15,t.a.a*t.x*1.15+t.a.b]],light:true,cursor:false},{pts:[[t.x*.85,t.b.a*t.x*.85+t.b.b],[25,t.b.a*25+t.b.b]],light:true,cursor:false},{pts:[[t.x,0],[t.x,t.y]],dash:true,light:true,cursor:false})}}return s},
  tools:[{id:'tFit',label:'Modéliser par deux droites'}],
  info:()=>{if(!C.api.tool('tFit'))return'';const t=twoLines();return t?'Intersection des deux droites : V = '+fr(t.x,2)+' mL':'Il faut au moins 3 points de chaque côté de l’équivalence.'}},
note:{cols:['V (mL)','σ (mS/cm)'],label:'Noter ce point dans mon tableau',row:()=>[fr(S.Vb,2),sig(sr,3)]},
controls:[
 {legend:'Burette',items:[{type:'row',items:[{id:'a5',label:'+ 0,5 mL',on:()=>add(.5)},{id:'a1',label:'+ 1 mL',on:()=>add(1)},{id:'a2',label:'+ 2 mL',on:()=>add(2)}]},{type:'info',id:'iB',fn:()=>'Reste dans la burette : '+fr(25-S.Vb,2)+' mL'}]},
 {legend:'Expérience',items:[{id:'bRe',label:'Recommencer',ghost:true,on:reset},{type:'info',id:'iT',fn:()=>'Ici, inutile de resserrer les points près de l’équivalence : ce sont les droites qui comptent.'}]},
 {legend:'Données',items:[{type:'html',html:'<p class="info">Réaction support :<br><b>Ag⁺ + Cl⁻ → AgCl(s)</b></p><p class="info">Conductivités molaires ioniques (mS·m²·mol⁻¹) :<br>λ(Na⁺) = 5,01 ; λ(Cl⁻) = 7,63<br>λ(Ag⁺) = 6,19 ; λ(NO₃⁻) = 7,14</p><p class="info">M(NaCl) = 58,4 g/mol</p>'}]}],
idea:`<div class="card"><h3>Conductivité d’une solution</h3><p>Elle dépend des ions présents et de leur concentration (loi de Kohlrausch).</p><p class="f">σ = Σ λ<sub>i</sub> [X<sub>i</sub>]</p><p class="small">Un précipité ne conduit pas : ses ions ne comptent plus.</p></div>
<div class="card"><h3>Avant l’équivalence</h3><p>Chaque ion Cl⁻ qui précipite est remplacé par un ion NO₃⁻ apporté.</p><p>Comme λ(NO₃⁻) &lt; λ(Cl⁻), σ diminue légèrement.</p></div>
<div class="card"><h3>Après l’équivalence</h3><p>Plus de Cl⁻ : les ions Ag⁺ et NO₃⁻ versés s’accumulent, σ augmente nettement.</p><p class="f">C<sub>Cl⁻</sub> × V<sub>S</sub> = C<sub>Ag⁺</sub> × V<sub>E</sub></p></div>`,
obs:['La courbe est formée de deux portions de droites : on n’a pas besoin de points près de l’équivalence.','La grande quantité d’eau ajoutée rend la dilution négligeable : les portions restent bien droites.','La pente avant l’équivalence est faible et négative : justifie-la avec les λ.','Le précipité blanc de chlorure d’argent apparaît dès la première goutte.'],
defis:[
 {q:'Détermine le volume équivalent V<sub>E</sub>.',u:'mL',a:15.4,tol:.03,h:'Verse par 1 mL jusqu’à 25 mL, puis active « Modéliser par deux droites » : V<sub>E</sub> est l’abscisse de leur intersection.'},
 {q:'Calcule la concentration en ions chlorure du sérum physiologique.',u:'mol/L',a:.154,tol:.03,h:'C = C(Ag⁺) × V<sub>E</sub> / V<sub>S</sub> avec V<sub>S</sub> = 10,0 mL.'},
 {q:'Déduis-en la concentration en masse de chlorure de sodium du sérum (M(NaCl) = 58,5 g/mol).',u:'g/L',a:9.0,tol:.03,h:'C<sub>m</sub> = C × M(NaCl).',ok:'L’étiquette indique 0,9 % soit 9 g/L.'},
 {q:'Avant l’équivalence, la conductivité diminue légèrement car…',ch:['les ions Ag⁺ s’accumulent','les ions Cl⁻ sont remplacés par des ions NO₃⁻ moins conducteurs','la solution est diluée'],a:1,h:'Compare λ(Cl⁻) et λ(NO₃⁻) : un ion de chaque est échangé à chaque réaction.'},
 {q:'Pourquoi ajoute-t-on environ 200 mL d’eau dans le bécher ?',ch:['Pour accélérer la réaction','Pour que la dilution due aux ajouts soit négligeable et que les portions soient droites','Pour dissoudre le précipité'],a:1,h:'Le volume total passe de 210 à 235 mL au maximum : la variation relative est faible.'}],
cr:{obj:'Ex. : vérifier la teneur en chlorure de sodium d’un sérum physiologique.',prot:'Montage, volumes, pourquoi ajouter de l’eau, pas des ajouts.',exp:'Allure de la courbe justifiée avec les λ, V_E par intersection des droites, calcul de C puis C_m.',conc:'Comparaison à l’étiquette (0,9 %), écart relatif et sources d’erreur.'}};
window.LABCFG=C;
}
