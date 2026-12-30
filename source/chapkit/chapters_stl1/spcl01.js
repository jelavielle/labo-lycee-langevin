{
/* Première STL · SPCL · Chapitre 1 · Sécurité au laboratoire et chimie verte */
const {t:T,ease,seg,arrow}=G;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',');
/* pictogrammes CLP simplifiés */
const PIC={GHS01:'explosif',GHS02:'inflammable',GHS03:'comburant',GHS04:'gaz sous pression',GHS05:'corrosif',GHS06:'toxique',GHS07:'nocif, irritant',GHS08:'dangereux pour la santé',GHS09:'dangereux pour l’environnement'};
function sym(c,x,y,k){const S=v=>v*k;switch(c){
 case 'GHS01':return `<circle cx="${x}" cy="${y+S(4)}" r="${S(10)}" style="fill:#111"/>`+[0,45,90,135,180,225,270,315].map(a=>{const r=a*Math.PI/180;return `<line x1="${x+S(13)*Math.cos(r)}" y1="${y+S(4)+S(13)*Math.sin(r)}" x2="${x+S(22)*Math.cos(r)}" y2="${y+S(4)+S(22)*Math.sin(r)}" style="stroke:#111;stroke-width:${S(3)}"/>`}).join('');
 case 'GHS02':return `<path d="M${x} ${y-S(20)} C${x+S(16)} ${y-S(4)} ${x+S(14)} ${y+S(14)} ${x} ${y+S(18)} C${x-S(14)} ${y+S(14)} ${x-S(16)} ${y-S(2)} ${x-S(4)} ${y-S(8)} C${x-S(4)} ${y} ${x+S(2)} ${y+S(2)} ${x} ${y-S(20)} Z" style="fill:#111"/><rect x="${x-S(18)}" y="${y+S(20)}" width="${S(36)}" height="${S(4)}" style="fill:#111"/>`;
 case 'GHS03':return `<circle cx="${x}" cy="${y+S(12)}" r="${S(10)}" style="fill:none;stroke:#111;stroke-width:${S(4)}"/><path d="M${x} ${y-S(22)} C${x+S(12)} ${y-S(10)} ${x+S(10)} ${y+S(4)} ${x} ${y+S(6)} C${x-S(10)} ${y+S(4)} ${x-S(12)} ${y-S(10)} ${x} ${y-S(22)} Z" style="fill:#111"/>`;
 case 'GHS04':return `<rect x="${x-S(22)}" y="${y-S(6)}" width="${S(40)}" height="${S(16)}" rx="${S(8)}" style="fill:#111"/><rect x="${x+S(16)}" y="${y-S(2)}" width="${S(8)}" height="${S(8)}" style="fill:#111"/>`;
 case 'GHS05':return `<rect x="${x-S(22)}" y="${y-S(18)}" width="${S(10)}" height="${S(16)}" style="fill:#111" transform="rotate(-25 ${x-S(17)} ${y-S(10)})"/><rect x="${x+S(8)}" y="${y-S(18)}" width="${S(10)}" height="${S(16)}" style="fill:#111" transform="rotate(25 ${x+S(13)} ${y-S(10)})"/><circle cx="${x-S(13)}" cy="${y+S(4)}" r="${S(3)}" style="fill:#111"/><circle cx="${x+S(13)}" cy="${y+S(4)}" r="${S(3)}" style="fill:#111"/><path d="M${x-S(24)} ${y+S(22)} L${x-S(4)} ${y+S(14)} L${x-S(4)} ${y+S(22)} Z M${x+S(2)} ${y+S(22)} L${x+S(26)} ${y+S(12)} L${x+S(26)} ${y+S(22)} Z" style="fill:#111"/>`;
 case 'GHS06':return `<ellipse cx="${x}" cy="${y-S(6)}" rx="${S(13)}" ry="${S(12)}" style="fill:#111"/><rect x="${x-S(7)}" y="${y+S(2)}" width="${S(14)}" height="${S(8)}" style="fill:#111"/><circle cx="${x-S(5)}" cy="${y-S(7)}" r="${S(3.5)}" style="fill:#fff"/><circle cx="${x+S(5)}" cy="${y-S(7)}" r="${S(3.5)}" style="fill:#fff"/><line x1="${x-S(20)}" y1="${y+S(12)}" x2="${x+S(20)}" y2="${y+S(24)}" style="stroke:#111;stroke-width:${S(5)}"/><line x1="${x+S(20)}" y1="${y+S(12)}" x2="${x-S(20)}" y2="${y+S(24)}" style="stroke:#111;stroke-width:${S(5)}"/>`;
 case 'GHS07':return `<rect x="${x-S(4)}" y="${y-S(22)}" width="${S(8)}" height="${S(30)}" rx="${S(3)}" style="fill:#111"/><circle cx="${x}" cy="${y+S(17)}" r="${S(5)}" style="fill:#111"/>`;
 case 'GHS08':return `<circle cx="${x}" cy="${y-S(16)}" r="${S(7)}" style="fill:#111"/><path d="M${x-S(14)} ${y+S(24)} L${x-S(12)} ${y-S(6)} L${x+S(12)} ${y-S(6)} L${x+S(14)} ${y+S(24)} Z" style="fill:#111"/><path d="M${x} ${y-S(2)} L${x+S(4)} ${y+S(6)} L${x+S(10)} ${y+S(6)} L${x+S(5)} ${y+S(11)} L${x+S(7)} ${y+S(19)} L${x} ${y+S(14)} L${x-S(7)} ${y+S(19)} L${x-S(5)} ${y+S(11)} L${x-S(10)} ${y+S(6)} L${x-S(4)} ${y+S(6)} Z" style="fill:#fff"/>`;
 case 'GHS09':return `<path d="M${x-S(18)} ${y+S(8)} L${x-S(10)} ${y-S(22)} L${x-S(2)} ${y+S(8)} Z" style="fill:#111"/><rect x="${x-S(12)}" y="${y+S(8)}" width="${S(4)}" height="${S(8)}" style="fill:#111"/><path d="M${x+S(2)} ${y+S(16)} Q${x+S(12)} ${y+S(6)} ${x+S(22)} ${y+S(16)} Q${x+S(12)} ${y+S(24)} ${x+S(2)} ${y+S(16)} Z" style="fill:#111"/><line x1="${x-S(24)}" y1="${y+S(24)}" x2="${x+S(26)}" y2="${y+S(24)}" style="stroke:#111;stroke-width:${S(2)}"/>`}return ''}
