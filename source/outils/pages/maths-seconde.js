{
/* Maths du physicien · Seconde */
const {R,deriv,axes,curve}=MK,{plot}=G;
const {D,box,fr,A,B,O,rnd,pick,f,sci}=MG;
const {ease,seg,lerp,bubble}=G;
const ar=(x1,y1,x2,y2,c,w=3)=>{const a=Math.atan2(y2-y1,x2-x1),L=Math.hypot(x2-x1,y2-y1);if(L<2)return '';const h=Math.min(13,L*.4);return `<line x1="${x1}" y1="${y1}" x2="${x2-Math.cos(a)*h*.8}" y2="${y2-Math.sin(a)*h*.8}" style="stroke:${c};stroke-width:${w};stroke-linecap:round"/><path d="M${x2} ${y2}L${x2-h*Math.cos(a-.4)} ${y2-h*Math.sin(a-.4)}L${x2-h*Math.cos(a+.4)} ${y2-h*Math.sin(a+.4)}Z" style="fill:${c}"/>`};
const lab=(x,y,t,c='var(--ink)',fs=17)=>G.t(x,y,t,{s:fs,b:1,c});
const tab=(x,y,rows,cw=110,rh=44,hl=-1)=>{let s='';rows.forEach((r,i)=>r.forEach((c,j)=>{s+=`<rect x="${x+j*cw}" y="${y+i*rh}" width="${cw}" height="${rh}" style="fill:${j===0?'var(--soft)':i*10+j===hl?'#ffe2b8':'#fff'};stroke:var(--line)"/>`+lab(x+j*cw+cw/2,y+i*rh+rh/2+6,c,j===0?B:'var(--ink)',16)}));return s};

/* 0. carte : quel outil pour quel chapitre */
const MAP=[['1 Corps purs, mélanges','proportionnalité · conversions · pourcentages'],['2 Solutions aqueuses','proportionnalité · isoler · conversions · graphique'],['3 Décrire un mouvement','conversions · vecteurs et échelle'],['4 Action mécanique','vecteurs · puissances de 10 · isoler'],['5 Atomes','puissances de 10 · ordres de grandeur'],['7 Compter la matière','puissances de 10 · isoler'],['8 Le son','conversions (ms, Hz) · graphique'],['9 Optique','sinus · isoler'],['10 Électricité','proportionnalité · graphique · isoler']];
function carte(p){let s='';MAP.forEach(([c,o],i)=>{if(p<i*.08)return;const y=30+i*40;s+=`<rect x="20" y="${y}" width="560" height="34" rx="6" style="fill:${i%2?'#fff':'var(--soft)'};stroke:var(--line)"/>`+R(30,y+23,c,15,B,'start')+R(240,y+23,o,13,'var(--ink)')});return s}

/* 1. proportionnalité */
function gProp(p){let s=tab(40,60,[['m (g)','2','4','6','10'],['V (mL)','2,5','5','7,5','12,5']],100,48);if(p>.35)s+=lab(300,190,'chaque fois : m / V = 0,80 g/mL',O,18);if(p>.55){const Pl=plot(120,220,360,160,[0,14],[0,12],[{pts:[[2.5,2],[5,4],[7.5,6],[12.5,10]],dots:1,c:A},{pts:[[0,0],[14,11.2]],c:A,w:2}],'V (mL)','m (g)',{tx:[0,5,10],ty:[0,5,10]});s+=Pl.svg}
  if(p>.85)s+=lab(470,250,'droite passant',A,15)+lab(470,272,'par l’origine',A,15);return s}
function gCroix(p){let s=tab(120,80,[['masse (g)','12','?'],['volume (mL)','15','40']],120,56);if(p>.3)s+=`<line x1="300" y1="110" x2="420" y2="160" style="stroke:${O};stroke-width:3"/>`+lab(380,100,'× ',O,16);if(p>.5)s+=lab(300,250,'? = 12 × 40 ÷ 15',A,22);if(p>.75)s+=lab(300,300,'? = 32 g',O,24);return s}
const PROP=[
 {title:'Reconnaître la proportionnalité',dur:10,html:`<p>Deux grandeurs sont <b>proportionnelles</b> si l’une s’obtient en multipliant l’autre par un même nombre, le <b>coefficient de proportionnalité</b> (avec une unité).</p><ul><li>dans un tableau : le quotient est toujours le même ;</li><li>sur un graphique : une <b>droite passant par l’origine</b>.</li></ul><p>En physique : m = ρ × V, P = m × g, U = R × I, d = v × t…</p>`,frame:gProp},
 {title:'Le produit en croix',dur:9,html:`<p>Dans un tableau de proportionnalité, une valeur manquante se calcule par <b>produit en croix</b> :</p><p>on multiplie les deux nombres en diagonale, puis on divise par le troisième.</p>`,frame:gCroix},
 {title:'Les pourcentages',dur:8,html:`<p>Un pourcentage est une proportion : p = partie / total.</p>`,frame:D([{p:['p = ',{f:['m_{sucre}','m_{totale}']},' = ',{f:['12 g','150 g']}]},{p:['p = 0,08']},{p:[box('p = 8 %',A)],n:'× 100 pour l’écrire en %'},{p:['20 % de 250 g = 0,20 × 250 = 50 g']}],{fs:22,x:40})}];

/* 2. puissances de 10 */
const PREF=[['G','giga','10⁹'],['M','méga','10⁶'],['k','kilo','10³'],['c','centi','10⁻²'],['m','milli','10⁻³'],['µ','micro','10⁻⁶'],['n','nano','10⁻⁹']];
function gPref(p){let s='';PREF.forEach(([sy,n,v],i)=>{if(p<i*.1)return;const y=50+i*44;s+=`<rect x="120" y="${y-26}" width="360" height="36" rx="8" style="fill:none;stroke:var(--line)"/>`+lab(170,y,sy,A,20)+lab(290,y,n,`var(--ink)`,17)+lab(420,y,v,O,18)});return s}
function gEchelle(p){let s=`<line x1="40" x2="560" y1="200" y2="200" style="stroke:var(--ink);stroke-width:2"/>`;const L=[[-15,'noyau'],[-10,'atome'],[-6,'cellule'],[0,'élève'],[7,'Terre'],[11,'Soleil-Terre']];
  for(let e=-15;e<=12;e+=3){const x=60+(e+15)*18.5;s+=`<line x1="${x}" x2="${x}" y1="194" y2="206" style="stroke:var(--ink)"/>`+lab(x,230,'10'+String(e).replace('-','⁻').replace(/\d/g,c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c]),'var(--mut)',12)}
  L.forEach(([e,n],i)=>{if(p<i*.14)return;const x=60+(e+15)*18.5;s+=`<circle cx="${x}" cy="200" r="7" style="fill:${O}"/>`+lab(x,i%2?160:130,n,B,14)});s+=lab(300,320,'longueurs en mètres : un pas de 10³ par graduation',A,15);return s}
