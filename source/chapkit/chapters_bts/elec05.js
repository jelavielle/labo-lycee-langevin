{
/* BTS Ciel · Électricité · Chapitre 5 · Énergie, puissance et autonomie */
//@include btskit.js
function profil(p,Ia=40,ta=2,Is=.01,Tp=60){const X=t=>90+t/(2*Tp)*440,Y=i=>300-i/50*220;let s=plot(90,80,440,220,[0,2*Tp],[0,50],[],'t (s)','i (mA)',{tx:[0,Tp/2,Tp,3*Tp/2,2*Tp],ty:[0,10,20,30,40,50]});
  let d='';const k=ease(seg(p,0,.6));for(let i=0;i<=400*k;i++){const t=i/400*2*Tp,u=t%Tp;d+=(i?'L':'M')+X(t).toFixed(1)+' '+Y(u<ta?Ia:Is).toFixed(1)}s+=`<path d="${d}" style="fill:none;stroke:${ACC};stroke-width:2.5"/>`;
  const Im=(Ia*ta+Is*(Tp-ta))/Tp;if(p>.65)s+=`<line x1="90" y1="${Y(Im)}" x2="530" y2="${Y(Im)}" style="stroke:${C2};stroke-width:2.5;stroke-dasharray:7 5"/>`+T(530,Y(Im)-8,'I_{moy} = '+fr(Im,2)+' mA',{s:15,b:1,a:'end',c:C2});
  if(p>.8)s+=T(300,40,'émission LoRa '+Ia+' mA pendant '+ta+' s, veille '+fr(Is*1000,0)+' µA',{s:15,b:1})+T(300,385,'I_{moy} = (I_{a} t_{a} + I_{v} t_{v}) ÷ T',{s:17,b:1,c:AI});return s}
function batt(p,Q=2600,I=10){let s=`<rect x="120" y="120" width="300" height="140" rx="18" style="fill:var(--card);stroke:${INK};stroke-width:3"/><rect x="420" y="165" width="22" height="50" rx="5" style="fill:${INK}"/>`;const lv=1-ease(seg(p,.2,.9));
  s+=`<rect x="132" y="132" width="${276*lv}" height="116" rx="10" style="fill:${lv>.25?'#4caf50':C3}"/>`+T(270,200,fr(Q*lv,0)+' mAh',{s:24,b:1,c:INK});
  s+=T(300,70,'capacité Q (en mAh) = charge électrique stockée',{s:16,b:1})+T(300,320,'autonomie Δt = Q ÷ I_{moy}',{s:20,b:1,c:AI})+T(300,360,Q+' mAh ÷ '+I+' mA = '+fr(Q/I,0)+' h ≈ '+fr(Q/I/24,1)+' jours',{s:16,b:1});
  if(p>.85)s+=T(300,395,'énergie : W = U × Q (3,7 V × 2,6 Ah ≈ 9,6 Wh)',{s:15,c:MUT});return s}
function conv(p){let s='';const B=[['énergie','électrique',ACC],['microcontrôleur','calcul',C2],['chaleur','pertes',C3]];
  s+=BK.box(40,160,140,70,'P_{absorbée}','U × I');if(p>.3)s+=arrow(180,195,260,195,INK)+BK.box(260,160,140,70,'carte','convertisseur');if(p>.5)s+=arrow(400,180,470,140,ACC)+BK.box(470,100,110,60,'P_{utile}','');if(p>.65)s+=arrow(400,210,470,260,C3)+BK.box(470,240,110,60,'pertes','chaleur',C3,'color-mix(in srgb,'+C3+' 12%,var(--card))');
  if(p>.8)s+=T(300,360,'η = P_{u} ÷ P_{a}   ;   P_{a} = P_{u} + P_{pertes}',{s:18,b:1,c:AI});return s}
function bilanE(p){const L=[['P = U × I','puissance (W)'],['W = P × Δt','énergie (J ou Wh)'],['1 Wh = 3 600 J','1 kWh = 3,6 MJ'],['Q = I × Δt','charge (C ou mAh)'],['1 mAh = 3,6 C','']];let s='';L.forEach(([a,b],i)=>{if(p<i*.15)return;s+=`<rect x="80" y="${50+i*66}" width="440" height="54" rx="12" style="fill:${i%2?'var(--soft)':'var(--acc-soft)'}"/>`+T(110,82+i*66,a,{s:20,b:1,a:'start'})+T(500,82+i*66,b,{s:15,c:MUT,a:'end'})});return s}
const SL=[
 {title:'Puissance et énergie',dur:11,html:`<p>Un appareil alimenté sous U et parcouru par I reçoit la puissance P = U × I. Pendant Δt, il reçoit l’énergie :</p><p class="f">W = P × Δt</p><p>Le joule (J) est l’unité SI ; on utilise souvent le wattheure (Wh).</p>`,frame:bilanE},
 {title:'Le rendement d’une conversion',dur:11,html:`<p>Toute conversion d’énergie produit des pertes, en général sous forme de chaleur.</p><p class="f">η = \\frac{P_{u}}{P_{a}} < 1</p><p>Les pertes chauffent les composants : il faut parfois un dissipateur thermique.</p>`,frame:conv},
 {title:'La capacité d’une batterie',dur:12,html:`<p>La <b>capacité</b> Q d’une batterie est la charge électrique qu’elle peut fournir, en ampères-heures (Ah) ou en mAh.</p><p class="f">Δt = \\frac{Q}{I}</p><p>L’énergie stockée vaut W = U<sub>nom</sub> × Q.</p>`,frame:p=>batt(p)},
 {title:'Un objet connecté dort la plupart du temps',dur:14,html:`<p>Un capteur connecté émet brièvement puis passe en <b>veille</b>. On calcule le courant <b>moyen</b> sur une période :</p><p class="f">I_{moy} = \\frac{I_{a} t_{a} + I_{v} t_{v}}{T}</p><p>C’est ce courant moyen qui fixe l’autonomie.</p>`,frame:p=>profil(p)},
 {title:'Allonger l’autonomie',dur:12,html:`<p>Trois leviers : émettre <b>moins souvent</b>, émettre <b>moins longtemps</b> (débit plus élevé, messages courts), réduire le courant de <b>veille</b>.</p><p>On prévoit une marge (autodécharge, température, vieillissement) : on vise souvent 70 à 80 % de la capacité nominale.</p>`,frame:p=>profil(p,40,1,.005,300)}];

const EXO={vars:()=>({U:PICK([3.3,5,12]),I:PICK([.12,.25,.5]),h:PICK([2,8,24]),Q:PICK([1200,2000,2600,3400]),Ia:PICK([30,45,120]),ta:PICK([1,2,3]),Tp:PICK([60,300,600])}),stages:[
 {title:'Puissance',kind:'num',html:v=>`<p>Une carte fonctionne sous ${fr(v.U,1)} V et consomme ${fr(v.I,2)} A.</p>`,q:'Puissance (en W) ?',u:'W',a:v=>v.U*v.I,tol:.01,hints:['P = U × I.'],frame:bilanE},
 {title:'Énergie',kind:'num',html:v=>`<p>Elle fonctionne ${v.h} h par jour.</p>`,q:'Énergie consommée par jour (en Wh) ?',u:'Wh',a:v=>v.U*v.I*v.h,tol:.01,hints:['W = P × Δt avec Δt en heures donne des Wh.'],frame:bilanE},
 {title:'Courant moyen',kind:'num',html:v=>`<p>Un capteur consomme ${v.Ia} mA pendant ${v.ta} s, puis 0,010 mA en veille ; il recommence toutes les ${v.Tp} s.</p>`,q:'Courant moyen (en mA) ?',u:'mA',a:v=>(v.Ia*v.ta+.01*(v.Tp-v.ta))/v.Tp,tol:.02,hints:['I_moy = (I_a t_a + I_v t_v) / T, avec t_v = T − t_a.'],frame:(p,c,v)=>profil(1,v.Ia,v.ta,.01,v.Tp)},
 {title:'Autonomie',kind:'num',html:v=>{const Im=(v.Ia*v.ta+.01*(v.Tp-v.ta))/v.Tp;return`<p>Courant moyen : ${fr(Im,3)} mA. Batterie : ${v.Q} mAh.</p>`},q:'Autonomie (en jours) ?',u:'jours',a:v=>v.Q/((v.Ia*v.ta+.01*(v.Tp-v.ta))/v.Tp)/24,tol:.02,hints:['Δt = Q / I_moy donne des heures ; divise par 24.'],frame:(p,c,v)=>batt(1,v.Q,10)},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer une puissance, une énergie, un rendement.</li><li>Calculer un courant moyen avec un mode veille.</li><li>Estimer l’autonomie d’un objet sur batterie.</li></ul></div><p>Dans <b>Manipuler</b>, dimensionne un capteur connecté.</p>`,frame:p=>profil(1)}]};

/* paillasse : autonomie d'un capteur LoRa */
const PER=[10,30,60,120,300,600,900,1800,3600],QS=[1000,2600,3400,6800,13000];
const DEF={title:'Dimensionner l’alimentation d’un capteur connecté',kick:'Paillasse virtuelle · énergie et autonomie',
mission(){return{days:PICK([180,365,730]),pmax:PICK([600,900]),Ia:PICK([40,45]),ta:PICK([1.2,1.5]),Iv:PICK([.005,.008])}},
objs(){return[]},
init(){return{k:2,q:1,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un capteur de température LoRa doit tenir <b>${M.days} jours</b> sur batterie. Il consomme ${M.Ia} mA pendant ${fr(M.ta,1)} s à chaque émission, et ${fr(M.Iv*1000,0)} µA en veille. Le client veut une mesure au moins toutes les <b>${M.pmax/60} min</b>.</p><ol><li>Choisis la période d’émission et la batterie (on n’utilise que 80 % de la capacité).</li><li>Calcule le courant moyen et saisis-le.</li><li>Valide la solution la <b>moins chère</b> : la plus petite batterie qui convient.</li></ol>`,
draw(S,M){const Tp=PER[S.k],Q=QS[S.q],Im=(M.Ia*M.ta+M.Iv*(Tp-M.ta))/Tp,d=.8*Q/Im/24;let s=`<g transform="translate(0,-20)">${profil(.999,M.Ia,M.ta,M.Iv,Tp)}</g>`;s+=`<rect x="20" y="330" width="560" height="80" rx="12" style="fill:var(--soft)"/>`+T(40,360,'période : '+(Tp<60?Tp+' s':Tp/60+' min'),{s:15,b:1,a:'start'})+T(40,390,'batterie : '+Q+' mAh',{s:15,b:1,a:'start'});
  if(S.ans.i)s+=T(560,360,'autonomie : '+fr(d,0)+' jours',{s:17,b:1,a:'end',c:d>=M.days?AI:C3})+T(560,390,'objectif : '+M.days+' jours',{s:14,a:'end',c:MUT});return s},
controls(){return[{label:'Période d’émission',items:[{t:'◀ plus souvent',a:'k-'},{t:'moins souvent ▶',a:'k+'}]},{label:'Batterie',items:[{t:'◀ plus petite',a:'q-'},{t:'plus grande ▶',a:'q+'}]},{label:'Calcul',items:[{inp:'im',ph:'I_moy =',u:'mA'},{t:'Vérifier',a:'i'},{t:'Valider la solution',a:'ok'}]}]},
act(a,S,M,E){if(a==='k-'||a==='k+'){S.k=Math.max(0,Math.min(PER.length-1,S.k+(a==='k+'?1:-1)));S.ans.i=false;return true}if(a==='q-'||a==='q+'){S.q=Math.max(0,Math.min(QS.length-1,S.q+(a==='q+'?1:-1)));return true}
  const Tp=PER[S.k],Im=(M.Ia*M.ta+M.Iv*(Tp-M.ta))/Tp;
  if(a==='i'){const x=E.inp('im');S.ans.i=E.cmp(x,Im,Math.abs(x-Im)<=.03*Im);return S.ans.i?E.ok('I_moy = '+fr(Im,3)+' mA.'):E.err('I_moy = (I_a × t_a + I_v × (T − t_a)) / T, en mA.','im')}
  if(a==='ok'){if(!S.ans.i)return E.err('Calcule d’abord le courant moyen pour cette période.','i');if(Tp>M.pmax)return E.err('Le client veut une mesure au moins toutes les '+M.pmax/60+' min.','per');const d=.8*QS[S.q]/Im/24;if(d<M.days)return E.err('Autonomie insuffisante : '+fr(d,0)+' jours.','auto');
   const best=QS.find(Q=>.8*Q/((M.Ia*M.ta+M.Iv*(M.pmax-M.ta))/M.pmax)/24>=M.days);S.ans.ok=QS[S.q]===best;return S.ans.ok?E.ok('Solution optimale : '+best+' mAh, '+fr(d,0)+' jours.'):E.err('Ça fonctionne, mais une batterie plus petite suffirait en émettant aussi rarement que le client l’accepte.','cher')}},
hint(S,M){return 'Émettre le moins souvent possible (toutes les '+M.pmax/60+' min) réduit le courant moyen : une petite batterie peut alors suffire.'},
bilan(S,M){return{items:[[!!S.ans.i,'Courant moyen calculé',''],[!!S.ans.ok,'Solution la moins chère','']],html:'<p class="small">Pour un objet connecté, la consommation en émission domine : la fréquence des messages est le premier levier d’autonomie.</p>'}},
demo:[['f',(S,M,B)=>{while(PER[B.S.k]<M.pmax)B.act('k+');while(PER[B.S.k]>M.pmax)B.act('k-');const Tp=PER[B.S.k],Im=(M.Ia*M.ta+M.Iv*(Tp-M.ta))/Tp;B.input('im',fr(Im,4));B.act('i');const best=QS.find(Q=>.8*Q/Im/24>=M.days);while(QS[B.S.q]<best)B.act('q+');while(QS[B.S.q]>best)B.act('q-');B.act('ok')}]]};

window.CHAP={num:5,level:'bts',fam:'elec',drill:'bts-elec05',chip:'5',theme:'energie',themeName:'BTS Ciel · Électricité',title:'Énergie, puissance et autonomie',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'veille',label:'Le rôle de la veille',type:'slides',kick:'Animation',slides:[{title:'Une mesure par minute',dur:8,html:'<p>Le courant moyen reste dominé par les émissions.</p>',frame:p=>profil(p,40,2,.01,60)},{title:'Une mesure toutes les 5 minutes',dur:8,html:'<p>Le courant moyen est presque divisé par 5 : l’autonomie est multipliée d’autant.</p>',frame:p=>profil(p,40,2,.01,300)}]},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
