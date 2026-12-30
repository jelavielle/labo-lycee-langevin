{
/* Première spécialité · Chapitre 13 · Cohésion et solubilité */
const {t:T,arrow,bubble,ease,seg,lerp}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const sub=s=>s.replace(/(\d+)/g,m=>m.replace(/\d/g,c=>'₀₁₂₃₄₅₆₇₈₉'[c]));
const ion=(x,y,r,c,t)=>`<circle cx="${x}" cy="${y}" r="${r}" style="fill:${c};stroke:var(--ink);stroke-width:1.2"/>`+T(x,y+5,t,{s:r>14?14:11,b:1,c:'#fff'});
const Na=(x,y)=>ion(x,y,11,'var(--acc)','+'),Cl=(x,y)=>ion(x,y,17,'var(--matiere)','−');
/* molécule d’eau orientée : angle a (rad) = direction des H */
const eau=(x,y,a,k=1)=>{const h1=[x+13*k*Math.cos(a-.9),y+13*k*Math.sin(a-.9)],h2=[x+13*k*Math.cos(a+.9),y+13*k*Math.sin(a+.9)];return `<circle cx="${h1[0]}" cy="${h1[1]}" r="${5*k}" style="fill:#fff;stroke:var(--ink)"/><circle cx="${h2[0]}" cy="${h2[1]}" r="${5*k}" style="fill:#fff;stroke:var(--ink)"/><circle cx="${x}" cy="${y}" r="${8*k}" style="fill:var(--mouvement);stroke:var(--ink)"/>`};
/* 1. cristal ionique */
function cristal(p){let s='';const k=ease(seg(p,0,.6));for(let i=0;i<6;i++)for(let j=0;j<5;j++){if((i*5+j)/30>k)continue;const x=70+i*44,y=80+j*44;s+=(i+j)%2?Na(x,y):Cl(x,y)}
  if(p>.65)s+=T(470,140,'NaCl (s)',{s:22,b:1})+T(470,175,'empilement régulier',{s:14})+T(470,195,'de cations Na⁺ et d’anions Cl⁻',{s:14});if(p>.8)s+=bubble(90,350,420,'cohésion : attraction électrostatique entre ions de signes opposés');return s}
/* 2. interactions intermoléculaires : liaisons H dans la glace */
function liaisonsH(p){let s='';const n=5,C=[260,200],R=110;const P=[];for(let i=0;i<n;i++){const a=-Math.PI/2+i*2*Math.PI/n;P.push([C[0]+R*Math.cos(a),C[1]+R*Math.sin(a)])}
  P.forEach((q,i)=>{const nx=P[(i+1)%n];const d=Math.atan2(nx[1]-q[1],nx[0]-q[0]);s+=eau(q[0],q[1],d+.9,1.6);const h=[q[0]+20.8*Math.cos(d),q[1]+20.8*Math.sin(d)];
   if(p>.3+i*.08){const L=Math.hypot(nx[0]-h[0],nx[1]-h[1]),u=[(nx[0]-h[0])/L,(nx[1]-h[1])/L];s+=`<line x1="${h[0]+u[0]*9}" y1="${h[1]+u[1]*9}" x2="${nx[0]-u[0]*15}" y2="${nx[1]-u[1]*15}" style="stroke:var(--acc);stroke-width:2.5;stroke-dasharray:4 4"/>`}});
  if(p>.7)s+=T(300,360,'liaisons hydrogène (pointillés) : H lié à O, N, F ↔ O, N, F avec doublet non liant',{s:14,b:1,c:'var(--acc-ink)'});
  s+=T(500,60,'énergies (kJ/mol)',{s:13,b:1});[['covalente','≈ 400'],['hydrogène','≈ 20'],['Van der Waals','1 à 10']].forEach(([n,v],i)=>{if(p>.5+i*.1)s+=T(500,85+i*22,n+' : '+v,{s:13})});return s}
/* 3. dissolution : dissociation, solvatation, dispersion */
function dissolution(p){let s=`<rect x="40" y="40" width="520" height="340" rx="16" style="fill:#e9f3fb;stroke:var(--line)"/>`;const st=p<.33?0:p<.66?1:2;
  const P=[];for(let i=0;i<4;i++)for(let j=0;j<3;j++)P.push([120+i*38,240+j*38,(i+j)%2]);
  const free=Math.floor(ease(seg(p,.1,.9))*6);
  P.forEach((q,n)=>{let [x,y,na]=q;if(n<free){const tgt=[[310,110],[480,100],[500,240],[380,320],[300,230],[510,345]][n];const k=ease(seg(p,.1+n*.12,.4+n*.12));x=lerp(x,tgt[0],k);y=lerp(y,tgt[1],k);if(k>.6){for(let m=0;m<5;m++){const a=m*2*Math.PI/5;s+=eau(x+28*Math.cos(a),y+28*Math.sin(a),na?a:a+Math.PI,1)}}}
   s+=na?Na(x,y):Cl(x,y)});
  s+=T(300,30,['① dissociation','② solvatation (hydratation)','③ dispersion'][st],{s:17,b:1,c:'var(--acc-ink)'});if(p>.4)s+=T(170,370,'O (−) vers Na⁺, H (+) vers Cl⁻',{s:12,c:'var(--mut)'});return s}
/* 4. équation de dissolution et concentrations */
function equation(p,sp=['FeI2','Fe²⁺','I⁻',1,2]){const [f,c,a,nc,na]=sp;let s=T(300,90,sub(f)+' (s) → '+(nc>1?nc+' ':'')+c+' (aq) + '+(na>1?na+' ':'')+a+' (aq)',{s:24,b:1});
  if(p>.35)s+=T(300,160,'conservation des éléments et des charges',{s:15,c:'var(--mut)'});if(p>.55)s+=T(300,230,'['+c+'] = '+(nc>1?nc+' ':'')+'c',{s:22,b:1,c:'var(--acc-ink)'});if(p>.7)s+=T(300,280,'['+a+'] = '+(na>1?na+' ':'')+'c',{s:22,b:1,c:'var(--matiere)'});
  if(p>.85)s+=bubble(160,330,280,'c : concentration apportée en soluté');return s}
/* 5. qui se ressemble s’assemble */
function semblable(p){let s='';const tubes=[['eau + sel',0,'var(--acc)'],['eau + huile',1,'var(--energie)'],['cyclohexane + diiode',0,'#a14fb0']];tubes.forEach(([n,two,c],i)=>{const x=130+i*170;s+=`<path d="M${x-30} 80 L${x-30} 300 Q${x-30} 330 ${x} 330 Q${x+30} 330 ${x+30} 300 L${x+30} 80" style="fill:none;stroke:var(--ink);stroke-width:2"/>`;
  const k=ease(seg(p,i*.2,i*.2+.4));if(two)s+=`<path d="M${x-28} 160 L${x+28} 160 L${x+28} 230 L${x-28} 230Z" style="fill:${c};opacity:${.5*k}"/><path d="M${x-28} 230 L${x+28} 230 L${x+28} 300 Q${x+28} 328 ${x} 328 Q${x-28} 328 ${x-28} 300Z" style="fill:#9cc7ec;opacity:.6"/>`;else s+=`<path d="M${x-28} 160 L${x+28} 160 L${x+28} 300 Q${x+28} 328 ${x} 328 Q${x-28} 328 ${x-28} 300Z" style="fill:${c};opacity:${.15+.35*k}"/>`;
  s+=T(x,360,n,{s:13,b:1})+T(x,380,two?'non miscibles':'une seule phase',{s:12,c:'var(--mut)'})});if(p>.75)s+=bubble(110,20,380,'polaire dans polaire, apolaire dans apolaire');return s}
/* ampoule à décanter */
function ampoule(x,y,{up='#f3e6a0',lo='#9cc7ec',split=.5,tilt=0,cap=true,iodeUp=0,iodeLo=1,lvl=1}={}){let s=`<g transform="rotate(${tilt} ${x} ${y+110})">`;const body=`M${x-14} ${y} L${x-14} ${y+20} C ${x-60} ${y+60}, ${x-50} ${y+160}, ${x} ${y+200} C ${x+50} ${y+160}, ${x+60} ${y+60}, ${x+14} ${y+20} L${x+14} ${y}`;
  const top=y+200-170*lvl,mid=y+200-170*lvl*(1-split)-0;const clipId='am'+Math.round(x)+Math.round(y);s+=`<clipPath id="${clipId}"><path d="${body} Z"/></clipPath>`;
  if(lvl>0){s+=`<rect x="${x-60}" y="${mid}" width="120" height="${y+202-mid}" clip-path="url(#${clipId})" style="fill:${lo}"/><rect x="${x-60}" y="${top}" width="120" height="${mid-top}" clip-path="url(#${clipId})" style="fill:${up}"/>`;
   if(iodeLo)s+=`<rect x="${x-60}" y="${mid}" width="120" height="${y+202-mid}" clip-path="url(#${clipId})" style="fill:#a14fb0;opacity:${.55*iodeLo}"/>`;if(iodeUp)s+=`<rect x="${x-60}" y="${top}" width="120" height="${mid-top}" clip-path="url(#${clipId})" style="fill:#a14fb0;opacity:${.7*iodeUp}"/>`}
  s+=`<path d="${body}" style="fill:none;stroke:var(--ink);stroke-width:2.5"/><line x1="${x}" x2="${x}" y1="${y+200}" y2="${y+250}" style="stroke:var(--ink);stroke-width:4"/><rect x="${x-10}" y="${y+218}" width="20" height="10" rx="3" style="fill:#555"/>`;if(cap)s+=`<rect x="${x-12}" y="${y-14}" width="24" height="16" rx="4" style="fill:#555"/>`;return s+'</g>'}
/* 6. extraction */
function extraction(p){const k=ease(seg(p,.3,.75));const tilt=p>.15&&p<.55?40*Math.sin((p-.15)*40):0;let s=ampoule(300,60,{split:.45,tilt,iodeLo:1-k,iodeUp:k});s+=`<line x1="380" x2="380" y1="60" y2="330" style="stroke:#777;stroke-width:5"/>`;
  s+=T(110,120,'phase supérieure :',{s:13,b:1})+T(110,140,'cyclohexane (d = 0,78)',{s:13})+T(110,250,'phase inférieure :',{s:13,b:1})+T(110,270,'eau (d = 1,00)',{s:13});
  s+=T(300,20,p<.15?'① verser, robinet fermé':p<.55?'② boucher, agiter, dégazer':p<.8?'③ laisser décanter':'④ recueillir les phases',{s:16,b:1,c:'var(--acc-ink)'});if(p>.85)s+=bubble(380,340,210,'le diiode est passé dans le cyclohexane');return s}
/* 7. savon et micelle */
function savon(p){let s='';const ix=(x,y,a,L=46)=>`<line x1="${x}" y1="${y}" x2="${x+L*Math.cos(a)}" y2="${y+L*Math.sin(a)}" style="stroke:var(--ink);stroke-width:3"/><circle cx="${x}" cy="${y}" r="8" style="fill:var(--mouvement)"/>`;
  s+=ix(80,90,0)+T(90,70,'tête −COO⁻ : hydrophile',{s:13,b:1,c:'var(--mouvement)',a:'start'})+T(140,115,'queue carbonée : lipophile',{s:13,b:1,a:'start'});
  const k=ease(seg(p,.2,.7));s+=`<circle cx="330" cy="250" r="${50*k}" style="fill:#f3d36b;opacity:.8"/>`;if(p>.2){const n=14;for(let i=0;i<n;i++){const a=i*2*Math.PI/n;const R=lerp(170,100,k);s+=ix(330+R*Math.cos(a),250+R*Math.sin(a),a+Math.PI,46)}}
  if(p>.75)s+=T(330,380,'micelle : la graisse est enfermée, les têtes restent dans l’eau',{s:14,b:1,c:'var(--acc-ink)'});return s}

const SL_C=[
 {title:'Le solide ionique',dur:8,html:`<p>Un solide ionique est un empilement régulier de <b>cations</b> et d’<b>anions</b>. Il est électriquement neutre : sa formule statistique donne les proportions (NaCl, CaCl₂…).</p><p>Sa cohésion vient de l’attraction électrostatique entre ions de signes opposés.</p>`,frame:cristal},
 {title:'Le solide moléculaire',dur:10,html:`<p>Sa cohésion est assurée par des interactions intermoléculaires :</p><ul><li><b>Van der Waals</b> : entre toutes les molécules, plus fortes pour les molécules polaires et grosses ;</li><li><b>liaisons hydrogène</b> : H lié à O, N ou F, attiré par un autre O, N ou F porteur d’un doublet non liant.</li></ul><p>Un changement d’état rompt ces interactions, pas les liaisons covalentes.</p>`,frame:liaisonsH},
 {title:'Dissoudre un solide ionique',dur:12,html:`<p>L’eau, polaire, dissout bien les solides ioniques, en trois étapes :</p><ol><li><b>dissociation</b> : les ions se séparent ;</li><li><b>solvatation</b> : chaque ion s’entoure de molécules d’eau orientées ;</li><li><b>dispersion</b> dans toute la solution.</li></ol>`,frame:dissolution},
 {title:'Équation et concentrations des ions',dur:9,html:`<p>On ajuste pour conserver éléments et charges. Exemple :</p><p><b>FeI₂ (s) → Fe²⁺ (aq) + 2 I⁻ (aq)</b></p><p>Pour une concentration apportée c : [Fe²⁺] = c et [I⁻] = 2c.</p>`,frame:p=>equation(p)},
 {title:'Qui se ressemble s’assemble',dur:9,html:`<ul><li>Une espèce polaire ou ionique se dissout dans un solvant <b>polaire</b> (eau, éthanol).</li><li>Une espèce apolaire se dissout dans un solvant <b>apolaire</b> (cyclohexane, huile).</li></ul><p>Deux liquides sont <b>miscibles</b> s’ils forment une seule phase.</p>`,frame:semblable},
 {title:'L’extraction par solvant',dur:12,html:`<p>Le solvant extracteur doit :</p><ul><li>ne pas être miscible avec le solvant initial ;</li><li>mieux dissoudre l’espèce à extraire ;</li><li>présenter le moins de dangers possible.</li></ul><p>Dans l’ampoule à décanter, la phase la <b>moins dense</b> est au-dessus.</p>`,frame:extraction},
 {title:'Les espèces amphiphiles : le savon',dur:9,html:`<p>Un ion carboxylate R–COO⁻ à longue chaîne est <b>amphiphile</b> : tête hydrophile, queue lipophile.</p><p>Dans l’eau, les queues pénètrent dans la graisse : il se forme une <b>micelle</b>, dispersée dans l’eau.</p>`,frame:savon}];

/* exercice guidé */
const SOLIDS=[['NaCl','Na⁺','Cl⁻',1,1],['CaCl2','Ca²⁺','Cl⁻',1,2],['Na2SO4','Na⁺','SO₄²⁻',2,1],['FeI2','Fe²⁺','I⁻',1,2],['AlCl3','Al³⁺','Cl⁻',1,3],['K2SO4','K⁺','SO₄²⁻',2,1],['FeCl3','Fe³⁺','Cl⁻',1,3]];
const SOLV=[['eau',1.00,'oui','faible','—'],['cyclohexane',0.78,'non','très bonne','nocif'],['éthanol',0.79,'oui','bonne','inflammable']];
const EXO={kick:'Exercice',vars:()=>{const S=PICK(SOLIDS),c=PICK([.02,.05,.1,.2]);return{S,c,which:Math.random()<.5?0:1}},stages:[
 {title:'Équation de dissolution',kind:'num',html:v=>`<p>On dissout du ${sub(v.S[0])} dans l’eau.</p><p>${sub(v.S[0])} (s) → … ${v.S[1]} (aq) + … ${v.S[2]} (aq)</p>`,q:v=>`Coefficient devant ${v.S[2]} ?`,a:v=>v.S[4],tol:.001,hints:['La solution doit rester électriquement neutre.'],frame:(p,c,v)=>T(300,200,sub(v.S[0])+' (s) → … '+v.S[1]+' + … '+v.S[2],{s:24,b:1})},
 {title:'Concentration d’un ion',kind:'num',html:v=>`<p>Concentration apportée : c = ${fr(v.c,2)} mol·L⁻¹.</p><p>${sub(v.S[0])} (s) → ${v.S[3]>1?v.S[3]+' ':''}${v.S[1]} (aq) + ${v.S[4]>1?v.S[4]+' ':''}${v.S[2]} (aq)</p>`,q:v=>`Calcule [${v.which?v.S[2]:v.S[1]}].`,u:'mol·L⁻¹',a:v=>v.c*(v.which?v.S[4]:v.S[3]),tol:.01,hints:['Multiplie c par le nombre stœchiométrique de l’ion.'],frame:(p,c,v)=>equation(1,[v.S[0],v.S[1],v.S[2],v.S[3],v.S[4]])},
 {title:'Liaison hydrogène',kind:'choice',html:`<p>On compare l’eau H₂O et le sulfure d’hydrogène H₂S, de structures voisines.</p>`,q:'Pourquoi l’eau bout-elle à bien plus haute température ?',opts:['ses molécules forment des liaisons hydrogène','ses liaisons covalentes sont plus solides','elle est plus lourde'],a:0,why:['','Une ébullition ne casse pas les liaisons covalentes.','H₂S est plus lourde que H₂O.'],hints:['O est très électronégatif, S beaucoup moins.'],frame:p=>liaisonsH(1)},
 {title:'Choisir un solvant extracteur',kind:'choice',html:`<p>On veut extraire le diiode d’une eau iodée.</p><table class="t"><tr><th>solvant</th><th>densité</th><th>miscible à l’eau</th><th>solubilité du diiode</th><th>danger</th></tr>${SOLV.map(r=>`<tr><td>${r[0]}</td><td>${fr(r[1],2)}</td><td>${r[2]}</td><td>${r[3]}</td><td>${r[4]}</td></tr>`).join('')}</table>`,q:'Quel solvant choisir ?',opts:['cyclohexane','éthanol'],a:0,why:['','L’éthanol est miscible à l’eau : pas deux phases.'],hints:['Il faut deux phases distinctes.'],frame:p=>semblable(1)},
 {title:'Position des phases',kind:'choice',html:`<p>Après décantation, l’ampoule contient de l’eau (d = 1,00) et du cyclohexane (d = 0,78).</p>`,q:'Où se trouve le cyclohexane ?',opts:['en haut','en bas'],a:0,hints:['La phase la moins dense surnage.'],frame:p=>ampoule(300,80,{split:.45,iodeUp:1,iodeLo:.1})},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Expliquer la cohésion d’un solide.</li><li>Écrire une équation de dissolution et calculer les concentrations des ions.</li><li>Choisir un solvant extracteur.</li></ul></div><p>Dans <b>Manipuler</b>, réalise toi-même l’extraction.</p>`,frame:p=>savon(1)}]};

/* paillasse : extraction du diiode */
const SV={cyclo:{n:'cyclohexane',d:.78,mis:false,sol:1,dang:0},dcm:{n:'dichlorométhane',d:1.33,mis:false,sol:1,dang:1},etoh:{n:'éthanol',d:.79,mis:true,sol:.8,dang:0}};
const DEF={title:'Extraire le diiode d’une eau iodée',kick:'Paillasse virtuelle : ampoule à décanter',
mission(){return{}},
init(){return{solv:null,stage:0,shake:0,gas:0,deg:0,cap:false,dec:0,collect:null,ans:{}}},
missionHTML:()=>`<p><b>Mission :</b> extraire le diiode d’une solution aqueuse. Choisis le solvant extracteur le plus adapté (non miscible, bonne solubilité, peu dangereux), réalise l’extraction en dégazant, puis recueille la <b>phase organique</b> qui contient le diiode.</p><table class="t"><tr><th>solvant</th><th>d</th><th>miscible à l’eau</th><th>danger</th></tr><tr><td>cyclohexane</td><td>0,78</td><td>non</td><td>nocif, inflammable</td></tr><tr><td>dichlorométhane</td><td>1,33</td><td>non</td><td>cancérogène suspecté</td></tr><tr><td>éthanol</td><td>0,79</td><td>oui</td><td>inflammable</td></tr></table>`,
objs(){return[]},
draw(S,M,E){const sv=S.solv&&SV[S.solv];const k=Math.min(1,S.shake/3);let up='#9cc7ec',lo='#9cc7ec',split=.0001,iu=0,il=1,lvl=.5;
  if(sv){lvl=1;if(sv.mis){split=.0001;il=.6}else{split=.45;const org=sv.d<1;up=org?'#f3e6a0':'#9cc7ec';lo=org?'#9cc7ec':'#e9e3c8';const mixK=S.dec?1:0;iu=org?k:1-k;il=org?1-k:k;if(!S.dec&&S.shake>0&&S.stage===2){split=.0001;iu=0;il=.5}}}
  let s=ampoule(300,70,{up,lo,split,iodeUp:iu,iodeLo:il,lvl,cap:S.cap,tilt:E.ap('sh')?40*Math.sin(E.ap('sh')*4*Math.PI):E.ap('dg')?-150*Math.sin(E.ap('dg')*Math.PI):0});s+=`<line x1="380" x2="380" y1="40" y2="360" style="stroke:#777;stroke-width:5"/>`;
  if(S.collect){s+=`<rect x="270" y="330" width="60" height="60" rx="6" style="fill:${S.collect==='org'?'#c9a3d6':'#d6e9f7'};stroke:var(--ink)"/>`+T(300,405,'bécher : phase '+(S.collect==='org'?'organique':'aqueuse'),{s:12})}
  if(S.gas>2)s+=T(300,30,'⚠ pression dans l’ampoule : dégaze !',{s:15,b:1,c:'var(--mouvement)'});if(sv)s+=T(120,80,'solvant : '+sv.n,{s:14,b:1});return s},
controls(S,M){return[{label:'Solvant extracteur',items:[{t:'cyclohexane',a:'s_cyclo'},{t:'dichlorométhane',a:'s_dcm'},{t:'éthanol',a:'s_etoh'}]},{label:'Extraction',items:[{t:'Boucher',a:'cap'},{t:'Agiter',a:'shake'},{t:'Dégazer',a:'deg'},{t:'Décanter (ôter le bouchon)',a:'dec'}]},{label:'Recueillir',items:[{t:'Phase du haut',a:'c_up'},{t:'Phase du bas',a:'c_lo'}]}]},
act(a,S,M,E){if(a.startsWith('s_')){if(S.stage>0)return E.say('Le solvant est déjà versé.');S.solv=a.slice(2);S.stage=1;const sv=SV[S.solv];if(sv.mis)return E.err('L’éthanol est miscible à l’eau : une seule phase, l’extraction est impossible.','solv');if(sv.dang)E.err('Le dichlorométhane fonctionne mais il est plus dangereux : préfère le cyclohexane.','danger');return E.say('Solvant versé : '+sv.n+'.')}
  if(!S.solv)return E.say('Choisis d’abord un solvant.');
  if(a==='cap'){S.cap=true;S.stage=Math.max(S.stage,1);return E.say('Ampoule bouchée.')}
  if(a==='shake'){if(!S.cap)return E.err('Bouche l’ampoule avant d’agiter !','cap');if(S.gas>=2)return E.err('La pression monte : dégaze avant d’agiter encore.','gas');S.shake++;S.gas++;S.stage=2;E.anim('sh',.9);return E.say('Tu agites l’ampoule…')}
  if(a==='deg'){if(!S.cap)return E.say('Il n’y a rien à dégazer : l’ampoule est ouverte.');S.gas=0;S.deg++;E.anim('dg',.9);return E.say('Robinet ouvert vers le haut : le gaz s’échappe.')}
  if(a==='dec'){if(S.shake<3)return E.say('Agite encore (au moins 3 fois, en dégazant).');S.cap=false;S.dec=1;S.stage=3;return E.ok('Les deux phases se séparent.')}
  if(a==='c_up'||a==='c_lo'){if(!S.dec)return E.say('Laisse d’abord décanter.');const sv=SV[S.solv];const orgUp=sv.d<1;const isOrg=(a==='c_up')===orgUp;S.collect=isOrg?'org':'aq';S.ans.ok=isOrg;return isOrg?E.ok('Exact : la phase organique, violette, contient le diiode.'):E.err('Ce n’est pas la phase organique : compare les densités.','phase')}},
hint(S,M){if(!S.solv)return 'Il faut un solvant non miscible à l’eau, qui dissout bien le diiode et peu dangereux.';if(!S.cap)return 'Bouche l’ampoule.';if(S.shake<3)return 'Agite, en dégazant régulièrement.';if(!S.dec)return 'Ôte le bouchon et laisse décanter.';return 'La phase la moins dense est au-dessus.'},
bilan(S,M,E){return{items:[[S.solv==='cyclo','Solvant adapté choisi','cyclohexane'],[S.deg>=1&&!E.has('gas'),'Dégazage régulier'],[!E.has('cap'),'Ampoule bouchée pour agiter'],[!!S.ans.ok,'Phase organique recueillie']],html:'<p class="small">Le diiode, apolaire, est bien plus soluble dans le cyclohexane que dans l’eau.</p>'}},
demo:[['a','s_cyclo'],['a','cap'],['a','shake'],['a','deg'],['a','shake'],['a','deg'],['a','shake'],['a','deg'],['a','dec'],['a','c_up']]};

window.CHAP={num:13,level:'premiere',chip:'13',theme:'matiere',themeName:'Première spé · Constitution et transformations de la matière',title:'Cohésion et solubilité',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
