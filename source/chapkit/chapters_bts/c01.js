{
/* BTS Ciel · Chapitre 1 · Mesures et incertitudes (plan du cours C1 de Dje) */
//@include btskit.js
//@use E7 chapters_bts_src/elec07.js
const D=MG.D,box=MG.box;const F=(C,i)=>STL.sl(C,'cours',i)[0].frame;
const g5=F(E7,4),g47=F(E7,6),typeB=F(E7,5);
function hist(p,n=24){const xs=Array.from({length:n},(_,i)=>5+.04*Math.sin(i*12.9898)*Math.cos(i*4.1)+.02*Math.sin(i*7.3));const bins={};xs.slice(0,Math.max(1,Math.round(n*ease(seg(p,0,.7))))).forEach(x=>{const k=Math.round((x-4.9)/.02);bins[k]=(bins[k]||0)+1});
  let s=`<line x1="80" y1="320" x2="540" y2="320" style="stroke:${INK};stroke-width:1.6"/>`;for(const k in bins){const x=80+k*.02/.2*460;s+=`<rect x="${x-16}" y="${320-bins[k]*28}" width="30" height="${bins[k]*28}" style="fill:${ACC};opacity:.8"/>`}
  [4.9,4.95,5,5.05,5.1].forEach(v=>{s+=T(80+(v-4.9)/.2*460,342,fr(v,2),{s:12,c:MUT})});s+=T(540,370,'U mesurée (V)',{s:13,b:1,a:'end'});
  if(p>.75)s+=T(300,50,'même mesurande, même protocole : les valeurs mesurées varient',{s:15,b:1,c:AI});return s}
function cibles(p){const C=[['juste et fidèle',0,0,6],['fidèle, pas juste',38,-30,6],['juste, pas fidèle',0,0,40],['ni juste ni fidèle',35,25,40]];let s='';C.forEach(([t,dx,dy,sp],i)=>{const cx=150+(i%2)*300,cy=110+Math.floor(i/2)*190;
  for(let r=70;r>0;r-=23)s+=`<circle cx="${cx}" cy="${cy}" r="${r}" style="fill:${r===70?'var(--soft)':'none'};stroke:var(--line);stroke-width:2"/>`;s+=`<circle cx="${cx}" cy="${cy}" r="5" style="fill:${INK}"/>`;
  const n=Math.round(8*ease(seg(p,i*.15,i*.15+.3)));for(let k=0;k<n;k++){const a=k*2.4,rr=sp*(.3+.7*((k*37)%10)/10);s+=`<circle cx="${cx+dx+rr*Math.cos(a)}" cy="${cy+dy+rr*Math.sin(a)}" r="5" style="fill:${C3}"/>`}s+=T(cx,cy+92,t,{s:14,b:1})});return s}
const SL=[
 {title:'Vocabulaire',dur:13,html:`<p>Le <b>mesurage</b> est l’ensemble des opérations qui donnent une valeur à une grandeur, le <b>mesurande</b>.</p><ul><li><b>valeur mesurée</b> : chaque résultat obtenu ;</li><li><b>valeur expérimentale</b> : la valeur retenue (souvent la moyenne) ;</li><li><b>valeur de référence</b> : valeur tabulée, fabricant ou mesurée par une méthode plus précise.</li></ul>`,frame:D([{p:['mesurande : U aux bornes de R']},{p:['valeurs mesurées : 5,02 ; 4,98 ; 5,01 V']},{p:['valeur expérimentale : ⟨U⟩ = 5,00 V'],n:'moyenne'},{p:['valeur de référence : 5,00 V (notice)']}],{fs:19,x:24})},
 {title:'La variabilité de la mesure',dur:11,html:`<p>Même avec le même appareil et le même protocole, les valeurs mesurées sont <b>dispersées</b> : opérateur, bruit, lecture, conditions extérieures…</p>`,frame:hist},
 {title:'L’incertitude-type',dur:12,html:`<p>L’<b>incertitude-type</b> u(x) caractérise la dispersion des valeurs qu’on peut raisonnablement attribuer au mesurande. Plus les valeurs sont dispersées, plus u(x) est grande.</p>`,frame:g5},
 {title:'Écrire le résultat d’un mesurage',dur:14,html:`<p class="f">x = (x_{exp} ± u(x)) unité</p><ul><li>u(x) avec <b>1 ou 2 chiffres significatifs</b>, arrondie par excès ;</li><li>x<sub>exp</sub> arrondie au <b>même rang</b> que u(x) ;</li><li>en notation scientifique, même puissance de 10 pour les deux.</li></ul>`,frame:D([{p:['U = 5,0137 V ; u(U) = 0,0234 V']},{p:['u(U) = 0,024 V'],n:'2 CS, arrondi par excès'},{p:[box('U = (5,014 ± 0,024) V',ACC)],n:'même rang : millième'},{p:['I = (2,35 ± 0,02)×10⁻³ A']}],{fs:20,x:30})},
 {title:'Type A ou type B ?',dur:10,html:`<p><b>Type A</b> : on a observé une variabilité (plusieurs mesures) : approche <b>statistique</b>.</p><p><b>Type B</b> : une seule mesure ou valeurs identiques : approche <b>probabiliste</b>, à partir de la notice ou de la graduation.</p>`,frame:p=>BK.chain([['plusieurs valeurs','différentes'],['type A','s ÷ √n']],120,p,170,40)+BK.chain([['une seule valeur','ou identiques'],['type B','a ÷ √3']],240,p,170,40)},
 {title:'Type A : approche statistique',dur:14,html:`<p>Pour n valeurs mesurées de moyenne x̄ et d’écart-type expérimental s (σ<sub>n−1</sub>) :</p><p class="f">u(x_{i}) = s   ;   u(x̄) = \\frac{s}{√n}</p><p>La moyenne est d’autant plus précise que n est grand.</p>`,frame:D([{p:['x̄ = ',{f:['x₁ + … + x_{n}','n']}]},{p:['s = σ_{n−1}'],n:'calculatrice ou tableur'},{p:[box('u(x̄) = s / √n',ACC)]}],{fs:22,x:40})},
 {title:'Type B : la demi-étendue',dur:14,html:`<p>On estime une <b>demi-étendue</b> a : tolérance de la notice, ou moitié d’une graduation pour une lecture. Alors :</p><p class="f">u(x) = \\frac{a}{√3}</p>`,frame:typeB},
 {title:'Incertitudes-types composées',dur:14,html:`<p>Si y est calculé à partir de grandeurs indépendantes :</p><ul><li>pour une somme ou une différence, les <b>incertitudes</b> se composent ;</li><li>pour un produit ou un quotient, les <b>incertitudes relatives</b> se composent.</li></ul>`,frame:D([{p:['y = a + b : u(y) = √(u(a)² + u(b)²)']},{p:['y = a × b ou a ÷ b :']},{p:[{f:['u(y)','|y|']},' = √((',{f:['u(a)','a']},')² + (',{f:['u(b)','b']},')²)']},{p:['P = U × I : u(P) / P = √((u_U/U)² + (u_I/I)²)'],n:'exemple'}],{fs:18,x:20})},
 {title:'L’écart normalisé',dur:13,html:`<p>Deux mesurages x₁ et x₂ sont <b>compatibles</b> si leur écart normalisé est inférieur ou égal à 2 :</p><p class="f">E_{N} = \\frac{|x₁ − x₂|}{√(u(x₁)² + u(x₂)²)}</p>`,frame:g47},
 {title:'Justesse, fidélité, exactitude',dur:14,html:`<p>Un mesurage est <b>fidèle</b> si les valeurs sont peu dispersées, <b>juste</b> si leur moyenne est proche de la valeur de référence. Il est <b>exact</b> s’il est à la fois juste et fidèle.</p>`,frame:cibles},
 {title:'Fidélité : l’incertitude relative',dur:11,html:`<p>La fidélité s’évalue par l’<b>incertitude-type relative</b> :</p><p class="f">\\frac{u(x)}{|x|}</p><p>souvent exprimée en %. Plus elle est faible, plus le mesurage est fidèle.</p>`,frame:D([{p:[{f:['u(U)','U']},' = ',{f:['0,024','5,014']},' = 0,48 %']}],{fs:24,x:60})},
 {title:'Justesse : le z-score',dur:13,html:`<p>Pour comparer à une valeur de référence, on calcule le <b>z-score</b> :</p><p class="f">z = \\frac{|x_{exp} − x_{réf}|}{u(x)}</p><p>Si z ≤ 2, le résultat est compatible avec la référence : le mesurage est jugé juste.</p>`,frame:g47},
 {title:'Niveau de confiance',dur:12,html:`<p>L’intervalle [x − u ; x + u] contient environ 68 % des valeurs attendues. On peut donner une <b>incertitude élargie</b> U = k × u(x) : avec k = 2, le niveau de confiance est d’environ 95 %.</p>`,frame:g5}];

window.CHAP={num:1,level:'bts',drill:'bts-c01',chip:'1',theme:'mouvement',themeName:'BTS Ciel',title:'Mesures et incertitudes',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'cibles',label:'Justesse et fidélité',type:'slides',kick:'Animation',slides:[{title:'Quatre tireurs',dur:10,html:'<p>Le centre de la cible est la valeur de référence ; chaque point est une valeur mesurée.</p>',frame:cibles},{title:'Dispersion des mesures',dur:9,html:'<p>Un histogramme de valeurs mesurées : sa largeur traduit l’incertitude-type.</p>',frame:hist}]},
 STL.tab(E7,'exercice'),
 STL.tab(E7,'paillasse')]};
}
{/* paillasse ajoutée : incertitude de type B d'un multimètre */
//@include tpkit.js
const CAL=[{n:'calibre 20 V DC',p:.5,d:2,r:.01},{n:'calibre 2 V DC',p:.5,d:2,r:.001},{n:'calibre 200 mA DC',p:1,d:3,r:.1}];
ADD('typeb','Incertitude d’un multimètre',{title:'Évaluer l’incertitude-type d’une mesure au multimètre',kick:'Paillasse virtuelle · notice du constructeur',
mission(){const c=PICK([0,1,2]);const C=CAL[c];const v=C.r*Math.round(RND(.3,.9)*(c===2?2000:c===0?2000:2000));return{c,v}},init(){return{ans:{}}},
missionHTML:M=>{const C=CAL[M.c];return`<p><b>Mission :</b> la notice indique pour le ${C.n} : précision ± (${fr(C.p,1)} % de la lecture + ${C.d} digits), résolution ${fr(C.r,3)}. Calcule l’incertitude Δ = p × lecture + d × résolution, puis l’incertitude-type u = Δ ÷ √3 et écris le résultat.</p>`},
objs(){return[]},
draw(S,M){const C=CAL[M.c];return`<rect x="180" y="60" width="240" height="260" rx="16" style="fill:#f0c419;stroke:var(--ink)"/><rect x="205" y="85" width="190" height="70" rx="6" style="fill:#cfe0c8"/>`+T(300,135,fr(M.v,M.c===1?3:M.c===0?2:1),{s:30,b:1})+T(300,190,C.n,{s:14,b:1})+`<circle cx="300" cy="250" r="40" style="fill:#333"/>`},
controls(){return[{label:'Calcul',items:[{inp:'D',ph:'Δ =',u:''},{inp:'u',ph:'u =',u:''},{t:'Valider',a:'ok'}]}]},
act(a,S,M,E){const C=CAL[M.c],D=C.p/100*M.v+C.d*C.r,u=D/Math.sqrt(3);const x=E.inp('D'),y=E.inp('u');S.ans={x,y};if(!E.cmp(x,D,Math.abs(x-D)<=D*.05))return E.err('Δ = (p/100) × lecture + digits × résolution.','D');if(!E.cmp(y,u,Math.abs(y-u)<=u*.05))return E.err('Pour une notice constructeur : u = Δ ÷ √3.','u');S.ans.ok=1;return E.ok('u = '+fr(u,4)+' : on écrit la mesure avec 1 ou 2 chiffres significatifs pour u.')},
hint(){return '2 digits = 2 × la résolution du calibre.'},
bilan(S,M,E){return{items:[[!!S.ans.ok,'Incertitude de type B'],[!E.has('D')&&!E.has('u'),'Du premier coup']]}},
demo:[['f',(S,M,B)=>{const C=CAL[M.c],D=C.p/100*M.v+C.d*C.r;B.input('D',String(D).replace('.',','));B.input('u',String(D/Math.sqrt(3)).replace('.',','));B.act('ok')}]]});
}