const POW=[
 {title:'L’écriture scientifique',dur:10,html:`<p>Un nombre s’écrit <b>a × 10ⁿ</b> avec 1 ≤ a &lt; 10.</p><ul><li>grand nombre : n positif (la virgule avance) ;</li><li>petit nombre : n négatif.</li></ul>`,frame:D([{p:['300 000 000 m/s = 3,00 × 10^{8} m/s'],n:'vitesse de la lumière'},{p:['0,000 000 1 m = 1 × 10^{−7} m']},{p:['10^{a} × 10^{b} = 10^{a+b}']},{p:[{f:['10^{a}','10^{b}']},' = 10^{a−b}']}],{fs:22,x:30})},
 {title:'Les préfixes',dur:9,html:`<p>Un préfixe remplace une puissance de 10 : 5 km = 5 × 10³ m ; 250 mL = 250 × 10⁻³ L.</p><p class="small">m (milli) et M (méga) : attention aux majuscules !</p>`,frame:gPref},
 {title:'Ordres de grandeur',dur:9,html:`<p>L’ordre de grandeur d’une valeur est la puissance de 10 la plus proche. Il permet de comparer des échelles très différentes : noyau (10⁻¹⁵ m), atome (10⁻¹⁰ m), Terre (10⁷ m).</p>`,frame:gEchelle},
 {title:'À la calculatrice',dur:8,html:`<p>On saisit 6,02 × 10²³ avec la touche <b>×10ˣ</b> (ou EE, EXP) : 6.02 ×10ˣ 23.</p><p>Erreur fréquente : taper 6,02 × 10 ^ 23 sans parenthèses dans une division.</p>`,frame:D([{p:[{f:['1,8 × 10^{24}','6,02 × 10^{23}']},' = 3,0'],n:'1,8 ÷ 6,02 = 0,30 et 10²⁴ ÷ 10²³ = 10'},{p:[box('n = 3,0 mol',A)]}],{fs:24,x:50})}];

