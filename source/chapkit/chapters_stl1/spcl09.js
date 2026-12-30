{
/* Première STL · SPCL · Chapitre 9 · Appareil photographique numérique */
const {t:T,ease,seg,arrow}=G;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',');
function appareil(p){let s='';s+=`<rect x="120" y="110" width="380" height="200" rx="18" style="fill:#3a3f47"/>`;s+=`<rect x="180" y="160" width="16" height="100" style="fill:#888"/><rect x="180" y="${210-20}" width="16" height="40" style="fill:#3a3f47"/>`+T(188,145,'diaphragme',{s:13,b:1,c:'#fff'});
  s+=`<ellipse cx="260" cy="210" rx="14" ry="62" style="fill:rgba(150,190,230,.8);stroke:#fff"/>`+T(260,135,'lentille',{s:13,b:1,c:'#fff'});s+=`<rect x="440" y="160" width="14" height="100" style="fill:#7bd389"/>`+T(447,145,'capteur',{s:13,b:1,c:'#fff'});
  if(p>.3){[-15,0,15].forEach(h=>{s+=`<line x1="40" y1="${210+h*3}" x2="188" y2="${210+h}" style="stroke:#f2c94c;stroke-width:2"/><line x1="188" y1="${210+h}" x2="260" y2="${210+h}" style="stroke:#f2c94c;stroke-width:2"/><line x1="260" y1="${210+h}" x2="447" y2="${210-h*.4}" style="stroke:#f2c94c;stroke-width:2"/>`})}
  if(p>.6)s+=T(310,350,'l’objectif forme une image réelle sur le capteur',{s:15,b:1,c:'var(--acc-ink)'});if(p>.8)s+=T(310,380,'mise au point : on déplace l’objectif par rapport au capteur',{s:14});return s}
function ouverture(p){let s='';const L=[1.4,2,2.8,4,5.6,8,11,16];L.forEach((n,i)=>{if(p<i*.09)return;const x=60+i*68,r=48/n*1.4;s+=`<circle cx="${x}" cy="180" r="30" style="fill:#3a3f47"/><circle cx="${x}" cy="180" r="${Math.min(28,r*1.2)}" style="fill:#fff6d8"/>`+T(x,240,'N = '+fr(n,n%1?1:0),{s:14,b:1})});
  if(p>.75)s+=T(300,310,'N = f′ ÷ D : chaque cran divise la lumière reçue par 2',{s:16,b:1,c:'var(--acc-ink)'});return s}
function pose(p){let s='';const R=[['N = 4','1/500 s'],['N = 5,6','1/250 s'],['N = 8','1/125 s'],['N = 11','1/60 s']];R.forEach(([n,t],i)=>{if(p<i*.15)return;const y=90+i*60;s+=`<rect x="120" y="${y-22}" width="360" height="44" rx="10" style="fill:var(--acc-soft)"/>`+T(220,y+6,n,{s:17,b:1})+T(380,y+6,t,{s:17,b:1})});
  if(p>.7)s+=T(300,360,'même exposition : l’énergie reçue H = E × t est identique',{s:15,b:1,c:'var(--acc-ink)'});return s}
function pdc(p){let s='';const N=p<.5?2:11;const bl=N<4?5:0;s+=`<defs><filter id="pdB"><feGaussianBlur stdDeviation="${bl}"/></filter></defs><rect x="60" y="60" width="480" height="260" rx="10" style="fill:#cfe8ff"/>`;
  s+=`<g filter="url(#pdB)"><path d="M60 250 Q200 180 330 240 T540 220 L540 320 L60 320 Z" style="fill:#7bbf6a"/><rect x="420" y="150" width="14" height="80" style="fill:#7a5230"/><circle cx="427" cy="140" r="38" style="fill:#3f8f3a"/></g>`;
  s+=`<circle cx="200" cy="200" r="30" style="fill:#f2c9a0"/><rect x="170" y="230" width="60" height="90" rx="20" style="fill:#d7261e"/>`;s+=T(300,40,'N = '+N+(N<4?' : grande ouverture, fond flou':' : petite ouverture, tout est net'),{s:16,b:1,c:'var(--acc-ink)'});
  if(p>.8)s+=T(300,370,'plus N est grand, plus la profondeur de champ est grande',{s:15,b:1});return s}
