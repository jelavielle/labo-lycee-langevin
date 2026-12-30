{
/* Première STL · SPCL · Chapitre 11 · Chaîne de mesure en tout ou rien : régulation */
const {t:T,ease,seg,arrow}=G;const plot=(...a)=>G.plot(...a).svg;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',');
function sim(c,lo,hi,P){const C=30000,Gk=10,ta=18,td=20;let th=ta,u=0;const buf=[];let com=0,mx=-1e9,mn=1e9;const pts=[],us=[];
  for(let t=0;t<=7200;t++){buf.push(th);const meas=buf.length>td?buf[buf.length-1-td]:buf[0];const u0=u;if(meas<lo)u=1;else if(meas>hi)u=0;if(t>=3600&&u!==u0)com++;th+=(P*u-Gk*(th-ta))/C;if(t>=3600){mx=Math.max(mx,th);mn=Math.min(mn,th)}if(t%20===0){pts.push([t/60,th]);us.push([t/60,u])}}
  return{com,mx,mn,pts,us}}
function boucle(p){let s='';const B=[['consigne',60,200],['comparateur',190,200],['actionneur','',0],['système',450,200]];
  s+=`<rect x="20" y="170" width="90" height="60" rx="10" style="fill:var(--soft)"/>`+T(65,205,'consigne',{s:14,b:1});s+=arrow(110,200,150,200,'var(--ink)');s+=`<circle cx="175" cy="200" r="24" style="fill:var(--acc-soft);stroke:var(--acc)"/>`+T(175,206,'−',{s:20,b:1})+T(175,250,'comparateur',{s:12,b:1});
  if(p>.2){s+=arrow(200,200,250,200,'var(--ink)')+`<rect x="250" y="170" width="110" height="60" rx="10" style="fill:var(--acc-soft)"/>`+T(305,198,'actionneur',{s:14,b:1})+T(305,218,'(chauffage)',{s:12,c:'var(--mut)'})}
  if(p>.4){s+=arrow(360,200,410,200,'var(--ink)')+`<rect x="410" y="170" width="110" height="60" rx="10" style="fill:var(--acc-soft)"/>`+T(465,198,'système',{s:14,b:1})+T(465,218,'(aquarium)',{s:12,c:'var(--mut)'})+arrow(520,200,575,200,'var(--ink)')+T(570,185,'θ',{s:16,b:1})}
  if(p>.6){s+=`<path d="M550 200 L550 320 L175 320 L175 228" style="fill:none;stroke:var(--energie);stroke-width:3"/>`+`<rect x="310" y="295" width="110" height="50" rx="10" style="fill:var(--card);stroke:var(--energie)"/>`+T(365,326,'capteur',{s:14,b:1,c:'var(--energie)'})}
  if(p>.8)s+=T(300,90,'boucle fermée : la mesure est comparée en permanence à la consigne',{s:15,b:1,c:'var(--acc-ink)'});return s}
function tor(p,h=0,P=200){const r=sim(26,26-h,26+h,P);const k=ease(seg(p,0,.8));const n=Math.max(2,Math.round(r.pts.length*k));let s=plot(80,40,440,220,[0,120],[17,28],[{pts:r.pts.slice(0,n),c:'var(--acc)'},{pts:[[0,26],[120,26]],c:'var(--mut)',w:1.5,dash:true,label:'consigne'}],'t (min)','θ (°C)',{tx:[0,30,60,90,120],ty:[18,20,22,24,26,28]});
  let d='';r.us.slice(0,n).forEach((q,i)=>{d+=(i?'L':'M')+(80+q[0]/120*440).toFixed(1)+' '+(380-q[1]*50)});s+=`<path d="${d}" style="fill:none;stroke:var(--mouvement);stroke-width:2"/>`+T(70,370,'chauffe',{s:12,b:1,a:'end',c:'var(--mouvement)'});
  if(h>0&&p>.8)s+=T(300,410,'seuils '+fr(26-h,1)+' °C et '+fr(26+h,1)+' °C : '+r.com+' commutations par heure',{s:14,b:1,c:'var(--acc-ink)'});else if(p>.8)s+=T(300,410,'un seul seuil : '+r.com+' commutations par heure',{s:14,b:1,c:'var(--acc-ink)'});return s}