/* 3. conversions */
function gEsc(p){let s='';const U=['km','hm','dam','m','dm','cm','mm'];U.forEach((u,i)=>{const x=40+i*76,y=260-i*26;s+=`<rect x="${x}" y="${y}" width="76" height="26" style="fill:${i===3?'#ffe2b8':'var(--soft)'};stroke:var(--line)"/>`+lab(x+38,y+19,u,B,15)});
  if(p>.4)s+=ar(110,330,520,330,O)+lab(315,355,'vers la droite : × 10 à chaque marche',O,15);if(p>.7)s+=lab(300,60,'3,5 km = 3 500 m ; 25 cm = 0,25 m',A,18);return s}
const CONV=[
 {title:'Longueurs, masses, durées',dur:10,html:`<p>Pour convertir, on multiplie ou on divise par 10, 100, 1 000…</p><ul><li>1 km = 1 000 m ; 1 m = 100 cm = 1 000 mm</li><li>1 kg = 1 000 g ; 1 g = 1 000 mg</li><li>1 h = 60 min = 3 600 s ; 1 s = 1 000 ms</li></ul>`,frame:gEsc},
 {title:'Volumes',dur:10,html:`<ul><li>1 L = 1 000 mL = 1 dm³</li><li>1 mL = 1 cm³</li><li>1 m³ = 1 000 L</li></ul>`,frame:D([{p:['250 mL = 250 ÷ 1 000 L = 0,250 L']},{p:['1,5 L = 1 500 mL']},{p:['1 m³ = 1 000 L']},{p:[box('1 mL = 1 cm³',A)]}],{fs:23,x:50})},
 {title:'Grandeurs composées',dur:11,html:`<p>On convertit chaque unité séparément.</p>`,frame:D([{p:['90 km/h = ',{f:['90 000 m','3 600 s']},' = 25 m/s'],n:'÷ 3,6 de km/h en m/s'},{p:['1 g/mL = ',{f:['1 g','10^{−3} L']},' = 1 000 g/L']},{p:['f = ',{f:['1','T']},' = ',{f:['1','2,5 × 10^{−3} s']},' = 400 Hz'],n:'T en s avant de calculer'}],{fs:21,x:30})}];

/* 4. isoler une grandeur */
const ISO=[
 {title:'La méthode',dur:10,html:`<p>On fait la même opération des deux côtés, pour laisser seule la grandeur cherchée.</p><ul><li>« × » d’un côté devient « ÷ » de l’autre ;</li><li>« + » devient « − ».</li></ul>`,frame:D([{p:['ρ = ',{f:['m','V']}]},{p:['ρ × V = m'],n:'× V'},{p:[box('m = ρ × V',A)]},{p:['V = ',{f:['m','ρ']}],n:'÷ ρ'}],{fs:26,x:70})},
 {title:'Le triangle magique',dur:9,html:`<p>Pour une formule du type a = b × c, on cache la grandeur cherchée :</p><ul><li>a = b × c</li><li>b = a ÷ c</li><li>c = a ÷ b</li></ul><p>Exemples : U = R × I ; P = m × g ; d = v × t ; m = C<sub>m</sub> × V.</p>`,frame:p=>{let s=`<path d="M300 60 L480 330 L120 330 Z" style="fill:#fff;stroke:var(--ink);stroke-width:3"/><line x1="185" x2="415" y1="200" y2="200" style="stroke:var(--ink);stroke-width:3"/><line x1="300" x2="300" y1="200" y2="330" style="stroke:var(--ink);stroke-width:3"/>`+lab(300,170,'U',A,40)+lab(230,285,'R',B,40)+lab(370,285,'I',O,40);if(p>.5)s+=lab(300,380,'je cache I : I = U ÷ R',A,20);return s}},
 {title:'Avec une grandeur au dénominateur',dur:10,html:`<p>f = 1 / T, v = d / Δt, C<sub>m</sub> = m / V : on multiplie d’abord par le dénominateur.</p>`,frame:D([{p:['v = ',{f:['d','Δt']}]},{p:['v × Δt = d'],n:'× Δt'},{p:[box('Δt = d / v',A)],n:'÷ v'}],{fs:26,x:70})}];

