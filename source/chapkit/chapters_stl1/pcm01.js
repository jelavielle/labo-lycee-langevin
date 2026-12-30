{
/* Première STL · PCM · Chapitre 1 · Mesure et incertitudes */
const {t:T,arrow,ease,seg}=G;const plot=(...a)=>G.plot(...a).svg;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',').replace('-','−');
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const sd=a=>{const m=mean(a);return Math.sqrt(a.reduce((s,x)=>s+(x-m)**2,0)/(a.length-1))};
const gauss=()=>{let u=0,v=0;while(!u)u=Math.random();while(!v)v=Math.random();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v)};
/* cibles : justesse et fidélité */
function cibles(p){let s='';const C=[[150,120,'juste et fidèle',0,6],[450,120,'fidèle, pas juste',30,6],[150,300,'juste, pas fidèle',0,26],[450,300,'ni juste ni fidèle',34,26]];
  C.forEach(([x,y,lab,dec,sp],k)=>{for(let r=70;r>0;r-=18)s+=`<circle cx="${x}" cy="${y}" r="${r}" style="fill:${r%36===16?'var(--acc-soft)':'var(--card)'};stroke:var(--line)"/>`;s+=`<circle cx="${x}" cy="${y}" r="4" style="fill:var(--ink)"/>`;
   const n=Math.floor(8*ease(seg(p,k*.15,k*.15+.4)));for(let i=0;i<n;i++){const a=i*2.4+k,rr=sp*((i*37%10)/10);s+=`<circle cx="${x+dec+rr*Math.cos(a)}" cy="${y-dec*.4+rr*Math.sin(a)}" r="5" style="fill:var(--acc);stroke:#fff"/>`}
   s+=T(x,y+92,lab,{s:14,b:1})});return s}
/* histogramme qui se remplit */
const SER=[9.82,9.76,9.85,9.79,9.81,9.88,9.74,9.80,9.83,9.78,9.81,9.86,9.77,9.80,9.84,9.79,9.82,9.81,9.75,9.83];
function histo(p,band=false){let s='';const n=Math.max(1,Math.round(SER.length*ease(seg(p,0,.6))));const d=SER.slice(0,n);const bins=[9.73,9.76,9.79,9.82,9.85,9.88];const c=bins.slice(0,-1).map((b,i)=>d.filter(x=>x>=b&&x<bins[i+1]+(i===4?1e-9:0)).length);
  const X=v=>80+(v-9.73)/(0.15)*440,Y=k=>330-k*40;s+=`<line x1="70" y1="330" x2="540" y2="330" style="stroke:var(--ink);stroke-width:2"/>`;
  c.forEach((k,i)=>{s+=`<rect x="${X(bins[i])+2}" y="${Y(k)}" width="${X(bins[i+1])-X(bins[i])-4}" height="${k*40}" style="fill:var(--acc);opacity:.8"/>`;s+=T(X(bins[i]),350,fr(bins[i],2),{s:12,c:'var(--mut)'})});s+=T(X(9.88),350,'9,88',{s:12,c:'var(--mut)'})+T(530,380,'g mesuré (m/s²)',{s:13,b:1,a:'end'});
  const m=mean(d),u=sd(SER);if(p>.65){s+=`<line x1="${X(m)}" x2="${X(m)}" y1="60" y2="330" style="stroke:var(--ink);stroke-width:3;stroke-dasharray:6 4"/>`+T(X(m),50,'moyenne m = '+fr(m,3),{s:15,b:1})}
  if(band&&p>.8){s+=`<rect x="${X(m-u)}" y="70" width="${X(m+u)-X(m-u)}" height="260" style="fill:var(--energie);opacity:.15"/>`+T(X(m+u)+6,90,'± s',{s:15,b:1,a:'start',c:'var(--energie)'})}
  s+=T(560,60,'n = '+n,{s:15,b:1,a:'end'});return s}
