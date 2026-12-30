{
/* Première spécialité · Chapitre 15 · Interactions fondamentales et champs */
const {t:T,arrow,bubble,ease,seg,lerp}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const sci=(x,d=1)=>{const e=Math.floor(Math.log10(Math.abs(x)));const m=x/10**e;return fr(m,d)+' × 10'+String(e).replace('-','⁻').replace(/\d/g,c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c])};
const chg=(x,y,q,r=20)=>`<circle cx="${x}" cy="${y}" r="${r}" style="fill:${q>0?'var(--mouvement)':'var(--acc)'};stroke:var(--ink);stroke-width:1.5"/>`+T(x,y+6,q>0?'+':'−',{s:20,b:1,c:'#fff'});
/* 1. électrisation par frottement */
function frottement(p){let s='';const k=ease(seg(p,0,.6));const rx=lerp(140,300,Math.abs(Math.sin(k*Math.PI*3)));s+=`<rect x="${rx-110}" y="170" width="220" height="26" rx="13" style="fill:#d9b98a;stroke:var(--ink)"/>`+T(rx,165,'règle',{s:12,c:'var(--mut)'});
  s+=`<rect x="330" y="196" width="140" height="70" rx="20" style="fill:#e5e5e5;stroke:var(--ink)"/>`+T(400,290,'chiffon',{s:12,c:'var(--mut)'});const n=Math.floor(k*6);
  for(let i=0;i<6;i++){const moved=i<n;const x=moved?rx-90+i*30:350+i*18,y=moved?183:232;s+=`<circle cx="${x}" cy="${y}" r="7" style="fill:var(--acc)"/>`+T(x,y+4,'−',{s:11,b:1,c:'#fff'})}
  if(p>.65)s+=T(150,90,'la règle gagne des électrons : chargée −',{s:15,b:1,c:'var(--acc-ink)'})+T(450,340,'le chiffon en perd : chargé +',{s:15,b:1,c:'var(--mouvement)'});if(p>.85)s+=bubble(90,370,420,'électrisation : transfert d’électrons, q = n × e');return s}
/* 2. loi de Coulomb */
function coulomb(p,same=false){const d=lerp(320,120,ease(seg(p,0,.7)));const A=[300-d/2,200],B=[300+d/2,200];const F=Math.min(140,26*(320/d)**2/2.6);let s='';
  s+=chg(A[0],A[1],1)+chg(B[0],B[1],same?1:-1);const dir=same?-1:1;s+=arrow(A[0]+(dir>0?22:-22),200,A[0]+dir*(22+F*.5),200,'var(--energie)')+arrow(B[0]-(dir>0?22:-22),200,B[0]-dir*(22+F*.5),200,'var(--energie)');
  s+=T(A[0],250,'q_{A}',{s:14,b:1})+T(B[0],250,'q_{B}',{s:14,b:1});s+=`<line x1="${A[0]}" x2="${B[0]}" y1="290" y2="290" style="stroke:var(--mut)"/>`+T(300,312,'d',{s:15,b:1});
  s+=T(300,80,'F = k |q_{A} q_{B}| / d²',{s:22,b:1});if(p>.5)s+=T(300,120,'d divisée par 2 → F multipliée par 4',{s:15,b:1,c:'var(--acc-ink)'});if(p>.8)s+=bubble(150,350,300,same?'même signe : répulsion':'signes contraires : attraction');return s}
/* 3. gravitation vs électrostatique */
function compare(p){let s='';s+=`<circle cx="150" cy="200" r="16" style="fill:var(--mouvement)"/>`+T(150,206,'+',{s:16,b:1,c:'#fff'});const a=p*8;s+=`<circle cx="150" cy="200" r="80" style="fill:none;stroke:var(--line);stroke-dasharray:4 4"/>`+`<circle cx="${150+80*Math.cos(a)}" cy="${200+80*Math.sin(a)}" r="7" style="fill:var(--acc)"/>`;
  s+=T(150,320,'atome : l’électrostatique domine',{s:14,b:1});s+=`<circle cx="430" cy="200" r="40" style="fill:#e3b443"/>`+`<circle cx="${430+130*Math.cos(a/4)}" cy="${200+130*Math.sin(a/4)}" r="12" style="fill:#3f86d6"/>`+T(430,360,'astres neutres : la gravitation domine',{s:14,b:1});
  if(p>.5)s+=T(300,40,'interaction gravitationnelle : toujours attractive',{s:18,b:1,c:'var(--acc-ink)'});return s}