/* 5. graphiques */
function gLect(p){const Pl=plot(80,40,460,290,[0,12],[0,60],[{pts:[[0,0],[2,10],[4,20],[6,30],[8,40],[10,50]],dots:1,c:A},{pts:[[0,0],[12,60]],c:A,w:2}],'V (mL)','m (g)',{tx:[0,2,4,6,8,10,12],ty:[0,10,20,30,40,50,60]});let s=Pl.svg;
  if(p>.3)s+=`<line x1="${Pl.X(7)}" x2="${Pl.X(7)}" y1="${Pl.Y(0)}" y2="${Pl.Y(35)}" style="stroke:${O};stroke-dasharray:5 4;stroke-width:2"/><line x1="${Pl.X(0)}" x2="${Pl.X(7)}" y1="${Pl.Y(35)}" y2="${Pl.Y(35)}" style="stroke:${O};stroke-dasharray:5 4;stroke-width:2"/>`+lab(Pl.X(7)+110,Pl.Y(35)+22,'V = 7 mL → m = 35 g',O,15);
  if(p>.7)s+=lab(Pl.X(3)+20,Pl.Y(55),'coefficient : 50 g ÷ 10 mL = 5 g/mL',A,15);return s}
const GRA=[
 {title:'Lire un graphique',dur:11,html:`<ol><li>Repérer les grandeurs sur les axes et leurs <b>unités</b>.</li><li>Repérer l’<b>échelle</b> de chaque axe.</li><li>Lire une valeur : partir de l’axe, aller jusqu’à la courbe, puis revenir sur l’autre axe.</li></ol><p>Pour une droite passant par l’origine, le coefficient = y ÷ x en un point de la droite.</p>`,frame:gLect},
 {title:'La courbe d’étalonnage',dur:10,html:`<p>On trace une grandeur mesurée pour des solutions connues, puis on lit la valeur inconnue à partir de la mesure : on part de l’axe vertical et on redescend sur l’axe horizontal.</p>`,frame:p=>{const Pl=plot(80,40,460,290,[0,25],[0,1.2],[{pts:[[0,0],[5,.2],[10,.4],[15,.6],[20,.8]],dots:1,c:A},{pts:[[0,0],[25,1]],c:A,w:2}],'C (g/L)','grandeur mesurée',{tx:[0,5,10,15,20,25],ty:[0,.4,.8,1.2]});let s=Pl.svg;if(p>.4)s+=`<line x1="${Pl.X(0)}" x2="${Pl.X(13)}" y1="${Pl.Y(.52)}" y2="${Pl.Y(.52)}" style="stroke:${O};stroke-width:2;stroke-dasharray:5 4"/>`+lab(Pl.X(0)+80,Pl.Y(.52)-8,'mesure : 0,52',O,14);if(p>.7)s+=`<line x1="${Pl.X(13)}" x2="${Pl.X(13)}" y1="${Pl.Y(.52)}" y2="${Pl.Y(0)}" style="stroke:${O};stroke-width:2;stroke-dasharray:5 4"/>`+lab(Pl.X(13),Pl.Y(0)+40,'C = 13 g/L',O,16);return s}}];

/* 6. vecteurs */
function gVec(p){let s='';for(let i=0;i<=12;i++)s+=`<line x1="${60+i*40}" x2="${60+i*40}" y1="60" y2="340" style="stroke:var(--line)"/>`;for(let j=0;j<=7;j++)s+=`<line x1="60" x2="540" y1="${60+j*40}" y2="${60+j*40}" style="stroke:var(--line)"/>`;
  const k=ease(seg(p,.2,.6));s+=`<rect x="120" y="230" width="60" height="50" rx="6" style="fill:var(--soft);stroke:var(--ink)"/>`+ar(150,255,150+200*k,255,A,4)+lab(260,240,'F⃗',A,20);s+=ar(150,255,150,255+80*ease(seg(p,.4,.7)),O,4)+lab(170,330,'P⃗',O,18);
  if(p>.75)s+=lab(400,110,'échelle : 1 carreau ↔ 2 N',B,16)+lab(400,140,'F : 5 carreaux → 10 N',A,16)+lab(400,170,'P : 2 carreaux → 4 N',O,16);return s}
