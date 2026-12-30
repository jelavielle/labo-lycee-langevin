{
/* Première STL · SPCL · Chapitre 3 · Réactions de synthèse */
const {t:T,ease,seg,arrow}=G;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',');
const curve=(x1,y1,x2,y2,bend=-60,c='var(--mouvement)')=>{const mx=(x1+x2)/2,my=(y1+y2)/2,dx=x2-x1,dy=y2-y1,l=Math.hypot(dx,dy)||1,cx=mx-dy/l*bend,cy=my+dx/l*bend;const a=Math.atan2(y2-cy,x2-cx);
  return `<path d="M${x1} ${y1} Q${cx} ${cy} ${x2} ${y2}" style="fill:none;stroke:${c};stroke-width:3"/><path d="M${x2} ${y2} L${x2-14*Math.cos(a-.4)} ${y2-14*Math.sin(a-.4)} L${x2-14*Math.cos(a+.4)} ${y2-14*Math.sin(a+.4)} Z" style="fill:${c}"/>`};
const lp=(x,y,a=0)=>`<line x1="${x-9*Math.cos(a)}" y1="${y-9*Math.sin(a)}" x2="${x+9*Math.cos(a)}" y2="${y+9*Math.sin(a)}" style="stroke:var(--ink);stroke-width:3"/>`;
function sites(p){let s='';s+=T(200,210,'C',{s:34,b:1})+`<line x1="222" y1="200" x2="330" y2="200" style="stroke:var(--ink);stroke-width:4"/>`+T(355,212,'O',{s:34,b:1})+lp(355,170)+lp(355,232)+`<line x1="377" y1="200" x2="430" y2="200" style="stroke:var(--ink);stroke-width:4"/>`+T(448,212,'H',{s:30,b:1});
  if(p>.25)s+=T(200,160,'δ+',{s:22,b:1,c:'var(--matiere)'})+T(355,140,'δ−',{s:22,b:1,c:'var(--mouvement)'})+T(448,160,'δ+',{s:22,b:1,c:'var(--matiere)'});
  if(p>.5)s+=T(200,290,'site accepteur',{s:15,b:1,c:'var(--matiere)'})+T(200,312,'(électrophile)',{s:14,c:'var(--matiere)'})+T(380,290,'site donneur',{s:15,b:1,c:'var(--mouvement)'})+T(380,312,'(nucléophile)',{s:14,c:'var(--mouvement)'});
  if(p>.8)s+=T(300,380,'O plus électronégatif que C et H : liaisons polarisées',{s:15,b:1,c:'var(--acc-ink)'});return s}
function fleche(p){let s='';s+=T(110,212,'H−O',{s:30,b:1})+T(152,186,'⊖',{s:18,b:1})+lp(140,232)+T(330,212,'C',{s:30,b:1})+`<line x1="350" y1="202" x2="440" y2="202" style="stroke:var(--ink);stroke-width:4"/>`+T(462,212,'Cl',{s:30,b:1});
  s+=`<line x1="330" y1="180" x2="330" y2="140" style="stroke:var(--ink);stroke-width:3"/><line x1="320" y1="230" x2="295" y2="260" style="stroke:var(--ink);stroke-width:3"/><line x1="340" y1="230" x2="365" y2="260" style="stroke:var(--ink);stroke-width:3"/>`+T(330,130,'H',{s:16})+T(288,280,'H',{s:16})+T(372,280,'H',{s:16});
  if(p>.2)s+=curve(146,228,312,206,-70);if(p>.45)s+=curve(395,195,460,180,-40);
  if(p>.65)s+=T(300,340,'la flèche part d’un doublet (donneur) et va vers un atome accepteur',{s:15,b:1,c:'var(--acc-ink)'});if(p>.85)s+=T(300,375,'HO⁻ + CH₃−Cl → CH₃−OH + Cl⁻ : substitution',{s:16,b:1});return s}
function types(p){let s='';const R=[['substitution','un atome ou groupe en remplace un autre','CH₃−Cl + HO⁻ → CH₃−OH + Cl⁻'],['addition','deux réactifs donnent un seul produit','CH₂=CH₂ + H₂ → CH₃−CH₃'],['élimination','une petite molécule est éliminée','CH₃−CH₂OH → CH₂=CH₂ + H₂O']];
  R.forEach(([n,d,e],i)=>{if(p<i*.25)return;const y=90+i*105;s+=`<rect x="40" y="${y-40}" width="520" height="86" rx="12" style="fill:var(--soft)"/>`+T(60,y-12,n,{s:18,b:1,a:'start',c:'var(--acc-ink)'})+T(60,y+12,d,{s:14,a:'start'})+T(540,y+34,e,{s:14,b:1,a:'end'})});return s}
