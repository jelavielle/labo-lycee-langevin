{
/* Seconde · Chapitre 10 · Circuits électriques et loi d’Ohm */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const W=(pts,c='var(--ink)')=>`<path d="M${pts.map(p=>p.join(' ')).join(' L')}" style="fill:none;stroke:${c};stroke-width:3"/>`;
const gen=(x,y)=>`<rect x="${x-14}" y="${y-30}" width="28" height="60" style="fill:#fff;stroke:none"/><line x1="${x-8}" x2="${x+8}" y1="${y-8}" y2="${y-8}" style="stroke:var(--ink);stroke-width:3"/><line x1="${x-4}" x2="${x+4}" y1="${y+6}" y2="${y+6}" style="stroke:var(--ink);stroke-width:6"/>`+T(x+18,y-10,'+',{s:14,b:1,a:'start'});
const lamp=(x,y,on=1)=>`<circle cx="${x}" cy="${y}" r="16" style="fill:${on?'#ffe9a0':'#fff'};stroke:var(--ink);stroke-width:2.5"/><line x1="${x-11}" y1="${y-11}" x2="${x+11}" y2="${y+11}" style="stroke:var(--ink);stroke-width:2"/><line x1="${x+11}" y1="${y-11}" x2="${x-11}" y2="${y+11}" style="stroke:var(--ink);stroke-width:2"/>`;
const res=(x,y,v=false,lab='R')=>(v?`<rect x="${x-12}" y="${y-28}" width="24" height="56" style="fill:#fff;stroke:var(--ink);stroke-width:2.5"/>`:`<rect x="${x-28}" y="${y-12}" width="56" height="24" style="fill:#fff;stroke:var(--ink);stroke-width:2.5"/>`)+T(v?x+20:x,v?y+5:y-18,lab,{s:13,b:1,a:v?'start':'middle'});
const meter=(x,y,l)=>`<circle cx="${x}" cy="${y}" r="16" style="fill:#fff;stroke:var(--ink);stroke-width:2.5"/>`+T(x,y+6,l,{s:15,b:1});
/* 1. série / dérivation */
function montages(p){let s='';s+=W([[60,80],[260,80],[260,240],[60,240],[60,80]])+gen(60,160)+lamp(160,80)+lamp(260,160)+T(160,290,'série : une seule boucle',{s:14,b:1});
  if(p>.35){s+=W([[340,80],[560,80],[560,240],[340,240],[340,80]])+W([[460,80],[460,240]])+gen(340,160)+lamp(460,160)+lamp(560,160)+T(450,290,'dérivation : plusieurs boucles',{s:14,b:1})+`<circle cx="460" cy="80" r="5"/><circle cx="460" cy="240" r="5"/>`+T(470,70,'nœud',{s:12,a:'start',c:'var(--mut)'})}
  if(p>.75)s+=T(300,350,'une lampe grillée en série coupe tout ; en dérivation, l’autre reste allumée',{s:14,b:1,c:'var(--acc-ink)'});return s}
/* 2. intensité et loi des nœuds */
function noeuds(p,I1=.3,I2=.2){let s=W([[60,90],[400,90]])+W([[400,90],[540,60]])+W([[400,90],[540,150]])+`<circle cx="400" cy="90" r="6"/>`;const t=p*6;for(let i=0;i<9;i++){const u=((i/9+t*.12)%1);if(u<.6)s+=`<circle cx="${60+u/.6*340}" cy="90" r="5" style="fill:var(--acc)"/>`}
  s+=arrow(180,70,260,70,'var(--mouvement)')+T(220,55,'I = '+fr(I1+I2,2)+' A',{s:15,b:1,c:'var(--mouvement)'})+T(470,52,'I₁ = '+fr(I1,2)+' A',{s:14,b:1,a:'start'})+T(470,160,'I₂ = '+fr(I2,2)+' A',{s:14,b:1,a:'start'});
  if(p>.5)s+=T(300,230,'loi des nœuds : I = I₁ + I₂',{s:20,b:1,c:'var(--acc-ink)'});if(p>.75)s+=meter(120,300,'A')+T(150,305,'ampèremètre : branché en série',{s:14,a:'start'})+T(300,350,'en série, l’intensité est la même partout',{s:14,b:1});return s}
/* 3. tension et loi des mailles */
function mailles(p){let s=W([[80,90],[500,90],[500,290],[80,290],[80,90]])+gen(80,190)+res(230,90)+lamp(500,190)+res(330,290,false,'R₂');
  if(p>.2)s+=T(40,190,'6,0 V',{s:14,b:1,c:'var(--energie)',a:'end'});if(p>.4)s+=T(230,50,'2,5 V',{s:14,b:1,c:'var(--matiere)'});if(p>.55)s+=T(540,190,'1,5 V',{s:14,b:1,c:'var(--matiere)',a:'start'});if(p>.7)s+=T(330,330,'2,0 V',{s:14,b:1,c:'var(--matiere)'});
  if(p>.85)s+=T(300,380,'loi des mailles : 6,0 = 2,5 + 1,5 + 2,0',{s:17,b:1,c:'var(--acc-ink)'});s+=T(300,200,'voltmètre : en dérivation',{s:13,c:'var(--mut)'});return s}
/* 4. loi d’Ohm */
function ohm(p,R=100){const pts=[];for(let i=0;i<=8;i++)pts.push([i,i*R/100]);const Pl=plot(90,40,450,290,[0,9],[0,9],[{pts:pts.slice(0,Math.ceil(ease(seg(p,0,.5))*9)),dots:1,c:'var(--acc)'},...(p>.5?[{pts:[[0,0],[9,9*R/100]],c:'var(--acc)',w:2}]:[])],'I (mA)','U (V)',{tx:[0,3,6,9],ty:[0,3,6,9]});let s=Pl.svg;
  if(p>.65)s+=T(Pl.X(3),Pl.Y(7.5),'droite passant par l’origine',{s:14,b:1})+T(Pl.X(3),Pl.Y(6.6),'U = R × I',{s:20,b:1,c:'var(--acc-ink)'});if(p>.85)s+=T(Pl.X(6.5),Pl.Y(1.5),'pente : R = 1 000 Ω',{s:14,b:1});return s}
/* 5. point de fonctionnement */
function fonctionnement(p){const Pl=plot(90,40,450,290,[0,100],[0,7],[{pts:[[0,6],[100,6-.03*100]],c:'var(--energie)',w:3},...(p>.35?[{pts:[[0,0],[100,100*.05]],c:'var(--acc)',w:3}]:[])],'I (mA)','U (V)',{tx:[0,25,50,75,100],ty:[0,2,4,6]});let s=Pl.svg+T(Pl.X(15),Pl.Y(6)-10,'générateur',{s:13,b:1,c:'var(--energie)'});
  if(p>.35)s+=T(Pl.X(90),Pl.Y(4.8)-14,'conducteur ohmique',{s:13,b:1,c:'var(--acc-ink)'});const I=6/(.05+.03);if(p>.7)s+=`<circle cx="${Pl.X(I)}" cy="${Pl.Y(.05*I)}" r="7" style="fill:var(--mouvement)"/><line x1="${Pl.X(I)}" x2="${Pl.X(I)}" y1="${Pl.Y(.05*I)}" y2="${Pl.Y(0)}" style="stroke:var(--mouvement);stroke-dasharray:4 4"/><line x1="${Pl.X(0)}" x2="${Pl.X(I)}" y1="${Pl.Y(.05*I)}" y2="${Pl.Y(.05*I)}" style="stroke:var(--mouvement);stroke-dasharray:4 4"/>`+T(Pl.X(I)+10,Pl.Y(.05*I)+30,'point de fonctionnement',{s:13,b:1,c:'var(--mouvement)',a:'start'});return s}
/* 6. capteur : thermistance */
function capteur(p){const pts=[];for(let th=0;th<=100;th+=2)pts.push([th,10*Math.exp(-.035*(th-25))]);const Pl=plot(90,40,450,290,[0,100],[0,30],[{pts:pts.filter(q=>q[0]<=p*110),c:'var(--mouvement)',w:3}],'θ (°C)','R (kΩ)',{tx:[0,25,50,75,100],ty:[0,10,20,30]});let s=Pl.svg;
  if(p>.75)s+=T(Pl.X(55),Pl.Y(25),'thermistance CTN : R diminue quand θ augmente',{s:14,b:1,c:'var(--acc-ink)'})+T(Pl.X(55),Pl.Y(21),'courbe d’étalonnage : R mesurée → θ',{s:13});return s}

const SL_C=[
 {title:'Circuits série et dérivation',dur:10,html:`<p>Un circuit électrique comporte un générateur et des récepteurs reliés par des fils. Il fonctionne s’il est <b>fermé</b>.</p><ul><li><b>Série</b> : une seule boucle.</li><li><b>Dérivation</b> : plusieurs boucles reliées par des <b>nœuds</b>.</li></ul>`,frame:montages},
 {title:'Intensité et loi des nœuds',dur:11,html:`<p>L’intensité I (en ampères, A) mesure le débit de charges. Elle se mesure avec un <b>ampèremètre</b> branché <b>en série</b>.</p><ul><li>En série, l’intensité est la même partout.</li><li><b>Loi des nœuds</b> : la somme des intensités qui arrivent à un nœud est égale à la somme de celles qui en repartent.</li></ul>`,frame:p=>noeuds(p)},
 {title:'Tension et loi des mailles',dur:11,html:`<p>La tension U (en volts, V) se mesure avec un <b>voltmètre</b> branché <b>en dérivation</b>.</p><ul><li>En dérivation, les tensions sont égales.</li><li><b>Loi des mailles</b> : dans une maille, la tension du générateur est égale à la somme des tensions des récepteurs.</li></ul>`,frame:mailles},
 {title:'La loi d’Ohm',dur:10,html:`<p>Pour un conducteur ohmique, la tension est proportionnelle à l’intensité :</p><p class="f">U = R × I</p><p>U en V, R en ohms (Ω), I en A. Sa caractéristique U = f(I) est une droite passant par l’origine, de pente R.</p>`,frame:p=>ohm(p,100)},
 {title:'Le point de fonctionnement',dur:10,html:`<p>Quand on branche un dipôle sur un générateur, le courant et la tension prennent des valeurs communes : c’est l’intersection des deux caractéristiques, le <b>point de fonctionnement</b>.</p>`,frame:fonctionnement},
 {title:'Les capteurs électriques',dur:9,html:`<p>Un <b>capteur</b> convertit une grandeur physique en grandeur électrique. Exemples : thermistance (CTN : R varie avec la température), photorésistance (R varie avec la lumière).</p><p>On l’utilise grâce à une <b>courbe d’étalonnage</b>.</p>`,frame:capteur}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>({I1:PICK([.12,.2,.25,.35]),I2:PICK([.08,.15,.3]),Ug:PICK([6,9,12]),U1:PICK([2.5,3,4]),R:PICK([47,100,220,330,470]),I:PICK([10,20,25,40])}),stages:[
 {title:'Loi des nœuds',kind:'num',html:v=>`<p>Deux lampes en dérivation sont traversées par I₁ = ${fr(v.I1,2)} A et I₂ = ${fr(v.I2,2)} A.</p>`,q:'Intensité dans la branche principale ?',u:'A',a:v=>v.I1+v.I2,tol:.01,hints:['I = I₁ + I₂.'],frame:(p,c,v)=>noeuds(1,v.I1,v.I2)},
 {title:'Loi des mailles',kind:'num',html:v=>`<p>Un générateur de ${v.Ug} V alimente une résistance et une lampe en série. La tension aux bornes de la résistance vaut ${fr(v.U1,1)} V.</p>`,q:'Tension aux bornes de la lampe ?',u:'V',a:v=>v.Ug-v.U1,tol:.01,hints:['U<sub>G</sub> = U<sub>R</sub> + U<sub>L</sub>.'],frame:mailles},
 {title:'Loi d’Ohm',kind:'num',html:v=>`<p>Un conducteur ohmique de résistance R = ${v.R} Ω est traversé par I = ${v.I} mA.</p>`,q:'Tension à ses bornes ?',u:'V',a:v=>v.R*v.I/1000,tol:.01,hints:['U = R × I, avec I en ampères.'],frame:p=>ohm(1,100)},
 {title:'Calculer une résistance',kind:'num',html:v=>`<p>On mesure U = ${fr(v.R*v.I/1000,2)} V et I = ${v.I} mA.</p>`,q:'Calcule R.',u:'Ω',a:v=>v.R,tol:.01,hints:['R = U / I.'],frame:p=>ohm(1,100)},
 {title:'Brancher les appareils',kind:'choice',html:`<p>On veut mesurer la tension aux bornes d’une lampe.</p>`,q:'Le voltmètre se branche :',opts:['en dérivation aux bornes de la lampe','en série avec la lampe'],a:0,frame:mailles},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Utiliser les lois des nœuds et des mailles.</li><li>Appliquer la loi d’Ohm.</li><li>Exploiter une caractéristique et un capteur.</li></ul></div><p>Dans <b>Manipuler</b>, trace la caractéristique d’une résistance inconnue.</p>`,frame:fonctionnement}]};

/* paillasse : loi d’Ohm */
const DEF={views:[{id:'graph',t:()=>'📈 U = f(I)',empty:'Note au moins 2 mesures.',draw:(S,M)=>S.pts.length<2?'':plot(80,40,470,310,[0,90],[0,13],[{pts:S.pts,dots:1,c:'var(--acc)'}],'I (mA)','U (V)',{tx:[0,30,60,90],ty:[0,4,8,12]}).svg}],
title:'Déterminer une résistance inconnue',kick:'Paillasse virtuelle : loi d’Ohm',
mission(){return{R:PICK([150,220,330,470,680])}},
init(){return{U:0,pts:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> le générateur réglable alimente une résistance inconnue. Fais varier la tension, relève U et I avec le voltmètre et l’ampèremètre, puis détermine la résistance R.</p>`,
objs(){return[]},
I(S,M){return S.U/M.R*1000},
draw(S,M,E){let s=W([[100,100],[500,100],[500,300],[100,300],[100,100]])+gen(100,200)+meter(260,100,'A')+res(500,200,true,'R ?')+W([[500,150],[580,150],[580,250],[500,250]])+meter(580,200,'V');
  s+=`<rect x="160" y="340" width="150" height="50" rx="8" style="fill:#111"/>`+T(235,372,fr(DEF.I(S,M),1)+' mA',{s:18,b:1,c:'#7fffb0'})+`<rect x="330" y="340" width="150" height="50" rx="8" style="fill:#111"/>`+T(405,372,fr(S.U,2)+' V',{s:18,b:1,c:'#7fffb0'})+T(60,200,fr(S.U,1)+' V',{s:13,b:1,a:'end'});
  if(S.pts.length){s+=T(330,150,'relevés',{s:13,b:1});S.pts.slice(-5).forEach((q,i)=>s+=T(330,172+i*18,fr(q[0],1)+' mA ; '+fr(q[1],2)+' V',{s:12}))}return s},
controls(S,M){return[{label:'Générateur',items:[{t:'− 1 V',a:'m1'},{t:'+ 1 V',a:'p1'},{t:'+ 0,5 V',a:'p05'}]},{label:'Mesures',items:[{t:'Noter (I ; U)',a:'note'}]},{label:'Résultat',items:[{inp:'R',ph:'R =',u:'Ω'},{t:'Vérifier',a:'check'}]}]},
act(a,S,M,E){const st={m1:-1,p1:1,p05:.5}[a];if(st!=null){S.U=Math.max(0,Math.min(12,Math.round((S.U+st)*10)/10));return true}
  if(a==='note'){if(S.U===0)return E.say('Règle d’abord une tension non nulle.');if(S.pts.some(q=>q[1]===S.U))return E.say('Déjà noté.');S.pts.push([Math.round(DEF.I(S,M)*10)/10,S.U]);return true}
  if(a==='check'){if(S.pts.length<3)return E.say('Relève au moins 3 points.');const R=E.inp('R');S.ans.R=R;S.ans.ok=E.cmp(R,M.R,Math.abs(R-M.R)<=.04*M.R);return S.ans.ok?E.ok('Exact : R = '+M.R+' Ω.'):E.err('R = U / I, avec I en ampères (1 mA = 0,001 A).','R')}},
hint(S,M){if(S.pts.length<3)return 'Note plusieurs couples (I ; U) pour des tensions différentes.';return 'R = U / I, I en A : c’est la pente de U = f(I).'},
bilan(S,M,E){return{items:[[S.pts.length>=3,'Au moins 3 mesures'],[!!S.ans.ok,'Résistance déterminée','R = '+M.R+' Ω']],html:'<p class="small">La caractéristique est une droite passant par l’origine : c’est un conducteur ohmique.</p>'}},
demo:[['a','p1'],['a','p1'],['a','note'],['a','p1'],['a','p1'],['a','note'],['a','p1'],['a','p1'],['a','note'],['i','R',(S,M)=>String(M.R)],['a','check']]};

window.CHAP={num:10,level:'seconde',chip:'10',theme:'energie',themeName:'Seconde · Ondes et signaux',title:'Circuits électriques',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
