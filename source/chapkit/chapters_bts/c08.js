{
/* BTS Ciel · Chapitre 8 · Diagramme de Bode d’un système linéaire (plan C8 de Dje) */
//@include btskit.js
//@use G3 chapters_bts_src/sig03.js
const D=MG.D,box=MG.box;const F=i=>STL.sl(G3,'cours',i)[0].frame;
const BW=(fc,n)=>f=>-10*Math.log10(1+(f/fc)**(2*n));
function octave(p){let s=BK.bode(80,50,460,260,10,1e5,-60,5,f=>-10*Math.log10(1+(f/100)**2),ease(seg(p,0,.5)),{gs:20});const X=f=>BK.bx(80,460,10,1e5,f),Y=g=>310-(g+60)/65*260;
  if(p>.5){s+=`<path d="M${X(1000)} ${Y(-20)}H${X(10000)}V${Y(-40)}" style="fill:none;stroke:${C3};stroke-width:2.5"/>`+T(X(3162),Y(-20)-8,'1 décade',{s:14,b:1,c:C3})+T(X(10000)+6,Y(-30),'−20 dB',{s:14,b:1,c:C3,a:'start'})}
  if(p>.75)s+=T(310,375,'−20 dB par décade = −6 dB par octave (fréquence × 2)',{s:16,b:1,c:AI})+T(310,402,'ordre n : pente de ± 20n dB par décade',{s:14,b:1});return s}
function qBode(p){const Qs=[.5,.707,2,5],cs=[MUT,C2,ACC,C3];return BK.bode(80,50,460,260,10,1e5,-50,20,Qs.map(Q=>f=>{const x=f/1000;return -20*Math.log10(Math.hypot(1-x*x,x/Q))}),ease(seg(p,0,.7)),{gs:10,cs})+Qs.map((Q,i)=>T(520,70+i*22,'Q = '+fr(Q,Q===.707?3:1),{s:13,b:1,a:'end',c:cs[i]})).join('')+(p>.8?T(310,385,'Q élevé : pic de résonance près de f₀ ; Q = 0,707 : courbe la plus plate',{s:14,b:1,c:AI}):'')}
function gab(p,fc=1000,n=3,o={}){const fp=o.fp||700,fa=o.fa||5000,Gp=o.Gp||-3,Ga=o.Ga||-40;let s=BK.bode(80,50,460,260,10,1e5,-80,10,BW(fc,n),ease(seg(p,0,.6)),{gs:20});const X=f=>BK.bx(80,460,10,1e5,f),Y=g=>310-(g+80)/90*260;
  s+=`<rect x="${X(10)}" y="${Y(10)}" width="${X(fp)-X(10)}" height="${Y(Gp)-Y(10)}" style="fill:${C3};opacity:.0"/><path d="M${X(10)} ${Y(Gp)}H${X(fp)}V${Y(-80)}" style="fill:none;stroke:${C3};stroke-width:3"/><rect x="${X(10)}" y="${Y(Gp)}" width="${X(fp)-X(10)}" height="${Y(-80)-Y(Gp)}" style="fill:${C3};opacity:.15"/>`;
  s+=`<path d="M${X(fa)} ${Y(10)}V${Y(Ga)}H${X(1e5)}" style="fill:none;stroke:${C3};stroke-width:3"/><rect x="${X(fa)}" y="${Y(10)}" width="${X(1e5)-X(fa)}" height="${Y(Ga)-Y(10)}" style="fill:${C3};opacity:.15"/>`;
  if(p>.7&&!o.nl)s+=T(310,385,'la courbe doit passer hors des zones interdites',{s:15,b:1,c:AI});return s}
function bc(p){const fc=1000;const cheb=f=>{const x=f/fc;const eps=.5;const Tn=x<=1?Math.cos(4*Math.acos(x)):Math.cosh(4*Math.acosh(x));return -10*Math.log10(1+eps*eps*Tn*Tn)};return BK.bode(80,50,460,260,100,1e4,-60,5,[BW(fc,4),cheb],ease(seg(p,0,.7)),{gs:10,cs:[ACC,C2]})+T(150,330,'Butterworth : plat dans la bande passante',{s:14,b:1,c:AI,a:'start'})+T(150,355,'Chebyshev : ondulations, mais coupure plus raide',{s:14,b:1,c:C2,a:'start'})}
const SL=[
 {...STL.sl(G3,'cours',1)[0],title:'Le gain en décibels',html:`<p class="f">G_{dB} = 20 × log|T(jω)|</p><p>T = 1 ⇒ 0 dB ; T = 1 ÷ √2 ⇒ −3 dB ; T = 0,1 ⇒ −20 dB ; T = 10 ⇒ +20 dB.</p>`},
 {title:'Le diagramme de Bode',dur:13,html:`<p>Le diagramme de Bode représente G<sub>dB</sub> en fonction de la fréquence (ou de ω) sur une <b>échelle logarithmique</b>. Une décade (× 10) occupe toujours la même longueur. On y ajoute souvent le diagramme de phase.</p>`,frame:F(3)},
 {title:'Nature du filtrage',dur:12,html:`<p><b>Méthode :</b> regarder où le gain est maximal et plat (bande passante) et où il chute. Passe-bas : palier à gauche ; passe-haut : à droite ; passe-bande : maximum au milieu.</p>`,frame:F(6)},
 {title:'Bande passante et pulsation de coupure',dur:14,html:`<p>La <b>bande passante à −3 dB</b> est l’ensemble des fréquences pour lesquelles G ≥ G<sub>max</sub> − 3 dB.</p><p><b>Méthode :</b> tracer l’horizontale G<sub>max</sub> − 3 dB ; ses intersections avec la courbe donnent ω<sub>C</sub> (ou f<sub>C</sub>).</p>`,frame:F(3)},
 {title:'Asymptotes, pentes et ordre',dur:14,html:`<p>Loin de la coupure, la courbe se confond avec des <b>asymptotes</b> droites. Pente d’un système d’ordre n : ± 20n dB par décade, soit ± 6n dB par octave.</p><p><b>Méthode :</b> lire la variation de G sur une décade.</p>`,frame:octave},
 {title:'Ordres 1 et 2',dur:10,html:`<p>Un ordre 2 sépare mieux les fréquences : −40 dB par décade.</p>`,frame:F(5)},
 {title:'L’amplification T₀',dur:12,html:`<p><b>Méthode :</b> lire le gain G₀ sur le palier, puis :</p><p class="f">|T₀| = 10^{G₀/20}</p><p>G₀ = +20 dB ⇒ |T₀| = 10 (filtre actif) ; G₀ = −6 dB ⇒ |T₀| = 0,5.</p>`,frame:D([{p:['G₀ = 20 log|T₀|']},{p:['|T₀| = 10^{G₀ ÷ 20}']},{p:['G₀ = 14 dB ⇒ |T₀| = 5,0']}],{fs:22,x:40})},
 {title:'Influence du facteur de qualité',dur:13,html:`<p>Pour un système d’ordre 2, Q modifie l’allure près de f₀ : grand Q, pic de résonance ; Q = 1 ÷ √2, réponse la plus plate sans pic.</p>`,frame:qBode},
 {title:'Filtres idéaux et gabarits',dur:15,html:`<p>Un filtre idéal transmettrait sans atténuation la bande utile et couperait tout le reste. Le <b>cahier des charges</b> se traduit par un <b>gabarit</b> : atténuation maximale dans la bande passante, atténuation minimale dans la bande coupée.</p><p><b>Méthode :</b> la courbe de gain doit rester hors des zones interdites.</p>`,frame:p=>gab(p)},
 {title:'Butterworth et Chebyshev',dur:13,html:`<p>Pour respecter un gabarit sévère, on augmente l’ordre. Deux familles classiques : <b>Butterworth</b> (gain le plus plat possible dans la bande passante) et <b>Chebyshev</b> (ondulations tolérées, coupure plus raide à ordre égal).</p>`,frame:bc}];

const EXO={vars:()=>({T:PICK([.5,.1,2,10,.01]),G:PICK([-6,-12,14,20,26]),n:PICK([1,2,3,4]),dG:PICK([-20,-40,-60])}),stages:[
 {title:'Gain en dB',kind:'num',html:v=>`<p>|T(jω)| = ${fr(v.T,2)}.</p>`,q:'G<sub>dB</sub> ?',u:'dB',a:v=>20*Math.log10(v.T),tol:.02,hints:['G = 20 log T.'],frame:F(1)},
 {title:'Amplification',kind:'num',html:v=>`<p>Le palier du diagramme est à ${v.G} dB.</p>`,q:'|T₀| ?',a:v=>10**(v.G/20),tol:.02,hints:['|T₀| = 10^(G₀/20).'],frame:F(1)},
 {title:'Pente',kind:'num',html:v=>`<p>Un passe-bas est d’ordre ${v.n}.</p>`,q:'Pente de l’asymptote HF (en dB par décade) ?',u:'dB/déc',a:v=>-20*v.n,tol:.001,hints:['−20n dB par décade.'],frame:octave},
 {title:'Ordre',kind:'num',html:v=>`<p>Sur une décade, le gain passe de −10 dB à ${-10+v.dG} dB.</p>`,q:'Ordre du système ?',a:v=>-v.dG/20,tol:.001,hints:['n = |pente| / 20.'],frame:octave},
 {title:'Octave',kind:'num',html:v=>`<p>Asymptote à −40 dB par décade.</p>`,q:'Pente en dB par octave ?',u:'dB/oct',a:-12,tol:.05,hints:['1 octave ≈ 0,3 décade : −40 × 0,3.'],frame:octave},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Passer de T à G en dB et inversement.</li><li>Lire bande passante, f<sub>C</sub>, pentes, ordre et T₀ sur un Bode.</li><li>Vérifier un gabarit.</li></ul></div>`,frame:p=>gab(1)}]};

/* paillasse : respecter un gabarit avec un Butterworth d’ordre n */
const FCS=[500,700,1000,1500,2000,3000];
const DEF2={title:'Choisir un filtre pour respecter un gabarit',kick:'Paillasse virtuelle : diagramme de Bode et ordre',
mission(){for(;;){const M={fp:PICK([500,800,1000]),fa:PICK([4000,6000,10000]),Ga:PICK([-30,-40,-50])};const ok=FCS.some(fc=>[1,2,3,4,5,6].some(n=>BW(fc,n)(M.fp)>=-3&&BW(fc,n)(M.fa)<=M.Ga));if(ok)return M}},
objs(){return[]},
init(){return{n:1,i:2,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> filtrer le signal d’un capteur. Cahier des charges :</p><ul><li>jusqu’à <b>${M.fp} Hz</b>, l’atténuation ne doit pas dépasser 3 dB ;</li><li>au-delà de <b>${M.fa/1000} kHz</b>, le gain doit être inférieur à <b>${M.Ga} dB</b>.</li></ul><p>On dispose de filtres de Butterworth d’ordre 1 à 6. Choisis f<sub>C</sub> et l’<b>ordre le plus petit</b> qui respecte le gabarit (un ordre plus élevé coûte plus de composants).</p>`,
draw(S,M){const fc=FCS[S.i],G=BW(fc,S.n);let s=gab(1,fc,S.n,{fp:M.fp,fa:M.fa,Gp:-3,Ga:M.Ga,nl:1});s+=`<rect x="20" y="345" width="560" height="62" rx="12" style="fill:var(--soft)"/>`+T(40,372,'Butterworth d’ordre '+S.n+' ; f_{C} = '+eng(fc,'Hz',2),{s:15,b:1,a:'start'})+T(40,398,'G('+M.fp+' Hz) = '+fr(G(M.fp),1)+' dB ;  G('+M.fa/1000+' kHz) = '+fr(G(M.fa),1)+' dB',{s:14,a:'start'});return s},
controls(){return[{label:'Ordre du filtre',items:[1,2,3,4,5,6].map(n=>({t:'n = '+n,a:'n'+n}))},{label:'Fréquence de coupure',items:FCS.map((f,i)=>({t:eng(f,'Hz',2),a:'f'+i}))},{label:'Validation',items:[{t:'Valider le filtre',a:'ok'}]}]},
act(a,S,M,E){if(a[0]==='n'){S.n=+a.slice(1);return true}if(a[0]==='f'){S.i=+a.slice(1);return true}
  if(a==='ok'){const G=BW(FCS[S.i],S.n);if(G(M.fp)<-3)return E.err('La bande passante n’est pas respectée : '+fr(G(M.fp),1)+' dB à '+M.fp+' Hz. Augmente f_C.','bp');if(G(M.fa)>M.Ga)return E.err('Atténuation insuffisante : '+fr(G(M.fa),1)+' dB à '+M.fa/1000+' kHz. Augmente l’ordre ou rapproche f_C.','ba');
   const nmin=[1,2,3,4,5,6].find(n=>FCS.some(fc=>BW(fc,n)(M.fp)>=-3&&BW(fc,n)(M.fa)<=M.Ga));S.ans.ok=S.n===nmin;return S.ans.ok?E.ok('Gabarit respecté avec l’ordre minimal n = '+nmin+'.'):E.err('Gabarit respecté, mais un ordre '+nmin+' suffit avec une autre f_C.','ordre')}},
hint(S,M){return 'Prends f_C juste au-dessus de '+M.fp+' Hz, puis augmente l’ordre jusqu’à passer sous '+M.Ga+' dB à '+M.fa/1000+' kHz.'},
bilan(S,M){return{items:[[!!S.ans.ok,'Gabarit respecté à l’ordre minimal','']],html:'<p class="small">Chaque ordre ajoute −20 dB par décade : on estime l’ordre nécessaire par la pente entre f<sub>C</sub> et la bande coupée.</p>'}},
demo:[['f',(S,M,B)=>{let best=null;[1,2,3,4,5,6].some(n=>FCS.some((fc,i)=>{if(BW(fc,n)(M.fp)>=-3&&BW(fc,n)(M.fa)<=M.Ga){best=[n,i];return true}}));B.act('n'+best[0]);B.act('f'+best[1]);B.act('ok')}]]};

window.CHAP={num:8,level:'bts',drill:'bts-c08',chip:'8',theme:'ondes',themeName:'BTS Ciel',title:'Diagramme de Bode d’un système linéaire',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'ordre',label:'Ordre et gabarit',type:'slides',kick:'Animation',slides:[1,2,4].map(n=>({title:'Butterworth d’ordre '+n,dur:7,html:'<p>Même fréquence de coupure ; la pente augmente avec l’ordre.</p>',frame:p=>gab(p,1000,n)}))},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 STL.tab(G3,'paillasse',{label:'Manipuler : relever un Bode 🖐'}),
 {id:'gabarit',label:'Manipuler : respecter un gabarit 🖐',type:'manip',def:DEF2}]};
}