const VEC=[{title:'Représenter une force ou une vitesse',dur:11,html:`<p>Un vecteur se dessine avec :</p><ul><li>son <b>origine</b> (point d’application) ;</li><li>sa <b>direction</b> et son <b>sens</b> ;</li><li>sa <b>longueur</b>, proportionnelle à sa valeur grâce à une <b>échelle</b>.</li></ul><p>Longueur = valeur ÷ échelle ; valeur = longueur × échelle.</p>`,frame:gVec}];

/* triangle rectangle du collège */
const TT=(x,y,t,c='var(--ink)',fs=16,a='middle')=>G.t(x,y,t,{s:fs,b:1,c,a});
function triangle(p,al=35,lab=['hypoténuse','côté adjacent','côté opposé'],showF=0){const a=al*Math.PI/180,L=330;const P0=[110,320],P1=[110+L*Math.cos(a),320],P2=[110+L*Math.cos(a),320-L*Math.sin(a)];let s='';
  const k=ease(seg(p,0,.25));s+=`<path d="M${P0} L${P1} L${P2} Z" style="fill:#f4f8fc;stroke:var(--ink);stroke-width:2.5;opacity:${.2+.8*k}"/>`+`<path d="M${P1[0]-18} 320 v-18 h18" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`;
  s+=`<path d="M${P0[0]+55} 320 A55 55 0 0 0 ${P0[0]+55*Math.cos(a)} ${320-55*Math.sin(a)}" style="fill:none;stroke:${O};stroke-width:2.5"/>`+TT(P0[0]+72,312,'α',O,18);
  if(p>.25)s+=`<line x1="${P0[0]}" y1="${P0[1]}" x2="${P2[0]}" y2="${P2[1]}" style="stroke:${B};stroke-width:6;opacity:.55"/>`+TT((P0[0]+P2[0])/2-30,(P0[1]+P2[1])/2-16,lab[0],B,16);
  if(p>.4)s+=`<line x1="${P0[0]}" y1="320" x2="${P1[0]}" y2="320" style="stroke:${A};stroke-width:6;opacity:.55"/>`+TT((P0[0]+P1[0])/2,348,lab[1],A,16);
  if(p>.55)s+=`<line x1="${P1[0]}" y1="320" x2="${P2[0]}" y2="${P2[1]}" style="stroke:${O};stroke-width:6;opacity:.55"/>`+TT(P1[0]+16,(320+P2[1])/2,lab[2],O,16,'start');
  if(p>.7)s+=TT(300,40,'cos α = adjacent ÷ hypoténuse',A,18)+TT(300,68,'sin α = opposé ÷ hypoténuse',O,18);
  if(p>.85)s+=TT(300,96,showF?'donc F_{x} = F × cos α et F_{y} = F × sin α':'tan α = opposé ÷ adjacent',showF?B:'var(--mut)',showF?17:15);return s}
/* 7. sinus */
function gSin(p){const a=lerp(10,70,ease(p))*Math.PI/180;let s='';const O0=[120,320],L=300;const P=[O0[0]+L*Math.cos(a),O0[1]-L*Math.sin(a)];s+=`<path d="M${O0[0]} ${O0[1]} L${P[0]} ${P[1]} L${P[0]} ${O0[1]} Z" style="fill:#f4f8fc;stroke:var(--ink);stroke-width:2.5"/>`;
  s+=lab((O0[0]+P[0])/2-20,(O0[1]+P[1])/2-12,'hypoténuse',B,15)+lab(P[0]+50,(O0[1]+P[1])/2,'opposé',O,15)+lab((O0[0]+P[0])/2,O0[1]+26,'adjacent',A,15)+lab(O0[0]+44,O0[1]-10,'α',`var(--ink)`,18);
  s+=lab(470,80,'α = '+Math.round(a*180/Math.PI)+'°',`var(--ink)`,18)+lab(470,110,'sin α = '+fr(Math.sin(a),2),O,18);return s}