/* lecture d’une graduation */
function lecture(p){let s='';const x0=100;s+=`<rect x="${x0}" y="150" width="400" height="60" rx="4" style="fill:#f4ead0;stroke:var(--ink)"/>`;for(let i=0;i<=40;i++){const x=x0+i*10;s+=`<line x1="${x}" x2="${x}" y1="150" y2="${150+(i%10?14:i%5?20:28)}" style="stroke:var(--ink)"/>`;if(i%10===0)s+=T(x,195,String(i/10),{s:13})}
  const v=2.37,X=x0+v*100;s+=`<rect x="${x0}" y="110" width="${(X-x0)*ease(seg(p,0,.4))}" height="26" style="fill:var(--acc);opacity:.7"/>`;
  if(p>.45){s+=`<line x1="${X}" x2="${X}" y1="100" y2="215" style="stroke:var(--mouvement);stroke-width:2"/>`+T(300,90,'lecture : entre 2,3 et 2,4 cm',{s:15,b:1})}
  if(p>.65)s+=T(300,260,'une graduation : 0,1 cm',{s:15})+T(300,295,'u(L) = 1 graduation ÷ √12 ≈ 0,03 cm',{s:16,b:1,c:'var(--acc-ink)'});
  if(p>.85)s+=T(300,350,'notice « ± a » : u = a ÷ √3',{s:15,b:1});return s}
/* écriture du résultat */
function ecriture(p){let s='';const X=v=>80+(v-9.70)/0.20*440;s+=`<line x1="60" x2="540" y1="220" y2="220" style="stroke:var(--ink);stroke-width:2"/>`;[9.70,9.75,9.80,9.85,9.90].forEach(v=>{s+=`<line x1="${X(v)}" x2="${X(v)}" y1="212" y2="228" style="stroke:var(--ink)"/>`+T(X(v),250,fr(v,2),{s:13})});
  const m=9.808,u=.008;const k=ease(seg(p,.1,.5));s+=`<rect x="${X(m-u*k*2)}" y="200" width="${X(m+u*k*2)-X(m-u*k*2)}" height="40" rx="6" style="fill:var(--acc);opacity:.3"/><circle cx="${X(m)}" cy="220" r="7" style="fill:var(--acc)"/>`;
  if(p>.5)s+=T(300,120,'g = 9,808 ± 0,008 m/s²',{s:24,b:1,c:'var(--acc-ink)'});if(p>.75)s+=T(300,320,'u avec 1 ou 2 chiffres significatifs ;',{s:15})+T(300,345,'la valeur s’arrête au même rang que u',{s:15});return s}
/* comparaison à une référence */
function zscore(p,ref=9.81,m=9.808,u=.008){let s='';const X=v=>80+(v-9.75)/.12*440;s+=`<line x1="60" x2="540" y1="230" y2="230" style="stroke:var(--ink);stroke-width:2"/>`;
  const k=ease(seg(p,0,.4));s+=`<rect x="${X(m-2*u*k)}" y="210" width="${X(m+2*u*k)-X(m-2*u*k)}" height="40" rx="6" style="fill:var(--matiere);opacity:.25"/><circle cx="${X(m)}" cy="230" r="7" style="fill:var(--acc)"/>`+T(X(m),195,'mesure',{s:13,b:1});
  if(p>.4)s+=`<line x1="${X(ref)}" x2="${X(ref)}" y1="160" y2="290" style="stroke:var(--mouvement);stroke-width:3"/>`+T(X(ref),150,'référence',{s:13,b:1,c:'var(--mouvement)'});
  if(p>.6)s+=T(300,330,'z = |m − m(réf)| ÷ u',{s:18,b:1});if(p>.8)s+=T(300,380,'z = '+fr(Math.abs(m-ref)/u,2)+(Math.abs(m-ref)/u<=2?' ≤ 2 : résultat compatible':' > 2 : résultat non compatible'),{s:16,b:1,c:'var(--acc-ink)'});return s}

