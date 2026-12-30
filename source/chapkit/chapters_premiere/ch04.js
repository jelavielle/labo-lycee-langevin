{
/* Première spécialité · Chapitre 4 · Vision et couleurs */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const RGB={R:'#ff2d2d',V:'#2dd34a',B:'#2d6bff'};
const NAME=k=>({'':'noir',R:'rouge',V:'vert',B:'bleu',RV:'jaune',RB:'magenta',VB:'cyan',RVB:'blanc'})[['R','V','B'].filter(c=>k.includes(c)).join('')];
const HEX=k=>{const s=['R','V','B'].filter(c=>k.includes(c)).join('');return({'':'#111',R:'#ff2d2d',V:'#2dd34a',B:'#2d6bff',RV:'#ffe23a',RB:'#ff3df0',VB:'#2ef0f0',RVB:'#ffffff'})[s]};
const lamCol=l=>l<440?'#7b3fbf':l<490?'#2d6bff':l<510?'#2ef0f0':l<570?'#2dd34a':l<590?'#ffe23a':l<625?'#ff9a2d':'#ff2d2d';
/* 1. décomposition de la lumière blanche */
function prisme(p){let s=`<rect x="0" y="0" width="600" height="420" rx="0" style="fill:#14161c"/>`;const k=ease(seg(p,.1,.5));
  s+=`<line x1="20" y1="210" x2="${lerp(20,230,Math.min(1,k*2))}" y2="210" style="stroke:#fff;stroke-width:5"/>`;
  s+=`<path d="M230 120L300 280H160z" style="fill:rgba(200,220,255,.25);stroke:#cfd8e6;stroke-width:2"/>`;
  if(k>.5)for(let i=0;i<=24;i++){const l=400+i*16.6;s+=`<line x1="235" y1="210" x2="${lerp(235,560,(k-.5)*2)}" y2="${lerp(210,240+(24-i)*6,(k-.5)*2)}" style="stroke:${lamCol(l)};stroke-width:3;opacity:.9"/>`}
  if(p>.6)s+=T(560,228,'800 nm (rouge, peu dévié)',{a:'end',s:12,c:'#ddd'})+T(560,400,'400 nm (violet, très dévié)',{a:'end',s:12,c:'#ddd'});
  if(p>.7)s+=T(120,320,'lumière blanche :',{s:14,b:1,c:'#fff'})+T(120,340,'polychromatique',{s:14,c:'#fff'});
  if(p>.85)s+=T(300,40,'visible : 400 à 800 nm · UV avant, IR après',{s:16,b:1,c:'#fff'});return s}
/* 2. les cônes */
function cones(p){const L=lerp(380,720,ease(seg(p,0,.6)));const g=(m,w)=>{const a=[];for(let l=380;l<=L;l+=5)a.push([l,Math.exp(-(((l-m)/w)**2))]);return a};
  const P=plot(80,50,460,260,[380,720],[0,1.1],[{pts:g(440,35),c:RGB.B},{pts:g(540,45),c:RGB.V},{pts:g(570,50),c:RGB.R}],'λ (nm)','sensibilité',{tx:[400,500,600,700],ty:[0,.5,1]});let s=P.svg;
  if(p>.65)s+=T(P.X(440),P.Y(1.02)-6,'cônes « bleus »',{s:12,b:1})+T(P.X(520),P.Y(1.02)-22,'« verts »',{s:12,b:1})+T(P.X(610),P.Y(1.02)-6,'« rouges »',{s:12,b:1});
  if(p>.85)s+=bubble(110,350,380,'le cerveau combine les signaux des 3 cônes');return s}
/* 3. synthèse additive */
function additive(p){const k=ease(seg(p,0,.6)),d=lerp(130,55,k);let s=`<rect width="600" height="420" style="fill:#0c0d10"/><g style="mix-blend-mode:screen;isolation:isolate">`;
  [['R',-90],['V',150],['B',30]].forEach(([c,a])=>{const r=a*Math.PI/180;s+=`<circle cx="${300+d*Math.cos(r)}" cy="${215+d*Math.sin(r)}" r="95" style="fill:${RGB[c]};mix-blend-mode:screen"/>`});s+='</g>';
  if(p>.7)s+=T(70,40,'R + V = jaune',{a:'start',s:14,b:1,c:'#fff'})+T(70,62,'R + B = magenta',{a:'start',s:14,b:1,c:'#fff'})+T(70,84,'V + B = cyan',{a:'start',s:14,b:1,c:'#fff'})+T(70,106,'R + V + B = blanc',{a:'start',s:14,b:1,c:'#fff'});
  return s}
/* 4. cercle chromatique */
const WH=[['rouge','RB'.replace('B','')],['jaune','RV'],['vert','V'],['cyan','VB'],['bleu','B'],['magenta','RB']];
function cercle(p){let s='';const cx=220,cy=210,R=140;WH.forEach(([n,k],i)=>{const a0=(i*60-90-30)*Math.PI/180,a1=(i*60-90+30)*Math.PI/180;s+=`<path d="M${cx} ${cy}L${cx+R*Math.cos(a0)} ${cy+R*Math.sin(a0)}A${R} ${R} 0 0 1 ${cx+R*Math.cos(a1)} ${cy+R*Math.sin(a1)}z" style="fill:${HEX(k)};stroke:var(--card);stroke-width:2"/>`;const am=(i*60-90)*Math.PI/180;s+=T(cx+(R+30)*Math.cos(am),cy+(R+30)*Math.sin(am)+5,n,{s:14,b:1})});
  const pairs=[[0,3],[1,4],[2,5]];pairs.forEach(([a,b],j)=>{if(p<.2+j*.25)return;const A=(a*60-90)*Math.PI/180,B=(b*60-90)*Math.PI/180;s+=`<line x1="${cx+95*Math.cos(A)}" y1="${cy+95*Math.sin(A)}" x2="${cx+95*Math.cos(B)}" y2="${cy+95*Math.sin(B)}" style="stroke:var(--ink);stroke-width:3;stroke-dasharray:7 5"/>`;s+=T(480,150+j*40,WH[a][0]+' ↔ '+WH[b][0],{s:17,b:1})});
  if(p>.9)s+=T(480,300,'superposées : blanc',{s:14,c:'var(--mut)'});return s}
/* 5. synthèse soustractive */
function soustractive(p){const k=ease(seg(p,0,.6)),d=lerp(130,55,k);let s=`<rect width="600" height="420" style="fill:#fff"/>`;
  [['#00d7e8',-90],['#ff3df0',150],['#ffe23a',30]].forEach(([c,a])=>{const r=a*Math.PI/180;s+=`<circle cx="${300+d*Math.cos(r)}" cy="${215+d*Math.sin(r)}" r="95" style="fill:${c};mix-blend-mode:multiply"/>`});
  if(p>.7)s+=T(70,40,'J + M = rouge',{a:'start',s:14,b:1,c:'#222'})+T(70,62,'M + C = bleu',{a:'start',s:14,b:1,c:'#222'})+T(70,84,'J + C = vert',{a:'start',s:14,b:1,c:'#222'})+T(70,106,'C + M + J = noir',{a:'start',s:14,b:1,c:'#222'});return s}
/* 6. filtres */
function filtre(p,f='RV'){let s=`<rect width="600" height="420" style="fill:#14161c"/>`;const k=ease(seg(p,0,.5));
  ['R','V','B'].forEach((c,i)=>{const y=170+i*30;s+=`<line x1="40" y1="${y}" x2="${lerp(40,280,Math.min(1,k*1.2))}" y2="${y}" style="stroke:${RGB[c]};stroke-width:6"/>`;if(k>.8&&f.includes(c))s+=`<line x1="320" y1="${y}" x2="${lerp(320,560,ease(seg(p,.5,.85)))}" y2="${y}" style="stroke:${RGB[c]};stroke-width:6"/>`});
  s+=`<rect x="285" y="120" width="30" height="170" rx="4" style="fill:${HEX(f)};opacity:.85;stroke:#fff"/>`+T(300,110,'filtre '+NAME(f),{s:14,b:1,c:'#fff'});
  s+=T(110,140,'lumière blanche',{s:13,c:'#ddd'});if(p>.85)s+=T(450,140,'lumière '+NAME(f),{s:13,b:1,c:'#fff'})+T(300,330,'le filtre '+NAME(f)+' absorbe le '+NAME(['R','V','B'].filter(c=>!f.includes(c)).join('')),{s:16,b:1,c:'#fff'});return s}
/* 7. couleur d’un objet */
function objet(p,light='RB',obj='RV'){let s=`<rect width="600" height="420" style="fill:#14161c"/>`;const per=['R','V','B'].filter(c=>light.includes(c)&&obj.includes(c)).join('');const k=ease(seg(p,0,.4));
  ['R','V','B'].filter(c=>light.includes(c)).forEach((c,i)=>{s+=`<line x1="${60+i*14}" y1="40" x2="${lerp(60+i*14,280+i*14,k)}" y2="${lerp(40,250,k)}" style="stroke:${RGB[c]};stroke-width:5"/>`});
  s+=`<rect x="250" y="250" width="110" height="90" rx="10" style="fill:${p>.45?HEX(per):'#555'};stroke:#888;stroke-width:2"/>`;
  s+=T(80,30,'éclairage '+NAME(light),{a:'start',s:14,b:1,c:'#fff'})+T(305,365,'objet '+NAME(obj)+' en lumière blanche',{s:13,c:'#ccc'});
  if(p>.45)per.split('').forEach((c,i)=>{s+=`<line x1="${370}" y1="${280+i*14}" x2="${lerp(370,540,ease(seg(p,.45,.7)))}" y2="${lerp(280,180,ease(seg(p,.45,.7)))+i*14}" style="stroke:${RGB[c]};stroke-width:5"/>`});
  if(p>.72)s+=T(470,150,'diffusé : '+NAME(per),{s:16,b:1,c:'#fff'});
  if(p>.85)s+=T(300,400,'il paraît '+NAME(per),{s:20,b:1,c:HEX(per)==='#111'?'#aaa':HEX(per)});return s}
const SL_C=[
 {title:'La lumière blanche',dur:8,html:`<p>La lumière blanche est <b>polychromatique</b> : un prisme la décompose en un spectre continu, du violet au rouge.</p><p>Chaque radiation a une <b>longueur d’onde</b> λ. L’œil perçoit de 400 nm à 800 nm environ : c’est le <b>visible</b>. En dessous, les UV ; au-dessus, les IR.</p>`,frame:prisme},
 {title:'La vision des couleurs',dur:8,html:`<p>La rétine contient des <b>bâtonnets</b> (sensibles à la lumière, mais pas aux couleurs) et des <b>cônes</b>.</p><p>Trois types de cônes, sensibles au bleu, au vert et au rouge : le cerveau reconstitue les couleurs, c’est la vision <b>trichromatique</b>.</p><p class="small">Le daltonisme est le dysfonctionnement d’un type de cônes.</p>`,frame:cones},
 {title:'La synthèse additive',dur:8,html:`<p>On <b>superpose des lumières</b> colorées (écrans, projecteurs). Couleurs primaires : <b>rouge, vert, bleu</b>.</p><p>R + V = jaune ; R + B = magenta ; V + B = cyan ; R + V + B = blanc.</p>`,frame:additive},
 {title:'Les couleurs complémentaires',dur:8,html:`<p>Deux couleurs sont <b>complémentaires</b> si leur superposition donne du blanc : rouge et cyan, vert et magenta, bleu et jaune.</p><p>Sur le cercle chromatique, elles sont diamétralement opposées.</p>`,frame:cercle},
 {title:'La synthèse soustractive',dur:8,html:`<p>On <b>retire des radiations</b> à la lumière blanche avec des filtres, des encres ou des pigments. Couleurs primaires : <b>cyan, magenta, jaune</b>.</p><p>J + M = rouge ; M + C = bleu ; J + C = vert ; C + M + J = noir.</p>`,frame:soustractive},
 {title:'Les filtres',dur:8,html:`<p>Un filtre coloré <b>absorbe sa couleur complémentaire</b> et laisse passer le reste.</p><p>Un filtre jaune absorbe le bleu : il laisse passer le rouge et le vert.</p>`,frame:p=>filtre(p,'RV')},
 {title:'La couleur des objets',dur:10,html:`<p>Un objet absorbe une partie de la lumière reçue et <b>diffuse</b> le reste : on perçoit la lumière diffusée.</p><ol><li>décomposer l’éclairage en R, V, B ;</li><li>retirer ce que l’objet absorbe (sa couleur complémentaire) ;</li><li>additionner ce qui reste.</li></ol><p>Un objet jaune éclairé en magenta (R + B) absorbe B : il paraît <b>rouge</b>.</p>`,frame:p=>objet(p,'RB','RV')}];

/* exercice guidé */
const OBJS=[['RV','jaune'],['VB','cyan'],['RB','magenta'],['R','rouge'],['V','vert'],['B','bleu'],['RVB','blanc']];
const LIGHTS=['R','V','B','RV','RB','VB'];
const EXO={kick:'Exercice',vars:()=>{const o=PICK(OBJS),l=PICK(LIGHTS);const per=['R','V','B'].filter(c=>l.includes(c)&&o[0].includes(c)).join('');return{o:o[0],l,per}},stages:[
 {title:'Une affiche sous les projecteurs',kind:'choice',html:`<p>Sur un écran, on superpose une lumière rouge et une lumière verte.</p>`,q:'Quelle couleur obtient-on ?',opts:['marron','jaune','blanc'],a:1,why:['En synthèse additive, R + V = jaune.','','Il manque le bleu pour obtenir du blanc.'],frame:p=>additive(1)},
 {title:'Complémentaire',kind:'choice',html:`<p>Le cercle chromatique place les couleurs complémentaires face à face.</p>`,q:'Quelle est la couleur complémentaire du bleu ?',opts:['le jaune','l’orange','le cyan'],a:0,why:['','L’orange est complémentaire du bleu-cyan sur certains cercles, mais avec R, V, B, c’est le jaune.','Le cyan contient du bleu.'],ok:'Bleu + jaune (R + V) = blanc.',frame:p=>cercle(1)},
 {title:'Un filtre',kind:'choice',html:`<p>On éclaire un filtre cyan en lumière blanche.</p>`,q:'Quelles lumières traversent le filtre ?',opts:['rouge seulement','vert et bleu','rouge et vert'],a:1,why:['Le rouge est justement absorbé.','','Le filtre cyan absorbe le rouge.'],frame:p=>filtre(1,'VB')},
 {title:v=>'Un objet '+NAME(v.o),kind:'choice',html:v=>`<p>Un objet <b>${NAME(v.o)}</b> en lumière blanche est éclairé en lumière <b>${NAME(v.l)}</b>.</p>`,q:'Quelle couleur perçoit-on ?',opts:['rouge','vert','bleu','jaune','cyan','magenta','noir'],a:v=>['rouge','vert','bleu','jaune','cyan','magenta','noir'].indexOf(NAME(v.per)),hints:v=>['Décompose l’éclairage : '+v.l.split('').map(c=>NAME(c)).join(' + ')+'.','L’objet '+NAME(v.o)+' ne diffuse que : '+v.o.split('').map(c=>NAME(c)).join(' + ')+'.'],frame:(p,c,v)=>objet(p?1:.4,v.l,v.o)},
 {title:'Les écrans',kind:'choice',html:`<p>Un écran est formé de minuscules pixels rouges, verts et bleus.</p>`,q:'Quel pixel allumer avec le rouge pour afficher du magenta ?',opts:['le vert','le bleu','aucun'],a:1,why:['R + V donne du jaune.','','Seul, le rouge reste rouge.'],frame:p=>additive(1)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Situer le visible : 400 à 800 nm.</li><li>Utiliser les synthèses additive et soustractive.</li><li>Trouver une couleur complémentaire.</li><li>Prévoir la couleur perçue d’un objet sous un éclairage donné.</li></ul></div><p>Dans <b>Manipuler</b>, allume les projecteurs et teste toi-même.</p>`,frame:p=>cercle(1)}]};

/* paillasse : projecteurs, filtres et objets */
const DEF={title:'Projecteurs, filtres et objets colorés',kick:'Paillasse virtuelle : couleurs',
mission(){const o=PICK(OBJS.filter(x=>x[0]!=='RVB'));let t;do{t=PICK(['R','V','B','RV','RB','VB',''])}while(['R','V','B'].filter(c=>o[0].includes(c)).join('').indexOf(t)<0&&t!==''||t===o[0]);return{o:o[0],t}},
init(){return{on:{R:true,V:true,B:true},filt:'',ans:{},tested:{}}},
missionHTML:M=>`<p><b>Mission :</b> l’objet posé sur la table est <b>${NAME(M.o)}</b> en lumière blanche. Allume ou éteins les projecteurs (et ajoute un filtre si tu veux) pour qu’il paraisse <b>${NAME(M.t)}</b>.</p>`,
objs(S,M){return[]},
light(S){let l=['R','V','B'].filter(c=>S.on[c]).join('');if(S.filt)l=l.split('').filter(c=>S.filt.includes(c)).join('');return l},
draw(S,M,E){const l=DEF.light(S),per=['R','V','B'].filter(c=>l.includes(c)&&M.o.includes(c)).join('');let s=`<rect width="600" height="420" style="fill:#14161c"/>`;
  ['R','V','B'].forEach((c,i)=>{const x=110+i*190;s+=`<rect x="${x-30}" y="20" width="60" height="40" rx="8" style="fill:#333;stroke:#888"/><circle cx="${x}" cy="60" r="12" style="fill:${S.on[c]?RGB[c]:'#222'};stroke:#888"/>`+T(x,14,'projecteur '+NAME(c),{s:11,c:'#ccc'});
    if(S.on[c])s+=`<path d="M${x-10} 70L270 250H330L${x+10} 70z" style="fill:${RGB[c]};opacity:.18"/>`});
  if(S.filt)s+=`<rect x="200" y="150" width="200" height="16" rx="4" style="fill:${HEX(S.filt)};opacity:.85;stroke:#fff"/>`+T(410,163,'filtre '+NAME(S.filt),{a:'start',s:12,c:'#fff'});
  s+=`<rect x="240" y="250" width="120" height="100" rx="12" style="fill:${HEX(per)};stroke:#888;stroke-width:2"/>`+T(300,372,'lumière reçue : '+(l?NAME(l):'aucune'),{s:13,c:'#ccc'})+T(300,395,'couleur perçue : '+NAME(per),{s:15,b:1,c:'#fff'});return s},
controls(S,M){return[{label:'Projecteurs',items:['R','V','B'].map(c=>({t:(S.on[c]?'✔ ':'')+NAME(c),a:'p'+c}))},{label:'Filtre',items:[{t:'aucun',a:'f-'},{t:'jaune',a:'fRV'},{t:'cyan',a:'fVB'},{t:'magenta',a:'fRB'}]},{label:'Conclusion',items:[{t:'L’objet a la bonne couleur : valider',a:'check'}]}]},
act(a,S,M,E){if(a[0]==='p'){const c=a[1];S.on[c]=!S.on[c];const l=DEF.light(S),per=['R','V','B'].filter(x=>l.includes(x)&&M.o.includes(x)).join('');S.tested[per]=1;return E.say('Projecteur '+NAME(c)+(S.on[c]?' allumé.':' éteint.')+' L’objet paraît '+NAME(per)+'.')}
  if(a[0]==='f'){S.filt=a==='f-'?'':a.slice(1);const l=DEF.light(S),per=['R','V','B'].filter(x=>l.includes(x)&&M.o.includes(x)).join('');S.tested[per]=1;return E.say(S.filt?'Filtre '+NAME(S.filt)+' placé : il absorbe sa couleur complémentaire.':'Filtre retiré.')}
  if(a==='check'){const l=DEF.light(S),per=['R','V','B'].filter(x=>l.includes(x)&&M.o.includes(x)).join('');S.ans.ok=per===M.t;return per===M.t?E.ok('Réussi : l’objet '+NAME(M.o)+' diffuse seulement '+(per?per.split('').map(NAME).join(' + '):'rien')+', il paraît '+NAME(M.t)+'.'):E.err('L’objet paraît '+NAME(per)+'. Il ne diffuse que les lumières qu’il contient : '+M.o.split('').map(NAME).join(' + ')+'.','faux')}},
hint(S,M){return 'L’objet '+NAME(M.o)+' diffuse '+M.o.split('').map(NAME).join(' et ')+'. Pour qu’il paraisse '+NAME(M.t)+', il doit recevoir '+(M.t?M.t.split('').map(NAME).join(' + '):'aucune lumière qu’il diffuse')+'.'},
bilan(S,M,E){return{items:[[S.ans.ok,'Objet de la couleur demandée','objet '+NAME(M.o)+' → '+NAME(M.t)],[Object.keys(S.tested).length>=2,'Plusieurs éclairages essayés']],html:'<p class="small">Couleur perçue = lumières reçues ∩ lumières diffusées par l’objet.</p>'}},
demo:[['f',(S,M)=>{S.on={R:M.t.includes('R'),V:M.t.includes('V'),B:M.t.includes('B')};S.tested.x=1}],['a','pR'],['a','pR'],['a','check']]};

window.CHAP={num:4,level:'premiere',chip:'4',theme:'ondes',themeName:'Première spé · Ondes et signaux',title:'Vision et couleurs',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
