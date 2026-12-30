{
/* Première spécialité · Chapitre 9 · Ondes mécaniques */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const pulse=(x,c,w=40)=>Math.exp(-(((x-c)/w)**2));
/* 1. onde progressive sur une corde */
function corde(p,mark=true){let s='';const c=lerp(-60,680,p);let d='';for(let x=20;x<=580;x+=4){const y=200-70*pulse(x,c);d+=(x>20?'L':'M')+x+' '+y}
  s+=`<path d="${d}" style="fill:none;stroke:var(--ink);stroke-width:3"/>`;if(mark){const xm=300,ym=200-70*pulse(xm,c);s+=`<circle cx="${xm}" cy="${ym}" r="9" style="fill:var(--energie);stroke:var(--ink)"/>`+`<line x1="${xm}" x2="${xm}" y1="120" y2="215" style="stroke:var(--energie);stroke-dasharray:4 4"/>`}
  s+=arrow(240,320,360,320,'var(--acc)')+T(300,345,'propagation',{s:13,b:1,c:'var(--acc-ink)'});
  if(p>.55)s+=bubble(80,30,440,'le point rouge monte puis redescend : pas de transport de matière');return s}
/* 2. transversale / longitudinale */
function types(p){let s='';const c=lerp(-60,680,p);let d='';for(let x=20;x<=580;x+=4)d+=(x>20?'L':'M')+x+' '+(120-45*pulse(x,c));s+=`<path d="${d}" style="fill:none;stroke:var(--ink);stroke-width:3"/>`+T(300,40,'transversale : déplacement ⊥ propagation (corde, vague)',{s:15,b:1});
  for(let i=0;i<40;i++){const x0=30+i*14,x=x0+20*Math.sin((x0-c)/40)*pulse(x0,c,70);s+=`<line x1="${x}" x2="${x}" y1="270" y2="330" style="stroke:var(--mouvement);stroke-width:3"/>`}
  s+=T(300,230,'longitudinale : déplacement ∥ propagation (son, ressort)',{s:15,b:1});s+=arrow(250,375,350,375,'var(--acc)');return s}
/* 3. retard entre deux capteurs */
function retard(p,d=1.7,v=340){const tau=d/v*1000;let s='';const c=lerp(20,600,ease(seg(p,0,.6)));
  s+=`<rect x="40" y="80" width="40" height="40" rx="8" style="fill:var(--soft);stroke:var(--ink)"/>`+T(60,140,'clap',{s:12});
  [[180,'M₁'],[460,'M₂']].forEach(([x,n])=>s+=`<rect x="${x-10}" y="90" width="20" height="40" rx="6" style="fill:var(--ink)"/>`+T(x,150,n,{b:1,s:14}));
  if(p<.62)s+=`<circle cx="60" cy="100" r="${Math.max(1,c-60)}" style="fill:none;stroke:var(--acc);stroke-width:2;opacity:.6"/>`;
  s+=`<line x1="180" x2="460" y1="175" y2="175" style="stroke:var(--ink)"/>`+T(320,195,'d = '+fr(d,2)+' m',{s:13,b:1});
  const P=plot(80,230,460,140,[0,10],[-1.2,1.2],[{pts:Array.from({length:201},(_,i)=>[i/20,.55+.55*pulse(i/20,1.5,.25)]).filter(q=>q[0]<=1+9*p),c:'var(--matiere)'},{pts:Array.from({length:201},(_,i)=>[i/20,-.75+.55*pulse(i/20,1.5+tau,.25)]).filter(q=>q[0]<=1+9*p),c:'var(--mouvement)'}],'t (ms)','',{tx:[0,2,4,6,8,10],ty:[]});s+=P.svg+T(P.X(10)+14,P.Y(.6),'M₁',{s:12,b:1,c:'var(--matiere)'})+T(P.X(10)+14,P.Y(-.7),'M₂',{s:12,b:1,c:'var(--mouvement)'});
  if(p>.7)s+=`<line x1="${P.X(1.5)}" x2="${P.X(1.5)}" y1="${P.Y(1.1)}" y2="${P.Y(-.2)}" style="stroke:var(--mut);stroke-dasharray:4 3"/><line x1="${P.X(1.5+tau)}" x2="${P.X(1.5+tau)}" y1="${P.Y(0)}" y2="${P.Y(-.2)}" style="stroke:var(--mut);stroke-dasharray:4 3"/><line x1="${P.X(1.5)}" x2="${P.X(1.5+tau)}" y1="${P.Y(-.1)}" y2="${P.Y(-.1)}" style="stroke:var(--ink);stroke-width:2.5"/>`+T((P.X(1.5)+P.X(1.5+tau))/2,P.Y(-.1)-8,'τ = '+fr(tau,1)+' ms',{s:14,b:1});
  if(p>.85)s+=T(300,410,'v = d / τ = '+Math.round(v)+' m·s⁻¹',{s:16,b:1,c:'var(--acc-ink)'});return s}
/* 4. célérités */
function celerites(p){let s='';[['air (20 °C)',340],['eau',1500],['acier',5600]].forEach(([m,v],i)=>{const k=ease(seg(p,i*.2,i*.2+.4));const y=110+i*90;s+=T(120,y+6,m,{a:'end',s:16,b:1})+`<rect x="140" y="${y-18}" width="${v/5600*380*k}" height="36" rx="6" style="fill:var(--acc);opacity:${.5+i*.2}"/>`+T(150+v/5600*380*k,y+6,k>.9?String(v).replace(/\B(?=(\d{3})+$)/,' ')+' m·s⁻¹':'',{a:'start',s:15,b:1})});
  if(p>.75)s+=bubble(110,350,380,'plus le milieu est rigide, plus la célérité est grande');return s}
/* 5. double périodicité */
function double(p,lam=150,T0=1){let s='';const t=p*3;let d='';for(let x=40;x<=560;x+=4)d+=(x>40?'L':'M')+x+' '+(130-45*Math.sin(2*Math.PI*((x-40)/lam-t/T0)));
  s+=`<path d="${d}" style="fill:none;stroke:var(--ink);stroke-width:3"/>`+T(300,40,'à une date donnée : périodicité spatiale',{s:14,b:1});
  const xc=40+lam*(((.25+t/T0)%1+1)%1);s+=`<line x1="${xc}" x2="${xc}" y1="72" y2="88" style="stroke:var(--acc)"/><line x1="${xc+lam}" x2="${xc+lam}" y1="72" y2="88" style="stroke:var(--acc)"/><line x1="${xc}" x2="${xc+lam}" y1="74" y2="74" style="stroke:var(--acc);stroke-width:2.5"/>`+T(xc+lam/2,68,'λ',{s:18,b:1,c:'var(--acc-ink)'});
  const xm=40+lam*2;s+=`<circle cx="${xm}" cy="${130-45*Math.sin(2*Math.PI*((xm-40)/lam-t/T0))}" r="8" style="fill:var(--energie)"/>`;
  const P=plot(60,240,480,130,[0,3],[-1.2,1.2],[{pts:Array.from({length:151},(_,i)=>[i/50,Math.sin(2*Math.PI*(2-i/50/T0))]).filter(q=>q[0]<=t),c:'var(--energie)'}],'t (s)','élongation de M',{tx:[0,1,2,3],ty:[]});s+=P.svg;
  if(t>1.8)s+=`<line x1="${P.X(.75)}" x2="${P.X(1.75)}" y1="${P.Y(1.15)}" y2="${P.Y(1.15)}" style="stroke:var(--energie);stroke-width:2.5"/>`+T(P.X(1.25),P.Y(1.15)-6,'T',{s:16,b:1,c:'var(--energie)'});return s}
/* 6. λ = v T */
function lamVT(p){let s=double(Math.min(1,p)*0.333);if(p>.4)s=double(.333+ease(seg(p,.4,.9))*.333);s+=p>.9?bubble(150,190,300,'pendant T, l’onde avance de λ : λ = v T'):'';return s}
const SL_C=[
 {title:'Une onde mécanique progressive',dur:8,html:`<p>Une onde mécanique progressive est une <b>perturbation</b> qui se propage de proche en proche dans un milieu matériel, <b>sans transport de matière</b> mais avec transport d’énergie.</p><p>Elle ne se propage pas dans le vide. On repère son passage par l’<b>élongation</b>.</p>`,frame:corde},
 {title:'Transversale ou longitudinale',dur:8,html:`<p><b>Transversale</b> : le milieu se déplace perpendiculairement à la propagation (corde, vague).</p><p><b>Longitudinale</b> : le milieu se déplace parallèlement à la propagation (son, ressort comprimé).</p>`,frame:types},
 {title:'Le retard',dur:10,html:`<p>L’onde passe en M₁ à la date t₁, puis en M₂ à la date t₂. Le <b>retard</b> est τ = t₂ − t₁.</p><p class="f">v = \\frac{M₁M₂}{τ} = \\frac{d}{τ}</p><p>v en m·s⁻¹, d en m, τ en s.</p>`,frame:p=>retard(p)},
 {title:'La célérité dépend du milieu',dur:8,html:`<p>La célérité dépend de la nature de l’onde et du milieu : plus le milieu est rigide, plus elle est grande.</p><p>Son : 340 m·s⁻¹ dans l’air à 20 °C, 1 500 m·s⁻¹ dans l’eau, 5 600 m·s⁻¹ dans l’acier.</p>`,frame:celerites},
 {title:'Une double périodicité',dur:10,html:`<p>Une onde <b>périodique</b> se répète identique à elle-même.</p><ul><li><b>Période T</b> : lue sur l’évolution d’un point au cours du temps ; f = 1 / T.</li><li><b>Longueur d’onde λ</b> : plus petite distance entre deux points qui vibrent en phase, lue sur une photo à une date donnée.</li></ul>`,frame:p=>double(p)},
 {title:'λ = v × T',dur:9,html:`<p>La longueur d’onde est la distance parcourue par l’onde pendant une période :</p><p class="f">λ = v × T = \\frac{v}{f}</p><p class="small">Sons audibles : de 20 Hz à 20 kHz environ ; au-delà, ultrasons.</p>`,frame:lamVT}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>{const d=PICK([1.02,1.36,1.70,2.04,2.38]),v=340,f=PICK([200,250,400,500,680,850]);return{d,tau:d/v,f,T0:1/f}},stages:[
 {title:'Transversale ou longitudinale ?',kind:'choice',html:`<p>Un son se propage dans l’air.</p>`,q:'Cette onde est :',opts:['transversale','longitudinale'],a:1,why:['L’air est comprimé et dilaté dans la direction de propagation.',''],frame:p=>types(.5)},
 {title:'Le retard',kind:'num',html:v=>`<p>Deux micros sont séparés de d = ${fr(v.d,2)} m. Le clap arrive au premier à t₁ = 1,50 ms, au second à t₂ = ${fr(1.5+v.tau*1000,2)} ms.</p>`,q:'Quel est le retard τ, en ms ?',u:'ms',a:v=>v.tau*1000,tol:.01,hints:['τ = t₂ − t₁.'],frame:(p,c,v)=>retard(p?1:.75,v.d)},
 {title:'La célérité',kind:'num',html:v=>`<p>d = ${fr(v.d,2)} m ; τ = ${fr(v.tau*1000,2)} ms.</p>`,q:'Calcule la célérité du son.',u:'m·s⁻¹',a:340,tol:.02,hints:['v = d / τ, avec τ en secondes.'],frame:(p,c,v)=>retard(1,v.d)},
 {title:'La période',kind:'num',html:v=>`<p>Un haut-parleur émet un son de fréquence f = ${v.f} Hz.</p>`,q:'Quelle est sa période, en ms ?',u:'ms',a:v=>1000/v.f,tol:.01,hints:['T = 1 / f.'],frame:p=>double(1)},
 {title:'La longueur d’onde',kind:'num',html:v=>`<p>f = ${v.f} Hz ; v = 340 m·s⁻¹.</p>`,q:'Calcule la longueur d’onde.',u:'m',a:v=>340/v.f,tol:.01,hints:['λ = v / f.'],frame:p=>lamVT(1)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Distinguer onde transversale et longitudinale.</li><li>Mesurer un retard et calculer une célérité.</li><li>Relier T, f, λ et v.</li></ul></div><p>Dans <b>Manipuler</b>, mesure la longueur d’onde d’ultrasons, comme en TP.</p>`,frame:p=>double(1)}]};

/* paillasse : longueur d’onde d’ultrasons à 40 kHz */
const DEF={title:'Mesurer la longueur d’onde d’ultrasons',kick:'Paillasse virtuelle : ultrasons',
mission(){return{v:PICK([338,340,343,346]),f:40000}},
init(){return{x:5,marks:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> l’émetteur envoie des ultrasons de fréquence <b>f = 40,0 kHz</b>. Le récepteur R₁ est fixe, R₂ est mobile. Déplace R₂ pour que ses signaux soient <b>en phase</b> avec ceux de R₁, repère plusieurs positions en phase successives, déduis λ, puis la célérité v des ultrasons.</p>`,
objs(){return[]},
draw(S,M,E){const lam=M.v/M.f*1000;let s=`<rect x="30" y="140" width="40" height="50" rx="6" style="fill:var(--ink)"/>`+T(50,210,'E',{b:1,s:13})+`<rect x="150" y="150" width="20" height="30" rx="4" style="fill:var(--matiere)"/>`+T(160,200,'R₁',{b:1,s:13});
  const xr=150+S.x*6;s+=`<rect x="${xr}" y="150" width="20" height="30" rx="4" style="fill:var(--mouvement)"/>`+T(xr+10,200,'R₂',{b:1,s:13});
  s+=`<rect x="150" y="220" width="420" height="10" rx="3" style="fill:var(--soft);stroke:var(--line)"/>`;for(let c=0;c<=70;c+=5)s+=`<line x1="${150+c*6+10}" x2="${150+c*6+10}" y1="220" y2="${c%10?226:232}" style="stroke:var(--ink)"/>`+(c%10?'':T(160+c*6,246,String(c),{s:10,c:'var(--mut)'}));s+=T(560,262,'(mm)',{s:10,c:'var(--mut)'});
  S.marks.forEach(m=>s+=`<path d="M${160+m*6} 214l-5 -8h10z" style="fill:var(--acc)"/>`);
  const ph=2*Math.PI*S.x/lam;const P=plot(60,290,500,110,[0,75],[-1.3,1.3],[{pts:Array.from({length:151},(_,i)=>[i/2,Math.sin(2*Math.PI*i/2/25)]),c:'var(--matiere)'},{pts:Array.from({length:151},(_,i)=>[i/2,.8*Math.sin(2*Math.PI*i/2/25-ph)]),c:'var(--mouvement)'}],'t (µs)','',{tx:[0,25,50,75],ty:[]});s+=P.svg;
  s+=T(300,40,'position de R₂ : x = '+fr(S.x,1)+' mm',{s:16,b:1});const inph=Math.cos(ph)>.995;s+=T(300,68,inph?'signaux en phase':'',{s:14,b:1,c:'var(--acc-ink)'});return s},
controls(S,M){return[{label:'Récepteur R₂',items:[{t:'← 1 mm',a:'m1'},{t:'← 0,1',a:'m01'},{t:'0,1 →',a:'p01'},{t:'1 mm →',a:'p1'}]},{label:'Mesures',items:[{t:'Repérer cette position',a:'mark'},{inp:'lam',ph:'λ =',u:'mm'},{inp:'v',ph:'v =',u:'m/s'},{t:'Vérifier',a:'check'}]}]},
act(a,S,M,E){const lam=M.v/M.f*1000;const st={m1:-1,m01:-.1,p01:.1,p1:1}[a];if(st!=null){S.x=Math.max(0,Math.min(70,Math.round((S.x+st)*10)/10));return true}
  if(a==='mark'){const ph=2*Math.PI*S.x/lam;if(Math.cos(ph)<.99)return E.err('Les signaux ne sont pas en phase : ajuste la position de R₂.','phase');S.marks.push(S.x);return E.ok('Position repérée : x = '+fr(S.x,1)+' mm.')}
  if(a==='check'){const l=E.inp('lam'),v=E.inp('v');S.ans={l,v};if(S.marks.length<2)return E.say('Repère au moins deux positions en phase (idéalement éloignées de plusieurs λ).');const okl=E.cmp(l,lam,Math.abs(l-lam)<=.04*lam),okv=E.cmp(v,M.v,Math.abs(v-M.v)<=.04*M.v);return okl&&okv?E.ok('Exact : λ ≈ '+fr(lam,2)+' mm et v = λ f ≈ '+Math.round(M.v)+' m/s.'):E.err(okl?'v = λ × f, avec λ en mètres et f = 40 000 Hz.':'λ = distance entre deux positions en phase consécutives ; mesure plutôt sur 10 λ et divise par 10.','calc')}},
hint(S,M){if(S.marks.length<1)return 'Déplace R₂ jusqu’à ce que les deux courbes soient superposées (en phase), puis repère la position.';if(S.marks.length<2)return 'Éloigne R₂ en comptant 10 positions en phase successives, et repère la dernière.';return 'λ = (distance entre deux repères) / (nombre de λ entre eux) ; v = λ × f.'},
bilan(S,M,E){const lam=M.v/M.f*1000;return{items:[[S.marks.length>=2,'Positions en phase repérées'],[!E.has('phase'),'Pas de repère hors phase'],[S.ans.l!=null&&Math.abs(S.ans.l-lam)<=.04*lam,'Longueur d’onde trouvée','λ = '+fr(lam,2)+' mm'],[S.ans.v!=null&&Math.abs(S.ans.v-M.v)<=.04*M.v,'Célérité calculée','v = '+M.v+' m/s']],html:'<p class="small">Mesurer sur 10 λ divise l’incertitude sur λ par 10.</p>'}},
demo:[['f',(S,M)=>{S.x=0}],['a','mark'],['f',(S,M)=>{S.x=Math.round(10*M.v/M.f*1000*10)/10;S.x=10*M.v/M.f*1000}],['a','mark'],['i','lam',(S,M)=>(M.v/M.f*1000).toFixed(2).replace('.',',')],['i','v',(S,M)=>String(M.v)],['a','check']]};

window.CHAP={num:9,level:'premiere',chip:'9',theme:'ondes',themeName:'Première spé · Ondes et signaux',title:'Ondes mécaniques',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
