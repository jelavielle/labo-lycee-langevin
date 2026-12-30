{
/* Première STL · PCM · Chapitre 7 · Décrire un mouvement, méthode d’Euler */
//@use A chapters_premiere/ch10.js
//@use B chapters/ch06.js
const {t:T,ease,seg}=G;const plot=(...a)=>G.plot(...a).svg;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',');
function euler(p,dt=.25){const g=9.81,k=.6;const ex=[],eu=[];for(let i=0;i<=120;i++){const t=i/120*3;ex.push([t,g/k*(1-Math.exp(-k*t))])}
  let v=0;eu.push([0,0]);const n=Math.round(3/dt);const m=Math.max(1,Math.round(n*ease(seg(p,.15,.85))));for(let i=1;i<=m;i++){v=v+(g-k*v)*dt;eu.push([i*dt,v])}
  let s=plot(80,50,440,270,[0,3],[0,17],[{pts:ex,c:'var(--mut)',w:2,dash:true,label:'solution exacte'},{pts:eu,c:'var(--acc)',label:'Euler'},{pts:eu,c:'var(--acc)',dots:true}],'t (s)','v (m/s)',{tx:[0,1,2,3],ty:[0,5,10,15]});
  if(p>.85)s+=T(300,390,'v(t + Δt) = v(t) + a(t) × Δt   (Δt = '+fr(dt,2)+' s)',{s:16,b:1,c:'var(--acc-ink)'});return s}
const EUL=[{title:'La méthode d’Euler',dur:12,html:`<p>Si l’on connaît l’accélération, on construit la vitesse pas à pas :</p><p class="f">v(t + Δt) ≈ v(t) + a(t) × Δt</p><p class="f">x(t + Δt) ≈ x(t) + v(t) × Δt</p><p>C’est ce que fait un tableur ou un programme Python.</p>`,frame:p=>euler(p,.25)},
 {title:'Choisir le pas Δt',dur:10,html:`<p>Plus le pas Δt est petit, plus la solution approchée est proche de la solution exacte, mais plus il faut de calculs.</p>`,frame:p=>euler(p,.08)}];
const EXE={vars:()=>({a:PICK([2,2.5,4,-3]),v0:PICK([0,1,2,5]),dt:PICK([.1,.2,.5])}),stages:[
 {title:'Un pas d’Euler',kind:'num',html:v=>`<p>Un mobile a une vitesse v = ${fr(v.v0,1)} m/s à t = 0 et une accélération constante a = ${fr(v.a,1)} m/s². Pas : Δt = ${fr(v.dt,1)} s.</p>`,q:'Vitesse estimée à t = Δt ?',u:'m/s',a:v=>v.v0+v.a*v.dt,tol:.01,hints:['v(Δt) = v(0) + a × Δt.'],frame:p=>euler(p)},
 {title:'Deuxième pas',kind:'num',html:v=>`<p>v(Δt) = ${fr(v.v0+v.a*v.dt,2)} m/s.</p>`,q:'Vitesse estimée à t = 2Δt ?',u:'m/s',a:v=>v.v0+2*v.a*v.dt,tol:.01,hints:['On recommence à partir de la valeur trouvée.'],frame:p=>euler(p)},
 {title:'La position',kind:'num',html:v=>`<p>x(0) = 0 ; v(0) = ${fr(v.v0,1)} m/s ; Δt = ${fr(v.dt,1)} s.</p>`,q:'Position estimée x(Δt) ?',u:'m',a:v=>v.v0*v.dt,tol:.01,hints:['x(Δt) = x(0) + v(0) × Δt.'],frame:p=>euler(p)},
 {title:'Précision',kind:'choice',html:'<p>On divise le pas par 10.</p>',q:'La solution approchée devient…',opts:['plus proche de la solution exacte','moins précise','identique'],a:0,hints:['Compare les deux diapositives sur le pas Δt.'],frame:p=>euler(p,.08)},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Appliquer la méthode d’Euler à la main.</li><li>Expliquer le rôle du pas Δt.</li></ul></div>`,frame:p=>euler(1,.08)}]};
window.CHAP={num:7,level:'stl1',fam:'pcm',drill:'stl1-pcm7',chip:'7',theme:'mouvement',themeName:'Première STL · Physique-chimie et mathématiques',title:'Décrire un mouvement',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:[...STL.sl(A,'cours'),...EUL]},
 STL.tab(B,'video',{kick:'Animation'}),
 STL.tab(A,'exercice'),
 {id:'euler',label:'Exercice : Euler',type:'exo',...EXE},
 STL.tab(B,'paillasse'),
 STL.tab(A,'labo')]};

/* paillasses ajoutées dans les pages sources */
{const C=window.CHAP;{const t=STL.tab(A,'deltav');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='deltav'))C.tabs.splice(k+1,0,t)}}
}
