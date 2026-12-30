{
/* Seconde · Chapitre 1 · Corps purs et mélanges */
const {t:T,arrow,bubble,ease,seg,lerp,plot,beaker}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const mol=(x,y,c,r=9)=>`<circle cx="${x}" cy="${y}" r="${r}" style="fill:${c};stroke:var(--ink);stroke-width:1"/>`;
/* 1. corps pur / mélange homogène / hétérogène */
function melanges(p){let s='';const B=[[110,'corps pur','eau distillée'],[300,'mélange homogène','eau sucrée'],[490,'mélange hétérogène','eau + huile']];
  B.forEach(([x,t,ex],i)=>{const k=ease(seg(p,i*.22,i*.22+.35));s+=`<rect x="${x-70}" y="80" width="140" height="200" rx="12" style="fill:#f4f8fc;stroke:var(--ink);stroke-width:2.5;opacity:${.3+.7*k}"/>`;
   for(let j=0;j<18;j++){const px=x-55+(j%5)*27+(j*7%11),py=100+Math.floor(j/5)*45+(j*13%17);if(j/18>k)continue;const c=i===0?'var(--acc)':i===1?(j%3?'var(--acc)':'var(--energie)'):(py<170?'var(--energie)':'var(--acc)');s+=mol(i===2?px:px,i===2?(c==='var(--energie)'?100+(j%3)*20+Math.floor(j/9)*8:190+(j%4)*22):py,c)}
   s+=T(x,310,t,{s:15,b:1})+T(x,332,ex,{s:13,c:'var(--mut)'})});if(p>.8)s+=bubble(110,360,380,'un corps pur : une seule espèce chimique');return s}
/* 2. pourcentage massique */
function pourcent(p){let s='';const k=ease(seg(p,0,.6));s+=`<rect x="80" y="300" width="440" height="20" rx="4" style="fill:#ddd"/>`;s+=`<rect x="80" y="${300-180*k}" width="${440*.12}" height="${180*k}" style="fill:var(--energie)"/><rect x="${80+440*.12}" y="${300-180*k}" width="${440*.88}" height="${180*k}" style="fill:#9cc7ec"/>`;
  if(p>.5)s+=T(80+440*.06,100,'sucre',{s:14,b:1})+T(80+440*.06,80,'12 g',{s:14,b:1,c:'var(--energie)'})+T(300,100,'eau : 88 g',{s:14,b:1});if(p>.75)s+=T(300,360,'w(sucre) = m(sucre) / m(totale) = 12 / 100 = 12 %',{s:17,b:1,c:'var(--acc-ink)'});return s}
/* 3. palier de changement d’état */
function palier(p,pure=true){const pts=[];const N=120;for(let i=0;i<=N*p;i++){const t=i/N*20;let th;if(t<5)th=-20+4*t;else if(t<12)th=pure?0:lerp(-2,-8,0)+(t-5)*(pure?0:.9)-2;else th=(pure?0:4.3)+(t-12)*3;pts.push([t,th])}
  const Pl=plot(80,40,460,300,[0,20],[-25,30],[{pts,c:pure?'var(--acc)':'var(--energie)',w:3}],'t (min)','θ (°C)',{tx:[0,5,10,15,20],ty:[-20,-10,0,10,20,30]});let s=Pl.svg;
  if(p>.6)s+=T(Pl.X(8.5),Pl.Y(pure?0:2)-14,pure?'palier : fusion à 0 °C':'pas de palier : mélange',{s:14,b:1,c:pure?'var(--acc-ink)':'var(--energie)'});return s}
/* 4. masse volumique */
function masseVol(p){let s='';s+=`<rect x="80" y="280" width="200" height="40" rx="6" style="fill:#333"/><rect x="100" y="288" width="100" height="24" rx="3" style="fill:#111"/>`;const k=ease(seg(p,.1,.5));
  s+=`<rect x="150" y="${100}" width="40" height="180" rx="4" style="fill:none;stroke:var(--ink);stroke-width:2"/><rect x="152" y="${278-120*k}" width="36" height="${120*k}" style="fill:#9cc7ec"/>`+T(150,308,fr(78.9*k,1)+' g',{s:14,b:1,c:'#7fffb0'})+T(230,160,'V = '+fr(100*k,0)+' mL',{s:14,b:1,a:'start'});
  if(p>.55)s+=T(430,120,'ρ = m / V',{s:24,b:1})+T(430,160,'ρ = 78,9 g ÷ 100 mL',{s:16})+T(430,190,'ρ = 0,789 g/mL = 789 g/L',{s:16,b:1,c:'var(--acc-ink)'});if(p>.8)s+=T(430,240,'→ éthanol',{s:18,b:1,c:'var(--matiere)'})+T(430,270,'densité d = ρ / ρ_{eau} = 0,79',{s:15});return s}
/* 5. tests chimiques */
const TESTS=[['eau','sulfate de cuivre anhydre','devient bleu','#3a7bd5'],['dioxyde de carbone','eau de chaux','se trouble','#ddd'],['dioxygène','bûchette incandescente','se rallume','#f6a623'],['dihydrogène','allumette enflammée','légère détonation','#e94b3c']];
function tests(p){let s='';TESTS.forEach(([e,d,r,c],i)=>{if(p<i*.2)return;const y=70+i*80;s+=`<rect x="30" y="${y-30}" width="540" height="64" rx="10" style="fill:none;stroke:var(--line)"/>`+T(130,y,e,{s:15,b:1})+T(300,y,d,{s:13})+`<circle cx="430" cy="${y-6}" r="14" style="fill:${c};stroke:var(--ink)"/>`+T(510,y,r,{s:13,b:1,c:'var(--acc-ink)'})});return s}
/* 6. CCM */
function ccm(p,spots=[[0,[.62,.3]],[1,[.62]],[2,[.3]]],names=['M','A','B']){const X=170,Y=60,W=260,H=300;let s='';const front=lerp(.02,.85,ease(seg(p,.1,.8)));
  s+=`<rect x="${X}" y="${Y}" width="${W}" height="${H}" style="fill:#fbfbf7;stroke:var(--ink)"/><line x1="${X}" x2="${X+W}" y1="${Y+H-40}" y2="${Y+H-40}" style="stroke:var(--mut);stroke-dasharray:4 3"/>`;const base=Y+H-40,Ht=base-Y-10;
  s+=`<rect x="${X}" y="${base-front*Ht}" width="${W}" height="${front*Ht+40}" style="fill:#d6e9f7;opacity:.45"/>`;if(p>.82)s+=`<line x1="${X}" x2="${X+W}" y1="${base-.85*Ht}" y2="${base-.85*Ht}" style="stroke:var(--acc);stroke-width:2"/>`+T(X+W+30,base-.85*Ht+4,'front',{s:12,a:'start',c:'var(--acc-ink)'});
  spots.forEach(([i,rf],k)=>{const x=X+50+i*80;s+=T(x,base+22,names[k],{s:14,b:1});rf.forEach((r,j)=>{const y=base-Math.min(front,r*.85)*Ht;s+=`<ellipse cx="${x}" cy="${y}" rx="11" ry="7" style="fill:${r>.5?'#c0392b':'#d4a017'};opacity:.85"/>`})});
  if(p>.9)s+=T(300,30,'M contient A et B : c’est un mélange',{s:15,b:1,c:'var(--acc-ink)'});return s}

const SL_C=[
 {title:'Corps purs et mélanges',dur:9,html:`<p>Un <b>corps pur</b> est constitué d’une seule espèce chimique. Un <b>mélange</b> en contient plusieurs.</p><ul><li>mélange <b>homogène</b> : on ne distingue pas ses constituants à l’œil nu ;</li><li>mélange <b>hétérogène</b> : on les distingue.</li></ul>`,frame:melanges},
 {title:'Composition d’un mélange',dur:9,html:`<p>Le <b>pourcentage massique</b> d’une espèce dans un mélange :</p><p class="f">w = \\frac{m_{espèce}}{m_{totale}}</p><p>De même, le pourcentage volumique : V<sub>espèce</sub> / V<sub>total</sub>. L’air contient environ 78 % de diazote et 21 % de dioxygène (en volume).</p>`,frame:pourcent},
 {title:'Températures de changement d’état',dur:10,html:`<p>Un corps pur change d’état à <b>température constante</b> : on observe un <b>palier</b>. Pour un mélange, la température varie pendant le changement d’état.</p><p>Les températures de fusion et d’ébullition permettent d’<b>identifier</b> une espèce.</p>`,frame:p=>palier(p,true)},
 {title:'Masse volumique et densité',dur:11,html:`<p class="f">ρ = \\frac{m}{V}</p><p>ρ<sub>eau</sub> = 1 000 g/L = 1,00 g/mL ; ρ<sub>air</sub> = 1,2 g/L.</p><p>La <b>densité</b> d’un liquide : d = ρ / ρ<sub>eau</sub>, sans unité. Un liquide de densité inférieure à 1 flotte sur l’eau (s’il n’y est pas miscible).</p>`,frame:masseVol},
 {title:'Les tests chimiques',dur:9,html:`<p>Un test chimique positif met en évidence la présence d’une espèce :</p><ul><li>eau : sulfate de cuivre anhydre qui bleuit ;</li><li>CO₂ : eau de chaux qui se trouble ;</li><li>O₂ : bûchette incandescente qui se rallume ;</li><li>H₂ : légère détonation à la flamme.</li></ul>`,frame:tests},
 {title:'La chromatographie (CCM)',dur:11,html:`<ul><li><b>Lecture verticale</b> : un mélange donne plusieurs taches, un corps pur une seule.</li><li><b>Lecture horizontale</b> : deux taches à la même hauteur correspondent à la même espèce.</li></ul><p class="f">R_{f} = \\frac{h}{H}</p>`,frame:p=>ccm(p)}];

/* exercice guidé */
const LIQ=[['éthanol',.789],['eau',1.00],['huile d’olive',.92],['glycérol',1.26],['acétone',.79]];
const EXO={kick:'Exercice',vars:()=>{const L=PICK(LIQ.filter(x=>x[0]!=='acétone')),V=PICK([20,25,50,100]);return{L,V,m:Math.round(L[1]*V*10)/10,ms:PICK([5,10,15,20]),me:PICK([80,90,135,185])}},stages:[
 {title:'Corps pur ou mélange ?',kind:'choice',html:`<p>On chauffe un liquide et on relève sa température : elle monte, puis reste constante à 100 °C pendant l’ébullition.</p>`,q:'Ce liquide est :',opts:['un corps pur','un mélange'],a:0,hints:['Un palier signale un corps pur.'],frame:p=>palier(1,true)},
 {title:'Pourcentage massique',kind:'num',html:v=>`<p>On dissout ${v.ms} g de sucre dans ${v.me} g d’eau.</p>`,q:'Pourcentage massique de sucre ?',u:'%',a:v=>v.ms/(v.ms+v.me)*100,tol:.02,hints:['La masse totale est celle de la solution : sucre + eau.'],frame:pourcent},
 {title:'Masse volumique',kind:'num',html:v=>`<p>Un volume V = ${v.V} mL d’un liquide incolore a une masse m = ${fr(v.m,1)} g.</p>`,q:'Calcule sa masse volumique en g/mL.',u:'g/mL',a:v=>v.m/v.V,tol:.02,hints:['ρ = m / V.'],frame:masseVol},
 {title:'Identifier',kind:'choice',html:v=>`<p>ρ = ${fr(v.m/v.V,2)} g/mL.</p><table class="t">${LIQ.filter(x=>x[0]!=='acétone').map(x=>`<tr><td>${x[0]}</td><td>${fr(x[1],2)} g/mL</td></tr>`).join('')}</table>`,q:'De quel liquide s’agit-il ?',opts:LIQ.filter(x=>x[0]!=='acétone').map(x=>x[0]),a:v=>LIQ.filter(x=>x[0]!=='acétone').findIndex(x=>x[0]===v.L[0]),hints:['Compare à la table.'],frame:masseVol},
 {title:'Lire une CCM',kind:'choice',html:`<p>On a déposé un mélange M et deux espèces pures A et B.</p>`,q:'Que contient M ?',opts:['A et B','A seulement','B seulement','ni A ni B'],a:0,hints:['Compare les hauteurs des taches.'],frame:p=>ccm(1)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Distinguer corps pur et mélange.</li><li>Calculer un pourcentage massique et une masse volumique.</li><li>Identifier une espèce par ses propriétés, un test ou une CCM.</li></ul></div><p>Dans <b>Manipuler</b>, identifie un liquide inconnu.</p>`,frame:tests}]};

/* paillasse : identifier un liquide par sa masse volumique */
const DEF={title:'Identifier un liquide par sa masse volumique',kick:'Paillasse virtuelle : balance et éprouvette',
mission(){return{L:PICK(LIQ.filter(x=>x[0]!=='acétone')),m0:PICK([61.24,58.37,64.02])}},
init(){return{V:0,onB:false,tare:0,readings:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un flacon contient un liquide inconnu : eau, éthanol, huile d’olive ou glycérol. Mesure sa <b>masse volumique</b> avec la balance et l’éprouvette graduée, puis identifie-le.</p><table class="t">${LIQ.filter(x=>x[0]!=='acétone').map(x=>`<tr><td>${x[0]}</td><td>${fr(x[1],2)} g/mL</td></tr>`).join('')}</table>`,
objs(){return[]},
mass(S,M){return S.onB?M.m0+M.L[1]*S.V-S.tare:0},
draw(S,M,E){let s=`<rect x="60" y="330" width="220" height="40" rx="8" style="fill:#444"/><rect x="90" y="340" width="120" height="22" rx="3" style="fill:#111"/>`+T(150,357,S.onB?fr(DEF.mass(S,M),2)+' g':fr(-S.tare,2)+' g',{s:14,b:1,c:'#7fffb0'});
  const x=S.onB?150:400;const top=110,h=220;s+=`<rect x="${x-22}" y="${top}" width="44" height="${h}" rx="4" style="fill:none;stroke:var(--ink);stroke-width:2"/><rect x="${x-35}" y="${top+h}" width="70" height="8" rx="3" style="fill:var(--ink)"/>`;
  const lv=S.V/100*(h-20);if(S.V>0)s+=`<rect x="${x-20}" y="${top+h-lv}" width="40" height="${lv}" style="fill:${M.L[0]==='huile d’olive'?'#e8d36a':'#cfe3f3'}"/>`;for(let v=0;v<=100;v+=10)s+=`<line x1="${x-22}" x2="${x-12}" y1="${top+h-v/100*(h-20)}" y2="${top+h-v/100*(h-20)}" style="stroke:var(--ink)"/>`;
  s+=T(x,top-10,'V = '+S.V+' mL',{s:14,b:1});if(S.readings.length){s+=T(470,60,'relevés',{s:13,b:1});S.readings.slice(-6).forEach((r,i)=>s+=T(470,82+i*20,r,{s:12}))}return s},
controls(S,M){return[{label:'Balance',items:[{t:S.onB?'Retirer l’éprouvette':'Poser l’éprouvette',a:'pose'},{t:'Tarer',a:'tare'},{t:'Noter la masse',a:'note'}]},{label:'Liquide',items:[{t:'Verser 10 mL',a:'v10'},{t:'Verser 1 mL',a:'v1'}]},{label:'Résultat',items:[{inp:'rho',ph:'ρ =',u:'g/mL'},{t:'eau',a:'id_eau'},{t:'éthanol',a:'id_éthanol'},{t:'huile d’olive',a:'id_huile d’olive'},{t:'glycérol',a:'id_glycérol'}]}]},
act(a,S,M,E){if(a==='pose'){S.onB=!S.onB;return true}if(a==='tare'){if(!S.onB)return E.say('Pose d’abord l’éprouvette vide sur la balance.');if(S.V>0)return E.err('On tare avec l’éprouvette vide, avant de verser le liquide.','tare');S.tare=M.m0;return E.say('Balance tarée : la masse de l’éprouvette est retirée.')}
  if(a==='note'){if(!S.onB)return E.say('L’éprouvette n’est pas sur la balance.');S.readings.push('V = '+S.V+' mL ; m = '+fr(DEF.mass(S,M),2)+' g');return true}
  if(a==='v10'||a==='v1'){S.V=Math.min(100,S.V+(a==='v10'?10:1));return true}
  if(a.startsWith('id_')){const n=a.slice(3);const r=E.inp('rho');S.ans={r,n};if(isNaN(r))return E.say('Écris d’abord la masse volumique que tu as mesurée.');if(!E.cmp(r,M.L[1],!(Math.abs(r-M.L[1])>.03)))return E.err('Ta masse volumique n’est pas juste : ρ = m(liquide) / V, la masse de l’éprouvette retirée.','rho');S.ans.ok=n===M.L[0];return S.ans.ok?E.ok('Exact : ρ = '+fr(M.L[1],2)+' g/mL, c’est '+M.L[0]+'.'):E.err('Compare ta valeur à la table.','id')}},
hint(S,M){if(!S.tare)return 'Pose l’éprouvette vide et tare la balance.';if(S.V<20)return 'Verse un volume assez grand (au moins 50 mL) pour être précis.';return 'ρ = m / V, en g/mL.'},
bilan(S,M,E){return{items:[[S.tare>0&&!E.has('tare'),'Balance tarée avec l’éprouvette vide'],[S.V>=50,'Volume suffisant pour une bonne précision'],[S.ans.r!=null&&Math.abs(S.ans.r-M.L[1])<=.03,'Masse volumique mesurée','ρ = '+fr(M.L[1],2)+' g/mL'],[!!S.ans.ok,'Liquide identifié',M.L[0]]],html:'<p class="small">Plus le volume mesuré est grand, plus l’incertitude relative est faible.</p>'}},
demo:[['a','pose'],['a','tare'],['a','v10'],['a','v10'],['a','v10'],['a','v10'],['a','v10'],['a','note'],['i','rho',(S,M)=>fr(M.L[1],3)],['f',(S,M,B)=>B.act('id_'+M.L[0])]]};

window.CHAP={num:1,level:'seconde',chip:'1',theme:'matiere',themeName:'Seconde · Constitution et transformations de la matière',title:'Corps purs et mélanges',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
