{
/* Première spécialité · Chapitre 5 · Modèle ondulatoire et particulaire de la lumière */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const h=6.63e-34,c=3.00e8,eV=1.60e-19;
const lamCol=l=>l<380?'#9b7bd8':l<440?'#7b3fbf':l<490?'#2d6bff':l<510?'#2ec8f0':l<570?'#2dd34a':l<590?'#ffe23a':l<625?'#ff9a2d':l<=780?'#ff2d2d':'#a33';
const HL=[[-13.6,'E₁ (fondamental)'],[-3.40,'E₂'],[-1.51,'E₃'],[-0.85,'E₄'],[-0.54,'E₅']];
const YE=e=>60+Math.pow(Math.max(0,-e)/13.6,.4)*300;
const lamOf=(a,b)=>h*c/(Math.abs(HL[a][0]-HL[b][0])*eV)*1e9;
/* 1. onde électromagnétique */
function onde(p){let s='';const L=lerp(0,520,ease(seg(p,0,.5))),ph=p*14;let d='';for(let x=0;x<=L;x+=4)d+=(x?'L':'M')+(40+x)+' '+(200-70*Math.sin((x/130)*2*Math.PI-ph));
  s+=`<line x1="40" x2="570" y1="200" y2="200" style="stroke:var(--line)"/><path d="${d}" style="fill:none;stroke:var(--acc);stroke-width:3"/>`;
  if(p>.5){const x0=40+((ph/(2*Math.PI))*130)%130+32.5;s+=`<line x1="${x0}" x2="${x0+130}" y1="300" y2="300" style="stroke:var(--ink);stroke-width:2"/><line x1="${x0}" x2="${x0}" y1="292" y2="308" style="stroke:var(--ink);stroke-width:2"/><line x1="${x0+130}" x2="${x0+130}" y1="292" y2="308" style="stroke:var(--ink);stroke-width:2"/>`+T(x0+65,325,'λ',{s:22,b:1})}
  if(p>.6)s+=bubble(30,30,540,'onde électromagnétique : elle se propage même dans le vide, à c = 3,00 × 10⁸ m·s⁻¹');return s}
/* 2. domaines */
function domaines(p){let s='';const D=[['γ','#5d4a8c'],['X','#6d5ab0'],['UV','#8a6bd8'],['visible',''],['IR','#a33'],['micro-ondes','#7a4a2a'],['radio','#4a4a4a']];const W=80;
  D.forEach(([n,col],i)=>{if(p<i*.1)return;const x=20+i*W;if(n==='visible'){for(let j=0;j<W;j+=2)s+=`<rect x="${x+j}" y="160" width="2.5" height="70" style="fill:${lamCol(400+j*5)}"/>`}else s+=`<rect x="${x}" y="160" width="${W-2}" height="70" style="fill:${col}"/>`;s+=T(x+W/2,200,n,{s:n.length>6?11:14,b:1,c:'#fff'})});
  s+=arrow(30,270,570,270,'var(--ink)')+T(300,295,'λ croissante →',{s:14,b:1});
  if(p>.75)s+=T(260,140,'400 nm',{s:12,b:1})+T(340,140,'800 nm',{s:12,b:1})+bubble(130,320,340,'E du photon plus grande ← · → λ plus grande');return s}
/* 3. λ = c T */
function periode(p){let s='';const P=plot(60,40,480,200,[0,4],[-1.2,1.2],[{pts:Array.from({length:161},(_,i)=>[i/40,Math.sin(i/40*2*Math.PI)]).filter(q=>q[0]<=4*ease(seg(p,0,.5)))}],'t (fs)','champ E',{tx:[0,1,2,3,4],ty:[-1,0,1]});s+=P.svg;
  if(p>.5)s+=`<line x1="${P.X(.25)}" x2="${P.X(1.25)}" y1="${P.Y(1.1)}" y2="${P.Y(1.1)}" style="stroke:var(--ink);stroke-width:2"/>`+T(P.X(.75),P.Y(1.1)-6,'T',{b:1,s:18});
  if(p>.65)s+=T(300,320,'λ = c × T = \\frac{c}{ν}',{b:1,s:28,c:'var(--acc-ink)'});
  if(p>.85)s+=T(300,380,'valable pour toute onde périodique (le son aussi)',{s:14,c:'var(--mut)'});return s}
/* 4. photons */
function photons(p){let s='';[[600,'rouge',150],[400,'violet',300],[250,'UV',450]].forEach(([l,n,x],i)=>{const E=h*c/(l*1e-9)/eV;const r=6+E*3;for(let k=0;k<4;k++){const f=(p*1.5+k/4)%1;s+=`<circle cx="${x}" cy="${lerp(60,300,f)}" r="${r}" style="fill:${lamCol(l)};stroke:var(--ink)"/>`}
  s+=T(x,335,n+' : λ = '+l+' nm',{s:13,b:1})+(p>.4?T(x,358,'E = '+fr(E,2)+' eV',{s:14,b:1,c:'var(--acc-ink)'}):'')});
  if(p>.55)s+=T(300,395,'E = h × ν = \\frac{h × c}{λ}',{b:1,s:22});return s}
/* 5-7. diagramme de niveaux */
function niveaux(p,mode='',a=0,b=1){let s='';const Y=YE;HL.forEach(([e,n],i)=>{if(p<i*.08&&!mode)return;s+=`<line x1="150" x2="380" y1="${Y(e)}" y2="${Y(e)}" style="stroke:var(--ink);stroke-width:${i===0?3:2}"/>`+T(140,Y(e)+5,fr(e,2)+' eV',{a:'end',s:12})+T(390,Y(e)+5,n,{a:'start',s:12,b:i===0})});
  s+=`<line x1="150" x2="380" y1="${Y(0)}" y2="${Y(0)}" style="stroke:var(--mut);stroke-dasharray:5 4"/>`+T(390,Y(0)+5,'0 eV (ionisé)',{a:'start',s:11,c:'var(--mut)'})+T(265,405,'(échelle non respectée)',{s:11,c:'var(--mut)'});
  if(!mode){if(p>.6)s+=bubble(400,260,190,'énergie quantifiée : seuls ces niveaux existent');return s}
  const lam=lamOf(a,b),col=lamCol(lam);const k=ease(seg(p,.1,.6));const up=mode==='abs';const yA=Y(HL[a][0]),yB=Y(HL[b][0]);
  const ye=up?lerp(yA,yB,ease(seg(p,.45,.7))):lerp(yB,yA,ease(seg(p,.15,.4)));s+=`<circle cx="265" cy="${ye}" r="9" style="fill:#f5c542;stroke:var(--ink)"/>`;
  if(up){const x=lerp(560,275,k);if(p<.5)s+=`<path d="M${x} ${(yA+yB)/2}q-8 -8 -16 0t-16 0t-16 0" style="fill:none;stroke:${col};stroke-width:4"/>`}
  else if(p>.4){const x=lerp(275,560,ease(seg(p,.4,.9)));s+=`<path d="M${x} ${(yA+yB)/2}q-8 -8 -16 0t-16 0t-16 0" style="fill:none;stroke:${col};stroke-width:4"/>`}
  if(p>.7)s+=arrow(230,up?yA:yB,230,up?yB:yA,col);
  if(p>.75)s+=T(470,120,up?'absorption':'émission',{s:18,b:1})+T(470,150,'ΔE = '+fr(Math.abs(HL[a][0]-HL[b][0]),2)+' eV',{s:15})+T(470,175,'λ = '+Math.round(lam)+' nm',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 8. spectres de raies */
const LH=[656,486,434,410];
function spectres(p){let s='';const X=l=>60+(l-380)/(780-380)*480;
  for(let l=380;l<780;l+=2)s+=`<rect x="${X(l)}" y="80" width="3" height="60" style="fill:${lamCol(l)}"/>`;s+=T(300,70,'spectre continu (lumière blanche)',{s:13,b:1});
  if(p>.3){s+=`<rect x="60" y="180" width="480" height="60" style="fill:#111"/>`;LH.forEach(l=>s+=`<rect x="${X(l)-1.5}" y="180" width="3" height="60" style="fill:${lamCol(l)}"/>`);s+=T(300,170,'raies d’émission de l’hydrogène (gaz chaud)',{s:13,b:1})}
  if(p>.6){for(let l=380;l<780;l+=2)s+=`<rect x="${X(l)}" y="280" width="3" height="60" style="fill:${lamCol(l)}"/>`;LH.forEach(l=>s+=`<rect x="${X(l)-1.5}" y="280" width="3" height="60" style="fill:#111"/>`);s+=T(300,270,'raies d’absorption (gaz froid devant une lumière blanche)',{s:13,b:1})}
  LH.forEach(l=>s+=T(X(l),360,String(l),{s:11}));if(p>.85)s+=bubble(130,375,340,'mêmes raies : c’est la signature de l’élément');return s}
const SL_C=[
 {title:'La lumière, une onde électromagnétique',dur:8,html:`<p>La lumière est une <b>onde électromagnétique</b> : elle se propage même dans le vide, à la célérité</p><p class="f">c = 3,00 × 10⁸ m·s⁻¹</p><p>Elle est caractérisée par sa longueur d’onde λ (m) et sa fréquence ν (Hz).</p>`,frame:onde},
 {title:'Les domaines des ondes électromagnétiques',dur:8,html:`<p>Les ondes électromagnétiques sont classées en domaines : γ, X, UV, visible, IR, micro-ondes, radio.</p><p>Visible : λ de 400 nm à 800 nm, soit ν de 3,75 × 10¹⁴ Hz à 7,50 × 10¹⁴ Hz.</p>`,frame:domaines},
 {title:'Longueur d’onde, période, fréquence',dur:8,html:`<p class="f">λ = \\frac{c}{ν} = c × T</p><p>λ en m, c en m·s⁻¹, ν en Hz, T = 1/ν en s.</p><p class="small">Valable pour toutes les ondes périodiques : seule la célérité change.</p>`,frame:periode},
 {title:'Le photon',dur:9,html:`<p>Pour décrire l’interaction lumière-matière, la lumière est un flux de <b>photons</b>, de masse nulle, se déplaçant à c. Chacun transporte l’énergie :</p><p class="f">E = h × ν = \\frac{h × c}{λ}</p><p>h = 6,63 × 10⁻³⁴ J·s ; 1 eV = 1,60 × 10⁻¹⁹ J. Plus λ est courte, plus le photon est énergétique.</p>`,frame:photons},
 {title:'Une énergie quantifiée',dur:8,html:`<p>Dans un atome, l’énergie ne peut prendre que certaines valeurs : elle est <b>quantifiée</b>.</p><p>Le niveau le plus bas est l’état <b>fondamental</b> (stable), les autres sont des états <b>excités</b>.</p><p class="small">Ici, l’atome d’hydrogène.</p>`,frame:p=>niveaux(p)},
 {title:'L’absorption d’un photon',dur:8,html:`<p>Un atome absorbe un photon seulement si son énergie est <b>exactement</b> égale à l’écart entre deux niveaux. Il passe dans un état excité.</p>`,frame:p=>niveaux(p,'abs',1,2)},
 {title:'L’émission d’un photon',dur:8,html:`<p>Un atome excité revient à un niveau inférieur en émettant un photon :</p><p class="f">ΔE = |E<sub>f</sub> − E<sub>i</sub>| = h ν = \\frac{h c}{λ}</p>`,frame:p=>niveaux(p,'em',1,2)},
 {title:'Spectres de raies',dur:9,html:`<p>Un gaz chaud émet des raies colorées sur fond noir : <b>spectre d’émission</b>.</p><p>Un gaz froid éclairé en lumière blanche absorbe les mêmes radiations : <b>spectre d’absorption</b>, fond coloré barré de raies noires.</p><p>Les raies sont la <b>signature</b> d’un élément.</p>`,frame:spectres}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>{const t=PICK([[3,2],[4,2],[5,2]]);const lam=lamOf(t[0]-1,t[1]-1);return{a:t[0],b:t[1],lam,nu:c/(lam*1e-9),E:h*c/(lam*1e-9)}},stages:[
 {title:'Une lampe à hydrogène',kind:'num',html:v=>`<p>Le spectre d’une lampe à hydrogène contient une raie de longueur d’onde λ = ${Math.round(v.lam)} nm.</p><p>c = 3,00 × 10⁸ m·s⁻¹.</p>`,q:'Fréquence de cette radiation, en 10¹⁴ Hz ?',u:'× 10¹⁴ Hz',a:v=>c/(Math.round(v.lam)*1e-9)/1e14,tol:.01,hints:['ν = c / λ, avec λ en mètres.','λ = '+'… nm = … × 10⁻⁹ m.'],frame:onde.bind(null,1)},
 {title:'Le domaine',kind:'choice',html:v=>`<p>λ = ${Math.round(v.lam)} nm.</p>`,q:'Dans quel domaine se situe cette radiation ?',opts:['ultraviolet','visible','infrarouge'],a:v=>v.lam<400?0:v.lam<=800?1:2,hints:['Visible : 400 à 800 nm.'],frame:domaines.bind(null,1)},
 {title:'L’énergie d’un photon',kind:'num',html:v=>`<p>λ = ${Math.round(v.lam)} nm ; h = 6,63 × 10⁻³⁴ J·s.</p>`,q:'Énergie d’un photon, en 10⁻¹⁹ J ?',u:'× 10⁻¹⁹ J',a:v=>h*c/(Math.round(v.lam)*1e-9)/1e-19,tol:.01,hints:['E = h × c / λ.'],frame:photons.bind(null,1)},
 {title:'En électronvolts',kind:'num',html:v=>`<p>E = ${fr(h*c/(Math.round(v.lam)*1e-9)/1e-19,2)} × 10⁻¹⁹ J ; 1 eV = 1,60 × 10⁻¹⁹ J.</p>`,q:'Énergie du photon en eV ?',u:'eV',a:v=>h*c/(Math.round(v.lam)*1e-9)/eV,tol:.01,hints:['On divise par 1,60 × 10⁻¹⁹.'],frame:photons.bind(null,1)},
 {title:'La transition',kind:'choice',html:v=>`<p>Le photon a une énergie de ${fr(h*c/(Math.round(v.lam)*1e-9)/eV,2)} eV. Niveaux de l’hydrogène : E₁ = −13,6 eV ; E₂ = −3,40 eV ; E₃ = −1,51 eV ; E₄ = −0,85 eV ; E₅ = −0,54 eV.</p>`,q:'Quelle transition a produit ce photon ?',opts:['E₂ → E₁','E₃ → E₂','E₄ → E₂','E₅ → E₂'],a:v=>v.a-2,hints:['Calcule les écarts entre les niveaux proposés.','Les raies visibles de l’hydrogène correspondent à un retour sur E₂.'],frame:(p,c,v)=>niveaux(p?1:.7,'em',v.b-1,v.a-1)},
 {title:'Absorption ou émission ?',kind:'choice',html:`<p>Un atome d’hydrogène dans l’état fondamental reçoit un photon de 5,00 eV.</p>`,q:'Que se passe-t-il ?',opts:['il l’absorbe et passe au niveau E₂','rien : 5,00 eV ne correspond à aucun écart entre niveaux','il émet un photon de 5,00 eV'],a:1,why:['E₂ − E₁ = 10,2 eV, pas 5,00 eV.','','Il faudrait qu’il soit déjà excité.'],ok:'L’absorption exige l’énergie exacte d’une transition.',frame:p=>niveaux(1)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Utiliser λ = c / ν.</li><li>Calculer l’énergie d’un photon, en J et en eV.</li><li>Lire un diagramme de niveaux d’énergie.</li><li>Relier une raie à une transition.</li></ul></div>`,frame:spectres.bind(null,1)}]};

/* paillasse : lampe spectrale et transitions */
const DEF={title:'Lampe à hydrogène et transitions',kick:'Paillasse virtuelle : spectres',
mission(){const t=PICK([[3,2],[4,2],[5,2]]);return{a:t[0],b:t[1],lam:lamOf(t[0]-1,t[1]-1)}},
init(){return{hi:4,lo:0,lines:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> le spectre d’une lampe à hydrogène présente une raie à <b>λ = ${Math.round(M.lam)} nm</b>. Fais descendre l’électron d’un niveau à un autre pour retrouver la transition qui la produit, puis calcule l’énergie du photon en eV.</p>`,
objs(S,M){return HL.map((l,i)=>({id:'n'+i,name:'le niveau '+l[1],box:[150,YE(l[0])-8,230,16]}))},
draw(S,M,E){let s=niveaux(.5);const Y=YE;
  s+=`<circle cx="265" cy="${Y(HL[S.hi][0])}" r="9" style="fill:#f5c542;stroke:var(--ink)"/>`+T(265,Y(HL[S.hi][0])-14,'électron',{s:10});
  s+=`<rect x="420" y="40" width="160" height="40" style="fill:#111"/>`;S.lines.forEach(l=>{const x=420+(l-380)/400*160;s+=`<rect x="${x-1}" y="40" width="3" height="40" style="fill:${lamCol(l)}"/>`});s+=T(500,96,'spectre observé',{s:11,c:'var(--mut)'});
  const x0=420+(M.lam-380)/400*160;s+=`<path d="M${x0} 34l-5 -8h10z" style="fill:var(--ink)"/>`;return s},
click(o,S,M,E){if(o[0]==='n'){const i=+o.slice(1);if(i>S.hi){S.hi=i;E.say('L’électron est porté au niveau '+HL[i][1]+' (excitation par décharge électrique).');return true}
    if(i<S.hi){const lam=lamOf(S.hi,i);S.lines.push(lam);if(S.lines.length>6)S.lines.shift();const ok=S.hi===M.a-1&&i===0||Math.abs(lam-M.lam)<1;if(Math.abs(lam-M.lam)<1)S.ans.t=1;E[Math.abs(lam-M.lam)<1?'ok':'say']('Transition '+HL[S.hi][1].split(' ')[0]+' → '+HL[i][1].split(' ')[0]+' : photon de '+fr(Math.abs(HL[S.hi][0]-HL[i][0]),2)+' eV, λ = '+Math.round(lam)+' nm'+(lam<380?' (UV, invisible)':lam>780?' (IR, invisible)':'')+'.');S.hi=i;return true}}return false},
controls(S,M){return[{label:'Conclusion',items:[{inp:'E',ph:'E photon =',u:'eV'},{t:'Vérifier',a:'check'}]}]},
act(a,S,M,E){if(a==='check'){const v=E.inp('E'),ref=h*c/(M.lam*1e-9)/eV;S.ans.E=v;return E.cmp(v,ref,Math.abs(v-ref)<=.02*ref)?E.ok('Exact : E = h c / λ ≈ '+fr(ref,2)+' eV.'):E.err('E = h × c / λ, puis on divise par 1,60 × 10⁻¹⁹ pour l’avoir en eV.','E')}},
hint(S,M){if(!S.ans.t)return 'Clique un niveau élevé pour exciter l’électron, puis un niveau plus bas : la raie émise s’affiche dans le spectre.';return 'Calcule E = h c / λ en J, puis convertis en eV.'},
bilan(S,M,E){const ref=h*c/(M.lam*1e-9)/eV;return{items:[[!!S.ans.t,'Transition retrouvée',HL[M.a-1][1].split(' ')[0]+' → '+HL[M.b-1][1].split(' ')[0]],[S.ans.E!=null&&Math.abs(S.ans.E-ref)<=.02*ref,'Énergie du photon calculée','E = '+fr(ref,2)+' eV']],html:'<p class="small">ΔE = h c / λ : plus l’écart entre niveaux est grand, plus λ est courte.</p>'}},
demo:[['c','n0'],['f',(S,M)=>{S.hi=M.a-1}],['c','n1'],['i','E',(S,M)=>(h*c/(M.lam*1e-9)/eV).toFixed(2).replace('.',',')],['a','check']]};

window.CHAP={num:5,level:'premiere',chip:'5',theme:'ondes',themeName:'Première spé · Ondes et signaux',title:'Modèle ondulatoire et particulaire de la lumière',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