function picto(x,y,c,r=40){return `<path d="M${x} ${y-r} L${x+r} ${y} L${x} ${y+r} L${x-r} ${y} Z" style="fill:#fff;stroke:#d7261e;stroke-width:${r/8}"/>`+sym(c,x,y,r/40*.85)}
function vpictos(p){let s='';Object.keys(PIC).forEach((c,i)=>{if(p<i*.08)return;const x=110+(i%3)*190,y=60+Math.floor(i/3)*130;s+=picto(x,y,c,36)+T(x,y+56,PIC[c],{s:13,b:1})});return s}
/* étiquette */
function etiquette(p){let s=`<rect x="60" y="40" width="480" height="330" rx="10" style="fill:#fff;stroke:var(--ink);stroke-width:2"/>`;s+=T(300,80,'CYCLOHEXANE',{s:22,b:1,c:'#111'})+T(300,105,'C₆H₁₂ · n° CAS 110-82-7',{s:13,c:'#555'});
  ['GHS02','GHS07','GHS08','GHS09'].forEach((c,i)=>{s+=picto(150+i*100,170,c,34)});if(p>.25)s+=T(300,245,'DANGER',{s:20,b:1,c:'#d7261e'});
  if(p>.4)s+=T(80,280,'H225 : liquide et vapeurs très inflammables.',{s:13,a:'start',c:'#111'})+T(80,302,'H304 : peut être mortel en cas d’ingestion et de pénétration dans les voies respiratoires.',{s:12,a:'start',c:'#111'});
  if(p>.6)s+=T(80,330,'P210 : tenir à l’écart de la chaleur, des flammes.',{s:13,a:'start',c:'#111'})+T(80,352,'P273 : éviter le rejet dans l’environnement.',{s:13,a:'start',c:'#111'});
  if(p>.85)s+=T(300,400,'H : nature du danger · P : conseils de prudence',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* FDS */
function fds(p){let s='';const R=[[2,'Identification des dangers'],[4,'Premiers secours'],[7,'Manipulation et stockage'],[8,'Protection individuelle (EPI)'],[9,'Propriétés physico-chimiques'],[11,'Informations toxicologiques'],[13,'Élimination des déchets']];
  s+=T(300,45,'Fiche de données de sécurité : 16 rubriques',{s:17,b:1});R.forEach(([n,l],i)=>{if(p<i*.1)return;const y=85+i*44;s+=`<rect x="90" y="${y-20}" width="420" height="36" rx="8" style="fill:${n===8||n===13?'var(--acc-soft)':'var(--soft)'}"/>`+T(120,y+4,String(n),{s:16,b:1,c:'var(--acc-ink)'})+T(150,y+4,l,{s:15,a:'start'})});return s}
/* EPI */
function epi(p){let s='';const L=[['blouse en coton fermée','toujours'],['lunettes de protection','toujours'],['gants adaptés','produit corrosif, toxique, irritant'],['hotte aspirante','vapeurs toxiques ou inflammables']];
  L.forEach(([a,b],i)=>{if(p<i*.18)return;const y=80+i*80;s+=`<circle cx="110" cy="${y}" r="26" style="fill:var(--acc)"/>`+T(110,y+7,['B','L','G','H'][i],{s:20,b:1,c:'#fff'})+T(160,y-2,a,{s:17,b:1,a:'start'})+T(160,y+22,b,{s:14,a:'start',c:'var(--mut)'})});
  if(p>.8)s+=T(300,400,'cheveux attachés, pas de lentilles, ne jamais pipeter à la bouche',{s:14,b:1,c:'var(--acc-ink)'});return s}
/* déchets */
const BINS=['acides et bases (neutralisés)','solvants non halogénés','solvants halogénés','ions métalliques','évier (eau, solutions sans danger)'];
function dechets(p){let s='';BINS.forEach((b,i)=>{if(p<i*.12)return;const x=70+i*115;s+=`<rect x="${x-45}" y="140" width="90" height="140" rx="10" style="fill:${['#e8c06a','#9fc7e8','#b6a6e0','#9fd39b','#ddd'][i]};stroke:var(--ink)"/><rect x="${x-20}" y="125" width="40" height="18" rx="4" style="fill:#555"/>`;
  b.split(' ').reduce((a,w)=>{const l=a[a.length-1];if((l+' '+w).length>12)a.push(w);else a[a.length-1]=(l?l+' ':'')+w;return a},['']).forEach((l,j)=>{s+=T(x,190+j*18,l,{s:12,b:1,c:'#222'})})});
  if(p>.7)s+=T(300,340,'la rubrique 13 de la FDS indique le mode d’élimination',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* économie d’atomes */
function atomes(p){let s='';const R=[['voie classique',42],['voie « verte »',87]];R.forEach(([n,v],i)=>{const y=150+i*110;const k=ease(seg(p,i*.25,i*.25+.5));s+=T(150,y+8,n,{s:16,b:1,a:'end'})+`<rect x="170" y="${y-22}" width="${360*v/100*k}" height="44" rx="8" style="fill:${i?'var(--matiere)':'var(--mut)'}"/>`+T(180+360*v/100*k,y+8,k>.95?v+' %':'',{s:16,b:1,a:'start'})});
  s+=T(300,70,'EA = M(produit recherché) ÷ somme des M(réactifs)',{s:17,b:1});if(p>.8)s+=T(300,380,'moins de déchets, solvants sûrs, catalyse, énergie économisée',{s:15,b:1,c:'var(--acc-ink)'});return s}

const SL=[
 {title:'Les pictogrammes de danger',dur:12,html:`<p>Le règlement européen <b>CLP</b> impose neuf pictogrammes : un losange à bord rouge sur fond blanc. Ils doivent être connus pour lire une étiquette.</p>`,frame:vpictos},
 {title:'Lire une étiquette',dur:12,html:`<p>Une étiquette donne le nom du produit, ses pictogrammes, une mention d’avertissement (<b>Danger</b> ou <b>Attention</b>), les mentions de danger <b>H</b> et les conseils de prudence <b>P</b>.</p>`,frame:etiquette},
 {title:'La fiche de données de sécurité',dur:10,html:`<p>La <b>FDS</b> fournie par le fabricant comporte 16 rubriques. On y lit la toxicité (rubrique 11), les protections à porter (rubrique 8), le stockage (rubrique 7) et l’élimination (rubrique 13).</p>`,frame:fds},
 {title:'Se protéger',dur:10,html:`<p>Les <b>équipements de protection individuelle</b> (EPI) sont choisis d’après l’étiquette et la FDS. La <b>hotte</b> est une protection collective.</p>`,frame:epi},
 {title:'Stocker et éliminer',dur:10,html:`<p>On ne stocke pas ensemble des produits incompatibles (acides et bases, oxydants et inflammables). Les déchets sont triés : on ne jette à l’évier que l’eau et les solutions sans danger.</p>`,frame:dechets},
 {title:'La chimie verte',dur:12,html:`<p>La <b>chimie verte</b> réduit l’impact environnemental, économique et social des procédés : moins de déchets, solvants moins dangereux, catalyseurs, matières premières renouvelables, économies d’énergie.</p><p>L’<b>économie d’atomes</b> mesure la part des atomes des réactifs qui se retrouvent dans le produit recherché.</p>`,frame:atomes}];

const EXO={vars:()=>({k:Math.floor(Math.random()*3),r:PICK([[46,60,88,'éthanoate d’éthyle'],[32,60,74,'éthanoate de méthyle'],[60,60,102,'éthanoate de propyle']])}),stages:[
 {title:'Un pictogramme',kind:'choice',html:'<p>Le cyclohexane porte le pictogramme ci-contre (flamme).</p>',q:'Que signifie-t-il ?',opts:['inflammable','comburant','toxique','corrosif'],a:0,hints:['La flamme seule : inflammable ; la flamme sur un cercle : comburant.'],frame:p=>picto(300,200,'GHS02',110)+T(300,370,'?',{s:20,b:1})},
 {title:'Mention H ou P ?',kind:'choice',html:'<p>« Tenir à l’écart de la chaleur, des étincelles et des flammes nues. »</p>',q:'Cette phrase est…',opts:['une mention de danger H','un conseil de prudence P'],a:1,hints:['H décrit le danger ; P dit quoi faire.'],frame:etiquette},
 {title:'Lire une FDS',kind:'choice',html:'<p>Tu cherches quels gants porter pour manipuler le dichlorométhane.</p>',q:'Quelle rubrique de la FDS consultes-tu ?',opts:['rubrique 8','rubrique 11','rubrique 13','rubrique 2'],a:0,hints:['Rubrique 8 : contrôles de l’exposition et protection individuelle.'],frame:fds},
 {title:'Éliminer un déchet',kind:'choice',html:v=>`<p>Déchet : ${['une solution de sulfate de cuivre(II)','du dichlorométhane usagé','une solution d’acide chlorhydrique diluée'][v.k]}.</p>`,q:'Dans quel bidon le verses-tu ?',opts:BINS,a:v=>[3,2,0][v.k],hints:['Ions métalliques, solvants halogénés (qui contiennent Cl, Br…), acides et bases.'],frame:dechets},
 {title:'Économie d’atomes',kind:'num',html:v=>`<p>Estérification : acide éthanoïque (M = 60 g/mol) + alcool (M = ${v.r[0]} g/mol) → ${v.r[3]} (M = ${v.r[2]} g/mol) + eau.</p>`,q:'Économie d’atomes (en %) ?',u:'%',a:v=>v.r[2]/(v.r[0]+v.r[1])*100,tol:.01,hints:['EA = M(produit recherché) / somme des M(réactifs) × 100.'],frame:atomes},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Lire une étiquette CLP et une FDS.</li><li>Choisir ses protections et éliminer un déchet.</li><li>Calculer une économie d’atomes.</li></ul></div><p>Dans <b>Manipuler</b>, prépare ta paillasse pour trois produits.</p>`,frame:vpictos}]};

/* paillasse : préparer sa paillasse */
const PROD=[{n:'acide chlorhydrique concentré (37 %)',p:['GHS05','GHS07'],g:1,h:1,b:0},{n:'solution d’hydroxyde de sodium à 1 mol/L',p:['GHS05'],g:1,h:0,b:0},{n:'cyclohexane',p:['GHS02','GHS07','GHS08','GHS09'],g:1,h:1,b:1},{n:'dichlorométhane',p:['GHS08'],g:1,h:1,b:2},{n:'éthanol à 95 %',p:['GHS02','GHS07'],g:2,h:0,b:1},{n:'solution de sulfate de cuivre(II)',p:['GHS07','GHS09'],g:1,h:0,b:3},{n:'permanganate de potassium solide',p:['GHS03','GHS07','GHS09'],g:1,h:0,b:3}];
const DEF={title:'Préparer sa paillasse en sécurité',kick:'Paillasse virtuelle : sécurité',
mission(){const a=[...PROD].sort(()=>Math.random()-.5).slice(0,3);return{L:a}},
init(){return{i:0,e:{B:0,L:0,G:0,H:0},bin:-1,res:[]}},
missionHTML:M=>`<p><b>Mission :</b> pour chacun des trois produits, lis l’étiquette, choisis tes protections (blouse, lunettes, gants, hotte si nécessaire) et le bidon de récupération, puis valide.</p>`,
objs(){return[]},
draw(S,M,E){if(S.i>=3)return T(300,200,'Les trois produits sont traités.',{s:18,b:1});const P=M.L[S.i];let s=`<rect x="40" y="30" width="300" height="230" rx="10" style="fill:#fff;stroke:var(--ink);stroke-width:2"/>`+T(190,62,'Produit '+(S.i+1)+' / 3',{s:13,c:'#555'});
  const w=P.n.length>26?14:17;s+=T(190,90,P.n,{s:w,b:1,c:'#111'});P.p.forEach((c,i)=>{s+=picto(85+i*70,160,c,28)});s+=T(190,235,P.p.some(c=>['GHS05','GHS06','GHS08','GHS02'].includes(c))?'DANGER':'ATTENTION',{s:16,b:1,c:'#d7261e'});
  [['B','blouse'],['L','lunettes'],['G','gants'],['H','hotte']].forEach(([k,n],i)=>{const x=400+(i%2)*100,y=70+Math.floor(i/2)*90;s+=`<circle cx="${x}" cy="${y}" r="30" style="fill:${S.e[k]?'var(--acc)':'var(--soft)'};stroke:var(--ink)"/>`+T(x,y+7,k,{s:20,b:1,c:S.e[k]?'#fff':'var(--mut)'})+T(x,y+50,n,{s:13})});
  BINS.forEach((b,i)=>{const x=70+i*115;s+=`<rect x="${x-45}" y="300" width="90" height="90" rx="10" style="fill:${['#e8c06a','#9fc7e8','#b6a6e0','#9fd39b','#ddd'][i]};stroke:${S.bin===i?'var(--ink)':'none'};stroke-width:4"/>`+T(x,340,['acides/bases','non halogénés','halogénés','ions métal.','évier'][i],{s:12,b:1,c:'#222'})});return s},
controls(S){return[{label:'Protections',items:[{t:'Blouse',a:'eB'},{t:'Lunettes',a:'eL'},{t:'Gants',a:'eG'},{t:'Hotte',a:'eH'}]},{label:'Bidon de récupération',items:BINS.map((b,i)=>({t:b,a:'b'+i}))},{label:'Valider',items:[{t:'Valider pour ce produit',a:'ok'}]}]},
act(a,S,M,E){if(S.i>=3)return E.say('Mission terminée : regarde le bilan.');if(a[0]==='e'){S.e[a[1]]^=1;return true}if(a[0]==='b'){S.bin=+a.slice(1);return true}
  if(a==='ok'){const P=M.L[S.i];const pb=[];if(!S.e.B||!S.e.L)pb.push('la blouse et les lunettes sont obligatoires');if(P.g===1&&!S.e.G)pb.push('ce produit impose des gants');if(P.h&&!S.e.H)pb.push('ses vapeurs imposent la hotte');if(!P.h&&S.e.H&&P.b!==1)pb.push('la hotte n’est pas nécessaire ici (mais ce n’est pas dangereux)');
   const okb=S.bin===P.b;if(!okb)pb.push(S.bin<0?'choisis un bidon':'ce n’est pas le bon bidon');const grave=pb.filter(x=>!x.startsWith('la hotte n’est'));
   if(grave.length)return E.err('Pour '+P.n+' : '+grave.join(' ; ')+'.','p'+S.i);S.res.push(true);S.i++;S.e={B:0,L:0,G:0,H:0};S.bin=-1;return E.ok('Bien : '+P.n+' manipulé en sécurité.'+(pb.length?' Remarque : '+pb[0]+'.':''))}},
hint(S,M){if(S.i>=3)return 'Mission terminée.';const P=M.L[S.i];return P.p.includes('GHS08')||P.p.includes('GHS02')?'Pense aux vapeurs : solvant volatil, inflammable ou dangereux pour la santé.':'Corrosif ou irritant : protège tes mains et tes yeux.'},
bilan(S,M){return{items:M.L.map((P,i)=>[!!S.res[i],P.n,['acides et bases','solvants non halogénés','solvants halogénés','ions métalliques'][P.b]+(P.h?' · hotte':'')]),html:'<p class="small">Toujours lire l’étiquette avant d’ouvrir un flacon.</p>'}},
demo:[0,1,2].flatMap(i=>[['f',(S,M,B)=>{const P=M.L[S.i];B.act('eB');B.act('eL');if(P.g)B.act('eG');if(P.h)B.act('eH');B.act('b'+P.b);B.act('ok')}]])};

window.CHAP={num:1,level:'stl1',fam:'spcl',drill:'stl1-spcl1',chip:'1',theme:'matiere',themeName:'Première STL · Sciences physiques et chimiques en laboratoire',title:'Sécurité au laboratoire et chimie verte',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
{/* paillasse ajoutée : pictogrammes et stockage */
//@include tpkit.js
const PIC=[['inflammable','🔥'],['corrosif','🧪'],['toxique','☠'],['comburant','⭕'],['dangereux pour l’environnement','🐟'],['danger pour la santé','⚠']];
const PR=[['éthanol',[0]],['acide chlorhydrique concentré',[1]],['soude concentrée',[1]],['eau oxygénée à 30 %',[3,1]],['dichlorométhane',[5]],['sulfate de cuivre',[5,4]],['acétone',[0]],['méthanol',[0,2,5]]];
ADD('pictos','Pictogrammes et stockage',{title:'Lire les pictogrammes et ranger les produits',kick:'Paillasse virtuelle : armoire de stockage',
mission(){return{ord:SHUF(PR.map((p,i)=>i)).slice(0,4)}},init(){return{k:0,sel:[],armoire:false}},
missionHTML:()=>`<p><b>Mission :</b> pour chaque flacon, sélectionne tous les pictogrammes de danger qui figurent sur son étiquette (consulte la fiche de données de sécurité), puis valide. Termine par la règle de stockage.</p>`,
objs(){return[]},
draw(S,M){if(S.k>3)return T(300,200,'Les quatre flacons sont étiquetés.',{s:18,b:1});const p=PR[M.ord[S.k]];let s=`<rect x="220" y="60" width="160" height="230" rx="16" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/>`+T(300,110,p[0],{s:14,b:1});
 S.sel.forEach((i,j)=>{s+=`<rect x="${235+(j%3)*45}" y="${150+Math.floor(j/3)*50}" width="38" height="38" transform="rotate(45 ${254+(j%3)*45} ${169+Math.floor(j/3)*50})" style="fill:#fff;stroke:#c33;stroke-width:3"/>`+T(254+(j%3)*45,176+Math.floor(j/3)*50,PIC[i][1],{s:16})});return s},
controls(S){return[{label:'Pictogrammes',items:PIC.map((p,i)=>({t:(S.sel.includes(i)?'✓ ':'')+p[1]+' '+p[0],a:'p'+i}))},{label:'Étiquette',items:[{t:'Valider l’étiquette',a:'ok'}]},{label:'Stockage',items:[{t:'Séparer acides et bases, inflammables en armoire ventilée',a:'s1'},{t:'Ranger par ordre alphabétique',a:'s2'}]}]},
act(a,S,M,E){if(a[0]==='p'){const i=+a.slice(1);S.sel=S.sel.includes(i)?S.sel.filter(x=>x!==i):[...S.sel,i];return true}
 if(a==='ok'){if(S.k>3)return E.say('Terminé.');const p=PR[M.ord[S.k]];const good=p[1].every(i=>S.sel.includes(i))&&S.sel.every(i=>p[1].includes(i));if(!good)return E.err('Relis la fiche de sécurité de « '+p[0]+' » : il manque ou il y a un pictogramme de trop.','pic');S.k++;S.sel=[];return E.ok(S.k>3?'C’est bon. Il reste à choisir la règle de stockage.':'Étiquette correcte. Flacon suivant.')}
 if(a==='s1'||a==='s2'){if(S.k<4)return E.say('Termine d’abord les étiquettes.');S.armoire=a==='s1';return a==='s1'?E.ok('On sépare les produits incompatibles : jamais acides et bases ensemble, ni comburants et inflammables.'):E.err('L’ordre alphabétique peut placer côte à côte des produits incompatibles.','st')}},
hint(){return 'Un produit peut porter plusieurs pictogrammes.'},
bilan(S,M,E){return{items:[[S.k>3,'Quatre étiquettes complètes'],[!E.has('pic'),'Pictogrammes justes du premier coup'],[S.armoire,'Règle de stockage']]}},
demo:[0,1,2,3].map(i=>['f',(S,M,B)=>{S.sel=PR[M.ord[i]][1].slice();B.act('ok')}]).concat([['a','s1']])});
}