function champ(p){let s='';const f=p<.5?18:70;const a=2*Math.atan(18/f);s+=`<rect x="480" y="160" width="10" height="80" style="fill:#7bd389"/>`+T(485,260,'capteur 36 mm',{s:12,b:1});const xL=485-f*2.4;
  s+=`<ellipse cx="${xL}" cy="200" rx="8" ry="40" style="fill:rgba(150,190,230,.7);stroke:var(--ink)"/>`;const L=420;s+=`<path d="M${xL} 200 L${xL-L} ${200-L*Math.tan(a/2)} L${xL-L} ${200+L*Math.tan(a/2)} Z" style="fill:#f2c94c;opacity:.25"/>`;
  s+=T(300,330,'f′ = '+f+' mm : angle de champ ≈ '+Math.round(a*180/Math.PI)+'°',{s:17,b:1,c:'var(--acc-ink)'});if(p>.8)s+=T(300,370,'zoom optique : on change f′ ; zoom numérique : on recadre (perte de pixels)',{s:14,b:1});return s}
function ccd(p){let s='';const n=Math.round(4+12*ease(seg(p,0,.5)));const w=320/n;for(let i=0;i<n;i++)for(let j=0;j<Math.round(n*.66);j++){const c=['#d7261e','#2e9e4f','#2e9e4f','#3a6fd8'][(i%2)+2*(j%2)];s+=`<rect x="${140+i*w}" y="${60+j*w}" width="${w-1}" height="${w-1}" style="fill:${c};opacity:.75"/>`}
  s+=T(300,310,'chaque photosite mesure la lumière reçue (filtre rouge, vert ou bleu)',{s:14,b:1});if(p>.7)s+=T(300,345,'taille d’un pixel = largeur du capteur ÷ nombre de pixels sur la largeur',{s:14,b:1,c:'var(--acc-ink)'});return s}
function codage(p){let s='';const R=[['niveaux de gris','1 octet = 8 bits','256 nuances'],['couleur RVB','3 octets = 24 bits','256³ ≈ 16,7 millions de couleurs']];R.forEach(([a,b,c],i)=>{if(p<i*.25)return;const y=90+i*90;s+=`<rect x="50" y="${y-30}" width="500" height="64" rx="10" style="fill:var(--soft)"/>`+T(150,y+6,a,{s:15,b:1})+T(320,y+6,b,{s:15})+T(470,y+6,c,{s:13,b:1})});
  if(p>.55)s+=`<rect x="60" y="270" width="480" height="100" rx="12" style="fill:var(--acc-soft)"/>`+T(300,305,'taille = nombre de pixels × octets par pixel',{s:16,b:1})+T(300,345,'durée de transmission = (taille × 8) ÷ débit (bit/s)',{s:16,b:1,c:'var(--acc-ink)'});return s}
const SL=[
 {title:'Le modèle de l’appareil photo',dur:10,html:`<p>Un appareil photo se modélise par un <b>diaphragme</b> (qui règle la quantité de lumière), une <b>lentille convergente</b> (l’objectif) et un <b>capteur</b> sur lequel se forme l’image réelle.</p>`,frame:appareil},
 {title:'Le nombre d’ouverture',dur:11,html:`<p class="f">N = \\frac{f′}{D}</p><p>D est le diamètre du diaphragme. Les valeurs normalisées (1,4 ; 2 ; 2,8 ; 4 ; 5,6 ; 8 ; 11 ; 16) se suivent d’un facteur √2 : chaque cran divise l’éclairement du capteur par 2.</p>`,frame:ouverture},
 {title:'Temps de pose et exposition',dur:11,html:`<p>L’énergie lumineuse reçue par unité de surface est H = E × t, où E est l’<b>éclairement</b> (en lux) et t le <b>temps de pose</b>.</p><p>Fermer d’un cran et doubler le temps de pose donne la même exposition. Un temps court fige le mouvement.</p>`,frame:pose},
 {title:'La profondeur de champ',dur:10,html:`<p>La <b>profondeur de champ</b> est la zone de l’espace qui paraît nette sur la photo. Elle augmente quand on ferme le diaphragme (N grand) et quand la focale diminue.</p>`,frame:pdc},
 {title:'Angle de champ et zoom',dur:11,html:`<p>L’<b>angle de champ</b> diminue quand la focale augmente : un téléobjectif « rapproche » le sujet. Pour un capteur de largeur L : tan(α/2) = L / (2f′).</p><p>Le zoom optique change f′ ; le zoom numérique recadre l’image et perd des pixels.</p>`,frame:champ},
 {title:'Le capteur numérique',dur:11,html:`<p>Le capteur (CCD ou CMOS) est une matrice de <b>photosites</b> qui convertissent la lumière en charges électriques. Sa <b>résolution</b> est son nombre de pixels (en mégapixels).</p><p>Pour une même surface, plus de pixels signifie des pixels plus petits, donc moins sensibles.</p>`,frame:ccd},
 {title:'Coder, stocker, transmettre',dur:12,html:`<p>Une image numérique est un tableau de nombres. En RVB, chaque pixel est codé par trois octets (un par couleur, de 0 à 255).</p><p>La durée de transmission dépend du <b>débit binaire</b> (en bit/s) : Δt = (taille en bits) / débit.</p>`,frame:codage}];

