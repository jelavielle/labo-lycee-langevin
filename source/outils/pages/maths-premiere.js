{
/* Maths du physicien · Première spécialité */
const {R,deriv,axes,curve,vec}=MK,{plot}=G;
const {D,box,fr,A,B,O,rnd,pick,f,sci}=MG;
const {ease,seg,lerp,bubble}=G;
const ar=(x1,y1,x2,y2,c,w=3)=>{const a=Math.atan2(y2-y1,x2-x1),L=Math.hypot(x2-x1,y2-y1);if(L<2)return '';const h=Math.min(13,L*.4);return `<line x1="${x1}" y1="${y1}" x2="${x2-Math.cos(a)*h*.8}" y2="${y2-Math.sin(a)*h*.8}" style="stroke:${c};stroke-width:${w};stroke-linecap:round"/><path d="M${x2} ${y2}L${x2-h*Math.cos(a-.4)} ${y2-h*Math.sin(a-.4)}L${x2-h*Math.cos(a+.4)} ${y2-h*Math.sin(a+.4)}Z" style="fill:${c}"/>`};
const lab=(x,y,t,c='var(--ink)',fs=17)=>R(x,y,t,fs,c);
const grid=(x0,y0,n,m,u=30)=>{let s='';for(let i=0;i<=n;i++)s+=`<line x1="${x0+i*u}" x2="${x0+i*u}" y1="${y0}" y2="${y0+m*u}" style="stroke:var(--line);stroke-width:1"/>`;for(let j=0;j<=m;j++)s+=`<line x1="${x0}" x2="${x0+n*u}" y1="${y0+j*u}" y2="${y0+j*u}" style="stroke:var(--line);stroke-width:1"/>`;return s};

/* ---------- 1. Vecteurs ---------- */
function gCarac(p){let s=grid(40,40,9,9);const k=ease(seg(p,0,.4));const O0=[100,280],E=[100+180*k,280-120*k];s+=ar(O0[0],O0[1],E[0],E[1],A,4)+`<circle cx="${O0[0]}" cy="${O0[1]}" r="5" style="fill:var(--ink)"/>`;
  if(p>.4)s+=lab(O0[0]-14,O0[1]+24,'origine',B,14);if(p>.55)s+=`<line x1="${O0[0]-60}" y1="${O0[1]+40}" x2="${E[0]+60}" y2="${E[1]-40}" style="stroke:var(--mut);stroke-dasharray:6 5"/>`+lab(330,110,'direction',B,14);
  if(p>.7)s+=lab(250,190,'sens',B,14);if(p>.82)s+=lab(130,330,'longueur : 1 carreau ↔ 10 N, donc F ≈ 72 N',O,15);return s+R(390,60,'F⃗',26,A)}
function gSomme(p){let s=grid(30,30,18,11,30);const F1=[150,-30],F2=[-30,-120],O0=[120,300];s+=ar(O0[0],O0[1],O0[0]+F1[0],O0[1]+F1[1],A)+lab(O0[0]+F1[0]/2,O0[1]+22,'F⃗₁',A)+ar(O0[0],O0[1],O0[0]+F2[0],O0[1]+F2[1],B)+lab(O0[0]-40,O0[1]-60,'F⃗₂',B);
  const k=ease(seg(p,.2,.55));const P=[O0[0]+F1[0],O0[1]+F1[1]];if(k>0)s+=ar(P[0],P[1],P[0]+F2[0]*k,P[1]+F2[1]*k,B)+`<line x1="${O0[0]+F2[0]}" y1="${O0[1]+F2[1]}" x2="${P[0]+F2[0]*k}" y2="${P[1]+F2[1]*k}" style="stroke:var(--line);stroke-dasharray:4 4"/>`;
  if(p>.6)s+=ar(O0[0],O0[1],O0[0]+(F1[0]+F2[0])*ease(seg(p,.6,.85)),O0[1]+(F1[1]+F2[1])*ease(seg(p,.6,.85)),O,4);if(p>.85)s+=lab(330,90,'F⃗₁ + F⃗₂ : bout à bout',O,17);return s}
function gDiff(p){let s='';const v1=[150,-70],v2=[150,70];const P1=[60,170],P2=[60,330];s+=ar(P1[0],P1[1],P1[0]+v1[0],P1[1]+v1[1],B)+lab(P1[0]+60,P1[1]-50,'v⃗₁',B)+ar(P2[0],P2[1],P2[0]+v2[0],P2[1]+v2[1],A)+lab(P2[0]+60,P2[1]+60,'v⃗₂',A);
  const M=[330,150];s+=`<circle cx="${M[0]}" cy="${M[1]}" r="5" style="fill:var(--ink)"/>`+lab(M[0]-16,M[1]-12,'M',`var(--ink)`,16);
  const k=ease(seg(p,.1,.35));if(k>0)s+=ar(lerp(P2[0],M[0],k),lerp(P2[1],M[1],k),lerp(P2[0],M[0],k)+v2[0],lerp(P2[1],M[1],k)+v2[1],A);
  const e=[M[0]+v2[0],M[1]+v2[1]];if(p>.4){const k2=ease(seg(p,.4,.65));s+=ar(e[0],e[1],e[0]-v1[0]*k2,e[1]-v1[1]*k2,B);if(k2>.9)s+=lab(e[0]-v1[0]/2+40,e[1]-v1[1]/2+26,'−v⃗₁',B)}
  if(p>.72){const d=[v2[0]-v1[0],v2[1]-v1[1]];s+=ar(M[0],M[1],M[0]+d[0]*ease(seg(p,.72,.9)),M[1]+d[1]*ease(seg(p,.72,.9)),O,4)}
  if(p>.9)s+=lab(330,380,'Δv⃗ = v⃗₂ − v⃗₁',O,20);return s}
function gScal(p){let s='';const u=[90,-40];const O0=[80,200];s+=ar(O0[0],O0[1],O0[0]+u[0],O0[1]+u[1],A)+lab(O0[0]+40,O0[1]+30,'u⃗',A);const k=lerp(1,3,ease(seg(p,.2,.6)));s+=ar(O0[0]+130,O0[1]+60,O0[0]+130+u[0]*k,O0[1]+60+u[1]*k,O,4)+lab(O0[0]+180,O0[1]+100,fr(k,1).replace(',0','')+' u⃗',O);
  if(p>.65)s+=ar(500,180,500-u[0],180-u[1],B)+lab(470,240,'−u⃗ : sens opposé',B,15);if(p>.85)s+=lab(300,370,'P⃗ = m g⃗ : même sens que g⃗, m fois plus long',A,16);return s}
const VEC=[
 {title:'Les caractéristiques d’un vecteur',dur:9,html:`<p>Un vecteur (force, vitesse…) a :</p><ul><li>une <b>origine</b> (point d’application) ;</li><li>une <b>direction</b> (la droite qui le porte) ;</li><li>un <b>sens</b> ;</li><li>une <b>valeur</b> (norme), représentée par sa longueur avec une <b>échelle</b>.</li></ul>`,frame:gCarac},
 {title:'Additionner des vecteurs',dur:10,html:`<p>Pour construire F⃗₁ + F⃗₂, on place les vecteurs <b>bout à bout</b> : l’origine de F⃗₂ à l’extrémité de F⃗₁. La somme va de l’origine du premier à l’extrémité du dernier.</p><p class="small">Attention : en général, la valeur de la somme n’est pas la somme des valeurs.</p>`,frame:gSomme},
 {title:'Soustraire : le vecteur Δv⃗',dur:11,html:`<p>Δv⃗ = v⃗₂ − v⃗₁ = v⃗₂ + (−v⃗₁).</p><ol><li>Reporter v⃗₂ au point d’étude.</li><li>À son extrémité, tracer −v⃗₁ (même direction, sens opposé).</li><li>Δv⃗ relie le point d’étude à l’extrémité de −v⃗₁.</li></ol>`,frame:gDiff},
 {title:'Multiplier par un nombre',dur:8,html:`<p>k u⃗ a la même direction que u⃗, une valeur multipliée par |k|, le même sens si k est positif, le sens opposé si k est négatif.</p><p class="f">P⃗ = m g⃗     Σ<span class="v">F</span> = m \\frac{Δ<span class="v">v</span>}{Δt}</p>`,frame:gScal}];

/* ---------- 2. Projections ---------- */

/* triangle rectangle du collège */
const TT=(x,y,t,c='var(--ink)',fs=16,a='middle')=>G.t(x,y,t,{s:fs,b:1,c,a});
function triangle(p,al=35,lab=['hypoténuse','côté adjacent','côté opposé'],showF=0){const a=al*Math.PI/180,L=330;const P0=[110,320],P1=[110+L*Math.cos(a),320],P2=[110+L*Math.cos(a),320-L*Math.sin(a)];let s='';
  const k=ease(seg(p,0,.25));s+=`<path d="M${P0} L${P1} L${P2} Z" style="fill:#f4f8fc;stroke:var(--ink);stroke-width:2.5;opacity:${.2+.8*k}"/>`+`<path d="M${P1[0]-18} 320 v-18 h18" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`;
  s+=`<path d="M${P0[0]+55} 320 A55 55 0 0 0 ${P0[0]+55*Math.cos(a)} ${320-55*Math.sin(a)}" style="fill:none;stroke:${O};stroke-width:2.5"/>`+TT(P0[0]+72,312,'α',O,18);
  if(p>.25)s+=`<line x1="${P0[0]}" y1="${P0[1]}" x2="${P2[0]}" y2="${P2[1]}" style="stroke:${B};stroke-width:6;opacity:.55"/>`+TT((P0[0]+P2[0])/2-30,(P0[1]+P2[1])/2-16,lab[0],B,16);
  if(p>.4)s+=`<line x1="${P0[0]}" y1="320" x2="${P1[0]}" y2="320" style="stroke:${A};stroke-width:6;opacity:.55"/>`+TT((P0[0]+P1[0])/2,348,lab[1],A,16);
  if(p>.55)s+=`<line x1="${P1[0]}" y1="320" x2="${P2[0]}" y2="${P2[1]}" style="stroke:${O};stroke-width:6;opacity:.55"/>`+TT(P1[0]+16,(320+P2[1])/2,lab[2],O,16,'start');
  if(p>.7)s+=TT(300,40,'cos α = adjacent ÷ hypoténuse',A,18)+TT(300,68,'sin α = opposé ÷ hypoténuse',O,18);
  if(p>.85)s+=TT(300,96,showF?'donc F_{x} = F × cos α et F_{y} = F × sin α':'tan α = opposé ÷ adjacent',showF?B:'var(--mut)',showF?17:15);return s}
function gProj(p,F=80,al=35){const x0=120,y0=300,u=3;const a=al*Math.PI/180;let s=axes(60,40,480,300,'x','y').replace(/axes/,'');const E=[x0+F*u*Math.cos(a),y0-F*u*Math.sin(a)];
  s+=ar(x0,y0,E[0],E[1],A,4)+lab(E[0]+10,E[1]-8,'F⃗',A,20);s+=`<path d="M${x0+60} ${y0} A60 60 0 0 0 ${x0+60*Math.cos(a)} ${y0-60*Math.sin(a)}" style="fill:none;stroke:var(--mut);stroke-width:2"/>`+lab(x0+70,y0-14,'α',`var(--mut)`,16);
  const k=ease(seg(p,.2,.5));if(k>0)s+=`<line x1="${E[0]}" y1="${E[1]}" x2="${E[0]}" y2="${lerp(E[1],y0,k)}" style="stroke:var(--mut);stroke-dasharray:5 4"/><line x1="${E[0]}" y1="${E[1]}" x2="${lerp(E[0],x0,k)}" y2="${E[1]}" style="stroke:var(--mut);stroke-dasharray:5 4"/>`;
  if(p>.45)s+=`<path d="M${x0} ${y0} L${E[0]} ${y0} L${E[0]} ${E[1]} Z" style="fill:rgba(240,180,60,.12)"/><path d="M${E[0]-14} ${y0} v-14 h14" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`+TT((x0+E[0])/2-40,(y0+E[1])/2-14,'hypoténuse : F',A,13);
  if(p>.5)s+=ar(x0,y0,E[0],y0,B,4)+lab((x0+E[0])/2,y0+26,'F_{x} = F cos α',B,16)+TT((x0+E[0])/2,y0+50,'côté adjacent',B,12);if(p>.65)s+=ar(x0,y0,x0,E[1],O,4)+lab(x0-70,(y0+E[1])/2,'F_{y} = F sin α',O,16)+`<line x1="${E[0]}" y1="${y0}" x2="${E[0]}" y2="${E[1]}" style="stroke:${O};stroke-width:4;opacity:.5"/>`+TT(E[0]+12,(y0+E[1])/2+30,'côté opposé',O,12,'start');
  if(p>.85)s+=lab(330,380,'F = √(F_{x}² + F_{y}²)',A,18);return s}
function gPente(p,al=25){const a=al*Math.PI/180;let s='';const A0=[80,330],L=440;const T=[A0[0]+L*Math.cos(a),A0[1]-L*Math.sin(a)];s+=`<path d="M${A0[0]} ${A0[1]} L${T[0]} ${T[1]} L${T[0]} ${A0[1]} Z" style="fill:#eee;stroke:var(--ink);stroke-width:2"/>`;
  const C=[A0[0]+250*Math.cos(a),A0[1]-250*Math.sin(a)];const n=[-Math.sin(a),-Math.cos(a)];const G0=[C[0]+n[0]*30,C[1]+n[1]*30];s+=`<g transform="rotate(${-al} ${G0[0]} ${G0[1]})"><rect x="${G0[0]-40}" y="${G0[1]-30}" width="80" height="60" rx="6" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/></g>`;
  const P=150;s+=ar(G0[0],G0[1],G0[0],G0[1]+P,B,4)+lab(G0[0]+14,G0[1]+P,'P⃗',B,18);const k=ease(seg(p,.25,.6));
  if(k>0){const Pt=P*Math.sin(a),Pn=P*Math.cos(a);const tv=[-Math.cos(a),Math.sin(a)],nv=[-n[0],-n[1]];s+=ar(G0[0],G0[1],G0[0]+tv[0]*Pt*k,G0[1]+tv[1]*Pt*k,O,3.5)+ar(G0[0],G0[1],G0[0]+nv[0]*Pn*k,G0[1]+nv[1]*Pn*k,A,3.5);
   if(k>.95){const Q=[G0[0]+nv[0]*Pn,G0[1]+nv[1]*Pn],Pe=[G0[0],G0[1]+P];s+=`<path d="M${G0} L${Q} L${Pe} Z" style="fill:rgba(240,180,60,.15);stroke:var(--mut);stroke-dasharray:4 3"/>`+lab(G0[0]+tv[0]*Pt-70,G0[1]+tv[1]*Pt+10,'P sin α',O,15)+lab(G0[0]+nv[0]*Pn+40,G0[1]+nv[1]*Pn+20,'P cos α',A,15)+TT(G0[0]+8,G0[1]+34,'α',O,15,'start')+TT(G0[0]-50,G0[1]+P*.75,'P : hypoténuse',B,12,'end')}}
  s+=lab(A0[0]+60,A0[1]-10,'α',`var(--mut)`,16);if(p>.75)s+=lab(200,60,'composante le long de la pente : P sin α',O,16)+lab(200,88,'composante perpendiculaire : P cos α',A,16);return s}
function gScal2(p){let s='';const x0=120,y0=250;const al=lerp(0,180,ease(seg(p,.05,.85)));const a=al*Math.PI/180;s+=ar(x0,y0,x0+300,y0,`var(--mut)`,3)+lab(x0+300,y0+26,'AB⃗',`var(--mut)`,16)+ar(x0,y0,x0+150*Math.cos(a),y0-150*Math.sin(a),A,4)+lab(x0+170*Math.cos(a),y0-170*Math.sin(a),'F⃗',A,18);
  const c=Math.cos(a);s+=ar(x0,y0+40,x0+150*c,y0+40,O,4)+lab(x0+75*c,y0+70,'F cos α',O,15);s+=lab(400,80,'α = '+Math.round(al)+'°',`var(--ink)`,18)+lab(400,110,'cos α = '+fr(c,2),O,18);
  s+=lab(300,370,'W = F⃗·AB⃗ = F × AB × cos α',A,18);return s}
const PROJ=[
 {title:'Rappel du collège : le triangle rectangle',dur:12,html:`<p>Dans un triangle rectangle, pour l’angle α :</p><ul><li>l’<b>hypoténuse</b> est le plus grand côté, en face de l’angle droit ;</li><li>le côté <b>adjacent</b> touche l’angle α ;</li><li>le côté <b>opposé</b> est en face de α.</li></ul><p class="f">cos α = \\frac{adjacent}{hypoténuse} \u2003 sin α = \\frac{opposé}{hypoténuse}</p><p class="small">Moyen mnémotechnique : CAH SOH TOA.</p>`,frame:p=>triangle(p)},
 {title:'Un vecteur, c’est l’hypoténuse',dur:11,html:`<p>Pour projeter un vecteur F⃗, on dessine un <b>triangle rectangle</b> : F⃗ est l’hypoténuse, ses composantes sont les deux autres côtés.</p><ul><li>F<sub>x</sub> : côté adjacent à α, donc F<sub>x</sub> = F × cos α ;</li><li>F<sub>y</sub> : côté opposé à α, donc F<sub>y</sub> = F × sin α.</li></ul><p class="small">Toujours repérer l’angle α avant de choisir cos ou sin !</p>`,frame:p=>triangle(p,35,['hypoténuse : F','adjacent : F_{x}','opposé : F_{y}'],1)},
 {title:'Projeter un vecteur sur deux axes',dur:11,html:`<p>Dans un repère, un vecteur F⃗ faisant l’angle α avec l’axe (Ox) a pour coordonnées :</p><p class="f">F_{x} = F cos α     F_{y} = F sin α</p><p>Et réciproquement : F = √(F<sub>x</sub>² + F<sub>y</sub>²).</p><p class="small">Rappel : cos est « côté adjacent / hypoténuse », sin « côté opposé / hypoténuse ».</p>`,frame:p=>gProj(p)},
 {title:'Le poids sur un plan incliné',dur:11,html:`<p>On décompose le poids selon la pente et la perpendiculaire à la pente :</p><ul><li>le long de la pente : P sin α (c’est elle qui fait glisser) ;</li><li>perpendiculaire : P cos α (compensée par la réaction du support).</li></ul><p class="small">Astuce : l’angle entre P⃗ et la perpendiculaire à la pente est égal à α.</p>`,frame:p=>gPente(p)},
 {title:'Le produit scalaire : le travail',dur:10,html:`<p>Le travail d’une force constante utilise la projection de F⃗ sur le déplacement :</p><p class="f">W = <span class="v">F</span>·<span class="v">AB</span> = F × AB × cos α</p><p>cos α est positif pour α entre 0° et 90°, nul pour 90°, négatif au-delà.</p>`,frame:gScal2}];

/* ---------- 3. Fonctions affines ---------- */
function gAff(p,a=.8,b=1,col=A){const x=80,y=40,w=460,h=300;let s=axes(x,y,w,h,'x','y');const X=u=>x+u/10*w,Y=v=>y+h-v/10*h;s+=curve(x,y,w,h,u=>a*u+b,ease(seg(p,0,.4)),col,[0,10],[0,10]);
  if(p>.45){const x1=2,x2=8;s+=`<circle cx="${X(x1)}" cy="${Y(a*x1+b)}" r="5" style="fill:${B}"/><circle cx="${X(x2)}" cy="${Y(a*x2+b)}" r="5" style="fill:${B}"/>`;s+=`<path d="M${X(x1)} ${Y(a*x1+b)} H${X(x2)} V${Y(a*x2+b)}" style="fill:none;stroke:${O};stroke-width:2.5;stroke-dasharray:6 4"/>`+lab((X(x1)+X(x2))/2,Y(a*x1+b)+24,'Δx',O,16)+lab(X(x2)+24,(Y(a*x1+b)+Y(a*x2+b))/2,'Δy',O,16)}
  if(p>.7)s+=`<circle cx="${X(0)}" cy="${Y(b)}" r="6" style="fill:${O}"/>`+lab(X(0)+46,Y(b)+5,'b',O,18);if(p>.85)s+=lab(x+w-130,y+30,'a = Δy / Δx',A,18);return s}
function gProp(p){const x=80,y=40,w=460,h=300;let s=axes(x,y,w,h,'x','y');s+=curve(x,y,w,h,u=>.7*u,ease(seg(p,0,.45)),A,[0,10],[0,10]);if(p>.45)s+=curve(x,y,w,h,u=>.5*u+3,ease(seg(p,.45,.8)),B,[0,10],[0,10]);
  if(p>.8)s+=lab(x+w-120,y+h-170,'y = k x',A,17)+lab(x+w-150,y+60,'y = a x + b',B,17);return s}
function gCaracPile(p){const x=80,y=40,w=460,h=300;const E0=4.5,r=1.5;const pts=[[.2,E0-r*.2],[.6,E0-r*.6],[1,E0-r],[1.4,E0-r*1.4],[1.8,E0-r*1.8],[2.2,E0-r*2.2]].map(q=>[q[0],q[1]+.05*Math.sin(q[0]*9)]);
  const ser=[{pts:pts.slice(0,Math.ceil(ease(seg(p,0,.4))*6)),dots:1,c:B}];if(p>.45)ser.push({pts:[[0,E0],[2.8,E0-r*2.8]],c:A,w:2.5});const Pl=plot(x,y,w,h,[0,3],[0,5],ser,'I (A)','U (V)',{tx:[0,1,2,3],ty:[0,1,2,3,4,5]});let s=Pl.svg;
  if(p>.6)s+=lab(Pl.X(0)+70,Pl.Y(E0)-8,'ordonnée à l’origine : E = 4,5 V',O,15);if(p>.8)s+=lab(Pl.X(1.9),Pl.Y(2.4),'pente = −r = −1,5 Ω',A,15);return s}
const AFF=[
 {title:'La fonction affine y = a x + b',dur:11,html:`<p>Sa représentation est une <b>droite</b>.</p><ul><li><b>a</b> est le <b>coefficient directeur</b> (la pente) : a = Δy / Δx = (y₂ − y₁) / (x₂ − x₁) ;</li><li><b>b</b> est l’<b>ordonnée à l’origine</b> : la valeur de y pour x = 0.</li></ul><p class="small">En physique, a et b ont une unité : celle de y divisée par celle de x pour a, celle de y pour b.</p>`,frame:p=>gAff(p)},
 {title:'Proportionnalité ou pas ?',dur:8,html:`<p>Deux grandeurs sont <b>proportionnelles</b> si leur graphique est une droite qui <b>passe par l’origine</b> : y = k x.</p><p>Une droite qui ne passe pas par l’origine traduit une relation affine, pas une proportionnalité.</p>`,frame:gProp},
 {title:'Exploiter une droite expérimentale',dur:12,html:`<p>Exemple : caractéristique d’une pile U = E − r I.</p><ol><li>Tracer les points mesurés, puis la droite qui passe au plus près.</li><li>Lire l’ordonnée à l’origine : E.</li><li>Calculer la pente avec deux points éloignés <b>de la droite</b> (pas des mesures) : −r.</li></ol>`,frame:gCaracPile}];

/* ---------- 4. Puissances de 10 et unités ---------- */
const PREF=[['G','giga','10⁹'],['M','méga','10⁶'],['k','kilo','10³'],['m','milli','10⁻³'],['µ','micro','10⁻⁶'],['n','nano','10⁻⁹'],['p','pico','10⁻¹²']];
function gPref(p){let s='';PREF.forEach(([sy,n,v],i)=>{if(p<i*.1)return;const y=60+i*44;s+=`<rect x="120" y="${y-26}" width="360" height="36" rx="8" style="fill:${i===3?'var(--acc-soft)':'none'};stroke:var(--line)"/>`+lab(170,y,sy,A,20)+lab(290,y,n,`var(--ink)`,17)+lab(420,y,v,O,18)});
  if(p>.8)s+=lab(300,385,'540 nm = 540 × 10⁻⁹ m = 5,40 × 10⁻⁷ m',A,17);return s}
const POW=[
 {title:'L’écriture scientifique',dur:10,html:`<p>Un nombre s’écrit <b>a × 10ⁿ</b>, avec 1 ≤ a &lt; 10 et n entier.</p><p class="f">10^{a} × 10^{b} = 10^{a+b}     \\frac{10^{a}}{10^{b}} = 10^{a−b}     (10^{a})^{b} = 10^{a b}</p>`,frame:D([{p:['0,000 25 = 2,5 × 10^{−4}'],n:'la virgule recule de 4 rangs'},{p:['6 020 000 = 6,02 × 10^{6}']},{p:['(3 × 10^{8}) × (2 × 10^{−3}) = 6 × 10^{5}'],n:'on multiplie les nombres, on additionne les exposants'},{p:[{f:['6,0 × 10^{−4}','2,0 × 10^{−2}']},' = 3,0 × 10^{−2}'],n:'on divise, on soustrait les exposants'}],{fs:21,x:30})},
 {title:'Les préfixes',dur:9,html:`<p>Les préfixes remplacent une puissance de 10 :</p><p class="small">Attention à la casse : m (milli) et M (méga) n’ont rien à voir.</p>`,frame:gPref},
 {title:'Convertir des surfaces et des volumes',dur:12,html:`<p>Quand l’unité est au carré ou au cube, le facteur de conversion l’est aussi.</p><ul><li>1 cm² = (10⁻² m)² = 10⁻⁴ m²</li><li>1 cm³ = 1 mL = 10⁻⁶ m³ ; 1 L = 1 dm³ = 10⁻³ m³</li><li>1 g/L = 1 kg/m³</li></ul>`,frame:D([{p:['S = 25 cm² = 25 × (10^{−2} m)²']},{p:['S = 25 × 10^{−4} m² = 2,5 × 10^{−3} m²']},{p:['V = 250 mL = 250 × 10^{−6} m³ = 2,5 × 10^{−4} m³']},{p:[box('ρ = 1,2 g/L = 1,2 kg/m³',A)]}],{fs:20,x:30})},
 {title:'Chiffres significatifs et ordres de grandeur',dur:10,html:`<p>Un résultat garde autant de chiffres significatifs que la donnée la moins précise.</p><p>L’<b>ordre de grandeur</b> est la puissance de 10 la plus proche : 6,4 × 10⁶ m → 10⁷ m.</p>`,frame:D([{p:['0,0250 : 3 chiffres significatifs'],n:'les zéros de tête ne comptent pas'},{p:['v = d / t = 12,6 / 3,1 = 4,064…']},{p:[box('v = 4,1 m/s',A)],n:'2 chiffres, comme 3,1'},{p:['rayon de la Terre : 6,4 × 10^{6} m → 10^{7} m']}],{fs:21,x:30})}];

/* ---------- 5. Isoler une grandeur ---------- */
const ISO=[
 {title:'La méthode',dur:9,html:`<p>Pour isoler une grandeur, on fait <b>la même opération des deux côtés</b>, une étape à la fois, jusqu’à la laisser seule.</p><ul><li>un terme ajouté passe de l’autre côté en étant retranché ;</li><li>un facteur qui multiplie passe de l’autre côté en divisant ;</li><li>un carré se défait avec une racine carrée.</li></ul>`,frame:D([{p:['λ = ',{f:['v','f']}]},{p:['λ × f = v'],n:'× f des deux côtés'},{p:[box('f = v / λ',A)],n:'÷ λ des deux côtés'}],{fs:26,x:60})},
 {title:'Isoler v dans l’énergie cinétique',dur:11,html:`<p>Quelle vitesse pour une énergie cinétique donnée ?</p>`,frame:D([{p:['E_{c} = ',{f:['1','2']},' m v²']},{p:['2 E_{c} = m v²'],n:'× 2'},{p:[{f:['2 E_{c}','m']},' = v²'],n:'÷ m'},{p:[box('v = √(2 E_{c} / m)',A)],n:'racine carrée (v positive)'}],{fs:24,x:60})},
 {title:'Isoler d dans la loi de Coulomb',dur:12,html:`<p>À quelle distance deux charges exercent-elles une force donnée ?</p>`,frame:D([{p:['F = k ',{f:['|q_{A} q_{B}|','d²']}]},{p:['F d² = k |q_{A} q_{B}|'],n:'× d²'},{p:['d² = ',{f:['k |q_{A} q_{B}|','F']}],n:'÷ F'},{p:[box('d = √(k |q_{A} q_{B}| / F)',A)],n:'racine carrée'}],{fs:23,x:50})},
 {title:'Isoler une grandeur dans une différence',dur:11,html:`<p>Loi fondamentale de la statique des fluides : quelle profondeur pour une pression donnée ?</p>`,frame:D([{p:['P = P_{0} + ρ g h']},{p:['P − P_{0} = ρ g h'],n:'− P₀'},{p:[box('h = (P − P_{0}) / (ρ g)',A)],n:'÷ ρ g'}],{fs:25,x:60})}];


/* ---------- 0. Carte ---------- */
const MAP1=[['1-2 Mole, avancement, dosage','puissances de 10 · proportions · droite d’étalonnage'],['3 Titrage','proportions à l’équivalence · isoler'],['4-5 Couleurs, lumière','puissances de 10 · isoler (E = h × c ÷ λ)'],['6 Lentilles','fractions et inverses (C = 1 ÷ f′)'],['9 Ondes mécaniques','isoler (λ = v T) · conversions'],['10 Mouvement','vecteurs · Δv⃗ · échelle'],['11 Énergie mécanique','projections (cos α) · racine carrée'],['15 Champs','inverse du carré · puissances de 10'],['16 Électricité','fonction affine U = E − r I'],['17 Fluides','proportionnalité inverse (P V = cte) · isoler']];
function carte1(p){let s='';MAP1.forEach(([c,o],i)=>{if(p<i*.07)return;const y=22+i*37;s+=`<rect x="10" y="${y}" width="580" height="32" rx="6" style="fill:${i%2?'#fff':'var(--soft)'};stroke:var(--line)"/>`+G.t(20,y+21,c,{s:13,b:1,a:'start',c:B})+G.t(250,y+21,o,{s:12,a:'start'})});return s}
/* ---------- 6. Proportions ---------- */
const PROPO=[
 {title:'Proportions stœchiométriques',dur:12,html:`<p>Pour a A + b B → c C + d D, les quantités consommées sont proportionnelles aux nombres stœchiométriques : pour un avancement x, il disparaît a x de A et b x de B.</p><p>Le réactif limitant est celui pour lequel n / a (ou n / b) est le plus petit.</p>`,frame:D([{p:['2 H_{2} + O_{2} → 2 H_{2}O']},{p:['n(H_{2}) = 3,0 mol : ',{f:['3,0','2']},' = 1,5']},{p:['n(O_{2}) = 2,0 mol : ',{f:['2,0','1']},' = 2,0']},{p:[box('x_{max} = 1,5 mol : H₂ limitant',A)],n:'le plus petit quotient'}],{fs:21,x:30})},
 {title:'À l’équivalence d’un titrage',dur:11,html:`<p>À l’équivalence, les réactifs ont été introduits dans les proportions stœchiométriques :</p><p class="f">\\frac{n_{titré}}{a} = \\frac{n_{versé}}{b}</p>`,frame:D([{p:['I_{2} + 2 S_{2}O_{3}^{2−} → 2 I^{−} + S_{4}O_{6}^{2−}']},{p:['n(I_{2}) = ',{f:['c × V_{E}','2']}],n:'a = 1 ; b = 2'},{p:['c(I_{2}) = ',{f:['c × V_{E}','2 V_{0}']}],n:'on divise par V₀'}],{fs:21,x:30})}];
/* ---------- 7. Inverse du carré, racines ---------- */
function gInv(p){const Pl=plot(80,40,460,290,[0,4],[0,1.1],[{pts:Array.from({length:60},(_,i)=>{const d=.5+i*3.5/59;return[d,Math.min(1.1,.25/(d*d))]}).filter(q=>q[0]<=.5+3.5*ease(seg(p,0,.6))),c:A,w:3}],'d','F',{tx:[0,1,2,3,4],ty:[0,.5,1]});let s=Pl.svg;
  if(p>.6)s+=`<circle cx="${Pl.X(1)}" cy="${Pl.Y(.25)}" r="6" style="fill:${O}"/><circle cx="${Pl.X(2)}" cy="${Pl.Y(.0625)}" r="6" style="fill:${O}"/>`+G.t(Pl.X(1)+60,Pl.Y(.25)-10,'d → F',{s:14,b:1,c:O})+G.t(Pl.X(2)+80,Pl.Y(.0625)-14,'2d → F / 4',{s:14,b:1,c:O});return s}
const INV=[
 {title:'La loi en 1/d²',dur:11,html:`<p>Coulomb et la gravitation : F = k × q<sub>A</sub>q<sub>B</sub> / d². Si d est multipliée par 2, F est divisée par 2² = 4 ; si d est divisée par 3, F est multipliée par 9.</p>`,frame:gInv},
 {title:'Racine carrée',dur:10,html:`<p>√ défait un carré : si v² = 2 g h, alors v = √(2 g h). Si h est multipliée par 4, v n’est multipliée que par 2.</p>`,frame:D([{p:['v² = 2 g h']},{p:[box('v = √(2 g h)',A)],n:'racine carrée des deux côtés (v positive)'},{p:['h × 4 → v × √4 = v × 2']}],{fs:24,x:50})},
 {title:'Fractions et inverses',dur:10,html:`<p>Vergence et focale : C = 1 / f′. Pour additionner des inverses, on calcule chacun puis on inverse le résultat.</p>`,frame:D([{p:['f′ = 20 cm = 0,20 m']},{p:['C = ',{f:['1','0,20']},' = 5,0 δ']},{p:['C = 10 δ ⇒ f′ = ',{f:['1','10']},' = 0,10 m = 10 cm']}],{fs:23,x:50})}];
/* ---------- 8. Mesures et incertitudes ---------- */
function gHist(p){const V=[9.62,9.71,9.75,9.78,9.80,9.81,9.82,9.84,9.86,9.89,9.93,9.99];let s='';const bins={};V.forEach(v=>{const b=Math.floor((v-9.6)/.05);bins[b]=(bins[b]||0)+1});Object.entries(bins).forEach(([b,n])=>{const k=ease(seg(p,0,.5));s+=`<rect x="${80+b*55}" y="${300-n*45*k}" width="50" height="${n*45*k}" style="fill:${B};opacity:.75"/>`});
  s+=`<line x1="70" x2="530" y1="300" y2="300" style="stroke:var(--ink)"/>`;for(let b=0;b<=8;b++)s+=G.t(80+b*55,320,fr(9.6+b*.05,2),{s:11,c:'var(--mut)'});
  if(p>.55){const m=V.reduce((a,b)=>a+b)/V.length;const x=80+(m-9.6)/.05*55;s+=`<line x1="${x}" x2="${x}" y1="80" y2="300" style="stroke:${O};stroke-width:3"/>`+G.t(x,70,'moyenne '+fr(m,3),{s:14,b:1,c:O})}
  if(p>.8)s+=G.t(300,370,'s = écart-type ; u = s / √n',{s:16,b:1,c:A});return s}
const MES=[
 {title:'Moyenne, écart-type, incertitude-type',dur:12,html:`<p>Pour n mesures répétées d’une même grandeur :</p><ul><li>meilleure estimation : la <b>moyenne</b> ;</li><li>dispersion : l’<b>écart-type</b> s (calculatrice, tableur) ;</li><li>incertitude-type sur la moyenne : <b>u = s / √n</b>.</li></ul>`,frame:gHist},
 {title:'Écrire et comparer un résultat',dur:11,html:`<p>On écrit : g = 9,82 N/kg avec u(g) = 0,03 N/kg (u avec 1 ou 2 chiffres significatifs).</p><p>Comparaison à une référence : on calcule |x − x<sub>réf</sub>| / u(x). Si ce quotient est inférieur ou égal à 2, le résultat est compatible avec la référence.</p>`,frame:D([{p:['g = 9,82 N/kg ; u(g) = 0,03 N/kg']},{p:[{f:['|9,82 − 9,81|','0,03']},' = 0,33']},{p:[box('0,33 ≤ 2 : compatible',A)]}],{fs:22,x:40})}];
/* ---------- Exercices ---------- */
const EXO={id:'exercice',label:'Exercices 🎲',type:'exo',kick:'Entraînement',vars:()=>({F:rnd(20,90,0),al:pick([20,30,40,50,60]),x1:rnd(.5,2,1),x2:rnd(6,9,1),a:rnd(.3,1.5,2),b:rnd(.5,3,1),V:pick([25,50,125,250,500]),S:pick([4,12,25,60]),Ec:rnd(50,900,0),m:pick([.5,1,2,5]),lam:pick([0.5,0.85,1.7,3.4]),fq:pick([100,200,400,680]),nH:pick([1,2,3,5,6]),nO:pick([1,1.5,2,3]),Fc:rnd(1,20,1),k:pick([2,3,4]),n:pick([4,9,10,16,25]),s:rnd(.02,.3,2)}),stages:[
 {title:'Composante horizontale',kind:'num',html:v=>`<p>Une force F = ${v.F} N fait un angle α = ${v.al}° avec l’horizontale.</p>`,q:'Calcule sa composante horizontale F<sub>x</sub>.',u:'N',a:v=>v.F*Math.cos(v.al*Math.PI/180),tol:.02,hints:['F<sub>x</sub> = F cos α (calculatrice en degrés).'],frame:(p,c,v)=>gProj(p?1:.45,60,v.al)},
 {title:'Composante verticale',kind:'num',html:v=>`<p>Même force : F = ${v.F} N, α = ${v.al}°.</p>`,q:'Calcule F<sub>y</sub>.',u:'N',a:v=>v.F*Math.sin(v.al*Math.PI/180),tol:.02,hints:['F<sub>y</sub> = F sin α.'],frame:(p,c,v)=>gProj(p?1:.6,60,v.al)},
 {title:'Coefficient directeur',kind:'num',html:v=>`<p>Une droite passe par les points (${f(v.x1,1)} ; ${f(v.a*v.x1+v.b,2)}) et (${f(v.x2,1)} ; ${f(v.a*v.x2+v.b,2)}).</p>`,q:'Calcule son coefficient directeur.',a:v=>v.a,tol:.02,hints:['a = (y₂ − y₁) / (x₂ − x₁).'],frame:(p,c,v)=>gAff(p?1:.6,Math.min(.9,v.a),v.b)},
 {title:'Ordonnée à l’origine',kind:'num',html:v=>`<p>Même droite, de coefficient directeur a = ${f(v.a,2)}, passant par (${f(v.x1,1)} ; ${f(v.a*v.x1+v.b,2)}).</p>`,q:'Calcule b.',a:v=>v.b,tol:.02,hints:['b = y₁ − a x₁.'],frame:(p,c,v)=>gAff(p?1:.75,Math.min(.9,v.a),v.b)},
 {title:'Convertir un volume',kind:'num',html:v=>`<p>V = ${v.V} mL.</p>`,q:'Convertis en m³ (tu peux écrire 2,5×10^-4 ou 2,5e-4).',u:'m³',a:v=>v.V*1e-6,tol:.01,hints:['1 mL = 1 cm³ = 10⁻⁶ m³.'],frame:D([{p:['1 mL = 1 cm³ = 10^{−6} m³']}],{fs:24,x:60})},
 {title:'Convertir une surface',kind:'num',html:v=>`<p>S = ${v.S} cm².</p>`,q:'Convertis en m².',u:'m²',a:v=>v.S*1e-4,tol:.01,hints:['1 cm² = (10⁻² m)² = 10⁻⁴ m².'],frame:D([{p:['1 cm² = 10^{−4} m²']}],{fs:24,x:60})},
 {title:'Isoler v',kind:'num',html:v=>`<p>Un objet de masse ${f(v.m,1)} kg a une énergie cinétique de ${v.Ec} J.</p>`,q:'Calcule sa vitesse.',u:'m·s⁻¹',a:v=>Math.sqrt(2*v.Ec/v.m),tol:.02,hints:['v = √(2 E<sub>c</sub> / m).'],frame:p=>ISO[1].frame(p?1:.3)},
 {title:'Isoler f',kind:'num',html:v=>`<p>Une onde a une longueur d’onde λ = ${f(v.lam,2)} m et se propage à 340 m·s⁻¹.</p>`,q:'Calcule sa fréquence.',u:'Hz',a:v=>340/v.lam,tol:.02,hints:['f = v / λ.'],frame:p=>ISO[0].frame(p?1:.3)},
 {title:'Réactif limitant',kind:'num',html:v=>`<p>2 H₂ + O₂ → 2 H₂O, avec n(H₂) = ${f(v.nH,1)} mol et n(O₂) = ${f(v.nO,1)} mol.</p>`,q:'Avancement maximal x<sub>max</sub> ?',u:'mol',a:v=>Math.min(v.nH/2,v.nO),tol:.01,hints:['x<sub>max</sub> = le plus petit de n(H₂)/2 et n(O₂)/1.'],frame:p=>PROPO[0].frame(p?1:.4)},
 {title:'Loi en 1/d²',kind:'num',html:v=>`<p>Deux charges s’attirent avec une force F = ${f(v.Fc,1)} N. On multiplie leur distance par ${v.k}.</p>`,q:'Nouvelle valeur de la force ?',u:'N',a:v=>v.Fc/(v.k*v.k),tol:.02,hints:['F est divisée par k².'],frame:gInv},
 {title:'Incertitude-type',kind:'num',html:v=>`<p>n = ${v.n} mesures, écart-type s = ${f(v.s,2)}.</p>`,q:'Incertitude-type u = s / √n ?',a:v=>v.s/Math.sqrt(v.n),tol:.02,hints:['u = s / √n.'],frame:gHist},
 {title:'Bilan',kind:'end',html:`<p>Exercice terminé. Clique sur « Nouvelles valeurs » pour t’entraîner encore.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Construire somme et différence de vecteurs.</li><li>Projeter un vecteur avec cos et sin.</li><li>Exploiter une droite : pente et ordonnée à l’origine.</li><li>Convertir et isoler une grandeur.</li></ul></div>`,frame:gSomme}]};

window.CHAP={num:'M',chip:'∫',theme:'maths',level:'premiere',sub:'Première spé · Boîte à outils',title:'Les maths du physicien',tabs:[
 {id:'carte',label:'Quel outil, quel chapitre ?',type:'slides',kick:'Fiche',slides:[{title:'Les outils dont tu as besoin',dur:10,html:`<p>Chaque chapitre de Première utilise quelques outils mathématiques. Repère ceux de ton chapitre, puis ouvre la fiche correspondante.</p>`,frame:carte1}]},
 {id:'vecteurs',label:'Vecteurs',type:'slides',kick:'Fiche',slides:VEC},
 {id:'projections',label:'Projections',type:'slides',kick:'Fiche',slides:PROJ},
 {id:'affines',label:'Fonctions affines',type:'slides',kick:'Fiche',slides:AFF},
 {id:'puissances',label:'Puissances de 10, unités',type:'slides',kick:'Fiche',slides:POW},
 {id:'isoler',label:'Isoler une grandeur',type:'slides',kick:'Fiche',slides:ISO},
 {id:'proportions',label:'Proportions',type:'slides',kick:'Fiche',slides:PROPO},
 {id:'inverses',label:'1/d², racines, inverses',type:'slides',kick:'Fiche',slides:INV},
 {id:'mesures',label:'Mesures et incertitudes',type:'slides',kick:'Fiche',slides:MES},EXO]};
for(const t of window.CHAP.tabs)for(const x of (t.slides||t.stages||[]))if(typeof x.html==='string')x.html=x.html.replace(/(.)⃗/g,'<span class="v">$1</span>');
}
