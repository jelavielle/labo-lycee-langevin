{
const {t:T,arrow,bubble,ease,seg,lerp,plot,meter}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const bench=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
const PR='var(--matiere)',NE='var(--mut)';
const NDEF=`<defs><radialGradient id="nucP" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#ffc4b3"/><stop offset=".45" stop-color="#e4572e"/><stop offset="1" stop-color="#8e2a10"/></radialGradient><radialGradient id="nucN" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#a9b4c6"/><stop offset="1" stop-color="#4d5668"/></radialGradient></defs>`;
function nucleus(cx,cy,np,nn,r=11,seed=1){const n=np+nn,Rb=r*1.02*Math.cbrt(n),pts=[];
  for(let i=0;i<n;i++){const k=n===1?0:Math.cbrt((i+.5)/n)*Rb,z0=1-2*((i*.61803+seed*.137)%1),th=Math.acos(Math.max(-1,Math.min(1,z0))),ph=i*2.39996+seed*1.7;pts.push({x:k*Math.sin(th)*Math.cos(ph),y:k*Math.sin(th)*Math.sin(ph),z:k*Math.cos(th),i})}
  const ord=pts.map(p=>p.i).sort((a,b)=>Math.sin(a*12.9898+seed*7.1)-Math.sin(b*12.9898+seed*7.1)),pro=new Set(ord.slice(0,np));
  pts.sort((a,b)=>a.z-b.z);let s=NDEF+`<ellipse cx="${cx}" cy="${cy+Rb+r*.9}" rx="${Rb*.9}" ry="${r*.45}" style="fill:var(--ink);opacity:.12"/>`;
  for(const p of pts){const rr=r*(.94+.12*(Rb?p.z/Rb:0));s+=`<circle cx="${(cx+p.x).toFixed(1)}" cy="${(cy+p.y).toFixed(1)}" r="${rr.toFixed(1)}" style="fill:url(#${pro.has(p.i)?'nucP':'nucN'});stroke:rgba(0,0,0,.25);stroke-width:.8"/>`}return s}
function slideNoyau(p){let s=nucleus(200,200,6,6,13);s+=T(200,330,'noyau de carbone 12',{b:1});s+=NDEF+`<circle cx="400" cy="140" r="13" style="fill:url(#nucP)"/>`+T(430,145,'proton : charge +e',{a:'start'})+`<circle cx="400" cy="190" r="13" style="fill:url(#nucN)"/>`+T(430,195,'neutron : neutre',{a:'start'});
  if(p>.4)s+=T(385,290,'¹²₆C',{a:'start',s:44,b:1})+T(462,256,'← A : nucléons',{a:'start',s:12})+T(462,300,'← Z : protons',{a:'start',s:12});
  if(p>.75)s+=bubble(60,30,480,'isotopes : même Z, A différent (¹²C, ¹⁴C)');return s}
function emit(p,type){let s='';const k=ease(seg(p,.3,.8));s+=nucleus(200,210,8,9,12,2);const lab={a:'α : noyau d’hélium ⁴₂He',m:'β⁻ : électron ⁰₋₁e',p:'β⁺ : positon ⁰₊₁e'}[type];
  const x=lerp(250,520,k),y=lerp(200,120,k);if(type==='a')s+=nucleus(x,y,2,2,10,4);else s+=`<circle cx="${x}" cy="${y}" r="9" style="fill:${type==='m'?'var(--mouvement)':'var(--energie)'}"/>`+T(x,y+5,type==='m'?'−':'+',{s:13,b:1,c:'#fff'});
  if(k>0&&k<1)for(let i=0;i<3;i++)s+=`<path d="M${x-20-i*14} ${y+8+i*3}l-10 4" style="stroke:var(--mut);stroke-width:2"/>`;s+=T(300,360,lab,{b:1,s:18});if(p>.85)s+=bubble(330,40,240,'le noyau se transforme');return s}
function soddy(p){let s=T(300,150,'¹³¹₅₃I  →  ¹³¹₅₄Xe  +  ⁰₋₁e',{s:34,b:1});
  if(p>.3)s+=bubble(80,200,440,'conservation du nombre de nucléons : 131 = 131 + 0');if(p>.6)s+=bubble(80,250,440,'conservation de la charge : 53 = 54 + (−1)');if(p>.85)s+=T(300,340,'Lois de conservation de Soddy',{b:1,s:18,c:'var(--acc-ink)'});return s}
function grid(p,seed=3){let s='';const N=100,th=1-Math.pow(.5,p*3);let alive=0;for(let i=0;i<N;i++){const r=((Math.sin(i*12.9898+seed)*43758.5453)%1+1)%1;const dead=r<th;if(!dead)alive++;s+=`<rect x="${60+(i%10)*28}" y="${50+Math.floor(i/10)*28}" width="22" height="22" rx="5" style="fill:${dead?'transparent':'var(--acc)'};stroke:var(--acc);stroke-width:2"/>`}
  s+=T(500,150,'t = '+fr(p*3,1)+' t½',{b:1,s:20})+T(500,190,'N = '+alive,{b:1,s:20});if(p>.9)s+=T(450,350,'on ne sait pas QUEL noyau va se désintégrer',{s:14,b:1,c:'var(--acc-ink)'});return s}
function decay(p){const pts=[];for(let t=0;t<=lerp(0,40,ease(seg(p,0,.6)));t+=.5)pts.push([t,1000*Math.pow(.5,t/8)]);const P=plot(80,40,460,290,[0,40],[0,1050],[{pts}],'t (jours)','N',{tx:[0,8,16,24,32,40],ty:[0,250,500,750,1000]});let s=P.svg;
  if(p>.65)[[8,500],[16,250],[24,125]].forEach(([t,n],i)=>{if(p>.65+i*.1)s+=`<path d="M${P.X(0)} ${P.Y(n)}H${P.X(t)}V${P.Y(0)}" style="fill:none;stroke:var(--ink);stroke-width:1.5;stroke-dasharray:5 4"/>`+T(P.X(t),P.Y(0)-6,(i+1)+' t½',{s:12,b:1})});return s}
function c14(p,fr0=25){const age=5730*Math.log(100/fr0)/Math.LN2;const pts=[];for(let t=0;t<=lerp(0,25000,ease(seg(p,0,.5)));t+=250)pts.push([t,100*Math.pow(.5,t/5730)]);const P=plot(80,40,460,290,[0,25000],[0,105],[{pts}],'âge (ans)','¹⁴C restant (%)',{tx:[0,5730,11460,17190],ty:[0,25,50,75,100]});let s=P.svg;
  if(p>.6)s+=`<path d="M${P.X(0)} ${P.Y(fr0)}H${P.X(age)}V${P.Y(0)}" style="fill:none;stroke:var(--acc);stroke-width:2.5;stroke-dasharray:6 4"/>`+bubble(Math.min(P.X(age)-40,330),P.Y(fr0)-60,200,fr(fr0,0)+' % → '+Math.round(age).toLocaleString('fr-FR')+' ans');return s}
const SL_C=[
 {title:'Le noyau atomique',dur:6,html:`<p>Le noyau est formé de <b>Z protons</b> et de <b>N neutrons</b>, les nucléons (A = Z + N).</p><p class="f" style="font-size:1.5em"><span class="nuc"><span class="az"><span>A</span><span>Z</span></span>X</span></p><p>Des <b>isotopes</b> ont le même Z mais pas le même A. Certains noyaux sont instables : ils sont <b>radioactifs</b>.</p>`,frame:slideNoyau},
 {title:'La radioactivité α',dur:5,html:`<p>Un noyau lourd émet un noyau d’hélium ⁴₂He.</p><p class="f">²³⁸₉₂U → ²³⁴₉₀Th + ⁴₂He</p>`,frame:p=>emit(p,'a')},
 {title:'Les radioactivités β⁻ et β⁺',dur:5,html:`<p>β⁻ : un neutron se transforme en proton, un électron est émis.</p><p>β⁺ : un proton se transforme en neutron, un positon est émis.</p><p class="small">L’émission s’accompagne souvent d’un rayonnement γ.</p>`,frame:p=>emit(p,'m')},
 {title:'Les lois de conservation',dur:6,html:`<p>Lors d’une désintégration, il y a conservation du <b>nombre de nucléons A</b> et de la <b>charge électrique Z</b>.</p><p>On peut ainsi compléter une équation de désintégration.</p>`,frame:soddy},
 {title:'Un phénomène aléatoire',dur:8,html:`<p>On ne peut pas prévoir quand un noyau donné va se désintégrer.</p><p>Mais sur un grand nombre de noyaux, la moitié des noyaux présents se désintègre pendant chaque durée t½, appelée <b>demi-vie</b>.</p>`,frame:grid},
 {title:'La loi de décroissance',dur:8,html:`<p class="f">N(t) = N₀ e<sup>−λt</sup></p><p class="f">t½ = ln 2 / λ</p><p>Après n demi-vies, il reste N₀ / 2ⁿ noyaux. Activité : A = λN (en Bq).</p>`,frame:decay},
 {title:'Application : la datation',dur:7,html:`<p>Un être vivant contient du ¹⁴C (t½ = 5 730 ans) en proportion constante. À sa mort, les échanges avec le milieu cessent et la quantité de ¹⁴C diminue.</p><p>En mesurant ce qu’il reste, on date l’échantillon.</p>`,frame:c14}];

/* animation : mesurer une activité au compteur Geiger */
function geiger(t){const ph=Math.min(3,Math.floor(t)),f=Math.min(1,t-ph);let s=bench;
  s+=`<rect x="80" y="230" width="200" height="40" rx="18" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/><rect x="60" y="238" width="24" height="24" rx="4" style="fill:var(--ink)"/>`+T(180,256,'tube Geiger',{s:13,c:'var(--mut)'});
  const src=ph>=1;if(src)s+=`<rect x="20" y="300" width="60" height="40" rx="6" style="fill:var(--energie)"/>`+T(50,325,'source',{s:12,b:1,c:'#fff'});
  const rate=ph===0?.6:ph===1?8:ph===2?8*Math.pow(.5,f*2):8;let n=0;const dur=ph===0?f*60:f*10;n=Math.floor(rate*dur*(ph===0?1:1));
  for(let i=0;i<10;i++){const k=(f*rate*.8+i*.37)%1;if(src&&i<rate)s+=`<line x1="${80-k*0}" y1="${300}" x2="${lerp(80,70,k)}" y2="${lerp(300,262,k)}" style="stroke:var(--energie);stroke-width:2;opacity:${1-k}"/>`}
  s+=meter(350,60,200,100,String(ph===3?'':n),'compteur (coups)');
  if(ph===0)s+=bubble(330,190,240,'bruit de fond : '+fr(.6*60*f,0)+' coups / min');
  if(ph===1)s+=bubble(330,190,240,'source : '+n+' coups en '+fr(dur,0)+' s');
  if(ph===2)s+=bubble(330,190,240,'le comptage diminue avec le temps');
  if(ph===3){const pts=[];for(let d=0;d<=lerp(0,40,ease(seg(f,0,.7)));d+=4)pts.push([d,480*Math.pow(.5,d/8)]);const P=plot(330,190,240,170,[0,40],[0,500],[{pts,dots:1}],'t (j)','A (coups/min)',{tx:[0,20,40],ty:[0,250,500]});s+=P.svg}
  return s}
const SL_G=[
 {title:'Mesurer le bruit de fond',dur:6,html:`<p>Sans source, le compteur détecte déjà quelques désintégrations : c’est le <b>bruit de fond</b> (radioactivité naturelle, rayons cosmiques).</p><p>On le mesure pour le soustraire ensuite.</p>`,frame:p=>geiger(p)},
 {title:'Compter les désintégrations',dur:6,html:`<p>On place la source devant le tube et on compte pendant une durée fixée Δt.</p><p class="f">activité ≈ (N − N<sub>fond</sub>) / Δt</p>`,frame:p=>geiger(1+p)},
 {title:'Recommencer au cours du temps',dur:6,html:`<p>On refait la mesure à différentes dates. Le nombre de coups diminue : la source se désintègre.</p>`,frame:p=>geiger(2+p)},
 {title:'Tracer A(t)',dur:6,html:`<p>On trace l’activité en fonction du temps : on retrouve une décroissance exponentielle, de même demi-vie que N(t).</p><p class="f">A(t) = A₀ e<sup>−λt</sup></p>`,frame:p=>geiger(3+p)}];

const curveI=()=>{const pts=[];for(let t=0;t<=40;t+=.5)pts.push([t,1000*Math.pow(.5,t/8.02)]);return plot(80,40,460,290,[0,40],[0,1050],[{pts}],'t (jours)','N (noyaux d’iode 131)',{tx:[0,4,8,12,16,20,24,28,32,36,40],ty:[0,250,500,750,1000]}).svg};
const EXO={kick:'Exercice',vars:()=>{const n=PICK([2,3,4]),bf=PICK([30,40,45,50,60]),src=PICK([300,420,520,640,800]);return{n,bf,src,c:PICK([50,40,30,25,20,15,12.5,10])}},stages:[
 {title:'L’iode 131 en médecine',kind:'choice',html:`<p>L’iode 131 sert à soigner certaines maladies de la thyroïde. C’est un émetteur <b>β⁻</b> : ¹³¹₅₃I → ¹³¹Y + ⁰₋₁e, où le noyau Y a un numéro atomique Z inconnu.</p>`,q:'Que vaut Z ?',opts:['52','53','54'],a:2,why:['Vérifie la conservation de la charge : 53 = Z + (−1).','Le noyau a changé : un neutron est devenu un proton.',''],hints:['Conservation de la charge : 53 = Z − 1.'],ok:'Z = 54 : c’est du xénon.',frame:p=>soddy(1)},
 {title:'Le hasard',kind:'choice',html:`<p>Un échantillon contient 1 000 noyaux d’iode 131.</p>`,q:'Peut-on prévoir quel noyau se désintégrera en premier ?',opts:['Oui, le plus ancien','Non : la désintégration d’un noyau est aléatoire','Oui, celui qui est au bord'],a:1,why:['Les noyaux ne vieillissent pas.','','La position ne joue aucun rôle.'],frame:p=>grid(.3)},
 {title:'La demi-vie',kind:'num',html:`<p>Voici l’évolution du nombre de noyaux d’iode 131.</p>`,q:'Détermine graphiquement la demi-vie t½.',u:'jours',a:8.02,tol:.04,hints:['Cherche la date où N = 500, la moitié de N₀.'],frame:curveI},
 {title:'La constante radioactive',kind:'num',html:`<p>t½ = 8,02 jours.</p>`,q:'Calcule λ.',u:'j⁻¹',a:.0864,tol:.03,hints:['λ = ln 2 / t½.'],frame:curveI},
 {title:v=>'Après '+Math.round(v.n*8.02)+' jours',kind:'num',html:v=>`<p>${Math.round(v.n*8.02)} jours ≈ ${v.n} demi-vies.</p>`,q:'Quel pourcentage des noyaux initiaux reste-t-il ?',u:'%',a:v=>100/2**v.n,tol:.04,hints:['Après n demi-vies : N/N₀ = 1/2ⁿ.'],frame:curveI},
 {title:'Mesurer une activité',kind:'num',html:v=>`<p>Un compteur relève ${v.src} coups en 1 min devant la source, et ${v.bf} coups en 1 min sans source.</p>`,q:'Quelle est l’activité détectée, en coups par minute ?',u:'coups/min',a:v=>v.src-v.bf,tol:.01,hints:['On retire le bruit de fond.'],frame:p=>geiger(1.99)},
 {title:'Datation au carbone 14',kind:'num',html:v=>`<p>Un os ne contient plus que ${fr(v.c,v.c%1?1:0)} % du ¹⁴C qu’il contenait à la mort de l’animal. t½(¹⁴C) = 5 730 ans.</p>`,q:'Quel est l’âge de l’os ?',u:'ans',a:v=>5730*Math.log(100/v.c)/Math.LN2,tol:.02,hints:v=>['N/N₀ = e<sup>−λt</sup> avec λ = ln 2 / t½.','t = t½ × ln(N₀/N) / ln 2 = 5 730 × ln('+fr(100/v.c,2)+') / ln 2.'],frame:(p,c,v)=>c14(p?1:.5,v.c)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Écrire une équation de désintégration avec les lois de conservation.</li><li>Expliquer le caractère aléatoire de la désintégration.</li><li>Lire une demi-vie et calculer λ.</li><li>Corriger une mesure du bruit de fond.</li><li>Dater un échantillon.</li></ul></div><p>Dans <b>Labo libre</b>, observe 400 noyaux se désintégrer et vérifie la loi exponentielle.</p>`,frame:p=>decay(1)}]};
window.CHAP={num:4,theme:'matiere',themeName:'Constitution et transformations de la matière',title:'Radioactivité',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'geiger',label:'Compteur Geiger',type:'slides',kick:'Animation',slides:SL_G},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Simule la désintégration de 400 noyaux, mesure la demi-vie, compare avec des dés.',items:[{t:'Décroissance radioactive et demi-vie',d:'Iode 131, radon 222, carbone 14, dés.',href:'../labs/radioactivite.html'}]}]};
}