const EXO={vars:()=>({f:PICK([35,50,85,100]),D:PICK([12.5,17.9,25,35.7]),Lp:PICK([4000,6000,6240]),Hp:0,Lc:PICK([23.5,36]),deb:PICK([10,20,50,100])}),stages:[
 {title:'Nombre d’ouverture',kind:'num',html:v=>`<p>Objectif de focale f′ = ${v.f} mm ; diamètre du diaphragme D = ${fr(v.D,1)} mm.</p>`,q:'Nombre d’ouverture N ?',u:'',a:v=>v.f/v.D,tol:.02,hints:['N = f′ / D, mêmes unités.'],frame:ouverture},
 {title:'Exposition équivalente',kind:'choice',html:'<p>Réglage correct : N = 5,6 et 1/250 s. On ferme le diaphragme à N = 8.</p>',q:'Quel temps de pose garde la même exposition ?',opts:['1/125 s','1/500 s','1/250 s'],a:0,hints:['Un cran de diaphragme en moins : il faut deux fois plus de temps.'],frame:pose},
 {title:'Taille d’un pixel',kind:'num',html:v=>`<p>Capteur de largeur ${fr(v.Lc,1)} mm, ${v.Lp} pixels sur la largeur.</p>`,q:'Largeur d’un pixel (en µm) ?',u:'µm',a:v=>v.Lc/v.Lp*1000,tol:.02,hints:['Largeur du capteur / nombre de pixels ; 1 mm = 1 000 µm.'],frame:ccd},
 {title:'Taille du fichier',kind:'num',html:v=>`<p>Image non compressée de ${v.Lp} × ${Math.round(v.Lp*2/3)} pixels, codée en RVB (3 octets par pixel).</p>`,q:'Taille en mégaoctets (1 Mo = 10⁶ octets) ?',u:'Mo',a:v=>v.Lp*Math.round(v.Lp*2/3)*3/1e6,tol:.02,hints:['Nombre de pixels × 3 octets.'],frame:codage},
 {title:'Durée de transmission',kind:'num',html:v=>`<p>Fichier de ${fr(v.Lp*Math.round(v.Lp*2/3)*3/1e6,1)} Mo envoyé avec un débit de ${v.deb} Mbit/s.</p>`,q:'Durée de transmission (en s) ?',u:'s',a:v=>v.Lp*Math.round(v.Lp*2/3)*3*8/(v.deb*1e6),tol:.03,hints:['Convertis en bits (× 8), puis divise par le débit.'],frame:codage},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Relier ouverture, temps de pose et exposition.</li><li>Prévoir la profondeur de champ et l’angle de champ.</li><li>Calculer la taille d’une image et sa durée de transmission.</li></ul></div><p>Dans <b>Manipuler</b>, règle l’appareil pour réussir trois photos.</p>`,frame:codage}]};

/* paillasse : régler l’exposition */
const NS=[2,2.8,4,5.6,8,11,16],TS=[1000,500,250,125,60,30,15],ISO=[100,200,400,800,1600];
const SC=[{n:'Portrait par temps couvert',ev:12,c:'fond flou : N ≤ 2,8',ok:S=>S.N<=2.8},{n:'Cycliste en plein soleil',ev:15,c:'figer le mouvement : t ≤ 1/500 s',ok:S=>S.t>=500},{n:'Paysage au soleil',ev:15,c:'tout net : N ≥ 11',ok:S=>S.N>=11},{n:'Match en salle',ev:9,c:'figer le mouvement : t ≤ 1/250 s',ok:S=>S.t>=250}];
const EVof=S=>Math.log2(S.N*S.N*S.t)-Math.log2(S.iso/100);
const DEF={title:'Régler l’appareil photo',kick:'Paillasse virtuelle : appareil photo',
mission(){return{sc:PICK(SC)}},
init(){return{N:5.6,t:125,iso:100,shot:false,ans:null}},
missionHTML:M=>`<p><b>Mission : ${M.sc.n}.</b> Contrainte : ${M.sc.c}. Règle l’ouverture N, le temps de pose t et la sensibilité ISO pour une photo bien exposée, avec le moins de bruit possible (ISO le plus bas qui convient), puis déclenche.</p>`,
objs(){return[]},
draw(S,M){const d=EVof(S)-M.sc.ev;const br=Math.max(-1,Math.min(1,-d/3));let s=`<defs><filter id="bgB"><feGaussianBlur stdDeviation="${S.N<=2.8?4:S.N<=5.6?1.5:0}"/></filter><filter id="mvB"><feGaussianBlur stdDeviation="${M.sc.n.includes('ycliste')||M.sc.n.includes('Match')?Math.min(12,120/S.t*8):0} 0"/></filter></defs>`;
  s+=`<rect x="60" y="40" width="480" height="300" rx="8" style="fill:${M.sc.ev<10?'#c9b38a':'#bfe0ff'}"/><g filter="url(#bgB)"><path d="M60 250 Q200 190 330 240 T540 220 L540 340 L60 340 Z" style="fill:#7bbf6a"/><rect x="440" y="160" width="14" height="80" style="fill:#7a5230"/><circle cx="447" cy="150" r="36" style="fill:#3f8f3a"/></g>`;
  s+=`<g filter="url(#mvB)">`+(M.sc.n.includes('Portrait')?`<circle cx="220" cy="190" r="34" style="fill:#f2c9a0"/><rect x="186" y="224" width="68" height="116" rx="22" style="fill:#d7261e"/>`:M.sc.n.includes('Paysage')?`<path d="M300 140 L360 240 L240 240 Z" style="fill:#9aa"/>`:`<circle cx="190" cy="290" r="28" style="fill:none;stroke:#222;stroke-width:5"/><circle cx="270" cy="290" r="28" style="fill:none;stroke:#222;stroke-width:5"/><path d="M190 290 L225 250 L270 290 M225 250 L215 215" style="fill:none;stroke:#222;stroke-width:5"/><circle cx="215" cy="200" r="13" style="fill:#f2c9a0"/>`)+`</g>`;
  s+=`<rect x="60" y="40" width="480" height="300" rx="8" style="fill:${br>0?'#fff':'#000'};opacity:${Math.abs(br)*.85}"/>`;const nz=Math.round((Math.log2(S.iso/100))*40);for(let i=0;i<nz;i++)s+=`<rect x="${60+(i*197)%480}" y="${40+(i*131)%300}" width="2" height="2" style="fill:#fff;opacity:.7"/>`;
  s+=T(300,370,'N = '+fr(S.N,S.N%1?1:0)+'   ·   t = 1/'+S.t+' s   ·   ISO '+S.iso,{s:16,b:1});s+=T(300,400,Math.abs(d)<=.6?'exposition correcte':d>0?'photo sous-exposée (trop sombre)':'photo surexposée (trop claire)',{s:14,b:1,c:Math.abs(d)<=.6?'var(--matiere)':'var(--mouvement)'});return s},
controls(){return[{label:'Ouverture N',items:NS.map(n=>({t:'N = '+fr(n,n%1?1:0),a:'N'+n}))},{label:'Temps de pose',items:TS.map(t=>({t:'1/'+t+' s',a:'t'+t}))},{label:'Sensibilité',items:ISO.map(i=>({t:'ISO '+i,a:'i'+i}))},{label:'Photo',items:[{t:'Déclencher',a:'shot'}]}]},
act(a,S,M,E){if(a[0]==='N'){S.N=+a.slice(1);return true}if(a[0]==='t'){S.t=+a.slice(1);return true}if(a[0]==='i'){S.iso=+a.slice(1);return true}
  if(a==='shot'){S.shot=true;const d=EVof(S)-M.sc.ev;if(Math.abs(d)>.6)return E.err(d>0?'Photo trop sombre : ouvre le diaphragme, allonge le temps de pose ou monte les ISO.':'Photo trop claire : ferme le diaphragme ou raccourcis le temps de pose.','expo');if(!M.sc.ok(S))return E.err('Exposition correcte, mais la contrainte n’est pas respectée : '+M.sc.c+'.','contr');
   let best=1e9;NS.forEach(n=>TS.forEach(t=>ISO.forEach(i=>{const q={N:n,t,iso:i};if(Math.abs(EVof(q)-M.sc.ev)<=.6&&M.sc.ok(q))best=Math.min(best,i)})));S.ans=S.iso<=best;return S.ans?E.ok('Photo réussie !'):E.err('Réussie, mais trop de bruit : un réglage existe avec ISO '+best+'.','iso')}},
hint(S,M){return 'Respecte d’abord la contrainte, puis ajuste les deux autres réglages : un cran de N, un cran de t ou un cran d’ISO change l’exposition d’un facteur 2.'},
bilan(S,M){return{items:[[!!S.ans,'Photo bien exposée, contrainte respectée, bruit minimal',M.sc.c]],html:'<p class="small">Règle du « 16 au soleil » : au soleil, avec N = 16, on prend t ≈ 1/ISO.</p>'}},
demo:[['f',(S,M,B)=>{let c=null;ISO.forEach(i=>{if(c)return;NS.forEach(n=>TS.forEach(t=>{const q={N:n,t,iso:i};if(!c&&Math.abs(EVof(q)-M.sc.ev)<=.6&&M.sc.ok(q))c=q}))});B.act('N'+c.N);B.act('t'+c.t);B.act('i'+c.iso);B.act('shot')}]]};

window.CHAP={num:9,level:'stl1',fam:'spcl',drill:'stl1-spcl9',chip:'9',theme:'ondes',themeName:'Première STL · Sciences physiques et chimiques en laboratoire',title:'L’appareil photographique numérique',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
{/* paillasse ajoutée : mise au point d’un appareil photo */
//@include tpkit.js
ADD('miseaupoint','Faire la mise au point',{title:'Faire la mise au point d’un appareil photo',kick:'Paillasse virtuelle : objectif et capteur',
mission(){return{f:PICK([35,50,85]),ord:SHUF([.5,1,3,10]).slice(0,3)}},init(){return{k:0,e:0,ans:[]}},
missionHTML:M=>`<p><b>Mission :</b> l’objectif (lentille convergente de focale f′ = ${M.f} mm) doit former une image nette sur le capteur. Pour chaque sujet, règle la distance objectif-capteur OA′, puis note sa valeur.</p><p class="small">1/OA′ − 1/OA = 1/f′ ; pour un sujet très éloigné, OA′ = f′.</p>`,
objs(){return[]},
draw(S,M){if(S.k>2)return T(300,200,'Les trois mises au point sont faites.',{s:18,b:1});const D=M.ord[S.k],OAp=1/(1/M.f-1/(-D*1000)),net=Math.abs(S.e-(OAp-M.f))<.25;let s=BOX(150,20,300,46,'Sujet à '+fr(D,1)+' m','tirage à régler');
 s+=`<rect x="140" y="120" width="160" height="120" rx="10" style="fill:#333"/><ellipse cx="${300+S.e*8}" cy="180" rx="14" ry="56" style="fill:#bde;stroke:#36a"/><rect x="${360+S.e*8+M.f*1.2}" y="130" width="8" height="100" style="fill:#c33"/>`;
 return s+T(300,290,'OA′ = '+fr(M.f+S.e,1)+' mm'+(net?' · image nette ✔':' · image floue'),{s:15,b:1,c:net?'#2e8b57':'#c33'})},
controls(){return[{label:'Tirage',items:[{t:'+ 1 mm',a:'p'},{t:'+ 0,1 mm',a:'pp'},{t:'− 0,1 mm',a:'mm'},{t:'Remettre à f′',a:'z'}]},{label:'Valider',items:[{t:'Prendre la photo',a:'ok'}]}]},
act(a,S,M,E){if(S.k>2)return E.say('Terminé.');const d={p:1,pp:.1,mm:-.1}[a];if(d){S.e=Math.max(0,Math.round((S.e+d)*10)/10);return true}if(a==='z'){S.e=0;return true}
 const D=M.ord[S.k],OAp=1/(1/M.f-1/(-D*1000));if(Math.abs(S.e-(OAp-M.f))>=.25)return E.err('La photo est floue. OA′ = 1 ÷ (1/f′ + 1/OA), avec OA négatif.','flou');S.ans.push(OAp);S.k++;S.e=0;return E.ok('Net ! OA′ = '+fr(OAp,1)+' mm : plus le sujet est proche, plus il faut éloigner l’objectif du capteur.')},
hint(S,M){return 'Calcule OA′ puis règle le tirage OA′ − f′.'},
bilan(S,M,E){return{items:[[S.k>2,'Trois photos nettes'],[!E.has('flou'),'Réglages justes du premier coup']]}},
demo:[0,1,2].map(i=>['f',(S,M,B)=>{const D=M.ord[i],OAp=1/(1/M.f-1/(-D*1000));S.e=Math.round((OAp-M.f)*10)/10;B.act('ok')}])});
}
