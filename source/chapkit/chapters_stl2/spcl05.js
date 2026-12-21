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
{/* paillasse ajoutée : résonance d'un système masse-ressort */
//@include tpkit.js
ADD('resonance','Résonance d’un oscillateur',{title:'Tracer la courbe de résonance d’un oscillateur',kick:'Paillasse virtuelle · ressort excité par un moteur',
views:[{id:'graph',t:()=>'📈 A = f(f)',empty:'Note au moins 4 mesures.',draw:S=>S.pts.length<4?'':plot(80,40,440,290,[0,3],[0,10],[{pts:S.pts,dots:0,c:'var(--ondes)'},{pts:S.pts,dots:1,c:'var(--ondes)'}],'f (Hz)','A (cm)',{tx:[0,.5,1,1.5,2,2.5,3],ty:[0,2,4,6,8,10]}).svg}],
mission(){return{k:PICK([10,15,20]),m:PICK([.1,.15,.2])}},init(){return{f:.5,pts:[],ans:null}},
f0(M){return Math.sqrt(M.k/M.m)/(2*Math.PI)},
amp(M,f){const f0=DR2.f0(M),Q=6;return Math.min(9.6,1/Math.sqrt((1-(f/f0)**2)**2+(f/f0/Q)**2))},
missionHTML:M=>`<p><b>Mission :</b> une masse m = ${fr(M.m*1000,0)} g est suspendue à un ressort de raideur k = ${M.k} N/m, excité par un moteur de fréquence f réglable. Relève l’amplitude A pour plusieurs fréquences, trace A = f(f), repère la fréquence de résonance et compare-la à f₀ = (1 ÷ 2π) × √(k/m).</p>`,
objs(){return[]},
draw(S,M){const A=DR2.amp(M,S.f);return`<rect x="200" y="30" width="120" height="16" style="fill:#666"/>`+T(260,24,'moteur f = '+fr(S.f,2)+' Hz',{s:13,b:1})+`<path d="M260 46 ${Array.from({length:12},(_,i)=>`L${i%2?245:275} ${60+i*12}`).join(' ')} L260 200" style="fill:none;stroke:var(--ink);stroke-width:2"/><rect x="230" y="200" width="60" height="40" style="fill:#c9a24a"/><rect x="225" y="${220-A*8}" width="70" height="${A*16}" style="fill:none;stroke:var(--acc);stroke-dasharray:5 4"/>`+T(400,220,'A = '+fr(A,1)+' cm',{s:16,b:1})+LOG(S.pts.map(p=>fr(p[0],2)+' Hz : '+fr(p[1],1)+' cm'),420,40,7)},
controls(){return[{label:'Fréquence',items:[{t:'+ 0,25 Hz',a:'p'},{t:'+ 0,05 Hz',a:'pp'},{t:'− 0,05 Hz',a:'mm'},{t:'Noter A',a:'note'}]},{label:'Résonance',items:[{inp:'fr',ph:'f résonance =',u:'Hz'},{t:'Valider',a:'v'}]}]},
act(a,S,M,E){const st={p:.25,pp:.05,mm:-.05}[a];if(st){S.f=Math.max(.1,Math.min(3,Math.round((S.f+st)*100)/100));return true}
 if(a==='note'){S.pts=S.pts.filter(p=>p[0]!==S.f);S.pts.push([S.f,Math.round(DR2.amp(M,S.f)*10)/10]);S.pts.sort((x,y)=>x[0]-y[0]);return true}
 if(a==='v'){const f0=DR2.f0(M);if(S.pts.length<5||!S.pts.some(p=>p[0]>f0*1.15))return E.err('Fais des mesures de part et d’autre du maximum.','peu');const v=E.inp('fr');S.ans=v;if(!E.cmp(v,f0,Math.abs(v-f0)<=.08))return E.err('La résonance correspond au maximum d’amplitude.','fr');return E.ok('f(résonance) ≈ '+fr(f0,2)+' Hz = f₀ : le système oscille à sa fréquence propre.')}},
hint(){return 'Resserre les mesures (pas de 0,05 Hz) autour du maximum.'},
bilan(S,M,E){return{items:[[S.pts.length>=5,'Courbe de résonance tracée'],[S.ans!=null&&Math.abs(S.ans-DR2.f0(M))<=.08,'Fréquence de résonance',fr(DR2.f0(M),2)+' Hz']]}},
demo:[['f',(S,M,B)=>{const f0=DR2.f0(M);[.3,.6,f0*.8,f0,f0*1.25,f0*1.6].forEach(f=>{S.f=Math.round(f*100)/100;B.act('note')});B.input('fr',fr(f0,2));B.act('v')}]]});
const DR2=window.CHAP.tabs.find(t=>t.id==='resonance').def;
}