function hydro(p){let s='';const k=ease(seg(p,.2,.7));s+=T(150,150,'C = C',{s:30,b:1})+T(150,110,'H   H',{s:18})+T(150,195,'H   H',{s:18})+T(270,150,'+',{s:28})+T(340,150,'H−H',{s:28,b:1});
  s+=arrow(410,140,480,140,'var(--ink)')+T(445,120,'Ni, Pd ou Pt',{s:13,b:1,c:'var(--energie)'});if(k>.9)s+=T(520,150,'C−C',{s:28,b:1})+T(520,110,'H H',{s:16})+T(520,190,'H H',{s:16});
  if(p>.7)s+=T(300,280,'addition de dihydrogène sur une double liaison',{s:16,b:1})+T(300,310,'le métal est un catalyseur : il n’est pas consommé',{s:15,c:'var(--acc-ink)'});return s}
function alcools(p){let s='';const R=[['primaire','R−CH₂−OH','aldéhyde, puis acide carboxylique'],['secondaire','R−CH(OH)−R′','cétone'],['tertiaire','R−C(OH)(R′)−R″','pas d’oxydation ménagée']];
  s+=T(160,50,'classe',{s:14,b:1,c:'var(--mut)'})+T(320,50,'exemple',{s:14,b:1,c:'var(--mut)'})+T(480,50,'oxydation ménagée',{s:14,b:1,c:'var(--mut)'});
  R.forEach(([c,f,o],i)=>{if(p<i*.22)return;const y=100+i*80;s+=`<rect x="40" y="${y-28}" width="520" height="56" rx="10" style="fill:${i===2?'var(--soft)':'var(--acc-soft)'}"/>`+T(110,y+6,c,{s:16,b:1})+T(290,y+6,f,{s:15})+T(470,y+6,o,{s:13,b:1})});
  if(p>.75)s+=T(300,370,'déshydratation (acide, chauffage) : alcool → alcène + eau',{s:15,b:1,c:'var(--acc-ink)'});return s}
function acidite(p){let s='';const R=[['acide carboxylique','R−COOH','pK(A) ≈ 4 à 5'],['eau','H−O−H','pK(A) = 14'],['alcool','R−OH','pK(A) ≈ 16 à 18']];
  R.forEach(([n,f,k],i)=>{if(p<i*.2)return;const y=110+i*85;s+=T(140,y,n,{s:16,b:1})+T(320,y,f,{s:17})+T(480,y,k,{s:15,b:1,c:'var(--acc-ink)'})});
  if(p>.6)s+=arrow(560,330,560,90,'var(--matiere)')+T(545,345,'plus acide',{s:13,b:1,a:'end',c:'var(--matiere)'});if(p>.8)s+=T(280,380,'H lié à O : hydrogène labile, plus ou moins facile à arracher',{s:14,b:1});return s}

const SL=[
 {title:'Sites donneurs et accepteurs',dur:12,html:`<p>Une liaison entre deux atomes d’électronégativités différentes est polarisée : l’atome le plus électronégatif porte une charge partielle δ−.</p><p>Un site riche en électrons (doublet non liant, charge −, liaison multiple) est un site <b>donneur</b> ; un site pauvre en électrons (δ+, charge +) est un site <b>accepteur</b>.</p>`,frame:sites},
 {title:'La flèche courbe',dur:12,html:`<p>Une <b>flèche courbe</b> représente le déplacement d’un doublet d’électrons. Elle part toujours d’un site donneur (doublet) et pointe vers un site accepteur.</p><p>Elle permet d’interpréter un <b>mécanisme réactionnel</b>, étape par étape.</p>`,frame:fleche},
 {title:'Hydrogène labile et acidité',dur:10,html:`<p>Un atome H lié à un atome électronégatif (O, N) est un <b>hydrogène labile</b> : il peut être capté par une base.</p><p>On compare les acidités grâce aux pK<sub>A</sub> : un acide carboxylique est bien plus acide qu’un alcool.</p>`,frame:acidite},
 {title:'Les types de réactions',dur:12,html:`<p>On distingue les <b>substitutions</b>, les <b>additions</b> et les <b>éliminations</b>, en comparant les réactifs et les produits.</p><p>S’y ajoutent les réactions acide-base et d’oxydoréduction.</p>`,frame:types},
 {title:'L’hydrogénation',dur:10,html:`<p>L’<b>hydrogénation</b> est l’addition de dihydrogène H₂ sur une liaison double C=C. Elle nécessite un <b>catalyseur</b> métallique (nickel, palladium, platine).</p><p>Exemple industriel : durcir les huiles végétales en margarine.</p>`,frame:hydro},
 {title:'La réactivité des alcools',dur:13,html:`<p>La <b>classe</b> d’un alcool dépend du nombre d’atomes de carbone liés au carbone fonctionnel.</p><p><b>Oxydation ménagée</b> (permanganate ou dichromate en milieu acide) : un alcool primaire donne un aldéhyde puis un acide carboxylique, un alcool secondaire une cétone ; un alcool tertiaire ne réagit pas.</p><p><b>Déshydratation</b> : alcool → alcène + eau (élimination).</p>`,frame:alcools}];

