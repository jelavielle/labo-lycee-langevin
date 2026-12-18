{
/* BTS Ciel · Électricité · Chapitre 3 · Condensateur et bobine en régime transitoire */
//@include btskit.js
function rc(p,sw=1){let s=BK.wire([[100,170],[100,90],[190,90]])+BK.gen(100,200,'E')+BK.wire([[100,230],[100,320],[440,320],[440,260]]);
  s+=`<circle cx="190" cy="90" r="4" style="fill:${INK}"/><line x1="190" y1="90" x2="${sw?232:224}" y2="${sw?90:62}" style="stroke:${INK};stroke-width:2.5"/><circle cx="236" cy="90" r="4" style="fill:${INK}"/>`+T(212,60,'K',{s:15,b:1});
  s+=BK.wire([[236,90],[270,90]])+BK.R(300,90,'R')+BK.wire([[330,90],[440,90],[440,200]])+BK.C(440,230,'C',true);
  if(p>.3)s+=BK.U(480,260,480,200,'u_{C}',C2,1);if(p>.45)s+=BK.I(385,90,'r','i');return s}
function charge(p,tau=1,o={}){const pts=[];for(let i=0;i<=100;i++){const t=i/100*5*tau;pts.push([t,5*(1-Math.exp(-t/tau))])}const k=Math.max(2,Math.round(101*ease(seg(p,0,.65))));const X=t=>90+t/(5*tau)*440,Y=u=>320-u/6*260;
  let s=plot(90,60,440,260,[0,5*tau],[0,6],[{pts:pts.slice(0,k),c:ACC}],'t',o.yl||'u_{C} (V)',{tx:[0,1,2,3,4,5].map(x=>x*tau),ty:[0,1,2,3,4,5,6]});
  if(p>.7){s+=`<line x1="90" y1="${Y(5)}" x2="530" y2="${Y(5)}" style="stroke:${C1};stroke-width:2;stroke-dasharray:6 5"/><line x1="90" y1="${Y(5)}" x2="${X(tau)}" y2="${Y(0)}" style="stroke:${MUT};stroke-width:1.5;stroke-dasharray:4 4"/>`;
   s+=`<path d="M90 ${Y(3.16)}H${X(tau)}V${Y(0)}" style="fill:none;stroke:${C2};stroke-width:2;stroke-dasharray:5 4"/>`+T(X(tau)+6,Y(3.16)-8,'63 % de E à t = τ',{s:14,b:1,a:'start',c:C2})}
  if(p>.85)s+=T(300,385,o.end||'à t = 5τ, le condensateur est chargé à plus de 99 %',{s:16,b:1,c:AI});return s}
function decharge(p){const pts=[];for(let i=0;i<=100;i++){const t=i/20;pts.push([t,5*Math.exp(-t)])}const k=Math.max(2,Math.round(101*ease(seg(p,0,.65))));let s=plot(90,60,440,260,[0,5],[0,6],[{pts:pts.slice(0,k),c:ACC}],'t (en τ)','u_{C} (V)',{tx:[0,1,2,3,4,5],ty:[0,1,2,3,4,5,6]});
  if(p>.7)s+=T(300,385,'décharge : u_{C} = E e^{−t/τ} ; à t = τ, il reste 37 % de E',{s:16,b:1,c:AI});return s}
function bob(p){let s=BK.wire([[100,170],[100,90],[250,90]])+BK.gen(100,200,'12 V')+BK.L(280,90,'bobine du relais')+BK.wire([[310,90],[420,90],[420,130]])+`<rect x="400" y="130" width="40" height="70" rx="6" style="fill:var(--soft);stroke:${INK};stroke-width:2"/>`+T(420,170,'T',{s:15,b:1})+BK.wire([[420,200],[420,320],[100,320],[100,230]]);
  if(p>.35){s+=T(300,40,'à l’ouverture, di ÷ dt est énorme : u = L di ÷ dt → surtension !',{s:15,b:1,c:C3});for(let i=0;i<6;i++)s+=`<path d="M${420+Math.cos(i)*20} ${165+Math.sin(i)*20}l${Math.cos(i)*16} ${Math.sin(i)*16}" style="stroke:${C3};stroke-width:3"/>`}
  if(p>.65){s+=BK.wire([[250,90],[250,140]])+BK.wire([[310,90],[310,140]])+`<path d="M250 140H268M292 140H310M268 128V152M268 140L292 128V152z" style="fill:var(--card);stroke:${C2};stroke-width:2.5"/>`+T(280,180,'diode de roue libre',{s:14,b:1,c:C2})}
  if(p>.85)s+=T(300,385,'la diode offre un chemin au courant et protège le transistor',{s:16,b:1,c:AI});return s}
function rebond(p,tau=0){const pts=[],pf=[];const bounce=t=>t<1?0:t<1.3?(Math.sin(t*90)>0?3.3:0):3.3;for(let i=0;i<=400;i++){const t=i/400*6;pts.push([t,bounce(t)])}let u=0;for(let i=0;i<=400;i++){const t=i/400*6;if(i){const dt=6/400;u+=(bounce(t)-u)*(tau?dt/tau:1)}pf.push([t,u])}
  const k=Math.max(2,Math.round(401*ease(seg(p,0,.7))));return plot(90,60,440,260,[0,6],[0,4],[{pts:pts.slice(0,k),c:MUT,w:1.5},...(tau?[{pts:pf.slice(0,k),c:ACC}]:[])],'t (ms)','u (V)',{tx:[0,1,2,3,4,5,6],ty:[0,1,2,3,3.3,4].filter(x=>x!==3.3)})+(p>.8?T(300,385,tau?'après le filtre RC : une seule transition franche':'le contact rebondit : le microcontrôleur compte plusieurs appuis',{s:16,b:1,c:tau?AI:C3}):'')}
const SL=[
 {title:'Le condensateur',dur:12,html:`<p>Un condensateur stocke des charges sur deux armatures séparées par un isolant : q = C × u<sub>C</sub>, C en farads (F).</p><p>Comme i = dq ÷ dt :</p><p class="f">i = C \\frac{du_{C}}{dt}</p><p>La tension aux bornes d’un condensateur <b>ne peut pas varier brutalement</b>.</p>`,frame:p=>rc(p)},
 {title:'La charge d’un condensateur',dur:14,html:`<p>Loi des mailles : E = R i + u<sub>C</sub>, d’où l’équation différentielle :</p><p class="f">RC \\frac{du_{C}}{dt} + u_{C} = E</p><p>Sa solution avec u<sub>C</sub>(0) = 0 est u<sub>C</sub> = E(1 − e<sup>−t/τ</sup>), avec la <b>constante de temps</b> τ = RC.</p>`,frame:p=>charge(p)},
 {title:'Mesurer τ',dur:11,html:`<p>Deux méthodes graphiques :</p><ul><li>à t = τ, u<sub>C</sub> = 0,63 E ;</li><li>la tangente à l’origine coupe l’asymptote u = E à t = τ.</li></ul><p>Le régime permanent est atteint au bout d’environ <b>5τ</b>.</p>`,frame:p=>charge(p)},
 {title:'La décharge',dur:10,html:`<p>Le condensateur chargé se décharge dans R : RC du<sub>C</sub> ÷ dt + u<sub>C</sub> = 0, donc :</p><p class="f">u_{C} = E e^{−t/τ}</p>`,frame:decharge},
 {title:'L’énergie stockée',dur:10,html:`<p>Un condensateur stocke l’énergie :</p><p class="f">W = \\frac{1}{2} C u_{C}²</p><p>Un supercondensateur de 10 F chargé sous 2,7 V stocke 36 J : de quoi maintenir une horloge temps réel pendant une coupure.</p>`,frame:p=>charge(p,1,{end:'énergie stockée : ½ C E² ; elle est restituée à la décharge'})},
 {title:'La bobine',dur:12,html:`<p>Une bobine d’inductance L (en henrys, H) s’oppose aux variations du courant :</p><p class="f">u_{L} = L \\frac{di}{dt}</p><p>Le courant dans une bobine <b>ne peut pas varier brutalement</b>. Dans un circuit RL, il s’établit avec τ = L ÷ R.</p>`,frame:p=>charge(p,1,{yl:'i (normalisé)',end:'circuit RL : i = (E ÷ R)(1 − e^{−t/τ}) avec τ = L ÷ R'})},
 {title:'Couper le courant d’une bobine',dur:13,html:`<p>Un transistor qui coupe brutalement le courant d’un relais impose un di ÷ dt énorme : la surtension détruit le transistor.</p><p>On place une <b>diode de roue libre</b> en parallèle sur la bobine.</p>`,frame:bob},
 {title:'Application : l’anti-rebond',dur:14,html:`<p>Un bouton-poussoir rebondit pendant environ 1 ms : le microcontrôleur voit plusieurs appuis.</p><p>Un filtre RC de constante de temps τ de quelques ms lisse la tension. Une entrée à trigger de Schmitt donne ensuite une seule transition.</p>`,frame:p=>rebond(p,p>.5?.8:0)}];

const EXO={vars:()=>({R:PICK([1,2.2,4.7,10]),C:PICK([10,22,47,100]),E:PICK([3.3,5,12]),Cs:PICK([1,4.7,10]),Us:PICK([2.7,5])}),stages:[
 {title:'Constante de temps',kind:'num',html:v=>`<p>R = ${fr(v.R,1)} kΩ ; C = ${v.C} µF.</p>`,q:'τ (en ms) ?',u:'ms',a:v=>v.R*v.C,tol:.01,hints:['τ = R × C, avec R en Ω et C en F, donne des secondes.','kΩ × µF = ms.'],frame:p=>charge(1)},
 {title:'Lecture à t = τ',kind:'num',html:v=>`<p>Charge sous E = ${fr(v.E,1)} V.</p>`,q:'Valeur de u<sub>C</sub> à t = τ (en V) ?',u:'V',a:v=>v.E*(1-Math.exp(-1)),tol:.02,hints:['u_C(τ) = E(1 − e⁻¹) ≈ 0,63 E.'],frame:p=>charge(1)},
 {title:'Durée de la charge',kind:'num',html:v=>`<p>R = ${fr(v.R,1)} kΩ ; C = ${v.C} µF.</p>`,q:'Au bout de combien de temps le condensateur est-il pratiquement chargé (en ms) ?',u:'ms',a:v=>5*v.R*v.C,tol:.02,hints:['On considère la charge terminée à 5τ.'],frame:p=>charge(1)},
 {title:'Énergie stockée',kind:'num',html:v=>`<p>Un supercondensateur de ${fr(v.Cs,1)} F est chargé sous ${fr(v.Us,1)} V.</p>`,q:'Énergie stockée (en J) ?',u:'J',a:v=>.5*v.Cs*v.Us**2,tol:.01,hints:['W = ½ C u².'],frame:decharge},
 {title:'Protéger le transistor',kind:'choice',html:`<p>Un transistor commande la bobine d’un relais.</p>`,q:'Pourquoi place-t-on une diode en parallèle sur la bobine ?',opts:['Pour limiter la surtension quand le transistor coupe le courant.','Pour augmenter le courant dans la bobine.','Pour redresser la tension d’alimentation.','Pour allumer un voyant.'],a:0,why:[,'Elle ne conduit pas en fonctionnement normal.','L’alimentation est déjà continue.','Ce n’est pas une LED.'],hints:['u = L di / dt : que vaut di / dt si le courant est coupé net ?'],frame:p=>bob(1)},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer et mesurer une constante de temps.</li><li>Calculer l’énergie d’un condensateur.</li><li>Expliquer la diode de roue libre.</li></ul></div><p>Dans <b>Manipuler</b>, règle un anti-rebond.</p>`,frame:p=>rebond(1,.8)}]};

/* paillasse : oscilloscope, mesure de τ et anti-rebond */
const RV=[1,2.2,4.7,10,22,47,100],CV=[.1,.22,.47,1,2.2,4.7,10];
const DEF={title:'Régler un filtre anti-rebond',kick:'Paillasse virtuelle · oscilloscope et circuit RC',
mission(){return{tmin:PICK([2,3,5]),f:PICK([20,25])}},
objs(){return[]},
init(){return{r:3,c:3,td:2e-3,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> le bouton d’un boîtier est relié à une entrée 3,3 V par un filtre RC. Le cahier des charges impose une constante de temps comprise entre <b>${M.tmin} ms et ${2*M.tmin} ms</b>.</p><p>Le GBF délivre un signal carré 0 V – 3,3 V de ${M.f} Hz pour simuler des appuis.</p><ol><li>Choisis R et C, puis règle la base de temps pour bien voir la charge.</li><li>Mesure τ sur l’écran (méthode des 63 %) et saisis-le.</li><li>Valide quand τ respecte le cahier des charges.</li></ol>`,
draw(S,M){const R=RV[S.r]*1e3,C=CV[S.c]*1e-6,tau=R*C,Tp=1/M.f;const sq=t=>((t%Tp)<Tp/2)?3.3:0;const uc=t=>{const tt=t%Tp,h=Tp/2;const a=Math.exp(-h/tau),u0=3.3*(1-a)/(1-a*a)*a;return tt<h?3.3-(3.3-u0)*Math.exp(-tt/tau):(3.3-(3.3-u0)*a)*Math.exp(-(tt-h)/tau)};
  let s=BK.osc(40,30,400,300,[{f:sq,vd:1,c:'#ffd54a',off:-2},{f:uc,vd:1,c:'#5ad1ff',off:-2}],S.td,1);
  s+=`<rect x="460" y="30" width="125" height="300" rx="12" style="fill:var(--soft)"/>`+T(522,62,'R = '+eng(R,'Ω',2),{s:15,b:1})+T(522,92,'C = '+eng(C,'F',2),{s:15,b:1})+T(522,140,'CH1 : GBF',{s:13,b:1,c:'#b8920a'})+T(522,162,'CH2 : u_{C}',{s:13,b:1,c:'#1f8fb8'});
  s+=T(522,215,'cible',{s:13,c:MUT})+T(522,238,M.tmin+' à '+2*M.tmin+' ms',{s:15,b:1,c:AI});return s},
controls(){return[{label:'Composants',items:[{t:'R −',a:'r-'},{t:'R +',a:'r+'},{t:'C −',a:'c-'},{t:'C +',a:'c+'}]},{label:'Base de temps',items:[{t:'s/div −',a:'t-'},{t:'s/div +',a:'t+'}]},{label:'Mesure',items:[{inp:'tau',ph:'τ mesuré =',u:'ms'},{t:'Vérifier',a:'m'},{t:'Valider le filtre',a:'ok'}]}]},
act(a,S,M,E){const TD=[2e-4,5e-4,1e-3,2e-3,5e-3,1e-2];if(a==='r-'||a==='r+'){S.r=Math.max(0,Math.min(RV.length-1,S.r+(a==='r+'?1:-1)));S.ans.m=false;return true}if(a==='c-'||a==='c+'){S.c=Math.max(0,Math.min(CV.length-1,S.c+(a==='c+'?1:-1)));S.ans.m=false;return true}
  if(a==='t-'||a==='t+'){const i=TD.indexOf(S.td);S.td=TD[Math.max(0,Math.min(TD.length-1,i+(a==='t+'?1:-1)))];return E.say('Base de temps : '+eng(S.td,'s')+' par division.')}
  if(a==='m'){const tau=RV[S.r]*CV[S.c],t=E.inp('tau');S.ans.m=E.cmp(t,tau,Math.abs(t-tau)<=.12*tau);if(!S.ans.m)return E.err('Lis la date où u_C atteint 63 % de 3,3 V, soit 2,1 V, après un front montant.','tau');if(1/M.f/2<4*tau)return E.ok('Mesure correcte : τ = '+fr(tau,2)+' ms. Attention : u_C n’a pas le temps d’atteindre 3,3 V à cette fréquence.');return E.ok('Mesure correcte : τ = '+fr(tau,2)+' ms (R × C = '+fr(tau,2)+' ms).')}
  if(a==='ok'){if(!S.ans.m)return E.err('Mesure d’abord τ sur l’écran.','m');const tau=RV[S.r]*CV[S.c];if(tau<M.tmin||tau>2*M.tmin)return E.err('τ = '+fr(tau,2)+' ms ne respecte pas le cahier des charges.','cdc');S.ans.ok=true;return E.ok('Filtre validé : τ = '+fr(tau,2)+' ms.')}},
hint(S,M){return 'τ = R × C : kΩ × µF donne des ms. Il faut τ entre '+M.tmin+' et '+2*M.tmin+' ms.'},
bilan(S,M){return{items:[[!!S.ans.m,'τ mesuré à l’oscilloscope','méthode des 63 %'],[!!S.ans.ok,'Filtre conforme','']],html:'<p class="small">Un τ trop grand ralentit la réponse au bouton ; trop petit, il laisse passer les rebonds.</p>'}},
demo:[['f',(S,M,B)=>{let best=null;RV.forEach((r,i)=>CV.forEach((c,j)=>{const t=r*c;if(!best&&t>=M.tmin&&t<=2*M.tmin)best=[i,j]}));while(B.S.r<best[0])B.act('r+');while(B.S.r>best[0])B.act('r-');while(B.S.c<best[1])B.act('c+');while(B.S.c>best[1])B.act('c-');B.input('tau',fr(RV[best[0]]*CV[best[1]],3));B.act('m');B.act('ok')}]]};

window.CHAP={num:3,level:'bts',fam:'elec',drill:'bts-elec03',chip:'3',theme:'energie',themeName:'BTS Ciel · Électricité',title:'Condensateur et bobine en régime transitoire',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'rebonds',label:'Les rebonds d’un bouton',type:'slides',kick:'Animation',slides:[{title:'Sans filtre',dur:8,html:'<p>Chaque rebond du contact produit un front : le programme croit à plusieurs appuis.</p>',frame:p=>rebond(p,0)},{title:'Avec un filtre RC',dur:8,html:'<p>Le condensateur ne peut pas changer de tension brutalement : les rebonds sont lissés.</p>',frame:p=>rebond(p,.8)}]},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
