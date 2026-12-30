{
/* Première STL · PCM · Chapitre 10 · Ondes mécaniques et sonores */
//@use A chapters_premiere/ch09.js
//@use B chapters_seconde/ch08.js
const {t:T,ease,seg}=G;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',');
function db(p){let s='';const X=v=>80+v/140*440;s+=`<line x1="80" x2="520" y1="200" y2="200" style="stroke:var(--ink);stroke-width:2"/>`;
  [[1e-12,0],[1e-9,30],[1e-6,60],[1e-4,80],[1e-3,90],[1,120]].forEach(([I,L],i)=>{if(p<i*.12)return;s+=`<line x1="${X(L)}" x2="${X(L)}" y1="190" y2="210" style="stroke:var(--ink)"/>`+T(X(L),180,L+' dB',{s:13,b:1})+T(X(L),232,'10'+String(Math.round(Math.log10(I))).replace('-','⁻').replace(/\d/g,c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c]),{s:13,c:'var(--mut)'})});
  s+=T(520,262,'I (W/m²)',{s:12,a:'end',c:'var(--mut)'});if(p>.75){s+=`<rect x="80" y="290" width="440" height="80" rx="12" style="fill:var(--acc-soft)"/>`+T(300,322,'I × 10 → L + 10 dB',{s:17,b:1})+T(300,354,'I × 2 (deux sources identiques) → L + 3 dB',{s:16,b:1,c:'var(--acc-ink)'})}return s}
const DB={title:'Intensité et niveau sonores',dur:12,html:`<p>L’<b>intensité sonore</b> I (en W/m²) est la puissance reçue par unité de surface. Le <b>niveau d’intensité sonore</b> :</p><p class="f">L = 10 log(\\frac{I}{I_{0}})</p><p>avec I<sub>0</sub> = 1,0×10⁻¹² W/m² (seuil d’audibilité). Inversement : I = I<sub>0</sub> × 10<sup>L/10</sup>.</p>`,frame:db};
const EXD={vars:()=>({L:PICK([50,60,70,75,85,90]),n:PICK([2,4,10]),I:PICK([2e-5,5e-4,3e-3,1e-2])}),stages:[
 {title:'Calculer un niveau',kind:'num',html:v=>`<p>L’intensité sonore au premier rang d’un concert vaut I = ${String(v.I.toExponential(0)).replace('e-','×10⁻').replace(/\d+$/,d=>d.replace(/\d/g,c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c]))} W/m².</p>`,q:'Niveau sonore L (en dB) ?',u:'dB',a:v=>10*Math.log10(v.I/1e-12),tol:.01,hints:['L = 10 log(I / I<sub>0</sub>), I<sub>0</sub> = 10⁻¹² W/m².'],frame:db},
 {title:'Retrouver l’intensité',kind:'num',html:v=>`<p>Un sonomètre indique L = ${v.L} dB.</p>`,q:'Intensité sonore I (en W/m²) ?',u:'W/m²',a:v=>1e-12*10**(v.L/10),tol:.02,hints:['I = I<sub>0</sub> × 10<sup>L/10</sup>.'],frame:db},
 {title:'Plusieurs sources',kind:'num',html:v=>`<p>Une machine produit ${v.L} dB. On en fait fonctionner ${v.n} identiques en même temps.</p>`,q:'Niveau sonore total (en dB) ?',u:'dB',a:v=>v.L+10*Math.log10(v.n),tol:.01,hints:['Les intensités s’ajoutent : I<sub>tot</sub> = n × I, donc L<sub>tot</sub> = L + 10 log(n).'],frame:db},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Passer de l’intensité au niveau sonore, et inversement.</li><li>Ajouter des sources sonores.</li></ul></div>`,frame:db}]};
window.CHAP={num:10,level:'stl1',fam:'pcm',drill:'stl1-pcm10',chip:'10',theme:'ondes',themeName:'Première STL · Physique-chimie et mathématiques',title:'Ondes mécaniques et sonores',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:[...STL.sl(A,'cours'),...STL.sl(B,'cours',4,5),DB]},
 STL.tab(A,'exercice'),
 {id:'decibels',label:'Exercice : décibels',type:'exo',...EXD},
 STL.tab(A,'paillasse'),
 STL.tab(B,'paillasse',{id:'oscillo',label:'Oscilloscope 🖐'})]};

/* paillasses ajoutées dans les pages sources */
{const C=window.CHAP;{const t=STL.tab(A,'celerite');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='celerite'))C.tabs.splice(k+1,0,t)}{const t=STL.tab(B,'vson');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='vson'))C.tabs.splice(k+1,0,t)}{const t=STL.tab(B,'arduino');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='arduino'))C.tabs.splice(k+1,0,t)}}
}
