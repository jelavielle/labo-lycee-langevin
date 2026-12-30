{
/* BTS Ciel · Chapitre 3 · Caractéristiques et représentations temporelles de signaux (plan C03 de Dje) */
//@include btskit.js
//@use G1 chapters_bts_src/sig01.js
const D=MG.D,box=MG.box;const F=i=>STL.sl(G1,'cours',i)[0].frame;
const PH=[[0,'0'],[Math.PI/2,'π/2'],[-Math.PI/2,'−π/2'],[Math.PI,'π'],[Math.PI/4,'π/4'],[-Math.PI/4,'−π/4'],[Math.PI/3,'π/3'],[-Math.PI/3,'−π/3']];
function qualif(p){let s='';const L=[['constant',t=>2.5],['variable aléatoire (bruit)',t=>Math.sin(t*37.1)*Math.cos(t*11.3)*1.6+Math.sin(t*5.7)*.6],['variable périodique',t=>1.4*Math.cos(2*Math.PI*t)+.6*Math.cos(6*Math.PI*t)],['binaire (deux niveaux)',t=>[1,0,1,1,0,1,0,0][Math.floor(t*4)%8]*3]];
  L.forEach(([n,f],i)=>{if(p<i*.2)return;const x=40+(i%2)*285,y=40+Math.floor(i/2)*185;s+=plot(x,y+20,240,120,[0,2],[-3.5,3.5],[{pts:Array.from({length:401},(_,k)=>[k/200,f(k/200)]),c:ACC}],'','',{ty:[0]})+T(x+120,y+8,n,{s:15,b:1})});return s}
function motif(p){const f=t=>{const u=t%1;return u<.3?3:u<.5?-1:1};let s=plot(80,60,440,240,[0,3],[-2,4],[{pts:Array.from({length:601},(_,k)=>[k/200,f(k/200)]),c:ACC}],'t (ms)','u (V)',{tx:[0,1,2,3],ty:[-1,0,1,3]});const X=t=>80+t/3*440;
  if(p>.35)s+=`<rect x="${X(1)}" y="60" width="${X(2)-X(1)}" height="240" style="fill:${C2};opacity:.13"/>`+T((X(1)+X(2))/2,80,'un motif',{s:15,b:1,c:C2});if(p>.6)s+=`<path d="M${X(1)} 320H${X(2)}" style="stroke:${C1};stroke-width:3"/>`+T((X(1)+X(2))/2,345,'T = durée d’un motif',{s:15,b:1,c:C1});
  if(p>.8)s+=T(300,385,'on repère deux points identiques consécutifs (même valeur, même sens de variation)',{s:14,b:1,c:AI});return s}
function cosw(p,Um=3,f=1,phi=0,o={}){const X=t=>90+t/2*440,Y=u=>190-u/4*120;const k=ease(seg(p,0,.55));let s=plot(90,70,440,240,[0,2],[-4,4],[{pts:Array.from({length:Math.max(2,Math.round(401*k))},(_,i)=>[i/200,Um*Math.cos(2*Math.PI*f*i/200+phi)]),c:ACC},...(o.ref?[{pts:Array.from({length:401},(_,i)=>[i/200,Um*Math.cos(2*Math.PI*f*i/200)]),c:MUT,w:1.5,dash:1}]:[])],'t (ms)','u (V)',{tx:[0,.5,1,1.5,2],ty:[-4,-2,0,2,4]});
  if(p>.6&&!o.ref){s+=`<path d="M${X(0)+4} ${Y(0)}V${Y(Um)}" style="stroke:${C2};stroke-width:2.5"/>`+T(X(0)+12,Y(Um/2),'U_{m}',{s:15,b:1,a:'start',c:C2})+`<path d="M${X(0)} ${Y(-3.6)}H${X(1/f)}" style="stroke:${C1};stroke-width:2.5"/>`+T(X(.5/f),Y(-3.6)-8,'T',{s:16,b:1,c:C1})}
  if(o.ref&&p>.6){const dt=-phi/(2*Math.PI*f);const t0=dt>=0?dt:1/f+dt;s+=`<path d="M${X(0)} ${Y(Um)+0}H${X(t0)}" style="stroke:${C3};stroke-width:3"/>`+T(X(t0/2),Y(Um)-10,'τ',{s:15,b:1,c:C3})}
  if(p>.8)s+=T(310,375,o.lab||'u(t) = U_{m} cos(ωt + φ)  ;  ω = 2πf = 2π ÷ T',{s:16,b:1,c:AI});return s}
function moy(p){return F(2)(p)}
const SL=[
 {title:'Qualifier un signal',dur:13,html:`<p>Un signal est <b>constant</b> ou <b>variable</b>. Un signal variable est <b>aléatoire</b> s’il est imprévisible (bruit), <b>périodique</b> s’il reproduit un même <b>motif</b> à intervalles réguliers. Un signal <b>binaire</b> ne prend que deux niveaux.</p>`,frame:qualif},
 {title:'Le motif et la période',dur:13,html:`<p>La <b>période</b> T est la durée du plus petit motif qui se répète. Méthode graphique : mesurer la durée de plusieurs motifs et diviser par leur nombre, plus précis qu’une seule période.</p>`,frame:motif},
 {title:'Fréquence et pulsation',dur:11,html:`<p class="f">f = \\frac{1}{T}   ;   ω = 2π f = \\frac{2π}{T}</p><p>f en hertz (Hz), ω en radians par seconde (rad/s).</p>`,frame:D([{p:['T = 2,0 ms']},{p:['f = ',{f:['1','2,0×10⁻³']},' = 500 Hz']},{p:['ω = 2π × 500 = 3,1×10³ rad/s']}],{fs:22,x:40})},
 {...STL.sl(G1,'cours',1)[0],title:'Signal rectangulaire : le rapport cyclique'},
 {title:'Valeur crête à crête',dur:10,html:`<p class="f">U_{cc} = U_{max} − U_{min}</p><p>Elle se lit directement sur l’oscilloscope : nombre de divisions verticales × sensibilité.</p>`,frame:F(2)},
 {title:'La valeur moyenne',dur:14,html:`<p class="f">⟨u⟩ = \\frac{1}{T} × A_{totale}</p><p>A<sub>totale</sub> est l’aire algébrique sous la courbe sur une période (comptée négativement sous l’axe).</p><p>Motif <b>simple</b> (symétrique) : ⟨u⟩ se lit directement au milieu ; motif <b>complexe</b> : on découpe l’aire en rectangles et triangles.</p>`,frame:F(3)},
 {title:'L’amplitude',dur:10,html:`<p>Pour un signal périodique de motif simple, l’<b>amplitude</b> U<sub>m</sub> est l’écart maximal à la valeur moyenne :</p><p class="f">U_{m} = \\frac{U_{cc}}{2}</p>`,frame:p=>cosw(p,3,1,0,{lab:'U_{m} = U_{cc} ÷ 2 pour un signal de motif simple'})},
 {title:'Le signal sinusoïdal alternatif',dur:14,html:`<p class="f">u(t) = U_{m} × cos(ωt + φ) = U_{m} × cos(2πf t + φ)</p><p>U<sub>m</sub> : amplitude (V) ; ω : pulsation (rad/s) ; φ : <b>phase à l’origine</b> (rad), comprise entre −π et π.</p>`,frame:p=>cosw(p)},
 {title:'Ce que représente φ',dur:14,html:`<p>φ traduit le <b>décalage</b> de la courbe par rapport à un cosinus de phase nulle. Valeurs à repérer : φ = 0, la courbe part de U<sub>m</sub> ; φ = π, de −U<sub>m</sub> ; φ = −π/2, de 0 en montant ; φ = π/2, de 0 en descendant.</p>`,frame:p=>cosw(p,3,1,-Math.PI/2,{ref:1,lab:'φ = −π/2 : la courbe est en retard d’un quart de période sur le cosinus'})},
 {title:'Déterminer φ graphiquement',dur:15,html:`<p><b>Méthode :</b> mesurer le décalage τ entre le premier maximum et t = 0, puis :</p><p class="f">|φ| = 2π × \\frac{τ}{T}</p><p>Signe : φ < 0 si le maximum arrive <b>après</b> t = 0 (retard), φ > 0 s’il est arrivé avant.</p>`,frame:p=>cosw(p,3,1,-Math.PI/3,{ref:1,lab:'τ = T/6 ⇒ |φ| = 2π/6 = π/3 ; maximum en retard : φ = −π/3'})},
 {title:'Identifier à partir de l’expression',dur:12,html:`<p>Si l’énoncé donne u(t) = 6,0 × cos(1,26×10⁴ t + π/4), on identifie terme à terme avec U<sub>m</sub> cos(ωt + φ).</p>`,frame:D([{p:['U_{m} = 6,0 V']},{p:['ω = 1,26×10⁴ rad/s ⇒ f = ',{f:['ω','2π']},' = 2,0 kHz']},{p:['φ = π/4 rad']}],{fs:21,x:40})},
 {title:'Décomposer un signal périodique',dur:13,html:`<p>La somme de sinusoïdes de fréquences multiples d’une fréquence f₁ est un signal périodique de fréquence f₁. Inversement, tout signal périodique se décompose en une valeur moyenne et une somme de sinusoïdes : c’est l’objet du chapitre 4.</p>`,frame:p=>cosw(p,1,1,0,{lab:'u = ⟨u⟩ + A₁ cos(2πf₁t + φ₁) + A₂ cos(2π × 2f₁ t + φ₂) + …'})},
 {...STL.sl(G1,'cours',5)[0],title:'Régler l’oscilloscope'}];

const EXO={vars:()=>({nd:PICK([4,5,8]),td:PICK([.1,.2,.5,1]),U:PICK([3.3,5,12]),a:PICK([.2,.25,.4,.75]),Um:PICK([2,3,5]),off:PICK([1,2]),k:PICK([2,3,4,6])}),stages:[
 {title:'Lire la période',kind:'num',html:v=>`<p>À l’oscilloscope, une période occupe ${v.nd} divisions ; base de temps : ${fr(v.td,1)} ms par division.</p>`,q:'Fréquence (en Hz) ?',u:'Hz',a:v=>1/(v.nd*v.td*1e-3),tol:.01,hints:['T = divisions × base de temps ; f = 1 / T.'],frame:motif},
 {title:'Pulsation',kind:'num',html:v=>`<p>Même signal.</p>`,q:'ω (en rad/s) ?',u:'rad/s',a:v=>2*Math.PI/(v.nd*v.td*1e-3),tol:.01,hints:['ω = 2π / T.'],frame:p=>cosw(1)},
 {title:'Valeur moyenne',kind:'num',html:v=>`<p>Signal rectangulaire entre 0 et ${fr(v.U,1)} V, de rapport cyclique ${fr(v.a*100,0)} %.</p>`,q:'⟨u⟩ (en V) ?',u:'V',a:v=>v.a*v.U,tol:.01,hints:['Aire d’un motif = U × αT ; on divise par T.'],frame:F(3)},
 {title:'Crête à crête',kind:'num',html:v=>`<p>u(t) = ${v.off} + ${v.Um} × cos(ωt), en volts.</p>`,q:'U<sub>cc</sub> (en V) ?',u:'V',a:v=>2*v.Um,tol:.01,hints:['U_max = ⟨u⟩ + U_m ; U_min = ⟨u⟩ − U_m.'],frame:F(3)},
 {title:'Phase à l’origine',kind:'num',html:v=>`<p>Le premier maximum d’un cosinus arrive T/${v.k} <b>après</b> t = 0.</p>`,q:'φ (en rad) ?',u:'rad',a:v=>-2*Math.PI/v.k,tol:.01,hints:['|φ| = 2π τ / T ; maximum en retard : φ < 0.'],frame:p=>cosw(1,3,1,-Math.PI/3,{ref:1,lab:' '})},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Qualifier un signal et repérer son motif.</li><li>Mesurer T, f, ω, α, U<sub>cc</sub>, ⟨u⟩, U<sub>m</sub>.</li><li>Écrire u(t) = U<sub>m</sub> cos(ωt + φ) et déterminer φ.</li></ul></div>`,frame:p=>cosw(1)}]};

/* paillasse : écrire l’expression de u(t) à partir de l’oscilloscope */
const DEF2={title:'Écrire l’expression d’un signal sinusoïdal',kick:'Paillasse virtuelle : oscilloscope',
mission(){return{Um:PICK([1.5,2,2.5,3,3.5]),f:PICK([200,250,500,1000,2000]),ph:PICK(PH)}},
objs(){return[]},
init(){return{ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> le GBF délivre une tension sinusoïdale alternative. L’oscilloscope est déjà réglé et déclenché ; t = 0 est au bord gauche de l’écran.</p><ol><li>Lis U<sub>m</sub> et la période T.</li><li>Détermine la phase à l’origine φ (en rad, entre −π et π).</li><li>Écris u(t) = U<sub>m</sub> × cos(2πf t + φ).</li></ol>`,
draw(S,M){const td=1/M.f/4;let s=BK.osc(40,30,400,300,[{f:t=>M.Um*Math.cos(2*Math.PI*M.f*t+M.ph[0]),vd:1,c:'#ffd54a'}],td,1);s+=`<rect x="460" y="30" width="125" height="300" rx="12" style="fill:var(--soft)"/>`+T(522,64,'CH1',{s:15,b:1,c:'#b8920a'})+T(522,92,'1 V par div',{s:14,b:1})+T(522,120,eng(td,'s')+' par div',{s:14,b:1})+T(522,175,'t = 0',{s:13,c:MUT})+T(522,195,'bord gauche',{s:13,c:MUT});
  if(S.ans.ok)s+=T(240,395,'u(t) = '+fr(M.Um,1)+' × cos(2π × '+M.f+' t '+(M.ph[0]?(M.ph[0]>0?'+ ':'')+M.ph[1].replace('−','− '):'')+')',{s:16,b:1,c:AI});return s},
controls(){return[{label:'Lectures',items:[{inp:'U',ph:'U_m =',u:'V'},{inp:'f',ph:'f =',u:'Hz'}]},{label:'Phase à l’origine',items:PH.map((x,i)=>({t:'φ = '+x[1],a:'p'+i}))}]},
act(a,S,M,E){if(a[0]!=='p')return;const u=E.inp('U'),f=E.inp('f');const ou=E.cmp(u,M.Um,Math.abs(u-M.Um)<=.1),of=E.cmp(f,M.f,Math.abs(f-M.f)<=.04*M.f);S.ans.m=ou&&of;if(!ou)return E.err('U_m : écart entre le maximum et 0 V, en divisions × 1 V.','U');if(!of)return E.err('Une période occupe 4 divisions ; f = 1 / T.','f');
  const k=+a.slice(1);if(PH[k][0]!==M.ph[0])return E.err('Regarde la valeur de u à t = 0 et le sens de variation : '+(Math.abs(Math.cos(PH[k][0])-Math.cos(M.ph[0]))>.05?'la valeur initiale ne correspond pas.':'la valeur initiale convient, mais pas le sens de variation.'),'phi');S.ans.ok=true;return E.ok('Exact : φ = '+M.ph[1]+' rad.')},
hint(S,M){return 'À t = 0 : u(0) = U_m cos φ. Si u croît en partant de 0, φ = −π/2 ; si u décroît, φ = π/2.'},
bilan(S,M){return{items:[[!!S.ans.m,'U_m et f lus',''],[!!S.ans.ok,'Phase à l’origine identifiée','φ = '+M.ph[1]]],html:'<p class="small">Une même courbe peut s’écrire avec sin ou cos : en BTS, on utilise la forme U<sub>m</sub> cos(ωt + φ).</p>'}},
demo:[['f',(S,M,B)=>{B.input('U',fr(M.Um,1));B.input('f',M.f);B.act('p'+PH.indexOf(M.ph))}]]};

window.CHAP={num:3,level:'bts',drill:'bts-c03',chip:'3',theme:'ondes',themeName:'BTS Ciel',title:'Caractéristiques et représentations temporelles de signaux',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'phase',label:'La phase à l’origine',type:'slides',kick:'Animation',slides:PH.slice(0,6).map(([v,l])=>({title:'φ = '+l,dur:6,html:'<p>En pointillé, le cosinus de phase nulle.</p>',frame:p=>cosw(p,3,1,v,{ref:1,lab:'u(t) = 3 cos(ωt '+(v?(v>0?'+ ':'')+l.replace('−','− '):'')+')'})})),},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 STL.tab(G1,'paillasse',{label:'Manipuler : régler l’oscilloscope 🖐'}),
 {id:'expression',label:'Manipuler : écrire u(t) 🖐',type:'manip',def:DEF2}]};
}
