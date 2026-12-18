{
/* BTS Ciel · Électricité · Chapitre 4 · Régime sinusoïdal et impédances */
//@include btskit.js
function sinus(p){const pts=[];for(let i=0;i<=200;i++){const t=i/200*2;pts.push([t,3*Math.sin(2*Math.PI*t)])}const k=Math.max(2,Math.round(201*ease(seg(p,0,.6))));let s=plot(90,60,440,250,[0,2],[-4,4],[{pts:pts.slice(0,k),c:ACC}],'t (ms)','u (V)',{tx:[0,.5,1,1.5,2],ty:[-4,-2,0,2,4]});
  const X=t=>90+t/2*440,Y=u=>310-(u+4)/8*250;if(p>.55){s+=`<path d="M${X(.25)} ${Y(0)}V${Y(3)}" style="stroke:${C2};stroke-width:2.5"/>`+T(X(.25)+8,Y(1.5),'U_{max}',{s:15,b:1,a:'start',c:C2})+`<path d="M${X(1)} ${Y(-3.6)}H${X(2)}" style="stroke:${C1};stroke-width:2.5"/>`+T(X(1.5),Y(-3.6)-8,'T',{s:16,b:1,c:C1})}
  if(p>.75)s+=T(300,370,'u(t) = U_{max} sin(ωt + φ)   ;   ω = 2πf = 2π ÷ T',{s:17,b:1,c:AI});if(p>.9)s+=T(300,400,'U_{eff} = U_{max} ÷ √2 (sinusoïde uniquement)',{s:15,b:1});return s}
function dephas(p,phi=Math.PI/3){const pts=[],q=[];for(let i=0;i<=200;i++){const t=i/200*2;pts.push([t,3*Math.sin(2*Math.PI*t)]);q.push([t,2*Math.sin(2*Math.PI*t-phi)])}const k=Math.max(2,Math.round(201*ease(seg(p,0,.5))));let s=plot(90,60,440,250,[0,2],[-4,4],[{pts:pts.slice(0,k),c:ACC},{pts:q.slice(0,k),c:C2}],'t (ms)','u (V)',{tx:[0,.5,1,1.5,2],ty:[-4,-2,0,2,4]});
  const X=t=>90+t/2*440,Y=u=>310-(u+4)/8*250,dt=phi/(2*Math.PI);if(p>.6)s+=`<path d="M${X(1)} ${Y(0)}H${X(1+dt)}" style="stroke:${C3};stroke-width:4"/>`+T(X(1+dt/2),Y(0)+22,'Δt',{s:16,b:1,c:C3});
  if(p>.75)s+=T(300,370,'|φ| = 2π × Δt ÷ T  (en rad)  ou  360° × Δt ÷ T',{s:17,b:1,c:AI});if(p>.9)s+=T(300,400,'la courbe bleue est en retard sur l’orange',{s:15,b:1});return s}
function fresnel(p,phi=Math.PI/3){const cx=200,cy=230,a=2*Math.PI*p*.5;let s=`<line x1="60" y1="${cy}" x2="360" y2="${cy}" style="stroke:var(--line);stroke-width:1.5"/><line x1="${cx}" y1="60" x2="${cx}" y2="400" style="stroke:var(--line);stroke-width:1.5"/>`;
  s+=arrow(cx,cy,cx+140*Math.cos(-a),cy+140*Math.sin(-a),ACC)+arrow(cx,cy,cx+95*Math.cos(-a+phi),cy+95*Math.sin(-a+phi),C2);
  s+=`<line x1="${cx+140*Math.cos(-a)}" y1="${cy+140*Math.sin(-a)}" x2="400" y2="${cy+140*Math.sin(-a)}" style="stroke:${ACC};stroke-dasharray:4 4"/>`;
  s+=T(470,100,'chaque sinusoïde est un',{s:15,b:1})+T(470,122,'vecteur tournant à ω',{s:15,b:1})+T(470,170,'longueur = amplitude',{s:14,c:MUT})+T(470,192,'angle entre eux = φ',{s:14,c:MUT})+T(470,260,'projection = u(t)',{s:14,b:1,c:AI});return s}
function zc(p){const pts=[],pl=[];for(let i=1;i<=100;i++){const f=10**(1+i/100*4);pts.push([Math.log10(f),Math.min(6,Math.log10(1/(2*Math.PI*f*1e-7)))]);pl.push([Math.log10(f),Math.log10(2*Math.PI*f*.01)])}const k=Math.max(2,Math.round(100*ease(seg(p,0,.6))));
  let s=plot(90,60,440,250,[1,5],[-1,5],[{pts:pts.slice(0,k),c:ACC},{pts:pl.slice(0,k),c:C2},{pts:[[1,3],[5,3]],c:MUT,dash:1}],'log f','log |Z|',{tx:[1,2,3,4,5],ty:[-1,0,1,2,3,4,5]});
  if(p>.5)s+=T(140,105,'Z_{C} = 1 ÷ (Cω)',{s:15,b:1,c:AI,a:'start'})+T(520,135,'Z_{L} = Lω',{s:15,b:1,c:C2,a:'end'})+T(520,170,'Z_{R} = R',{s:15,b:1,c:MUT,a:'end'});
  if(p>.8)s+=T(300,385,'C : coupe-circuit en continu, fil en haute fréquence ; L : l’inverse',{s:15,b:1});return s}
function rcz(p,R=1000,Zc=1732){const a=Math.atan2(Zc,R),L=220/Math.hypot(R,Zc);let s='';const x0=100,y0=330;s+=arrow(x0,y0,x0+R*L,y0,ACC)+T(x0+R*L/2,y0+26,'R',{s:16,b:1,c:ACC});
  if(p>.3)s+=arrow(x0+R*L,y0,x0+R*L,y0-Zc*L,C2)+T(x0+R*L+12,y0-Zc*L/2,'1 ÷ (Cω)',{s:15,b:1,c:C2,a:'start'});if(p>.55)s+=arrow(x0,y0,x0+R*L,y0-Zc*L,C3)+T(x0+R*L/2-30,y0-Zc*L/2-10,'|Z|',{s:17,b:1,c:C3,a:'end'});
  if(p>.7)s+=T(430,140,'|Z| = √(R² + 1 ÷ (Cω)²)',{s:17,b:1,c:AI})+T(430,180,'tan φ = −1 ÷ (RCω)',{s:16,b:1});if(p>.85)s+=T(430,240,'R = 1,0 kΩ ; Z_{C} = 1,7 kΩ',{s:14,c:MUT})+T(430,262,'|Z| = 2,0 kΩ ; φ = −60°',{s:14,b:1});return s}
const SL=[
 {title:'Une tension sinusoïdale',dur:12,html:`<p>Le réseau électrique, un GBF ou une porteuse radio délivrent des signaux sinusoïdaux :</p><p class="f">u(t) = U_{max} sin(ωt + φ)</p><p>ω est la <b>pulsation</b> (rad/s), f la fréquence (Hz), T la période (s), φ la phase à l’origine.</p>`,frame:sinus},
 {title:'La valeur efficace',dur:10,html:`<p>La <b>valeur efficace</b> est la tension continue qui produirait le même effet Joule dans une résistance. Pour une sinusoïde :</p><p class="f">U_{eff} = \\frac{U_{max}}{√2}</p><p>Le secteur 230 V est une valeur efficace : U<sub>max</sub> ≈ 325 V.</p>`,frame:sinus},
 {title:'Le déphasage',dur:12,html:`<p>Deux sinusoïdes de même fréquence sont décalées dans le temps de Δt. Leur <b>déphasage</b> vaut :</p><p class="f">|φ| = 2π \\frac{Δt}{T}</p><p>À l’oscilloscope, on mesure Δt entre deux passages par zéro dans le même sens.</p>`,frame:p=>dephas(p)},
 {title:'La représentation de Fresnel',dur:11,html:`<p>On représente chaque grandeur sinusoïdale par un <b>vecteur tournant</b> : sa longueur est l’amplitude, son angle la phase.</p><p>Additionner deux tensions sinusoïdales revient à additionner leurs vecteurs.</p>`,frame:p=>fresnel(p)},
 {title:'La notation complexe',dur:12,html:`<p>On associe à u(t) le nombre complexe <b>U = U e<sup>jφ</sup></b> (j² = −1). Dériver par rapport au temps revient à multiplier par jω.</p><p>La loi d’Ohm devient U = Z I, où Z est l’<b>impédance complexe</b>.</p>`,frame:p=>fresnel(p)},
 {title:'Impédances de R, L et C',dur:13,html:`<p class="f">Z_{R} = R   ;   Z_{L} = jLω   ;   Z_{C} = \\frac{1}{jCω}</p><p>Le module |Z| (en Ω) dépend de la fréquence pour L et C : le condensateur laisse passer les hautes fréquences, la bobine les basses.</p>`,frame:zc},
 {title:'Un circuit RC série',dur:13,html:`<p>Les impédances en série s’ajoutent comme des nombres complexes :</p><p class="f">Z = R + \\frac{1}{jCω}</p><p>Son module et son argument se lisent sur le triangle des impédances. Le courant est <b>en avance</b> sur la tension.</p>`,frame:rcz}];

const EXO={vars:()=>({Um:PICK([5,10,12,325]),f:PICK([50,100,1000,2000]),dt:PICK([.1,.125,.2,.25]),R:PICK([1,2.2,4.7]),C:PICK([47,100,220])}),stages:[
 {title:'Valeur efficace',kind:'num',html:v=>`<p>Une tension sinusoïdale a une amplitude U<sub>max</sub> = ${v.Um} V.</p>`,q:'Valeur efficace (en V) ?',u:'V',a:v=>v.Um/Math.SQRT2,tol:.01,hints:['U_eff = U_max / √2.'],frame:sinus},
 {title:'Pulsation',kind:'num',html:v=>`<p>Sa fréquence est f = ${v.f} Hz.</p>`,q:'Pulsation ω (en rad/s) ?',u:'rad/s',a:v=>2*Math.PI*v.f,tol:.01,hints:['ω = 2π f.'],frame:sinus},
 {title:'Déphasage',kind:'num',html:v=>`<p>À l’oscilloscope, deux sinusoïdes de période T = 4,0 ms sont décalées de Δt = ${fr(v.dt*4,1)} ms.</p>`,q:'Déphasage (en degrés) ?',u:'°',a:v=>360*v.dt,tol:.01,hints:['|φ| = 360° × Δt / T.'],frame:p=>dephas(1)},
 {title:'Impédance d’un condensateur',kind:'num',html:v=>`<p>C = ${v.C} nF ; f = ${v.f} Hz.</p>`,q:'Module de l’impédance Z<sub>C</sub> (en kΩ) ?',u:'kΩ',a:v=>1/(2*Math.PI*v.f*v.C*1e-9)/1000,tol:.02,hints:['Z_C = 1 / (C ω) = 1 / (2π f C), C en farads.'],frame:zc},
 {title:'Circuit RC série',kind:'num',html:v=>{const Zc=1/(2*Math.PI*v.f*v.C*1e-9)/1000;return`<p>R = ${fr(v.R,1)} kΩ en série avec ce condensateur (Z<sub>C</sub> = ${fr(Zc,2)} kΩ).</p>`},q:'Module de l’impédance totale (en kΩ) ?',u:'kΩ',a:v=>{const Zc=1/(2*Math.PI*v.f*v.C*1e-9)/1000;return Math.hypot(v.R,Zc)},tol:.02,hints:['|Z| = √(R² + Z_C²).'],frame:p=>rcz(1)},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Caractériser une sinusoïde : amplitude, valeur efficace, pulsation.</li><li>Mesurer un déphasage.</li><li>Calculer une impédance et l’impédance d’un circuit série.</li></ul></div><p>Dans <b>Manipuler</b>, identifie un condensateur inconnu.</p>`,frame:p=>rcz(1)}]};

/* paillasse : déphasage d'un RC série → valeur de C */
const DEF={title:'Identifier un condensateur par son déphasage',kick:'Paillasse virtuelle · oscilloscope deux voies',
mission(){return{C:PICK([22,33,47,68,100,150]),R:1000}},
objs(){return[]},
init(){return{f:1000,td:2e-4,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> le marquage d’un condensateur est effacé. Il est placé en série avec R = 1,0 kΩ, alimenté par un GBF sinusoïdal.</p><p>CH1 : tension du GBF (u). CH2 : tension aux bornes de R, image du courant i.</p><ol><li>Règle la fréquence et la base de temps pour voir deux périodes environ.</li><li>Mesure Δt et T, puis calcule φ en degrés.</li><li>Déduis C de tan φ = 1 ÷ (RCω).</li></ol>`,
draw(S,M){const w=2*Math.PI*S.f,C=M.C*1e-9,Zc=1/(C*w),Z=Math.hypot(M.R,Zc),phi=Math.atan(Zc/M.R),I=4/Z;
  let s=BK.osc(40,30,400,300,[{f:t=>4*Math.sin(w*t),vd:1,c:'#ffd54a'},{f:t=>M.R*I*Math.sin(w*t+phi),vd:1,c:'#5ad1ff'}],S.td,1);
  s+=`<rect x="460" y="30" width="125" height="300" rx="12" style="fill:var(--soft)"/>`+T(522,62,'GBF',{s:14,b:1})+T(522,90,eng(S.f,'Hz',3),{s:17,b:1,c:AI})+T(522,140,'R = 1,0 kΩ',{s:14,b:1})+T(522,165,'C = ?',{s:14,b:1})+T(522,215,'CH1 : u',{s:13,b:1,c:'#b8920a'})+T(522,238,'CH2 : u_{R}',{s:13,b:1,c:'#1f8fb8'});return s},
controls(){return[{label:'GBF',items:[{t:'f ÷ 2',a:'f-'},{t:'f × 2',a:'f+'}]},{label:'Base de temps',items:[{t:'s/div −',a:'t-'},{t:'s/div +',a:'t+'}]},{label:'Mesures',items:[{inp:'phi',ph:'φ =',u:'°'},{t:'Vérifier φ',a:'p'},{inp:'C',ph:'C =',u:'nF'},{t:'Vérifier C',a:'c'}]}]},
act(a,S,M,E){const TD=[1e-5,2e-5,5e-5,1e-4,2e-4,5e-4,1e-3,2e-3,5e-3];if(a==='f-'||a==='f+'){S.f=Math.max(125,Math.min(64000,S.f*(a==='f+'?2:.5)));S.ans={};return E.say('Fréquence : '+eng(S.f,'Hz',3)+'.')}
  if(a==='t-'||a==='t+'){const i=TD.indexOf(S.td);S.td=TD[Math.max(0,Math.min(TD.length-1,i+(a==='t+'?1:-1)))];return E.say('Base de temps : '+eng(S.td,'s')+' par division.')}
  const phi0=Math.atan(1/(M.C*1e-9*2*Math.PI*S.f*M.R))*180/Math.PI;
  if(a==='p'){if(phi0<12||phi0>78)return E.err('Avec ce réglage, le déphasage est trop proche de 0° ou de 90° pour être mesuré précisément : change la fréquence.','f');const x=E.inp('phi');S.ans.p=E.cmp(x,phi0,Math.abs(x-phi0)<=4);return S.ans.p?E.ok('φ ≈ '+fr(phi0,0)+'° : le courant est en avance sur la tension.'):E.err('Mesure Δt entre deux passages par zéro croissants, puis φ = 360° × Δt / T.','phi')}
  if(a==='c'){if(!S.ans.p)return E.err('Mesure d’abord φ.','p');const x=E.inp('C');S.ans.c=E.cmp(x,M.C,Math.abs(x-M.C)<=.1*M.C);return S.ans.c?E.ok('C ≈ '+M.C+' nF : bien identifié !'):E.err('C = 1 / (R ω tan φ), avec ω = 2π f.','C')}},
hint(S,M){return 'Choisis une fréquence pour laquelle φ est entre 20° et 70° : R et 1/(Cω) sont alors du même ordre.'},
bilan(S,M){return{items:[[!!S.ans.p,'Déphasage mesuré',''],[!!S.ans.c,'Capacité identifiée','C = '+M.C+' nF']],html:'<p class="small">u<sub>R</sub> est l’image du courant : c’est la méthode habituelle pour visualiser i à l’oscilloscope.</p>'}},
demo:[['f',(S,M,B)=>{const ok=f=>{const p=Math.atan(1/(M.C*1e-9*2*Math.PI*f*M.R))*180/Math.PI;return p>20&&p<70};let g=0;while(!ok(B.S.f)&&g++<10)B.act(Math.atan(1/(M.C*1e-9*2*Math.PI*B.S.f*M.R))>Math.PI/4?'f+':'f-');const phi=Math.atan(1/(M.C*1e-9*2*Math.PI*B.S.f*M.R));B.input('phi',fr(phi*180/Math.PI,1));B.act('p');B.input('C',fr(1/(M.R*2*Math.PI*B.S.f*Math.tan(phi))*1e9,1));B.act('c')}]]};

window.CHAP={num:4,level:'bts',fam:'elec',drill:'bts-elec04',chip:'4',theme:'energie',themeName:'BTS Ciel · Électricité',title:'Régime sinusoïdal et impédances',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'fresnel',label:'Vecteurs tournants',type:'slides',kick:'Animation',slides:[{title:'Deux vecteurs qui tournent ensemble',dur:10,html:'<p>Les deux vecteurs tournent à la même vitesse ω : l’angle entre eux, le déphasage, reste constant.</p>',frame:p=>fresnel(p)},{title:'Le déphasage à l’écran',dur:9,html:'<p>Sur l’oscilloscope, l’angle entre les vecteurs devient un décalage temporel Δt.</p>',frame:p=>dephas(p,Math.PI/2)}]},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
