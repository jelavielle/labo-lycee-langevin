{
/* Première STL · PCM · Chapitre 8 · Lois de Newton, frottements et viscosité */
//@use A chapters/ch07.js
const {t:T,ease,seg}=G;const plot=(...a)=>G.plot(...a).svg;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',');
function chute(p,vl=.6){const tau=vl/9.81*1.6;const t=p*6*tau;const v=vl*(1-Math.exp(-t/tau));let s='';
  s+=`<rect x="70" y="40" width="120" height="340" rx="10" style="fill:rgba(230,190,80,.35);stroke:var(--ink);stroke-width:2"/>`+T(130,30,'huile',{s:13,b:1});
  const y=60+Math.min(1,(t*vl*0.8-tau*vl*.8*(1-Math.exp(-t/tau)))/ (6*tau*vl*.8)*1.25)*290;s+=`<circle cx="130" cy="${y}" r="12" style="fill:#888;stroke:var(--ink)"/>`;
  if(p>.15){s+=G.arrow(130,y,130,y+45,'var(--mouvement)')+T(150,y+45,'P',{s:14,b:1,a:'start',c:'var(--mouvement)'});const f=40*v/vl;s+=G.arrow(115,y,115,y-f,'var(--acc)')+T(104,y-f,'f',{s:14,b:1,a:'end',c:'var(--acc)'})}
  const pts=[];for(let i=0;i<=60;i++){const tt=i/60*6*tau;if(tt>t)break;pts.push([tt,vl*(1-Math.exp(-tt/tau))])}
  s+=plot(250,60,300,240,[0,6*tau],[0,vl*1.2],[{pts,c:'var(--acc)'},{pts:[[0,vl],[6*tau,vl]],c:'var(--mut)',w:1.5,dash:true,label:'v limite'}],'t','v');
  if(p>.7)s+=T(400,360,'régime permanent : f = P − Π, v = constante',{s:14,b:1,c:'var(--acc-ink)'});return s}
function stokes(p){let s='';s+=T(300,70,'f = 6 π η r v',{s:26,b:1});const L=[['η','viscosité du fluide (Pa·s)'],['r','rayon de la bille (m)'],['v','vitesse (m/s)']];L.forEach((l,i)=>{if(p>.2+i*.15)s+=T(200,140+i*40,l[0],{s:18,b:1,a:'end',c:'var(--acc-ink)'})+T(220,140+i*40,l[1],{s:16,a:'start'})});
  if(p>.7){s+=`<rect x="60" y="280" width="480" height="90" rx="12" style="fill:var(--acc-soft)"/>`+T(300,315,'à vitesse limite : 6πηr v(lim) = (ρ(bille) − ρ(fluide)) V g',{s:15,b:1})+T(300,350,'η = 2 r² (ρ(bille) − ρ(fluide)) g ÷ (9 v(lim))',{s:15,b:1,c:'var(--acc-ink)'})}return s}
const FROT=[
 {title:'La force de frottement fluide',dur:11,html:`<p>Un objet qui se déplace dans un fluide subit une <b>force de frottement</b> opposée à sa vitesse. À faible vitesse, sa valeur est proportionnelle à la vitesse : f = k v.</p><p>En chute, la vitesse augmente puis atteint une <b>vitesse limite</b> quand les forces se compensent : c’est le <b>régime permanent</b>.</p>`,frame:p=>chute(p)},
 {title:'Le temps caractéristique',dur:10,html:`<p>Le régime transitoire dure quelques <b>temps caractéristiques</b> τ : on le lit à l’intersection de la tangente à l’origine avec l’asymptote v = v<sub>lim</sub>.</p><p>Au bout de 5τ, la vitesse vaut plus de 99 % de v<sub>lim</sub>.</p>`,frame:p=>chute(p,.9)},
 {title:'Viscosité et loi de Stokes',dur:12,html:`<p>La <b>viscosité</b> η caractérise la résistance d’un fluide à l’écoulement (eau : 1,0×10⁻³ Pa·s ; huile : de l’ordre de 0,1 à 1 Pa·s).</p><p>Pour une petite bille, la force de frottement suit la loi de Stokes : f = 6π η r v. Le <b>viscosimètre à chute de bille</b> mesure v<sub>lim</sub> pour en déduire η.</p>`,frame:stokes}];
const EXV={vars:()=>({r:PICK([1,1.5,2,2.5]),d:PICK([10,15,20]),t:RND(4,20,1),rb:PICK([7800,2500]),rf:PICK([920,1260])}),stages:[
 {title:'La vitesse limite',kind:'num',html:v=>`<p>Dans un viscosimètre, une bille ${v.rb===7800?'d’acier':'de verre'} (rayon ${fr(v.r,1)} mm) parcourt ${v.d} cm en ${fr(v.t,1)} s en régime permanent.</p>`,q:'Vitesse limite (en m/s) ?',u:'m/s',a:v=>v.d/100/v.t,tol:.01,hints:['v = d / Δt, avec d en mètres.'],frame:p=>chute(p)},
 {title:'La viscosité',kind:'num',html:v=>`<p>v<sub>lim</sub> = ${fr(v.d/100/v.t,4)} m/s ; r = ${fr(v.r,1)} mm ; ρ<sub>bille</sub> = ${v.rb} kg/m³ ; ρ<sub>fluide</sub> = ${v.rf} kg/m³ ; g = 9,81 m/s².</p>`,q:'Viscosité η (en Pa·s) ?',u:'Pa·s',a:v=>2*(v.r/1000)**2*(v.rb-v.rf)*9.81/(9*v.d/100/v.t),tol:.02,hints:['η = 2 r² (ρ<sub>bille</sub> − ρ<sub>fluide</sub>) g / (9 v<sub>lim</sub>), r en mètres.'],frame:stokes},
 {title:'Influence de la température',kind:'choice',html:'<p>On chauffe l’huile : la bille tombe plus vite.</p>',q:'La viscosité de l’huile…',opts:['diminue quand la température augmente','augmente quand la température augmente','ne dépend pas de la température'],a:0,hints:['Une bille plus rapide signifie moins de frottement.'],frame:p=>chute(p,.9)},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Décrire une chute avec frottement et sa vitesse limite.</li><li>Mesurer une viscosité avec un viscosimètre à bille.</li></ul></div>`,frame:stokes}]};
window.CHAP={num:8,level:'stl1',fam:'pcm',drill:'stl1-pcm8',chip:'8',theme:'mouvement',themeName:'Première STL · Physique-chimie et mathématiques',title:'Lois de Newton, frottements et viscosité',tabs:[
 STL.tab(A,'cours'),
 {id:'frottements',label:'Frottements et viscosité',type:'slides',kick:'Cours',slides:FROT},
 STL.tab(A,'demo',{kick:'Animation'}),
 STL.tab(A,'exercice'),
 {id:'viscosite',label:'Exercice : viscosimètre',type:'exo',...EXV},
 STL.tab(A,'paillasse'),
 STL.tab(A,'labo')]};
}
