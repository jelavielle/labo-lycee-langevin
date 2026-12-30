{
/* Terminale STL · SPCL · Chapitre 4 · Mécanismes réactionnels et stéréochimie */
//@include stl2kit.js
//@include mecakit.js
//@use A chapters_stl1/pcm03.js
function biot(p,c=.10){const L=[0,.05,.1,.15,.2].map(x=>[x,52.7*.2*x*10]);let s=`<rect x="60" y="150" width="70" height="70" rx="8" style="fill:#ffe08a"/>`+T(95,240,'lumière',{s:12})+`<rect x="160" y="160" width="40" height="50" style="fill:var(--soft);stroke:${INK}"/>`+T(180,240,'polariseur',{s:12})+`<rect x="230" y="165" width="140" height="40" rx="20" style="fill:#cfe8ff;stroke:${INK}"/>`+T(300,240,'tube ℓ, solution c',{s:12})+`<rect x="400" y="160" width="40" height="50" style="fill:var(--soft);stroke:${INK}"/>`+T(420,240,'analyseur',{s:12});
 const a=-p*.6;s+=`<line x1="420" y1="185" x2="${420+25*Math.sin(a)}" y2="${185-25*Math.cos(a)}" style="stroke:${C3};stroke-width:3"/><line x1="180" y1="160" x2="180" y2="210" style="stroke:${C3};stroke-width:3"/>`;
 if(p>.5)s+=T(300,310,'loi de Biot : α = [α] × ℓ × c',{s:20,b:1,c:AI})+T(300,345,'α en degrés ; ℓ en dm ; c en g/mL',{s:14,c:MUT});return s}
const NEW=[
 SF('Sites donneurs et accepteurs','<p>Un <b>site donneur</b> de doublet est un atome riche en électrons (doublet non liant, liaison multiple, charge −). Un <b>site accepteur</b> est pauvre en électrons (charge partielle δ+, charge +).</p>',['C^{δ+}−O^{δ−} : O donneur, C accepteur','une flèche courbe va du donneur vers l’accepteur']),
 SF('Étapes d’un mécanisme','<p>Un mécanisme réactionnel décrit les étapes élémentaires : on représente chaque mouvement de doublet par une <b>flèche courbe</b>. On distingue addition, substitution, élimination, et les intermédiaires réactionnels.</p>',['substitution nucléophile : un nucléophile remplace un groupe partant','SN2 : une seule étape, inversion de configuration (Walden)','SN1 : passage par un carbocation plan, racémisation']),
 SF('Activité optique','<p>Une espèce chirale fait tourner le plan de polarisation de la lumière : elle est <b>optiquement active</b>. Deux énantiomères ont des pouvoirs rotatoires opposés (+ dextrogyre, − lévogyre) ; un <b>mélange racémique</b> (50/50) est inactif.</p>',['énantiomère +, énantiomère − : [α] opposés','mélange racémique : α = 0']),
 {title:'La loi de Biot',dur:14,html:'<p>Avec un <b>polarimètre</b>, on mesure l’angle α de rotation du plan de polarisation :</p><p class="f">α = [α] × ℓ × c</p><p>[α] est le pouvoir rotatoire spécifique, ℓ la longueur de solution traversée, c la concentration massique. On en déduit c, ou la pureté énantiomérique.</p>',frame:biot}];
const EXO={vars:()=>({al:PICK([52.7,66.5,-39]),l:PICK([1,2]),c:PICK([.05,.1,.2])}),stages:[
 {title:'Loi de Biot',kind:'num',html:v=>`<p>[α] = ${fr(v.al,1)} °·dm⁻¹·mL·g⁻¹ ; ℓ = ${v.l} dm ; c = ${fr(v.c,2)} g/mL.</p>`,q:'α (en °) ?',u:'°',a:v=>v.al*v.l*v.c,tol:.01,hints:['α = [α] ℓ c.'],frame:p=>biot(1)},
 {title:'Concentration',kind:'num',html:v=>`<p>On mesure α = ${fr(v.al*v.l*v.c,2)}° avec ℓ = ${v.l} dm et [α] = ${fr(v.al,1)}.</p>`,q:'c (en g/mL) ?',u:'g/mL',a:v=>v.c,tol:.01,hints:['c = α / ([α] ℓ).'],frame:p=>biot(1)},
 {title:'Mécanisme',kind:'choice',html:'<p>Une substitution sur un carbone asymétrique donne un mélange racémique.</p>',q:'Quel mécanisme est le plus probable ?',opts:['SN1 (carbocation plan)','SN2 (une seule étape)','Addition','Élimination'],a:0,why:[,'SN2 donne une inversion de configuration, pas un racémique.','Ce n’est pas une addition.','Ce n’est pas une élimination.'],hints:['Un intermédiaire plan peut être attaqué des deux côtés.'],frame:NEW[1].frame},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:'<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Repérer sites donneurs et accepteurs, écrire des flèches courbes.</li><li>Relier SN1/SN2 et stéréochimie.</li><li>Utiliser la loi de Biot.</li></ul></div>',frame:p=>biot(1)}]};
