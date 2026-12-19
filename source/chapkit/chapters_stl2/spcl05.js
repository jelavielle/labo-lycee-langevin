{
/* Terminale STL · SPCL · Chapitre 5 · Oscillateurs et ondes */
//@include stl2kit.js
//@use A chapters/ch11.js
//@use Q chapters_bts/c07.js
function ressort(p,m=.2,k=20){const T0=2*Math.PI*Math.sqrt(m/k),t=p*3*T0,x=40*Math.cos(2*Math.PI*t/T0);let s=`<rect x="40" y="60" width="520" height="14" style="fill:var(--line)"/>`;let d='M300 74';for(let i=1;i<=12;i++)d+=`L${300+(i%2?14:-14)} ${74+i*(110+x)/12}`;s+=`<path d="${d}" style="fill:none;stroke:${INK};stroke-width:2.5"/><rect x="265" y="${184+x}" width="70" height="50" rx="8" style="fill:${ACC}"/>`+T(300,215+x,'m',{s:18,b:1,c:'#fff'});
 s+=T(470,200,'T₀ = 2π √(m ÷ k)',{s:18,b:1,c:AI})+T(470,235,'m = '+fr(m,2)+' kg ; k = '+k+' N/m',{s:14})+T(470,265,'T₀ = '+fr(T0,2)+' s',{s:15,b:1});return s}
function corde(p,n=2){const L=440,x0=80,y0=200;let s=`<circle cx="${x0}" cy="${y0}" r="6" style="fill:${INK}"/><circle cx="${x0+L}" cy="${y0}" r="6" style="fill:${INK}"/>`;const a=60*Math.cos(2*Math.PI*p*4);let d='';for(let i=0;i<=200;i++){const x=i/200;d+=(i?'L':'M')+(x0+x*L)+' '+(y0-a*Math.sin(n*Math.PI*x))}s+=`<path d="${d}" style="fill:none;stroke:${ACC};stroke-width:3"/>`;
 for(let k=0;k<=n;k++)s+=T(x0+k*L/n,y0+30,'N',{s:13,b:1,c:C3});return s+T(300,330,'mode n = '+n+' : L = n × λ ÷ 2 ; f_{n} = n × v ÷ (2L)',{s:16,b:1,c:AI})}
const NEW=[
 {title:'L’oscillateur masse-ressort',dur:12,html:'<p>Un oscillateur libre non amorti oscille à sa <b>période propre</b> :</p><p class="f">T₀ = 2π √(\\frac{m}{k})</p><p>Avec des frottements, l’amplitude diminue : oscillations amorties.</p>',frame:p=>ressort(p)},
 {...STL.sl(Q,'q')[3],title:'Oscillations forcées et résonance',html:'<p>Un oscillateur excité à la fréquence f répond à cette fréquence. Son amplitude est maximale près de sa fréquence propre : c’est la <b>résonance</b>, d’autant plus aiguë que l’amortissement est faible (facteur de qualité Q élevé).</p>'},
 {title:'Ondes stationnaires',dur:13,html:'<p>Sur une corde fixée à ses deux extrémités, seuls certains modes existent : <b>nœuds</b> immobiles et <b>ventres</b> d’amplitude maximale.</p><p class="f">L = n \\frac{λ}{2}  ;  f_{n} = n \\frac{v}{2L}</p>',frame:p=>corde(p,p<.33?1:p<.66?2:3)},
 SF('Instruments de musique','<p>Corde (guitare, piano) ou colonne d’air (flûte) : la fréquence du <b>fondamental</b> fixe la hauteur de la note, les <b>harmoniques</b> (multiples) donnent le timbre.</p>',['raccourcir la corde : f₁ augmente (note plus aiguë)','tendre la corde : v augmente, f₁ augmente'])];
window.CHAP=ST2({n:5,f:'spcl',th:'ondes',t:'Oscillateurs et ondes',cours:[...NEW,...CRS(A)],tabs:[{id:'corde',label:'Modes d’une corde',type:'slides',kick:'Animation',slides:[1,2,3,4].map(n=>({title:'Mode n = '+n,dur:6,html:'<p>Corde fixée à ses extrémités.</p>',frame:p=>corde(p,n)}))},...A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo')]});
}
