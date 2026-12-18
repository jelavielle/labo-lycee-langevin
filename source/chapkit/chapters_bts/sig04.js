{
/* BTS Ciel · Ondes et signaux · Chapitre 4 · Numérisation et filtrage numérique */
//@include btskit.js
function ech(p,f=1,fe=8,o={}){const X=t=>70+t/2*460,Y=u=>200-u*110;let s=plot(70,60,460,280,[0,2],[-1.3,1.3],[{pts:Array.from({length:801},(_,i)=>[i/400,Math.sin(2*Math.PI*f*i/400)]),c:MUT,w:1.5}],o.xl||'t (ms)','u',{tx:[0,1,2],ty:[-1,0,1]});
  const n=Math.floor(2*fe),k=Math.round(n*ease(seg(p,0,.6)));for(let i=0;i<=k;i++){const t=i/fe,u=Math.sin(2*Math.PI*f*t);s+=`<line x1="${X(t)}" y1="${Y(0)}" x2="${X(t)}" y2="${Y(u)}" style="stroke:${ACC};stroke-width:2"/><circle cx="${X(t)}" cy="${Y(u)}" r="5" style="fill:${ACC}"/>`}
  if(o.alias&&p>.65&&!o.nt){const fa=Math.abs(f-Math.round(f/fe)*fe);s+=`<path d="${Array.from({length:401},(_,i)=>(i?'L':'M')+X(i/200).toFixed(1)+' '+Y(Math.sin(2*Math.PI*(f>fe/2?-1:1)*fa*i/200)).toFixed(1)).join('')}" style="fill:none;stroke:${C3};stroke-width:2.5;stroke-dasharray:7 5"/>`+T(300,385,'repliement : on reconstruit un signal de '+fr(fa,2)+' kHz au lieu de '+fr(f,2)+' kHz',{s:15,b:1,c:C3})}
  else if(p>.7&&!o.nt)s+=T(300,385,'f_{e} = '+fr(fe,0)+' kHz : '+fr(fe/f,1)+' échantillons par période',{s:16,b:1,c:AI});if(o.alias&&o.nt){const fa=Math.abs(f-Math.round(f/fe)*fe);s+=`<path d="${Array.from({length:401},(_,i)=>(i?'L':'M')+X(i/200).toFixed(1)+' '+Y(Math.sin(-2*Math.PI*fa*i/200)).toFixed(1)).join('')}" style="fill:none;stroke:${C3};stroke-width:2.5;stroke-dasharray:7 5"/>`}
  if(p>.3)s+=T(300,40,'T_{e} = 1 ÷ f_{e}',{s:16,b:1});return s}
function quant(p,n=3){const N=2**n,q=3.3/N;let s=plot(80,60,440,280,[0,1],[0,3.3],[{pts:Array.from({length:201},(_,i)=>[i/200,1.65+1.4*Math.sin(2*Math.PI*i/200)]),c:MUT,w:1.5}],'t','u (V)',{ty:[0,1,2,3]});const X=t=>80+t*440,Y=u=>340-u/3.3*280;
  for(let k=1;k<N;k++)s+=`<line x1="80" y1="${Y(k*q)}" x2="520" y2="${Y(k*q)}" style="stroke:var(--line);stroke-dasharray:3 4"/>`;let d='';const m=Math.round(24*ease(seg(p,0,.6)));for(let i=0;i<=m;i++){const t=i/24,u=1.65+1.4*Math.sin(2*Math.PI*t),c=Math.min(N-1,Math.floor(u/q));d+=(i?'L':'M')+X(t)+' '+Y(c*q)+'H'+X(Math.min(1,t+1/24))}s+=`<path d="${d}" style="fill:none;stroke:${ACC};stroke-width:3"/>`;
  if(p>.7)s+=T(300,40,n+' bits : '+N+' niveaux ; q = 3,3 V ÷ '+N+' = '+eng(q,'V'),{s:16,b:1,c:AI});if(p>.85)s+=T(300,390,'erreur de quantification au plus égale à q',{s:15,b:1});return s}
function chaineN(p){return BK.chain([['capteur','analogique'],['filtre','anti-repliement'],['échantillonneur','f_{e}'],['CAN','n bits'],['traitement','numérique']],160,p,100,14)+(p>.8?T(300,290,'débit = f_{e} × n × nombre de voies (bit/s)',{s:17,b:1,c:AI}):'')}
function moy(p,N=5){const raw=Array.from({length:60},(_,i)=>[i,2+.8*Math.sin(i/9)+(Math.sin(i*12.9898)*43758.5453%1-.5)*.9]);const f=raw.map((q,i)=>[i,raw.slice(Math.max(0,i-N+1),i+1).reduce((a,b)=>a+b[1],0)/Math.min(i+1,N)]);
  let s=plot(70,60,460,260,[0,59],[0,4],[{pts:raw,dots:1,c:MUT},...(p>.35?[{pts:f.slice(0,Math.round(60*ease(seg(p,.35,.85)))),c:ACC}]:[])],'n (échantillon)','x, y',{tx:[0,20,40],ty:[0,1,2,3,4]});
  return s+(p>.8?T(300,375,'moyenne glissante sur '+N+' échantillons : y[n] = (x[n] + … + x[n−'+(N-1)+']) ÷ '+N,{s:15,b:1,c:AI}):'')}
const SL=[
 {title:'Du signal analogique au nombre',dur:12,html:`<p>Un microcontrôleur ne traite que des nombres. La <b>numérisation</b> d’un signal comporte deux opérations : l’<b>échantillonnage</b> (on prélève des valeurs à intervalles réguliers T<sub>e</sub>) et la <b>quantification</b> (chaque valeur est codée sur n bits).</p>`,frame:chaineN},
 {title:'L’échantillonnage',dur:12,html:`<p>On prélève une valeur toutes les T<sub>e</sub> secondes : f<sub>e</sub> = 1 ÷ T<sub>e</sub> est la <b>fréquence d’échantillonnage</b>.</p><p>Plus f<sub>e</sub> est élevée, plus le signal est fidèlement décrit, mais plus il y a de données.</p>`,frame:p=>ech(p)},
 {title:'Le critère de Shannon',dur:13,html:`<p>Pour pouvoir reconstruire un signal, il faut :</p><p class="f">f_{e} > 2 f_{max}</p><p>f<sub>max</sub> est la plus grande fréquence contenue dans le signal (le dernier harmonique significatif).</p><p class="small">CD audio : f<sub>max</sub> = 20 kHz, f<sub>e</sub> = 44,1 kHz.</p>`,frame:p=>ech(p,1,2.5)},
 {title:'Le repliement de spectre',dur:13,html:`<p>Si le critère n’est pas respecté, des fréquences élevées apparaissent comme de <b>fausses basses fréquences</b> : c’est le <b>repliement</b>.</p><p>On place donc avant le CAN un <b>filtre anti-repliement</b> (passe-bas) qui supprime ce qui dépasse f<sub>e</sub> ÷ 2.</p>`,frame:p=>ech(p,1.8,2,{alias:1})},
 {title:'La quantification',dur:12,html:`<p>Un CAN de n bits sur une pleine échelle E<sub>PE</sub> code 2<sup>n</sup> niveaux. Le <b>quantum</b> est :</p><p class="f">q = \\frac{E_{PE}}{2ⁿ}</p><p>C’est la résolution en tension de la conversion.</p>`,frame:p=>quant(p,3)},
 {title:'Plus de bits',dur:9,html:`<p>Avec 8 bits, 256 niveaux : la marche d’escalier épouse le signal. Une carte type Arduino a un CAN 10 bits, un ESP32 12 bits.</p>`,frame:p=>quant(p,6)},
 {title:'Le débit',dur:11,html:`<p>Un flux numérisé produit :</p><p class="f">D = f_{e} × n × N_{voies}</p><p>en bit/s. Exemple : audio stéréo 44,1 kHz, 16 bits → 1,41 Mbit/s, d’où l’intérêt de la compression.</p>`,frame:chaineN},
 {title:'Filtrer numériquement',dur:13,html:`<p>Un filtre numérique est un calcul sur les échantillons. La <b>moyenne glissante</b> lisse le bruit :</p><p class="f">y[n] = \\frac{1}{N} Σ x[n − k]</p><p>Le filtre récursif y[n] = a y[n−1] + (1 − a) x[n] imite un passe-bas RC avec très peu de mémoire.</p>`,frame:p=>moy(p)}];

const EXO={vars:()=>({fm:PICK([3.4,8,15,20]),n:PICK([8,10,12,16]),E:PICK([3.3,5]),fe:PICK([8,16,44.1,48]),v:PICK([1,2]),f:PICK([6,7,9])}),stages:[
 {title:'Fréquence minimale',kind:'num',html:v=>`<p>Un signal contient des fréquences jusqu’à ${fr(v.fm,1)} kHz.</p>`,q:'Fréquence d’échantillonnage minimale (en kHz) ?',u:'kHz',a:v=>2*v.fm,tol:.01,hints:['Shannon : f_e > 2 f_max.'],frame:p=>ech(1)},
 {title:'Quantum',kind:'num',html:v=>`<p>CAN ${v.n} bits, pleine échelle ${fr(v.E,1)} V.</p>`,q:'Quantum (en mV) ?',u:'mV',a:v=>v.E/2**v.n*1000,tol:.01,hints:['q = E / 2ⁿ.'],frame:p=>quant(1,3)},
 {title:'Débit',kind:'num',html:v=>`<p>f<sub>e</sub> = ${fr(v.fe,1)} kHz ; ${v.n} bits ; ${v.v} voie(s).</p>`,q:'Débit (en kbit/s) ?',u:'kbit/s',a:v=>v.fe*v.n*v.v,tol:.01,hints:['D = f_e × n × voies ; kHz × bit = kbit/s.'],frame:chaineN},
 {title:'Repliement',kind:'num',html:v=>`<p>Un signal de ${v.f} kHz est échantillonné à 10 kHz, sans filtre anti-repliement.</p>`,q:'Fréquence apparente après reconstruction (en kHz) ?',u:'kHz',a:v=>10-v.f,tol:.01,hints:['f > f_e / 2 : la fréquence apparente vaut |f − f_e|.'],frame:p=>ech(1,1.8,2,{alias:1})},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Appliquer le critère de Shannon.</li><li>Calculer un quantum et un débit.</li><li>Expliquer le repliement et le filtre anti-repliement.</li></ul></div><p>Dans <b>Manipuler</b>, numérise un capteur de vibrations.</p>`,frame:p=>moy(1)}]};

/* paillasse : choisir fe et n pour un capteur de vibrations */
const FE=[200,500,1000,2000,5000,10000],NB=[8,10,12,16];
const DEF={title:'Numériser un capteur de vibrations',kick:'Paillasse virtuelle · échantillonnage et quantification',
mission(){for(;;){const M={fm:PICK([180,350,700,1500]),res:PICK([2,5,10]),dmax:PICK([20,40,80])};if(FE.some(fe=>NB.some(n=>fe>2*M.fm&&3.3/2**n*1000<=M.res&&fe*n/1000<=M.dmax)))return M}},
objs(){return[]},
init(){return{i:0,j:0,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un accéléromètre (sortie 0 – 3,3 V) surveille une machine. Le signal contient des fréquences jusqu’à <b>${M.fm} Hz</b>. On veut une résolution d’au moins <b>${M.res} mV</b> et un débit inférieur à <b>${M.dmax} kbit/s</b> (liaison sans fil).</p><ol><li>Choisis f<sub>e</sub> et le nombre de bits.</li><li>Calcule le débit.</li><li>Valide la combinaison respectant les trois contraintes avec le <b>plus petit débit</b>.</li></ol>`,
draw(S,M){const fe=FE[S.i],n=NB[S.j],f=M.fm/1000,q=3.3/2**n*1000;let s=`<g transform="translate(0,-20) scale(1,.85)">${ech(.99,1,fe/M.fm,{alias:fe<=2*M.fm,nt:1,xl:'t (en périodes du signal)'})}</g>`;
  s+=`<rect x="20" y="335" width="560" height="75" rx="12" style="fill:var(--soft)"/>`+T(40,363,'f_{e} = '+eng(fe,'Hz',2)+'   ·   '+n+' bits   ·   q = '+fr(q,2)+' mV',{s:15,b:1,a:'start'})+T(40,393,fe>2*M.fm?'Shannon respecté':'repliement !',{s:15,b:1,a:'start',c:fe>2*M.fm?AI:C3});return s},
controls(){return[{label:'Fréquence d’échantillonnage',items:[{t:'f_e −',a:'i-'},{t:'f_e +',a:'i+'}]},{label:'Résolution du CAN',items:NB.map((n,j)=>({t:n+' bits',a:'j'+j}))},{label:'Débit',items:[{inp:'d',ph:'D =',u:'kbit/s'},{t:'Vérifier',a:'calc'},{t:'Valider',a:'ok'}]}]},
act(a,S,M,E){if(a==='i-'||a==='i+'){S.i=Math.max(0,Math.min(FE.length-1,S.i+(a==='i+'?1:-1)));S.ans.d=false;return true}if(a[0]==='j'){S.j=+a.slice(1);S.ans.d=false;return true}
  const D=FE[S.i]*NB[S.j]/1000;
  if(a==='calc'){const x=E.inp('d');S.ans.d=E.cmp(x,D,Math.abs(x-D)<=.01*D);return S.ans.d?E.ok('D = '+fr(D,1)+' kbit/s.'):E.err('D = f_e × n, en bit/s, puis ÷ 1 000.','d')}
  if(a==='ok'){if(!S.ans.d)return E.err('Calcule le débit pour ce réglage.','calc');if(FE[S.i]<=2*M.fm)return E.err('Shannon n’est pas respecté : f_e doit dépasser 2 × '+M.fm+' Hz.','sh');if(3.3/2**NB[S.j]*1000>M.res)return E.err('Résolution insuffisante : augmente le nombre de bits.','res');if(D>M.dmax)return E.err('Débit trop élevé pour la liaison.','deb');
   let best=null;FE.forEach(fe=>NB.forEach(n=>{if(fe>2*M.fm&&3.3/2**n*1000<=M.res&&fe*n/1000<=M.dmax&&(!best||fe*n<best))best=fe*n}));S.ans.ok=Math.abs(FE[S.i]*NB[S.j]-best)<1e-9;return S.ans.ok?E.ok('Réglage optimal : '+fr(D,1)+' kbit/s.'):E.err('Les contraintes sont respectées, mais un réglage plus économe en débit existe.','opt')}},
hint(S,M){return 'Prends la plus petite f_e supérieure à '+2*M.fm+' Hz et le plus petit nombre de bits donnant q ≤ '+M.res+' mV.'},
bilan(S,M){return{items:[[!!S.ans.d,'Débit calculé',''],[!!S.ans.ok,'Réglage optimal','']],html:'<p class="small">En pratique on prend f<sub>e</sub> de 2,5 à 10 fois f<sub>max</sub>, car le filtre anti-repliement n’est pas parfait.</p>'}},
demo:[['f',(S,M,B)=>{let best=null;FE.forEach((fe,i)=>NB.forEach((n,j)=>{if(fe>2*M.fm&&3.3/2**n*1000<=M.res&&fe*n/1000<=M.dmax&&(!best||fe*n<best.v))best={i,j,v:fe*n}}));if(!best){B.act('calc');return}while(B.S.i<best.i)B.act('i+');B.act('j'+best.j);B.input('d',fr(best.v/1000,2));B.act('calc');B.act('ok')}]]};

window.CHAP={num:4,level:'bts',fam:'sig',drill:'bts-sig04',chip:'4',theme:'ondes',themeName:'BTS Ciel · Ondes et signaux',title:'Numérisation et filtrage numérique',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'shannon',label:'Échantillonner trop lentement',type:'slides',kick:'Animation',slides:[{title:'f_e = 8 f',dur:7,html:'<p>Beaucoup d’échantillons par période : la sinusoïde est bien décrite.</p>',frame:p=>ech(p,1,8)},{title:'f_e = 2,5 f',dur:7,html:'<p>Juste au-dessus du critère de Shannon.</p>',frame:p=>ech(p,1,2.5)},{title:'f_e = 1,25 f',dur:8,html:'<p>Critère non respecté : les échantillons décrivent une fausse sinusoïde lente.</p>',frame:p=>ech(p,1.6,2,{alias:1})}]},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