const SL=[
 {title:'Mesurer, c’est estimer',dur:11,html:`<p>Une mesure ne donne jamais exactement la valeur vraie. Les <b>erreurs aléatoires</b> font varier le résultat d’une mesure à l’autre ; les <b>erreurs systématiques</b> le décalent toujours dans le même sens (appareil mal étalonné, parallaxe…).</p><p>Une méthode est <b>fidèle</b> si les mesures sont peu dispersées, <b>juste</b> si elles sont centrées sur la valeur vraie.</p>`,frame:cibles},
 {title:'Une série de mesures',dur:10,html:`<p>On répète n fois la même mesure. Les résultats sont dispersés : on les représente par un <b>histogramme</b>.</p><p>La meilleure estimation est la <b>moyenne</b> :</p><p class="f">m = \\frac{x_{1} + x_{2} + … + x_{n}}{n}</p>`,frame:p=>histo(p)},
 {title:'Incertitude-type de type A',dur:12,html:`<p>La dispersion se mesure par l’<b>écart-type expérimental</b> s (touche σ<sub>n−1</sub> de la calculatrice ou ECARTYPE du tableur).</p><p>L’incertitude-type sur la moyenne :</p><p class="f">u(m) = \\frac{s}{√n}</p><p>Plus on fait de mesures, plus la moyenne est précise.</p>`,frame:p=>histo(p,true)},
 {title:'Incertitude-type de type B',dur:11,html:`<p>Pour une mesure <b>unique</b>, on évalue l’incertitude à partir de l’instrument :</p><ul><li>lecture sur une graduation : u = \\frac{1 graduation}{√12} ;</li><li>tolérance « ± a » de la notice (verrerie, multimètre) : u = \\frac{a}{√3}.</li></ul>`,frame:lecture},
 {title:'Écrire le résultat',dur:10,html:`<p>On écrit : <b>x = m ± u(x)</b>, avec l’unité.</p><p>u s’écrit avec 1 ou 2 chiffres significatifs, et la valeur est arrondie au même rang. Exemple : m = 9,8083 et u = 0,0076 → g = 9,808 ± 0,008 m/s².</p>`,frame:ecriture},
 {title:'Comparer à une valeur de référence',dur:12,html:`<p>On calcule l’écart normalisé :</p><p class="f">z = \\frac{|m − m_{réf}|}{u(m)}</p><p>Si z ≤ 2, le résultat est <b>compatible</b> avec la référence. Sinon, on cherche une erreur systématique.</p>`,frame:p=>zscore(p)}];