function hyst(p){let s='';const X=v=>130+(v-24)/4*340,Y=u=>300-u*170;s+=`<line x1="110" x2="500" y1="300" y2="300" style="stroke:var(--ink)"/><line x1="130" x2="130" y1="100" y2="310" style="stroke:var(--ink)"/>`+T(500,325,'θ mesurée (°C)',{s:13,a:'end',b:1})+T(120,95,'chauffe',{s:13,b:1,a:'end'})+T(120,135,'1',{s:13,a:'end'})+T(120,305,'0',{s:13,a:'end'});
  const k=ease(seg(p,0,.7));s+=`<path d="M${X(24)} ${Y(1)} L${X(24)+(X(26.5)-X(24))*Math.min(1,k*2)} ${Y(1)}" style="fill:none;stroke:var(--acc);stroke-width:4"/>`;if(k>.5)s+=`<path d="M${X(26.5)} ${Y(1)} L${X(26.5)} ${Y(0)} L${X(28)} ${Y(0)}" style="fill:none;stroke:var(--acc);stroke-width:4"/>`+arrow(X(26.5),Y(.6),X(26.5),Y(.4),'var(--acc)');
  if(k>.8)s+=`<path d="M${X(28)} ${Y(0)} L${X(25.5)} ${Y(0)} L${X(25.5)} ${Y(1)}" style="fill:none;stroke:var(--energie);stroke-width:4;stroke-dasharray:8 5"/>`+arrow(X(25.5),Y(.4),X(25.5),Y(.6),'var(--energie)');
  s+=T(X(25.5),330,'25,5',{s:13,b:1})+T(X(26.5),330,'26,5',{s:13,b:1});if(p>.85)s+=T(300,380,'seuil haut : arrêt ; seuil bas : mise en marche',{s:15,b:1,c:'var(--acc-ink)'});return s}
function code(p){const L=['θ = lire_capteur()','if θ < SEUIL_BAS :','    relais.on()      # chauffe','elif θ > SEUIL_HAUT :','    relais.off()     # arrêt','# sinon : on ne change rien'];let s=`<rect x="70" y="60" width="460" height="260" rx="12" style="fill:#1e2430"/>`;
  L.forEach((l,i)=>{if(p<i*.12)return;s+=`<text x="95" y="${105+i*36}" style="font:16px monospace;fill:${l.startsWith('#')||l.includes('#')?'#9fe39b':'#e8eef8'};white-space:pre">${l.replace(/ /g,'\u00a0')}</text>`});
  if(p>.8)s+=T(300,370,'modifier un seuil = modifier une constante du programme',{s:15,b:1,c:'var(--acc-ink)'});return s}
const SL=[
 {title:'Une boucle de régulation',dur:11,html:`<p>Une <b>régulation</b> maintient une grandeur (température, niveau…) proche d’une <b>consigne</b>. Le capteur mesure la grandeur, le comparateur la compare à la consigne et commande l’actionneur.</p>`,frame:boucle},
 {title:'La commande tout ou rien',dur:12,html:`<p>En <b>tout ou rien</b> (TOR), l’actionneur est soit en marche, soit à l’arrêt. Avec un seul seuil, le chauffage commute très souvent : l’usure du relais est rapide.</p><p>À cause de l’inertie du système et du retard du capteur, la température dépasse la consigne.</p>`,frame:p=>tor(p,0)},
 {title:'L’hystérésis',dur:12,html:`<p>On utilise deux seuils : le chauffage démarre sous le <b>seuil bas</b> et s’arrête au-dessus du <b>seuil haut</b>. C’est un cycle d’<b>hystérésis</b>.</p><p>Plus l’écart entre les seuils est grand, moins il y a de commutations, mais plus la température oscille.</p>`,frame:hyst},
 {title:'Avec deux seuils',dur:11,html:`<p>Comparer avec la diapositive précédente : les commutations sont beaucoup moins nombreuses.</p>`,frame:p=>tor(p,.5)},
 {title:'Le microcontrôleur',dur:10,html:`<p>Un microcontrôleur lit le capteur, compare la mesure aux seuils et commande un <b>relais</b>. Changer la consigne ou les seuils revient à modifier une ligne du programme.</p>`,frame:code}];