const SIN=[
 {title:'Rappel du collège : cosinus et sinus',dur:12,html:`<p>Dans un triangle rectangle, pour l’angle α :</p><ul><li><b>hypoténuse</b> : le plus grand côté, en face de l’angle droit ;</li><li><b>adjacent</b> : le côté qui touche α ;</li><li><b>opposé</b> : le côté en face de α.</li></ul><p class="f">cos α = \\frac{adjacent}{hypoténuse} \u2003 sin α = \\frac{opposé}{hypoténuse}</p><p class="small">CAH SOH TOA.</p>`,frame:p=>triangle(p)},
 {title:'Le sinus d’un angle',dur:10,html:`<p>Dans un triangle rectangle : sin α = côté opposé ÷ hypoténuse. Il est compris entre 0 et 1 pour un angle entre 0° et 90°, et il augmente avec l’angle.</p>`,frame:gSin},
 {title:'Exemple : décomposer une force',dur:11,html:`<p>Une corde tire une luge avec F = 50 N, à α = 30° au-dessus de l’horizontale. On dessine le triangle rectangle : F est l’hypoténuse.</p><ul><li>partie horizontale (adjacente) : 50 × cos 30° ≈ 43 N ;</li><li>partie verticale (opposée) : 50 × sin 30° = 25 N.</li></ul>`,frame:p=>triangle(p,30,['F = 50 N','horizontale : 43 N','verticale : 25 N'],1)},
 {title:'Sinus et arcsinus à la calculatrice',dur:11,html:`<p>Pour la loi de Snell-Descartes n₁ sin i₁ = n₂ sin i₂ :</p><ol><li>vérifier que la calculatrice est en mode <b>degrés</b> ;</li><li>calculer sin i₂ ;</li><li>revenir à l’angle avec <b>arcsin</b> (sin⁻¹ ou Asn).</li></ol>`,frame:D([{p:['1,00 × sin 40° = 1,50 × sin i_{2}']},{p:['sin i_{2} = ',{f:['sin 40°','1,50']},' = 0,43']},{p:[box('i_{2} = arcsin(0,43) = 25°',A)]}],{fs:23,x:40})}];

/* 8. mesures */
function gMes(p){const V=[9.82,9.79,9.85,9.80,9.77,9.83,9.81,9.86];let s='';V.forEach((v,i)=>{if(p<i*.08)return;const x=120+(v-9.75)/.12*360;s+=`<circle cx="${x}" cy="${120+i*18}" r="7" style="fill:${B}"/>`});s+=`<line x1="120" x2="480" y1="290" y2="290" style="stroke:var(--ink)"/>`;[9.75,9.80,9.85].forEach(v=>{const x=120+(v-9.75)/.12*360;s+=`<line x1="${x}" x2="${x}" y1="285" y2="295" style="stroke:var(--ink)"/>`+lab(x,315,fr(v,2),'var(--mut)',12)});
  if(p>.7){const x=120+(9.816-9.75)/.12*360;s+=`<line x1="${x}" x2="${x}" y1="100" y2="290" style="stroke:${O};stroke-width:3"/>`+lab(x,90,'moyenne : 9,82',O,16)}if(p>.85)s+=lab(300,360,'les mesures sont dispersées : il y a une incertitude',A,15);return s}
const MES=[
 {title:'Valeur moyenne et dispersion',dur:11,html:`<p>Des mesures répétées ne donnent pas toutes la même valeur. On retient la <b>moyenne</b> et on évalue la dispersion (écart-type, à la calculatrice ou au tableur).</p>`,frame:gMes},
 {title:'Écrire un résultat',dur:10,html:`<p>Un résultat s’écrit avec une unité et un nombre raisonnable de chiffres significatifs : autant que la donnée la moins précise.</p><p>On le compare à une valeur de référence avec l’<b>écart relatif</b>.</p>`,frame:D([{p:['g_{mesuré} = 9,82 N/kg ; g_{réf} = 9,81 N/kg']},{p:['écart relatif = ',{f:['|9,82 − 9,81|','9,81']}]},{p:[box('= 0,1 %',A)],n:'très faible : mesure en accord'}],{fs:22,x:40})}];

