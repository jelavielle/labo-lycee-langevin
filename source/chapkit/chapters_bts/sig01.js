{
/* BTS Ciel · Ondes et signaux · Chapitre 1 · Caractéristiques temporelles des signaux */
//@include btskit.js
function types(p){let s='';const L=[['continu',t=>3],['sinusoïdal',SIG.sin(3,1)],['carré (MLI, horloge)',SIG.sq(3,1,.5,-3)],['triangulaire',SIG.tri(3,1)]];L.forEach(([n,f],i)=>{if(p<i*.2)return;const x=40+(i%2)*285,y=40+Math.floor(i/2)*185;s+=plot(x,y+20,240,120,[0,2],[-4,4],[{pts:Array.from({length:201},(_,k)=>[k/100,f(k/100)]),c:ACC}],'','',{ty:[0]})+T(x+120,y+8,n,{s:15,b:1})});return s}
function mesures(p,f=SIG.sq(5,1,.3,0),o={}){const X=t=>90+t/2.5*440,Y=u=>300-(u+1)/7*230;let s=plot(90,70,440,230,[0,2.5],[-1,6],[{pts:Array.from({length:501},(_,k)=>[k/200,f(k/200)]),c:ACC}],'t (ms)','u (V)',{tx:[0,.5,1,1.5,2,2.5],ty:[0,1,2,3,4,5]});
  if(p>.25)s+=`<path d="M${X(0)} ${Y(5.6)}H${X(1)}" style="stroke:${C1};stroke-width:3"/>`+T(X(.5),Y(5.6)-8,'T = 1 ms',{s:15,b:1,c:C1});if(p>.45)s+=`<path d="M${X(1)} ${Y(-.6)}H${X(1.3)}" style="stroke:${C2};stroke-width:3"/>`+T(X(1.15),Y(-.6)+20,'t_{H}',{s:15,b:1,c:C2});
  if(p>.6)s+=`<line x1="90" y1="${Y(1.5)}" x2="530" y2="${Y(1.5)}" style="stroke:${C3};stroke-width:2.5;stroke-dasharray:7 5"/>`+T(530,Y(1.5)-8,'⟨u⟩ = α U_{max} = 1,5 V',{s:15,b:1,a:'end',c:C3});
  if(p>.8&&!o.nt)s+=T(300,30,'f = 1 ÷ T = 1 kHz ; α = t_{H} ÷ T = 30 %',{s:18,b:1,c:AI});return s}
function aire(p){const f=SIG.sin(3,1,0,1);const X=t=>90+t/2*440,Y=u=>300-(u+3)/7*230;let s=plot(90,70,440,230,[0,2],[-3,4],[{pts:Array.from({length:401},(_,k)=>[k/200,f(k/200)]),c:ACC}],'t (ms)','u (V)',{tx:[0,1,2],ty:[-2,0,1,2,4]});
  if(p>.3){let d=`M${X(0)} ${Y(0)}`;for(let k=0;k<=100;k++){const t=k/100;d+=`L${X(t)} ${Y(f(t))}`}d+=`L${X(1)} ${Y(0)}z`;s+=`<path d="${d}" style="fill:${C2};opacity:.22"/>`}
  if(p>.55)s+=`<line x1="90" y1="${Y(1)}" x2="530" y2="${Y(1)}" style="stroke:${C3};stroke-width:2.5;stroke-dasharray:7 5"/>`+T(530,Y(1)-8,'⟨u⟩ = 1 V',{s:15,b:1,a:'end',c:C3});
  if(p>.75)s+=T(300,30,'⟨u⟩ = aire sous la courbe sur une période ÷ T',{s:17,b:1,c:AI})+T(300,385,'u = 1 + 3 sin(ωt) : composante continue 1 V + composante alternative',{s:15,b:1});return s}
function eff(p){const a=.3,U=5;let s=mesures(1,SIG.sq(U,1,a,0),{nt:1});
  if(p>.4)s+=T(300,330,'U_{eff}² = moyenne de u² ⇒ U_{eff} = U_{max} √α = 5 × √0,3 = 2,74 V',{s:16,b:1,c:AI});if(p>.75)s+=T(300,365,'sinusoïde : U_{eff} = U_{max} ÷ √2  ;  continu : U_{eff} = U',{s:15,b:1})+T(300,395,'P = U_{eff}² ÷ R : c’est la grandeur « énergétique »',{s:14,c:MUT});return s}
function trig(p){const f=SIG.sin(2,500);const lv=1;const ph=p<.5?(p*7)%1:0;let s=BK.osc(70,40,460,300,[{f:t=>f(t+ph*.002),vd:1,c:'#ffd54a'}],2e-4,1,{lab:false});
  if(p>=.5)s+=`<line x1="70" y1="${190-lv*37.5}" x2="530" y2="${190-lv*37.5}" style="stroke:#f66;stroke-width:1.5;stroke-dasharray:6 4"/>`+T(540,195-lv*37.5,'niveau',{s:13,b:1,a:'start',c:C3});
  s+=T(300,385,p<.5?'sans déclenchement : la courbe défile, illisible':'déclenchement sur front montant à 1 V : image stable',{s:16,b:1,c:p<.5?C3:AI});return s}
const SL=[
 {title:'Des signaux électriques',dur:10,html:`<p>Un <b>signal</b> est une grandeur (souvent une tension) qui porte une information : mesure d’un capteur, son, horloge, trame numérique.</p><p>Un signal <b>périodique</b> se reproduit identique à lui-même au bout d’une période T.</p>`,frame:types},
 {title:'Période, fréquence, rapport cyclique',dur:13,html:`<p class="f">f = \\frac{1}{T}</p><p>Pour un signal rectangulaire, le <b>rapport cyclique</b> est la fraction de la période passée à l’état haut :</p><p class="f">α = \\frac{t_{H}}{T}</p>`,frame:p=>mesures(p)},
 {title:'Amplitude et valeur crête à crête',dur:9,html:`<p>U<sub>max</sub> est la valeur maximale, U<sub>min</sub> la valeur minimale. La valeur <b>crête à crête</b> U<sub>cc</sub> = U<sub>max</sub> − U<sub>min</sub>.</p><p>Pour un signal alternatif symétrique, l’amplitude vaut U<sub>cc</sub> ÷ 2.</p>`,frame:p=>mesures(p,SIG.sin(2,1,0,2.5))},
 {title:'La valeur moyenne',dur:12,html:`<p>La valeur moyenne est l’aire algébrique sous la courbe sur une période, divisée par T :</p><p class="f">⟨u⟩ = \\frac{1}{T} ∫_{0}^{T} u(t) dt</p><p>C’est la <b>composante continue</b>. Un signal <b>alternatif</b> a une valeur moyenne nulle.</p>`,frame:aire},
 {title:'La valeur efficace',dur:12,html:`<p>La valeur efficace est la racine de la moyenne du carré :</p><p class="f">U_{eff} = √⟨u²⟩</p><p>Signal rectangulaire entre 0 et U<sub>max</sub> : U<sub>eff</sub> = U<sub>max</sub> √α. Sinusoïde : U<sub>max</sub> ÷ √2.</p>`,frame:eff},
 {title:'Régler un oscilloscope',dur:14,html:`<p>Trois réglages essentiels :</p><ul><li>la <b>sensibilité verticale</b> (V/div) : le signal occupe une bonne partie de l’écran ;</li><li>la <b>base de temps</b> (s/div) : on voit 1 à 3 périodes ;</li><li>le <b>déclenchement</b> (trigger) : niveau et front qui stabilisent l’image.</li></ul><p>Le couplage AC supprime la composante continue.</p>`,frame:trig}];

const EXO={vars:()=>({nd:PICK([4,5,8]),td:PICK([.1,.2,.5,1]),U:PICK([3.3,5,12]),a:PICK([.2,.25,.4,.75]),Um:PICK([2,3,5]),off:PICK([0,1,2])}),stages:[
 {title:'Lire la période',kind:'num',html:v=>`<p>À l’oscilloscope, une période occupe ${v.nd} divisions ; base de temps : ${fr(v.td,1)} ms/div.</p>`,q:'Fréquence (en Hz) ?',u:'Hz',a:v=>1/(v.nd*v.td*1e-3),tol:.01,hints:['T = nombre de divisions × base de temps.','f = 1 / T, T en secondes.'],frame:p=>trig(1)},
 {title:'Rapport cyclique et valeur moyenne',kind:'num',html:v=>`<p>Signal rectangulaire 0 V – ${fr(v.U,1)} V, rapport cyclique ${fr(v.a*100,0)} %.</p>`,q:'Valeur moyenne (en V) ?',u:'V',a:v=>v.a*v.U,tol:.01,hints:['⟨u⟩ = α × U_max.'],frame:(p,c,v)=>mesures(1)},
 {title:'Valeur efficace d’un rectangle',kind:'num',html:v=>`<p>Même signal : 0 V – ${fr(v.U,1)} V, α = ${fr(v.a*100,0)} %.</p>`,q:'Valeur efficace (en V) ?',u:'V',a:v=>v.U*Math.sqrt(v.a),tol:.01,hints:['U_eff = U_max × √α.'],frame:eff},
 {title:'Composante continue',kind:'num',html:v=>`<p>u(t) = ${v.off} + ${v.Um} sin(ωt), en volts.</p>`,q:'Valeur crête à crête (en V) ?',u:'V',a:v=>2*v.Um,tol:.01,hints:['U_max = offset + amplitude ; U_min = offset − amplitude.'],frame:aire},
 {title:'Couplage AC',kind:'choice',html:v=>`<p>On observe u(t) = ${v.off} + ${v.Um} sin(ωt) en couplage AC.</p>`,q:'Qu’affiche l’oscilloscope ?',opts:['Une sinusoïde centrée sur 0 V.','Une tension continue.','Rien.','La même courbe qu’en couplage DC.'],a:0,why:[,'La partie alternative est conservée.','Le signal reste visible.','La composante continue est supprimée.'],hints:['Le couplage AC supprime la valeur moyenne.'],frame:aire},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Mesurer T, f, α, U<sub>cc</sub> à l’oscilloscope.</li><li>Calculer valeur moyenne et valeur efficace.</li><li>Choisir les réglages de l’oscilloscope.</li></ul></div><p>Dans <b>Manipuler</b>, règle un oscilloscope sur un signal inconnu.</p>`,frame:p=>mesures(1)}]};

/* paillasse : oscilloscope sur un signal inconnu */
const VD=[.05,.1,.2,.5,1,2,5],TD=[1e-6,2e-6,5e-6,1e-5,2e-5,5e-5,1e-4,2e-4,5e-4,1e-3,2e-3,5e-3];
const DEF={title:'Caractériser un signal à l’oscilloscope',kick:'Paillasse virtuelle · oscilloscope numérique',
mission(){const kind=PICK(['pwm','sin']);return{kind,f:PICK([400,800,1250,2000,5000,12500,25000]),U:PICK([3.3,5,12]),a:PICK([.2,.3,.4,.6,.75]),A:PICK([.4,.8,1.5,3]),off:PICK([0,.5,1])}},
objs(){return[]},
init(){return{vd:5,td:1e-3,trig:false,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> identifier le signal ${M.kind==='pwm'?'de commande MLI d’une carte':'délivré par le GBF du poste'}.</p><ol><li>Règle la sensibilité verticale et la base de temps pour voir <b>1 à 3 périodes</b> sur au moins la moitié de la hauteur, puis active le déclenchement.</li><li>Mesure la fréquence ${M.kind==='pwm'?'et le rapport cyclique':'et la valeur crête à crête'}.</li></ol>`,
draw(S,M){const f=M.kind==='pwm'?SIG.sq(M.U,M.f,M.a,0):SIG.sin(M.A,M.f,0,M.off),ph=S.trig?0:Math.random();const off=M.kind==='pwm'?-M.U/S.vd/2:-M.off/S.vd;let s=BK.osc(40,30,400,300,[{f:t=>f(t+ph/M.f*3),vd:S.vd,c:'#ffd54a',off}],S.td,1);
  const np=10*S.td*M.f,h=(M.kind==='pwm'?M.U:2*M.A)/S.vd;s+=`<rect x="460" y="30" width="125" height="300" rx="12" style="fill:var(--soft)"/>`+T(522,64,'CH1',{s:15,b:1,c:'#b8920a'})+T(522,92,eng(S.vd,'V')+' par div',{s:14,b:1})+T(522,120,eng(S.td,'s')+' par div',{s:14,b:1})+T(522,160,'trigger',{s:13,c:MUT})+T(522,182,S.trig?'front ↑ : stable':'désactivé',{s:14,b:1,c:S.trig?AI:C3});
  s+=T(522,230,fr(np,1)+' période(s)',{s:13,c:MUT})+T(522,252,'à l’écran',{s:13,c:MUT})+T(522,284,fr(h,1)+' div de haut',{s:13,c:MUT});return s},
controls(){return[{label:'Vertical',items:[{t:'V/div −',a:'v-'},{t:'V/div +',a:'v+'}]},{label:'Horizontal',items:[{t:'s/div −',a:'t-'},{t:'s/div +',a:'t+'},{t:'Trigger',a:'trg'}]},{label:'Mesures',items:[{inp:'f',ph:'f =',u:'Hz'},{inp:'x',ph:'α ou U_cc =',u:'% ou V'},{t:'Vérifier',a:'chk'}]}]},
act(a,S,M,E){if(a==='v-'||a==='v+'){const i=VD.indexOf(S.vd);S.vd=VD[Math.max(0,Math.min(VD.length-1,i+(a==='v+'?1:-1)))];return true}
  if(a==='t-'||a==='t+'){const i=TD.indexOf(S.td);S.td=TD[Math.max(0,Math.min(TD.length-1,i+(a==='t+'?1:-1)))];return true}
  if(a==='trg'){S.trig=!S.trig;return E.say(S.trig?'Déclenchement sur front montant activé.':'Déclenchement désactivé.')}
  if(a==='chk'){const np=10*S.td*M.f,h=(M.kind==='pwm'?M.U:2*M.A)/S.vd;if(!S.trig)return E.err('L’image défile : active le déclenchement.','trg');if(np<1||np>3.5)return E.err('Règle la base de temps pour voir 1 à 3 périodes (actuellement '+fr(np,1)+').','td');if(h<4||h>8)return E.err('Règle la sensibilité verticale : le signal doit occuper entre 4 et 8 divisions.','vd');
   S.ans.reg=true;const f=E.inp('f'),x=E.inp('x');const of=E.cmp(f,M.f,Math.abs(f-M.f)<=.05*M.f);const x0=M.kind==='pwm'?M.a*100:2*M.A;const ox=E.cmp(x,x0,Math.abs(x-x0)<=.06*x0+.5*(M.kind==='pwm'));S.ans.m=of&&ox;
   if(!of)return E.err('f = 1 / T ; T = nombre de divisions d’une période × base de temps.','f');if(!ox)return E.err(M.kind==='pwm'?'α = t_H / T, en %.':'U_cc = U_max − U_min = nombre de divisions × sensibilité.','x');return E.ok('Signal identifié : '+eng(M.f,'Hz',3)+(M.kind==='pwm'?', α = '+fr(M.a*100,0)+' %.':', U_cc = '+fr(2*M.A,1)+' V.'))}},
hint(S,M){return 'Vise environ 2 périodes : base de temps ≈ 2 / (10 f). Puis ajuste les V/div.'},
bilan(S,M){return{items:[[!!S.ans.reg,'Oscilloscope bien réglé','1 à 3 périodes, 4 à 8 divisions, déclenché'],[!!S.ans.m,'Mesures correctes','']],html:'<p class="small">Un oscilloscope numérique propose aussi des mesures automatiques ; il faut savoir les contrôler à la main.</p>'}},
demo:[['f',(S,M,B)=>{const td=TD.find(t=>10*t*M.f>=1&&10*t*M.f<=3.5);while(B.S.td<td)B.act('t+');while(B.S.td>td)B.act('t-');const H=M.kind==='pwm'?M.U:2*M.A;const vd=VD.find(v=>H/v>=4&&H/v<=8);while(B.S.vd<vd)B.act('v+');while(B.S.vd>vd)B.act('v-');B.act('trg');B.input('f',M.f);B.input('x',fr(M.kind==='pwm'?M.a*100:2*M.A,2));B.act('chk')}]]};

window.CHAP={num:1,level:'bts',fam:'sig',drill:'bts-sig01',chip:'1',theme:'ondes',themeName:'BTS Ciel · Ondes et signaux',title:'Caractéristiques temporelles des signaux',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'trigger',label:'Le déclenchement',type:'slides',kick:'Animation',slides:[{title:'Stabiliser l’image',dur:12,html:'<p>Sans déclenchement, chaque balayage commence à un instant quelconque : l’image défile. Le trigger fait démarrer chaque balayage au même point du signal.</p>',frame:trig}]},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
