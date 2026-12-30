{
/* Première spécialité · Chapitre 10 · Mouvement d’un système */
const {t:T,arrow,bubble,ease,seg,lerp}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const sb=j=>String(j).replace(/\d/g,c=>'₀₁₂₃₄₅₆₇₈₉'[c]);
const dot=(x,y,c='var(--ink)',r=5)=>`<circle cx="${x}" cy="${y}" r="${r}" style="fill:${c}"/>`;
const lab=(x,y,s,c='var(--ink)')=>T(x,y,s,{s:12,b:1,c});
/* lancer : positions toutes les dt */
function lancer(n=9,x0=70,y0=330,vx=58,vy=-96,gpx=12){const P=[];for(let i=0;i<n;i++)P.push([x0+vx*i,y0+vy*i+gpx*i*i]);return P}
const vec=(a,b,k=1,c='var(--acc)')=>arrow(a[0],a[1],a[0]+(b[0])*k,a[1]+(b[1])*k,c);
/* 1. référentiel : le train */
function train(p){let s='';const x=lerp(40,250,ease(p));s+=`<line x1="20" x2="580" y1="260" y2="260" style="stroke:var(--ink);stroke-width:3"/>`;for(let i=0;i<14;i++)s+=`<line x1="${30+i*42}" x2="${42+i*42}" y1="266" y2="266" style="stroke:var(--mut);stroke-width:4"/>`;
  s+=`<rect x="${x}" y="170" width="220" height="80" rx="12" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`;for(let i=0;i<4;i++)s+=`<rect x="${x+16+i*50}" y="184" width="36" height="28" rx="4" style="fill:#fff;stroke:var(--ink)"/>`;
  s+=`<circle cx="${x+34}" cy="196" r="8" style="fill:var(--energie)"/>`+`<g transform="translate(545,210)"><circle r="8" cx="0" cy="-30" style="fill:var(--matiere)"/><line x1="0" y1="-22" x2="0" y2="20" style="stroke:var(--matiere);stroke-width:4"/><line x1="0" y1="20" x2="-10" y2="48" style="stroke:var(--matiere);stroke-width:4"/><line x1="0" y1="20" x2="10" y2="48" style="stroke:var(--matiere);stroke-width:4"/></g>`;
  if(p>.4)s+=T(170,90,'dans le référentiel du train :',{s:14})+T(170,112,'le passager est immobile',{s:15,b:1,c:'var(--energie)'});if(p>.7)s+=T(440,90,'dans le référentiel terrestre :',{s:14})+T(440,112,'le passager avance',{s:15,b:1,c:'var(--matiere)'});
  if(p>.9)s+=bubble(150,320,300,'le mouvement est relatif au référentiel');return s}
/* 2. chronophotographie et trajectoire */
function chrono(p){const P=lancer();let s='';const n=Math.floor(p*P.length*1.05);P.forEach((q,i)=>{if(i<n)s+=dot(q[0],q[1])+lab(q[0]+4,q[1]-12,'M'+String(i).replace(/\d/g,c=>'₀₁₂₃₄₅₆₇₈₉'[c]))});
  if(p>.8){let d='';for(let t=0;t<=8;t+=.1)d+=(t?'L':'M')+(70+58*t)+' '+(330-96*t+12*t*t);s+=`<path d="${d}" style="fill:none;stroke:var(--acc);stroke-width:2;stroke-dasharray:6 5"/>`+T(400,380,'trajectoire curviligne (référentiel terrestre)',{s:14,b:1,c:'var(--acc-ink)'})}
  s+=T(500,40,'Δt = 40 ms entre deux positions',{s:13,c:'var(--mut)'});return s}
/* 3. construire v_i */
function vitesse(p,i=3){const P=lancer();let s='';P.forEach((q,j)=>s+=dot(q[0],q[1],j===i?'var(--acc)':'var(--ink)')+lab(q[0]+4,q[1]-12,'M'+sb(j)));const a=P[i-1],b=P[i+1],m=P[i];
  if(p>.2)s+=`<line x1="${a[0]}" y1="${a[1]}" x2="${lerp(a[0],b[0],ease(seg(p,.2,.45)))}" y2="${lerp(a[1],b[1],ease(seg(p,.2,.45)))}" style="stroke:var(--mut);stroke-width:2;stroke-dasharray:5 4"/>`;
  if(p>.5){const k=ease(seg(p,.5,.75));s+=arrow(m[0],m[1],m[0]+(b[0]-a[0])*.9*k,m[1]+(b[1]-a[1])*.9*k,'var(--acc)');if(p>.75)s+=T(m[0]+(b[0]-a[0])*.9+10,m[1]+(b[1]-a[1])*.9-8,'v₃',{s:16,b:1,c:'var(--acc-ink)',a:'start'})}
  if(p>.8)s+=bubble(300,330,280,'tangent à la trajectoire, dans le sens du mouvement');return s}
/* 4. construire Δv */
function deltaV(p){const P=lancer();const i=4;let s='';P.forEach((q,j)=>s+=dot(q[0],q[1],j===i?'var(--acc)':'var(--ink)',4));const V=j=>[(P[j+1][0]-P[j-1][0])*1.1,(P[j+1][1]-P[j-1][1])*1.1];const m=P[i];
  const v3=V(i-1),v5=V(i+1);s+=vec(P[i-1],v3,1,'var(--matiere)')+T(P[i-1][0]-14,P[i-1][1]-8,'v₃',{s:14,b:1,c:'var(--matiere)'});s+=vec(P[i+1],v5,1,'var(--mouvement)')+T(P[i+1][0]+v5[0]+14,P[i+1][1]+v5[1],'v₅',{s:14,b:1,c:'var(--mouvement)'});
  if(p>.25){const k=ease(seg(p,.25,.45));s+=vec([lerp(P[i+1][0],m[0],k),lerp(P[i+1][1],m[1],k)],v5,1,'var(--mouvement)')}
  if(p>.5){const e=[m[0]+v5[0],m[1]+v5[1]];s+=vec(e,[-v3[0]*ease(seg(p,.5,.65)),-v3[1]*ease(seg(p,.5,.65))],1,'var(--matiere)');if(p>.65)s+=T(e[0]-v3[0]/2+26,e[1]-v3[1]/2,'−v₃',{s:14,b:1,c:'var(--matiere)'})}
  if(p>.72){const e=[m[0]+v5[0]-v3[0],m[1]+v5[1]-v3[1]];s+=arrow(m[0],m[1],e[0],e[1],'var(--energie)')+T(e[0]+18,e[1]+4,'Δv₄',{s:16,b:1,c:'var(--energie)',a:'start'})}
  if(p>.88)s+=bubble(250,40,320,'Δv₄ = v₅ − v₃ : vertical, vers le bas');return s}
/* 5. somme des forces bout à bout */
function somme(p,F=[[110,-30],[-40,-90],[-70,120]]){let s='';const O=[200,220];s+=`<rect x="${O[0]-30}" y="${O[1]-22}" width="60" height="44" rx="8" style="fill:var(--soft);stroke:var(--ink)"/>`;const cols=['var(--matiere)','var(--mouvement)','var(--energie)'];
  F.forEach((f,i)=>s+=arrow(O[0],O[1],O[0]+f[0],O[1]+f[1],cols[i])+T(O[0]+f[0]*1.15,O[1]+f[1]*1.15+5,'F'+'₁₂₃'[i],{s:14,b:1,c:cols[i]}));
  let c=[420,150];if(p>.25)F.forEach((f,i)=>{const k=ease(seg(p,.25+i*.15,.4+i*.15));if(k>0){s+=arrow(c[0],c[1],c[0]+f[0]*k,c[1]+f[1]*k,cols[i]);c=[c[0]+f[0]*k,c[1]+f[1]*k]}});
  const R=F.reduce((a,f)=>[a[0]+f[0],a[1]+f[1]],[0,0]);if(p>.8){const z=Math.hypot(R[0],R[1])<4;s+=z?T(470,330,'retour au point de départ : ΣF⃗ = 0⃗',{s:15,b:1,c:'var(--acc-ink)'}):arrow(420,150,420+R[0],150+R[1],'var(--ink)')+T(420+R[0]/2+30,150+R[1]/2,'ΣF⃗',{s:16,b:1})}
  return s}
/* 6. principe d’inertie : palet sur glace */
function inertie(p){let s=`<rect x="20" y="250" width="560" height="16" style="fill:#dbe9f4;stroke:var(--line)"/>`;for(let i=0;i<8;i++){const x=40+i*70*(.3+.7*Math.min(1,p*1.2));if(i/8<=p)s+=`<rect x="${x-18}" y="232" width="36" height="18" rx="5" style="fill:var(--ink);opacity:${i===Math.floor(p*8)?1:.25}"/>`}
  if(p>.3)s+=arrow(300,232,300,180,'var(--matiere)')+T(312,190,'R',{s:15,b:1,c:'var(--matiere)',a:'start'})+arrow(300,241,300,300,'var(--mouvement)')+T(312,298,'P',{s:15,b:1,c:'var(--mouvement)',a:'start'});
  if(p>.6)s+=T(300,90,'R + P = 0 : les forces se compensent',{s:17,b:1});if(p>.8)s+=T(300,120,'→ mouvement rectiligne uniforme : positions équidistantes',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 7. ΣF et Δv même sens ; masse */
function newton(p){let s='';const m1=[150,200],m2=[430,200];[[m1,26,'m'],[m2,44,'4m']].forEach(([c,r,t],i)=>{s+=`<circle cx="${c[0]}" cy="${c[1]}" r="${r}" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`+T(c[0],c[1]+5,t,{s:15,b:1});s+=arrow(c[0]+r,c[1],c[0]+r+90,c[1],'var(--energie)')+T(c[0]+r+50,c[1]-12,'ΣF⃗',{s:14,b:1,c:'var(--energie)'});
  if(p>.35){const L=(i?30:120)*ease(seg(p,.35,.7));s+=arrow(c[0],c[1]+r+30,c[0]+L,c[1]+r+30,'var(--acc)')+T(c[0]+L/2,c[1]+r+52,'Δv',{s:14,b:1,c:'var(--acc-ink)'})}});
  if(p>.75)s+=bubble(110,330,380,'même force : plus la masse est grande, plus Δv est petit');return s}

const SL_C=[
 {title:'Système et référentiel',dur:14,html:`<p>Le <b>système</b> est l’objet étudié, souvent modélisé par un point matériel.</p><p>Un <b>référentiel</b> est un objet de référence par rapport auquel on étudie le mouvement d’un système. Il est défini par trois éléments :</p><ol><li>un <b>solide indéformable</b>, qui sert d’origine ;</li><li>un <b>espace</b> repéré par trois axes indépendants les uns des autres ;</li><li>une <b>horloge</b>, pour repérer les dates.</li></ol><p>Exemples : référentiel terrestre, géocentrique, héliocentrique. Le mouvement est <b>relatif</b> au référentiel choisi.</p>`,frame:train},
 {title:'Chronophotographie et trajectoire',dur:8,html:`<p>Une chronophotographie montre les positions successives M₀, M₁, … à intervalles réguliers Δt.</p><p>La <b>trajectoire</b> est l’ensemble des positions occupées : rectiligne, circulaire ou curviligne.</p>`,frame:chrono},
 {title:'Le vecteur vitesse',dur:10,html:`<p>Le vecteur vitesse en M<sub>i</sub> est approché par :</p><p class="f"><span class="v">v</span><sub>i</sub> = \\frac{<span class="v">M<sub>i-1</sub>M<sub>i+1</sub></span>}{2Δt}</p><p>Origine M<sub>i</sub>, tangent à la trajectoire, dans le sens du mouvement ; longueur selon une échelle des vitesses.</p>`,frame:p=>vitesse(p)},
 {title:'Le vecteur variation de vitesse',dur:11,html:`<p class="f">Δ<span class="v">v</span><sub>i</sub> = <span class="v">v</span><sub>i+1</sub> − <span class="v">v</span><sub>i-1</sub></p><ol><li>Tracer v<sub>i−1</sub> et v<sub>i+1</sub>.</li><li>Reporter v<sub>i+1</sub> à partir de M<sub>i</sub>.</li><li>À son extrémité, tracer −v<sub>i−1</sub>.</li><li>Δv<sub>i</sub> va de M<sub>i</sub> à l’extrémité de −v<sub>i−1</sub>.</li></ol>`,frame:deltaV},
 {title:'La somme des forces',dur:9,html:`<p>Le système se comporte comme s’il ne subissait qu’une force : la <b>somme des forces</b> ΣF⃗, construite en plaçant les vecteurs <b>bout à bout</b>.</p>`,frame:p=>somme(p)},
 {title:'Le principe d’inertie',dur:9,html:`<p>Dans un référentiel galiléen, si les forces se compensent, le système est immobile ou en mouvement rectiligne uniforme, et réciproquement :</p><p class="f">Σ<span class="v">F</span> = <span class="v">0</span> ⇔ Δ<span class="v">v</span> = <span class="v">0</span></p>`,frame:inertie},
 {title:'La deuxième loi de Newton (approchée)',dur:11,html:`<p class="f">Σ<span class="v">F</span> = m \\frac{Δ<span class="v">v</span>}{Δt}</p><p>ΣF⃗ et Δv⃗ ont même direction et même sens. Chute libre : Δv⃗/Δt = g⃗, vertical vers le bas.</p><p>Plus la masse est grande, plus la variation de vitesse est faible : c’est l’<b>inertie</b>.</p>`,frame:newton}];

/* exercice guidé : chronophotographie avec échelle */
const EXO={kick:'Exercice',vars:()=>{const dt=PICK([.04,.05,.06]),d=PICK([4.2,4.8,5.4,6.0]),ech=PICK([.1,.2]);return{dt,d,ech,v:d*ech/(2*dt)}},stages:[
 {title:'Lire la chronophotographie',kind:'choice',html:v=>`<p>Voici la chronophotographie d’une balle lancée (Δt = ${fr(v.dt*1000,0)} ms).</p>`,q:'Le mouvement est :',opts:['rectiligne uniforme','curviligne','circulaire uniforme'],a:1,why:['Les positions ne sont pas alignées.','',''],frame:p=>chrono(1)},
 {title:'La vitesse en M₃',kind:'num',html:v=>`<p>Sur le document, M₂M₄ mesure <b>${fr(v.d,1)} cm</b>. Échelle : 1 cm sur le document ↔ ${fr(v.ech,1)} m en réalité. Δt = ${fr(v.dt*1000,0)} ms.</p>`,q:'Calcule la valeur de la vitesse v₃.',u:'m·s⁻¹',a:v=>v.v,tol:.03,hints:['Distance réelle : M₂M₄ = '+'longueur × échelle.','v₃ = M₂M₄ / (2Δt), avec Δt en secondes.'],frame:(p,c,v)=>vitesse(p?1:.45)},
 {title:'Le vecteur Δv',kind:'choice',html:`<p>On construit Δv₄ = v₅ − v₃ pour cette balle.</p>`,q:'Quelle est sa direction ?',opts:['horizontal, vers la droite','vertical, vers le bas','tangent à la trajectoire'],a:1,hints:['En chute libre, la seule force est le poids.'],frame:p=>p?deltaV(1):deltaV(.4)},
 {title:'La deuxième loi de Newton',kind:'choice',html:`<p>Un palet glisse sur la glace : poids et réaction du support se compensent.</p>`,q:'Son mouvement est :',opts:['rectiligne uniforme','ralenti','accéléré'],a:0,hints:['ΣF⃗ = 0⃗ ⇔ Δv⃗ = 0⃗.'],frame:p=>inertie(1)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Choisir un référentiel.</li><li>Calculer et tracer un vecteur vitesse.</li><li>Construire Δv⃗ et le relier à ΣF⃗.</li></ul></div><p>Dans <b>Manipuler</b>, pointe une vidéo et retrouve g.</p>`,frame:p=>newton(1)}]};

window.CHAP={num:10,level:'premiere',chip:'10',theme:'mouvement',themeName:'Première spé · Mouvement et interactions',title:'Mouvement d’un système',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Étudie des chronophotographies et des mouvements sur un plan incliné.',items:[{t:'Chronophotographie',d:'Positions, vecteurs vitesse et variation de vitesse.',href:'../labs/chronophotographie.html'},{t:'Plan incliné',d:'Forces et mouvement d’un mobile.',href:'../labs/plan-incline.html'}]}]};
}
