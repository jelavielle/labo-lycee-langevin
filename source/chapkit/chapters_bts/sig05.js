{
/* BTS Ciel · Ondes et signaux · Chapitre 5 · Chaîne de mesure, capteurs et conditionnement */
//@include btskit.js
function chaineM(p){return BK.chain([['grandeur','physique'],['capteur','transducteur'],['conditionneur','amplificateur'],['CAN','n bits'],['traitement','µC, liaison']],150,p,100,14)+(p>.7?T(300,270,'chaque bloc : une grandeur d’entrée, une grandeur de sortie, une caractéristique de transfert',{s:14,b:1,c:AI}):'')}
function ali(p,inv=0,R1='R₁',R2='R₂'){let s=`<path d="M260 140L260 280L380 210z" style="fill:var(--card);stroke:${INK};stroke-width:2.5"/>`+T(275,180,inv?'−':'+',{s:20,b:1})+T(275,250,inv?'+':'−',{s:20,b:1});
  s+=BK.wire([[380,210],[480,210]])+`<circle cx="480" cy="210" r="5" style="fill:var(--card);stroke:${INK};stroke-width:2"/>`;
  if(!inv){s+=BK.wire([[140,175],[260,175]])+`<circle cx="140" cy="175" r="5" style="fill:var(--card);stroke:${INK};stroke-width:2"/>`+BK.wire([[260,245],[220,245],[220,280]])+BK.R(220,310,R1,true)+BK.wire([[220,340],[220,360]])+BK.gnd(220,360)+BK.wire([[220,245],[220,100],[290,100]])+BK.R(320,100,R2)+BK.wire([[350,100],[420,100],[420,210]])+BK.dot(420,210)+BK.dot(220,245)}
  else{s+=BK.wire([[260,245],[220,245]])+BK.R(190,245,R1)+BK.wire([[160,245],[130,245]])+`<circle cx="130" cy="245" r="5" style="fill:var(--card);stroke:${INK};stroke-width:2"/>`+BK.wire([[220,245],[220,100],[290,100]])+BK.R(320,100,R2)+BK.wire([[350,100],[420,100],[420,210]])+BK.dot(420,210)+BK.dot(220,245)+BK.wire([[260,175],[240,175],[240,190]])+BK.gnd(240,190)}
  if(p>.4)s+=T(300,40,inv?'amplificateur inverseur : u_{s} = −(R₂ ÷ R₁) u_{e}':'amplificateur non inverseur : u_{s} = (1 + R₂ ÷ R₁) u_{e}',{s:17,b:1,c:AI});if(p>.75)s+=T(300,400,'ALI idéal : courants d’entrée nuls, V⁺ = V⁻ en régime linéaire',{s:14,c:MUT});return s}
function suiveur(p){let s=`<path d="M260 140L260 280L380 210z" style="fill:var(--card);stroke:${INK};stroke-width:2.5"/>`+T(275,180,'+',{s:20,b:1})+T(275,250,'−',{s:20,b:1})+BK.wire([[120,175],[260,175]])+BK.wire([[380,210],[480,210]])+BK.wire([[260,245],[230,245],[230,320],[420,320],[420,210]])+BK.dot(420,210);
  if(p>.4)s+=T(300,40,'suiveur : u_{s} = u_{e}, mais courant d’entrée nul',{s:17,b:1,c:AI});if(p>.7)s+=T(300,380,'il isole un capteur fragile (pont diviseur) de la charge',{s:15,b:1});return s}
function caract(p,a=.01,b=.5){const pts=Array.from({length:21},(_,i)=>[i*5,b+a*i*5]);let s=plot(90,60,420,250,[0,100],[0,2],[{pts:pts.slice(0,Math.max(2,Math.round(21*ease(seg(p,0,.6))))),c:ACC}],'θ (°C)','u (V)',{tx:[0,25,50,75,100],ty:[0,.5,1,1.5,2]});
  if(p>.65)s+=T(300,370,'capteur linéaire : u = '+fr(b,2)+' + '+fr(a*1000,0)+' mV par °C × θ',{s:16,b:1,c:AI})+T(300,400,'sensibilité s = Δu ÷ Δθ ; étendue de mesure 0 à 100 °C',{s:14,b:1});return s}
function adapt(p){let s=plot(80,60,200,250,[0,1],[0,3.5],[{pts:[[0,0],[1,.5]],c:MUT},{pts:[[0,0],[1,3.3]],c:ACC}],'grandeur','u (V)',{ty:[0,.5,1,2,3,3.3].filter(x=>x!==3.3)});if(p>.3)s+=T(400,100,'capteur : 0 à 0,5 V',{s:16,b:1})+T(400,130,'CAN 10 bits : 0 à 3,3 V',{s:16,b:1});
  if(p>.55)s+=T(400,190,'sans amplification : 155 niveaux utilisés',{s:15,b:1,c:C3})+T(400,220,'avec un gain de 6,6 : 1 024 niveaux',{s:15,b:1,c:AI});if(p>.8)s+=T(400,280,'on adapte l’étendue du capteur',{s:14,c:MUT})+T(400,302,'à la pleine échelle du CAN',{s:14,c:MUT});return s}
const SL=[
 {title:'La chaîne de mesure',dur:11,html:`<p>Une <b>chaîne de mesure</b> convertit une grandeur physique (température, pression, accélération, distance) en nombre exploitable par un microcontrôleur ou transmis sur un réseau.</p>`,frame:chaineM},
 {title:'Caractériser un capteur',dur:13,html:`<p>Un capteur est décrit par :</p><ul><li>son <b>étendue de mesure</b> ;</li><li>sa <b>sensibilité</b> s = Δu ÷ Δθ (pente de la caractéristique) ;</li><li>sa <b>linéarité</b>, sa <b>résolution</b>, son <b>temps de réponse</b>.</li></ul><p>Un capteur <b>actif</b> produit une tension (thermocouple, piézo) ; un capteur <b>passif</b> voit une grandeur varier (résistance d’une CTN) et doit être alimenté.</p>`,frame:p=>caract(p)},
 {title:'Capteurs numériques',dur:10,html:`<p>Beaucoup de capteurs intègrent leur propre CAN et transmettent directement une valeur par un bus (<b>I²C</b>, <b>SPI</b>, <b>1-Wire</b>) : capteur de température DS18B20, accéléromètre, capteur de pression.</p><p>Il faut alors lire la documentation : résolution, format des données, adresse.</p>`,frame:p=>BK.chain([['capteur','+ CAN intégré'],['bus I²C','SDA, SCL'],['µC','lecture des registres']],150,p,150,30)},
 {title:'L’amplificateur linéaire intégré',dur:13,html:`<p>L’<b>ALI</b> (amplificateur opérationnel) a une très grande amplification. Bouclé par une résistance sur l’entrée −, il fonctionne en <b>régime linéaire</b> : V<sup>+</sup> = V<sup>−</sup>, courants d’entrée nuls.</p><p class="f">u_{s} = (1 + \\frac{R₂}{R₁}) u_{e}</p>`,frame:p=>ali(p)},
 {title:'Le montage inverseur',dur:10,html:`<p class="f">u_{s} = −\\frac{R₂}{R₁} u_{e}</p><p>Son impédance d’entrée vaut R₁ : il charge la source, contrairement au non-inverseur.</p>`,frame:p=>ali(p,1)},
 {title:'Le suiveur',dur:9,html:`<p>Gain 1, mais impédance d’entrée quasi infinie : il « recopie » une tension sans prélever de courant. On l’utilise après un pont diviseur.</p>`,frame:suiveur},
 {title:'Adapter le capteur au CAN',dur:13,html:`<p>Pour profiter de toute la résolution du CAN, on amplifie le signal du capteur pour que son étendue corresponde à la <b>pleine échelle</b> du convertisseur.</p><p class="f">G = \\frac{E_{PE}}{u_{max}}</p><p>On garde une petite marge pour ne pas saturer.</p>`,frame:adapt},
 {title:'Comparateur et seuil',dur:11,html:`<p>Sans contre-réaction, l’ALI <b>sature</b> : sa sortie vaut +V<sub>sat</sub> si V<sup>+</sup> > V<sup>−</sup>, −V<sub>sat</sub> sinon. C’est un <b>comparateur</b> : il produit une information tout ou rien (alarme, détection de seuil). Avec une réaction positive (trigger de Schmitt), on ajoute un hystérésis contre les rebonds du bruit.</p>`,frame:p=>ali(p,1)}];

const EXO={vars:()=>({R1:PICK([1,2.2,4.7,10]),R2:PICK([10,22,47,100]),ue:PICK([.05,.1,.2]),umax:PICK([.25,.4,.5,.8]),s:PICK([10,20,25]),d:PICK([10,15,20])}),stages:[
 {title:'Sensibilité',kind:'num',html:v=>`<p>Un capteur de température délivre ${fr(.5+v.s/1000*20,3)} V à 20 °C et ${fr(.5+v.s/1000*(20+v.d),3)} V à ${20+v.d} °C.</p>`,q:'Sensibilité (en mV/°C) ?',u:'mV/°C',a:v=>v.s,tol:.02,hints:['s = Δu / Δθ.'],frame:p=>caract(1)},
 {title:'Non-inverseur',kind:'num',html:v=>`<p>Amplificateur non inverseur : R₁ = ${fr(v.R1,1)} kΩ, R₂ = ${v.R2} kΩ, u<sub>e</sub> = ${fr(v.ue,2)} V.</p>`,q:'u<sub>s</sub> (en V) ?',u:'V',a:v=>(1+v.R2/v.R1)*v.ue,tol:.01,hints:['u_s = (1 + R₂ / R₁) u_e.'],frame:p=>ali(1)},
 {title:'Inverseur',kind:'num',html:v=>`<p>Amplificateur inverseur : R₁ = ${fr(v.R1,1)} kΩ, R₂ = ${v.R2} kΩ, u<sub>e</sub> = ${fr(v.ue,2)} V.</p>`,q:'u<sub>s</sub> (en V) ?',u:'V',a:v=>-v.R2/v.R1*v.ue,tol:.01,hints:['u_s = −(R₂ / R₁) u_e : attention au signe.'],frame:p=>ali(1,1)},
 {title:'Gain nécessaire',kind:'num',html:v=>`<p>Un capteur délivre au maximum ${fr(v.umax,2)} V ; le CAN a une pleine échelle de 3,3 V.</p>`,q:'Gain nécessaire ?',a:v=>3.3/v.umax,tol:.01,hints:['G = E_PE / u_max.'],frame:adapt},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Décrire une chaîne de mesure et caractériser un capteur.</li><li>Utiliser les montages à ALI de base.</li><li>Adapter un signal à la pleine échelle d’un CAN.</li></ul></div><p>Dans <b>Manipuler</b>, conçois l’amplificateur d’un capteur.</p>`,frame:chaineM}]};

/* paillasse : non-inverseur pour adapter un capteur au CAN */
const E24=[10,11,12,13,15,16,18,20,22,24,27,30,33,36,39,43,47,51,56,62,68,75,82,91];
const DEF={title:'Adapter un capteur à l’entrée d’un CAN',kick:'Paillasse virtuelle · amplificateur non inverseur',
mission(){return{um:PICK([.3,.4,.5,.6,.8]),E:3.3,R1:10}},
objs(){return[]},
init(){return{i:10,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un capteur de pression délivre de 0 à <b>${fr(M.um,1)} V</b>. Il attaque l’entrée d’un CAN 0 – 3,3 V à travers un amplificateur non inverseur, avec R₁ = 10 kΩ.</p><ol><li>Calcule le gain idéal G = 3,3 ÷ u<sub>max</sub>, puis R₂ idéale.</li><li>Choisis R₂ dans la série E24 : la plus grande valeur qui <b>ne fait pas saturer</b> le CAN.</li><li>Vérifie la tension maximale obtenue.</li></ol>`,
draw(S,M){const R2=E24[S.i],G=1+R2/M.R1,us=Math.min(3.3,G*M.um);let s=`<g transform="translate(-60,-10) scale(.8)">${ali(0,0,'10 kΩ',R2+' kΩ')}</g>`;
  s+=plot(380,40,200,230,[0,M.um],[0,4],[{pts:[[0,0],[M.um,G*M.um]],c:ACC},{pts:[[0,3.3],[M.um,3.3]],c:C3,dash:1}],'u_{e} (V)','u_{s} (V)',{tx:[0,M.um],ty:[0,1,2,3,4]});
  s+=`<rect x="20" y="320" width="560" height="85" rx="12" style="fill:var(--soft)"/>`+T(40,350,'R₂ = '+R2+' kΩ   ·   G = '+fr(G,2),{s:16,b:1,a:'start'})+T(40,385,'u_{s,max} = '+fr(G*M.um,2)+' V'+(G*M.um>3.3?'  → saturation !':''),{s:16,b:1,a:'start',c:G*M.um>3.3?C3:AI});return s},
controls(){return[{label:'R₂ (série E24, kΩ)',items:[{t:'◀',a:'i-'},{t:'▶',a:'i+'}]},{label:'Calcul',items:[{inp:'r',ph:'R₂ idéale =',u:'kΩ'},{t:'Vérifier',a:'calc'},{t:'Valider le choix',a:'ok'}]}]},
act(a,S,M,E){if(a==='i-'||a==='i+'){S.i=Math.max(0,Math.min(E24.length-1,S.i+(a==='i+'?1:-1)));return true}
  const r0=(3.3/M.um-1)*M.R1;
  if(a==='calc'){const x=E.inp('r');S.ans.r=E.cmp(x,r0,Math.abs(x-r0)<=.02*r0);return S.ans.r?E.ok('R₂ idéale = (G − 1) × R₁ = '+fr(r0,1)+' kΩ.'):E.err('G = 1 + R₂ / R₁ ⇒ R₂ = (G − 1) R₁.','r')}
  if(a==='ok'){if(!S.ans.r)return E.err('Calcule d’abord R₂ idéale.','calc');const best=[...E24].reverse().find(x=>x<=r0+1e-9);const R2=E24[S.i];if(R2>r0+1e-9)return E.err('Avec '+R2+' kΩ, la sortie dépasse 3,3 V : le CAN sature.','sat');S.ans.ok=R2===best;return S.ans.ok?E.ok('Choix optimal : '+R2+' kΩ, u_s max = '+fr((1+R2/10)*M.um,2)+' V.'):E.err('Pas de saturation, mais une valeur E24 plus proche de '+fr(r0,1)+' kΩ exploite mieux la pleine échelle.','opt')}},
hint(S,M){return 'R₂ = (3,3 / '+fr(M.um,1)+' − 1) × 10 kΩ ; prends la valeur E24 juste en dessous.'},
bilan(S,M){return{items:[[!!S.ans.r,'Gain et R₂ calculés',''],[!!S.ans.ok,'Valeur normalisée optimale','sans saturation']],html:'<p class="small">On choisit en général un ALI « rail-to-rail » alimenté en 3,3 V pour que sa sortie atteigne bien 0 et 3,3 V.</p>'}},
demo:[['f',(S,M,B)=>{const r0=(3.3/M.um-1)*10;B.input('r',fr(r0,2));B.act('calc');const best=[...E24].reverse().find(x=>x<=r0+1e-9);while(E24[B.S.i]<best)B.act('i+');while(E24[B.S.i]>best)B.act('i-');B.act('ok')}]]};

window.CHAP={num:5,level:'bts',fam:'sig',drill:'bts-sig05',chip:'5',theme:'ondes',themeName:'BTS Ciel · Ondes et signaux',title:'Chaîne de mesure, capteurs et conditionnement',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'ali',label:'Les montages à ALI',type:'slides',kick:'Animation',slides:[{title:'Non inverseur',dur:7,html:'<p>Gain positif, au moins égal à 1.</p>',frame:p=>ali(p)},{title:'Inverseur',dur:7,html:'<p>Gain négatif ; impédance d’entrée R₁.</p>',frame:p=>ali(p,1)},{title:'Suiveur',dur:7,html:'<p>Gain 1, adaptateur d’impédance.</p>',frame:suiveur}]},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
