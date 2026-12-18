{
/* BTS Ciel · Électricité · Chapitre 1 · Lois générales de l'électricité */
//@include btskit.js
/* circuit de base : générateur + 2 résistances en série */
function serie(p,o={}){let s='';s+=BK.wire([[120,230],[120,110],[300,110]])+BK.wire([[360,110],[480,110],[480,200]])+BK.wire([[480,260],[480,330],[120,330],[120,290]]);
  s+=BK.gen(120,260,'E')+BK.R(330,110,'R₁')+BK.R(480,230,'R₂',true);
  if(o.I!==false&&p>.15){const k=(p*3)%1;[[120+0,110],[300,110]];s+=BK.I(200,110,'r','I')}
  if(p>.35)s+=BK.U(360,140,300,140,'U₁',C2,-1);if(p>.5)s+=BK.U(510,260,510,200,'U₂',C2,1);if(p>.65)s+=BK.U(80,290,80,230,'E',C1,-1);
  if(o.maille&&p>.75){s+=`<path d="M200 300A90 70 0 1 1 400 300" style="fill:none;stroke:${ACC};stroke-width:2.5;stroke-dasharray:7 6"/>`+arrow(395,296,402,306,ACC)+T(300,385,'maille : E − U₁ − U₂ = 0',{s:18,b:1,c:AI})}
  return s}
/* charges qui circulent */
function flux(p,I=1){const L=[[120,330],[120,110],[480,110],[480,330],[120,330]];const seglen=[220,360,220,360],tot=1160;let s=BK.wire([[120,110],[480,110],[480,330],[120,330],[120,110]])+`<rect x="100" y="190" width="40" height="60" style="fill:var(--bg)"/>`+BK.gen(120,220,'E')+`<rect x="280" y="96" width="40" height="28" style="fill:var(--bg)"/>`+BK.R(300,110,'R',false);
  for(let k=0;k<16;k++){let d=((k/16+p*I*.6)%1)*tot,i=0;while(d>seglen[i]){d-=seglen[i];i++}const [x0,y0]=L[i],[x1,y1]=L[i+1],u=d/seglen[i];s+=`<circle cx="${x0+(x1-x0)*u}" cy="${y0+(y1-y0)*u}" r="6" style="fill:${C2}"/>`}
  return s+T(300,380,'le courant a la même intensité en tout point d’une branche',{s:16,b:1,c:AI})+T(300,40,'sens conventionnel : du + vers le − à l’extérieur du générateur',{s:14,c:MUT})}
function noeud(p){let s='';const c=[300,210];s+=BK.wire([[90,210],[300,210]])+BK.wire([[300,210],[500,90]])+BK.wire([[300,210],[500,210]])+BK.wire([[300,210],[500,330]])+BK.dot(300,210);
  s+=BK.I(190,210,'r','I = 0,50 A');if(p>.25)s+=BK.I(420,138,'r','I₁ = 0,20 A');if(p>.4)s+=BK.I(420,210,'r','I₂ = 0,18 A');if(p>.55)s+=BK.I(420,282,'r','I₃ = ?');
  if(p>.75)s+=T(300,385,'I = I₁ + I₂ + I₃ ⇒ I₃ = 0,50 − 0,20 − 0,18 = 0,12 A',{s:17,b:1,c:AI});return s+T(300,40,'somme des courants entrants = somme des courants sortants',{s:15,b:1})}
function ohm(p){const R=220,pts=[];for(let u=0;u<=10;u+=.5)pts.push([u,u/R*1000]);const k=Math.max(2,Math.round(pts.length*ease(seg(p,0,.6))));let s=plot(90,50,420,270,[0,10],[0,50],[{pts:pts.slice(0,k),c:ACC}],'U (V)','I (mA)',{tx:[0,2,4,6,8,10],ty:[0,10,20,30,40,50]});
  if(p>.7)s+=T(300,385,'droite passant par l’origine : U = R × I, pente 1 ÷ R',{s:16,b:1,c:AI});return s}
function assoc(p){let s='';s+=T(150,50,'série',{s:18,b:1})+T(450,50,'parallèle (dérivation)',{s:18,b:1});
  s+=BK.wire([[40,130],[60,130]])+BK.R(90,130,'R₁')+BK.R(150,130,'R₂')+BK.R(210,130,'R₃')+BK.wire([[240,130],[260,130]]);
  s+=BK.wire([[350,90],[380,90],[380,190],[350,190]])+BK.wire([[350,140],[380,140]])+BK.wire([[520,90],[550,90],[550,190],[520,190]])+BK.wire([[520,140],[550,140]])+BK.wire([[320,140],[350,140]])+BK.wire([[550,140],[580,140]]);
  s+=BK.R(450,90,'R₁')+BK.R(450,140,'',false)+T(450,165,'R₂',{s:14,b:1})+BK.R(450,190,'')+T(450,215,'R₃',{s:14,b:1});
  s+=BK.wire([[380,90],[420,90]])+BK.wire([[480,90],[520,90]])+BK.wire([[380,140],[420,140]])+BK.wire([[480,140],[520,140]])+BK.wire([[380,190],[420,190]])+BK.wire([[480,190],[520,190]]);
  if(p>.35)s+=T(150,280,'R_{éq} = R₁ + R₂ + R₃',{s:19,b:1,c:AI});if(p>.55)s+=T(450,280,'1 / R_{éq} = 1 / R₁ + 1 / R₂ + 1 / R₃',{s:17,b:1,c:AI});
  if(p>.75)s+=T(300,350,'deux résistances en parallèle : R_{éq} = R₁R₂ ÷ (R₁ + R₂)',{s:16,b:1})+T(300,385,'R_{éq} série > plus grande ; R_{éq} parallèle < plus petite',{s:14,c:MUT});return s}
function diviseur(p,R1=10,R2=4.7,E=5){let s=BK.wire([[150,80],[300,80],[300,110]])+BK.wire([[300,170],[300,230]])+BK.wire([[300,290],[300,340],[150,340]])+BK.wire([[150,80],[150,180]])+BK.wire([[150,240],[150,340]])+BK.gen(150,210,'E = '+fr(E,1)+' V')+BK.R(300,140,'R₁ = '+fr(R1,1)+' kΩ',true)+BK.R(300,260,'R₂ = '+fr(R2,1)+' kΩ',true);
  s+=BK.wire([[300,200],[430,200]])+BK.dot(300,200)+BK.dot(300,340)+BK.wire([[300,340],[430,340]])+`<circle cx="430" cy="200" r="5" style="fill:var(--card);stroke:${INK};stroke-width:2"/><circle cx="430" cy="340" r="5" style="fill:var(--card);stroke:${INK};stroke-width:2"/>`;
  if(p>.3)s+=BK.U(450,330,450,210,'U_{S}',C2,1);if(p>.55)s+=T(300,40,'U_{S} = E × R₂ ÷ (R₁ + R₂)',{s:20,b:1,c:AI});if(p>.8)s+=T(300,392,'U_{S} = '+fr(E,1)+' × '+fr(R2,1)+' ÷ '+fr(R1+R2,1)+' = '+fr(E*R2/(R1+R2),2)+' V (sortie à vide)',{s:16,b:1});return s}
function joule(p){let s=BK.R(300,170,'',false,INK,`color-mix(in srgb,#e33 ${Math.round(60*p)}%,var(--card))`);s+=BK.wire([[150,170],[270,170]])+BK.wire([[330,170],[450,170]]);
  for(let i=0;i<5;i++){const y=140-((p*80+i*16)%80);s+=`<path d="M${270+i*15} ${y}q5 -8 0 -16" style="fill:none;stroke:#e33;stroke-width:2;opacity:${.3+.6*p}"/>`}
  s+=T(300,240,'P = U × I = R × I² = U² ÷ R',{s:20,b:1,c:AI});if(p>.4)s+=T(300,290,'énergie : W = P × Δt (en J ; 1 Wh = 3 600 J)',{s:16,b:1});if(p>.7)s+=T(300,335,'une résistance CMS 0603 supporte environ 0,1 W ;',{s:15,c:MUT})+T(300,360,'une résistance traversante classique 0,25 W',{s:15,c:MUT});return s}
function ledR(p,V=3.3,Vf=2,I=.01){let s=`<rect x="60" y="120" width="120" height="180" rx="10" style="fill:#2d3a4a"/>`+T(120,150,'micro-',{s:14,b:1,c:'#fff'})+T(120,170,'contrôleur',{s:14,b:1,c:'#fff'})+T(120,230,'broche',{s:13,c:'#cfe'})+T(120,250,'3,3 V',{s:13,c:'#cfe'});
  s+=BK.wire([[180,240],[260,240]])+BK.R(290,240,'R')+BK.wire([[320,240],[400,240],[400,250]])+BK.led(400,280,p>.5?1:0)+BK.wire([[400,310],[400,340]])+BK.gnd(400,340);
  if(p>.3)s+=BK.U(320,210,260,210,'U_{R}',C2,-1);if(p>.45)s+=BK.U(440,310,440,250,'V_{F} = '+fr(Vf,1)+' V',C2,1);
  if(p>.6)s+=T(300,60,'maille : V_{CC} = U_{R} + V_{F}',{s:18,b:1})+T(300,95,'R = (V_{CC} − V_{F}) ÷ I',{s:18,b:1,c:AI});if(p>.85)s+=T(300,395,'R = ('+fr(V,1)+' − '+fr(Vf,1)+') ÷ 0,010 = '+fr((V-Vf)/I,0)+' Ω → on prend 150 Ω (série E12)',{s:15,b:1});return s}
const SL=[
 {title:'Intensité et tension',dur:12,html:`<p>L’<b>intensité</b> I du courant est un débit de charges électriques : I = Q ÷ Δt, en ampères (A).</p><p>La <b>tension</b> U<sub>AB</sub> = V<sub>A</sub> − V<sub>B</sub> est une différence de potentiel, en volts (V). On la représente par une flèche qui pointe vers A.</p><p class="small">Convention récepteur : flèches de U et I opposées. Convention générateur : flèches dans le même sens.</p>`,frame:p=>serie(p)},
 {title:'Le courant circule',dur:9,html:`<p>Dans une branche, les charges circulent comme dans un tuyau : l’intensité est la <b>même en tout point d’une branche</b>.</p><p>Un ampèremètre se branche <b>en série</b> ; un voltmètre <b>en dérivation</b>.</p>`,frame:p=>flux(p)},
 {title:'La loi des nœuds',dur:11,html:`<p>Un <b>nœud</b> relie au moins trois fils. Les charges ne s’y accumulent pas :</p><p class="f">ΣI_{entrants} = ΣI_{sortants}</p>`,frame:noeud},
 {title:'La loi des mailles',dur:11,html:`<p>Une <b>maille</b> est un chemin fermé. En la parcourant, la somme algébrique des tensions est nulle :</p><p class="f">E − U₁ − U₂ = 0</p><p class="small">On compte + une tension dont la flèche est dans le sens du parcours, − sinon.</p>`,frame:p=>serie(p,{maille:1})},
 {title:'La loi d’Ohm',dur:10,html:`<p>Pour un conducteur ohmique en convention récepteur :</p><p class="f">U = R × I</p><p>R en ohms (Ω). Sa caractéristique I(U) est une droite passant par l’origine.</p>`,frame:ohm},
 {title:'Associer des résistances',dur:12,html:`<p><b>En série</b>, les résistances s’ajoutent. <b>En parallèle</b>, ce sont les conductances G = 1 ÷ R qui s’ajoutent.</p><p class="f">R_{éq} = \\frac{R₁ R₂}{R₁ + R₂}</p><p class="small">Deux résistances égales R en parallèle : R ÷ 2.</p>`,frame:assoc},
 {title:'Le pont diviseur de tension',dur:13,html:`<p>Deux résistances en série partagent la tension E. À vide (aucun courant prélevé en sortie) :</p><p class="f">U_{S} = E × \\frac{R₂}{R₁ + R₂}</p><p>C’est le montage de base pour abaisser une tension avant l’entrée d’un CAN ou lire un capteur résistif.</p>`,frame:p=>diviseur(p)},
 {title:'Puissance et effet Joule',dur:12,html:`<p>Un dipôle reçoit la puissance P = U × I (en W). Une résistance la dissipe en chaleur :</p><p class="f">P = R × I² = \\frac{U²}{R}</p><p>Il faut vérifier que la puissance dissipée ne dépasse pas la <b>puissance nominale</b> du composant.</p>`,frame:joule},
 {title:'Application : allumer une LED',dur:15,html:`<p>Une sortie de microcontrôleur délivre V<sub>CC</sub> = 3,3 V et ne doit pas fournir plus d’environ 20 mA. La LED a une tension de seuil V<sub>F</sub> ≈ 2,0 V.</p><p>La loi des mailles et la loi d’Ohm donnent la résistance de protection :</p><p class="f">R = \\frac{V_{CC} − V_{F}}{I}</p>`,frame:p=>ledR(p)}];

const EXO={vars:()=>({R1:PICK([100,220,330,470]),R2:PICK([150,220,680,1000]),E:PICK([5,9,12]),Ra:PICK([1,2.2,4.7]),Rb:PICK([10,22,47]),Vf:PICK([1.8,2.1,3.0]),V:PICK([3.3,5])}),stages:[
 {title:'Résistances en série',kind:'num',html:v=>`<p>R₁ = ${v.R1} Ω et R₂ = ${v.R2} Ω sont en série.</p>`,q:'Résistance équivalente (en Ω) ?',u:'Ω',a:v=>v.R1+v.R2,tol:.01,hints:['En série, les résistances s’ajoutent.'],frame:p=>serie(1,{I:false})},
 {title:'Résistances en parallèle',kind:'num',html:v=>`<p>R₁ = ${v.R1} Ω et R₂ = ${v.R2} Ω sont maintenant en parallèle.</p>`,q:'Résistance équivalente (en Ω) ?',u:'Ω',a:v=>v.R1*v.R2/(v.R1+v.R2),tol:.01,hints:['R_éq = R₁R₂ / (R₁ + R₂). Elle est plus petite que la plus petite des deux.'],frame:p=>assoc(1)},
 {title:'Le pont diviseur',kind:'num',html:v=>`<p>E = ${v.E} V ; R₁ = ${fr(v.Rb,1)} kΩ (en haut) ; R₂ = ${fr(v.Ra,1)} kΩ (en bas). Sortie à vide.</p>`,q:'Tension de sortie U<sub>S</sub> (en V) ?',u:'V',a:v=>v.E*v.Ra/(v.Ra+v.Rb),tol:.01,hints:['U_S = E × R₂ / (R₁ + R₂).'],frame:(p,c,v)=>diviseur(1,v.Rb,v.Ra,v.E)},
 {title:'La résistance de la LED',kind:'num',html:v=>`<p>V<sub>CC</sub> = ${fr(v.V,1)} V ; V<sub>F</sub> = ${fr(v.Vf,1)} V ; on veut I = 10 mA.</p>`,q:'Résistance R (en Ω) ?',u:'Ω',a:v=>(v.V-v.Vf)/.01,tol:.01,hints:['Loi des mailles : V_CC = U_R + V_F.','R = (V_CC − V_F) / I, avec I en ampères.'],frame:(p,c,v)=>ledR(1,v.V,v.Vf)},
 {title:'La puissance dissipée',kind:'num',html:v=>`<p>Dans le montage précédent, I = 10 mA et R = ${fr((v.V-v.Vf)/.01,0)} Ω.</p>`,q:'Puissance dissipée par R (en mW) ?',u:'mW',a:v=>(v.V-v.Vf)/.01*1e-4*1000,tol:.01,hints:['P = R × I².','Convertis en mW.'],frame:joule},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Appliquer les lois des nœuds, des mailles et d’Ohm.</li><li>Calculer une résistance équivalente et un pont diviseur.</li><li>Dimensionner une résistance de protection et vérifier sa puissance.</li></ul></div><p>Dans <b>Manipuler</b>, branche une LED sur une carte.</p>`,frame:p=>ledR(1)}]};

/* paillasse : dimensionner la résistance d'une LED */
const E12=[10,12,15,18,22,27,33,39,47,56,68,82].flatMap(x=>[x,x*10,x*100]).sort((a,b)=>a-b);
const LEDS={rouge:1.8,verte:2.1,jaune:2.0,bleue:3.0};
const DEF={title:'Brancher une LED sur une carte',kick:'Paillasse virtuelle · loi des mailles et loi d’Ohm',
mission(){const V=PICK([3.3,5]);const col=PICK(V===3.3?['rouge','verte','jaune']:['rouge','verte','jaune','bleue']);return{V,col,Vf:LEDS[col],I:PICK([5,8,10,12])/1000}},
objs(){return[]},
init(){return{i:E12.indexOf(470),on:false,ans:{},meas:false}},
missionHTML:M=>`<p><b>Mission :</b> une broche de sortie (V<sub>CC</sub> = ${fr(M.V,1)} V, 20 mA au maximum) doit allumer une LED <b>${M.col}</b> (V<sub>F</sub> = ${fr(M.Vf,1)} V) parcourue par environ <b>${fr(M.I*1000,0)} mA</b>.</p><ol><li>Calcule la résistance théorique R = (V<sub>CC</sub> − V<sub>F</sub>) ÷ I.</li><li>Choisis dans la série E12 la valeur normalisée <b>la plus proche au-dessus</b> (pour ne pas dépasser le courant).</li><li>Mets sous tension, mesure I à l’ampèremètre, puis calcule la puissance dissipée par R (résistance 0,25 W).</li></ol>`,
draw(S,M){const R=E12[S.i],I=S.on?Math.max(0,(M.V-M.Vf)/R):0;let s=BK.board(20,40,560,300);
  s+=`<rect x="40" y="120" width="110" height="150" rx="8" style="fill:#2d3a4a"/>`+T(95,150,'carte',{s:14,b:1,c:'#fff'})+T(95,175,fr(M.V,1)+' V',{s:14,c:'#cfe'})+T(95,250,S.on?'● ON':'○ OFF',{s:14,b:1,c:S.on?'#7f7':'#aaa'});
  s+=BK.wire([[150,200],[200,200]],'#c33',3)+BK.R(230,200,eng(R,'Ω',2))+BK.wire([[260,200],[300,200]],'#c33',3);
  s+=`<rect x="300" y="160" width="100" height="80" rx="8" style="fill:#555"/>`+T(350,190,'mA',{s:14,b:1,c:'#fff'})+T(350,222,S.meas?fr(I*1000,1):'—',{s:20,b:1,c:'#7f7'});
  s+=BK.wire([[400,200],[460,200],[460,215]],'#c33',3)+BK.led(460,245,S.on?Math.min(1,I/0.012):0)+BK.wire([[460,275],[460,310],[150,310],[150,260]],'#333',3);
  const P=R*I*I;s+=T(300,375,'R = '+eng(R,'Ω',2)+'   ·   série E12',{s:15,b:1});if(S.on&&I>.02)s+=T(300,400,'⚠ courant supérieur à 20 mA : la broche est en danger !',{s:15,b:1,c:C3});else if(S.on&&P>.25)s+=T(300,400,'⚠ la résistance chauffe trop',{s:15,b:1,c:C3});return s},
controls(S){return[{label:'Résistance (série E12)',items:[{t:'◀ plus petite',a:'dn'},{t:'plus grande ▶',a:'up'},{t:'×10',a:'x10'},{t:'÷10',a:'d10'}]},{label:'Calcul',items:[{inp:'r',ph:'R théorique =',u:'Ω'},{t:'Vérifier',a:'calc'}]},{label:'Mesure',items:[{t:S.on?'Couper':'Mettre sous tension',a:'pow'},{t:'Lire l’ampèremètre',a:'meas'},{inp:'p',ph:'P =',u:'mW'},{t:'Vérifier P',a:'pc'}]},{label:'Conclusion',items:[{t:'Valider le montage',a:'ok'}]}]},
act(a,S,M,E){const mv=d=>{S.i=Math.max(0,Math.min(E12.length-1,S.i+d));S.meas=false;return true};
  if(a==='dn')return mv(-1);if(a==='up')return mv(1);if(a==='x10')return mv(12);if(a==='d10')return mv(-12);
  if(a==='calc'){const r0=(M.V-M.Vf)/M.I,r=E.inp('r');S.ans.r=E.cmp(r,r0,Math.abs(r-r0)<=.02*r0);return S.ans.r?E.ok('Exact : R = '+fr(r0,0)+' Ω. Cherche la valeur E12 juste au-dessus.'):E.err('R = (V_CC − V_F) / I, avec I en ampères.','r')}
  if(a==='pow'){S.on=!S.on;S.meas=false;return E.say(S.on?'Montage sous tension.':'Montage hors tension.')}
  if(a==='meas'){if(!S.on)return E.err('Mets d’abord le montage sous tension.','pow');S.meas=true;const I=(M.V-M.Vf)/E12[S.i];S.ans.m=true;return E.say('L’ampèremètre affiche '+fr(I*1000,1)+' mA.')}
  if(a==='pc'){if(!S.meas)return E.err('Mesure d’abord l’intensité.','meas');const R=E12[S.i],I=(M.V-M.Vf)/R,P0=R*I*I*1000,P=E.inp('p');S.ans.p=E.cmp(P,P0,Math.abs(P-P0)<=.04*P0);return S.ans.p?E.ok('P = R × I² = '+fr(P0,1)+' mW : très inférieur à 250 mW.'):E.err('P = R × I², avec R en Ω et I en A, puis × 1 000.','p')}
  if(a==='ok'){const r0=(M.V-M.Vf)/M.I,best=E12.find(x=>x>=r0*.999);if(!S.ans.r)return E.err('Calcule d’abord la résistance théorique.','r');if(E12[S.i]!==best)return E.err(E12[S.i]<best?'Cette résistance est trop petite : le courant dépasse la valeur visée.':'Une valeur E12 plus proche de '+fr(r0,0)+' Ω existe.','e12');if(!S.ans.p)return E.err('Mesure le courant et vérifie la puissance dissipée.','p');S.ans.ok=true;return E.ok('Montage validé : '+best+' Ω, I = '+fr((M.V-M.Vf)/best*1000,1)+' mA.')}},
hint(S,M){return 'R théorique = ('+fr(M.V,1)+' − '+fr(M.Vf,1)+') / '+fr(M.I,3)+'. Utilise ×10 et ÷10 pour changer de décade.'},
bilan(S,M){return{items:[[!!S.ans.r,'Résistance théorique calculée','loi des mailles + loi d’Ohm'],[!!S.ans.m,'Courant mesuré','ampèremètre en série'],[!!S.ans.p,'Puissance vérifiée','P = R I²'],[!!S.ans.ok,'Valeur normalisée correcte','série E12']],html:'<p class="small">On arrondit toujours vers la valeur normalisée supérieure pour protéger la broche et la LED.</p>'}},
demo:[['f',(S,M,B)=>{const r0=(M.V-M.Vf)/M.I,best=E12.find(x=>x>=r0*.999);B.input('r',fr(r0,1));B.act('calc');while(E12[B.S.i]<best)B.act('up');while(E12[B.S.i]>best)B.act('dn');B.act('pow');B.act('meas');const I=(M.V-M.Vf)/best;B.input('p',fr(best*I*I*1000,2));B.act('pc');B.act('ok')}]]};

window.CHAP={num:1,level:'bts',fam:'elec',drill:'bts-elec01',chip:'1',theme:'energie',themeName:'BTS Ciel · Électricité',title:'Lois générales de l’électricité',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'courant',label:'Voir le courant',type:'slides',kick:'Animation',slides:[{title:'Un courant faible',dur:8,html:'<p>Les charges avancent lentement : l’intensité est faible.</p>',frame:p=>flux(p,.5)},{title:'Un courant trois fois plus fort',dur:8,html:'<p>Trois fois plus de charges traversent une section chaque seconde : I triple.</p>',frame:p=>flux(p,1.5)}]},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