/* exercices */
const EXO={id:'exercice',label:'Exercices 🎲',type:'exo',kick:'Entraînement',vars:()=>({m:rnd(5,40,0),V:pick([10,20,25,40,50]),V2:pick([15,30,60,80]),kmh:pick([36,54,72,90,108]),mL:pick([25,50,125,250,750]),T:pick([2,2.5,4,5,8]),R:pick([47,100,220]),U:rnd(1,12,1),i1:pick([20,30,40,50]),pref:pick([['5,0 km','m',5000],['250 mg','g',.25],['40 ms','s',.04],['3,2 µm','m',3.2e-6]])}),stages:[
 {title:'Produit en croix',kind:'num',html:v=>`<p>${v.V} mL d’un liquide ont une masse de ${v.m} g.</p>`,q:v=>`Masse de ${v.V2} mL du même liquide ?`,u:'g',a:v=>v.m*v.V2/v.V,tol:.02,hints:['m est proportionnelle à V.','m = '+'(masse connue × nouveau volume) ÷ volume connu.'],frame:gCroix},
 {title:'Convertir une vitesse',kind:'num',html:v=>`<p>v = ${v.kmh} km/h.</p>`,q:'Convertis en m/s.',u:'m/s',a:v=>v.kmh/3.6,tol:.01,hints:['÷ 3,6.'],frame:CONV[2].frame},
 {title:'Convertir un volume',kind:'num',html:v=>`<p>V = ${v.mL} mL.</p>`,q:'En litres ?',u:'L',a:v=>v.mL/1000,tol:.01,hints:['1 L = 1 000 mL.'],frame:CONV[1].frame},
 {title:'Préfixes',kind:'num',html:v=>`<p>${v.pref[0]}.</p>`,q:v=>`Convertis en ${v.pref[1]} (tu peux écrire 3,2×10^-6).`,u:v=>v.pref[1],a:v=>v.pref[2],tol:.01,hints:['Remplace le préfixe par sa puissance de 10.'],frame:gPref},
 {title:'Fréquence',kind:'num',html:v=>`<p>T = ${fr(v.T,1)} ms.</p>`,q:'f en Hz ?',u:'Hz',a:v=>1000/v.T,tol:.01,hints:['T en secondes d’abord : T = '+'… × 10⁻³ s.','f = 1 / T.'],frame:CONV[2].frame},
 {title:'Isoler I',kind:'num',html:v=>`<p>U = ${fr(v.U,1)} V ; R = ${v.R} Ω. On sait que U = R × I.</p>`,q:'Calcule I en mA.',u:'mA',a:v=>v.U/v.R*1000,tol:.02,hints:['I = U ÷ R, en A, puis × 1 000 pour les mA.'],frame:ISO[1].frame},
 {title:'Arcsinus',kind:'num',html:v=>`<p>1,00 × sin ${v.i1}° = 1,33 × sin i₂.</p>`,q:'Calcule i₂.',u:'°',a:v=>Math.asin(Math.sin(v.i1*Math.PI/180)/1.33)*180/Math.PI,tol:.02,hints:['sin i₂ = sin i₁ ÷ 1,33, puis arcsin (mode degrés).'],frame:SIN[1].frame},
 {title:'Bilan',kind:'end',html:`<p>Exercice terminé. Clique sur « Nouvelles valeurs » pour recommencer.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Utiliser la proportionnalité.</li><li>Convertir des unités et manipuler les puissances de 10.</li><li>Isoler une grandeur et utiliser sin et arcsin.</li></ul></div>`,frame:carte}]};

window.CHAP={num:'M',chip:'∫',theme:'maths',level:'seconde',sub:'Seconde · Boîte à outils',title:'Les maths du physicien',tabs:[
 {id:'carte',label:'Quel outil, quel chapitre ?',type:'slides',kick:'Fiche',slides:[{title:'Les outils dont tu as besoin',dur:10,html:`<p>Chaque chapitre de physique-chimie utilise quelques outils mathématiques. Repère ceux de ton chapitre, puis ouvre la fiche correspondante dans les onglets.</p>`,frame:carte}]},
 {id:'proportionnalite',label:'Proportionnalité',type:'slides',kick:'Fiche',slides:PROP},
 {id:'puissances',label:'Puissances de 10',type:'slides',kick:'Fiche',slides:POW},
 {id:'conversions',label:'Conversions',type:'slides',kick:'Fiche',slides:CONV},
 {id:'isoler',label:'Isoler une grandeur',type:'slides',kick:'Fiche',slides:ISO},
 {id:'graphiques',label:'Graphiques',type:'slides',kick:'Fiche',slides:GRA},
 {id:'vecteurs',label:'Vecteurs',type:'slides',kick:'Fiche',slides:VEC},
 {id:'sinus',label:'Trigonométrie',type:'slides',kick:'Fiche',slides:SIN},
 {id:'mesures',label:'Mesures',type:'slides',kick:'Fiche',slides:MES},EXO]};
for(const t of window.CHAP.tabs)for(const x of (t.slides||t.stages||[]))if(typeof x.html==='string')x.html=x.html.replace(/(.)⃗/g,'<span class="v">$1</span>');
}
