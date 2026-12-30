{
/* Première STL · PCM · Chapitre 3 · Molécules organiques : nomenclature, isomérie, chiralité */
//@use A chapters_premiere/ch08.js
const {t:T,arrow,ease,seg}=G;
const COL={C:'#3a3f47',H:'#f2f2f2',O:'#e4572e',N:'#3b6fd8',Cl:'#4caf50',Br:'#a0522d'};
const at=(x,y,e,r=17)=>`<circle cx="${x}" cy="${y}" r="${r}" style="fill:${COL[e]||'#999'};stroke:var(--ink);stroke-width:1.5"/>`+T(x,y+5,e,{s:r>15?14:12,b:1,c:e==='H'?'#222':'#fff'});
/* représentation de Cram : un carbone et 4 substituants */
function cram(cx,cy,L,mir=1,k=1){let s='';const P=[[0,-80],[mir*-75,35],[mir*55,60],[mir*80,15]];
  s+=`<line x1="${cx}" y1="${cy}" x2="${cx+P[0][0]}" y2="${cy+P[0][1]*k}" style="stroke:var(--ink);stroke-width:4"/>`;
  s+=`<line x1="${cx}" y1="${cy}" x2="${cx+P[1][0]}" y2="${cy+P[1][1]}" style="stroke:var(--ink);stroke-width:4"/>`;
  const w=(x2,y2)=>{const dx=x2-cx,dy=y2-cy,l=Math.hypot(dx,dy),nx=-dy/l*9,ny=dx/l*9;return `<path d="M${cx} ${cy} L${x2+nx} ${y2+ny} L${x2-nx} ${y2-ny} Z" style="fill:var(--ink)"/>`};
  s+=w(cx+P[2][0],cy+P[2][1]);
  const h=(x2,y2)=>{let r='';for(let i=1;i<=7;i++){const f=i/7,x=cx+(x2-cx)*f,y=cy+(y2-cy)*f,dx=x2-cx,dy=y2-cy,l=Math.hypot(dx,dy),nx=-dy/l*9*f,ny=dx/l*9*f;r+=`<line x1="${x+nx}" y1="${y+ny}" x2="${x-nx}" y2="${y-ny}" style="stroke:var(--ink);stroke-width:2"/>`}return r};
  s+=h(cx+P[3][0],cy+P[3][1]);s+=at(cx,cy,'C',20);L.forEach((e,i)=>{s+=at(cx+P[i][0]*1.08,cy+P[i][1]*1.08*(i===0?k:1),e,e==='H'?13:17)});return s}
function vcram(p){let s=cram(170,210,['Cl','H','Br','O']);if(p>.3)s+=T(340,120,'trait plein : dans le plan',{s:15,b:1,a:'start'});if(p>.5)s+=T(340,180,'triangle plein : en avant',{s:15,b:1,a:'start'});if(p>.7)s+=T(340,240,'hachures : en arrière',{s:15,b:1,a:'start'});
  if(p>.85)s+=T(300,380,'le carbone tétraédrique est au centre d’un tétraèdre',{s:15,b:1,c:'var(--acc-ink)'});return s}
function miroir(p){let s='';s+=cram(170,210,['Cl','H','Br','O'],1);const k=ease(seg(p,.15,.6));
  s+=`<rect x="292" y="60" width="16" height="300" style="fill:url(#mirS);opacity:.8"/><defs><linearGradient id="mirS"><stop offset="0" stop-color="#cfe3f5"/><stop offset="1" stop-color="#7fa8cf"/></linearGradient></defs>`+T(300,50,'miroir',{s:13,b:1});
  if(k>0)s+=`<g style="opacity:${k}">${cram(430,210,['Cl','H','Br','O'],-1)}</g>`;
  if(p>.65)s+=T(300,395,'images l’une de l’autre, non superposables : énantiomères',{s:15,b:1,c:'var(--acc-ink)'});return s}
function chiral(p){let s='';const ex=[['butan-2-ol',['H','O','C','C'],true],['propan-2-ol',['H','O','C','C'],false]];
  s+=`<rect x="40" y="70" width="240" height="250" rx="14" style="fill:var(--acc-soft)"/><rect x="320" y="70" width="240" height="250" rx="14" style="fill:var(--soft)"/>`;
  s+=T(160,100,'butan-2-ol',{s:16,b:1})+T(440,100,'propan-2-ol',{s:16,b:1});
  s+=T(160,170,'CH₃ − C*H(OH) − CH₂ − CH₃',{s:15})+T(440,170,'CH₃ − CH(OH) − CH₃',{s:15});
  if(p>.35)s+=T(160,220,'4 groupes différents',{s:15,b:1,c:'var(--matiere)'})+T(440,220,'2 groupes CH₃ identiques',{s:15,b:1,c:'var(--mouvement)'});
  if(p>.6)s+=T(160,270,'C* asymétrique : chirale',{s:15,b:1})+T(440,270,'pas de C* : achirale',{s:15,b:1});
  if(p>.8)s+=T(300,370,'un seul carbone asymétrique → molécule chirale',{s:16,b:1,c:'var(--acc-ink)'});return s}
function isomeres(p){let s='';const R=[['C₄H₁₀O','butan-1-ol','CH₃−CH₂−CH₂−CH₂OH'],['C₄H₁₀O','butan-2-ol','CH₃−CH(OH)−CH₂−CH₃'],['C₄H₁₀O','éthoxyéthane','CH₃−CH₂−O−CH₂−CH₃']];
  s+=T(300,60,'même formule brute C₄H₁₀O',{s:18,b:1});R.forEach((r,i)=>{if(p<i*.22)return;const y=120+i*80;s+=`<rect x="60" y="${y-28}" width="480" height="56" rx="10" style="fill:${i<2?'var(--acc-soft)':'var(--soft)'}"/>`+T(160,y+6,r[1],{s:15,b:1})+T(390,y+6,r[2],{s:15})});
  if(p>.75)s+=T(300,380,'isomères de constitution : enchaînement des atomes différent',{s:15,b:1,c:'var(--acc-ink)'});return s}
const SLX=[
 {title:'Isomères de constitution',dur:10,html:`<p>Deux <b>isomères</b> ont la même formule brute mais des formules développées différentes : chaîne, position du groupe ou famille différentes.</p>`,frame:isomeres},
 {title:'La représentation de Cram',dur:10,html:`<p>La représentation de <b>Cram</b> montre la géométrie dans l’espace d’un carbone tétraédrique :</p><ul><li>trait plein : liaison dans le plan de la feuille ;</li><li>triangle plein : liaison vers l’avant ;</li><li>triangle hachuré : liaison vers l’arrière.</li></ul>`,frame:vcram},
 {title:'Chiralité et énantiomères',dur:11,html:`<p>Une molécule est <b>chirale</b> si elle n’est pas superposable à son image dans un miroir. La molécule et son image sont deux <b>énantiomères</b>.</p><p>Deux énantiomères ont les mêmes propriétés physiques usuelles, mais peuvent avoir des effets biologiques différents (odeur, médicament).</p>`,frame:miroir},
 {title:'Le carbone asymétrique',dur:10,html:`<p>Un atome de carbone lié à <b>quatre groupes différents</b> est asymétrique ; on le note C*.</p><p>Une molécule qui possède <b>un seul</b> carbone asymétrique est chirale.</p>`,frame:chiral}];
const EXC={vars:()=>({k:Math.floor(Math.random()*4)}),stages:[
 {title:'Repérer un carbone asymétrique',kind:'choice',html:v=>`<p>Molécule : <b>${['CH₃−CH(OH)−CH₂−CH₃','CH₃−CH(OH)−CH₃','CH₃−CHCl−COOH','CH₂Cl−CH₂−CH₃'][v.k]}</b>.</p>`,q:'Contient-elle un carbone asymétrique ?',opts:['oui','non'],a:v=>[0,1,0,1][v.k],hints:['Cherche un carbone lié à quatre groupes tous différents (H compris).'],frame:chiral},
 {title:'Chirale ?',kind:'choice',html:'<p>Une molécule possède un seul carbone asymétrique.</p>',q:'Est-elle chirale ?',opts:['oui','non','on ne peut pas savoir'],a:0,hints:['Un seul C* suffit à rendre la molécule chirale.'],frame:miroir},
 {title:'Lire une représentation de Cram',kind:'choice',html:'<p>Sur la représentation de Cram ci-contre, regarde l’atome de brome.</p>',q:'Où se situe la liaison C−Br ?',opts:['dans le plan','en avant du plan','en arrière du plan'],a:1,hints:['Triangle plein : vers l’avant.'],frame:vcram},
 {title:'Des isomères ?',kind:'choice',html:'<p>Butan-1-ol et éthoxyéthane.</p>',q:'Ces deux molécules sont…',opts:['des isomères de constitution','des énantiomères','la même molécule'],a:0,hints:['Même formule brute C₄H₁₀O, enchaînements différents.'],frame:isomeres},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Lire une représentation de Cram.</li><li>Repérer un carbone asymétrique.</li><li>Distinguer isomères de constitution et énantiomères.</li></ul></div>`,frame:miroir}]};
window.CHAP={num:3,level:'stl1',fam:'pcm',drill:'stl1-pcm3',chip:'3',theme:'matiere',themeName:'Première STL · Physique-chimie et mathématiques',title:'Molécules organiques et chiralité',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:[...STL.sl(A,'cours',0,1,2,3,5),...SLX]},
 STL.tab(A,'exercice',{label:'Exercice : nommer'}),
 {id:'chiralite',label:'Exercice : chiralité',type:'exo',...EXC},
 STL.tab(A,'paillasse')]};

/* paillasses ajoutées dans les pages sources */
{const C=window.CHAP;{const t=STL.tab(A,'groupes');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='groupes'))C.tabs.splice(k+1,0,t)}}
}
