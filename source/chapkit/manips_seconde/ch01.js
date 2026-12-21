{/* Seconde ch01 : paillasses tirées des TP 1 à 3 du professeur */
//@include tpkit.js
/* TP1 : tests d'identification des gaz */
const GZ=[['dihydrogène','H₂'],['dioxygène','O₂'],['dioxyde de carbone','CO₂']];
const TST={feu:'Approcher une allumette enflammée',buche:'Approcher une bûchette incandescente',chaux:'Faire buller dans l’eau de chaux'};
const RES=(g,t)=>({0:{feu:'une petite détonation (« pop ») !',buche:'rien de particulier.',chaux:'l’eau de chaux reste limpide.'},1:{feu:'la flamme est un peu plus vive.',buche:'la bûchette se rallume !',chaux:'l’eau de chaux reste limpide.'},2:{feu:'la flamme s’éteint.',buche:'la bûchette s’éteint.',chaux:'l’eau de chaux se trouble !'}})[g][t];
ADD('gaz','Identifier des gaz',{title:'Identifier trois gaz par des tests',kick:'Paillasse virtuelle · tests caractéristiques',
mission(){return{ord:SHUF([0,1,2])}},init(){return{cur:0,seen:[],ans:{},n:0}},
missionHTML:M=>`<p><b>Mission :</b> trois tubes A, B et C contiennent chacun un gaz : <b>dihydrogène</b>, <b>dioxygène</b> ou <b>dioxyde de carbone</b>. Réalise les tests utiles, puis identifie le gaz de chaque tube.</p><p class="small">Chaque test consomme du gaz : fais les tests avec méthode.</p>`,
objs(){return[]},
draw(S,M){let s='';['A','B','C'].forEach((l,i)=>{s+=TUBE(90+i*110,90,190,'#e8eef6',.9,'tube '+l+(S.ans[i]!=null?' : '+GZ[S.ans[i]][1]:''));if(S.cur===i)s+=`<path d="M${90+i*110-10} 60 L${90+i*110} 75 L${90+i*110+10} 60" style="fill:var(--acc)"/>`});
 s+=T(40,345,'tests réalisés : '+S.n,{s:13,a:'start',c:'var(--mut)'})+LOG(S.seen,410,60,10);return s},
controls(S){return[{label:'Tube',items:[{t:'Tube A',a:'c0'},{t:'Tube B',a:'c1'},{t:'Tube C',a:'c2'}]},{label:'Test',items:Object.keys(TST).map(k=>({t:TST[k],a:'t_'+k}))},{label:'Ce gaz est…',items:GZ.map((g,i)=>({t:g[0],a:'g'+i}))}]},
act(a,S,M,E){const l='ABC'[S.cur];if(a[0]==='c'){S.cur=+a[1];return true}
 if(a.startsWith('t_')){const k=a.slice(2);S.n++;const r=RES(M.ord[S.cur],k);S.seen.push(l+' · '+TST[k].split(' ').slice(-2).join(' ')+' : '+r.split(' ').slice(0,4).join(' '));return E.say('Tube '+l+' : '+r)}
 if(a[0]==='g'){const g=+a[1];if(!S.seen.some(x=>x.startsWith(l+' ')))return E.err('Fais d’abord un test sur le tube '+l+' : on ne conclut pas sans preuve expérimentale.','vite');if(g!==M.ord[S.cur])return E.err('Ce n’est pas cohérent avec le résultat du test. Relis-le.','faux');S.ans[S.cur]=g;
  return Object.keys(S.ans).length===3?E.ok('Les trois gaz sont identifiés !'):E.ok('Exact. Passe au tube suivant.')}},
hint(S,M){return 'Pop avec une flamme : H₂. Bûchette qui se rallume : O₂. Eau de chaux troublée : CO₂.'},
bilan(S,M,E){return{items:[[Object.keys(S.ans).length===3,'Les trois gaz identifiés'],[!E.has('faux')&&!E.has('vite'),'Chaque conclusion appuyée sur un test'],[S.n<=6,'Tests économes','au plus deux tests par tube suffisent']],html:'<p class="small">Un test caractéristique ne réagit qu’avec une seule espèce : c’est ce qui permet de conclure.</p>'}},
demo:[0,1,2].map(i=>[['a','c'+i],['f',(S,M,B)=>B.act('t_'+['feu','buche','chaux'][M.ord[i]])],['f',(S,M,B)=>B.act('g'+M.ord[i])]]).flat()});

/* TP2.1 : solidification du cyclohexane */
const CYC=(pur,t)=>{if(pur){if(t<150)return 6.5+13.5*Math.exp(-t/55);if(t<570)return 6.5;return 6.5-8*(1-Math.exp(-(t-570)/200))}return 5.0+15*Math.exp(-t/60)-1.6*(t/600)*(t>120?1:t/120)};
ADD('solidif','Solidification du cyclohexane',{title:'Tracer une courbe de solidification',kick:'Paillasse virtuelle · bain de glace et thermomètre',
views:[{id:'graph',t:()=>'📈 θ = f(t)',empty:'Note au moins 3 relevés.',draw:(S)=>S.pts.length<3?'':plot(80,40,470,300,[0,900],[-4,22],[{pts:S.pts,dots:1,c:'var(--matiere)'}],'t (s)','θ (°C)',{tx:[0,150,300,450,600,750,900],ty:[-4,0,4,8,12,16,20]}).svg}],
mission(){return{pur:Math.random()<.6}},init(){return{t:0,pts:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un tube contient du cyclohexane, peut-être mélangé à une autre espèce. Plonge-le dans un bain eau-glace et relève sa température toutes les 30 s pendant au moins 12 min.</p><p>Trace la courbe θ = f(t) puis réponds : l’échantillon est-il un <b>corps pur</b> ? Si oui, donne sa température de solidification.</p><p class="small">Donnée : le cyclohexane pur se solidifie à 6,5 °C.</p>`,
objs(){return[]},
draw(S,M){const th=CYC(M.pur,S.t);let s=BECH(150,150,200,170,'#dbeaf7',.8,'bain eau + glace')+TUBE(250,70,220,th<6.4&&M.pur||th<3.5?'#f4f4f4':'#eef6ff',.7)+THERMO(285,40,180,th,-5,25);for(let i=0;i<6;i++)s+=`<rect x="${165+i*30}" y="${185+(i%2)*40}" width="18" height="14" rx="3" style="fill:#fff;stroke:#9bc"/>`;
 s+=T(250,345,'t = '+S.t+' s',{s:14,b:1})+LOG(S.pts.map(p=>p[0]+' s : '+fr(p[1],1)+' °C'),440,60,10);return s},
controls(S){return[{label:'Mesure',items:[{t:'Attendre 30 s et relever θ',a:'w'},{t:'Relever 4 fois (2 min)',a:'w4'}]},{label:'Conclusion',items:[{inp:'tf',ph:'θ palier =',u:'°C'},{t:'Corps pur',a:'pur'},{t:'Mélange',a:'mel'}]}]},
act(a,S,M,E){if(a==='w'||a==='w4'){for(let k=0;k<(a==='w'?1:4);k++){if(S.t>=900)break;S.t+=30;S.pts.push([S.t,Math.round(CYC(M.pur,S.t)*10)/10])}return true}
 if(a==='pur'||a==='mel'){if(S.t<600)return E.err('Poursuis les relevés : il faut au moins 10 à 12 minutes pour voir toute la courbe.','court');const p=a==='pur';S.ans.c=p;if(p!==M.pur)return E.err(M.pur?'Regarde la courbe : la température reste constante pendant plusieurs minutes.':'Aucun palier net : la température baisse pendant toute la solidification.','faux');
  if(p){const v=E.inp('tf');S.ans.v=v;if(!E.cmp(v,6.5,Math.abs(v-6.5)<=.3))return E.err('Lis la température du palier sur ton graphique.','tf')}S.ans.ok=true;return E.ok(p?'Corps pur : palier de solidification à 6,5 °C.':'Mélange : pas de palier, la température diminue pendant le changement d’état.')}},
hint(S,M){return S.t<600?'Relève la température régulièrement jusqu’à 12 min au moins.':'Un corps pur change d’état à température constante : cherche un palier.'},
bilan(S,M,E){return{items:[[S.t>=600,'Relevés sur une durée suffisante'],[!!S.ans.ok,'Nature de l’échantillon',M.pur?'corps pur, palier à 6,5 °C':'mélange, pas de palier'],[!E.has('faux'),'Conclusion juste du premier coup']],html:'<p class="small">Le palier est la signature d’un corps pur ; sa température permet de l’identifier.</p>'}},
demo:[...Array(6).fill(['a','w4']),['i','tf','6,5'],['f',(S,M,B)=>B.act(M.pur?'pur':'mel')]]});

/* TP2.2 : chromatographie sur couche mince */
const SP=[['A',.72],['B',.45],['C',.2]];
ADD('ccm','Réaliser une CCM',{title:'Réaliser une chromatographie sur couche mince',kick:'Paillasse virtuelle · plaque, cuve et éluant',
mission(){const m=PICK([[0,1],[0,2],[1,2],[0,1,2],[1]]);return{m}},init(){return{step:0,front:0,ans:null,rf:null}},
missionHTML:M=>`<p><b>Mission :</b> un colorant M est-il un mélange ? Réalise la CCM de M et des espèces pures A, B et C, puis conclus.</p><p>Étapes : trace la ligne de dépôt, dépose les échantillons, place la plaque dans la cuve, sors-la au bon moment, puis révèle et lis le chromatogramme.</p>`,
objs(){return[]},
draw(S,M){let s=`<rect x="120" y="40" width="200" height="300" style="fill:#fafaf6;stroke:var(--ink)"/>`;const y0=300,H=240;if(S.step>=1)s+=`<line x1="125" y1="${y0}" x2="315" y2="${y0}" style="stroke:#888;stroke-dasharray:4 3"/>`;
 const cols=['M','A','B','C'];if(S.step>=2)cols.forEach((c,i)=>{const x=150+i*45;s+=T(x,y0+22,c,{s:13,b:1});const spots=c==='M'?M.m.map(k=>SP[k][1]):[SP['ABC'.indexOf(c)][1]];
  spots.forEach(r=>{const y=y0-H*S.front*r;s+=`<ellipse cx="${x}" cy="${y}" rx="8" ry="6" style="fill:${S.step>=4?'#6b4bb8':'#ccc'};opacity:${S.step>=4?.9:.6}"/>`})});
 if(S.step>=3)s+=`<line x1="120" y1="${y0-H*S.front}" x2="320" y2="${y0-H*S.front}" style="stroke:#4a8cc8;stroke-width:2"/>`+T(330,y0-H*S.front+4,'front',{s:12,a:'start',c:'#4a8cc8'});
 if(S.step===3&&S.front<1)s+=`<rect x="110" y="${y0+10}" width="220" height="40" style="fill:#cfe3f3;opacity:.7"/>`+T(220,y0+38,'éluant',{s:12});return s},
controls(S){return[{label:'Préparer',items:[{t:'Tracer la ligne de dépôt au crayon à papier',a:'ligne'},{t:'Déposer M, A, B, C',a:'dep'},{t:'Placer la plaque dans la cuve',a:'cuve'}]},{label:'Élution',items:[{t:'Attendre 2 min',a:'att'},{t:'Sortir la plaque et marquer le front',a:'sortir'},{t:'Révéler sous UV',a:'uv'}]},{label:'Conclusion',items:[{inp:'rf',ph:'Rf de A =',u:''},{t:'Valider ce que contient M',a:'concl'}]}]},
act(a,S,M,E){if(a==='ligne'){if(S.step)return E.say('C’est déjà fait.');S.step=1;return E.say('Ligne tracée au crayon à papier, à 1 cm du bas (l’encre migrerait).')}
 if(a==='dep'){if(S.step<1)return E.err('Trace d’abord la ligne de dépôt.','ordre');S.step=2;return E.say('Dépôts petits et concentrés, bien séparés.')}
 if(a==='cuve'){if(S.step<2)return E.err('Il faut d’abord faire les dépôts.','ordre');S.step=3;return E.say('Plaque dans la cuve fermée : l’éluant est sous la ligne de dépôt. L’éluant monte…')}
 if(a==='att'){if(S.step!==3)return E.say('La plaque n’est pas dans la cuve.');S.front=Math.min(1.08,S.front+.27);return S.front>1?E.err('L’éluant a atteint le haut de la plaque : il fallait la sortir avant !','trop'):E.say('Le front de l’éluant est à '+Math.round(S.front*100)+' % de la hauteur utile.')}
 if(a==='sortir'){if(S.step!==3)return E.say('Rien à sortir.');if(S.front<.75)return E.err('Trop tôt : laisse l’éluant monter jusqu’à 1 cm du haut environ.','tot');S.front=Math.min(S.front,1);S.step=3.5;return E.say('Plaque sortie, front marqué au crayon. Il faut maintenant révéler les taches.')}
 if(a==='uv'){if(S.step!==3.5)return E.say('Sors d’abord la plaque de la cuve.');S.step=4;return E.say('Les taches apparaissent. Rf = distance parcourue par l’espèce ÷ distance parcourue par l’éluant.')}
 if(a==='concl'){if(S.step<4)return E.say('Termine la chromatographie avant de conclure.');const r=E.inp('rf');S.rf=r;if(!E.cmp(r,.72,Math.abs(r-.72)<=.04))return E.err('Rf = h(tache) ÷ h(front) ; il est compris entre 0 et 1.','rf');S.ans=true;return E.ok('M contient '+M.m.map(k=>SP[k][0]).join(' et ')+(M.m.length>1?' : c’est un mélange.':' seulement : c’est un corps pur.'))}},
hint(S){return ['Commence par la ligne de dépôt.','Fais les dépôts sur la ligne.','Place la plaque dans la cuve.','Attends que le front arrive à 1 cm du haut puis sors la plaque.','Révèle sous UV.'][Math.min(4,Math.floor(S.step))]||'Compare les hauteurs des taches de M à celles de A, B et C.'},
bilan(S,M,E){return{items:[[!E.has('ordre'),'Étapes dans le bon ordre'],[S.step>=4&&!E.has('trop')&&!E.has('tot'),'Plaque sortie au bon moment'],[S.rf!=null&&Math.abs(S.rf-.72)<=.04,'Rapport frontal calculé','Rf(A) ≈ 0,72'],[!!S.ans,'Composition de M','M contient '+M.m.map(k=>SP[k][0]).join(', ')]]}},
demo:[['a','ligne'],['a','dep'],['a','cuve'],['a','att'],['a','att'],['a','att'],['a','sortir'],['a','uv'],['i','rf','0,72'],['a','concl']]});

/* TP3 : distillation du vin */
const DIS=(m,f)=>m<4?20+m*14:m<12?78.5+(m-4)*.25:Math.min(100,80+(m-12)*6.5);
ADD('distill','Distiller le vin',{title:'Extraire l’éthanol du vin par distillation',kick:'Paillasse virtuelle · montage de distillation',
mission(){return{}},init(){return{set:{},m:0,fr:[0,0,0],eth:[0,0,0],cur:0,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> monte la distillation, chauffe le vin et récupère l’éthanol dans un bécher séparé. Relève la température en tête de colonne pour savoir quand changer de bécher.</p><p class="small">Données : θ<sub>éb</sub>(éthanol) = 78 °C ; θ<sub>éb</sub>(eau) = 100 °C.</p>`,
objs(){return[]},
draw(S,M){const th=S.set.th&&S.set.eau?DIS(S.m):20;let s=`<circle cx="150" cy="250" r="55" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/><path d="M100 260 A55 55 0 0 0 200 260 Z" style="fill:#a8325a;opacity:.7"/><rect x="138" y="110" width="24" height="88" style="fill:var(--card);stroke:var(--ink)"/>`;
 if(S.set.th)s+=THERMO(150,S.set.th==='tete'?70:150,S.set.th==='tete'?60:120,th,0,110);s+=`<line x1="162" y1="130" x2="380" y2="220" style="stroke:var(--ink);stroke-width:12;stroke-linecap:round"/><line x1="162" y1="130" x2="380" y2="220" style="stroke:${S.set.eau?'#bfe0f5':'var(--card)'};stroke-width:8;stroke-linecap:round"/>`;
 if(S.set.eau)s+=T(300,120,'réfrigérant alimenté en eau',{s:12,c:'#3a7dbd'});s+=`<rect x="110" y="310" width="80" height="20" style="fill:${S.m>0?'#e8743b':'#999'}"/>`+T(150,350,'chauffe-ballon',{s:12});
 S.fr.forEach((v,i)=>{s+=BECH(360+i*70,250,50,70,i===1?'#e9f2fb':'#eef3ea',Math.min(.9,v/30),'F'+(i+1))});s+=`<path d="M${385+S.cur*70} 236 l-7 -10 h14 z" style="fill:var(--acc)"/>`+T(470,60,'t = '+S.m+' min',{s:14,b:1});return s},
controls(S){return[{label:'Montage',items:[{t:'Thermomètre en tête de colonne',a:'th_tete'},{t:'Thermomètre dans le vin',a:'th_vin'},{t:'Brancher l’eau du réfrigérant',a:'eau'}]},{label:'Distiller',items:[{t:'Chauffer 1 min',a:'h'},{t:'Changer de bécher',a:'bech'}]},{label:'Conclusion',items:[{inp:'te',ph:'θ du palier =',u:'°C'},{t:'L’éthanol est dans F1',a:'r0'},{t:'… dans F2',a:'r1'},{t:'… dans F3',a:'r2'}]}]},
act(a,S,M,E){if(a==='th_vin'){S.set.th='vin';return E.err('Le thermomètre doit mesurer la température des vapeurs qui passent dans le réfrigérant : place le réservoir en tête de colonne.','th')}
 if(a==='th_tete'){S.set.th='tete';return E.say('Thermomètre en tête de colonne.')}if(a==='eau'){S.set.eau=1;return E.say('Le réfrigérant est alimenté : les vapeurs vont se condenser.')}
 if(a==='h'){if(!S.set.eau)return E.err('Sans eau dans le réfrigérant, les vapeurs s’échappent ! Branche-le avant de chauffer.','eau');if(S.set.th!=='tete')return E.err('Place d’abord le thermomètre en tête de colonne.','th');S.m++;const th=DIS(S.m);if(th>=78){S.fr[S.cur]+=th<81?4:5;if(th<81)S.eth[S.cur]+=4}S.ethF=S.eth.indexOf(Math.max(...S.eth));return true}
 if(a==='bech'){S.cur=Math.min(2,S.cur+1);S.chg=S.chg||[];S.chg.push(Math.round(DIS(S.m)));return E.say('Nouveau bécher sous le réfrigérant (θ = '+fr(DIS(S.m),1)+' °C).')}
 if(a[0]==='r'){const v=E.inp('te');S.ans.v=v;if(!E.cmp(v,79,Math.abs(v-79)<=2))return E.err('Lis la température stable pendant que le distillat coule pour la première fois.','te');const ok=S.ethF===+a[1];if(!ok)return E.err('L’éthanol distille pendant le palier vers 78-80 °C : quel bécher était sous le réfrigérant à ce moment-là ?','fr');S.ans.ok=1;return E.ok('Bien vu : le distillat recueilli pendant le palier est riche en éthanol.')}},
hint(S){if(!S.set.eau||S.set.th!=='tete')return 'Termine le montage : thermomètre en tête, eau du réfrigérant.';if(S.m<4)return 'Chauffe : le premier distillat apparaît vers 78 °C.';return 'Change de bécher au début et à la fin du palier.'},
bilan(S,M,E){return{items:[[!E.has('th')&&!E.has('eau'),'Montage correct avant de chauffer'],[S.eth.filter(x=>x>0).length===1&&S.fr[S.ethF]-S.eth[S.ethF]<=6,'Fraction riche en éthanol isolée','change de bécher au début et à la fin du palier'],[!!S.ans.ok,'Conclusion','palier vers 78-80 °C : éthanol']]}},
demo:[['a','th_tete'],['a','eau'],...Array(3).fill(['a','h']),['a','bech'],...Array(9).fill(['a','h']),['a','bech'],['a','h'],['a','h'],['i','te','79'],['a','r1']]});

}