const ALC=[['propan-1-ol','CH₃−CH₂−CH₂OH',0],['butan-1-ol','CH₃−CH₂−CH₂−CH₂OH',0],['propan-2-ol','CH₃−CH(OH)−CH₃',1],['butan-2-ol','CH₃−CH(OH)−CH₂−CH₃',1],['2-méthylpropan-2-ol','(CH₃)₃C−OH',2]];
const EXO={vars:()=>({a:Math.floor(Math.random()*ALC.length),t:Math.floor(Math.random()*3)}),stages:[
 {title:'Le type de réaction',kind:'choice',html:v=>`<p>Réaction : <b>${['CH₃−CH₂−Br + HO⁻ → CH₃−CH₂−OH + Br⁻','CH₂=CH−CH₃ + H₂ → CH₃−CH₂−CH₃','CH₃−CH(OH)−CH₃ → CH₂=CH−CH₃ + H₂O'][v.t]}</b>.</p>`,q:'Il s’agit d’une…',opts:['substitution','addition','élimination'],a:v=>v.t,hints:['Compare le nombre de réactifs et de produits.'],frame:types},
 {title:'Le sens de la flèche',kind:'choice',html:'<p>Dans l’étape HO⁻ + CH₃−Cl, une flèche courbe est tracée.</p>',q:'Elle part…',opts:['du doublet de l’oxygène vers le carbone','du carbone vers l’oxygène','du chlore vers l’oxygène'],a:0,hints:['La flèche part d’un site donneur (doublet) vers un site accepteur (δ+).'],frame:fleche},
 {title:'La classe de l’alcool',kind:'choice',html:v=>`<p>Alcool : <b>${ALC[v.a][0]}</b>, ${ALC[v.a][1]}.</p>`,q:'Quelle est sa classe ?',opts:['primaire','secondaire','tertiaire'],a:v=>ALC[v.a][2],hints:['Compte les atomes de carbone liés au carbone qui porte OH.'],frame:alcools},
 {title:'Son oxydation ménagée',kind:'choice',html:v=>`<p>On oxyde le ${ALC[v.a][0]} par un défaut de permanganate en milieu acide.</p>`,q:'Quel produit obtient-on ?',opts:['un aldéhyde','une cétone','pas de réaction'],a:v=>ALC[v.a][2],hints:['Primaire → aldéhyde ; secondaire → cétone ; tertiaire → rien.'],frame:alcools},
 {title:'Le catalyseur',kind:'choice',html:'<p>L’hydrogénation se fait en présence de nickel.</p>',q:'Le nickel…',opts:['accélère la réaction sans être consommé','est un réactif consommé','déplace l’équilibre'],a:0,hints:['Définition d’un catalyseur.'],frame:hydro},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Repérer sites donneurs et accepteurs, tracer une flèche courbe.</li><li>Reconnaître substitution, addition, élimination.</li><li>Prévoir l’oxydation ménagée d’un alcool.</li></ul></div><p>Dans <b>Manipuler</b>, identifie la classe d’un alcool inconnu.</p>`,frame:alcools}]};

/* paillasse : identifier la classe d’un alcool */
const DEF={title:'Identifier la classe d’un alcool',kick:'Paillasse virtuelle : tests',
mission(){return{a:PICK(ALC)}},
init(){return{t:{k:0,d:0,f:0},ans:null,warm:0}},
missionHTML:M=>`<p><b>Mission :</b> le flacon X contient un alcool inconnu. Réalise les tests, puis donne sa classe.</p><ul><li>Tube 1 : permanganate de potassium acidifié (violet).</li><li>Tube 2 : test à la 2,4-DNPH sur le produit d’oxydation (précipité jaune-orangé si aldéhyde ou cétone).</li><li>Tube 3 : liqueur de Fehling, chauffée (précipité rouge brique si aldéhyde).</li></ul>`,
objs(){return[]},
tick(dt,S){if(S.warm>0){S.warm=Math.max(0,S.warm-dt);return true}return false},
draw(S,M,E){let s='';const cl=M.a[2];const tube=(x,lab,col,ppt,on)=>`<rect x="${x-22}" y="90" width="44" height="210" rx="22" style="fill:#f8fbff;stroke:var(--ink);stroke-width:2"/>`+(on?`<rect x="${x-20}" y="200" width="40" height="98" rx="18" style="fill:${col}"/>`+(ppt?`<ellipse cx="${x}" cy="284" rx="16" ry="9" style="fill:${ppt}"/>`:''):'')+T(x,330,lab,{s:14,b:1});
  const c1=S.t.k?(cl<2?'#f2f2f2':'#8a2be2'):'';s+=tube(150,'Tube 1',c1,cl<2&&S.t.k?'#6b4a2e':null,S.t.k);
  s+=tube(300,'Tube 2','#f6e7a8',S.t.d?(cl<2?'#e68a00':null):null,S.t.d);
  const red=S.t.f&&cl===0&&S.warm<=0;s+=tube(450,'Tube 3',S.t.f?(red?'#3a6fd8':'#2f6be0'):'',red?'#b5451b':null,S.t.f);if(S.warm>0)s+=T(450,70,'chauffage…',{s:14,b:1,c:'var(--energie)'});
  s+=`<rect x="250" y="360" width="100" height="40" rx="8" style="fill:#e8e0cc;stroke:var(--ink)"/>`+T(300,386,'alcool X',{s:14,b:1});return s},
controls(S){return[{label:'Tests',items:[{t:'Tube 1 : KMnO₄ acidifié',a:'k'},{t:'Tube 2 : 2,4-DNPH',a:'d'},{t:'Tube 3 : Fehling + chauffer',a:'f'}]},{label:'Conclusion',items:[{t:'Primaire',a:'c0'},{t:'Secondaire',a:'c1'},{t:'Tertiaire',a:'c2'}]}]},
act(a,S,M,E){const cl=M.a[2];if(a==='k'){S.t.k=1;return cl<2?E.ok('Le permanganate se décolore : l’alcool a été oxydé.'):E.say('La solution reste violette : pas d’oxydation.')}
  if(a==='d'){if(!S.t.k)return E.err('Le test porte sur le produit d’oxydation : réalise d’abord le tube 1.','ordre');S.t.d=1;return E.say(cl<2?'Précipité jaune-orangé : le produit est un aldéhyde ou une cétone.':'Pas de précipité.')}
  if(a==='f'){if(!S.t.k)return E.err('Réalise d’abord l’oxydation (tube 1).','ordre');S.t.f=1;S.warm=2;return E.say(cl===0?'Après chauffage : précipité rouge brique, le produit est un aldéhyde.':'Après chauffage : la solution reste bleue.')}
  if(a[0]==='c'){if(!(S.t.k&&S.t.d&&S.t.f))return E.err('Fais les trois tests avant de conclure.','tests');S.ans=+a[1]===cl;return S.ans?E.ok('Exact : X est le '+M.a[0]+', alcool '+['primaire','secondaire','tertiaire'][cl]+'.'):E.err('Relie chaque test au produit formé : aldéhyde (Fehling +), cétone (DNPH + seul), aucun (permanganate reste violet).','classe')}},
hint(S){if(!S.t.k)return 'Commence par le permanganate.';return 'DNPH positif : aldéhyde ou cétone. Fehling positif : aldéhyde seulement.'},
bilan(S,M){return{items:[[!!(S.t.k&&S.t.d&&S.t.f),'Les trois tests réalisés',''],[!!S.ans,'Classe identifiée',M.a[0]+' : '+['primaire','secondaire','tertiaire'][M.a[2]]]],html:'<p class="small">Un témoin (alcool connu) testé en parallèle rend la conclusion plus sûre.</p>'}},
demo:[['a','k'],['a','d'],['a','f'],['t',2.2],['f',(S,M,B)=>B.act('c'+M.a[2])]]};

window.CHAP={num:3,level:'stl1',fam:'spcl',drill:'stl1-spcl3',chip:'3',theme:'matiere',themeName:'Première STL · Sciences physiques et chimiques en laboratoire',title:'Réactions de synthèse',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
{/* paillasse ajoutée : rendement d’une synthèse */
//@include tpkit.js
//@include tpshared.js
ADD('rendement','Rendement d’une synthèse',DR);
}
