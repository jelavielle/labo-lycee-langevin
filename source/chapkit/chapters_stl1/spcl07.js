{
/* Première STL · SPCL · Chapitre 7 · Image, couleur et vision */
//@use A chapters_premiere/ch04.js
//@use B chapters_premiere/ch06.js
const {t:T,ease,seg,arrow}=G;
function histoire(p){let s='';const E=[['Antiquité','chambre noire'],['1826','première photographie (Niépce)'],['1839','daguerréotype'],['1888','pellicule souple'],['1969','capteur CCD'],['années 2000','photo numérique pour tous']];
  s+=`<line x1="50" x2="550" y1="200" y2="200" style="stroke:var(--ink);stroke-width:3"/>`;E.forEach(([d,l],i)=>{if(p<i*.12)return;const x=70+i*92;s+=`<circle cx="${x}" cy="200" r="8" style="fill:var(--acc)"/>`+T(x,i%2?250:165,d,{s:14,b:1})+l.split(' ').reduce((a,w)=>{const z=a[a.length-1];if((z+' '+w).length>13)a.push(w);else a[a.length-1]=(z?z+' ':'')+w;return a},['']).map((z,j)=>T(x,(i%2?272:120)+j*18-(i%2?0:18),z,{s:12})).join('')});
  if(p>.8)s+=T(300,360,'une photo est une œuvre : droit d’auteur ; une personne photographiée : droit à l’image',{s:14,b:1,c:'var(--acc-ink)'});return s}
function oeil(p,mode=0){let s='';const cx=330,cy=200;s+=`<ellipse cx="${cx}" cy="${cy}" rx="120" ry="110" style="fill:#fff6f0;stroke:var(--ink);stroke-width:2"/><ellipse cx="${cx-110}" cy="${cy}" rx="14" ry="45" style="fill:rgba(150,190,230,.6);stroke:var(--ink)"/>`+T(cx-110,cy-60,'cristallin',{s:12,b:1})+T(cx+135,cy+5,'rétine',{s:12,b:1,a:'start'});
  const R=cx+120,F=mode===0?R:mode===1?R-45:R+50;[-35,0,35].forEach(h=>{s+=`<line x1="40" y1="${cy+h}" x2="${cx-110}" y2="${cy+h}" style="stroke:#e0a030;stroke-width:2"/><line x1="${cx-110}" y1="${cy+h}" x2="${F}" y2="${cy}" style="stroke:#e0a030;stroke-width:2"/>`});
  s+=`<circle cx="${F}" cy="${cy}" r="6" style="fill:var(--mouvement)"/>`;s+=T(300,360,['œil normal : l’image se forme sur la rétine','œil myope : image en avant de la rétine (corrigé par une lentille divergente)','œil hypermétrope : image en arrière (corrigé par une lentille convergente)'][mode],{s:14,b:1,c:'var(--acc-ink)'});return s}
function myo(p){return oeil(p,p<.33?0:p<.66?1:2)}
function cones(p){let s='';const curve=(l0,c,w=45)=>{let d='';for(let l=400;l<=700;l+=5){const y=Math.exp(-(((l-l0)/w)**2));d+=(l===400?'M':'L')+(80+(l-400)/300*440)+' '+(320-y*230)}return `<path d="${d}" style="fill:none;stroke:${c};stroke-width:3"/>`};
  const k=ease(seg(p,0,.6));if(k>.1)s+=curve(440,'#3a6fd8');if(k>.4)s+=curve(540,'#2e9e4f');if(k>.7)s+=curve(570,'#d7261e');if(p>.5)s+=`<path d="${(()=>{let d='';for(let l=400;l<=700;l+=5){const y=.8*Math.exp(-(((l-505)/50)**2));d+=(l===400?'M':'L')+(80+(l-400)/300*440)+' '+(320-y*230)}return d})()}" style="fill:none;stroke:var(--mut);stroke-width:2;stroke-dasharray:6 4"/>`+T(250,80,'bâtonnets (vision nocturne)',{s:12,c:'var(--mut)'});
  s+=`<line x1="80" x2="520" y1="320" y2="320" style="stroke:var(--ink)"/>`+T(520,345,'λ (nm)',{s:12,a:'end'})+[400,500,600,700].map(l=>T(80+(l-400)/300*440,340,String(l),{s:12,c:'var(--mut)'})).join('');
  if(p>.75)s+=T(300,380,'3 types de cônes (bleu, vert, rouge) ; daltonisme : un type manque ou fonctionne mal',{s:13,b:1,c:'var(--acc-ink)'});return s}
const SLX=[
 {title:'Repères historiques',dur:11,html:`<p>De la <b>chambre noire</b> aux capteurs numériques, l’image s’est fixée sur des supports de plus en plus sensibles et faciles à diffuser.</p><p>Diffuser une image impose de respecter le <b>droit d’auteur</b> (l’auteur décide de son utilisation) et le <b>droit à l’image</b> (une personne reconnaissable doit donner son accord).</p>`,frame:histoire},
 STL.sl(B,'cours',6)[0],
 {title:'Myopie et hypermétropie',dur:12,html:`<p>L’œil <b>accommode</b> : le cristallin se bombe pour voir net de près.</p><p>Un œil <b>myope</b> est trop convergent : l’image d’un objet lointain se forme en avant de la rétine (lentille divergente). Un œil <b>hypermétrope</b> ne l’est pas assez (lentille convergente).</p>`,frame:myo},
 {title:'Cônes, bâtonnets, persistance',dur:12,html:`<p>La rétine contient des <b>bâtonnets</b> (vision en faible lumière, sans couleur) et trois types de <b>cônes</b> sensibles au bleu, au vert et au rouge.</p><p>La <b>persistance rétinienne</b> (environ 1/20 s) donne l’illusion du mouvement : le cinéma projette 24 images par seconde.</p>`,frame:cones}];
window.CHAP={num:7,level:'stl1',fam:'spcl',drill:'stl1-spcl7',chip:'7',theme:'ondes',themeName:'Première STL · Sciences physiques et chimiques en laboratoire',title:'Image, couleur et vision',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:[...SLX,...STL.sl(A,'cours')]},
 STL.tab(A,'exercice'),
 STL.tab(A,'paillasse')]};

/* paillasses ajoutées dans les pages sources */
{const C=window.CHAP;{const t=STL.tab(A,'pixels');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='pixels'))C.tabs.splice(k+1,0,t)}}
}
