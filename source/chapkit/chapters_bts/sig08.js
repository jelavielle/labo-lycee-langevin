{
/* BTS Ciel · Ondes et signaux · Chapitre 8 · Systèmes bouclés */
//@include btskit.js
const SIM=(K,th=1,tau=10,Tend=60,pi=0)=>{const dt=.02,n=Math.round(Tend/dt),d=Math.round(th/dt);let y=0,I=0;const U=[],Y=[];for(let i=0;i<n;i++){const e=1-y;I+=e*dt;const u=K*e+(pi?K*I/pi:0);U.push(u);const ud=i>=d?U[i-d]:0;y+=dt/tau*(ud-y);Y.push(y)}return Y};
const STATS=(K,th)=>{const Y=SIM(K,th),yf=Y[Y.length-1],mx=Math.max(...Y);const ok=Math.abs(yf-K/(1+K))<.02;return{err:1-yf,ov:ok?(mx-yf)/yf:9,ok}};
function bo(p,closed){let s='';if(!closed)return BK.chain([['consigne',''],['commande','réglée à l’avance'],['processus','chauffage'],['sortie','température']],170,p,118,16)+(p>.7?T(300,300,'boucle ouverte : une perturbation (fenêtre ouverte) n’est pas corrigée',{s:15,b:1,c:C3}):'');
  s+=`<circle cx="90" cy="160" r="18" style="fill:var(--card);stroke:${INK};stroke-width:2"/>`+T(90,166,'−',{s:18,b:1})+T(40,150,'c',{s:16,b:1})+arrow(20,160,70,160,INK);
  s+=arrow(108,160,160,160,INK)+T(134,150,'ε',{s:16,b:1,c:C3})+BK.box(160,128,120,64,'correcteur','K')+arrow(280,160,330,160,INK)+BK.box(330,128,120,64,'processus','')+arrow(450,160,570,160,INK)+T(560,150,'y',{s:16,b:1,a:'end'});
  if(p>.3)s+=BK.wire([[510,160],[510,290],[390,290]])+BK.box(270,258,120,64,'capteur','mesure')+BK.wire([[270,290],[90,290]])+arrow(90,290,90,180,INK)+BK.dot(510,160);if(p>.6)s+=T(300,370,'ε = consigne − mesure : le correcteur agit tant que ε ≠ 0',{s:16,b:1,c:AI});return s}
function rep(p,Ks=[2],th=1,o={}){const ser=[{pts:[[0,0],[0,1],[60,1]],c:MUT,dash:1}];const cs=[ACC,C2,C3,C1];Ks.forEach((K,i)=>{const Y=SIM(K,th,10,60,o.pi?8:0);const n=Math.max(2,Math.round(Y.length*ease(seg(p,0,.7))));ser.push({pts:Y.slice(0,n).filter((_,j)=>j%10===0).map((y,j)=>[j*.2,Math.max(-.2,Math.min(1.8,y))]),c:cs[i]})});
  let s=plot(80,50,450,270,[0,60],[0,1.8],ser,'t (s)','y ÷ consigne',{tx:[0,20,40,60],ty:[0,.5,1,1.5]});if(p>.75&&o.lab)s+=T(305,380,o.lab,{s:15,b:1,c:AI});if(p>.75&&!o.pi)Ks.forEach((K,i)=>{s+=T(520,70+i*22,'K = '+K,{s:14,b:1,a:'end',c:cs[i]})});return s}
function perf(p){let s=rep(1,[4],1);const Y=SIM(4,1),yf=Y[Y.length-1],mx=Math.max(...Y),X=t=>80+t/60*450,Yp=y=>320-y/1.8*270;
  if(p>.2)s+=`<path d="M${X(50)} ${Yp(1)}V${Yp(yf)}" style="stroke:${C3};stroke-width:3"/>`+T(X(50)-6,Yp((1+yf)/2)+5,'erreur statique',{s:14,b:1,a:'end',c:C3});
  if(p>.45){const im=Y.indexOf(mx);s+=`<path d="M${X(im*.02)} ${Yp(mx)}V${Yp(yf)}" style="stroke:${C2};stroke-width:3"/>`+T(X(im*.02)+8,Yp(mx)-6,'dépassement',{s:14,b:1,a:'start',c:C2})}
  if(p>.65){let i5=Y.length-1;while(i5>0&&Math.abs(Y[i5]-yf)<=.05*yf)i5--;s+=`<line x1="${X(i5*.02)}" y1="50" x2="${X(i5*.02)}" y2="320" style="stroke:${C1};stroke-width:2;stroke-dasharray:6 4"/>`+T(X(i5*.02)+6,90,'t_{r5%}',{s:14,b:1,a:'start',c:C1})}
  if(p>.85)s+=T(305,385,'précision, rapidité, stabilité : trois performances à concilier',{s:15,b:1,c:AI});return s}
function tor(p){const X=t=>80+t/60*450,Yp=th=>320-(th-15)/15*270;let th=18,on=1;const pts=[],cmd=[];for(let i=0;i<=600;i++){const t=i/10;if(th>=21.5)on=0;if(th<=18.5)on=1;th+=.1*((on?30:12)-th)/8;pts.push([t,th]);cmd.push([t,on])}const n=Math.max(2,Math.round(601*ease(seg(p,0,.7))));
  let s=plot(80,50,450,270,[0,60],[15,30],[{pts:[[0,21.5],[60,21.5]],c:C3,dash:1},{pts:[[0,18.5],[60,18.5]],c:C2,dash:1},{pts:pts.slice(0,n),c:ACC}],'t (min)','θ (°C)',{tx:[0,20,40,60],ty:[15,20,25,30]});
  if(p>.7)s+=T(305,380,'tout ou rien avec hystérésis : la température oscille entre deux seuils',{s:15,b:1,c:AI});return s}
const SL=[
 {title:'Boucle ouverte',dur:11,html:`<p>En <b>boucle ouverte</b>, la commande est fixée à l’avance : si une perturbation survient (porte ouverte, charge du serveur qui augmente), rien ne la corrige.</p>`,frame:p=>bo(p,0)},
 {title:'Boucle fermée',dur:13,html:`<p>En <b>boucle fermée</b>, un capteur mesure la sortie ; le correcteur compare cette mesure à la <b>consigne</b> et agit sur l’<b>écart</b> ε.</p><p>On parle d’<b>asservissement</b> (la consigne varie, suivi de position ou de vitesse) ou de <b>régulation</b> (consigne fixe, rejet des perturbations).</p>`,frame:p=>bo(p,1)},
 {title:'Les performances',dur:13,html:`<p>On juge une boucle sur sa réponse à un échelon de consigne :</p><ul><li><b>précision</b> : erreur statique ;</li><li><b>rapidité</b> : temps de réponse à 5 % ;</li><li><b>stabilité</b> : dépassement, oscillations.</li></ul>`,frame:perf},
 {title:'Le correcteur proportionnel',dur:14,html:`<p>La commande est proportionnelle à l’écart : u = K ε. Pour un processus de gain statique 1 :</p><p class="f">ε_{statique} = \\frac{1}{1 + K}</p><p>Augmenter K améliore la précision et la rapidité…</p>`,frame:p=>rep(p,[1,2,4],1,{lab:'plus K est grand, plus l’erreur statique diminue'})},
 {title:'… jusqu’à l’instabilité',dur:13,html:`<p>Mais avec un retard dans la boucle (temps de transport de la chaleur, durée de mesure), un gain trop fort provoque un dépassement, des oscillations, puis l’<b>instabilité</b>.</p><p>C’est le <b>dilemme précision-stabilité</b>.</p>`,frame:p=>rep(p,[4,9,13],1,{lab:'K = 13 : la boucle diverge, le système est instable'})},
 {title:'L’action intégrale',dur:12,html:`<p>Un correcteur <b>PI</b> ajoute un terme proportionnel à l’intégrale de l’écart : tant que ε ≠ 0, la commande continue d’évoluer. L’erreur statique devient <b>nulle</b>.</p><p>Le correcteur PID, programmé dans un microcontrôleur, est le plus répandu dans l’industrie.</p>`,frame:p=>rep(p,[2],1,{pi:1,lab:'avec action intégrale : la sortie rejoint exactement la consigne'})},
 {title:'La régulation tout ou rien',dur:12,html:`<p>Plus simple : chauffage <b>marche</b> sous un seuil bas, <b>arrêt</b> au-dessus d’un seuil haut. L’<b>hystérésis</b> entre les deux seuils évite les commutations trop fréquentes (usure du relais).</p>`,frame:tor}];

const EXO={vars:()=>({K:PICK([1,3,4,9,19]),e:PICK([5,10,20]),y0:PICK([20,22,24]),dy:PICK([4,6,8])}),stages:[
 {title:'Boucle ouverte ou fermée ?',kind:'choice',html:`<p>Un ventilateur de baie tourne à vitesse fixe, quelle que soit la température mesurée.</p>`,q:'De quel type de commande s’agit-il ?',opts:['Boucle ouverte.','Boucle fermée.','Régulation tout ou rien.','Asservissement de position.'],a:0,why:[,'Aucune mesure n’est utilisée.','Il faudrait des seuils de température.','Il n’y a pas de position.'],hints:['La commande dépend-elle d’une mesure ?'],frame:p=>bo(1,0)},
 {title:'Erreur statique',kind:'num',html:v=>`<p>Correcteur proportionnel de gain K = ${v.K}, processus de gain statique 1.</p>`,q:'Erreur statique (en % de la consigne) ?',u:'%',a:v=>100/(1+v.K),tol:.01,hints:['ε = 1 / (1 + K).'],frame:p=>rep(1,[4])},
 {title:'Gain nécessaire',kind:'num',html:v=>`<p>On veut une erreur statique de ${v.e} %.</p>`,q:'Gain K minimal ?',a:v=>100/v.e-1,tol:.01,hints:['1 / (1 + K) = e ⇒ K = 1 / e − 1.'],frame:p=>rep(1,[1,4])},
 {title:'Dépassement',kind:'num',html:v=>`<p>Consigne 25 °C. La température monte jusqu’à ${v.y0+v.dy} °C, puis se stabilise à ${v.y0} °C.</p>`,q:'Dépassement (en %) ?',u:'%',a:v=>v.dy/v.y0*100,tol:.01,hints:['D = (y_max − y_final) / y_final.'],frame:perf},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Distinguer boucle ouverte et boucle fermée.</li><li>Évaluer précision, rapidité, stabilité.</li><li>Expliquer le rôle du gain K et de l’action intégrale.</li></ul></div><p>Dans <b>Manipuler</b>, règle le correcteur d’une salle serveur.</p>`,frame:perf}]};

/* paillasse : régler K */
const KS=[1,2,3,4,6,9,12];
const DEF={title:'Régler la régulation d’une salle serveur',kick:'Paillasse virtuelle · correcteur proportionnel',
mission(){const th=PICK([1,1.5]);return{th,e:th===1?PICK([15,20,25]):PICK([20,25]),ov:20}},
objs(){return[]},
init(){return{k:0,run:false,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> une climatisation régulée par un correcteur proportionnel doit ramener la salle à la consigne. Le capteur et le flux d’air introduisent un retard de ${fr(M.th,1)} s. Le cahier des charges impose :</p><ul><li>une erreur statique ≤ <b>${M.e} %</b> ;</li><li>un dépassement ≤ <b>20 %</b>.</li></ul><ol><li>Choisis K et lance un essai indiciel.</li><li>Calcule l’erreur statique prévue 1 ÷ (1 + K).</li><li>Valide un réglage conforme.</li></ol>`,
draw(S,M){const K=KS[S.k];let s=S.run?rep(1,[K],M.th):plot(80,50,450,270,[0,60],[0,1.8],[{pts:[[0,0],[0,1],[60,1]],c:MUT,dash:1}],'t (s)','y ÷ consigne',{tx:[0,20,40,60],ty:[0,.5,1,1.5]});
  s+=`<rect x="20" y="345" width="560" height="65" rx="12" style="fill:var(--soft)"/>`+T(40,372,'K = '+K,{s:17,b:1,a:'start'});if(S.run){const st=STATS(K,M.th);s+=T(560,372,st.ok?'dépassement mesuré : '+fr(st.ov*100,0)+' %':'instable !',{s:15,b:1,a:'end',c:st.ok&&st.ov<=.2?AI:C3})}if(S.ans.e)s+=T(40,398,'erreur statique : '+fr(100/(1+K),1)+' %',{s:15,b:1,a:'start'});return s},
controls(){return[{label:'Gain du correcteur',items:KS.map((k,i)=>({t:'K = '+k,a:'k'+i}))},{label:'Essai',items:[{t:'Lancer l’échelon',a:'run'}]},{label:'Analyse',items:[{inp:'e',ph:'erreur statique =',u:'%'},{t:'Vérifier',a:'calc'},{t:'Valider le réglage',a:'ok'}]}]},
act(a,S,M,E){if(a[0]==='k'){S.k=+a.slice(1);S.run=false;S.ans.e=false;return true}const K=KS[S.k];
  if(a==='run'){S.run=true;const st=STATS(K,M.th);return st.ok?E.say('Réponse obtenue : dépassement '+fr(st.ov*100,0)+' %.'):E.err('La sortie oscille de plus en plus : le système est instable. Diminue K.','inst')}
  if(a==='calc'){const x=E.inp('e'),e0=100/(1+K);S.ans.e=E.cmp(x,e0,Math.abs(x-e0)<=.5);return S.ans.e?E.ok('ε = 1 / (1 + '+K+') = '+fr(e0,1)+' %.'):E.err('ε = 1 / (1 + K), en %.','e')}
  if(a==='ok'){if(!S.run)return E.err('Lance d’abord un essai.','run');if(!S.ans.e)return E.err('Calcule l’erreur statique.','calc');const st=STATS(K,M.th);if(!st.ok)return E.err('Le système est instable.','inst');if(100/(1+K)>M.e+1e-9)return E.err('Erreur statique trop grande : augmente K.','prec');if(st.ov>.2)return E.err('Dépassement trop important ('+fr(st.ov*100,0)+' %) : diminue K.','dep');S.ans.ok=true;return E.ok('Réglage conforme : K = '+K+'.')}},
hint(S,M){return 'Il faut K ≥ '+fr(100/M.e-1,2)+' pour la précision, mais un K trop grand fait dépasser la consigne.'},
bilan(S,M){return{items:[[!!S.ans.e,'Erreur statique calculée',''],[!!S.ans.ok,'Réglage conforme','précision et stabilité']],html:'<p class="small">Un correcteur PI supprimerait l’erreur statique sans avoir besoin d’un gain élevé.</p>'}},
demo:[['f',(S,M,B)=>{const i=KS.findIndex(K=>{const st=STATS(K,M.th);return st.ok&&100/(1+K)<=M.e+1e-9&&st.ov<=.2});B.act('k'+i);B.act('run');B.input('e',fr(100/(1+KS[i]),2));B.act('calc');B.act('ok')}]]};

window.CHAP={num:8,level:'bts',fam:'sig',drill:'bts-sig08',chip:'8',theme:'ondes',themeName:'BTS Ciel · Ondes et signaux',title:'Systèmes bouclés : asservissement et régulation',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'gain',label:'Influence du gain',type:'slides',kick:'Animation',slides:[1,4,9,13].map(K=>({title:'K = '+K,dur:7,html:`<p>Réponse à un échelon de consigne, gain K = ${K}.</p>`,frame:p=>rep(p,[K],1)}))},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