/* 4. champ créé par une charge ponctuelle */
function radial(p,q=1){let s='';const C=[300,210];const k=ease(seg(p,.1,.7));for(let i=0;i<12;i++){const a=i*Math.PI/6;const r1=30,r2=30+150*k;const x1=C[0]+r1*Math.cos(a),y1=C[1]+r1*Math.sin(a),x2=C[0]+r2*Math.cos(a),y2=C[1]+r2*Math.sin(a);
  s+=q>0?arrow(x1,y1,x2,y2,'var(--mouvement)'):arrow(x2,y2,x1,y1,'var(--acc)')}s+=chg(C[0],C[1],q,24);
  if(p>.7){const P=[C[0]+120,C[1]-60];s+=`<circle cx="${P[0]}" cy="${P[1]}" r="5" style="fill:var(--ink)"/>`+T(P[0]+10,P[1]-8,'M',{s:13,b:1,a:'start'})}
  if(p>.75)s+=T(300,30,'E = k |Q| / d², radial, '+(q>0?'vers l’extérieur (Q positive)':'vers la charge (Q négative)'),{s:15,b:1});return s}
/* 5. condensateur plan */
function plaques(p,U=200,dmm=40){let s='';s+=`<rect x="120" y="60" width="360" height="14" style="fill:var(--mouvement)"/>`+T(100,72,'+',{s:22,b:1,c:'var(--mouvement)'})+`<rect x="120" y="320" width="360" height="14" style="fill:var(--acc)"/>`+T(100,333,'−',{s:22,b:1,c:'var(--acc)'});
  const k=ease(seg(p,.1,.5));for(let i=0;i<7;i++){const x=150+i*50;s+=arrow(x,80,x,80+230*k,'var(--energie)')}
  if(p>.5){const y=lerp(120,280,ease(seg(p,.5,1)));s+=chg(300,y,1,14)+arrow(316,y,316,y+50,'var(--matiere)')+T(330,y+40,'F⃗ = qE⃗',{s:14,b:1,a:'start',c:'var(--matiere)'})}
  s+=T(540,200,'E',{s:20,b:1,c:'var(--energie)'})+T(300,380,'champ uniforme : E = U / d',{s:18,b:1,c:'var(--acc-ink)'});return s}
/* 6. champ de pesanteur */
function pesanteur(p){let s='';const C=[300,420];s+=`<circle cx="${C[0]}" cy="${C[1]}" r="200" style="fill:#7fb0de;opacity:.6;stroke:var(--ink)"/>`+T(300,400,'Terre',{s:16,b:1});
  const k=ease(seg(p,0,.5));for(let i=-4;i<=4;i++){const a=-Math.PI/2+i*.22;const x=C[0]+330*Math.cos(a),y=C[1]+330*Math.sin(a);s+=arrow(x,y,lerp(x,C[0]+215*Math.cos(a),k),lerp(y,C[1]+215*Math.sin(a),k),'var(--energie)')}
  if(p>.55){s+=`<rect x="420" y="40" width="150" height="110" rx="10" style="fill:#fff;stroke:var(--ink);stroke-width:2"/>`;for(let i=0;i<4;i++)s+=arrow(445+i*33,60,445+i*33,130,'var(--energie)');s+=`<line x1="420" x2="320" y1="150" y2="200" style="stroke:var(--mut);stroke-dasharray:4 3"/>`+T(495,170,'localement uniforme',{s:13,b:1})}
  if(p>.8)s+=T(160,60,'g = G M_{T} / R_{T}² ≈ 9,8 N/kg',{s:17,b:1,c:'var(--acc-ink)'});return s}

