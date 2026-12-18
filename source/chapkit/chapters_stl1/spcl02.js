{
/* Première STL · SPCL · Chapitre 2 · Synthèse d'un composé organique */
//@use A chapters_premiere/ch14.js
//@use B chapters/ch12.js
const {t:T,ease,seg,arrow}=G;
function distil(p){let s='';const k=ease(seg(p,.1,.9));s+=`<circle cx="140" cy="300" r="55" style="fill:rgba(220,200,120,.4);stroke:var(--ink);stroke-width:2"/><rect x="128" y="190" width="24" height="60" style="fill:none;stroke:var(--ink);stroke-width:2"/>`;
  s+=`<rect x="120" y="160" width="40" height="34" rx="4" style="fill:none;stroke:var(--ink);stroke-width:2"/><line x1="160" y1="176" x2="420" y2="250" style="stroke:var(--ink);stroke-width:12;stroke-linecap:round"/><line x1="160" y1="176" x2="420" y2="250" style="stroke:#cfe8ff;stroke-width:6"/>`+T(290,190,'réfrigérant',{s:13,b:1});
  s+=`<rect x="138" y="120" width="4" height="50" style="fill:#c33"/>`+T(140,110,'thermomètre',{s:13,b:1});s+=`<path d="M420 260 L410 360 L470 360 L460 260 Z" style="fill:none;stroke:var(--ink);stroke-width:2"/><rect x="412" y="${360-40*k}" width="56" height="${40*k}" style="fill:rgba(220,200,120,.5)"/>`+T(440,385,'distillat',{s:13,b:1});
  s+=`<rect x="85" y="355" width="110" height="20" rx="4" style="fill:#c55"/>`+T(140,395,'chauffe-ballon',{s:13});for(let i=0;i<4;i++){const f=((p*3+i*.25)%1);s+=`<circle cx="${160+260*f}" cy="${176+74*f}" r="4" style="fill:#e0a030;opacity:${f<.9?1:0}"/>`}
  if(p>.8)s+=T(300,40,'l’espèce la plus volatile se vaporise puis se condense',{s:15,b:1,c:'var(--acc-ink)'});return s}
function recri(p){let s='';const st=[['dissoudre à chaud dans un minimum de solvant',0],['refroidir lentement : le produit cristallise',.33],['filtrer sous vide (Büchner), rincer à froid',.66]];
  st.forEach(([l,t],i)=>{if(p<t)return;const x=110+i*190;s+=`<path d="M${x-45} 150 L${x-45} 270 Q${x-45} 290 ${x-25} 290 L${x+25} 290 Q${x+45} 290 ${x+45} 270 L${x+45} 150" style="fill:${i===0?'rgba(240,180,120,.4)':'rgba(200,220,240,.4)'};stroke:var(--ink);stroke-width:2"/>`;
   if(i>0)for(let j=0;j<8;j++)s+=`<rect x="${x-30+(j%4)*15}" y="${265-Math.floor(j/4)*14}" width="9" height="9" style="fill:#fff;stroke:#888" transform="rotate(${j*20} ${x-26+(j%4)*15} ${269-Math.floor(j/4)*14})"/>`;
   l.split(' ').reduce((a,w)=>{const z=a[a.length-1];if((z+' '+w).length>20)a.push(w);else a[a.length-1]=(z?z+' ':'')+w;return a},['']).forEach((z,j)=>{s+=T(x,320+j*20,z,{s:13,b:j===0?1:0})})});
  if(p>.85)s+=T(300,80,'les impuretés restent dissoutes dans le solvant froid',{s:15,b:1,c:'var(--acc-ink)'});return s}
const SLX=[{title:'La distillation simple',dur:11,html:`<p>La <b>distillation</b> sépare des liquides miscibles de températures d’ébullition différentes : le plus volatil se vaporise, se condense dans le réfrigérant et est recueilli (distillat).</p><p>Le thermomètre en tête de colonne indique la température d’ébullition de l’espèce qui distille.</p>`,frame:distil},
 {title:'La recristallisation',dur:11,html:`<p>Pour purifier un solide, on le dissout à chaud dans un <b>minimum</b> de solvant où il est très soluble à chaud et peu soluble à froid. En refroidissant, il cristallise ; les impuretés restent en solution.</p><p>On filtre sous vide, puis on contrôle la pureté (température de fusion, CCM).</p>`,frame:recri}];
window.CHAP={num:2,level:'stl1',fam:'spcl',drill:'stl1-spcl2',chip:'2',theme:'matiere',themeName:'Première STL · Sciences physiques et chimiques en laboratoire',title:'Synthèse d’un composé organique',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:[...STL.sl(A,'cours',0,1,2),...SLX,...STL.sl(A,'cours',3,4,5)]},
 STL.tab(B,'synthese',{kick:'Animation'}),
 STL.tab(A,'exercice'),
 STL.tab(B,'exercice',{id:'exercice2',label:'Exercice : optimiser'}),
 STL.tab(A,'paillasse',{label:'CCM 🖐'}),
 STL.tab(B,'paillasse',{id:'ester',label:'Reflux 🖐'}),
 STL.tab(A,'labo')]};
}
