{
/* Seconde · Chapitre 7 · Compter et transformer la matière */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const sub=s=>s.replace(/(\d+)/g,m=>m.replace(/\d/g,c=>'₀₁₂₃₄₅₆₇₈₉'[c]));
const CO={C:'#444',H:'#fff',O:'var(--mouvement)',N:'#3f6fd8',Cl:'var(--matiere)',Fe:'#b0703a',Na:'#8a5cc2',Cu:'#c77a3a',S:'#e3c33a',Al:'#9aa'};
const at=(x,y,e,r=11)=>`<circle cx="${x}" cy="${y}" r="${r}" style="fill:${CO[e]||'#bbb'};stroke:var(--ink);stroke-width:1"/>`;
/* 1. la mole : paquets */
function mole(p){let s='';const k=Math.floor(ease(seg(p,0,.6))*24);for(let i=0;i<24;i++){if(i>=k)break;const x=70+(i%8)*34,y=90+Math.floor(i/8)*34;s+=at(x,y,'C',10)}s+=`<rect x="50" y="70" width="280" height="110" rx="10" style="fill:none;stroke:var(--acc);stroke-width:2;stroke-dasharray:6 4"/>`+T(190,205,'une mole = 6,02 × 10²³ entités',{s:15,b:1,c:'var(--acc-ink)'});
  s+=`<rect x="400" y="80" width="140" height="70" rx="10" style="fill:#444"/>`+T(470,122,'12,0 g de C',{s:15,b:1,c:'#fff'});if(p>.6)s+=T(300,280,'n = N / N_{A}',{s:24,b:1})+T(300,315,'N_{A} = 6,02 × 10²³ mol⁻¹',{s:15});return s}
/* 2. masse d’une molécule */
function masseMol(p){let s='';s+=at(250,180,'O',22)+at(200,215,'H',14)+at(300,215,'H',14);if(p>.3)s+=T(300,90,'m(H₂O) = 2 m(H) + m(O)',{s:20,b:1});if(p>.55)s+=T(300,280,'≈ 2 × 1 × m_{N} + 16 × m_{N} = 18 m_{N}',{s:17});if(p>.8)s+=T(300,320,'= 18 × 1,67 × 10⁻²⁷ kg ≈ 3,0 × 10⁻²⁶ kg',{s:17,b:1,c:'var(--acc-ink)'});return s}
/* 3. compter dans un échantillon */
function compter(p){let s=`<rect x="80" y="250" width="200" height="40" rx="6" style="fill:#333"/><rect x="100" y="258" width="110" height="24" rx="3" style="fill:#111"/>`+T(155,276,'18,0 g',{s:14,b:1,c:'#7fffb0'})+`<path d="M130 170 L130 245 L230 245 L230 170" style="fill:#cfe3f3;stroke:var(--ink);stroke-width:2"/>`;
  if(p>.3)s+=T(440,110,'N = m / m_{entité}',{s:20,b:1});if(p>.5)s+=T(440,150,'N = 18,0 × 10⁻³ ÷ (3,0 × 10⁻²⁶)',{s:14});if(p>.65)s+=T(440,180,'N ≈ 6,0 × 10²³ molécules',{s:15,b:1});if(p>.85)s+=T(440,230,'n = N / N_{A} ≈ 1,0 mol',{s:18,b:1,c:'var(--acc-ink)'});return s}
/* 4. états et changements */
function etats(p){const P=[[120,'solide'],[300,'liquide'],[480,'gaz']];let s='';const t=p*6;P.forEach(([x,n],i)=>{s+=`<rect x="${x-70}" y="90" width="140" height="140" rx="10" style="fill:#f4f8fc;stroke:var(--ink);stroke-width:2"/>`+T(x,255,n,{s:15,b:1});for(let j=0;j<16;j++){let px,py;if(i===0){px=x-45+(j%4)*30+2*Math.sin(t*20+j);py=110+Math.floor(j/4)*30}else if(i===1){px=x-50+(((j*37+t*30*(1+j%3)*(j%2?1:-1))%100)+100)%100;py=140+(((j*29+t*25*(j%3?1:-1))%80)+80)%80}else{if(j>7)continue;px=x-60+((j*53+t*90*(j%2?1:-1))%120+120)%120;py=100+((j*71+t*70)%120+120)%120}s+=`<circle cx="${px}" cy="${py}" r="7" style="fill:var(--acc)"/>`}});
  if(p>.4)s+=arrow(195,150,225,150,'var(--mouvement)')+T(210,135,'fusion',{s:11,b:1})+arrow(375,150,405,150,'var(--mouvement)')+T(390,135,'vaporisation',{s:11,b:1});if(p>.6)s+=arrow(225,190,195,190,'var(--acc)')+T(210,210,'solidification',{s:10})+arrow(405,190,375,190,'var(--acc)')+T(390,210,'liquéfaction',{s:10});
  if(p>.8)s+=T(300,320,'apporter de l’énergie : endothermique (→)',{s:14,b:1,c:'var(--mouvement)'})+T(300,345,'libérer de l’énergie : exothermique (←)',{s:14,b:1,c:'var(--acc-ink)'});return s}
/* 5. énergie de changement d’état */
function energie(p){const pts=[];for(let i=0;i<=100*p;i++){const q=i/100*1200;let th=q<40?-20+q/2:q<374?0:(q-374)/4.18;pts.push([q,Math.min(100,th)])}const Pl=plot(80,40,460,280,[0,1200],[-25,110],[{pts,c:'var(--energie)',w:3}],'énergie reçue (kJ) pour 1 kg','θ (°C)',{tx:[0,300,600,900,1200],ty:[-20,0,20,40,60,80,100]});let s=Pl.svg;
  if(p>.35)s+=`<line x1="${Pl.X(40)}" x2="${Pl.X(374)}" y1="${Pl.Y(8)}" y2="${Pl.Y(8)}" style="stroke:var(--acc);stroke-width:2"/>`+T(Pl.X(207),Pl.Y(8)-10,'fusion : E = m × L = 334 kJ',{s:13,b:1,c:'var(--acc-ink)'});return s}
/* 6. ajuster une équation */
function ajuster(p){const st=Math.min(3,Math.floor(p*4.3));const c=[[1,1,1,1],[1,1,1,2],[1,2,1,2],[1,2,1,2]][st];let s='';const show=(n,f)=>(n>1?n+' ':'')+f;s+=T(300,80,show(c[0],'CH₄')+' + '+show(c[1],'O₂')+' → '+show(c[2],'CO₂')+' + '+show(c[3],'H₂O'),{s:26,b:1});
  const L={C:c[0],H:4*c[0],O:2*c[1]},R={C:c[2],H:2*c[3],O:2*c[2]+c[3]};['C','H','O'].forEach((e,i)=>{const ok=L[e]===R[e];s+=T(150,160+i*40,e+' : '+L[e],{s:17,b:1})+T(450,160+i*40,e+' : '+R[e],{s:17,b:1,c:ok?'var(--matiere)':'var(--mouvement)'})+T(300,160+i*40,ok?'=':'≠',{s:20,b:1,c:ok?'var(--matiere)':'var(--mouvement)'})});
  s+=T(150,130,'réactifs',{s:13,c:'var(--mut)'})+T(450,130,'produits',{s:13,c:'var(--mut)'});s+=T(300,330,['équation non ajustée','on équilibre H : 2 H₂O','on équilibre O : 2 O₂','équation ajustée : les atomes se conservent'][st],{s:16,b:1,c:'var(--acc-ink)'});return s}
/* 7. réactif limitant */
function limitant(p,nA=4,nB=3){let s='';const k=Math.min(nA,nB);const done=Math.floor(ease(seg(p,.3,.8))*k+.001);
  for(let i=0;i<nA;i++){if(i<done)continue;s+=at(90+i*45,120,'C',13)}for(let i=0;i<nB;i++){if(i<done)continue;s+=at(80+i*45,200,'O',11)+at(100+i*45,200,'O',11)}
  s+=T(55,125,'C',{s:14,b:1,a:'end'})+T(55,205,'O₂',{s:14,b:1,a:'end'});for(let i=0;i<done;i++)s+=at(410+(i%3)*70,140+Math.floor(i/3)*60,'C',12)+at(392+(i%3)*70,140+Math.floor(i/3)*60,'O',9)+at(428+(i%3)*70,140+Math.floor(i/3)*60,'O',9);
  s+=T(470,100,'CO₂ formé',{s:13,c:'var(--mut)'})+T(300,40,'C + O₂ → CO₂ : '+nA+' C et '+nB+' O₂',{s:18,b:1});if(p>.85)s+=T(300,300,(nA<nB?'le carbone':'le dioxygène')+' est épuisé : réactif limitant',{s:16,b:1,c:'var(--acc-ink)'})+T(300,326,'il reste '+Math.abs(nA-nB)+(nA<nB?' O₂':' C')+' en excès',{s:14});return s}

const SL_C=[
 {title:'Compter par paquets : la mole',dur:10,html:`<p>Une <b>mole</b> est un paquet de 6,02 × 10²³ entités (nombre d’Avogadro N<sub>A</sub>).</p><p class="f">n = \\frac{N}{N_{A}}</p><p>n : quantité de matière en mol ; N : nombre d’entités.</p>`,frame:mole},
 {title:'La masse d’une entité',dur:10,html:`<p>La masse d’une molécule est la somme des masses de ses atomes. La masse d’un atome vaut environ A × m<sub>N</sub>, avec m<sub>N</sub> = 1,67 × 10⁻²⁷ kg.</p>`,frame:masseMol},
 {title:'Nombre d’entités dans un échantillon',dur:10,html:`<p class="f">N = \\frac{m_{échantillon}}{m_{entité}}</p><p>puis n = N / N<sub>A</sub>.</p>`,frame:compter},
 {title:'Les changements d’état',dur:11,html:`<p>Une transformation physique change l’état, pas l’espèce : H₂O(s) → H₂O(l).</p><ul><li>fusion, vaporisation, sublimation : <b>endothermiques</b> (absorbent de l’énergie) ;</li><li>solidification, liquéfaction, condensation : <b>exothermiques</b>.</li></ul>`,frame:etats},
 {title:'L’énergie de changement d’état',dur:10,html:`<p class="f">E = m × L</p><p>E en J, m en kg, L énergie massique de changement d’état en J/kg. L<sub>fusion</sub>(eau) = 334 kJ/kg. Pendant le changement d’état d’un corps pur, la température reste constante.</p>`,frame:energie},
 {title:'Ajuster une équation de réaction',dur:12,html:`<p>Une transformation chimique est modélisée par une équation : réactifs → produits. Les <b>atomes se conservent</b> : on ajuste avec des nombres stœchiométriques.</p><p class="small">Une espèce spectatrice (le diazote de l’air) n’apparaît pas.</p>`,frame:ajuster},
 {title:'Le réactif limitant',dur:10,html:`<p>Le réactif <b>limitant</b> est celui qui est entièrement consommé : il arrête la transformation. L’autre est en excès.</p>`,frame:p=>limitant(p)}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>({N:PICK([1.2,3.0,4.5,9.03])*1e23,m:PICK([9,18,36,54]),mL:PICK([.25,.5,2]),n1:PICK([2,3,5]),n2:PICK([2,4,8,12])}),stages:[
 {title:'Quantité de matière',kind:'num',html:v=>`<p>Un échantillon contient N = ${fr(v.N/1e23,2)} × 10²³ atomes de fer. N<sub>A</sub> = 6,02 × 10²³ mol⁻¹.</p>`,q:'Calcule n.',u:'mol',a:v=>v.N/6.02e23,tol:.02,hints:['n = N / N<sub>A</sub>.'],frame:mole},
 {title:'Masse d’une molécule d’eau',kind:'num',html:`<p>m(H) ≈ 1,67 × 10⁻²⁷ kg ; m(O) ≈ 16 × 1,67 × 10⁻²⁷ kg.</p>`,q:'Masse d’une molécule H₂O (écris par exemple 3,0×10^-26) ?',u:'kg',a:18*1.67e-27,tol:.02,hints:['m(H₂O) = 2 m(H) + m(O).'],frame:masseMol},
 {title:'Nombre de molécules',kind:'num',html:v=>`<p>Un verre contient ${v.m} g d’eau ; m(H₂O) = 3,01 × 10⁻²⁶ kg.</p>`,q:'Combien de molécules (écris par exemple 6,0×10^23) ?',a:v=>v.m/1000/3.01e-26,tol:.02,hints:['N = m / m<sub>entité</sub>, avec m en kg.'],frame:compter},
 {title:'Énergie de fusion',kind:'num',html:v=>`<p>On fait fondre ${fr(v.mL,2)} kg de glace à 0 °C. L<sub>fusion</sub> = 334 kJ/kg.</p>`,q:'Énergie à apporter, en kJ ?',u:'kJ',a:v=>v.mL*334,tol:.01,hints:['E = m × L.'],frame:energie},
 {title:'Réactif limitant',kind:'choice',html:v=>`<p>C + O₂ → CO₂. On mélange ${v.n1} mol de carbone et ${v.n2} mol de dioxygène.</p>`,q:'Quel est le réactif limitant ?',opts:['le carbone','le dioxygène','aucun : mélange stœchiométrique'],a:v=>v.n1<v.n2?0:v.n1>v.n2?1:2,hints:['1 mol de C réagit avec 1 mol de O₂.'],frame:p=>limitant(p?1:.5)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Utiliser la mole : n = N / N<sub>A</sub>.</li><li>Calculer une énergie de changement d’état.</li><li>Ajuster une équation et trouver le réactif limitant.</li></ul></div><p>Dans <b>Manipuler</b>, ajuste toi-même des équations.</p>`,frame:ajuster}]};

/* paillasse : ajuster des équations */
const EQS=[{r:[['CH4',{C:1,H:4}],['O2',{O:2}]],p:[['CO2',{C:1,O:2}],['H2O',{H:2,O:1}]],sol:[1,2,1,2]},{r:[['H2',{H:2}],['O2',{O:2}]],p:[['H2O',{H:2,O:1}]],sol:[2,1,2]},{r:[['Fe',{Fe:1}],['O2',{O:2}]],p:[['Fe2O3',{Fe:2,O:3}]],sol:[4,3,2]},{r:[['C3H8',{C:3,H:8}],['O2',{O:2}]],p:[['CO2',{C:1,O:2}],['H2O',{H:2,O:1}]],sol:[1,5,3,4]},{r:[['Al',{Al:1}],['O2',{O:2}]],p:[['Al2O3',{Al:2,O:3}]],sol:[4,3,2]},{r:[['N2',{N:2}],['H2',{H:2}]],p:[['NH3',{N:1,H:3}]],sol:[1,3,2]},{r:[['Na',{Na:1}],['Cl2',{Cl:2}]],p:[['NaCl',{Na:1,Cl:1}]],sol:[2,1,2]},{r:[['C2H6O',{C:2,H:6,O:1}],['O2',{O:2}]],p:[['CO2',{C:1,O:2}],['H2O',{H:2,O:1}]],sol:[1,3,2,3]}];
const DEF={title:'Ajuster des équations de réaction',kick:'Paillasse virtuelle : conservation des atomes',
mission(){const L=[...EQS.keys()].sort(()=>Math.random()-.5).slice(0,3);return{L}},
init(){return{i:0,c:null,done:0}},
missionHTML:M=>`<p><b>Mission :</b> ajuste les trois équations avec les plus petits nombres stœchiométriques entiers, de sorte que chaque élément soit présent en même nombre à gauche et à droite.</p>`,
objs(){return[]},
eq(S,M){return EQS[M.L[Math.min(S.i,2)]]},
cnt(S,M){const q=DEF.eq(S,M);const L={},R={};q.r.forEach(([f,c],j)=>{for(const e in c)L[e]=(L[e]||0)+c[e]*S.c[j]});q.p.forEach(([f,c],j)=>{for(const e in c)R[e]=(R[e]||0)+c[e]*S.c[q.r.length+j]});return[L,R]},
draw(S,M,E){const q=DEF.eq(S,M);if(!S.c)S.c=q.sol.map(()=>1);const sp=[...q.r,...q.p];const n=sp.length;let s='';const W=560/n;sp.forEach(([f],j)=>{const x=20+W*j+W/2;s+=T(x,110,(S.c[j]>1?S.c[j]+' ':'')+sub(f),{s:24,b:1});if(j<n-1)s+=T(20+W*(j+1),110,j===q.r.length-1?'→':'+',{s:24,b:1})});
  const [L,R]=DEF.cnt(S,M);Object.keys({...L,...R}).forEach((e,i)=>{const ok=L[e]===R[e];s+=T(160,190+i*40,e+' : '+(L[e]||0),{s:17,b:1})+T(300,190+i*40,ok?'=':'≠',{s:20,b:1,c:ok?'var(--matiere)':'var(--mouvement)'})+T(440,190+i*40,e+' : '+(R[e]||0),{s:17,b:1})});
  s+=T(300,40,'équation '+(Math.min(S.i,2)+1)+' / 3',{s:13,c:'var(--mut)'});if(S.i>=3)s+=T(300,380,'les trois équations sont ajustées !',{s:16,b:1,c:'var(--matiere)'});return s},
controls(S,M){const q=DEF.eq(S,M);const sp=[...q.r,...q.p];return[{label:'Nombres stœchiométriques',items:sp.flatMap(([f],j)=>[{t:'+ '+sub(f),a:'p'+j},{t:'− '+sub(f),a:'m'+j}])},{label:'',items:[{t:'Valider l’équation',a:'ok'}]}]},
act(a,S,M,E){if(S.i>=3)return E.say('Mission terminée.');const q=DEF.eq(S,M);if(!S.c)S.c=q.sol.map(()=>1);if(a[0]==='p'||a[0]==='m'){const j=+a.slice(1);S.c[j]=Math.max(1,Math.min(12,S.c[j]+(a[0]==='p'?1:-1)));return true}
  if(a==='ok'){const [L,R]=DEF.cnt(S,M);const bal=Object.keys({...L,...R}).every(e=>L[e]===R[e]);if(!bal)return E.err('Certains éléments ne sont pas en même nombre des deux côtés.','bal');const g=S.c.reduce((a,b)=>{while(b){[a,b]=[b,a%b]}return a});if(g>1)return E.err('Équilibrée, mais pas avec les plus petits entiers : divise tout par '+g+'.','min');S.i++;S.done++;S.c=S.i<3?DEF.eq(S,M).sol.map(()=>1):S.c;return E.ok(S.i>=3?'Bravo, les trois équations sont ajustées !':'Correct ! Équation suivante.')}},
hint(S,M){return 'Commence par l’élément présent dans le moins d’espèces (souvent C, puis H, puis O en dernier).'},
bilan(S,M,E){return{items:[[S.done>=1,'Première équation ajustée'],[S.done>=2,'Deuxième équation ajustée'],[S.done>=3,'Troisième équation ajustée']],html:'<p class="small">Au cours d’une transformation chimique, les atomes se conservent : ils sont seulement réarrangés.</p>'}},
demo:[0,1,2].map(()=>['f',(S,M,B)=>{S.c=[...DEF.eq(S,M).sol];B.act('ok')}])};

window.CHAP={num:7,level:'seconde',chip:'7',theme:'matiere',themeName:'Seconde · Constitution et transformations de la matière',title:'Compter et transformer la matière',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
