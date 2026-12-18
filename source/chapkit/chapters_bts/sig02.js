{
/* BTS Ciel · Ondes et signaux · Chapitre 2 · Analyse spectrale */
//@include btskit.js
const sqH=(t,N,A=1)=>{let u=0;for(let n=1;n<=N;n+=2)u+=4*A/(Math.PI*n)*Math.sin(2*Math.PI*n*t);return u};
function synth(p,N){const k=Math.max(1,N);const pts=Array.from({length:401},(_,i)=>[i/200,sqH(i/200,k)]);const ser=[{pts:Array.from({length:401},(_,i)=>[i/200,(i/200)%1<.5?1:-1]),c:MUT,w:1.5,dash:1},{pts,c:ACC}];if(N>=3&&p>.3)ser.push({pts:Array.from({length:401},(_,i)=>[i/200,4/(Math.PI*k)*Math.sin(2*Math.PI*k*i/200)]),c:C2,w:1.5});
  let s=plot(70,50,300,250,[0,2],[-1.5,1.5],ser,'t (en T)','u',{tx:[0,1,2],ty:[-1,0,1]});const L=[];for(let n=1;n<=k;n+=2)L.push([n,4/(Math.PI*n)]);s+=BK.spec(410,50,170,250,L,Math.max(12,k+1),1.4,1,{tx:[1,3,5,7,9,11],xl:'f (en f₀)'});
  return s+T(300,350,'somme des harmoniques impairs jusqu’au rang '+k,{s:16,b:1,c:AI})+(p>.6?T(300,382,'chaque harmonique n a pour amplitude 4A ÷ (nπ)',{s:15}):'')}
function sinspec(p){let s=plot(70,60,260,220,[0,2],[-1.3,1.3],[{pts:Array.from({length:401},(_,i)=>[i/200,Math.sin(2*Math.PI*i/200)]),c:ACC}],'t','u',{ty:[-1,0,1]});if(p>.4)s+=arrow(345,170,385,170,INK)+BK.spec(400,60,180,220,[[1,1]],4,1.3,1,{tx:[0,1,2,3,4],txl:f=>f?f+' f₀':'0',xl:'f'});if(p>.75)s+=T(300,340,'une sinusoïde pure : une seule raie, à sa fréquence',{s:17,b:1,c:AI});return s}
function dcspec(p){const f=t=>1+.8*Math.sin(2*Math.PI*t)+.3*Math.sin(2*Math.PI*2*t);let s=plot(70,60,260,220,[0,2],[-.5,2.5],[{pts:Array.from({length:401},(_,i)=>[i/200,f(i/200)]),c:ACC}],'t','u',{ty:[0,1,2]});if(p>.4)s+=arrow(345,170,385,170,INK)+BK.spec(400,60,180,220,[[0,1],[1,.8],[2,.3]],4,1.3,1,{tx:[0,1,2,3,4],txl:f=>f?f+' f₀':'0',xl:'f'});
  if(p>.7)s+=T(300,330,'raie à f = 0 : valeur moyenne ; raie à f₀ : fondamental',{s:16,b:1,c:AI})+T(300,360,'raies à 2f₀, 3f₀… : harmoniques',{s:16,b:1});return s}
function tri(p){const L=[];for(let n=1;n<=9;n+=2)L.push([n,8/(Math.PI*Math.PI*n*n)]);const L2=[];for(let n=1;n<=9;n+=2)L2.push([n,4/(Math.PI*n)]);let s=T(160,40,'carré : amplitudes en 1 ÷ n',{s:15,b:1})+T(440,40,'triangle : en 1 ÷ n²',{s:15,b:1});s+=BK.spec(50,70,230,200,L2,10,1.4,p,{tx:[1,3,5,7,9]})+BK.spec(330,70,230,200,L,10,1.4,p,{tx:[1,3,5,7,9],c:C2});
  if(p>.7)s+=T(300,340,'plus le signal a des variations brusques, plus son spectre est riche',{s:16,b:1,c:AI})+T(300,370,'les fronts raides d’une horloge rayonnent en haute fréquence (CEM)',{s:14,c:MUT});return s}
function bw(p){let s=BK.spec(60,60,480,220,[[1,1.27],[3,.42],[5,.25],[7,.18],[9,.14],[11,.12],[13,.1]],14,1.4,1,{tx:[1,3,5,7,9,11,13],xl:'f (en f₀)'});const X=f=>60+f/14*480;if(p>.3)s+=`<rect x="60" y="60" width="${X(5.5)-60}" height="220" style="fill:${C2};opacity:.12"/>`+T(X(2.75),80,'bande passante du canal',{s:14,b:1,c:C2});
  if(p>.65)s+=T(300,330,'un canal qui ne transmet que jusqu’à 5f₀ arrondit les fronts',{s:16,b:1,c:AI})+T(300,360,'débit maximal limité par la bande passante',{s:15});return s}
const SL=[
 {title:'Deux façons de voir un signal',dur:11,html:`<p>La <b>représentation temporelle</b> donne u(t) : c’est l’oscilloscope. La <b>représentation fréquentielle</b> (spectre) donne l’amplitude de chaque fréquence présente : c’est l’analyseur de spectre ou la FFT de l’oscilloscope.</p>`,frame:sinspec},
 {title:'La décomposition de Fourier',dur:14,html:`<p>Tout signal périodique de fréquence f₀ est une somme :</p><ul><li>d’une composante continue (sa valeur moyenne) ;</li><li>d’une sinusoïde de fréquence f₀ : le <b>fondamental</b> ;</li><li>de sinusoïdes de fréquences n f₀ : les <b>harmoniques</b> de rang n.</li></ul>`,frame:dcspec},
 {title:'Reconstruire un carré',dur:15,html:`<p>Un signal carré symétrique d’amplitude A ne contient que des harmoniques <b>impairs</b> :</p><p class="f">u(t) = \\frac{4A}{π} [ sin(ωt) + \\frac{1}{3} sin(3ωt) + \\frac{1}{5} sin(5ωt) + … ]</p><p>Plus on ajoute d’harmoniques, plus les fronts deviennent raides.</p>`,frame:p=>synth(p,1+2*Math.floor(p*6))},
 {title:'Carré et triangle',dur:11,html:`<p>Les amplitudes des harmoniques décroissent en 1 ÷ n pour un carré, en 1 ÷ n² pour un triangle : le triangle, plus « doux », a un spectre plus pauvre.</p>`,frame:tri},
 {title:'Bande passante et débit',dur:12,html:`<p>Un câble, un filtre ou une liaison radio ne transmettent qu’une <b>bande de fréquences</b>. Les harmoniques élevés d’un signal numérique sont atténués : les fronts s’arrondissent.</p><p>Pour transmettre plus vite, il faut plus de bande passante.</p>`,frame:bw},
 {title:'Le taux de distorsion harmonique',dur:11,html:`<p>Un amplificateur réel déforme une sinusoïde : il crée des harmoniques. Le <b>taux de distorsion harmonique</b> les compare au fondamental :</p><p class="f">THD = \\frac{√(A₂² + A₃² + …)}{A₁}</p><p>Une bonne chaîne audio a un THD inférieur à 0,1 %.</p>`,frame:dcspec}];

const EXO={vars:()=>({f0:PICK([50,100,440,1000,2000]),A:PICK([1,2,5]),n:PICK([3,5,7]),a2:PICK([.02,.05,.1]),a3:PICK([.01,.03,.05])}),stages:[
 {title:'Fréquence d’un harmonique',kind:'num',html:v=>`<p>Un signal périodique a une fréquence f₀ = ${v.f0} Hz.</p>`,q:`Fréquence de l’harmonique de rang 3 (en Hz) ?`,u:'Hz',a:v=>3*v.f0,tol:.01,hints:['f_n = n × f₀.'],frame:dcspec},
 {title:'Amplitude d’un harmonique',kind:'num',html:v=>`<p>Signal carré symétrique d’amplitude A = ${v.A} V.</p>`,q:v=>`Amplitude de l’harmonique de rang ${v.n} (en V) ?`,u:'V',a:v=>4*v.A/(Math.PI*v.n),tol:.02,hints:['A_n = 4A / (nπ) pour n impair.'],frame:p=>synth(1,7)},
 {title:'Harmoniques présents',kind:'choice',html:`<p>On observe le spectre d’un signal carré symétrique de fréquence 1 kHz.</p>`,q:'Quelles raies observe-t-on ?',opts:['1 kHz, 3 kHz, 5 kHz, 7 kHz…','1 kHz, 2 kHz, 3 kHz, 4 kHz…','1 kHz seulement.','0 Hz, 2 kHz, 4 kHz…'],a:0,why:[,'Les harmoniques pairs sont nuls pour un carré symétrique.','Ce serait une sinusoïde.','Pas de composante continue ici.'],hints:['Un carré symétrique ne contient que des harmoniques impairs.'],frame:p=>synth(1,7)},
 {title:'Distorsion',kind:'num',html:v=>`<p>Un amplificateur alimenté par une sinusoïde de 1,0 V produit en sortie A₁ = 1,0 V, A₂ = ${fr(v.a2,2)} V, A₃ = ${fr(v.a3,2)} V.</p>`,q:'THD (en %) ?',u:'%',a:v=>Math.hypot(v.a2,v.a3)*100,tol:.02,hints:['THD = √(A₂² + A₃²) / A₁.'],frame:dcspec},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Lire un spectre : composante continue, fondamental, harmoniques.</li><li>Calculer les fréquences et amplitudes des harmoniques d’un carré.</li><li>Relier bande passante et forme du signal.</li></ul></div><p>Dans <b>Manipuler</b>, synthétise un signal.</p>`,frame:bw}]};

/* paillasse : synthèse de Fourier d'un carré */
const DEF={title:'Synthétiser un signal carré',kick:'Paillasse virtuelle · somme d’harmoniques',
mission(){return{A:PICK([1,2,3]),nmax:PICK([5,7,9])}},
objs(){return[]},
init(){return{a:[0,0,0,0,0],sel:0,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un générateur de fonctions numérique fabrique ses signaux en additionnant des sinusoïdes. Approche un carré d’amplitude <b>${M.A} V</b> et de fréquence f₀ en réglant les harmoniques de rang 1 à ${M.nmax}.</p><ol><li>Calcule et règle chaque amplitude (au 0,05 V près).</li><li>Les harmoniques pairs doivent rester nuls (ils sont absents ici).</li><li>Valide quand ta somme approche le carré.</li></ol>`,
draw(S,M){const N=(M.nmax+1)/2;const f=t=>S.a.slice(0,N).reduce((u,a,i)=>u+a*Math.sin(2*Math.PI*(2*i+1)*t),0);let s=plot(60,40,330,260,[0,2],[-1.6*M.A,1.6*M.A],[{pts:Array.from({length:401},(_,i)=>[i/200,(i/200)%1<.5?M.A:-M.A]),c:MUT,w:1.5,dash:1},{pts:Array.from({length:401},(_,i)=>[i/200,f(i/200)]),c:ACC}],'t (en T)','u (V)',{tx:[0,1,2],ty:[-M.A,0,M.A]});
  const L=S.a.slice(0,N).map((a,i)=>[2*i+1,a]);s+=BK.spec(420,40,160,260,L,10,1.4*M.A,1,{tx:[1,3,5,7,9],xl:'rang'});
  s+=T(300,345,'harmonique sélectionné : rang '+(2*S.sel+1)+' → '+fr(S.a[S.sel],2)+' V',{s:16,b:1,c:AI});return s},
controls(S,M){const N=(M.nmax+1)/2;return[{label:'Choisir le rang',items:Array.from({length:N},(_,i)=>({t:'n = '+(2*i+1),a:'s'+i}))},{label:'Amplitude',items:[{t:'−0,1',a:'a-.1'},{t:'−0,01',a:'a-.01'},{t:'+0,01',a:'a.01'},{t:'+0,1',a:'a.1'}]},{label:'Synthèse',items:[{t:'Valider la synthèse',a:'ok'}]}]},
act(a,S,M,E){if(a[0]==='s'){S.sel=+a.slice(1);return true}if(a[0]==='a'){S.a[S.sel]=Math.max(0,+(S.a[S.sel]+(+a.slice(1))).toFixed(2));return true}
  if(a==='ok'){const N=(M.nmax+1)/2;for(let i=0;i<N;i++){const n=2*i+1,t=4*M.A/(Math.PI*n);if(Math.abs(S.a[i]-t)>.05)return E.err('L’harmonique de rang '+n+' devrait valoir 4A / ('+n+'π) = '+fr(t,2)+' V.','h'+n)}S.ans.ok=true;return E.ok('Synthèse réussie avec '+N+' harmoniques. Les oscillations près des fronts (phénomène de Gibbs) ne disparaissent jamais complètement.')}},
hint(S,M){return 'Amplitude du rang n : 4 × '+M.A+' / (n × π).'},
bilan(S,M){return{items:[[!!S.ans.ok,'Carré synthétisé','harmoniques impairs en 4A / (nπ)']],html:'<p class="small">Inversement, la FFT de l’oscilloscope décompose un signal mesuré en ses harmoniques.</p>'}},
demo:[['f',(S,M,B)=>{const N=(M.nmax+1)/2;for(let i=0;i<N;i++){B.act('s'+i);const t=4*M.A/(Math.PI*(2*i+1));let g=0;while(B.S.a[i]<t-.05&&g++<200)B.act(t-B.S.a[i]>.1?'a.1':'a.01')}B.act('ok')}]]};

window.CHAP={num:2,level:'bts',fam:'sig',drill:'bts-sig02',chip:'2',theme:'ondes',themeName:'BTS Ciel · Ondes et signaux',title:'Analyse spectrale des signaux',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'fourier',label:'Construire un carré',type:'slides',kick:'Animation',slides:[1,3,5,9,21].map(n=>({title:'Jusqu’au rang '+n,dur:6,html:`<p>Somme des harmoniques impairs jusqu’au rang ${n}.</p>`,frame:p=>synth(p,n)}))},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
