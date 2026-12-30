{
/* Première spécialité · Chapitre 14 · Synthèses de molécules organiques */
const {t:T,arrow,bubble,ease,seg,lerp}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const box=(x,y,w,h,t,on,c='var(--acc)')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" style="fill:${on?'var(--acc-soft)':'none'};stroke:${on?c:'var(--line)'};stroke-width:2"/>`+T(x+w/2,y+h/2+5,t,{s:15,b:1});
/* 1. les quatre étapes */
function etapes(p){const E=[['transformation','réactifs → produit brut'],['isolement','filtration, extraction'],['purification','recristallisation, distillation'],['analyse','CCM, T_fus, IR']];let s='';const cur=Math.min(3,Math.floor(p*4.4));
  E.forEach(([t,d],i)=>{if(p<i*.18)return;const y=50+i*85;s+=box(80,y,240,56,t,i===cur)+T(340,y+33,d,{s:14,a:'start',c:i===cur?'var(--ink)':'var(--mut)'});if(i<3&&p>(i+1)*.18)s+=arrow(200,y+56,200,y+85,'var(--ink)')});return s}
/* 2. chauffage à reflux */
function reflux(p,{waterUp=true,stopper=false}={}){let s='';const t=p*6;
  s+=`<rect x="200" y="320" width="200" height="60" rx="10" style="fill:#c94b3c;opacity:.85"/>`+T(300,356,'chauffe-ballon',{s:13,b:1,c:'#fff'});
  s+=`<circle cx="300" cy="290" r="48" style="fill:#f3e6a0;stroke:var(--ink);stroke-width:2.5"/><rect x="288" y="200" width="24" height="50" style="fill:#fff;stroke:var(--ink);stroke-width:2.5"/>`;
  for(let i=0;i<6;i++){const y=320-((t*40+i*17)%60);s+=`<circle cx="${276+i*9}" cy="${y}" r="3" style="fill:#fff;stroke:#bbb"/>`}
  s+=`<rect x="280" y="60" width="40" height="145" rx="6" style="fill:#e9f3fb;stroke:var(--ink);stroke-width:2.5"/><rect x="292" y="60" width="16" height="145" style="fill:#fff;stroke:var(--ink)"/>`;
  s+=`<line x1="320" x2="370" y1="${waterUp?185:80}" y2="${waterUp?185:80}" style="stroke:var(--ink);stroke-width:5"/><line x1="320" x2="370" y1="${waterUp?80:185}" y2="${waterUp?80:185}" style="stroke:var(--ink);stroke-width:5"/>`;
  s+=arrow(410,waterUp?185:80,370,waterUp?185:80,'var(--acc)')+T(420,waterUp?190:85,'eau froide entre',{s:12,a:'start',c:'var(--acc-ink)'})+arrow(370,waterUp?80:185,410,waterUp?80:185,'#d07a3a')+T(420,waterUp?85:190,'eau sort',{s:12,a:'start'});
  const vy=lerp(230,120,(t%1));s+=`<circle cx="300" cy="${vy}" r="4" style="fill:#bbb"/>`;const dy=lerp(110,240,((t+.5)%1));s+=`<circle cx="300" cy="${dy}" r="3.5" style="fill:var(--acc)"/>`;
  if(stopper)s+=`<rect x="288" y="48" width="24" height="16" rx="3" style="fill:#555"/>`;
  if(p>.4)s+=T(150,120,'vapeurs condensées',{s:13,b:1,a:'end'})+T(150,140,'→ retombent dans le ballon',{s:13,a:'end'});if(p>.6)s+=T(150,280,'pierre ponce',{s:13,a:'end'})+`<line x1="155" x2="270" y1="276" y2="300" style="stroke:var(--mut)"/>`;
  if(p>.8)s+=T(300,25,'accélère la réaction sans perte de matière',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 3. isolement : Büchner */
function buchner(p){let s=`<path d="M210 120 L390 120 L360 200 L240 200Z" style="fill:#f2f2f2;stroke:var(--ink);stroke-width:2.5"/><line x1="230" x2="370" y1="160" y2="160" style="stroke:var(--ink);stroke-dasharray:3 3"/><rect x="290" y="200" width="20" height="60" style="fill:#f2f2f2;stroke:var(--ink);stroke-width:2"/>`;
  s+=`<path d="M220 250 L380 250 L410 380 L190 380Z" style="fill:none;stroke:var(--ink);stroke-width:2.5"/><line x1="380" x2="470" y1="280" y2="280" style="stroke:var(--ink);stroke-width:5"/>`+T(490,285,'vers la trompe à eau',{s:12,a:'start'});
  const k=ease(seg(p,.1,.7));s+=`<rect x="235" y="${160-26*k}" width="130" height="${26*k}" style="fill:#f0e5c2;opacity:.9"/>`+`<rect x="215" y="${380-60*k}" width="170" height="${60*k}" style="fill:#9cc7ec;opacity:.6"/>`;
  for(let i=0;i<5;i++){const y=lerp(205,330,(p*3+i*.2)%1);s+=`<circle cx="300" cy="${y}" r="3" style="fill:var(--acc)"/>`}
  if(p>.6)s+=T(300,95,'solide retenu sur le filtre',{s:14,b:1})+T(300,410,'filtrat',{s:13,c:'var(--mut)'});return s}
/* 4. distillation : températures */
function distil(p){let s='';const P=[[0,20],[.3,77],[.55,78],[.62,100],[.9,100]];const pts=[];for(let i=0;i<=100;i++){const t=i/100*p;let y=20;for(let j=0;j<P.length-1;j++)if(t>=P[j][0]&&t<=P[j+1][0])y=lerp(P[j][1],P[j+1][1],(t-P[j][0])/(P[j+1][0]-P[j][0]));if(t>.9)y=100;pts.push([t*10,y])}
  const Pl=G.plot(70,40,470,280,[0,10],[0,120],[{pts,c:'var(--energie)',w:3}],'durée (min)','θ en tête de colonne (°C)',{tx:[0,2,4,6,8,10],ty:[0,20,40,60,80,100,120]});s+=Pl.svg;
  if(p>.45)s+=T(Pl.X(4.2),Pl.Y(77)-10,'palier : éthanol (78 °C)',{s:13,b:1});if(p>.85)s+=T(Pl.X(8),Pl.Y(100)-10,'palier : eau (100 °C)',{s:13,b:1});
  if(p>.9)s+=bubble(110,350,380,'le liquide le plus volatil est recueilli en premier');return s}
/* 5. CCM */
function ccm(p,spots=[[0,[.62]],[1,[.62,.25]],[2,[.25]]],names=['P','B','A'],reveal=1){const X=170,Y=60,W=260,H=300;let s='';const front=lerp(.02,.85,ease(seg(p,.1,.8)));
  s+=`<rect x="${X-20}" y="${Y-20}" width="${W+40}" height="${H+40}" rx="10" style="fill:none;stroke:var(--ink);stroke-width:2"/><rect x="${X-20}" y="${Y+H-15}" width="${W+40}" height="35" style="fill:#d6e9f7;opacity:.7"/>`;
  s+=`<rect x="${X}" y="${Y}" width="${W}" height="${H}" style="fill:#fbfbf7;stroke:var(--ink)"/><line x1="${X}" x2="${X+W}" y1="${Y+H-40}" y2="${Y+H-40}" style="stroke:var(--mut);stroke-dasharray:4 3"/>`;
  const base=Y+H-40,Ht=base-Y-10;s+=`<rect x="${X}" y="${base-front*Ht}" width="${W}" height="${front*Ht+40}" style="fill:#d6e9f7;opacity:.45"/>`;if(p>.82)s+=`<line x1="${X}" x2="${X+W}" y1="${base-.85*Ht}" y2="${base-.85*Ht}" style="stroke:var(--acc);stroke-width:2"/>`+T(X+W+30,base-.85*Ht+4,'front',{s:12,a:'start',c:'var(--acc-ink)'});
  spots.forEach(([i,rf],k)=>{const x=X+50+i*80;s+=T(x,base+22,names[k],{s:14,b:1});rf.forEach(r=>{const y=base-Math.min(front,r*.85)*Ht;s+=`<ellipse cx="${x}" cy="${y}" rx="11" ry="7" style="fill:#7b4fa6;opacity:${reveal?.85:.2}"/>`})});
  s+=T(X-30,base+4,'dépôt',{s:12,a:'end',c:'var(--mut)'});return s}
/* 6. rendement */
function rendement(p,eta=.68){let s='';const k=ease(seg(p,0,.6));s+=`<rect x="120" y="${360-260*k}" width="120" height="${260*k}" rx="6" style="fill:none;stroke:var(--ink);stroke-width:2;stroke-dasharray:6 4"/>`+T(180,380,'m_{max}',{s:15,b:1});
  if(p>.4){const k2=ease(seg(p,.4,.8));s+=`<rect x="320" y="${360-260*eta*k2}" width="120" height="${260*eta*k2}" rx="6" style="fill:var(--matiere)"/>`+T(380,380,'m_{exp}',{s:15,b:1})}
  if(p>.8)s+=T(300,60,'η = m_{exp} / m_{max} = '+Math.round(eta*100)+' %',{s:20,b:1,c:'var(--acc-ink)'});return s}

const SL_C=[
 {title:'Les étapes d’une synthèse',dur:8,html:`<p>Une synthèse produit une espèce chimique par une transformation. Elle permet de fabriquer des espèces naturelles à moindre coût, ou des espèces nouvelles.</p><p>Un protocole comporte quatre étapes : <b>transformation</b>, <b>isolement</b>, <b>purification</b>, <b>analyse</b>.</p>`,frame:etapes},
 {title:'Le chauffage à reflux',dur:11,html:`<ul><li>Il <b>accélère</b> la transformation (la température est un facteur cinétique).</li><li>Il évite les <b>pertes</b> : les vapeurs se condensent dans le réfrigérant et retombent.</li></ul><p>Pierre ponce pour réguler l’ébullition. Le réfrigérant n’est <b>jamais bouché</b> ; l’eau y circule <b>de bas en haut</b>.</p>`,frame:p=>reflux(p)},
 {title:'Isoler le produit',dur:9,html:`<ul><li><b>Solide</b> : filtration sous vide (Büchner), lavage, séchage.</li><li><b>Liquide</b> : extraction à l’ampoule à décanter, éventuellement avec relargage (eau salée) ; la phase organique est séchée (sulfate de magnésium anhydre).</li></ul>`,frame:buchner},
 {title:'Purifier le produit',dur:10,html:`<ul><li><b>Recristallisation</b> (solide) : dissolution dans un minimum de solvant chaud, le produit recristallise à froid, les impuretés restent dissoutes.</li><li><b>Distillation</b> (liquides miscibles) : l’espèce la plus volatile est recueillie en premier.</li></ul>`,frame:distil},
 {title:'Analyser par CCM',dur:12,html:`<p>On dépose les échantillons sur une plaque (phase fixe), placée dans un éluant (phase mobile). Les espèces migrent plus ou moins haut.</p><ul><li>Une espèce pure : une seule tache.</li><li>Même hauteur : même espèce.</li></ul><p class="f">R_{f} = \\frac{h}{H}</p><p class="small">P : produit synthétisé, B : produit brut, A : réactif.</p>`,frame:p=>ccm(p)},
 {title:'Le rendement',dur:9,html:`<p class="f">η = \\frac{n_{exp}}{n_{max}} = \\frac{m_{exp}}{m_{max}}</p><p>n<sub>max</sub> s’obtient avec un tableau d’avancement (réactif limitant). Le rendement est inférieur à 100 % : réaction non totale, pertes lors des étapes…</p>`,frame:p=>rendement(p)}];

/* exercice guidé : acétate d’isoamyle */
const EXO={kick:'Exercice',vars:()=>{const V=PICK([10,15,20]),mexp=0;const nal=V*.81/88;const mmax=nal*130;const eta=PICK([.55,.62,.7,.78]);return{V,nal,mmax,mexp:Math.round(mmax*eta*10)/10,h:PICK([2.4,3.1,3.6,4.2]),H:PICK([5.6,6.0,6.4])}},stages:[
 {title:'Le montage',kind:'choice',html:`<p>On synthétise l’acétate d’isoamyle (arôme de banane) au chauffage à reflux.</p>`,q:'Pourquoi ne faut-il jamais boucher le réfrigérant ?',opts:['pour éviter une surpression','pour laisser entrer l’air nécessaire','pour que l’eau circule mieux'],a:0,hints:['Le ballon est chauffé : les gaz se dilatent.'],frame:p=>reflux(.5)},
 {title:'Quantité d’alcool',kind:'num',html:v=>`<p>On introduit V = ${v.V} mL d’alcool isoamylique (masse volumique 0,81 g·mL⁻¹, M = 88 g·mol⁻¹), avec un excès d’acide acétique.</p>`,q:'Calcule la quantité d’alcool introduite.',u:'mol',a:v=>v.nal,tol:.02,hints:['m = ρ × V, puis n = m / M.'],frame:p=>reflux(.3)},
 {title:'Masse maximale',kind:'num',html:v=>`<p>L’alcool est limitant ; une mole d’alcool donne au plus une mole d’ester (M = 130 g·mol⁻¹). n = ${fr(v.nal,3)} mol.</p>`,q:'Calcule la masse maximale d’ester.',u:'g',a:v=>v.mmax,tol:.02,hints:['m<sub>max</sub> = n<sub>max</sub> × M.'],frame:p=>rendement(.3)},
 {title:'Rendement',kind:'num',html:v=>`<p>On obtient m<sub>exp</sub> = ${fr(v.mexp,1)} g d’ester pur ; m<sub>max</sub> = ${fr(v.mmax,1)} g.</p>`,q:'Calcule le rendement (en %).',u:'%',a:v=>v.mexp/v.mmax*100,tol:.02,hints:['η = m<sub>exp</sub> / m<sub>max</sub>.'],frame:(p,c,v)=>rendement(1,v.mexp/v.mmax)},
 {title:'Rapport frontal',kind:'num',html:v=>`<p>Sur la plaque de CCM, la tache de l’ester est à h = ${fr(v.h,1)} cm de la ligne de dépôt ; l’éluant a parcouru H = ${fr(v.H,1)} cm.</p>`,q:'Calcule le rapport frontal R<sub>f</sub>.',a:v=>v.h/v.H,tol:.02,hints:['R<sub>f</sub> = h / H, sans unité.'],frame:p=>ccm(1)},
 {title:'Pureté',kind:'choice',html:`<p>Le chromatogramme : P (produit purifié), B (produit brut), A (alcool isoamylique).</p>`,q:'Que conclure ?',opts:['P est pur ; B contient encore de l’alcool','P contient de l’alcool','B est pur'],a:0,hints:['Une seule tache : espèce pure ; même hauteur : même espèce.'],frame:p=>ccm(1)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Justifier un montage à reflux.</li><li>Calculer un rendement.</li><li>Exploiter une CCM.</li></ul></div><p>Dans <b>Manipuler</b>, réalise une CCM et identifie le contenu d’un produit.</p>`,frame:etapes}]};

/* paillasse : CCM */
const SAMP={ref1:{n:'R₁ (alcool)',rf:[.28]},ref2:{n:'R₂ (ester pur)',rf:[.66]},ref3:{n:'R₃ (acide)',rf:[.12]}};
const DEF={title:'Analyser un produit par CCM',kick:'Paillasse virtuelle : chromatographie',
mission(){const c=PICK([['ref2'],['ref2','ref1'],['ref2','ref3']]);return{c}},
init(){return{dep:[],elu:0,running:false,rev:false,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> le produit P d’une synthèse d’ester est-il pur ? Dépose P et les références R₁ (alcool), R₂ (ester pur), R₃ (acide), élue la plaque, sors-la quand le front est proche du haut, révèle sous UV puis conclus.</p>`,
objs(){return[]},
lanes(S,M){return S.dep.map(k=>k==='P'?{n:'P',rf:M.c.map(r=>SAMP[r].rf[0])}:{n:SAMP[k].n.slice(0,2),rf:SAMP[k].rf})},
draw(S,M,E){const L=DEF.lanes(S,M);const sp=L.map((l,i)=>[i,l.rf]);const nm=L.map(l=>l.n);const p=S.elu;let s=ccm(Math.min(1,p),sp,nm,S.rev);if(!S.rev&&S.elu>.05)s+=T(300,30,'taches invisibles : il faut révéler',{s:13,c:'var(--mut)'});if(S.over)s+=T(300,30,'le front a atteint le haut : mesures faussées',{s:14,b:1,c:'var(--mouvement)'});return s},
tick(dt,S){if(S.running){S.elu+=dt*.18;if(S.elu>1.08){S.over=true;S.running=false}return true}return false},
controls(S,M){return[{label:'Dépôts',items:[{t:'Déposer P',a:'d_P'},{t:'Déposer R₁',a:'d_ref1'},{t:'Déposer R₂',a:'d_ref2'},{t:'Déposer R₃',a:'d_ref3'}]},{label:'Élution',items:[{t:'Plonger dans l’éluant',a:'go'},{t:'Sortir la plaque',a:'out'},{t:'Révéler sous UV',a:'uv'}]},{label:'Conclusion',items:[{t:'P est pur',a:'c_pur'},{t:'P contient de l’alcool',a:'c_alc'},{t:'P contient de l’acide',a:'c_aci'}]}]},
act(a,S,M,E){if(a.startsWith('d_')){if(S.elu>0)return E.say('L’élution a commencé.');const k=a.slice(2);if(S.dep.includes(k))return E.say('Déjà déposé.');if(S.dep.length>=4)return E.say('Plus de place sur la plaque.');S.dep.push(k);return true}
  if(a==='go'){if(S.dep.length<2)return E.say('Dépose au moins P et une référence.');S.running=true;return E.say('L’éluant monte par capillarité…')}
  if(a==='out'){if(!S.running)return E.say('La plaque n’est pas dans l’éluant.');S.running=false;if(S.elu<.75)return E.err('Trop tôt : laisse l’éluant monter davantage.','early');return E.ok('Plaque sortie, front repéré.')}
  if(a==='uv'){if(S.running||S.elu<.75)return E.say('Sors d’abord la plaque après une élution suffisante.');S.rev=true;return true}
  if(a.startsWith('c_')){if(!S.rev)return E.say('Révèle la plaque avant de conclure.');const need=['ref1','ref2','ref3'].every(r=>S.dep.includes(r));const ans={c_pur:M.c.length===1,c_alc:M.c.includes('ref1'),c_aci:M.c.includes('ref3')}[a];S.ans.ok=ans&&M.c.length>0;if(!need)E.say('Conseil : déposer toutes les références permet de tout identifier.');return ans?E.ok(M.c.length===1?'Exact : une seule tache, à la hauteur de l’ester pur.':'Exact : une tache supplémentaire, à la hauteur d’une référence.'):E.err('Compare les hauteurs des taches de P à celles des références.','concl')}},
hint(S,M){if(!S.dep.includes('P'))return 'Dépose P et les trois références.';if(!S.elu)return 'Plonge la plaque dans l’éluant.';if(S.running)return 'Sors la plaque quand le front approche du haut.';if(!S.rev)return 'Révèle sous UV.';return 'Une seule tache : pur. Tache supplémentaire : identifie-la avec la référence de même hauteur.'},
bilan(S,M,E){return{items:[[S.dep.includes('P')&&S.dep.length>=3,'Produit et références déposés'],[!E.has('early')&&!S.over,'Élution bien conduite'],[S.rev,'Plaque révélée'],[!!S.ans.ok,'Conclusion correcte']],html:'<p class="small">Deux taches à la même hauteur, dans les mêmes conditions, correspondent à la même espèce.</p>'}},
demo:[['a','d_P'],['a','d_ref1'],['a','d_ref2'],['a','d_ref3'],['a','go'],['f',(S)=>{S.elu=.9}],['a','out'],['a','uv'],['f',(S,M,B)=>B.act(M.c.length===1?'c_pur':M.c.includes('ref1')?'c_alc':'c_aci')]]};

window.CHAP={num:14,level:'premiere',chip:'14',theme:'matiere',themeName:'Première spé · Constitution et transformations de la matière',title:'Synthèses organiques',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Réalise la synthèse complète d’un ester.',items:[{t:'Synthèse d’un ester',d:'Chauffage à reflux, rendement.',href:'../labs/synthese-ester.html'}]}]};
}