const SL_C=[
 {title:'Charge et électrisation',dur:9,html:`<p>La charge q (en coulomb, C) est un multiple de la charge élémentaire e = 1,6 × 10⁻¹⁹ C : q = n × e.</p><p>L’<b>électrisation</b> est un transfert d’électrons (par frottement ou par contact). Même signe : répulsion ; signes contraires : attraction.</p>`,frame:frottement},
 {title:'La loi de Coulomb',dur:11,html:`<p class="f">F_{A/B} = F_{B/A} = k \\frac{|q_{A} × q_{B}|}{d²}</p><p>k = 9,0 × 10⁹ N·m²·C⁻². Forces portées par (AB), de sens opposés (actions réciproques). Même signe : répulsion ; signes contraires : attraction.</p>`,frame:p=>coulomb(p)},
 {title:'L’interaction gravitationnelle',dur:10,html:`<p class="f">F = G \\frac{m_{A} × m_{B}}{d²}</p><p>G = 6,67 × 10⁻¹¹ N·m²·kg⁻². Même forme que la loi de Coulomb, mais toujours <b>attractive</b>.</p><p>À l’échelle atomique, l’électrostatique domine ; à l’échelle astronomique, la gravitation.</p>`,frame:compare},
 {title:'Champ et lignes de champ',dur:10,html:`<p>Un <b>champ vectoriel</b> associe un vecteur à chaque point de l’espace. Une ligne de champ est tangente au vecteur champ et orientée dans son sens.</p><p class="f"><span class="v">F</span> = q <span class="v">E</span></p><p>Si q est positive, F et E ont le même sens ; sinon, sens opposés.</p>`,frame:p=>radial(p,1)},
 {title:'Le champ uniforme entre deux plaques',dur:10,html:`<p>Entre deux plaques parallèles distantes de d, sous une tension U, le champ est <b>uniforme</b>, perpendiculaire aux plaques, de la plaque + vers la plaque − :</p><p class="f">E = \\frac{U}{d}</p><p>E en V·m⁻¹, U en V, d en m.</p>`,frame:p=>plaques(p)},
 {title:'Champ de gravitation et pesanteur',dur:10,html:`<p class="f"><span class="v">F</span> = m <span class="v">𝒢</span>     𝒢 = G \\frac{M}{d²}</p><p>Près de la Terre, le poids s’identifie à la force gravitationnelle : g = G M<sub>T</sub> / R<sub>T</sub>² ≈ 9,8 N·kg⁻¹. Sur quelques kilomètres, le champ de pesanteur est uniforme.</p>`,frame:pesanteur}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>{const qa=PICK([1,2,3])*1e-9,qb=PICK([2,4,5])*1e-9,d=PICK([2,3,5])*1e-2;const U=PICK([100,200,300,400]),dp=PICK([2,4,5])*1e-2;return{qa,qb,d,F:9e9*qa*qb/d/d,U,dp,E:U/dp,n:PICK([3,5,8])}},stages:[
 {title:'Électrisation',kind:'num',html:v=>`<p>Une règle frottée a gagné ${v.n} × 10¹⁰ électrons.</p>`,q:'Quelle est la valeur absolue de sa charge, en nC ?',u:'nC',a:v=>v.n*1e10*1.6e-19*1e9,tol:.02,hints:['|q| = n × e, avec e = 1,6 × 10⁻¹⁹ C.','1 nC = 10⁻⁹ C.'],frame:p=>frottement(1)},
 {title:'Loi de Coulomb',kind:'num',html:v=>`<p>q<sub>A</sub> = ${v.qa*1e9} nC, q<sub>B</sub> = −${v.qb*1e9} nC, d = ${v.d*100} cm. k = 9,0 × 10⁹ N·m²·C⁻².</p>`,q:'Calcule la valeur de la force, en µN.',u:'µN',a:v=>v.F*1e6,tol:.02,hints:['Convertis : nC → C, cm → m.','F = k |q<sub>A</sub> q<sub>B</sub>| / d².'],frame:p=>coulomb(.5)},
 {title:'Attractive ou répulsive ?',kind:'choice',html:`<p>Les charges sont de signes contraires.</p>`,q:'La force est :',opts:['attractive','répulsive'],a:0,frame:p=>coulomb(p?1:.4)},
 {title:'Champ entre deux plaques',kind:'num',html:v=>`<p>Deux plaques distantes de d = ${v.dp*100} cm sont soumises à U = ${v.U} V.</p>`,q:'Calcule la valeur du champ E.',u:'V·m⁻¹',a:v=>v.E,tol:.01,hints:['E = U / d, avec d en mètres.'],frame:p=>plaques(.45)},
 {title:'Force sur un électron',kind:'choice',html:`<p>Un électron est placé entre les plaques.</p>`,q:'Dans quel sens est la force électrique qu’il subit ?',opts:['vers la plaque positive','vers la plaque négative'],a:0,hints:['F⃗ = q E⃗ avec q négative : F⃗ est opposée à E⃗.'],frame:p=>plaques(.45)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Utiliser les lois de Coulomb et de la gravitation.</li><li>Représenter un champ par ses lignes de champ.</li><li>Calculer E = U / d et F = |q| × E.</li></ul></div><p>Dans <b>Manipuler</b>, refais l’expérience de Millikan.</p>`,frame:pesanteur}]};

/* paillasse : expérience de Millikan simplifiée */
const DEF={title:'Immobiliser une gouttelette chargée (Millikan)',kick:'Paillasse virtuelle : champ uniforme',
mission(){const n=PICK([2,3,4,5,6,7]);const m=PICK([2.8,3.2,3.6,4.1])*1e-15;return{n,m,d:5e-3}},
init(){return{U:0,y:120,v:0,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> une gouttelette d’huile chargée négativement, de masse <b>m = ${fr(M.m*1e15,1)} × 10⁻¹⁵ kg</b>, tombe entre deux plaques distantes de <b>d = 5,0 mm</b>. Règle la tension U pour l’<b>immobiliser</b> : alors qE = mg. Déduis sa charge |q|, puis le nombre n de charges élémentaires qu’elle porte.</p><p class="small">g = 9,81 N·kg⁻¹ ; e = 1,6 × 10⁻¹⁹ C. La plaque du haut est positive.</p>`,
objs(){return[]},
Ueq(M){return M.m*9.81*M.d/(M.n*1.6e-19)},
draw(S,M,E){let s=`<rect x="100" y="50" width="300" height="12" style="fill:var(--mouvement)"/>`+T(80,62,'+',{s:20,b:1,c:'var(--mouvement)'})+`<rect x="100" y="330" width="300" height="12" style="fill:var(--acc)"/>`+T(80,342,'−',{s:20,b:1,c:'var(--acc)'});
  for(let i=0;i<5;i++)s+=`<line x1="${130+i*60}" x2="${130+i*60}" y1="70" y2="320" style="stroke:var(--energie);opacity:${Math.min(.7,S.U/300)};stroke-dasharray:6 6"/>`;
  s+=`<circle cx="250" cy="${S.y}" r="8" style="fill:#e3b443;stroke:var(--ink)"/>`;const Fe=S.U/Math.max(1,DEF.Ueq(M));s+=arrow(250,S.y+10,250,S.y+50,'var(--matiere)')+T(262,S.y+44,'P',{s:13,b:1,a:'start',c:'var(--matiere)'});if(S.U>0)s+=arrow(250,S.y-10,250,S.y-10-40*Fe,'var(--energie)')+T(262,S.y-30,'F',{s:13,b:1,a:'start',c:'var(--energie)'});
  s+=`<rect x="430" y="60" width="150" height="60" rx="8" style="fill:#111"/>`+T(505,100,fr(S.U,0)+' V',{s:24,b:1,c:'#7fffb0'})+T(505,150,Math.abs(S.v)<.4?'immobile':S.v>0?'descend':'monte',{s:16,b:1,c:Math.abs(S.v)<.4?'var(--acc-ink)':'var(--mut)'});return s},
tick(dt,S,M){const Fe=S.U/DEF.Ueq(M);S.v=(1-Fe)*25;S.y+=S.v*dt;if(S.y>318){S.y=318}if(S.y<74){S.y=74}return Math.abs(S.v)>.05},
controls(S,M){return[{label:'Tension',items:[{t:'− 10 V',a:'m10'},{t:'− 1 V',a:'m1'},{t:'+ 1 V',a:'p1'},{t:'+ 10 V',a:'p10'},{t:'Relancer la goutte',a:'reset'}]},{label:'Résultats',items:[{inp:'q',ph:'|q| =',u:'× 10⁻¹⁹ C'},{inp:'n',ph:'n =',u:''},{t:'Vérifier',a:'check'}]}]},
act(a,S,M,E){const st={m10:-10,m1:-1,p1:1,p10:10}[a];if(st!=null){S.U=Math.max(0,Math.min(1000,S.U+st));return true}if(a==='reset'){S.y=120;return true}
  if(a==='check'){const Ue=DEF.Ueq(M);if(Math.abs(S.U-Ue)/Ue>.012)return E.err('La goutte n’est pas immobile : ajuste U.','U');const q=M.m*9.81*M.d/S.U,qi=E.inp('q'),ni=E.inp('n');S.ans={q:qi,n:ni};const okq=E.cmp(qi*1e-19,q,Math.abs(qi*1e-19-q)/q<.04),okn=ni===M.n;S.ans.ok=okq&&okn;
   return S.ans.ok?E.ok('Exact : |q| = '+fr(q*1e19,1)+' × 10⁻¹⁹ C = '+M.n+' e.'):E.err(okq?'n = |q| / e, entier.':'|q| = m g d / U, avec d en mètres.','calc')}},
hint(S,M){const Ue=DEF.Ueq(M);if(Math.abs(S.U-Ue)/Ue>.012)return S.U<Ue?'La goutte tombe : augmente U pour augmenter la force électrique.':'La goutte monte : diminue U.';return 'À l’équilibre : |q| U / d = m g.'},
bilan(S,M,E){return{items:[[Math.abs(S.U-DEF.Ueq(M))/DEF.Ueq(M)<=.012,'Goutte immobilisée','U ≈ '+Math.round(DEF.Ueq(M))+' V'],[!!S.ans.ok,'Charge et nombre n trouvés','n = '+M.n]],html:'<p class="small">Millikan (1909) a montré ainsi que la charge électrique est quantifiée.</p>'}},
demo:[['f',(S,M)=>{S.U=Math.round(DEF.Ueq(M))}],['i','q',(S,M)=>(M.m*9.81*M.d/S.U*1e19).toFixed(2).replace('.',',')],['i','n',(S,M)=>String(M.n)],['a','check']]};

window.CHAP={num:15,level:'premiere',chip:'15',theme:'mouvement',themeName:'Première spé · Mouvement et interactions',title:'Interactions et champs',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
