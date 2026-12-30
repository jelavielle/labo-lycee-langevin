{
/* Première spécialité · Chapitre 12 · Combustions */
const {t:T,arrow,bubble,ease,seg,lerp}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const sub=s=>s.replace(/(\d+)/g,m=>m.replace(/\d/g,c=>'₀₁₂₃₄₅₆₇₈₉'[c]));
/* flamme */
const flame=(x,y,k=1,t=0)=>{const w=14*k,h=46*k*(1+.08*Math.sin(t*20));return `<path d="M${x} ${y-h} C ${x+w*1.4} ${y-h*.45}, ${x+w} ${y}, ${x} ${y} C ${x-w} ${y}, ${x-w*1.4} ${y-h*.45}, ${x} ${y-h} Z" style="fill:#f6a623;opacity:.9"/><path d="M${x} ${y-h*.6} C ${x+w*.7} ${y-h*.3}, ${x+w*.5} ${y}, ${x} ${y} C ${x-w*.5} ${y}, ${x-w*.7} ${y-h*.3}, ${x} ${y-h*.6} Z" style="fill:#4f8fe8;opacity:.85"/>`};
/* 1. triangle du feu */
function triangle(p){let s='';const A=[300,70],B=[130,330],C=[470,330];const k=ease(seg(p,0,.5));s+=`<path d="M${A} L${lerp(A[0],B[0],k)} ${lerp(A[1],B[1],k)}" style="stroke:var(--ink);stroke-width:4"/>`;
  if(p>.2)s+=`<path d="M${B} L${lerp(B[0],C[0],ease(seg(p,.2,.5)))} ${B[1]}" style="stroke:var(--ink);stroke-width:4"/>`;if(p>.35)s+=`<path d="M${C} L${lerp(C[0],A[0],ease(seg(p,.35,.6)))} ${lerp(C[1],A[1],ease(seg(p,.35,.6)))}" style="stroke:var(--ink);stroke-width:4"/>`;
  s+=T(160,190,'combustible',{s:17,b:1,a:'end',c:'var(--matiere)'})+T(160,212,'bois, alcanes, alcools',{s:12,a:'end',c:'var(--mut)'});s+=T(440,190,'comburant',{s:17,b:1,a:'start',c:'var(--acc-ink)'})+T(440,212,'O₂ de l’air',{s:12,a:'start',c:'var(--mut)'});
  s+=T(300,365,'énergie d’activation',{s:17,b:1,c:'var(--energie)'})+T(300,387,'flamme, étincelle, chaleur',{s:12,c:'var(--mut)'});if(p>.6)s+=flame(300,270,1.8,p);if(p>.85)s+=bubble(170,20,260,'un côté manque : le feu s’éteint');return s}
/* 2. ajuster une équation de combustion */
function ajuste(p,n=3){const H=2*n+2,o=(3*n+1)/2;const steps=[['1','1','1','1'],['1','1',String(n),'1'],['1','1',String(n),String(n+1)],['1',o%1?fr(o,1):String(o),String(n),String(n+1)]];const st=Math.min(3,Math.floor(p*4.4));const c=steps[st];
  const show=x=>x==='1'?'':x+' ';let s=T(300,90,`${show(c[0])}${sub('C'+n+'H'+H)} + ${show(c[1])}O₂ → ${show(c[2])}CO₂ + ${show(c[3])}H₂O`,{s:24,b:1});
  const msg=['combustible + dioxygène → dioxyde de carbone + eau','① les atomes de carbone : '+n+' C à gauche',`② les atomes d’hydrogène : ${H} H, donc ${n+1} H₂O`,`③ les atomes d’oxygène : ${2*n}+${n+1} = ${3*n+1} O, donc ${o%1?fr(o,1):o} O₂`][st];s+=T(300,150,msg,{s:16,b:1,c:'var(--acc-ink)'});
  if(st===3&&o%1)s+=T(300,230,`on multiplie tout par 2 : 2 ${sub('C'+n+'H'+H)} + ${3*n+1} O₂ → ${2*n} CO₂ + ${2*n+2} H₂O`,{s:17,b:1});return s}
/* 3. combustion = oxydoréduction */
function redox(p){let s=T(300,80,'C₂H₆O + 3 O₂ → 2 CO₂ + 3 H₂O',{s:22,b:1});if(p>.3)s+=T(300,150,'combustible : réducteur, il est oxydé (couple CO₂ / C₂H₆O)',{s:15,b:1,c:'var(--matiere)'});if(p>.6)s+=T(300,190,'dioxygène : oxydant, il est réduit (couple O₂ / H₂O)',{s:15,b:1,c:'var(--mouvement)'});
  if(p>.8)s+=bubble(150,260,300,'transfert d’électrons du combustible vers O₂');return s}
/* 4. énergie libérée : diagramme */
function diagE(p){let s=`<line x1="80" x2="80" y1="360" y2="60" style="stroke:var(--ink)"/>`+arrow(80,370,80,50,'var(--ink)')+T(90,52,'énergie',{s:13,b:1,a:'start'});
  s+=`<line x1="120" x2="260" y1="110" y2="110" style="stroke:var(--matiere);stroke-width:4"/>`+T(190,98,'réactifs',{s:15,b:1});const k=ease(seg(p,.2,.6));if(k>0)s+=`<line x1="340" x2="${340+140*k}" y1="320" y2="320" style="stroke:var(--mouvement);stroke-width:4"/>`+T(410,345,'produits',{s:15,b:1});
  if(p>.6)s+=arrow(300,115,300,315,'var(--energie)')+T(312,220,'E négative',{s:16,b:1,a:'start',c:'var(--energie)'})+T(312,242,'énergie libérée',{s:13,a:'start',c:'var(--mut)'});if(p>.75)s+=flame(500,140,1.4,p);
  if(p>.85)s+=T(450,80,'combustion exothermique',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 5. pouvoirs calorifiques */
const PCT=[['bois',15],['éthanol',29.7],['charbon',30],['gazole',45],['méthane',50],['dihydrogène',120]];
function pcs(p){let s=T(300,40,'pouvoir calorifique (MJ·kg⁻¹)',{s:16,b:1});PCT.forEach(([n,v],i)=>{const k=ease(seg(p,i*.1,i*.1+.4));const y=80+i*48;s+=T(140,y+18,n,{s:15,b:1,a:'end'})+`<rect x="150" y="${y}" width="${v/120*380*k}" height="28" rx="5" style="fill:var(--acc);opacity:${.45+i*.09}"/>`+(k>.9?T(160+v/120*380,y+19,fr(v,v%1?1:0),{s:13,b:1,a:'start'}):'')});
  if(p>.8)s+=T(300,390,'E = − m × PC  (le signe − : E est négative)',{s:16,b:1,c:'var(--acc-ink)'});return s}
/* 6. complète / incomplète */
function incomplete(p){let s='';s+=flame(160,250,2.2,p)+T(160,300,'complète : flamme bleue',{s:15,b:1})+T(160,322,'CO₂ + H₂O',{s:14,c:'var(--mut)'});if(p>.35){s+=`<path d="M440 250 C 470 190, 460 140, 440 80 C 420 140, 410 190, 440 250 Z" style="fill:#f6c64a"/>`;for(let i=0;i<6;i++){const y=60-((p*120+i*25)%80);s+=`<circle cx="${430+12*Math.sin(i*2+p*6)}" cy="${y}" r="${5+i%3}" style="fill:#555;opacity:.6"/>`}s+=T(440,300,'incomplète : manque de O₂',{s:15,b:1,c:'var(--mouvement)'})+T(440,322,'+ CO (toxique) + suies',{s:14,c:'var(--mut)'})}
  if(p>.75)s+=bubble(120,350,360,'toute combustion carbonée libère du CO₂ (effet de serre)');return s}

const SL_C=[
 {title:'Le triangle du feu',dur:8,html:`<p>Une <b>combustion</b> est une transformation chimique exothermique entre un <b>combustible</b> et un <b>comburant</b> (le dioxygène de l’air). Pour démarrer, elle a besoin d’une <b>énergie d’activation</b>.</p><p>Si un côté du triangle disparaît, le feu s’éteint.</p>`,frame:triangle},
 {title:'Ajuster une équation de combustion',dur:12,html:`<p>Combustion complète d’un alcane ou d’un alcool :</p><p><b>combustible + O₂ → CO₂ + H₂O</b></p><p>On ajuste dans l’ordre : C, puis H, puis O. Si le coefficient de O₂ est fractionnaire, on multiplie tout par 2.</p>`,frame:p=>ajuste(p,2)},
 {title:'Une combustion est une oxydoréduction',dur:8,html:`<p>Le combustible est <b>oxydé</b> : c’est le réducteur. Le dioxygène est <b>réduit</b> : c’est l’oxydant.</p>`,frame:redox},
 {title:'Énergie libérée',dur:10,html:`<p>L’énergie chimique est convertie en énergie thermique. Convention : énergie perdue par le système comptée négativement, donc pour une combustion <b>E est négative</b>.</p><p class="f">E = n × E_{r}</p><p>E<sub>r</sub> : énergie molaire de réaction (J·mol⁻¹), négative.</p>`,frame:diagE},
 {title:'Le pouvoir calorifique',dur:10,html:`<p>Le <b>pouvoir calorifique</b> PC est l’énergie libérée par la combustion d’un kilogramme de combustible (J·kg⁻¹), positif par convention.</p><p class="f">E = − m × PC     PC = −\\frac{E_{r}}{M}</p>`,frame:pcs},
 {title:'Combustions et environnement',dur:9,html:`<ul><li>Toute combustion d’un composé carboné produit du CO₂, gaz à effet de serre.</li><li>Sans assez de dioxygène, la combustion est <b>incomplète</b> : monoxyde de carbone CO (très toxique) et suies.</li><li>Les combustibles fossiles ne sont pas renouvelables ; les biocarburants viennent de la biomasse.</li></ul>`,frame:incomplete}];

/* exercice guidé */
const FUELS=[['méthane','CH4',1,0,-890],['éthane','C2H6',2,0,-1560],['propane','C3H8',3,0,-2220],['butane','C4H10',4,0,-2880],['méthanol','CH4O',1,1,-726],['éthanol','C2H6O',2,1,-1367]];
const EXO={kick:'Exercice',vars:()=>{const F=PICK(FUELS);const n=F[2],al=F[3];const M=12*n+(2*n+2)+16*al;const m=PICK([10,20,50,100]);return{F,o:al?3*n/2:(3*n+1)/2,M,m,nmol:m/M,E:m/M*F[4]}},stages:[
 {title:'Les produits',kind:'choice',html:v=>`<p>On étudie la combustion complète du ${v.F[0]} ${sub(v.F[1])}.</p>`,q:'Quels sont les produits ?',opts:['CO₂ et H₂O','CO et H₂O','C et H₂'],a:0,hints:['Combustion complète : dioxyde de carbone et eau.'],frame:p=>triangle(1)},
 {title:'Ajuster le carbone',kind:'num',html:v=>`<p>${sub(v.F[1])} + … O₂ → … CO₂ + … H₂O</p>`,q:'Coefficient devant CO₂ ?',a:v=>v.F[2],tol:.001,hints:['Compte les atomes de carbone du combustible.'],frame:(p,c,v)=>T(300,200,sub(v.F[1])+' + … O₂ → … CO₂ + … H₂O',{s:24,b:1})},
 {title:'Ajuster l’oxygène',kind:'num',html:v=>`<p>${sub(v.F[1])} + … O₂ → ${v.F[2]>1?v.F[2]+' ':''}CO₂ + ${v.F[2]+1} H₂O</p>`,q:'Coefficient devant O₂ (éventuellement décimal) ?',a:v=>v.o,tol:.001,hints:['Compte les O dans les produits, retire ceux du combustible s’il y en a, puis divise par 2.'],frame:(p,c,v)=>T(300,200,sub(v.F[1])+' + … O₂ → '+(v.F[2]>1?v.F[2]+' ':'')+'CO₂ + '+(v.F[2]+1)+' H₂O',{s:24,b:1})},
 {title:'Quantité de combustible',kind:'num',html:v=>`<p>On brûle m = ${v.m} g de ${v.F[0]}. M = ${v.M} g·mol⁻¹.</p>`,q:'Calcule la quantité de matière brûlée.',u:'mol',a:v=>v.nmol,tol:.02,hints:['n = m / M.'],frame:p=>diagE(1)},
 {title:'Énergie libérée',kind:'num',html:v=>`<p>Énergie molaire de combustion : E<sub>r</sub> = ${v.F[4]} kJ·mol⁻¹ ; n = ${fr(v.nmol,3)} mol.</p>`,q:'Calcule l’énergie de réaction E (avec son signe).',u:'kJ',a:v=>v.E,tol:.02,hints:['E = n × E<sub>r</sub> : elle est négative.'],frame:p=>diagE(1)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Ajuster une équation de combustion.</li><li>Calculer l’énergie libérée : E = n E<sub>r</sub> = − m PC.</li><li>Expliquer les dangers d’une combustion incomplète.</li></ul></div><p>Dans <b>Manipuler</b>, mesure le pouvoir calorifique de l’éthanol.</p>`,frame:p=>pcs(1)}]};

/* paillasse : pouvoir calorifique de l’éthanol */
const DEF={title:'Mesurer le pouvoir calorifique de l’éthanol',kick:'Paillasse virtuelle : combustion',
mission(){return{me:PICK([200,250,300]),eff:PICK([.35,.4,.45]),m1:PICK([182.36,175.48,190.12]),T0:PICK([18.2,19.5,20.4])}},
init(){return{on:false,burn:0,w:[],th:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> une lampe à alcool chauffe une canette contenant <b>${M.me} g d’eau</b>. Pèse la lampe, relève la température, allume, puis éteins quand l’eau a gagné une vingtaine de degrés. Pèse de nouveau et relève la température finale. Calcule le <b>pouvoir calorifique expérimental</b> de l’éthanol, en MJ·kg⁻¹.</p><p class="small">c<sub>eau</sub> = 4 180 J·kg⁻¹·°C⁻¹. On suppose que toute l’énergie reçue par l’eau vient de la combustion.</p>`,
objs(){return[]},
temp(S,M){return M.T0+M.eff*29.7e6*S.burn/1000/(M.me/1000*4180)},
draw(S,M,E){let s=`<rect x="250" y="320" width="100" height="60" rx="10" style="fill:#e8eef5;stroke:var(--ink);stroke-width:2"/><rect x="292" y="300" width="16" height="22" style="fill:#ccc;stroke:var(--ink)"/>`+T(300,360,'éthanol',{s:12});
  if(S.on)s+=flame(300,298,1.3,Date.now()/1000);s+=`<line x1="200" x2="200" y1="120" y2="380" style="stroke:#777;stroke-width:5"/><line x1="200" x2="270" y1="170" y2="170" style="stroke:#777;stroke-width:4"/>`;
  s+=`<rect x="260" y="130" width="80" height="120" rx="10" style="fill:#c9ccd2;stroke:var(--ink);stroke-width:2"/><rect x="264" y="160" width="72" height="86" rx="6" style="fill:#9cc7ec;opacity:.7"/>`;
  s+=`<line x1="320" x2="320" y1="70" y2="230" style="stroke:#333;stroke-width:4"/><circle cx="320" cy="232" r="6" style="fill:#c33"/>`;
  s+=`<rect x="400" y="80" width="170" height="54" rx="8" style="fill:#111"/>`+T(485,116,fr(DEF.temp(S,M),1)+' °C',{s:22,b:1,c:'#7fffb0'});
  s+=`<rect x="400" y="300" width="170" height="54" rx="8" style="fill:#111"/>`+T(485,336,S.weigh!=null?fr(S.weigh,2)+' g':'balance',{s:20,b:1,c:'#7fffb0'});
  let y=60;s+=T(80,y,'relevés',{s:13,b:1});[...S.w.map(x=>'masse lampe : '+fr(x,2)+' g'),...S.th.map(x=>'θ : '+fr(x,1)+' °C')].forEach((t,i)=>s+=T(80,y+22+i*20,t,{s:12}));return s},
tick(dt,S){if(S.on){S.burn+=dt*.12;return true}return false},
controls(S,M){return[{label:'Expérience',items:[{t:S.on?'Éteindre la lampe':'Allumer la lampe',a:'fire'},{t:'Peser la lampe',a:'pese'},{t:'Relever la température',a:'temp'}]},{label:'Résultat',items:[{inp:'PC',ph:'PC =',u:'MJ/kg'},{t:'Vérifier',a:'check'}]}]},
act(a,S,M,E){if(a==='fire'){if(!S.on&&S.w.length===0)return E.err('Pèse la lampe avant de l’allumer.','order');S.on=!S.on;return E.say(S.on?'La lampe chauffe la canette…':'Lampe éteinte.')}
  if(a==='pese'){if(S.on)return E.err('Éteins la lampe avant de la peser.','hot');S.weigh=M.m1-S.burn;S.w.push(S.weigh);return true}
  if(a==='temp'){S.th.push(DEF.temp(S,M));return true}
  if(a==='check'){const dT=DEF.temp(S,M)-M.T0;if(S.w.length<2||S.th.length<2||S.burn<.3)return E.say('Il faut deux pesées et deux relevés de température, avant et après une chauffe suffisante.');const PC=M.me/1000*4180*dT/(S.burn/1000)/1e6,q=E.inp('PC');S.ans.PC=q;S.ans.ok=E.cmp(q,PC,Math.abs(q-PC)<=.05*PC);
   return S.ans.ok?E.ok('Exact : PC expérimental ≈ '+fr(PC,1)+' MJ/kg, bien en dessous de la valeur tabulée (29,7 MJ/kg) : une grande partie de l’énergie chauffe l’air.'):E.err('Q = m_eau × c × Δθ (m en kg) ; m brûlée = m₁ − m₂ ; PC = Q / m brûlée.','calc')}},
hint(S,M){if(!S.w.length)return 'Commence par peser la lampe et relever la température initiale.';if(S.burn<.3)return 'Allume la lampe et laisse chauffer.';if(S.on)return 'Éteins la lampe, puis pèse-la et relève la température.';return 'Q = m_eau c Δθ ; PC = Q / (m₁ − m₂), à convertir en MJ/kg.'},
bilan(S,M,E){return{items:[[S.w.length>=2,'Deux pesées de la lampe'],[S.th.length>=2,'Températures initiale et finale relevées'],[!E.has('order')&&!E.has('hot'),'Protocole respecté'],[!!S.ans.ok,'Pouvoir calorifique calculé']],html:'<p class="small">Les pertes thermiques expliquent l’écart avec la valeur tabulée.</p>'}},
demo:[['a','pese'],['a','temp'],['f',(S,M)=>{S.burn=1.6}],['a','pese'],['a','temp'],['i','PC',(S,M)=>(M.me/1000*4180*(DEF.temp(S,M)-M.T0)/(S.burn/1000)/1e6).toFixed(2).replace('.',',')],['a','check']]};

window.CHAP={num:12,level:'premiere',chip:'12',theme:'energie',themeName:'Première spé · L’énergie : conversions et transferts',title:'Combustions',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
