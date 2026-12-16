{
const {t:T,beaker,fiole,pipette,bottle,pissette,meter,electrode,drop,arrow,bubble,zoom,ease,seg,lerp}=G;
const L1=G.LIQ,L2=G.LIQ2;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const bench=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;

/* ===== scène de dilution : t de 0 à 8 ===== */
function dil(t,o={}){const V0=o.V0||'10,0 mL',V1=o.V1||'100,0 mL',ph=Math.min(7,Math.floor(t)),f=Math.min(1,t-ph);let s=bench;
  /* flacon */
  const tilt=ph===1?75*ease(seg(f,0,.25))*(1-ease(seg(f,.75,1))):0,lift=ph===1?-90*ease(seg(f,0,.2))*(1-ease(seg(f,.8,1))):0;
  s+=`<g transform="translate(0,${lift})">`+bottle(80,384,'S₀ mère',L1,tilt,ph>=2?.55:.7)+`</g>`;
  if(ph===1&&f>.25&&f<.78)s+=`<path d="M147 ${302+lift+0}Q170 ${270} 205 300" style="stroke:${L1};stroke-width:6;fill:none;opacity:.9"/>`;
  /* bécher */
  let bl=ph<1?0:ph===1?.55*seg(f,.25,.75):ph===2?.55-.1*seg(f,.4,.95):ph===3?.45+.02*seg(f,.1,.9):.47;
  s+=beaker(170,250,90,110,bl,L1,'bécher de S₀');
  /* fiole */
  let fl=ph<4?0:ph===4?.12*seg(f,.65,.95):ph===5?lerp(.12,.75,seg(f,.2,.9)):ph===6?(f<.4?.75:lerp(.75,1.2,seg(f,.45,.92))):1.2;
  const stop=(ph===6&&f<.38)||ph===7,rot=ph===7?180*(1-Math.cos(4*Math.PI*seg(f,.05,.95)))/2:ph===6&&f<.38?8*Math.sin(f*60):0;
  s+=`<g transform="rotate(${rot} 470 300)">`+fiole(470,390,1,fl,ph>=5?L2:L1,'fiole jaugée '+V1,stop)+`</g>`;
  /* pipette */
  if(ph>=2&&ph<=4){let x=215,tip=150,lev=0;
    if(ph===2){tip=lerp(150,345,ease(seg(f,0,.35)));lev=1.06*seg(f,.42,.95)}
    if(ph===3){tip=345;lev=lerp(1.06,1,seg(f,.15,.85))}
    if(ph===4){tip=345-95*ease(seg(f,0,.22));x=lerp(215,470,ease(seg(f,.22,.48)));if(f>.48)tip=lerp(250,290,ease(seg(f,.48,.6)));lev=1-seg(f,.65,.95)}
    s+=pipette(x,tip,220,lev,L1,true);if(ph===3&&f>.2&&f<.85&&(f*20%2)<1)s+=drop(x,tip+14);
    if(ph===3){const tr=G.pipTrait(tip,220),my=lerp(-24,-5,seg(f,.15,.85));s+=zoom(330,120,72,`<rect x="300" y="40" width="60" height="170" style="fill:var(--card)"/><rect x="312" y="${120+my}" width="36" height="120" style="fill:${L1}"/><path d="M312 ${120+my}q18 10 36 0" style="fill:var(--card)"/><path d="M312 ${120+my}q18 10 36 0" style="fill:none;stroke:color-mix(in srgb,${L1} 60%,#000);stroke-width:1.6"/><line x1="296" y1="120" x2="364" y2="120" style="stroke:var(--ink);stroke-width:3"/><line x1="312" y1="40" x2="312" y2="210" style="stroke:var(--ink);stroke-width:2.5"/><line x1="348" y1="40" x2="348" y2="210" style="stroke:var(--ink);stroke-width:2.5"/>`)+T(330,212,'bas du ménisque sur le trait',{s:13,b:1,c:'var(--acc-ink)'})}}
  /* pissette */
  if(ph===5||(ph===6&&f>=.4)){s+=pissette(380,150,0);const k=ph===5?seg(f,.1,.9):seg(f,.45,.92);if(k>0&&k<1)s+=ph===5?`<path d="M424 26Q460 60 470 180" style="stroke:${G.WATER};stroke-width:5;fill:none;stroke-dasharray:2 0"/>`:drop(470,lerp(180,230,(f*8)%1),G.WATER)}
  if(ph===6&&f>.6){const my=lerp(14,-4.5,seg(f,.6,.92));s+=zoom(330,110,70,`<rect x="314" y="${110+my}" width="32" height="120" style="fill:${L2}"/><path d="M314 ${110+my}q16 9 32 0" style="fill:var(--card)"/><path d="M314 ${110+my}q16 9 32 0" style="fill:none;stroke:color-mix(in srgb,${L2} 60%,#000);stroke-width:1.6"/><line x1="296" y1="110" x2="364" y2="110" style="stroke:var(--ink);stroke-width:3"/><line x1="314" y1="40" x2="314" y2="180" style="stroke:var(--ink);stroke-width:2.5"/><line x1="346" y1="40" x2="346" y2="180" style="stroke:var(--ink);stroke-width:2.5"/>`)}
  /* calcul */
  if(ph===0){s+=bubble(150,60,300,'Solution mère : C₀ = '+(o.C0||'0,10 mol/L'));if(f>.3)s+=bubble(150,104,300,'Solution fille : C₁ = '+(o.C1||'0,010 mol/L'));if(f>.55)s+=bubble(150,148,300,'F = C₀ / C₁ = '+(o.F||'10'));if(f>.75)s+=bubble(150,192,300,'V₀ = V₁ / F = '+V0)}
  if(ph===7&&f>.9)s+=bubble(330,40,250,'Solution fille prête !');
  return s}

/* ===== scène pH : t de 0 à 6 ===== */
const SOLS=[['tampon 7',60,'7,00'],['tampon 4',150,'4,00'],['eau de rinçage',240,'']];
function phs(t,o={}){const ph=Math.min(5,Math.floor(t)),f=Math.min(1,t-ph);let s=bench;
  if(ph===5){/* graphique */const X=v=>90+v*120,Y=v=>360-v*75;s='<rect x="0" y="0" width="600" height="420" style="fill:var(--card)"/>';
    for(let i=0;i<=4;i++)s+=`<line x1="${X(i)}" y1="${Y(0)}" x2="${X(i)}" y2="${Y(4.4)}" style="stroke:var(--line)"/>`+T(X(i),Y(0)+22,String(i),{s:13,c:'var(--mut)'});
    for(let i=0;i<=4;i++)s+=`<line x1="${X(0)}" y1="${Y(i)}" x2="${X(4)}" y2="${Y(i)}" style="stroke:var(--line)"/>`+T(X(0)-14,Y(i)+5,String(i),{s:13,c:'var(--mut)'});
    s+=T(X(4)+10,Y(0)+40,'−log C',{a:'end',b:1})+T(X(0),Y(4.4)-10,'pH',{a:'start',b:1});
    const A=[[1,1],[2,2],[3,3]],B=[[1,2.88],[2,3.39],[3,3.91]];A.forEach((p,i)=>{if(f>.1+i*.08)s+=`<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="7" style="fill:var(--acc)"/>`});
    if(f>.38)s+=`<line x1="${X(0)}" y1="${Y(0)}" x2="${X(lerp(0,4,seg(f,.38,.55)))}" y2="${Y(lerp(0,4,seg(f,.38,.55)))}" style="stroke:var(--acc);stroke-width:3"/>`+T(X(3.6),Y(3.9),'acide fort : pH = −log C',{a:'end',b:1,c:'var(--acc-ink)'});
    B.forEach((p,i)=>{if(f>.6+i*.06)s+=`<rect x="${X(p[0])-6}" y="${Y(p[1])-6}" width="12" height="12" style="fill:var(--ink)"/>`});
    if(f>.82)s+=`<line x1="${X(1)}" y1="${Y(2.88)}" x2="${X(3.6)}" y2="${Y(2.88+.515*2.6)}" style="stroke:var(--ink);stroke-width:2.5;stroke-dasharray:7 5"/>`+T(X(3.9),Y(4.25),'acide faible : pente ≈ 0,5',{a:'end',b:1});
    return s}
  s+=meter(390,30,190,104,o.disp||'—','pH-mètre');
  /* positions de l’électrode */
  let ex=250,ey=100,disp='—',rinse=false,paper=false;
  const down=(x,a,b)=>{ex=x;ey=lerp(80,255,ease(seg(f,a,b)))};
  if(ph===0){rinse=f<.3;if(f>=.3){down(60,.3,.55);if(f>.6)disp=fr(lerp(6.6,7.0,seg(f,.6,.85)),2)}}
  if(ph===1){rinse=f<.3;if(f>=.3){down(150,.3,.55);if(f>.6)disp=fr(lerp(4.6,4.0,seg(f,.6,.85)),2)}}
  if(ph===2){ex=240;ey=110;rinse=f<.5;paper=f>=.5}
  if(ph===3){down(440,0,.3);disp=f>.35?fr(1.0+0.6*Math.exp(-6*seg(f,.35,1))+(f<.95?0.02*Math.sin(f*40):0),2):'—'}
  if(ph===4){const k=Math.min(2,Math.floor(f*3)),g=f*3-k;ex=[380,470,560][k];ey=lerp(80,255,ease(seg(g,0,.4)))*1;disp=g>.45?fr(k+1,2):'—'}
  /* béchers */
  SOLS.forEach(([n,x])=>{s+=beaker(x-35,280,70,90,.6,n==='eau de rinçage'?G.WATER:'rgba(230,180,60,.3)',n)});
  if(ph>=3&&ph!==4)s+=beaker(400,280,80,90,.6,L1,'HCl 0,10 mol/L');
  if(ph===4)[['10⁻¹',380],['10⁻²',470],['10⁻³',560]].forEach(([c,x],i)=>{s+=beaker(x-32,280,64,90,.6,`rgba(70,140,230,${.38-i*.1})`,'C = '+c)});
  if(ph===4){const k=Math.min(2,Math.floor(f*3));s+=`<rect x="20" y="40" width="200" height="${30+28*(k+1)}" rx="10" style="fill:var(--card);stroke:var(--line)"/>`+T(120,64,'C (mol/L)    pH',{b:1,s:14});for(let i=0;i<=k;i++)if(i<k||f*3-k>.45)s+=T(120,92+28*i,['1,0×10⁻¹','1,0×10⁻²','1,0×10⁻³'][i]+'    '+fr(i+1,2),{s:14})}
  s+=`<path d="M${ex} ${ey}Q${ex} 40 390 70" style="stroke:var(--ink);stroke-width:2;fill:none"/>`+electrode(ex,ey,90);
  if(rinse){s+=pissette(ex+80,ey+40,-20);for(let i=0;i<3;i++)s+=drop(ex+4,ey+100+((f*300+i*20)%60),G.WATER)}
  if(paper)s+=`<rect x="${ex+8}" y="${ey+60}" width="40" height="34" rx="4" style="fill:var(--card);stroke:var(--mut)"/>`+T(ex+70,ey+82,'papier doux',{s:12,c:'var(--mut)',a:'start'});
  s=s.replace(meter(390,30,190,104,o.disp||'—','pH-mètre'),meter(390,30,190,104,disp,'pH-mètre'));
  if(ph<=1&&f>.88)s+=bubble(380,150,210,'Étalonnage '+(ph+1)+'/2 validé');
  return s}

/* ===== molécules (cours) ===== */
const mol=(x,y,r,lab,c='var(--acc)',o=1)=>`<circle cx="${x}" cy="${y}" r="${r}" style="fill:${c};opacity:${o}"/>`+T(x,y+5,lab,{s:13,b:1,c:'#fff'});
const H=(x,y)=>`<circle cx="${x}" cy="${y}" r="12" style="fill:#fff;stroke:var(--ink);stroke-width:2"/>`+T(x,y+5,'H⁺',{s:11,b:1});
function proton(p,A,B,A2,B2,eq){const k=ease(seg(p,.25,.75));let s='';s+=mol(170,210,48,k<.5?A:A2,'var(--acc)')+mol(430,210,48,k<.5?B:B2,'var(--mouvement)');
  s+=H(lerp(212,388,k),lerp(180,170,k)-60*Math.sin(k*Math.PI));if(p>.8)s+=T(300,330,eq,{s:20,b:1});s+=T(170,290,k<.5?'acide':'base conjuguée',{c:'var(--mut)'})+T(430,290,k<.5?'base':'acide conjugué',{c:'var(--mut)'});return s}
function scale(p){let s='';const x0=40,w=520,y=200;for(let i=0;i<14;i++){const c=`hsl(${lerp(0,260,i/13)},75%,55%)`;s+=`<rect x="${x0+i*w/14}" y="${y}" width="${w/14+.5}" height="40" style="fill:${c}"/>`}
  for(let i=0;i<=14;i++)s+=T(x0+i*w/14,y+62,String(i),{s:13,c:'var(--mut)'});s+=T(x0,y-14,'acide',{a:'start',b:1})+T(x0+w,y-14,'basique',{a:'end',b:1})+T(x0+w/2,y-14,'neutre',{b:1});
  [['jus de citron',2.2],['vinaigre',2.9],['eau pure',7],['eau de mer',8.2],['eau de Javel',12]].forEach(([n,v],i)=>{if(p>.1+i*.15){const x=x0+v*w/14;s+=`<line x1="${x}" y1="${y+40}" x2="${x}" y2="${y+90+(i%2)*30}" style="stroke:var(--ink);stroke-width:2"/>`+T(x,y+108+(i%2)*30,n+' · '+fr(v,1),{s:13,b:1})}});
  const v=lerp(1,13,(Math.sin(p*Math.PI*2)+1)/2),x=x0+v*w/14;s+=`<path d="M${x} ${y-4}l-9-16h18z" style="fill:var(--ink)"/>`;s+=T(300,90,'pH = '+fr(v,1)+'   →   [H₃O⁺] = 10^{−'+fr(v,1)+'} mol/L',{s:20,b:1});return s}
function disso(p,strong){let s='';const n=10,cx=strong?150:450;s+=beaker(cx-110,110,220,240,.8,G.WATER,strong?'acide fort (HCl)':'acide faible (CH₃COOH)');
  for(let i=0;i<n;i++){const x=cx-80+(i%5)*40,y=170+Math.floor(i/5)*70;const d=strong?ease(seg(p,.1+i*.05,.4+i*.05)):(i===3?ease(seg(p,.3,.6)):0);
    s+=mol(x,y,15,'A',strong?'var(--acc)':'var(--matiere)',1)+(d<1?`<circle cx="${x+lerp(14,14,d)}" cy="${y-lerp(12,40,d)}" r="7" style="fill:#fff;stroke:var(--ink);stroke-width:1.5"/>`:`<circle cx="${x+14}" cy="${y-40}" r="7" style="fill:var(--mouvement)"/>`)}
  if(p>.8)s+=T(cx,395,strong?'τ = 100 % : toutes les molécules ont réagi':'τ ≈ 10 % : peu de molécules ont réagi',{s:14,b:1,c:'var(--acc-ink)'});return s}
function diluPH(p){let s='';s+=beaker(60,250,90,110,.6,L1,'C = 0,10 mol/L')+T(105,236,'pH = 1,0',{b:1});const k=ease(seg(p,.2,.7));s+=arrow(170,300,250,300)+T(210,286,'× 10',{b:1,c:'var(--acc-ink)'});
  s+=beaker(270,lerp(250,160,k),lerp(90,200,k),lerp(110,200,k),.6,L2,'C = 0,010 mol/L');if(p>.7)s+=T(370,140,'pH = 2,0',{b:1,s:20});if(p>.85)s+=bubble(150,40,300,'acide fort : +1 unité de pH');return s}

const SL_COURS=[
 {title:'Un acide cède un ion H⁺',dur:6,html:`<p>Selon Brønsted, un <b>acide</b> est une espèce capable de céder un proton H⁺.</p><p class="f">CH₃COOH + H₂O ⇄ CH₃COO⁻ + H₃O⁺</p><p>L’acide éthanoïque (vinaigre) cède un proton à l’eau. Il devient sa <b>base conjuguée</b> CH₃COO⁻.</p>`,frame:p=>proton(p,'CH₃COOH','H₂O','CH₃COO⁻','H₃O⁺','CH₃COOH + H₂O ⇄ CH₃COO⁻ + H₃O⁺')},
 {title:'Une base capte un ion H⁺',dur:6,html:`<p>Une <b>base</b> est une espèce capable de capter un proton H⁺.</p><p class="f">NH₃ + H₂O ⇄ NH₄⁺ + HO⁻</p><p>Ici, c’est l’eau qui cède le proton : l’eau peut jouer les deux rôles, elle est <b>amphotère</b>.</p>`,frame:p=>proton(p,'H₂O','NH₃','HO⁻','NH₄⁺','NH₃ + H₂O ⇄ NH₄⁺ + HO⁻').replace('acide</text>','acide</text>')},
 {title:'Le pH d’une solution',dur:8,html:`<p>Le pH mesure l’acidité d’une solution aqueuse :</p><p class="f">pH = −log([H₃O⁺] / c°)</p><p class="f">[H₃O⁺] = c° × 10<sup>−pH</sup></p><p>c° = 1 mol/L. À 25 °C : pH &lt; 7 acide, pH = 7 neutre, pH &gt; 7 basique.</p><p class="small">Une unité de pH en moins = 10 fois plus d’ions H₃O⁺.</p>`,frame:scale},
 {title:'Acide fort : réaction totale',dur:6,html:`<p>Un acide <b>fort</b> réagit totalement avec l’eau : toutes ses molécules cèdent leur proton.</p><p class="f">[H₃O⁺] = C, donc pH = −log C</p><p>Exemple : l’acide chlorhydrique.</p>`,frame:p=>disso(p,true)},
 {title:'Acide faible : réaction limitée',dur:6,html:`<p>Un acide <b>faible</b> ne réagit que partiellement avec l’eau.</p><p class="f">τ = [H₃O⁺]<sub>f</sub> / C &lt; 1</p><p>Son pH est donc plus grand que −log C. Exemple : l’acide éthanoïque.</p>`,frame:p=>disso(p,false)},
 {title:'Diluer change le pH',dur:6,html:`<p>Diluer 10 fois un <b>acide fort</b> augmente son pH d’exactement 1.</p><p>Pour un <b>acide faible</b>, le pH augmente d’environ 0,5 seulement.</p><p>C’est une façon simple de distinguer acide fort et acide faible : c’est l’objet de l’exercice de laboratoire.</p>`,frame:diluPH}];

const SL_DIL=[
 {title:'Calculer le volume à prélever',dur:6,html:`<p>On veut préparer V₁ = 100,0 mL de solution fille à C₁ = 0,010 mol/L à partir de la solution mère à C₀ = 0,10 mol/L.</p><p class="f">Facteur de dilution : F = C₀ / C₁ = V₁ / V₀</p><p class="f">V₀ = V₁ / F = 100,0 / 10 = 10,0 mL</p><p class="small">La quantité de soluté prélevée se retrouve entièrement dans la fiole : C₀ V₀ = C₁ V₁.</p>`,frame:p=>dil(p)},
 {title:'Verser la solution mère dans un bécher',dur:5,html:`<p>On ne pipette <b>jamais</b> directement dans le flacon : on risquerait de le polluer.</p><p>On verse un peu de solution mère dans un bécher propre et sec (ou rincé avec la solution mère).</p>`,frame:p=>dil(1+p)},
 {title:'Prélever à la pipette jaugée',dur:6,html:`<p>On utilise une <b>pipette jaugée</b> de 10,0 mL, munie d’une <b>propipette</b> (jamais à la bouche !).</p><p>On aspire un peu au-dessus du trait de jauge.</p><p class="small">La pipette a été rincée au préalable avec la solution mère.</p>`,frame:p=>dil(2+p)},
 {title:'Ajuster au trait de jauge',dur:6,html:`<p>On laisse s’écouler goutte à goutte jusqu’à ce que le <b>bas du ménisque</b> soit sur le trait de jauge.</p><p>L’œil doit être à la hauteur du trait pour éviter l’erreur de parallaxe.</p>`,frame:p=>dil(3+p)},
 {title:'Verser dans la fiole jaugée',dur:6,html:`<p>On vide la pipette dans la <b>fiole jaugée</b> de 100,0 mL, pointe contre la paroi.</p><p>On ne souffle pas la dernière goutte : la pipette est étalonnée pour cela.</p>`,frame:p=>dil(4+p)},
 {title:'Ajouter de l’eau aux trois quarts',dur:5,html:`<p>À la pissette, on ajoute de l’eau distillée jusqu’aux trois quarts environ de la fiole.</p><p>La solution s’éclaircit : elle est diluée.</p>`,frame:p=>dil(5+p)},
 {title:'Agiter, puis compléter au trait',dur:7,html:`<p>On bouche et on agite pour mélanger une première fois.</p><p>Puis on complète à l’eau distillée, goutte à goutte à la fin, jusqu’à ce que le bas du ménisque atteigne le trait de jauge.</p>`,frame:p=>dil(6+p)},
 {title:'Homogénéiser',dur:5,html:`<p>On bouche et on retourne plusieurs fois la fiole pour homogénéiser la solution.</p><p>La solution fille est prête : C₁ = 0,010 mol/L.</p><p class="small">Verrerie utilisée : bécher, pipette jaugée + propipette, fiole jaugée, pissette d’eau distillée.</p>`,frame:p=>dil(7+p)}];

const SL_PH=[
 {title:'Étalonner le pH-mètre : tampon pH 7',dur:6,html:`<p>Un pH-mètre doit être <b>étalonné</b> avant chaque séance, avec des solutions tampons de pH connu.</p><p>On rince l’électrode à l’eau distillée, on la plonge dans le tampon pH 7,00 et on valide.</p>`,frame:p=>phs(p)},
 {title:'Étalonner : tampon pH 4',dur:6,html:`<p>On rince à nouveau, puis on plonge l’électrode dans le tampon pH 4,00 (pour mesurer des solutions acides).</p><p>Le pH-mètre est étalonné.</p>`,frame:p=>phs(1+p)},
 {title:'Rincer et essuyer l’électrode',dur:4,html:`<p>Entre deux mesures, on <b>rince</b> l’électrode à l’eau distillée et on l’essuie délicatement avec un papier doux, sans frotter.</p><p class="small">Sinon, on pollue la solution suivante.</p>`,frame:p=>phs(2+p)},
 {title:'Mesurer : attendre la stabilisation',dur:6,html:`<p>On plonge l’électrode dans la solution, on agite doucement et on attend que la valeur se <b>stabilise</b> avant de la lire.</p><p>Pour HCl à 0,10 mol/L : pH = 1,00.</p>`,frame:p=>phs(3+p)},
 {title:'Mesurer pour plusieurs dilutions',dur:7,html:`<p>On mesure le pH de solutions diluées 10, 100 fois… en allant de la plus diluée à la plus concentrée : un rinçage imparfait de l’électrode fausse alors moins les mesures.</p><p>Chaque dilution par 10 ajoute 1 au pH de l’acide chlorhydrique.</p>`,frame:p=>phs(4+p)},
 {title:'Déterminer la loi',dur:8,html:`<p>On trace pH en fonction de −log C.</p><p>Acide chlorhydrique : les points sont sur la droite <b>pH = −log C</b> : c’est un acide fort.</p><p>Acide éthanoïque : les points sont au-dessus, avec une pente d’environ 0,5 : c’est un acide faible.</p>`,frame:p=>phs(5+p)}];

/* ===== icônes de matériel (70×70) ===== */
const I={
 bec:`<path d="M16 18v40q0 6 6 6h26q6 0 6-6v-40" style="${G.W}"/><rect x="18" y="40" width="34" height="22" style="fill:${L1}"/>`,
 pj:`<path d="M33 4v18c0 3-5 4-5 8v12c0 4 5 5 5 8v14l2 4l2-4v-14c0-3 5-4 5-8v-12c0-4-5-5-5-8v-18" style="${G.W};stroke-width:1.6"/><line x1="29" y1="11" x2="41" y2="11" style="stroke:var(--ink);stroke-width:2"/>`,
 pg:`<path d="M33 4v58l2 4l2-4v-58" style="${G.W};stroke-width:1.6"/>${[12,20,28,36,44,52].map(y=>`<line x1="37" y1="${y}" x2="41" y2="${y}" style="stroke:var(--ink)"/>`).join('')}`,
 epr:`<path d="M26 6v54h18v-54" style="${G.W}"/><path d="M20 62h30" style="${G.W}"/>${[16,26,36,46].map(y=>`<line x1="26" y1="${y}" x2="32" y2="${y}" style="stroke:var(--ink)"/>`).join('')}`,
 prop:`<ellipse cx="35" cy="28" rx="16" ry="20" style="fill:var(--acc);opacity:.85"/><rect x="31" y="46" width="8" height="16" style="fill:var(--acc)"/>`,
 fj:`<path d="M31 4v26c0 4-16 8-16 22q0 12 20 12t20-12c0-14-16-18-16-22v-26" style="${G.W}"/><line x1="27" y1="16" x2="43" y2="16" style="stroke:var(--ink);stroke-width:2"/>`,
 fjb:`<path d="M32 4v20c0 4-20 8-20 24q0 14 23 14t23-14c0-16-20-20-20-24v-20" style="${G.W}"/><line x1="28" y1="14" x2="42" y2="14" style="stroke:var(--ink);stroke-width:2"/>`,
 pis:`<path d="M20 26h30l4 34q0 4-4 4h-30q-4 0-4-4z" style="${G.W};fill:${G.WATER}"/><path d="M33 26v-8h6v8M36 18q0-10 18-14" style="${G.W}"/>`,
 bur:`<path d="M33 2v54h4v-54" style="${G.W}"/><rect x="28" y="54" width="14" height="5" style="fill:var(--ink)"/><path d="M35 60v8" style="${G.W}"/>`,
 erl:`<path d="M29 6v18l-14 34q-2 6 4 6h32q6 0 4-6l-14-34v-18" style="${G.W}"/>`,
 phm:`<rect x="8" y="14" width="54" height="36" rx="6" style="${G.W};fill:var(--soft)"/><rect x="14" y="20" width="42" height="16" rx="3" style="fill:var(--card);stroke:var(--ink)"/><text x="35" y="33" text-anchor="middle" style="font:700 11px sans-serif;fill:var(--ink)">7,00</text><path d="M35 50v14" style="${G.W}"/>`};

/* paillasse de l’exercice (valeurs aléatoires : v) */
const vf=v=>FR(v.V0,v.V0<10?1:1)+' mL',v1=v=>FR(v.V1,1)+' mL';
function mission(v){let s=bench+bottle(90,384,'S₀',L1,0,.7)+fiole(430,390,1,0,L2,'fiole de '+v1(v)+' ?');s+=arrow(150,300,360,300)+T(255,286,'dilution',{b:1,c:'var(--acc-ink)'});s+=bubble(40,40,250,'C₀ = '+SCI(v.C0)+' mol/L')+bubble(310,40,250,'C₁ = '+SCI(v.C1)+' mol/L');return s}
function deskFrame(level){if(level<0)return(p,c,v)=>mission(v);return(p,ctx,v)=>{let s=bench;s+=bottle(70,384,'S₀',L1,0,.7);if(level>=1){s+=beaker(140,280,64,90,.4,L1,'bécher')+pipette(250,370,200,0,L1,true)+fiole(360,390,.8,0,L1,'fiole '+v1(v))+pissette(470,384)}
  else s+=T(330,250,'Quel matériel choisir ?',{s:22,b:1,c:'var(--acc-ink)'})+T(330,280,'Coche-le dans la liste à droite.',{s:15,c:'var(--mut)'});return s}}
const doDil=(p,v)=>dil(1+p*7,{V0:vf(v),V1:v1(v)});
const doPH=(p,v)=>{let s=bench;s+=meter(390,30,190,104,p>.4?fr(v.pHm+0.5*Math.exp(-6*seg(p,.4,1))+(p<.95?0.02*Math.sin(p*40):0),2):'—','pH-mètre');const ey=lerp(80,255,ease(seg(p,0,.35)));
  s+=beaker(400,280,80,90,.6,L2,'S₁')+`<path d="M440 ${ey}Q440 40 390 70" style="stroke:var(--ink);stroke-width:2;fill:none"/>`+electrode(440,ey,90);if(p>=1)s+=bubble(60,60,250,'pH mesuré : '+fr(v.pHm,2));return s};
const SC=[[10,50,5],[10,100,10],[5,50,10],[4,100,25],[20,100,5],[5,100,20],[2,100,50],[10,250,25],[5,250,50],[25,250,10],[20,200,10],[4,200,50]];
const PJ=[5,10,20,25,50],FJ=[50,100,200,250];
const EXO={kick:'Exercice de laboratoire',vars:()=>{const sc=PICK(SC),C0=PICK([.1,.2,.05,.5]),C1=C0/sc[0];const Ka=1.74e-5,Cw=C1,hw=(-Ka+Math.sqrt(Ka*Ka+4*Ka*Cw))/2;
   return{F:sc[0],V1:sc[1],V0:sc[2],C0,C1,pHm:Math.round((-Math.log10(C1)+.01)*100)/100,Cw,pHw:Math.round(-Math.log10(hw)*100)/100,pjx:PICK(PJ.filter(x=>x!==sc[2])),fjx:PICK(FJ.filter(x=>x!==sc[1]))}},stages:[
 {title:'Ta mission',kind:'num',html:v=>`<p>On dispose d’une solution S₀ d’acide chlorhydrique à <b>C₀ = ${SCI(v.C0)} mol/L</b>.</p><p>Tu dois préparer <b>V₁ = ${v1(v)}</b> d’une solution S₁ à <b>C₁ = ${SCI(v.C1)} mol/L</b>, puis vérifier par une mesure de pH que l’acide chlorhydrique est un acide fort.</p>`,q:'Quel est le facteur de dilution F ?',a:v=>v.F,tol:.001,hints:v=>['F = C₀ / C₁.',SCI(v.C0)+' / '+SCI(v.C1)+' = ?'],frame:deskFrame(-1)},
 {title:'Le volume à prélever',kind:'num',html:v=>`<p>F = ${v.F}. La solution mère sera donc diluée ${v.F} fois.</p>`,q:'Quel volume V₀ de solution mère faut-il prélever ?',u:'mL',a:v=>v.V0,tol:.001,hints:v=>['V₀ = V₁ / F.','V₁ = '+v1(v)+'.'],ok:v=>'Exact : V₀ = '+vf(v)+'.',frame:deskFrame(-1)},
 {title:'Choisir le matériel',kind:'mat',html:v=>`<p class="rappel"><b>Rappel de la consigne :</b> préparer <b>V₁ = ${v1(v)}</b> de solution S₁ à <b>C₁ = ${SCI(v.C1)} mol/L</b> à partir de S₀ (C₀ = ${SCI(v.C0)} mol/L). Facteur de dilution F = ${v.F} : il faut prélever <b>V₀ = ${vf(v)}</b> de S₀.</p><p>Sur la paillasse, tout le matériel du laboratoire est disponible. Choisis <b>uniquement</b> ce qu’il faut pour réaliser la dilution avec précision.</p>`,q:'Coche le matériel nécessaire, puis valide.',items:v=>{const L=[
   {name:'Bécher 50 mL',icon:I.bec,good:true},{name:'Pipette jaugée '+vf(v),icon:I.pj,good:true},{name:'Pipette jaugée '+FR(v.pjx,1)+' mL',icon:I.pj,good:false,why:'elle permet de prélever '+FR(v.pjx,1)+' mL, pas '+vf(v)+'.'},
   {name:'Pipette graduée 10 mL',icon:I.pg,good:false,why:'moins précise qu’une pipette jaugée.'},{name:'Éprouvette graduée 25 mL',icon:I.epr,good:false,why:'bien trop imprécise pour une dilution : on utilise de la verrerie jaugée.'},
   {name:'Propipette',icon:I.prop,good:true},{name:'Fiole jaugée '+v1(v),icon:I.fj,good:true},{name:'Fiole jaugée '+FR(v.fjx,1)+' mL',icon:I.fjb,good:false,why:'on veut préparer '+v1(v)+' de solution fille.'},
   {name:'Pissette d’eau distillée',icon:I.pis,good:true},{name:'Burette graduée',icon:I.bur,good:false,why:'elle sert aux titrages, pas aux dilutions.'},{name:'Erlenmeyer',icon:I.erl,good:false,why:'il ne permet pas de mesurer un volume précis.'},{name:'pH-mètre',icon:I.phm,good:false,why:'il servira plus tard, pour la mesure, pas pour la dilution.'}];
   const o=[0,1,2,3,4,5,6,7,8,9,10,11].sort((a,b)=>Math.sin(v.V0*7+a*3.1+v.V1)-Math.sin(v.V0*7+b*3.1+v.V1));return o.map(i=>L[i])},
   hints:['Pour prélever et pour préparer un volume précis, on utilise de la verrerie jaugée.','Il faut 5 éléments : un récipient intermédiaire, de quoi prélever (2 éléments), de quoi préparer la solution fille, de quoi compléter.'],ok:'Parfait : c’est le matériel d’une dilution de précision.',frame:deskFrame(0)},
 {title:'Dans quel ordre ?',kind:'order',html:v=>`<p class="rappel"><b>Rappel :</b> prélever V₀ = ${vf(v)} de S₀ pour préparer V₁ = ${v1(v)} de S₁.</p><p>Clique sur les étapes dans l’ordre où tu les réalises.</p>`,q:'Remets le protocole dans l’ordre.',steps:v=>['Verser un peu de S₀ dans le bécher','Prélever '+vf(v)+' de S₀ avec la pipette jaugée et la propipette','Verser le prélèvement dans la fiole jaugée de '+v1(v),'Ajouter de l’eau distillée aux trois quarts, boucher et agiter','Compléter jusqu’au trait de jauge','Boucher et retourner plusieurs fois pour homogénéiser'],
   wrong:(n)=>['On ne pipette jamais dans le flacon : il faut d’abord un récipient intermédiaire.','Il faut d’abord prélever la solution mère.','Que fait-on du prélèvement ?','Avant de compléter au trait, on mélange une première fois.','Il reste à ajuster le volume exactement.','La dernière étape assure que la solution est homogène.'][n],hints:['Pense à l’animation « Réaliser une dilution ».'],ok:'Protocole correct !',frame:deskFrame(1)},
 {title:'Réalise la dilution',kind:'do',dur:14,html:`<p>Ton protocole est validé. Lance la manipulation et observe chaque geste.</p>`,q:'Clique sur « Lancer la manipulation ».',ok:'Solution S₁ préparée !',frame:(p,c,v)=>doDil(p,v)},
 {title:'Avant de mesurer le pH',kind:'choice',html:`<p>Tu vas maintenant mesurer le pH de S₁ avec un pH-mètre.</p>`,q:'Que faut-il faire d’abord ?',opts:['Chauffer la solution pour accélérer la mesure','Étalonner le pH-mètre avec des solutions tampons','Ajouter quelques gouttes d’indicateur coloré'],a:1,why:['La température doit au contraire rester stable : elle influence le pH.','','Un indicateur donne une indication qualitative, pas une mesure précise.'],hints:['Revois le premier écran de l’animation « Mesurer un pH ».'],ok:'Oui : on étalonne avec les tampons pH 7 puis pH 4.',frame:deskFrame(1)},
 {title:'Une prévision',kind:'num',html:`<p>Si l’acide chlorhydrique est un acide fort, il réagit totalement avec l’eau.</p>`,q:v=>`Quel pH prévois-tu pour S₁ (C₁ = ${SCI(v.C1)} mol/L) ?`,a:v=>-Math.log10(v.C1),tol:.02,hints:['Pour un acide fort, [H₃O⁺] = C.','pH = −log C₁.'],ok:v=>'Exact : pH = −log('+SCI(v.C1)+') = '+fr(-Math.log10(v.C1),2)+'.',frame:deskFrame(1)},
 {title:'La mesure',kind:'do',dur:6,html:`<p>Le pH-mètre est étalonné, l’électrode rincée et essuyée.</p>`,q:'Lance la mesure et attends la stabilisation.',ok:v=>'Le pH-mètre affiche '+fr(v.pHm,2)+'.',frame:(p,c,v)=>doPH(p,v)},
 {title:'Conclure',kind:'choice',html:v=>`<p>pH mesuré : <b>${fr(v.pHm,2)}</b>. pH prévu pour un acide fort : <b>${fr(-Math.log10(v.C1),2)}</b>.</p>`,q:'Que peux-tu conclure ?',opts:['L’acide chlorhydrique est un acide fort','L’acide chlorhydrique est un acide faible','On ne peut rien conclure'],a:0,why:['','Pour un acide faible, le pH serait nettement supérieur à la prévision.','La mesure est en accord avec la prévision, à l’incertitude près.'],ok:'Oui : [H₃O⁺] = C₁, la réaction avec l’eau est totale.',frame:(p,c,v)=>doPH(1,v)},
 {title:'Et l’acide éthanoïque ?',kind:'num',html:v=>`<p>Ton voisin a préparé de la même façon une solution d’<b>acide éthanoïque</b> à C = ${SCI(v.Cw)} mol/L. Il mesure <b>pH = ${fr(v.pHw,2)}</b>.</p>`,q:'Calcule le taux d’avancement final τ de la réaction de l’acide éthanoïque avec l’eau (en %).',u:'%',a:v=>10**-v.pHw/v.Cw*100,tol:.05,hints:v=>['[H₃O⁺]<sub>f</sub> = 10<sup>−pH</sup> = 10<sup>−'+fr(v.pHw,2)+'</sup> mol/L.','τ = [H₃O⁺]<sub>f</sub> / C, puis multiplie par 100.'],ok:v=>'τ ≈ '+fr(10**-v.pHw/v.Cw*100,1)+' % : la réaction avec l’eau est très limitée.',frame:(p,c,v)=>doPH(1,v)},
 {title:'Fort ou faible ?',kind:'choice',html:v=>`<p>τ ≈ ${fr(10**-v.pHw/v.Cw*100,1)} %.</p>`,q:'L’acide éthanoïque est donc un acide…',opts:['fort, car son pH est inférieur à 7','faible, car sa réaction avec l’eau est limitée (τ &lt; 100 %)'],a:1,why:['Un pH inférieur à 7 indique seulement une solution acide.',''],ok:'Exact.',frame:(p,c,v)=>doPH(1,v)},
 {title:'Bilan',kind:'end',html:`<p>Bravo, tu as terminé l’exercice de laboratoire du chapitre 1. Clique sur « 🎲 Nouvelles valeurs » pour le refaire avec une autre dilution.</p>`,end:`<div class="q"><p class="lab">Ce que tu sais faire maintenant</p><ul><li>Calculer un facteur de dilution et le volume à prélever.</li><li>Choisir la verrerie jaugée adaptée.</li><li>Réaliser une dilution dans le bon ordre.</li><li>Étalonner un pH-mètre et mesurer un pH.</li><li>Distinguer un acide fort d’un acide faible.</li></ul></div><p>Pour aller plus loin, va dans l’onglet <b>Labo libre</b> : tu pourras diluer et mesurer toi-même acides et bases.</p>`,frame:(p,c,v)=>doDil(1,v)}]};

window.CHAP={num:1,theme:'matiere',themeName:'Constitution et transformations de la matière',title:'Réactions acide-base',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_COURS},
 {id:'dilution',label:'Réaliser une dilution',type:'slides',kick:'Animation',slides:SL_DIL},
 {id:'ph',label:'Mesurer un pH',type:'slides',kick:'Animation',slides:SL_PH},
 {id:'exercice',label:'Exercice de labo',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'bench'},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labos libres',title:'Expérimente librement',html:'Dans le labo libre, tu choisis toi-même les solutions, les dilutions et les mesures, puis tu relèves des défis.',items:[{t:'Mesurer un pH, diluer une solution',d:'Acides et bases forts ou faibles, dilutions successives, taux d’avancement.',href:'../labs/ph-dilution.html'},{t:'Titrage pH-métrique',d:'Pour aller plus loin (chapitre 3) : suivre le pH pendant un titrage.',href:'../labs/titrage-ph.html'}]}]};
}