const EXO={vars:()=>({c:PICK([20,25,30,37]),h:PICK([.5,1,1.5]),k:Math.floor(Math.random()*3)}),stages:[
 {title:'Les seuils',kind:'num',html:v=>`<p>Un incubateur a une consigne de ${v.c} °C avec une hystérésis de ± ${fr(v.h,1)} °C.</p>`,q:'Valeur du seuil haut (en °C) ?',u:'°C',a:v=>v.c+v.h,tol:.002,hints:['Seuil haut = consigne + demi-largeur.'],frame:hyst},
 {title:'L’état du chauffage',kind:'choice',html:v=>`<p>Seuils : ${fr(v.c-v.h,1)} °C et ${fr(v.c+v.h,1)} °C. Le chauffage est en marche et la température vaut ${fr(v.c,1)} °C, en hausse.</p>`,q:'Que fait le chauffage ?',opts:['il reste en marche','il s’arrête','on ne peut pas savoir'],a:0,hints:['Il ne s’arrête qu’au-dessus du seuil haut.'],frame:hyst},
 {title:'Réduire les commutations',kind:'choice',html:'<p>Le relais commute trop souvent.</p>',q:'Que faut-il faire ?',opts:['écarter les deux seuils','rapprocher les deux seuils','augmenter la consigne'],a:0,hints:['Compare les deux diapositives de simulation.'],frame:p=>tor(p,.5)},
 {title:'Le rôle de chaque bloc',kind:'choice',html:v=>`<p>Dans un aquarium régulé, ${['la thermistance','la résistance chauffante','le microcontrôleur'][v.k]}…</p>`,q:'est…',opts:['le capteur','l’actionneur','le comparateur (traitement)'],a:v=>v.k,hints:['Le capteur mesure, l’actionneur agit, le microcontrôleur compare et décide.'],frame:boucle},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Décrire une boucle de régulation.</li><li>Expliquer le fonctionnement d’une commande tout ou rien avec hystérésis.</li><li>Prévoir l’effet des seuils et de la puissance.</li></ul></div><p>Dans <b>Manipuler</b>, règle le thermostat d’un aquarium.</p>`,frame:boucle}]};

/* paillasse : régler un thermostat */
const PW=[100,200,400];
const DEF={title:'Régler le thermostat d’un aquarium',kick:'Paillasse virtuelle : régulation',
mission(){return{c:PICK([26,28])}},
init(){return{P:200,r:null,lo:null,hi:null,ans:null}},
missionHTML:M=>`<p><b>Mission :</b> l’eau de l’aquarium (18 °C au départ) doit rester à <b>${M.c} ± 1 °C</b> pendant la deuxième heure, avec <b>au plus 12 commutations par heure</b> pour ménager le relais. Choisis les seuils bas et haut et la puissance de la résistance chauffante, puis lance une simulation de 2 h.</p>`,
objs(){return[]},
draw(S,M,E){if(!S.r)return plot(80,40,440,240,[0,120],[17,30],[{pts:[[0,M.c],[120,M.c]],c:'var(--mut)',w:1.5,dash:true,label:'consigne'}],'t (min)','θ (°C)',{tx:[0,30,60,90,120],ty:[18,20,22,24,26,28,30]})+T(300,350,'entre les seuils et la puissance, puis lance la simulation',{s:14,c:'var(--mut)'});
  const k=E.ap('run')||1;const n=Math.max(2,Math.round(S.r.pts.length*k));let s=`<rect x="${80+60/120*440}" y="40" width="220" height="240" style="fill:var(--acc-soft);opacity:.5"/>`;s+=plot(80,40,440,240,[0,120],[17,30],[{pts:[[0,M.c+1],[120,M.c+1]],c:'var(--matiere)',w:1,dash:true},{pts:[[0,M.c-1],[120,M.c-1]],c:'var(--matiere)',w:1,dash:true},{pts:S.r.pts.slice(0,n),c:'var(--acc)'}],'t (min)','θ (°C)',{tx:[0,30,60,90,120],ty:[18,20,22,24,26,28,30]});
  let d='';S.r.us.slice(0,n).forEach((q,i)=>{d+=(i?'L':'M')+(80+q[0]/120*440).toFixed(1)+' '+(385-q[1]*40)});s+=`<path d="${d}" style="fill:none;stroke:var(--mouvement);stroke-width:2"/>`+T(70,380,'chauffe',{s:12,b:1,a:'end',c:'var(--mouvement)'});
  if(k>=1)s+=T(300,30,'2ᵉ heure : '+fr(S.r.mn,2)+' à '+fr(S.r.mx,2)+' °C · '+S.r.com+' commutations',{s:14,b:1,c:'var(--acc-ink)'});return s},
controls(){return[{label:'Seuils',items:[{inp:'lo',ph:'seuil bas =',u:'°C'},{inp:'hi',ph:'seuil haut =',u:'°C'}]},{label:'Puissance',items:PW.map(p=>({t:p+' W',a:'P'+p}))},{label:'Simulation',items:[{t:'Lancer 2 h',a:'run'}]}]},
act(a,S,M,E){if(a[0]==='P'){S.P=+a.slice(1);return E.say('Puissance : '+S.P+' W.')}
  if(a==='run'){const lo=E.inp('lo'),hi=E.inp('hi');if(!isFinite(lo)||!isFinite(hi))return E.err('Entre les deux seuils.','vide');if(lo>=hi)return E.err('Le seuil bas doit être inférieur au seuil haut.','ordre');if(lo>M.c||hi<M.c)return E.err('Les seuils doivent encadrer la consigne.','enc');
   S.lo=lo;S.hi=hi;S.r=sim(M.c,lo,hi,S.P);E.anim('run',2.5);const okT=S.r.mx<=M.c+1&&S.r.mn>=M.c-1,okC=S.r.com<=12;S.ans=okT&&okC;
   if(S.ans)return E.ok('Réglage réussi : '+fr(S.r.mn,1)+' à '+fr(S.r.mx,1)+' °C, '+S.r.com+' commutations par heure.');
   if(!okT&&S.r.mn<M.c-1.5&&S.P===100)return E.err('La puissance est trop faible : l’eau n’atteint pas la consigne à temps.','P');
   if(!okT)return E.err('La température sort de la tolérance : rapproche les seuils (ou réduis la puissance pour limiter le dépassement).','tol');return E.err('Trop de commutations ('+S.r.com+') : écarte les seuils.','com')}},
hint(S,M){return 'Essaie des seuils symétriques autour de la consigne, par exemple ± 0,5 °C, puis ajuste.'},
bilan(S,M){return{items:[[!!S.r&&S.r.mx<=M.c+1&&S.r.mn>=M.c-1,'Température dans la tolérance','2ᵉ heure'],[!!S.r&&S.r.com<=12,'Au plus 12 commutations par heure',S.r?S.r.com+' commutations':''],[!!S.ans,'Réglage validé',S.lo!==null?'seuils '+fr(S.lo,1)+' et '+fr(S.hi,1)+' °C, '+S.P+' W':'']],html:'<p class="small">Le retard du capteur et l’inertie de l’eau expliquent le dépassement des seuils.</p>'}},
demo:[['a','P200'],['i','lo',(S,M)=>fr(M.c-.6,1)],['i','hi',(S,M)=>fr(M.c+.6,1)],['a','run']]};

window.CHAP={num:11,level:'stl1',fam:'spcl',drill:'stl1-spcl11',chip:'11',theme:'energie',themeName:'Première STL · Sciences physiques et chimiques en laboratoire',title:'Régulation tout ou rien',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
{/* paillasse ajoutée : identifier les éléments d’une boucle de régulation */
//@include tpkit.js
const SYS=[{n:'chauffage d’une salle de classe',e:{capteur:'sonde de température',comparateur:'thermostat (consigne 19 °C)',actionneur:'vanne du radiateur',grandeur:'température de la salle'}},{n:'niveau d’eau d’un château d’eau',e:{capteur:'flotteur',comparateur:'automate',actionneur:'pompe',grandeur:'niveau d’eau'}},{n:'pH d’un aquarium',e:{capteur:'électrode de pH',comparateur:'régulateur',actionneur:'électrovanne de CO₂',grandeur:'pH de l’eau'}}];
const RO=['capteur','comparateur','actionneur','grandeur'],LB={capteur:'Capteur',comparateur:'Comparateur / régulateur',actionneur:'Actionneur',grandeur:'Grandeur réglée'};
ADD('boucle','Une boucle de régulation',{title:'Identifier les éléments d’une boucle de régulation',kick:'Paillasse virtuelle : schéma-bloc',
mission(){return{s:PICK([0,1,2])}},init(){return{r:0,map:{}}},
missionHTML:M=>`<p><b>Mission :</b> système étudié : <b>${SYS[M.s].n}</b>. Pour chaque case du schéma-bloc, choisis l’élément qui convient.</p>`,
objs(){return[]},
draw(S,M){let s='';RO.forEach((r,i)=>{const x=30+i*145;s+=`<rect x="${x}" y="140" width="130" height="80" rx="10" style="fill:${S.r===i?'var(--soft)':'var(--card)'};stroke:${S.r===i?'var(--acc)':'var(--line)'};stroke-width:2"/>`+T(x+65,165,LB[r],{s:12,b:1})+T(x+65,195,S.map[r]||'?',{s:11});if(i<3)s+=`<path d="M${x+130} 180 h15" style="stroke:var(--ink);stroke-width:2"/>`});
 return s+`<path d="M555 220 v40 H95 v-40" style="fill:none;stroke:var(--ink);stroke-dasharray:5 4"/>`+T(325,280,'retour : mesure de la grandeur réglée',{s:12,c:'var(--mut)'})},
controls(S,M){const el=SHUF(Object.values(SYS[M.s].e));return[{label:'Case : '+LB[RO[Math.min(S.r,3)]],items:Object.values(SYS[M.s].e).map(v=>({t:v,a:'v_'+v}))}]},
act(a,S,M,E){if(S.r>3)return E.say('Le schéma est complet.');const r=RO[S.r],v=a.slice(2);if(SYS[M.s].e[r]!==v)return E.err('Quel élément joue le rôle de « '+LB[r].toLowerCase()+' » ?','v');S.map[r]=v;S.r++;return E.ok(S.r>3?'Boucle complète : le capteur mesure, le régulateur compare à la consigne, l’actionneur agit sur la grandeur.':'Exact. Case suivante.')},
hint(){return 'Le capteur mesure, le comparateur décide, l’actionneur agit.'},
bilan(S,M,E){return{items:[[S.r>3,'Schéma-bloc complet'],[!E.has('v'),'Sans erreur']]}},
demo:[0,1,2,3].map(i=>['f',(S,M,B)=>B.act('v_'+SYS[M.s].e[RO[i]])])});
}
