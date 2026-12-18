{
/* BTS Ciel · Électricité · Chapitre 2 · Sources et modèle de Thévenin */
//@include btskit.js
function thev(p,E=4.5,r=1.5,Rc=null){let s=`<rect x="70" y="80" width="200" height="250" rx="16" style="fill:none;stroke:${MUT};stroke-width:2;stroke-dasharray:8 6"/>`+T(170,70,'source réelle',{s:14,b:1,c:MUT});
  s+=BK.wire([[130,170],[130,110],[200,110]])+BK.gen(130,200,'E')+BK.R(230,110,'r')+BK.wire([[260,110],[360,110]])+BK.wire([[130,230],[130,300],[360,300]]);
  s+=`<circle cx="360" cy="110" r="5" style="fill:var(--card);stroke:${INK};stroke-width:2"/><circle cx="360" cy="300" r="5" style="fill:var(--card);stroke:${INK};stroke-width:2"/>`+T(370,105,'A',{s:15,b:1,a:'start'})+T(370,315,'B',{s:15,b:1,a:'start'});
  if(Rc){s+=BK.wire([[360,110],[470,110],[470,175]])+BK.R(470,205,'R_{C}',true)+BK.wire([[470,235],[470,300],[360,300]])+BK.I(420,110,'r','I')}
  if(p>.3)s+=BK.U(330,290,330,120,'U',C2,-1);if(p>.55)s+=T(300,375,'U = E − r × I',{s:22,b:1,c:AI});return s}
function carac(p,E=4.5,r=1.5,pts0){const pts=[];for(let i=0;i<=20;i++){const I=i*.1;pts.push([I,E-r*I])}const k=Math.max(2,Math.round(21*ease(seg(p,0,.6))));let s=plot(90,50,420,260,[0,2],[0,5],[{pts:pts.slice(0,k),c:ACC},...(pts0?[{pts:pts0,dots:1,c:C3}]:[])],'I (A)','U (V)',{tx:[0,.5,1,1.5,2],ty:[0,1,2,3,4,5]});
  if(p>.65){s+=T(100,58+(5-E)/5*260,'E = U à vide',{s:14,b:1,a:'start',c:AI})+T(300,385,'pente = −r ; ordonnée à l’origine = E',{s:17,b:1,c:AI})}return s}
function icc(p){let s=thev(1);s+=BK.wire([[360,110],[440,110],[440,300],[360,300]],C3,3);s+=T(470,210,'court-',{s:15,b:1,a:'start',c:C3})+T(470,230,'circuit',{s:15,b:1,a:'start',c:C3});if(p>.4)s+=T(300,375,'U = 0 ⇒ I_{CC} = E ÷ r',{s:22,b:1,c:AI});if(p>.7)s+=T(300,405,'pile 4,5 V, r = 1,5 Ω : I_{CC} = 3 A, elle chauffe !',{s:15,c:MUT});return s}
function alim(p,lim=.2){const Rl=8,Iv=5/Rl,I=Math.min(Iv,lim),U=I*Rl;const cc=Iv>lim&&p>.4;let s=`<rect x="60" y="70" width="260" height="200" rx="14" style="fill:#d9dde3;stroke:${INK};stroke-width:2"/>`+T(190,95,'alimentation de laboratoire',{s:13,b:1,c:'#222'});
  s+=`<rect x="80" y="110" width="105" height="56" rx="6" style="fill:#132"/>`+T(175,148,fr(p>.4?U:5,2),{s:24,b:1,c:'#ff6',a:'end'})+T(132,185,'V',{s:13,b:1,c:'#222'});
  s+=`<rect x="200" y="110" width="105" height="56" rx="6" style="fill:#132"/>`+T(295,148,fr(p>.4?I:0,3),{s:24,b:1,c:'#f66',a:'end'})+T(252,185,'A',{s:13,b:1,c:'#222'});
  s+=`<rect x="85" y="215" width="40" height="22" rx="4" style="fill:${!cc?'#6c6':'#555'}"/>`+T(105,231,'CV',{s:12,b:1,c:'#fff'})+`<rect x="140" y="215" width="40" height="22" rx="4" style="fill:${cc?'#e44':'#555'}"/>`+T(160,231,'CC',{s:12,b:1,c:'#fff'});
  s+=BK.wire([[320,160],[440,160],[440,180]])+BK.R(440,210,'8 Ω',true)+BK.wire([[440,240],[440,260],[320,260]]);
  if(p>.6)s+=T(300,320,cc?'limitation active : I = I_{lim}, la tension chute':'mode tension constante (CV)',{s:16,b:1,c:cc?C3:AI});if(p>.8)s+=T(300,360,'toujours régler la limite de courant avant de brancher une carte',{s:15,c:MUT});return s}
function rend(p){let s=BK.chain([['batterie','7,4 V'],['régulateur','linéaire'],['carte','3,3 V · 0,1 A']],150,p);if(p>.45)s+=T(300,270,'η = P_{utile} ÷ P_{absorbée} = (3,3 × 0,1) ÷ (7,4 × 0,1) ≈ 45 %',{s:16,b:1,c:AI});if(p>.75)s+=T(300,310,'un convertisseur à découpage atteint 85 à 95 %',{s:15,b:1})+T(300,340,'la puissance perdue est dissipée en chaleur dans le régulateur',{s:14,c:MUT});return s}
const SL=[
 {title:'Une source idéale n’existe pas',dur:11,html:`<p>Une source de tension <b>idéale</b> maintiendrait la même tension quel que soit le courant demandé. Dans la réalité, la tension <b>baisse</b> quand le courant augmente.</p><p>On la modélise par un générateur idéal E en série avec une <b>résistance interne</b> r : c’est le <b>modèle de Thévenin</b>.</p>`,frame:p=>thev(p)},
 {title:'La caractéristique U(I)',dur:12,html:`<p>La loi des mailles dans le modèle donne :</p><p class="f">U = E − r I</p><p>La caractéristique est une droite décroissante. À vide (I = 0), U = E : on mesure E avec un voltmètre, qui ne consomme presque rien.</p>`,frame:p=>carac(p)},
 {title:'Une source branchée sur une charge',dur:13,html:`<p>Avec une charge R<sub>C</sub>, la loi des mailles donne le courant et la tension réellement disponibles :</p><p class="f">I = \\frac{E}{r + R_{C}}  ;  U = E × \\frac{R_{C}}{r + R_{C}}</p><p>C’est un pont diviseur entre r et R<sub>C</sub> : plus R<sub>C</sub> est faible, plus la tension chute.</p>`,frame:p=>thev(p,4.5,1.5,1)},
 {title:'Le courant de court-circuit',dur:10,html:`<p>En court-circuit, U = 0, donc :</p><p class="f">I_{CC} = \\frac{E}{r}</p><p>Pour une batterie lithium (r de quelques dizaines de mΩ), I<sub>CC</sub> atteint plusieurs dizaines d’ampères : danger d’incendie. Un fusible ou une protection électronique est indispensable.</p>`,frame:icc},
 {title:'L’alimentation de laboratoire',dur:12,html:`<p>Une alimentation stabilisée fonctionne en <b>tension constante</b> (CV) tant que le courant reste sous la limite I<sub>lim</sub> réglée. Au-delà, elle passe en <b>courant constant</b> (CC) et sa tension diminue.</p><p>C’est la protection de base d’une carte en cours de mise au point.</p>`,frame:p=>alim(p)},
 {title:'Puissance et rendement',dur:12,html:`<p>Le <b>rendement</b> compare la puissance utile à la puissance absorbée :</p><p class="f">η = \\frac{P_{u}}{P_{a}}</p><p>Un régulateur linéaire dissipe (U<sub>e</sub> − U<sub>s</sub>) × I : son rendement vaut environ U<sub>s</sub> ÷ U<sub>e</sub>.</p>`,frame:rend}];

const EXO={vars:()=>({E:PICK([4.5,6,9,12]),r:PICK([.5,1,1.5,2]),Rc:PICK([4,6,10,20]),Ue:PICK([5,7.4,9,12])}),stages:[
 {title:'Mesurer E',kind:'choice',html:`<p>On veut mesurer la force électromotrice E d’une pile.</p>`,q:'Quelle méthode convient ?',opts:['Mesurer U avec un voltmètre, la pile ne débitant aucun courant.','Mesurer U en court-circuitant la pile.','Mesurer I avec un ampèremètre seul.','Brancher une résistance très faible et mesurer U.'],a:0,why:[,'En court-circuit, U = 0.','On mesurerait I_CC, pas E.','La tension chuterait à cause de r.'],hints:['À vide, U = E − r × 0.'],frame:p=>thev(1)},
 {title:'Tension sous charge',kind:'num',html:v=>`<p>Source : E = ${fr(v.E,1)} V, r = ${fr(v.r,1)} Ω. Charge R<sub>C</sub> = ${v.Rc} Ω.</p>`,q:'Tension U aux bornes de la charge (en V) ?',u:'V',a:v=>v.E*v.Rc/(v.Rc+v.r),tol:.01,hints:['I = E / (r + R_C), puis U = R_C × I.'],frame:(p,c,v)=>thev(1,v.E,v.r,1)},
 {title:'Courant de court-circuit',kind:'num',html:v=>`<p>Même source : E = ${fr(v.E,1)} V, r = ${fr(v.r,1)} Ω.</p>`,q:'Intensité de court-circuit (en A) ?',u:'A',a:v=>v.E/v.r,tol:.01,hints:['U = 0 ⇒ I = E / r.'],frame:icc},
 {title:'Rendement d’un régulateur',kind:'num',html:v=>`<p>Un régulateur linéaire abaisse ${fr(v.Ue,1)} V en 3,3 V pour un courant de 0,20 A.</p>`,q:'Rendement (en %) ?',u:'%',a:v=>3.3/v.Ue*100,tol:.01,hints:['Le même courant traverse l’entrée et la sortie : η = U_s / U_e.'],frame:rend},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Modéliser une source réelle par E et r.</li><li>Calculer la tension sous charge et le courant de court-circuit.</li><li>Calculer un rendement.</li></ul></div><p>Dans <b>Manipuler</b>, caractérise une pile.</p>`,frame:p=>carac(1)}]};

/* paillasse : caractéristique d'une pile */
const RH=[100,47,22,10,6.8,4.7,3.3,2.2];
const DEF={title:'Caractériser une pile : E et r',kick:'Paillasse virtuelle · modèle de Thévenin',
mission(){return{E:RND(4.3,4.7,2),r:RND(.8,2.2,2),Rc:PICK([3,4,5])}},
objs(){return[]},
init(){return{pts:[],k:0,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> une pile « 4,5 V » usagée alimente un module de ${M.Rc} Ω. Va-t-elle fournir assez de tension ?</p><ol><li>Fais varier la résistance de charge et relève au moins <b>5 points</b> (I ; U).</li><li>Trace la caractéristique et déduis E (ordonnée à l’origine) et r (opposé de la pente).</li><li>Prévois la tension aux bornes du module de ${M.Rc} Ω.</li></ol>`,
draw(S,M){const R=RH[S.k],I=M.E/(M.r+R),U=R*I;let s=`<rect x="30" y="20" width="150" height="190" rx="12" style="fill:none;stroke:${MUT};stroke-width:2;stroke-dasharray:7 5"/>`+T(105,228,'pile usagée',{s:13,b:1,c:MUT});
  s+=BK.wire([[70,85],[70,50],[110,50]])+BK.gen(70,115,'')+BK.R(140,50,'r ?')+BK.wire([[170,50],[260,50],[260,85]])+BK.R(260,115,'',true)+T(278,120,fr(R,1)+' Ω',{s:14,b:1,a:'start'})+BK.wire([[260,145],[260,180],[70,180],[70,145]])+T(52,120,'E ?',{s:15,b:1,a:'end'});
  s+=BK.dmm(350,20,fr(U,2),'V','V')+BK.dmm(490,20,fr(I,3),'A','A','#9fd4f7');
  s+=plot(90,250,440,120,[0,2],[0,5],S.pts.length?[{pts:S.pts,dots:1,c:C3},...(S.ans.fit?[{pts:[[0,M.E],[2,M.E-2*M.r]],c:ACC}]:[])]:[],'I (A)','U (V)',{tx:[0,.5,1,1.5,2],ty:[0,1,2,3,4,5]});return s},
controls(){return[{label:'Charge',items:[{t:'◀ R plus grande',a:'dn'},{t:'R plus petite ▶',a:'up'},{t:'Relever le point',a:'pt'}]},{label:'Modèle',items:[{inp:'E',ph:'E =',u:'V'},{inp:'r',ph:'r =',u:'Ω'},{t:'Vérifier',a:'fit'}]},{label:'Prévision',items:[{inp:'U',ph:'U (module) =',u:'V'},{t:'Vérifier',a:'pre'}]}]},
act(a,S,M,E){if(a==='dn'){S.k=Math.max(0,S.k-1);return true}if(a==='up'){S.k=Math.min(RH.length-1,S.k+1);return true}
  if(a==='pt'){const R=RH[S.k],I=M.E/(M.r+R),U=R*I;if(S.pts.some(q=>Math.abs(q[0]-I)<1e-6))return E.err('Ce point est déjà relevé : change de charge.','dbl');S.pts.push([I,U]);return E.say('Point relevé : I = '+fr(I,3)+' A ; U = '+fr(U,2)+' V ('+S.pts.length+' points).')}
  if(a==='fit'){if(S.pts.length<5)return E.err('Relève au moins 5 points pour une droite fiable.','pts');const e=E.inp('E'),r=E.inp('r');const oe=E.cmp(e,M.E,Math.abs(e-M.E)<=.05),or=E.cmp(r,M.r,Math.abs(r-M.r)<=.08*M.r);S.ans.fit=oe&&or;if(!oe)return E.err('E est l’ordonnée à l’origine de la droite U(I).','E');if(!or)return E.err('r = −pente = (U₁ − U₂) / (I₂ − I₁), avec deux points éloignés.','r');return E.ok('Modèle trouvé : E = '+fr(M.E,2)+' V et r = '+fr(M.r,2)+' Ω.')}
  if(a==='pre'){if(!S.ans.fit)return E.err('Détermine d’abord E et r.','fit');const U0=M.E*M.Rc/(M.Rc+M.r),u=E.inp('U');S.ans.pre=E.cmp(u,U0,Math.abs(u-U0)<=.03*U0);return S.ans.pre?E.ok('Exact : U = '+fr(U0,2)+' V, soit '+fr(M.E-U0,2)+' V perdus dans la résistance interne.'):E.err('U = E × R_C / (R_C + r).','U')}},
hint(S){return S.pts.length<5?'Relève des points pour des charges variées (de 100 Ω à 2,2 Ω).':'Prends le premier et le dernier point pour calculer la pente.'},
bilan(S,M){return{items:[[S.pts.length>=5,'Caractéristique relevée',S.pts.length+' points'],[!!S.ans.fit,'E et r déterminés','E = '+fr(M.E,2)+' V ; r = '+fr(M.r,2)+' Ω'],[!!S.ans.pre,'Tension sous charge prévue','']],html:'<p class="small">Une pile usagée garde presque la même E, mais sa résistance interne augmente : c’est sous charge qu’on détecte son usure.</p>'}},
demo:[['f',(S,M,B)=>{for(let k=0;k<6;k++){B.act('pt');B.act('up')}B.input('E',fr(M.E,2));B.input('r',fr(M.r,2));B.act('fit');B.input('U',fr(M.E*M.Rc/(M.Rc+M.r),3));B.act('pre')}]]};

window.CHAP={num:2,level:'bts',fam:'elec',drill:'bts-elec02',chip:'2',theme:'energie',themeName:'BTS Ciel · Électricité',title:'Sources réelles et modèle de Thévenin',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'alim',label:'Limiter le courant',type:'slides',kick:'Animation',slides:[{title:'Limite à 1 A',dur:7,html:'<p>La charge de 8 Ω demande 0,625 A : la limite n’est pas atteinte (CV).</p>',frame:p=>alim(p,1)},{title:'Limite à 0,2 A',dur:7,html:'<p>La limite est atteinte : l’alimentation passe en CC et sa tension baisse à 1,6 V.</p>',frame:p=>alim(p,.2)}]},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
