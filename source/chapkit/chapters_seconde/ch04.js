{
/* Seconde · Chapitre 4 · Modéliser une action mécanique */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
/* 1. action -> force */
function action(p){let s=`<line x1="20" x2="580" y1="300" y2="300" style="stroke:var(--ink);stroke-width:3"/>`;const x=lerp(250,420,ease(seg(p,.3,1)));s+=`<rect x="${x-40}" y="240" width="80" height="60" rx="8" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`;
  s+=`<g transform="translate(${x-120},210)"><circle cx="20" cy="0" r="12" style="fill:#f0c9a0;stroke:var(--ink)"/><line x1="20" y1="12" x2="20" y2="60" style="stroke:var(--ink);stroke-width:5"/><line x1="20" y1="30" x2="70" y2="45" style="stroke:var(--ink);stroke-width:5"/><line x1="20" y1="60" x2="5" y2="90" style="stroke:var(--ink);stroke-width:5"/><line x1="20" y1="60" x2="40" y2="90" style="stroke:var(--ink);stroke-width:5"/></g>`;
  if(p>.15)s+=arrow(x-40,270,x+50,270,'var(--energie)')+T(x+60,262,'F⃗_{main/caisse}',{s:15,b:1,c:'var(--energie)',a:'start'});
  if(p>.6)s+=T(300,80,'point d’application · direction · sens · valeur (en N)',{s:16,b:1,c:'var(--acc-ink)'});return s}
/* 2. contact / distance */
function types(p){let s='';s+=`<circle cx="160" cy="200" r="40" style="fill:#e3b443"/><circle cx="160" cy="80" r="14" style="fill:#3f86d6"/>`+arrow(160,98,160,150,'var(--mouvement)')+T(160,300,'à distance : poids, aimant',{s:14,b:1});
  if(p>.4)s+=`<line x1="360" x2="560" y1="250" y2="250" style="stroke:var(--ink);stroke-width:3"/><rect x="420" y="200" width="80" height="50" rx="6" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`+arrow(460,250,460,170,'var(--matiere)')+T(475,180,'R⃗',{s:15,b:1,a:'start',c:'var(--matiere)'})+T(460,300,'de contact : support, fil, main',{s:14,b:1});return s}
/* 3. actions réciproques */
function reciproque(p){let s='';s+=`<circle cx="160" cy="200" r="60" style="fill:#7fb0de"/>`+T(160,206,'Terre',{s:14,b:1})+`<circle cx="440" cy="200" r="22" style="fill:#e3b443"/>`+T(440,206,'pomme',{s:12,b:1});const k=ease(seg(p,.1,.5));
  s+=arrow(418,200,418-80*k,200,'var(--mouvement)')+T(360,180,'F⃗_{Terre/pomme}',{s:14,b:1,c:'var(--mouvement)'});if(p>.5){const k2=ease(seg(p,.5,.85));s+=arrow(220,200,220+80*k2,200,'var(--acc)')+T(280,240,'F⃗_{pomme/Terre}',{s:14,b:1,c:'var(--acc-ink)'})}
  if(p>.88)s+=bubble(90,320,420,'même direction, même valeur, sens opposés');return s}
/* 4. poids et masse */
function poids(p){let s='';[['Terre',9.81,'#7fb0de',130],['Lune',1.62,'#cfcfcf',300],['Mars',3.71,'#d9774b',470]].forEach(([n,g,c,x],i)=>{if(p<i*.25)return;s+=`<circle cx="${x}" cy="300" r="50" style="fill:${c}"/>`+T(x,310,n,{s:14,b:1})+`<rect x="${x-14}" y="150" width="28" height="28" rx="4" style="fill:var(--soft);stroke:var(--ink)"/>`;
   s+=arrow(x,164,x,164+g*8,'var(--mouvement)')+T(x,110,'m = 10 kg',{s:12})+T(x,130,'P = '+fr(10*g,1)+' N',{s:13,b:1,c:'var(--mouvement)'})});if(p>.8)s+=T(300,60,'P = m × g : la masse ne change pas, le poids si',{s:16,b:1,c:'var(--acc-ink)'});return s}
/* 5. gravitation */
function gravit(p){const d=lerp(360,160,ease(seg(p,0,.7)));const A=[300-d/2,210],B=[300+d/2,210];const F=Math.min(150,30*(360/d)**2/3);let s=`<circle cx="${A[0]}" cy="${A[1]}" r="34" style="fill:#7fb0de"/><circle cx="${B[0]}" cy="${B[1]}" r="20" style="fill:#cfcfcf"/>`;
  s+=arrow(A[0]+34,210,A[0]+34+F*.5,210,'var(--energie)')+arrow(B[0]-20,210,B[0]-20-F*.5,210,'var(--energie)');s+=T(300,80,'F = G m_{A} m_{B} ÷ d²',{s:22,b:1});s+=T(300,320,'d = '+fr(d/100,1)+' unités',{s:14,c:'var(--mut)'});if(p>.75)s+=T(300,360,'d divisée par 2 : F multipliée par 4',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 6. principe d’inertie */
function inertie(p){let s=`<rect x="20" y="260" width="560" height="14" style="fill:#dbe9f4;stroke:var(--line)"/>`;for(let i=0;i<8;i++){if(i/8>p)continue;const x=50+i*68;s+=`<rect x="${x-18}" y="242" width="36" height="18" rx="5" style="fill:var(--ink);opacity:${i===Math.min(7,Math.floor(p*8))?1:.25}"/>`}
  if(p>.3)s+=arrow(300,242,300,190,'var(--matiere)')+T(312,198,'R⃗',{s:15,b:1,c:'var(--matiere)',a:'start'})+arrow(300,251,300,310,'var(--mouvement)')+T(312,308,'P⃗',{s:15,b:1,c:'var(--mouvement)',a:'start'});
  if(p>.6)s+=T(300,90,'les forces se compensent',{s:17,b:1});if(p>.8)s+=T(300,120,'→ mouvement rectiligne uniforme (ou immobilité)',{s:15,b:1,c:'var(--acc-ink)'});return s}
const SL_C=[
 {title:'D’une action mécanique à une force',dur:9,html:`<p>Une action mécanique peut mettre en mouvement, modifier un mouvement ou déformer un objet. On la modélise par une <b>force</b>, un vecteur noté F⃗<sub>A/B</sub> :</p><ul><li>point d’application ;</li><li>direction et sens ;</li><li>valeur en <b>newtons (N)</b>, mesurée au dynamomètre.</li></ul>`,frame:action},
 {title:'Contact ou à distance',dur:8,html:`<ul><li>Actions <b>de contact</b> : les objets se touchent (support, fil, main).</li><li>Actions <b>à distance</b> : sans contact (poids, attraction gravitationnelle, aimant).</li></ul>`,frame:types},
 {title:'Le principe des actions réciproques',dur:9,html:`<p>Si A exerce une force sur B, alors B exerce sur A une force de même direction, de même valeur et de sens opposé :</p><p class="f"><span class="v">F</span><sub>B/A</sub> = −<span class="v">F</span><sub>A/B</sub></p>`,frame:reciproque},
 {title:'Le poids',dur:10,html:`<p>Le poids P⃗ : vertical, vers le bas (vers le centre de l’astre), de valeur</p><p class="f">P = m × g</p><p>P en N, m en kg, g en N/kg (g<sub>Terre</sub> = 9,81 N/kg). La masse ne dépend pas du lieu, le poids si.</p>`,frame:poids},
 {title:'L’interaction gravitationnelle',dur:10,html:`<p class="f">F_{A/B} = F_{B/A} = \\frac{G × m_{A} × m_{B}}{d²}</p><p>G = 6,67 × 10⁻¹¹ N·m²·kg⁻² ; d distance entre les centres, en m. Le poids à la surface d’un astre est dû à cette attraction.</p>`,frame:gravit},
 {title:'Le principe d’inertie',dur:9,html:`<p>Si les forces qui s’exercent sur un système <b>se compensent</b>, il est immobile ou en mouvement rectiligne uniforme, et réciproquement.</p>`,frame:inertie}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>({m:PICK([.5,2,5,12,60,75]),astre:PICK([['la Lune',1.62],['Mars',3.71],['Jupiter',24.8]]),mA:PICK([5.97e24]),mB:PICK([7.35e22]),d:3.84e8}),stages:[
 {title:'Le poids sur Terre',kind:'num',html:v=>`<p>Un objet a une masse m = ${fr(v.m,1)} kg. g = 9,81 N/kg.</p>`,q:'Calcule son poids sur Terre.',u:'N',a:v=>v.m*9.81,tol:.01,hints:['P = m × g.'],frame:poids},
 {title:'Sur un autre astre',kind:'num',html:v=>`<p>Le même objet est sur ${v.astre[0]} (g = ${fr(v.astre[1],2)} N/kg).</p>`,q:'Quelle est sa masse là-bas ?',u:'kg',a:v=>v.m,tol:.001,hints:['La masse ne dépend pas du lieu.'],frame:poids},
 {title:'Poids sur l’astre',kind:'num',html:v=>`<p>m = ${fr(v.m,1)} kg ; g = ${fr(v.astre[1],2)} N/kg.</p>`,q:'Calcule son poids sur cet astre.',u:'N',a:v=>v.m*v.astre[1],tol:.01,hints:['P = m × g.'],frame:poids},
 {title:'Terre et Lune',kind:'num',html:`<p>m<sub>Terre</sub> = 5,97 × 10²⁴ kg ; m<sub>Lune</sub> = 7,35 × 10²² kg ; d = 3,84 × 10⁸ m ; G = 6,67 × 10⁻¹¹ N·m²·kg⁻².</p>`,q:'Valeur de la force exercée par la Terre sur la Lune (écris par exemple 2,0×10^20) ?',u:'N',a:6.67e-11*5.97e24*7.35e22/3.84e8/3.84e8,tol:.02,hints:['F = G m<sub>A</sub> m<sub>B</sub> / d².'],frame:gravit},
 {title:'Actions réciproques',kind:'choice',html:`<p>La Terre attire la Lune avec la force calculée.</p>`,q:'La Lune attire-t-elle la Terre ?',opts:['oui, avec une force de même valeur','oui, mais avec une force beaucoup plus faible','non'],a:0,hints:['Principe des actions réciproques.'],frame:reciproque},
 {title:'Principe d’inertie',kind:'choice',html:`<p>Un parachutiste descend à vitesse constante, en ligne droite.</p>`,q:'Les forces qui s’exercent sur lui :',opts:['se compensent','ne se compensent pas'],a:0,frame:inertie},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Modéliser une action par une force.</li><li>Calculer un poids et une force gravitationnelle.</li><li>Utiliser le principe d’inertie.</li></ul></div><p>Dans <b>Manipuler</b>, mesure g au dynamomètre.</p>`,frame:poids}]};

/* paillasse : dynamomètre et masses marquées */
const MASSES=[50,100,200,500];
const DEF={views:[{id:'graph',t:()=>'📈 P = f(m)',empty:'Note au moins 2 mesures.',draw:(S,M)=>S.pts.length<2?'':plot(80,40,470,310,[0,1.2],[0,12],[{pts:S.pts,dots:1,c:'var(--mouvement)'}],'m (kg)','P (N)',{tx:[0,.2,.4,.6,.8,1,1.2],ty:[0,2,4,6,8,10,12]}).svg}],
title:'Mesurer l’intensité de la pesanteur',kick:'Paillasse virtuelle : dynamomètre',
mission(){return{g:PICK([9.81,9.78,9.83])}},
init(){return{hung:[],pts:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> accroche des masses marquées au dynamomètre, relève le poids P pour plusieurs masses, puis détermine l’<b>intensité de la pesanteur g</b> du laboratoire (P = m g).</p>`,
objs(){return[]},
m(S){return S.hung.reduce((a,b)=>a+b,0)/1000},
draw(S,M,E){const m=DEF.m(S);const P=m*M.g;let s=`<rect x="200" y="20" width="200" height="12" style="fill:#888"/><rect x="285" y="32" width="30" height="170" rx="6" style="fill:#f3f3f3;stroke:var(--ink);stroke-width:2"/>`;
  const ext=P*10;s+=`<rect x="290" y="${40+ext}" width="20" height="6" style="fill:var(--mouvement)"/>`;for(let i=0;i<=10;i+=1)s+=`<line x1="285" x2="${i%5?293:298}" y1="${40+i*15}" y2="${40+i*15}" style="stroke:var(--ink)"/>`+(i%2?'':T(275,44+i*15,String(i/1),{s:10,a:'end'}));s+=T(330,52,'N',{s:12,b:1,a:'start'});
  s+=`<line x1="300" x2="300" y1="202" y2="${222+ext*0}" style="stroke:var(--ink);stroke-width:2"/>`;let y=222;S.hung.forEach(g=>{const h=12+Math.sqrt(g)*1.6;s+=`<rect x="${300-14-g/40}" y="${y}" width="${28+g/20}" height="${h}" rx="3" style="fill:#b9a26b;stroke:var(--ink)"/>`+T(300,y+h/2+4,g+' g',{s:10,b:1});y+=h});
  s+=`<rect x="420" y="60" width="160" height="56" rx="8" style="fill:#111"/>`+T(500,96,'P = '+fr(P,2)+' N',{s:18,b:1,c:'#7fffb0'})+T(500,140,'m = '+fr(m*1000,0)+' g',{s:14,b:1});
  if(S.pts.length){s+=T(110,60,'relevés',{s:13,b:1});S.pts.slice(-6).forEach((q,i)=>s+=T(110,82+i*18,fr(q[0]*1000,0)+' g → '+fr(q[1],2)+' N',{s:12}))}return s},
controls(S,M){return[{label:'Accrocher',items:MASSES.map(g=>({t:'+ '+g+' g',a:'h'+g})).concat([{t:'Tout décrocher',a:'clr'}])},{label:'Mesures',items:[{t:'Noter (m ; P)',a:'note'}]},{label:'Résultat',items:[{inp:'g',ph:'g =',u:'N/kg'},{t:'Vérifier',a:'check'}]}]},
act(a,S,M,E){if(a[0]==='h'){const g=+a.slice(1);if(DEF.m(S)+g/1000>1.01)return E.err('Attention : le dynamomètre est gradué jusqu’à 10 N. Ne le surcharge pas.','over');S.hung.push(g);return true}
  if(a==='clr'){S.hung=[];return true}if(a==='note'){const m=DEF.m(S);if(!m)return E.say('Accroche d’abord une masse.');if(S.pts.some(q=>Math.abs(q[0]-m)<1e-9))return E.say('Déjà noté.');S.pts.push([m,Math.round(m*M.g*100)/100]);return true}
  if(a==='check'){if(S.pts.length<3)return E.say('Relève au moins 3 mesures.');const g=E.inp('g');S.ans.g=g;S.ans.ok=E.cmp(g,M.g,Math.abs(g-M.g)<=.1);return S.ans.ok?E.ok('Exact : g ≈ '+fr(M.g,2)+' N/kg (pente de la droite P = f(m)).'):E.err('g = P / m, avec m en kg : c’est la pente de la droite.','g')}},
hint(S,M){if(S.pts.length<3)return 'Accroche différentes masses et note (m ; P) à chaque fois.';return 'g = P / m (m en kg).'},
bilan(S,M,E){return{items:[[S.pts.length>=3,'Au moins 3 mesures'],[!E.has('over'),'Dynamomètre non surchargé'],[!!S.ans.ok,'Intensité de la pesanteur trouvée','g = '+fr(M.g,2)+' N/kg']],html:'<p class="small">P est proportionnel à m : la droite passe par l’origine.</p>'}},
demo:[['a','h100'],['a','note'],['a','h200'],['a','note'],['a','h500'],['a','note'],['i','g',(S,M)=>fr(M.g,2)],['a','check']]};

window.CHAP={num:4,level:'seconde',chip:'4',theme:'mouvement',themeName:'Seconde · Mouvement et interactions',title:'Modéliser une action mécanique',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