/* exercice guidé : 6 mesures d’un volume */
const EXO={vars:()=>{const ref=PICK([10,20,25]);const sh=PICK([0,0,0.06]);const xs=Array.from({length:6},()=>+(ref+sh+gauss()*.035).toFixed(2));return{ref,xs,sh}},stages:[
 {title:'La série',kind:'num',html:v=>`<p>Six élèves mesurent le volume délivré par une même pipette de ${v.ref} mL en pesant l’eau. Résultats (mL) : <b>${v.xs.map(x=>fr(x,2)).join(' ; ')}</b>.</p>`,q:'Calcule la moyenne m.',u:'mL',a:v=>mean(v.xs),tol:.002,hints:['Additionne les six valeurs, divise par 6.'],frame:p=>histo(p)},
 {title:'L’écart-type',kind:'num',html:v=>`<p>Mesures : ${v.xs.map(x=>fr(x,2)).join(' ; ')}.</p>`,q:'Écart-type expérimental s (σ<sub>n−1</sub>) ?',u:'mL',a:v=>sd(v.xs),tol:.05,hints:['Calculatrice : mode statistiques, σ<sub>n−1</sub> (ou s<sub>x</sub>).'],frame:p=>histo(p,true)},
 {title:'L’incertitude-type',kind:'num',html:v=>`<p>s = ${fr(sd(v.xs),3)} mL ; n = 6.</p>`,q:'Incertitude-type u(m) ?',u:'mL',a:v=>sd(v.xs)/Math.sqrt(6),tol:.05,hints:['u = s / √n.'],frame:p=>histo(p,true)},
 {title:'L’écart normalisé',kind:'num',html:v=>`<p>m = ${fr(mean(v.xs),3)} mL ; u = ${fr(sd(v.xs)/Math.sqrt(6),3)} mL ; volume nominal : ${v.ref} mL.</p>`,q:'Calcule z.',u:'',a:v=>Math.abs(mean(v.xs)-v.ref)/(sd(v.xs)/Math.sqrt(6)),tol:.05,hints:['z = |m − m<sub>réf</sub>| / u.'],frame:(p,c,v)=>zscore(1,v.ref,mean(v.xs),sd(v.xs)/Math.sqrt(6))},
 {title:'Conclure',kind:'choice',html:v=>`<p>z = ${fr(Math.abs(mean(v.xs)-v.ref)/(sd(v.xs)/Math.sqrt(6)),2)}.</p>`,q:'La pipette délivre-t-elle bien son volume nominal ?',opts:['oui, résultat compatible','non : erreur systématique probable'],a:v=>Math.abs(mean(v.xs)-v.ref)/(sd(v.xs)/Math.sqrt(6))<=2?0:1,hints:['Compatible si z ≤ 2.'],frame:(p,c,v)=>zscore(1,v.ref,mean(v.xs),sd(v.xs)/Math.sqrt(6))},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer une moyenne et un écart-type.</li><li>Évaluer une incertitude-type de type A ou B.</li><li>Écrire un résultat et le comparer à une référence.</li></ul></div><p>Dans <b>Manipuler</b>, mesure toi-même la période d’un pendule.</p>`,frame:p=>zscore(1)}]};

/* paillasse : chronométrer un pendule */
const DEF={title:'Chronométrer un pendule : incertitude de type A',kick:'Paillasse virtuelle : chronomètre',
mission(){const L=PICK([.40,.50,.60,.75,.90,1.00]);return{L,T0:2*Math.PI*Math.sqrt(L/9.81)}},
init(){return{t:0,data:[],run:null,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> le pendule a une longueur L = ${fr(M.L,2)} m. Chronomètre <b>10 oscillations</b> au moins 8 fois (ton temps de réaction crée des erreurs aléatoires). Calcule la moyenne de T, son incertitude-type u(T) = s/√n, puis compare à la valeur théorique T<sub>réf</sub> = 2π√(L/g) = ${fr(M.T0,3)} s.</p>`,
objs(){return[]},
tick(dt,S){S.t+=dt;if(S.run){S.run.e+=dt;if(S.run.e>=S.run.d){S.data.push(+(S.run.v/10).toFixed(3));S.run=null}}return true},
draw(S,M,E){let s='';const th=.35*Math.cos(2*Math.PI*S.t/M.T0);const Lp=60+M.L*170;const x=150+Lp*Math.sin(th),y=50+Lp*Math.cos(th);
  s+=`<rect x="90" y="40" width="120" height="10" style="fill:#555"/><line x1="150" y1="50" x2="${x}" y2="${y}" style="stroke:var(--ink);stroke-width:2"/><circle cx="${x}" cy="${y}" r="16" style="fill:var(--acc);stroke:var(--ink)"/>`;
  const tc=S.run?S.run.e:(S.data.length?S.data[S.data.length-1]*10:0);s+=`<rect x="40" y="330" width="220" height="60" rx="10" style="fill:#222"/>`+T(150,372,fr(tc,2)+' s',{s:28,b:1,c:'#7fffb0'});
  s+=T(430,40,'Mesures de T (s)',{s:15,b:1});S.data.slice(-12).forEach((d,i)=>{s+=T(380+(i%2)*110,70+Math.floor(i/2)*24,fr(d,3),{s:14})});
  if(S.data.length>=2){const lo=M.T0-.05,hi=M.T0+.05;const nb=8,w=(hi-lo)/nb;const c=Array(nb).fill(0);S.data.forEach(d=>{const k=Math.min(nb-1,Math.max(0,Math.floor((d-lo)/w)));c[k]++});const mx=Math.max(...c);
   c.forEach((k,i)=>{s+=`<rect x="${330+i*30}" y="${390-k/mx*90}" width="26" height="${k/mx*90}" style="fill:var(--acc);opacity:.8"/>`});s+=`<line x1="325" x2="575" y1="390" y2="390" style="stroke:var(--ink)"/>`+T(450,410,'histogramme de T',{s:12,c:'var(--mut)'})}
  s+=T(450,240,'n = '+S.data.length,{s:16,b:1});return s},
controls(S){return[{label:'Chronomètre',items:[{t:'Chronométrer 10 oscillations',a:'go'},{t:'Effacer la série',a:'clr'}]},{label:'Exploitation',items:[{inp:'m',ph:'T moyen =',u:'s'},{inp:'u',ph:'u(T) =',u:'s'},{t:'Vérifier',a:'check'}]},{label:'Conclusion',items:[{t:'Compatible avec T réf',a:'c1'},{t:'Non compatible',a:'c0'}]}]},
act(a,S,M,E){if(a==='go'){if(S.run)return E.say('Une mesure est en cours.');const v=10*M.T0+gauss()*.12+(Math.random()-.5)*.05;S.run={e:0,d:1.2,v};return E.say('Top départ… top arrivée !')}
  if(a==='clr'){S.data=[];S.ans={};return E.say('Série effacée.')}
  if(a==='check'){if(S.data.length<8)return E.err('Fais au moins 8 mesures pour que la statistique ait un sens.','n');const m0=mean(S.data),u0=sd(S.data)/Math.sqrt(S.data.length);const m=E.inp('m'),u=E.inp('u');
   const okm=E.cmp(m,m0,Math.abs(m-m0)<=.002),oku=E.cmp(u,u0,Math.abs(u-u0)<=.15*u0+.0005);S.ans.m=okm;S.ans.u=oku;
   if(okm&&oku)return E.ok('Correct : T = '+fr(m0,3)+' ± '+fr(u0,3)+' s (n = '+S.data.length+').');return E.err(okm?'u(T) = s / √n, avec s l’écart-type σ<sub>n−1</sub> de ta série.':'Fais la moyenne de toutes les valeurs de ta série.','calc')}
  if(a==='c1'||a==='c0'){if(!S.ans.m||!S.ans.u)return E.say('Vérifie d’abord la moyenne et u(T).');const m0=mean(S.data),u0=sd(S.data)/Math.sqrt(S.data.length);const z=Math.abs(m0-M.T0)/u0;S.ans.z=(z<=2)===(a==='c1');
   return S.ans.z?E.ok('Exact : z = '+fr(z,2)+(z<=2?' ≤ 2.':' > 2.')):E.err('Calcule z = |T moyen − T réf| / u(T), puis compare à 2.','z')}},
hint(S){if(S.data.length<8)return 'Clique plusieurs fois sur « Chronométrer 10 oscillations ».';return 'Mode statistiques de la calculatrice : moyenne x̄ et σ<sub>n−1</sub>.'},
bilan(S,M){return{items:[[S.data.length>=8,'Au moins 8 mesures',S.data.length+' mesures'],[!!S.ans.m,'Moyenne correcte',''],[!!S.ans.u,'Incertitude-type correcte','u = s/√n'],[!!S.ans.z,'Comparaison à la référence','écart normalisé z']],html:'<p class="small">Chronométrer 10 oscillations divise par 10 l’effet du temps de réaction.</p>'}},
demo:[...Array(9).fill(0).flatMap(()=>[['a','go'],['f',(S,M,B)=>{for(let i=0;i<30;i++)B.tick(.05)}]]),['i','m',S=>fr(mean(S.data),4)],['i','u',S=>fr(sd(S.data)/Math.sqrt(S.data.length),4)],['a','check'],['f',(S,M,B)=>B.act(Math.abs(mean(S.data)-M.T0)/(sd(S.data)/Math.sqrt(S.data.length))<=2?'c1':'c0')]]};

window.CHAP={num:1,level:'stl1',fam:'pcm',drill:'stl1-pcm1',chip:'1',theme:'matiere',themeName:'Première STL · Physique-chimie et mathématiques',title:'Mesure et incertitudes',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
