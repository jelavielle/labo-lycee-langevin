{
/* Première spécialité · Chapitre 3 · Oxydoréduction et titrage */
const {t:T,arrow,bubble,ease,seg,lerp,plot,beaker,burette,stand,stirrer}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const bench=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
const rnd=(i,k)=>((Math.sin(i*12.9898+k*78.233)*43758.5453)%1+1)%1;
const ZN='#a9b4c6',CUc='#c8743a';
const elec=(x,y)=>`<circle cx="${x}" cy="${y}" r="7" style="fill:#f5c542;stroke:var(--ink);stroke-width:1"/>`+T(x,y+4,'e⁻',{s:8,b:1});

/* 1. transfert d’électrons : zinc dans Cu²⁺ */
function zinc(p){let s=bench;const k=ease(seg(p,.2,.9));
  s+=beaker(170,170,260,214,.8,`rgba(40,110,220,${(.45*(1-k)+.05).toFixed(2)})`,'');
  s+=`<rect x="285" y="120" width="30" height="240" rx="4" style="fill:${ZN};stroke:var(--ink);stroke-width:1.5"/>`+T(300,110,'zinc Zn',{b:1,s:14});
  for(let i=0;i<Math.floor(18*k);i++)s+=`<circle cx="${280+(i%2?36:-2)+rnd(i,1)*4}" cy="${230+(i*7)%120}" r="4" style="fill:${CUc}"/>`;
  for(let i=0;i<3;i++){const f=(p*2+i/3)%1;if(p<.9)s+=elec(lerp(300,lerp(200,400,i/2),f),lerp(260,300+i*20,f))}
  if(p>.2)s+=T(120,240,'Cu²⁺ (bleu)',{s:13,b:1,a:'end'});
  if(p>.45)s+=bubble(20,30,560,'Zn cède des électrons (il est oxydé) ; Cu²⁺ les capte (il est réduit)');
  if(p>.85)s+=T(300,410,'Cu²⁺ + Zn → Cu + Zn²⁺',{b:1,s:18});return s}
/* 2. oxydant, réducteur, couple */
function couple(p){let s='';const k=ease(seg(p,.2,.7));
  s+=`<rect x="70" y="140" width="150" height="80" rx="16" style="fill:var(--acc-soft);stroke:var(--acc);stroke-width:2"/>`+T(145,188,'Ox',{s:30,b:1});
  s+=`<rect x="380" y="140" width="150" height="80" rx="16" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`+T(455,188,'Red',{s:30,b:1});
  s+=arrow(230,165,370,165,'var(--ink)')+arrow(370,200,230,200,'var(--ink)');
  s+=T(300,150,'+ n e⁻ (réduction)',{s:13,b:1})+T(300,225,'− n e⁻ (oxydation)',{s:13,b:1});
  for(let i=0;i<3;i++){const f=(k+i*.2)%1;if(k>0&&k<1)s+=elec(lerp(240,360,f),130)}
  if(p>.5)s+=T(300,290,'Ox + n e⁻ = Red',{s:30,b:1,c:'var(--acc-ink)'});
  if(p>.75)s+=bubble(110,320,380,'un Oxydant Gagne des e⁻, un Réducteur Perd des e⁻');return s}
/* 3. demi-équation MnO₄⁻/Mn²⁺ */
function demi(p){return MK.deriv([{p:'MnO₄⁻ = Mn²⁺',n:'① écrire Ox = Red'},{p:'MnO₄⁻ = Mn²⁺ + 4 H₂O',n:'② équilibrer O avec H₂O'},{p:'MnO₄⁻ + 8 H⁺ = Mn²⁺ + 4 H₂O',n:'③ équilibrer H avec H⁺'},{p:'MnO₄⁻ + 8 H⁺ + 5 e⁻ = Mn²⁺ + 4 H₂O',n:'④ équilibrer les charges avec e⁻'}],p,{fs:22,x:24,y:80})}
/* 4. équation d’oxydoréduction */
function redox(p){return MK.deriv([{p:'MnO₄⁻ + 8 H⁺ + 5 e⁻ → Mn²⁺ + 4 H₂O',n:'× 1'},{p:'Fe²⁺ → Fe³⁺ + e⁻',n:'× 5'},{p:'MnO₄⁻ + 8 H⁺ + 5 Fe²⁺ → Mn²⁺ + 4 H₂O + 5 Fe³⁺',n:'on additionne : 5 e⁻ échangés'}],p,{fs:20,x:20,y:90})}
/* 5-8. titrage */
const VIO='rgba(150,40,160,';
function montage(V,VE,pour=false,step=0){let s=bench+stand(120,30,300);const left=Math.max(0,1-V/25);
  s+=burette(300,40,left*.95,VIO+'.75)',230);
  if(pour)s+=`<circle cx="300" cy="${300+((step*37)%1)*20}" r="3" style="fill:${VIO}.8)"/>`;
  const ex=V>VE?Math.min(1,(V-VE)/1.2):0;
  s+=`<path d="M255 300h90l-10 0l30 76h-130l30-76z" style="fill:none"/>`;
  s+=`<path d="M280 300v20l-38 56h116l-38-56v-20" style="fill:${V>VE?VIO+(.12+.4*ex).toFixed(2)+')':'rgba(230,220,180,.35)'};stroke:var(--ink);stroke-width:2"/>`;
  s+=stirrer(220,376,160);
  s+=T(470,80,'V = '+fr(V,1)+' mL',{b:1,s:20});
  return s}
function equiv(p,VE=12.4){const V=lerp(0,18,ease(seg(p,0,.85)));let s=montage(V,VE,p<.85,p*40);
  if(V<VE&&p>.1)s+=bubble(380,120,200,'le violet disparaît : MnO₄⁻ est limitant');
  if(V>=VE)s+=bubble(380,120,200,'la couleur violette persiste : équivalence dépassée');
  if(V>=VE)s+=T(470,240,'V_{E} = '+fr(VE,1)+' mL',{b:1,s:20,c:'var(--acc-ink)'});return s}
function bars(p,VE=12.4){const V=lerp(0,20,ease(seg(p,0,.8)));const nFe=Math.max(0,5*(VE-V)),nMn=Math.max(0,V-VE);let s=`<line x1="80" x2="520" y1="330" y2="330" style="stroke:var(--ink);stroke-width:2"/>`;
  s+=`<rect x="140" y="${330-nFe*4}" width="70" height="${nFe*4}" rx="4" style="fill:#7fae6a;stroke:var(--ink)"/>`+T(175,355,'Fe²⁺ (titré)',{b:1,s:14});
  s+=`<rect x="390" y="${330-nMn*20}" width="70" height="${nMn*20}" rx="4" style="fill:${VIO}.7);stroke:var(--ink)"/>`+T(425,355,'MnO₄⁻ en excès',{b:1,s:14});
  s+=T(300,50,'V versé = '+fr(V,1)+' mL',{b:1,s:20});
  s+=T(300,85,V<VE?'avant l’équivalence : le titrant est limitant':V<VE+.3?'équivalence : proportions stœchiométriques':'après : le titré est épuisé, le titrant est en excès',{s:15,b:1,c:'var(--acc-ink)'});return s}
function relation(p){return MK.deriv([{p:'\\frac{n₀(Fe²⁺)}{5} = \\frac{n(MnO₄⁻)_{E}}{1}',n:'à l’équivalence'},{p:'n₀(Fe²⁺) = 5 C_{B} V_{E}',n:'n = C × V'},{p:'C_{A} = \\frac{5 C_{B} V_{E}}{V_{A}}',n:'on divise par V_{A}'}],p,{fs:22,x:30,y:90})}
const SL_C=[
 {title:'Un transfert d’électrons',dur:8,html:`<p>Une lame de zinc dans une solution de sulfate de cuivre se recouvre de cuivre et la solution se décolore.</p><p>Le zinc <b>cède</b> des électrons, les ions Cu²⁺ les <b>captent</b> : c’est une réaction d’<b>oxydoréduction</b>.</p>`,frame:zinc},
 {title:'Oxydant, réducteur, couple',dur:8,html:`<p>Un <b>oxydant</b> peut capter des électrons, un <b>réducteur</b> peut en céder.</p><p>Un oxydant et son réducteur conjugué forment un <b>couple Ox/Red</b>, relié par une demi-équation :</p><p class="f">Ox + n e⁻ = Red</p><p><b>Réduction</b> = gain d’électrons ; <b>oxydation</b> = perte d’électrons.</p><p class="small">Couples à connaître : Cu²⁺/Cu ; Zn²⁺/Zn ; Ag⁺/Ag ; Fe²⁺/Fe ; Fe³⁺/Fe²⁺ ; H⁺/H₂ ; I₂/I⁻ ; MnO₄⁻/Mn²⁺ ; S₄O₆²⁻/S₂O₃²⁻ ; O₂/H₂O.</p>`,frame:couple},
 {title:'Écrire une demi-équation',dur:10,html:`<p>En milieu acide :</p><ol><li>écrire Ox = Red ;</li><li>équilibrer les éléments autres que O et H ;</li><li>équilibrer O avec H₂O ;</li><li>équilibrer H avec H⁺ ;</li><li>équilibrer les charges avec des électrons, du côté de l’oxydant.</li></ol>`,frame:demi},
 {title:'L’équation d’oxydoréduction',dur:9,html:`<p>Le réducteur d’un couple cède ses électrons à l’oxydant d’un autre couple.</p><p>On multiplie les demi-équations pour que le nombre d’électrons cédés soit égal au nombre d’électrons captés, puis on additionne : <b>aucun électron</b> n’apparaît dans l’équation.</p>`,frame:redox},
 {title:'Le titrage',dur:9,html:`<p>Titrer, c’est faire réagir l’espèce à doser (<b>réactif titré</b>, dans l’erlenmeyer) avec un réactif de concentration connue (<b>réactif titrant</b>, dans la burette).</p><p>La réaction support doit être <b>rapide, totale et unique</b>. C’est un dosage destructif.</p>`,frame:p=>montage(lerp(0,8,p),12.4,true,p*30)},
 {title:'L’équivalence',dur:10,html:`<p>À l’<b>équivalence</b>, les réactifs titré et titrant ont été introduits dans les proportions stœchiométriques : il y a <b>changement de réactif limitant</b>.</p><ul><li>avant : le titrant versé est limitant ;</li><li>après : le titré est épuisé, le titrant est en excès.</li></ul>`,frame:p=>bars(p)},
 {title:'Repérer l’équivalence par la couleur',dur:10,html:`<p>Dans un <b>titrage colorimétrique</b>, l’équivalence est repérée par un changement de couleur.</p><p>Ici, les ions permanganate MnO₄⁻ (violets) sont décolorés tant qu’il reste des ions Fe²⁺ ; la teinte violette <b>persiste</b> dès que l’équivalence est dépassée.</p><p class="small">Autre cas : l’empois d’amidon, bleu en présence de diiode.</p>`,frame:p=>equiv(p)},
 {title:'Exploiter l’équivalence',dur:9,html:`<p>Pour la réaction a A + b B → …, avec A titré et B titrant :</p><p class="f">\\frac{n₀(A)}{a} = \\frac{n_{B,E}}{b}, soit \\frac{C_{A} V_{A}}{a} = \\frac{C_{B} V_{E}}{b}</p><p>V<sub>E</sub> : volume de titrant versé à l’équivalence.</p>`,frame:relation}];

/* animation : titrage colorimétrique pas à pas */
const SL_D=[
 {title:'Remplir la burette',dur:6,html:`<p>On rince la burette à l’eau distillée puis avec la solution titrante (permanganate de potassium, C<sub>B</sub> connue). On la remplit et on ajuste le zéro.</p>`,frame:p=>montage(0,12.4)+bubble(360,140,220,'bas du ménisque sur le zéro')},
 {title:'Prélever la solution titrée',dur:6,html:`<p>On prélève V<sub>A</sub> = 10,0 mL de solution de sulfate de fer(II) avec une <b>pipette jaugée</b>, que l’on verse dans l’erlenmeyer avec quelques mL d’acide sulfurique.</p>`,frame:p=>montage(0,12.4)+bubble(360,140,220,'V_{A} = 10,0 mL à la pipette jaugée')},
 {title:'Titrage rapide',dur:8,html:`<p>On verse mL par mL pour encadrer l’équivalence : la couleur persiste entre 12 et 13 mL.</p>`,frame:p=>montage(lerp(0,13,ease(p)),12.4,p<.95,p*40)},
 {title:'Titrage précis',dur:9,html:`<p>On recommence et, à l’approche de 12 mL, on verse <b>goutte à goutte</b>. On note V<sub>E</sub> à la première goutte qui donne une teinte violette persistante.</p>`,frame:p=>equiv(.55+.45*p)}];

/* exercice guidé : teneur en diiode de la Bétadine */
const EXO={kick:'Exercice',vars:()=>{const Cb=PICK([.05,.1]),VE=PICK([9.6,10.4,11.2,12.6,13.8,14.4]),Va=10;return{Cb,VE,Va,Ca:Cb*VE/(2*Va)}},stages:[
 {title:'Identifier l’oxydant',kind:'choice',html:`<p>On titre le diiode I₂ d’une solution antiseptique par les ions thiosulfate S₂O₃²⁻. Couples : I₂/I⁻ et S₄O₆²⁻/S₂O₃²⁻.</p>`,q:'Dans cette réaction, quelle espèce est l’oxydant ?',opts:['les ions thiosulfate S₂O₃²⁻','le diiode I₂','les ions iodure I⁻'],a:1,why:['S₂O₃²⁻ est le réducteur de son couple : il cède des électrons.','','I⁻ est un produit, pas un réactif.'],ok:'I₂ capte des électrons : il est réduit en I⁻.',frame:p=>couple(1)},
 {title:'La demi-équation du diiode',kind:'choice',html:`<p>Couple I₂/I⁻.</p>`,q:'Quelle est la demi-équation ?',opts:['I₂ = I⁻ + e⁻','I₂ + 2 e⁻ = 2 I⁻','I₂ + e⁻ = 2 I⁻'],a:1,why:['L’élément iode n’est pas conservé, et les électrons sont du côté du réducteur.','','Les charges ne sont pas équilibrées : 0 − 1 ≠ −2.'],frame:p=>couple(1)},
 {title:'L’équation du titrage',kind:'choice',html:`<p>2 S₂O₃²⁻ = S₄O₆²⁻ + 2 e⁻ et I₂ + 2 e⁻ = 2 I⁻.</p>`,q:'Quelle est l’équation de la réaction support du titrage ?',opts:['I₂ + 2 S₂O₃²⁻ → 2 I⁻ + S₄O₆²⁻','I₂ + S₂O₃²⁻ → I⁻ + S₄O₆²⁻','2 I⁻ + S₄O₆²⁻ → I₂ + 2 S₂O₃²⁻'],a:0,why:['','Les éléments ne sont pas conservés.','C’est la réaction en sens inverse : les réactifs sont I₂ et S₂O₃²⁻.'],frame:p=>couple(1)},
 {title:'Repérer l’équivalence',kind:'choice',html:`<p>Le diiode colore la solution en brun-jaune ; avec de l’empois d’amidon, elle devient bleu foncé. Les autres espèces sont incolores.</p>`,q:'Comment repère-t-on l’équivalence ?',opts:['la solution devient bleue','la couleur bleue disparaît','un précipité apparaît'],a:1,why:['Le bleu signale la présence de I₂, qui est déjà là au départ.','','Aucun solide ne se forme.'],ok:'À l’équivalence, tout le diiode a réagi : la teinte bleue disparaît.',frame:p=>equiv(.3)},
 {title:'La relation à l’équivalence',kind:'choice',html:`<p>I₂ + 2 S₂O₃²⁻ → 2 I⁻ + S₄O₆²⁻.</p>`,q:'Quelle relation est vraie à l’équivalence ?',opts:['n₀(I₂) = n(S₂O₃²⁻)<sub>E</sub>','n₀(I₂) = n(S₂O₃²⁻)<sub>E</sub> / 2','n₀(I₂) = 2 n(S₂O₃²⁻)<sub>E</sub>'],a:1,why:['Il faut tenir compte des nombres stœchiométriques.','','C’est l’inverse : il faut 2 ions thiosulfate pour 1 I₂.'],frame:relation.bind(null,1)},
 {title:'La concentration en diiode',kind:'num',html:v=>`<p>V<sub>A</sub> = ${v.Va},0 mL de solution diluée ; C<sub>B</sub> = ${fr(v.Cb,3)} mol·L⁻¹ ; V<sub>E</sub> = ${fr(v.VE,1)} mL.</p>`,q:'Calcule la concentration C<sub>A</sub> en diiode.',u:'mol·L⁻¹',a:v=>v.Ca,tol:.02,hints:['n₀(I₂) = C<sub>B</sub> × V<sub>E</sub> / 2.','C<sub>A</sub> = C<sub>B</sub> × V<sub>E</sub> / (2 V<sub>A</sub>).'],frame:p=>equiv(1,12.4)},
 {title:'En concentration en masse',kind:'num',html:v=>`<p>C<sub>A</sub> = ${fr(v.Ca,4)} mol·L⁻¹ ; M(I₂) = 253,8 g·mol⁻¹.</p>`,q:'Concentration en masse en diiode ?',u:'g·L⁻¹',a:v=>v.Ca*253.8,tol:.02,hints:['C<sub>m</sub> = C × M.'],frame:p=>equiv(1,12.4)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Reconnaître oxydant et réducteur d’un couple.</li><li>Écrire une demi-équation et une équation d’oxydoréduction.</li><li>Repérer l’équivalence d’un titrage colorimétrique.</li><li>Exploiter la relation à l’équivalence.</li></ul></div><p>Dans <b>Labo libre</b>, réalise un titrage d’oxydoréduction complet.</p>`,frame:p=>equiv(1)}]};

window.CHAP={num:3,level:'premiere',chip:'3',theme:'matiere',themeName:'Première spé · Constitution et transformations de la matière',title:'Oxydoréduction et titrage',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'titrage',label:'Titrage pas à pas',type:'slides',kick:'Animation',slides:SL_D},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Réalise des titrages complets, verse goutte à goutte et repère l’équivalence.',items:[{t:'Titrage d’oxydoréduction',d:'Permanganate et ions fer(II).',href:'../labs/titrage-redox.html'},{t:'Titrage colorimétrique',d:'Choisir son indicateur coloré.',href:'../labs/titrage-colorimetrique.html'}]}]};
}
