{/* Seconde ch03 : paillasses tirées des TP 6, 7 et 10 du professeur */
//@include tpkit.js
/* TP6 : trajectoires et référentiels */
const CAS=[{q:'la valve d’une roue de vélo qui avance',r:['vélo','sol'],a:['circulaire','cycloïde']},{q:'une balle lâchée par un passager d’un train qui roule à vitesse constante',r:['train','quai'],a:['rectiligne','parabolique']},{q:'un passager assis dans un manège',r:['manège','sol'],a:['immobile','circulaire']}];
const FORMES=['immobile','rectiligne','circulaire','parabolique','cycloïde'];
const traj=(f,p)=>{const P=[];for(let k=0;k<=40;k++){const t=k/40*p;let x,y;if(f==='circulaire'){x=300+90*Math.cos(t*2*Math.PI*2);y=200-90*Math.sin(t*2*Math.PI*2)}else if(f==='cycloïde'){const th=t*4*Math.PI;x=80+30*(th-Math.sin(th));y=290-30*(1-Math.cos(th))*1.6}else if(f==='rectiligne'){x=300;y=80+220*t*t}else if(f==='parabolique'){x=120+360*t;y=80+220*t*t}else{x=300;y=200}P.push([x,y])}return P};
ADD('referentiel','Trajectoire et référentiel',{title:'Observer une trajectoire dans deux référentiels',kick:'Paillasse virtuelle · vidéos et pointage',
mission(){return{ord:SHUF([0,1,2])}},init(){return{k:0,r:0,p:0,ans:[]}},
missionHTML:M=>`<p><b>Mission :</b> pour chaque mouvement, observe la vidéo dans chacun des deux référentiels proposés, puis décris la trajectoire du point étudié.</p><p class="small">La trajectoire dépend du référentiel choisi : il faut toujours le préciser.</p>`,
objs(){return[]},
draw(S,M){if(S.k>2)return T(300,200,'Les trois mouvements sont décrits.',{s:18,b:1});const c=CAS[M.ord[S.k]];const f=c.a[S.r];const P=traj(f,S.p);let s=BOX(40,20,520,46,'Mouvement '+(S.k+1)+' : '+c.q,'référentiel '+(S.r?'terrestre ('+c.r[1]+')':'du '+c.r[0]));
 s+=P.map((q,i)=>`<circle cx="${q[0]}" cy="${q[1]}" r="${i===P.length-1?8:3.5}" style="fill:${i===P.length-1?'var(--acc)':'var(--mouvement)'};opacity:${i===P.length-1?1:.6}"/>`).join('');return s+T(300,350,S.p<1?'Lance la vidéo pour voir les positions successives':'Chronophotographie terminée',{s:13,c:'var(--mut)'})},
controls(S){return[{label:'Vidéo',items:[{t:'Lire la vidéo',a:'play'},{t:'Changer de référentiel',a:'ref'}]},{label:'La trajectoire est…',items:FORMES.map(f=>({t:f,a:'f_'+f}))}]},
act(a,S,M,E){if(S.k>2)return E.say('Mission terminée.');const c=CAS[M.ord[S.k]];if(a==='play'){S.p=1;return true}if(a==='ref'){S.r=1-S.r;S.p=0;return true}
 if(a.startsWith('f_')){if(S.p<1)return E.say('Regarde d’abord la vidéo.');if(a.slice(2)!==c.a[S.r])return E.err('Observe les positions successives du point dans ce référentiel.','f');S.ans.push(S.k+'-'+S.r);
  if(S.ans.filter(x=>x.startsWith(S.k+'-')).length===2){S.k++;S.r=0;S.p=0;return E.ok(S.k>2?'Bravo : un même mouvement donne des trajectoires différentes selon le référentiel.':'Exact. Mouvement suivant.')}S.r=1-S.r;S.p=0;return E.ok('Exact. Observe maintenant dans l’autre référentiel.')}},
hint(){return 'Décris la forme formée par les positions successives du point.'},
bilan(S,M,E){return{items:[[S.k>2,'Trois mouvements décrits dans deux référentiels'],[!E.has('f'),'Trajectoires justes du premier coup']]}},
demo:[0,1,2].map(i=>[['a','play'],['f',(S,M,B)=>B.act('f_'+CAS[M.ord[i]].a[0])],['a','play'],['f',(S,M,B)=>B.act('f_'+CAS[M.ord[i]].a[1])]]).flat()});

/* TP7 : le vecteur vitesse */
ADD('vitesse','Construire un vecteur vitesse',{title:'Calculer et tracer un vecteur vitesse',kick:'Paillasse virtuelle · chronophotographie',
mission(){const ac=Math.random()<.5;const tau=.04;const P=[];let x=0;for(let i=0;i<9;i++){P.push(x);x+=ac?(.03+i*.008):.05}return{ac,tau,P,i:PICK([3,4,5])}},init(){return{v:null,L:null,mv:null}},
missionHTML:M=>`<p><b>Mission :</b> un palet glisse sur une table ; ses positions sont enregistrées toutes les τ = 40 ms (échelle : 1 carreau = 1 cm sur la photo = 1 cm en réalité).</p><p>Calcule la vitesse au point M<sub>${M.i}</sub> avec v<sub>${M.i}</sub> = M<sub>${M.i-1}</sub>M<sub>${M.i+1}</sub> ÷ (2τ), puis trace le vecteur à l’échelle 1 cm ↔ 0,5 m/s. Enfin, décris le mouvement.</p>`,
objs(){return[]},
draw(S,M){const X=d=>60+d*1250;let s='';for(let g=0;g<=48;g++)s+=`<line x1="${X(g/100)}" y1="150" x2="${X(g/100)}" y2="${g%5?165:175}" style="stroke:var(--line)"/>`;s+=T(X(0),195,'0',{s:11,c:'var(--mut)'})+T(X(.1),195,'10 cm',{s:11,c:'var(--mut)'})+T(X(.2),195,'20 cm',{s:11,c:'var(--mut)'})+T(X(.3),195,'30 cm',{s:11,c:'var(--mut)'})+T(X(.4),195,'40 cm',{s:11,c:'var(--mut)'});
 M.P.forEach((d,i)=>{s+=`<circle cx="${X(d)}" cy="120" r="7" style="fill:${i===M.i?'var(--acc)':'var(--mouvement)'}"/>`+T(X(d),100,'M'+i,{s:11})});
 const d=M.P[M.i+1]-M.P[M.i-1];s+=T(300,240,'M'+(M.i-1)+'M'+(M.i+1)+' = '+fr(d*100,1)+' cm (lu sur la règle)',{s:14,b:1});
 if(S.L)s+=`<line x1="${X(M.P[M.i])}" y1="120" x2="${X(M.P[M.i])+S.L*30}" y2="120" style="stroke:#d33;stroke-width:3"/><path d="M${X(M.P[M.i])+S.L*30} 120 l-10 -6 v12 z" style="fill:#d33"/>`+T(X(M.P[M.i])+S.L*15,295,'v⃗ : '+fr(S.L,1)+' cm',{s:13,c:'#d33'});return s},
controls(S){return[{label:'Vitesse au point',items:[{inp:'v',ph:'v =',u:'m/s'},{t:'Valider v',a:'v'}]},{label:'Tracé (1 cm ↔ 0,5 m/s)',items:[{inp:'L',ph:'longueur =',u:'cm'},{t:'Tracer le vecteur',a:'L'}]},{label:'Mouvement',items:[{t:'rectiligne uniforme',a:'u'},{t:'rectiligne accéléré',a:'acc'}]}]},
act(a,S,M,E){const v=(M.P[M.i+1]-M.P[M.i-1])/(2*M.tau);if(a==='v'){const x=E.inp('v');S.v=x;if(!E.cmp(x,v,Math.abs(x-v)<=.03*v+.01))return E.err('Convertis la distance en mètres et 2τ = 0,080 s.','v');return E.ok('v = '+fr(v,2)+' m/s.')}
 if(a==='L'){if(S.v==null)return E.say('Calcule d’abord la vitesse.');const x=E.inp('L');S.L=x;if(!E.cmp(x,v/.5,Math.abs(x-v/.5)<=.15))return E.err('Avec 1 cm ↔ 0,5 m/s, la longueur vaut v ÷ 0,5.','L');return E.ok('Vecteur tracé : même direction et même sens que le mouvement.')}
 if(a==='u'||a==='acc'){S.mv=a;if((a==='acc')!==M.ac)return E.err('Compare les distances entre positions successives.','mv');return E.ok(M.ac?'Les distances augmentent : le mouvement est accéléré.':'Les distances sont égales : le mouvement est uniforme.')}},
hint(S,M){return 'Attention aux unités : cm → m, ms → s.'},
bilan(S,M,E){const v=(M.P[M.i+1]-M.P[M.i-1])/(2*M.tau);return{items:[[S.v!=null&&Math.abs(S.v-v)<=.03*v+.01,'Vitesse calculée',fr(v,2)+' m/s'],[S.L!=null&&Math.abs(S.L-v/.5)<=.15,'Vecteur tracé à l’échelle',fr(v/.5,1)+' cm'],[S.mv!=null&&(S.mv==='acc')===M.ac,'Nature du mouvement',M.ac?'accéléré':'uniforme']]}},
demo:[['i','v',(S,M)=>fr((M.P[M.i+1]-M.P[M.i-1])/(2*M.tau),3)],['a','v'],['i','L',(S,M)=>fr((M.P[M.i+1]-M.P[M.i-1])/(2*M.tau)/.5,2)],['a','L'],['f',(S,M,B)=>B.act(M.ac?'acc':'u')]]});
}