window.CHAP=ST2({n:4,f:'spcl',th:'matiere',t:'Mécanismes réactionnels et stéréochimie',cours:[...NEW.slice(0,2),...CRS(A),...NEW.slice(2)],tabs:[MECASL.stlTab,{id:'exercice',label:'Exercice guidé',type:'exo',...EXO},TB(A,'chiralite')]});
}
{/* paillasse ajoutée : loi de Biot au polarimètre de Laurent */
//@include tpkit.js
ADD('biot','Polarimètre et loi de Biot',{title:'Vérifier la loi de Biot et doser du saccharose',kick:'Paillasse virtuelle : polarimètre de Laurent',
views:[{id:'graph',t:()=>'📈 α = f(c)',empty:'Note au moins 3 mesures.',draw:S=>S.pts.length<3?'':plot(80,40,440,290,[0,250],[0,35],[{pts:S.pts,dots:1,c:'var(--matiere)'}],'c (g/L)','α (°)',{tx:[0,50,100,150,200,250],ty:[0,5,10,15,20,25,30,35]}).svg}],
mission(){return{cx:PICK([65,90,135,170])}},init(){return{c:50,rot:0,pts:[],ans:null,x:false}},
missionHTML:()=>`<p><b>Mission :</b> le saccharose est une espèce chirale : sa solution fait tourner le plan de polarisation de la lumière d’un angle α = [α] × ℓ × c (ℓ = 2,00 dm). Pour chaque solution étalon, tourne l’analyseur jusqu’à l’égalité d’éclairement des deux plages, relève α, puis dose la solution inconnue.</p><p class="small">[α] = 66,5 °·dm⁻¹·g⁻¹·mL ; c en g/mL dans la formule.</p>`,
objs(){return[]},
alpha(c){return 66.5*2*c/1000},
draw(S,M){const c=S.x?M.cx:S.c,al=DB.alpha(c),d=S.rot-al,l=Math.max(0,Math.min(1,.5+d/6)),r=Math.max(0,Math.min(1,.5-d/6));return`<circle cx="200" cy="180" r="90" style="fill:#222"/><path d="M200 90 A90 90 0 0 0 200 270 Z" style="fill:rgba(255,220,120,${.15+.8*l})"/><path d="M200 90 A90 90 0 0 1 200 270 Z" style="fill:rgba(255,220,120,${.15+.8*r})"/>`+T(200,300,Math.abs(d)<.2?'égalité d’éclairement ✔':'plages inégales',{s:14,b:1})+T(430,150,(S.x?'solution inconnue':'c = '+c+' g/L'),{s:15,b:1})+T(430,185,'analyseur : '+fr(S.rot,1)+' °',{s:15,b:1})+LOG(S.pts.map(p=>p[0]+' g/L : '+fr(p[1],1)+' °'),380,220,5)},
controls(){return[{label:'Solution',items:[{t:'Étalon suivant (+50 g/L)',a:'c'},{t:'Solution inconnue',a:'x'}]},{label:'Analyseur',items:[{t:'+ 1°',a:'r1'},{t:'+ 0,1°',a:'r01'},{t:'− 0,1°',a:'rm'},{t:'Noter α',a:'note'}]},{label:'Dosage',items:[{inp:'cx',ph:'c =',u:'g/L'},{t:'Valider',a:'v'}]}]},
act(a,S,M,E){if(a==='c'){S.x=false;S.c=S.c>=250?50:S.c+50;S.rot=0;return true}if(a==='x'){S.x=true;S.rot=0;return true}
 const st={r1:1,r01:.1,rm:-.1}[a];if(st){S.rot=Math.round((S.rot+st)*10)/10;return true}
 const c=S.x?M.cx:S.c,al=DB.alpha(c);if(a==='note'){if(Math.abs(S.rot-al)>=.2)return E.err('Les deux plages n’ont pas le même éclairement : affine le réglage.','reg');if(S.x){S.ax=S.rot;return E.say('Solution inconnue : α = '+fr(S.rot,1)+' °.')}S.pts=S.pts.filter(p=>p[0]!==c);S.pts.push([c,S.rot]);return true}
 if(a==='v'){if(S.pts.length<3||S.ax==null)return E.err('Mesure au moins trois étalons, puis la solution inconnue.','peu');const v=E.inp('cx');S.ans=v;if(!E.cmp(v,M.cx,Math.abs(v-M.cx)<=6))return E.err('Reporte α de la solution inconnue sur la droite d’étalonnage.','cx');return E.ok('c ≈ '+M.cx+' g/L : α est proportionnel à c (loi de Biot).')}},
hint(){return 'Tourne l’analyseur par pas de 1°, puis de 0,1°.'},
bilan(S,M,E){return{items:[[S.pts.length>=3,'Droite d’étalonnage'],[S.ans!=null&&Math.abs(S.ans-M.cx)<=6,'Concentration de la solution inconnue',M.cx+' g/L']]}},
demo:[...[50,100,150].map(c=>[['f',(S,M,B)=>{S.x=false;S.c=c;S.rot=Math.round(DB.alpha(c)*10)/10;B.act('note')}]]).flat(),['f',(S,M,B)=>{B.act('x');S.rot=Math.round(DB.alpha(M.cx)*10)/10;B.act('note')}],['i','cx',(S,M)=>String(M.cx)],['a','v']]});
const DB=window.CHAP.tabs.find(t=>t.id==='biot').def;
}
