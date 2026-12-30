{
/* BTS Ciel · Chapitre 4 · Représentations fréquentielles de signaux, systèmes filtrants (plan C04 de Dje) */
//@include btskit.js
//@use G2 chapters_bts_src/sig02.js
//@use G3 chapters_bts_src/sig03.js
const D=MG.D,box=MG.box;const f1=s=>s.replace(/f₀/g,'f₁');const F=(C,i)=>{const g=STL.sl(C,'cours',i)[0].frame;return p=>f1(g(p))};
function nonper(p){const pts=Array.from({length:201},(_,i)=>[i/200*10,Math.exp(-((i/200*10-0)**2)/6)]);let s=plot(70,60,260,220,[-2,2],[-.2,1.2],[{pts:Array.from({length:201},(_,i)=>[-2+i/50,Math.exp(-((-2+i/50)**2)*8)]),c:ACC}],'t','u',{ty:[0,1]});
  if(p>.4)s+=arrow(345,170,385,170,INK)+plot(400,60,180,220,[0,10],[0,1.2],[{pts,c:C2}],'f','amplitude',{});if(p>.7)s+=T(300,340,'signal non périodique : spectre continu (toutes les fréquences)',{s:16,b:1,c:AI});return s}
function natures(p){const fc=1000,PB=f=>-10*Math.log10(1+(f/fc)**2),PH=f=>-10*Math.log10(1+(fc/f)**2),BP=f=>-10*Math.log10(1+4*(f/fc-fc/f)**2);const L=[['passe-bas',PB],['passe-haut',PH],['passe-bande',BP]];let s='';
  L.forEach(([n,fn],i)=>{if(p<i*.25)return;const x=30+i*190;s+=BK.bode(x+20,80,160,170,10,1e5,-30,5,fn,1,{gs:10,xl:'f',yl:''}).replace(/<text[^>]*>[^<]*Hz<\/text>/g,'')+T(x+100,60,n,{s:16,b:1})});
  if(p>.8)s+=T(300,330,'le système laisse passer certaines fréquences et atténue les autres',{s:15,b:1,c:AI});return s}
function lin(p){let s=BK.chain([['e(t)','sinusoïde de fréquence f'],['système','linéaire'],['s(t)','sinusoïde de même f']],150,p,150,40);if(p>.6)s+=T(300,290,'seules l’amplitude et la phase changent :',{s:16,b:1})+T(300,325,'T₀ = A_{s} ÷ A_{e} dans la bande passante',{s:18,b:1,c:AI});return s}
const SL=[
 {title:'Le théorème de Fourier',dur:14,html:`<p>Tout signal périodique de fréquence f₁ se décompose en une somme :</p><p class="f">u(t) = ⟨u⟩ + Σ A_{n} cos(2π f_{n} t + φ_{n})</p><p>avec f<sub>n</sub> = n × f₁. ⟨u⟩ est la composante continue ; la somme est la composante alternative.</p>`,frame:F(G2,1)},
 {title:'Fondamental et harmoniques',dur:12,html:`<p>Le terme de rang 1, de fréquence f₁, est le <b>fondamental</b> ; les termes de rang n ≥ 2 sont les <b>harmoniques</b>. La fréquence du fondamental est celle du signal.</p>`,frame:F(G2,1)},
 {title:'Lire un spectre en amplitude',dur:13,html:`<p>Le <b>spectre</b> représente l’amplitude A<sub>n</sub> de chaque composante en fonction de la fréquence. Une raie à f = 0 donne ⟨u⟩.</p><p><b>Rang d’un harmonique :</b> n = f<sub>n</sub> ÷ f₁. <b>Fréquence du fondamental :</b> la plus petite fréquence non nulle, ou l’écart entre deux raies consécutives d’un spectre complet.</p>`,frame:F(G2,0)},
 {title:'Du spectre au motif',dur:12,html:`<p>Un spectre n’ayant que des raies impaires en 1 ÷ n évoque un <b>carré</b> ; en 1 ÷ n², un <b>triangle</b>. Une seule raie : une <b>sinusoïde</b>.</p>`,frame:F(G2,3)},
 {title:'Le signal carré',dur:15,html:`<p class="f">u(t) = ⟨u⟩ + \\frac{4U_{m}}{π} [ cos(2πf₁t − π/2) + \\frac{1}{3} cos(…) + … ]</p><p>Seuls les harmoniques <b>impairs</b> sont présents, d’amplitudes 4U<sub>m</sub> ÷ (nπ).</p>`,frame:p=>f1(F(G2,2)(p))},
 {title:'Le signal triangulaire',dur:12,html:`<p>Harmoniques impairs aussi, mais d’amplitudes <b>8U<sub>m</sub> ÷ (n²π²)</b> : elles décroissent beaucoup plus vite. Le triangle est plus « doux » que le carré.</p>`,frame:F(G2,3)},
 {title:'L’encombrement spectral',dur:12,html:`<p>L’<b>encombrement spectral</b> est la largeur de la bande de fréquences occupée par les composantes significatives :</p><p class="f">Δf = f_{max} − f_{min}</p><p>Un canal de transmission doit avoir une bande passante au moins égale à Δf.</p>`,frame:F(G2,4)},
 {title:'Signal non périodique',dur:11,html:`<p>Un signal non périodique (impulsion, parole, trame) a un <b>spectre continu</b> : il contient une infinité de fréquences, dans une bande plus ou moins large.</p>`,frame:nonper},
 {title:'Système linéaire',dur:12,html:`<p>Un système est <b>linéaire</b> si, attaqué par une sinusoïde, il donne en sortie une sinusoïde <b>de même fréquence</b>. Il ne crée pas de nouvelle fréquence : il modifie seulement amplitudes et phases.</p>`,frame:lin},
 {title:'Filtre passif ou actif',dur:10,html:`<p>Un filtre <b>passif</b> ne contient que des R, L, C : sa sortie ne peut pas dépasser l’entrée (T₀ ≤ 1). Un filtre <b>actif</b> contient un composant alimenté (ALI, transistor) et peut <b>amplifier</b> (T₀ > 1).</p>`,frame:lin},
 {title:'Natures de filtrage',dur:13,html:`<p><b>Passe-bas</b> : transmet les basses fréquences ; <b>passe-haut</b> : les hautes ; <b>passe-bande</b> : une bande autour d’une fréquence centrale.</p><p>Les « basses » et « hautes » fréquences sont toujours comparées à la fréquence de coupure du système.</p>`,frame:natures},
 {title:'Amplification T₀',dur:12,html:`<p>Dans la bande passante, le rapport des amplitudes d’une même composante en sortie et en entrée vaut :</p><p class="f">T_{0} = \\frac{A_{n,s}}{A_{n,e}}</p>`,frame:D([{p:['A_{n,e} = 0,250 V ; A_{n,s} = 0,200 V']},{p:['T₀ = ',{f:['0,200','0,250']}]},{p:[box('T₀ = 0,80',ACC)],n:'filtre passif : T₀ ≤ 1'}],{fs:21,x:40})},
 {...STL.sl(G3,'cours',0)[0],title:'Exemple : filtrer un bruit'}];

const EXO={vars:()=>({f1:PICK([50,100,200,500]),n:PICK([3,5,7]),A:PICK([1,2,4]),fm:PICK([2,5,10]),Ae:PICK([.25,.5,1]),T0:PICK([.2,.5,.8])}),stages:[
 {title:'Rang d’un harmonique',kind:'num',html:v=>`<p>Fondamental à ${v.f1} Hz ; une raie apparaît à ${v.n*v.f1} Hz.</p>`,q:'Rang n ?',a:v=>v.n,tol:.001,hints:['n = f_n / f₁.'],frame:F(G2,1)},
 {title:'Fondamental',kind:'num',html:v=>`<p>Un spectre complet présente des raies à ${v.f1*2}, ${v.f1*3}, ${v.f1*4} Hz…</p>`,q:'f₁ (en Hz) ?',u:'Hz',a:v=>v.f1,tol:.01,hints:['Écart entre deux raies consécutives.'],frame:F(G2,1)},
 {title:'Amplitude d’un harmonique (carré)',kind:'num',html:v=>`<p>Carré alternatif d’amplitude U<sub>m</sub> = ${v.A} V.</p>`,q:v=>`A<sub>${v.n}</sub> (en V) ?`,u:'V',a:v=>4*v.A/(v.n*Math.PI),tol:.02,hints:['A_n = 4U_m / (nπ), n impair.'],frame:F(G2,3)},
 {title:'Encombrement spectral',kind:'num',html:v=>`<p>Les composantes significatives s’étendent de ${v.f1} Hz à ${v.fm} kHz.</p>`,q:'Δf (en Hz) ?',u:'Hz',a:v=>v.fm*1000-v.f1,tol:.01,hints:['Δf = f_max − f_min.'],frame:F(G2,4)},
 {title:'Amplification',kind:'num',html:v=>`<p>Dans la bande passante, une composante d’amplitude ${fr(v.Ae,2)} V en entrée ressort avec ${fr(v.Ae*v.T0,3)} V.</p>`,q:'T₀ ?',a:v=>v.T0,tol:.01,hints:['T₀ = A_s / A_e.'],frame:lin},
 {title:'Nature du filtrage',kind:'choice',html:`<p>Un système transmet les signaux de 10 Hz et de 100 Hz, mais atténue fortement ceux de 10 kHz.</p>`,q:'Nature du filtrage ?',opts:['Passe-bas','Passe-haut','Passe-bande','Coupe-bande'],a:0,why:[,'Il atténuerait les basses fréquences.','Il atténuerait aussi les très basses fréquences.','Il couperait une bande intermédiaire.'],hints:['Quelles fréquences passent ?'],frame:natures},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Lire un spectre : ⟨u⟩, fondamental, harmoniques, rang.</li><li>Connaître les spectres du carré et du triangle, l’encombrement spectral.</li><li>Reconnaître une nature de filtrage et calculer T₀.</li></ul></div>`,frame:natures}]};

/* paillasse : choisir un filtre pour isoler une composante */
const FC=[.5,1.5,2.5,3.5,4.5,6];
const DEF2={title:'Choisir un filtre pour isoler une composante',kick:'Paillasse virtuelle : spectre et filtrage',
mission(){const k=PICK(['fond','dc','h3','alt']);return{k,f1:PICK([100,200,500,1000]),U0:PICK([1,1.5,2])}},
objs(){return[]},
init(){return{nat:'',c1:1,c2:2,ans:{}}},
missionHTML:M=>{const goal={fond:'ne garder que le <b>fondamental</b> (fabriquer une sinusoïde à partir d’un carré)',dc:'ne garder que la <b>composante continue</b> (valeur moyenne)',h3:'ne garder que l’<b>harmonique de rang 3</b> (multiplicateur de fréquence)',alt:'supprimer la <b>composante continue</b> et garder toute la composante alternative'}[M.k];return`<p><b>Mission :</b> un signal carré de fréquence f₁ = ${M.f1} Hz et de valeur moyenne ${fr(M.U0,1)} V entre dans un filtre idéal. On veut ${goal}.</p><ol><li>Choisis la nature du filtre.</li><li>Choisis sa (ou ses) fréquence(s) de coupure, en multiples de f₁.</li><li>Observe le spectre de sortie et valide.</li></ol>`},
draw(S,M){const L=[[0,M.U0]];for(let n=1;n<=9;n+=2)L.push([n,6/(n*Math.PI)]);const pass=f=>{const a=FC[S.c1],b=FC[S.c2];if(S.nat==='pb')return f<a;if(S.nat==='ph')return f>a;if(S.nat==='bp')return f>Math.min(a,b)&&f<Math.max(a,b);return true};
  let s=T(150,30,'spectre d’entrée',{s:15,b:1})+T(450,30,'spectre de sortie',{s:15,b:1});s+=BK.spec(40,50,230,220,L,10,2.2,1,{tx:[0,1,3,5,7,9],xl:'f (en f₁)'})+BK.spec(330,50,230,220,L.filter(q=>pass(q[0])),10,2.2,1,{tx:[0,1,3,5,7,9],xl:'f (en f₁)',c:C2});
  if(S.nat){const X=f=>330+f/10*230;const a=FC[S.c1],b=FC[S.c2];[a].concat(S.nat==='bp'?[b]:[]).forEach(f=>{s+=`<line x1="${X(f)}" y1="50" x2="${X(f)}" y2="270" style="stroke:${C3};stroke-width:2;stroke-dasharray:6 4"/>`})}
  const nm={'':'aucun filtre',pb:'passe-bas',ph:'passe-haut',bp:'passe-bande'}[S.nat];s+=`<rect x="40" y="320" width="520" height="80" rx="12" style="fill:var(--soft)"/>`+T(60,352,'filtre : '+nm,{s:16,b:1,a:'start'})+(S.nat?T(60,382,'f_{c} = '+FC[S.c1]+' f₁'+(S.nat==='bp'?' et '+FC[S.c2]+' f₁':''),{s:15,a:'start'}):'');return s},
controls(S){return[{label:'Nature',items:[{t:'Passe-bas',a:'pb'},{t:'Passe-haut',a:'ph'},{t:'Passe-bande',a:'bp'}]},{label:'Fréquence de coupure 1',items:FC.map((f,i)=>({t:fr(f,1)+' f₁',a:'a'+i}))},{label:'Fréquence de coupure 2 (passe-bande)',items:FC.map((f,i)=>({t:fr(f,1)+' f₁',a:'b'+i}))},{label:'Validation',items:[{t:'Valider le filtre',a:'ok'}]}]},
act(a,S,M,E){if(['pb','ph','bp'].includes(a)){S.nat=a;return true}if(a[0]==='a'){S.c1=+a.slice(1);return true}if(a[0]==='b'){S.c2=+a.slice(1);return true}
  if(a==='ok'){if(!S.nat)return E.err('Choisis d’abord une nature de filtre.','nat');const L=[0,1,3,5,7,9];const pass=f=>{const x=FC[S.c1],y=FC[S.c2];if(S.nat==='pb')return f<x;if(S.nat==='ph')return f>x;return f>Math.min(x,y)&&f<Math.max(x,y)};const kept=L.filter(pass);
   const want={fond:[1],dc:[0],h3:[3],alt:[1,3,5,7,9]}[M.k];const ok=kept.length===want.length&&kept.every((x,i)=>x===want[i]);S.ans.ok=ok;return ok?E.ok('Filtre correct : la sortie ne contient que '+(M.k==='dc'?'la valeur moyenne.':M.k==='alt'?'la composante alternative.':'la composante voulue, à '+want[0]*M.f1+' Hz.')):E.err('La sortie contient : '+(kept.length?kept.map(x=>x?x+' f₁':'0 Hz').join(', '):'rien')+'.','filtre')}},
hint(S,M){return {fond:'Un passe-bas garderait aussi la valeur moyenne : il faut un passe-bande autour de f₁.',dc:'Passe-bas coupant sous f₁.',h3:'Passe-bande entre 2,5 f₁ et 3,5 f₁.',alt:'Passe-haut coupant sous f₁.'}[M.k]},
bilan(S,M){return{items:[[!!S.ans.ok,'Composante isolée','']],html:'<p class="small">Un filtre réel n’est pas idéal : les composantes proches de la coupure sont seulement atténuées (chapitres 7 et 8).</p>'}},
demo:[['f',(S,M,B)=>{({fond:()=>{B.act('bp');B.act('a0');B.act('b1')},dc:()=>{B.act('pb');B.act('a0')},h3:()=>{B.act('bp');B.act('a2');B.act('b3')},alt:()=>{B.act('ph');B.act('a0')}})[M.k]();B.act('ok')}]]};

window.CHAP={num:4,level:'bts',drill:'bts-c04',chip:'4',theme:'ondes',themeName:'BTS Ciel',title:'Représentations fréquentielles de signaux, systèmes filtrants',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {...STL.tab(G2,'fourier'),slides:STL.sl(G2,'fourier').map(s=>({...s,frame:(g=>p=>f1(g(p)))(s.frame)}))},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 STL.tab(G2,'paillasse',{label:'Manipuler : synthèse de Fourier 🖐'}),
 {id:'filtrer',label:'Manipuler : filtrer un spectre 🖐',type:'manip',def:DEF2}]};
}
