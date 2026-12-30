{
/* Première spécialité · Chapitre 2 · Tableau d’avancement et dosage par étalonnage */
const {t:T,arrow,bubble,ease,seg,lerp,plot,beaker,tube,spectro}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const bench=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
const rnd=(i,k)=>((Math.sin(i*12.9898+k*78.233)*43758.5453)%1+1)%1;
const AG='#9aa3ad',CUc='#c8743a',BLUE='rgba(40,110,220,';
const ion=(x,y,c,lab)=>`<circle cx="${x}" cy="${y}" r="11" style="fill:${c};stroke:var(--ink);stroke-width:1.2"/>`+T(x,y+4,lab,{s:9,b:1,c:'#fff'});

/* 1. état initial → état final */
function etats(p){let s=bench;const k=ease(seg(p,.3,.85));
  [[150,'État initial',0],[450,'État final',1]].forEach(([cx,lab,f])=>{const kk=f?k:0;s+=beaker(cx-70,200,140,184,.75,f?BLUE+(.08+.35*kk).toFixed(2)+')':'rgba(200,210,225,.25)','');
    s+=`<rect x="${cx-6}" y="150" width="12" height="${f?200:200}" rx="3" style="fill:${CUc};stroke:var(--ink)"/>`;
    if(f&&kk>0)for(let i=0;i<14*kk;i++)s+=`<path d="M${cx+6} ${250+i*7}l${8+rnd(i,1)*10} ${-4+rnd(i,2)*8}" style="stroke:${AG};stroke-width:3;stroke-linecap:round"/>`;
    s+=T(cx,135,lab,{b:1,s:16})});
  s+=arrow(240,290,350,290,'var(--ink)');
  if(p>.2)s+=T(150,410,'Ag⁺(aq), NO₃⁻(aq), Cu(s)',{s:12,c:'var(--mut)'});
  if(p>.85)s+=T(450,410,'Ag(s), Cu²⁺(aq), Cu(s) restant, NO₃⁻',{s:12,c:'var(--mut)'});
  if(p>.6)s+=bubble(160,30,300,'NO₃⁻ ne réagit pas : il est spectateur');return s}
/* 2. ajuster l’équation */
function ajuste(p){let s=T(300,110,'2 Ag⁺ + Cu → 2 Ag + Cu²⁺',{s:34,b:1});
  if(p>.25)s+=T(150,180,'Élément Ag : 2 = 2',{a:'start',s:20})+(p>.35?T(420,180,'✔',{s:22,b:1,c:'var(--acc)'}):'');
  if(p>.45)s+=T(150,225,'Élément Cu : 1 = 1',{a:'start',s:20})+(p>.55?T(420,225,'✔',{s:22,b:1,c:'var(--acc)'}):'');
  if(p>.65)s+=T(150,270,'Charge : 2 × (+1) = +2',{a:'start',s:20})+(p>.75?T(420,270,'✔',{s:22,b:1,c:'var(--acc)'}):'');
  if(p>.85)s+=bubble(70,320,460,'conservation des éléments et de la charge électrique');return s}
/* 3. avancement : barres */
function barres(x,n0,a,lab,col,y0=330,sc=40){return `<rect x="${x-22}" y="${y0-n0*sc}" width="44" height="${n0*sc}" rx="4" style="fill:${col};stroke:var(--ink);stroke-width:1.2"/>`+T(x,y0+22,lab,{b:1,s:16})+T(x,y0-n0*sc-8,fr(n0,2),{s:13})}
function avancement(p,nA=4,nB=3){const xm=Math.min(nA/2,nB);const x=xm*ease(seg(p,.1,.8));let s=`<line x1="40" x2="560" y1="330" y2="330" style="stroke:var(--ink);stroke-width:2"/>`;
  s+=barres(110,nA-2*x,2,'Ag⁺',AG)+barres(230,nB-x,1,'Cu',CUc)+barres(370,2*x,2,'Ag','#c9ced6')+barres(490,x,1,'Cu²⁺','rgba(40,110,220,.7)');
  s+=T(300,50,'x = '+fr(x,2)+' mol',{s:26,b:1,c:'var(--acc-ink)'});
  s+=T(170,85,'réactifs : on retire a x',{s:14,c:'var(--mut)'})+T(430,85,'produits : on ajoute c x',{s:14,c:'var(--mut)'});
  if(p>.85)s+=bubble(150,375,300,'Ag⁺ est épuisé : x_{max} = '+fr(xm,1)+' mol');return s}
/* 4. tableau d’avancement */
function tableau(p,rows=3){const X=[30,140,240,330,420,510],Y=[60,110,160,215,270];let s='';
  const cells=[['Équation','','2 Ag⁺','+ Cu','→ 2 Ag','+ Cu²⁺'],['État','x (mol)','','','',''],['Initial','0','4,0','3,0','0','0'],['En cours','x','4,0 − 2x','3,0 − x','2x','x'],['Final','x_{max}','4,0 − 2x_{max}','3,0 − x_{max}','2x_{max}','x_{max}']];
  for(let r=0;r<5;r++){if(r>=2&&p<.15+(r-2)*.25)break;s+=`<rect x="20" y="${Y[r]-30}" width="560" height="${r===1?40:50}" style="fill:${r===0?'var(--acc-soft)':'none'};stroke:var(--line)"/>`;cells[r].forEach((c,j)=>{s+=T(j<2?X[j]+45:X[j]+45,Y[r],c,{s:r>=3?14:16,b:r<2||j<2})})}
  if(p>.85)s+=bubble(60,330,480,'Réactifs : n₀ − a x  ·  produits : n₀ + c x');return s}
/* 5. réactif limitant : graphe n(x) */
function limitant(p,nA=4,nB=3){const xm=Math.min(nA/2,nB),xe=lerp(0,3.2,ease(seg(p,0,.6)));
  const P=plot(80,40,460,280,[0,3.2],[0,4.4],[{pts:[[0,nA],[Math.min(xe,nA/2),nA-2*Math.min(xe,nA/2)]],c:'#6d7480'},{pts:[[0,nB],[Math.min(xe,nB),nB-Math.min(xe,nB)]],c:CUc}],'x (mol)','n (mol)',{tx:[0,1,2,3],ty:[0,1,2,3,4]});let s=P.svg;
  if(p>.15)s+=T(P.X(.5)+40,P.Y(nA-1)-6,'n(Ag⁺) = 4,0 − 2x',{a:'start',s:13,b:1})+T(P.X(2.2),P.Y(nB-2.2)-14,'n(Cu) = 3,0 − x',{a:'start',s:13,b:1});
  if(p>.65)s+=`<line x1="${P.X(xm)}" x2="${P.X(xm)}" y1="${P.Y(0)}" y2="${P.Y(4.2)}" style="stroke:var(--acc);stroke-width:2.5;stroke-dasharray:6 4"/>`+T(P.X(xm),P.Y(0)+38,'x_{max} = '+fr(xm,1)+' mol',{b:1,s:15,c:'var(--acc-ink)'});
  if(p>.8)s+=bubble(300,30,250,'le plus petit x qui annule un réactif');return s}
/* 6. couleur et absorbance */
const WHEEL=[['rouge','#e53935'],['orange','#fb8c00'],['jaune','#fdd835'],['vert','#43a047'],['bleu','#1e88e5'],['violet','#8e24aa']];
function couleur(p){let s='';const cx=150,cy=200,R=100;
  WHEEL.forEach(([n,c],i)=>{const a0=(i*60-90-30)*Math.PI/180,a1=(i*60-90+30)*Math.PI/180;s+=`<path d="M${cx} ${cy}L${cx+R*Math.cos(a0)} ${cy+R*Math.sin(a0)}A${R} ${R} 0 0 1 ${cx+R*Math.cos(a1)} ${cy+R*Math.sin(a1)}z" style="fill:${c};opacity:${i===3&&p>.4?1:.85};stroke:var(--card);stroke-width:2"/>`;const am=(i*60-90)*Math.PI/180;s+=T(cx+(R+24)*Math.cos(am),cy+(R+24)*Math.sin(am)+4,n,{s:12,b:1})});
  if(p>.4){const a=(180-90)*Math.PI/180,b=(0-90)*Math.PI/180;s+=`<line x1="${cx+60*Math.cos(a)}" y1="${cy+60*Math.sin(a)}" x2="${cx+60*Math.cos(b)}" y2="${cy+60*Math.sin(b)}" style="stroke:var(--ink);stroke-width:3;stroke-dasharray:6 4"/>`}
  s+=`<rect x="360" y="110" width="80" height="170" rx="8" style="fill:rgba(150,40,160,${(.1+.6*ease(seg(p,.5,.8))).toFixed(2)});stroke:var(--ink);stroke-width:2"/>`+T(400,305,'permanganate',{s:13,b:1});
  for(let i=0;i<3;i++)s+=arrow(290,150+i*40,355,150+i*40,'var(--mut)');
  if(p>.3)s+=T(320,120,'lumière blanche',{s:12,c:'var(--mut)'});
  if(p>.4)s+=T(500,190,'vert absorbé',{s:14,b:1})+arrow(445,200,560,200,'#8e24aa');
  if(p>.75)s+=bubble(300,330,280,'couleur perçue : la complémentaire (violet-magenta)');return s}
/* 7. spectre d’absorption */
function spectre(p){const lm=528,pts=[];const lE=lerp(400,750,ease(seg(p,0,.6)));for(let l=400;l<=lE;l+=4)pts.push([l,1.1*Math.exp(-(((l-lm)/45)**2))+.04]);
  const P=plot(80,40,460,280,[400,750],[0,1.25],[{pts}],'λ (nm)','A',{tx:[400,500,600,700],ty:[0,.5,1]});let s=P.svg;
  for(let l=400;l<750;l+=10){const c=l<450?'#7b3fbf':l<490?'#1e88e5':l<560?'#43a047':l<590?'#fdd835':l<630?'#fb8c00':'#e53935';s+=`<rect x="${P.X(l)}" y="${P.Y(0)+19}" width="${P.X(l+10)-P.X(l)+.5}" height="6" style="fill:${c}"/>`}
  if(p>.65)s+=`<line x1="${P.X(lm)}" x2="${P.X(lm)}" y1="${P.Y(0)}" y2="${P.Y(1.14)}" style="stroke:var(--acc);stroke-width:2;stroke-dasharray:6 4"/>`+T(P.X(lm)+8,P.Y(1.15),'λ_{max} = 528 nm',{a:'start',b:1,s:15,c:'var(--acc-ink)'});
  if(p>.85)s+=bubble(330,110,220,'on mesure à λ_{max} : c’est le plus sensible');return s}
/* 8. échelle de teintes et droite d’étalonnage */
const CI=[1,2,3,4,5];
function echelle(p){let s=bench;CI.forEach((c,i)=>{if(p<i*.12)return;s+=tube(70+i*70,376,.85,BLUE+(.08+c*.11).toFixed(2)+')','')+T(70+i*70,404,fr(c,0),{s:13,b:1})});
  s+=T(250,415,'C (× 10⁻⁵ mol·L⁻¹)',{s:11,c:'var(--mut)'});
  if(p>.6)s+=tube(470,376,.85,BLUE+(.08+3.4*.11).toFixed(2)+')','')+T(470,404,'S ?',{s:13,b:1});
  if(p>.75)s+=bubble(250,40,330,'S est entre les étalons 3 et 4 : 3 < C < 4');return s}
function etalonnage(p,k=.21,Cx=3.4){const P=plot(80,40,460,280,[0,6],[0,1.4],[{pts:CI.slice(0,Math.ceil(5*ease(seg(p,0,.4)))).map(c=>[c,k*c]),dots:1}],'C (× 10⁻⁵ mol·L⁻¹)','A',{tx:[0,1,2,3,4,5,6],ty:[0,.5,1]});let s=P.svg;
  if(p>.4)s+=`<line x1="${P.X(0)}" y1="${P.Y(0)}" x2="${P.X(6*ease(seg(p,.4,.6)))}" y2="${P.Y(k*6*ease(seg(p,.4,.6)))}" style="stroke:var(--acc);stroke-width:2.5"/>`;
  if(p>.62)s+=T(P.X(1.3),P.Y(1.15),'A = k × C',{b:1,s:20,c:'var(--acc-ink)'});
  if(p>.72){const A=k*Cx;s+=`<path d="M${P.X(0)} ${P.Y(A)}H${P.X(Cx)}V${P.Y(0)}" style="fill:none;stroke:var(--ink);stroke-width:2;stroke-dasharray:5 4"/>`+`<circle cx="${P.X(Cx)}" cy="${P.Y(A)}" r="6" style="fill:var(--acc)"/>`+T(P.X(0)-6,P.Y(A)+4,fr(A,2),{a:'end',s:12,b:1})+(p>.85?T(P.X(Cx),P.Y(0)+40,'C_{S} = '+fr(Cx,1),{b:1,s:14,c:'var(--acc-ink)'}):'')}
  return s}
const SL_C=[
 {title:'État initial, état final',dur:8,html:`<p>Un <b>système chimique</b> est décrit par la nature, la quantité de matière et l’état physique des espèces présentes, ainsi que T et P.</p><p>Les <b>réactifs</b> sont consommés, les <b>produits</b> sont formés. Une espèce qui ne réagit pas est <b>spectatrice</b>.</p><p class="small">Ici : un fil de cuivre plongé dans une solution de nitrate d’argent.</p>`,frame:etats},
 {title:'L’équation de réaction',dur:7,html:`<p>On ajuste l’équation avec les <b>nombres stœchiométriques</b> (entiers les plus petits possibles) pour respecter la conservation des <b>éléments</b> et de la <b>charge électrique</b>.</p><p class="small">Les espèces spectatrices n’apparaissent pas dans l’équation.</p>`,frame:ajuste},
 {title:'L’avancement',dur:9,html:`<p>L’<b>avancement</b> x (en mol) suit l’évolution du système : x = 0 à l’état initial, x = x<sub>max</sub> à l’état final.</p><p>Quand la réaction avance de x : 2x mol d’Ag⁺ et x mol de Cu sont consommées, 2x mol d’Ag et x mol de Cu²⁺ sont formées.</p>`,frame:p=>avancement(p)},
 {title:'Le tableau d’avancement',dur:9,html:`<p>On écrit l’équation ajustée, puis les quantités initiales (n = m / M, n = C × V…) <b>sans tenir compte</b> des nombres stœchiométriques.</p><p>En cours de transformation, on <b>retire</b> a x aux réactifs et on <b>ajoute</b> c x aux produits.</p>`,frame:p=>tableau(p)},
 {title:'Le réactif limitant',dur:9,html:`<p>Le <b>réactif limitant</b> est entièrement consommé à l’état final. On calcule x<sub>max</sub> pour chaque réactif et on garde la <b>plus petite</b> valeur :</p><p class="f">x<sub>max</sub> = min( n₀(Ag⁺) / 2 ; n₀(Cu) / 1 ) = min(2,0 ; 3,0) = 2,0 mol</p><p class="small">Si n₀(A) / a = n₀(B) / b, le mélange est <b>stœchiométrique</b> : tous les réactifs disparaissent.</p>`,frame:p=>limitant(p)},
 {title:'Couleur et absorbance',dur:8,html:`<p>Une solution colorée <b>absorbe</b> une partie de la lumière blanche. Sa couleur est celle des radiations <b>non absorbées</b>.</p><p>Si elle absorbe un seul domaine, elle prend la <b>couleur complémentaire</b> (diamétralement opposée sur le cercle chromatique).</p>`,frame:couleur},
 {title:'Le spectre d’absorption',dur:8,html:`<p>Un <b>spectrophotomètre</b> mesure l’<b>absorbance</b> A (sans unité) d’une solution pour une longueur d’onde λ.</p><p>Le spectre A = f(λ) montre le maximum d’absorption λ<sub>max</sub>, où l’on fait les mesures.</p>`,frame:spectre},
 {title:'Le dosage par étalonnage',dur:10,html:`<p>On prépare une gamme d’<b>étalons</b> de concentrations connues.</p><p>L’échelle de teintes encadre la concentration ; la <b>droite d’étalonnage</b> A = k × C (loi de Beer-Lambert) permet de la lire précisément.</p><p class="small">Ce dosage est non destructif : la solution n’est pas transformée.</p>`,frame:p=>p<.5?echelle(p*2):etalonnage((p-.5)*2)}];

/* animation : un dosage par étalonnage pas à pas */
function spectroStep(i,p){let s=bench;const C=CI[i]??3.4,A=.21*C;s+=spectro(260,180,p>.5?fr(A,3):'– – –','λ = 528 nm',BLUE+(.08+C*.11).toFixed(2)+')');
  CI.forEach((c,j)=>{s+=tube(30+j*42,376,.7,BLUE+(.08+c*.11).toFixed(2)+')','')+T(30+j*42,400,j<5?fr(c,0):'',{s:11,b:1})});s+=tube(30+5*42,376,.7,BLUE+(.08+3.4*.11).toFixed(2)+')','')+T(30+5*42,400,'S',{s:11,b:1});
  return s}
const SL_D=[
 {title:'Régler λ et faire le blanc',dur:6,html:`<p>On règle le spectrophotomètre sur λ<sub>max</sub> = 528 nm, puis on fait le <b>blanc</b> avec une cuve de solvant : l’appareil affiche alors A = 0.</p>`,frame:p=>{let s=bench+spectro(260,180,p>.5?'0,000':'– – –','λ = 528 nm','rgba(200,210,225,.3)');return s+bubble(40,40,400,'blanc : cuve remplie d’eau distillée')}},
 {title:'Mesurer les étalons',dur:9,html:`<p>On mesure l’absorbance de chaque étalon, du moins concentré au plus concentré, en rinçant la cuve avec la solution suivante.</p>`,frame:p=>spectroStep(Math.min(4,Math.floor(p*5)),(p*5)%1)},
 {title:'Tracer la droite',dur:8,html:`<p>Les points sont alignés sur une droite passant par l’origine : A est proportionnelle à C. C’est la <b>loi de Beer-Lambert</b>.</p>`,frame:p=>etalonnage(p*.7)},
 {title:'Mesurer la solution inconnue',dur:6,html:`<p>On mesure A<sub>S</sub> pour la solution à doser, dans les mêmes conditions.</p>`,frame:p=>spectroStep(5,p)},
 {title:'Lire la concentration',dur:7,html:`<p>On reporte A<sub>S</sub> sur la droite et on lit C<sub>S</sub>, ou on calcule C<sub>S</sub> = A<sub>S</sub> / k.</p><p class="small">A<sub>S</sub> doit être dans la gamme des étalons.</p>`,frame:p=>etalonnage(.6+.4*p)}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>{const nA=PICK([2,3,4,5,6]),nB=PICK([1,1.5,2,2.5,3,4]),k=PICK([.18,.21,.25,.3]),Cx=PICK([1.6,2.4,2.8,3.4,4.2]);return{nA,nB,xm:Math.min(nA/2,nB),lim:nA/2<nB?0:nA/2>nB?1:2,k,Cx,As:k*Cx}},stages:[
 {title:'Ajuster l’équation',kind:'choice',html:`<p>On plonge du cuivre Cu(s) dans une solution de nitrate d’argent (Ag⁺(aq) + NO₃⁻(aq)). Il se forme de l’argent Ag(s) et des ions Cu²⁺(aq).</p>`,q:'Quelle est l’équation ajustée ?',opts:['Ag⁺ + Cu → Ag + Cu²⁺','2 Ag⁺ + Cu → 2 Ag + Cu²⁺','Ag⁺ + 2 Cu → Ag + 2 Cu²⁺'],a:1,why:['La charge n’est pas conservée : +1 à gauche, +2 à droite.','','Ni les éléments ni la charge ne sont conservés.'],frame:p=>ajuste(1)},
 {title:'Les x_max possibles',kind:'num',html:v=>`<p>État initial : n₀(Ag⁺) = ${fr(v.nA,1)} mol et n₀(Cu) = ${fr(v.nB,1)} mol.</p>`,q:'Si Ag⁺ était limitant, quelle serait la valeur de x<sub>max</sub> ?',u:'mol',a:v=>v.nA/2,tol:.01,hints:['n₀(Ag⁺) − 2 x<sub>max</sub> = 0.'],frame:(p,c,v)=>avancement(.2,v.nA,v.nB)},
 {title:'Le réactif limitant',kind:'choice',html:v=>`<p>Si Ag⁺ est limitant : x<sub>max</sub> = ${fr(v.nA/2,2)} mol. Si Cu est limitant : x<sub>max</sub> = ${fr(v.nB,2)} mol.</p>`,q:'Quel est le réactif limitant ?',opts:['les ions argent Ag⁺','le cuivre Cu','aucun : le mélange est stœchiométrique'],a:v=>v.lim,why:v=>['On garde la plus petite valeur de x<sub>max</sub>.','On garde la plus petite valeur de x<sub>max</sub>.','Les deux valeurs ne sont pas égales.'],ok:'On garde toujours la plus petite valeur de x<sub>max</sub>.',frame:(p,c,v)=>avancement(.2,v.nA,v.nB)},
 {title:'L’état final',kind:'num',html:v=>`<p>x<sub>max</sub> = ${fr(v.xm,2)} mol.</p>`,q:'Quelle quantité d’argent Ag(s) s’est formée à l’état final ?',u:'mol',a:v=>2*v.xm,tol:.01,hints:['n(Ag) = 0 + 2 x<sub>max</sub>.'],frame:(p,c,v)=>avancement(1,v.nA,v.nB)},
 {title:'La couleur de la solution',kind:'choice',html:`<p>À l’état final, la solution contient des ions Cu²⁺ : elle absorbe surtout dans l’orange-rouge.</p>`,q:'Quelle est sa couleur ?',opts:['orange','bleue','incolore'],a:1,why:['C’est la couleur absorbée, pas la couleur perçue.','','Elle absorbe une partie de la lumière : elle est colorée.'],ok:'Le bleu est complémentaire de l’orange.',frame:couleur.bind(null,0)},
 {title:'Dosage des ions Cu²⁺',kind:'num',html:v=>`<p>On dose les ions Cu²⁺ par étalonnage. La droite d’étalonnage a pour équation A = ${fr(v.k,2)} × C, avec C en mmol·L⁻¹. La solution S donne A<sub>S</sub> = ${fr(v.As,3)}.</p>`,q:'Quelle est la concentration de S, en mmol·L⁻¹ ?',u:'mmol·L⁻¹',a:v=>v.Cx,tol:.02,hints:['A = k × C, donc C = A / k.'],frame:(p,c,v)=>etalonnage(1,v.k,v.Cx)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Ajuster une équation de réaction.</li><li>Construire un tableau d’avancement.</li><li>Trouver x<sub>max</sub> et le réactif limitant.</li><li>Relier couleur perçue et couleur absorbée.</li><li>Exploiter une droite d’étalonnage A = k × C.</li></ul></div><p>Dans <b>Manipuler</b>, réalise toi-même un dosage par étalonnage au spectrophotomètre.</p>`,frame:p=>etalonnage(1)}]};

window.CHAP={num:2,level:'premiere',chip:'2',theme:'matiere',themeName:'Première spé · Constitution et transformations de la matière',title:'Tableau d’avancement et dosage par étalonnage',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'dosage',label:'Dosage pas à pas',type:'slides',kick:'Animation',slides:SL_D},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Trace le spectre d’absorption de plusieurs colorants et vérifie la loi de Beer-Lambert.',items:[{t:'Spectrophotométrie (Beer-Lambert)',d:'Spectre, λ<sub>max</sub>, droite d’étalonnage.',href:'../labs/spectrophotometrie.html'}]}]};
}
