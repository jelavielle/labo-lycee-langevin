{/* Paillasse ch04 : compteur Geiger, bruit de fond, écrans */
const {t:T}=G;
const SRC={a:{n:'α',iso:'américium 241',att:{pap:0,al:0,pb:0},range:4},b:{n:'β⁻',iso:'strontium 90',att:{pap:.92,al:.03,pb:0},range:99},g:{n:'γ',iso:'cobalt 60',att:{pap:1,al:.93,pb:.32},range:99}};
const SCR={pap:{n:'feuille de papier',c:'#f4f1e6'},al:{n:'plaque d’aluminium (3 mm)',c:'#c9ced6'},pb:{n:'plaque de plomb (2 cm)',c:'#6d7480'}};
const poisson=m=>Math.max(0,Math.round(m+Math.sqrt(m)*((Math.random()+Math.random()+Math.random()+Math.random()-2)*1.22)));
const DEF={views:[{id:'tab',t:S=>'📋 Mesures'+(S.tab.length?' ('+S.tab.length+')':''),empty:'Lance un comptage de 60 s pour remplir le tableau.',draw:S=>{if(!S.tab.length)return '';let s=`<rect x="60" y="30" width="480" height="${44+S.tab.length*34}" rx="12" style="fill:var(--card);stroke:var(--line)"/>`+T(80,60,'Mesure',{a:'start',s:15,b:1})+T(520,60,'N en 60 s',{a:'end',s:15,b:1});S.tab.forEach((r,i)=>{s+=`<line x1="74" x2="526" y1="${70+i*34}" y2="${70+i*34}" style="stroke:var(--line)"/>`+T(80,94+i*34,r[0],{a:'start',s:15})+T(520,94+i*34,String(r[1]),{a:'end',s:15,b:1})});return s}}],title:'Identifier un rayonnement',kick:'Paillasse virtuelle · compteur Geiger',
mission(){const k=PICK(['a','b','g']);return{k,R0:Math.round(40+Math.random()*40),bg:.3+Math.random()*.4}},
init(){return{src:'chat',held:false,d:2,scr:null,N:null,run:0,tab:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> une source radioactive inconnue est rangée dans le château de plomb. Mesure le bruit de fond, puis le comptage de la source avec et sans écrans pour <b>identifier le rayonnement émis</b> (α, β⁻ ou γ) et déterminer le <b>taux de comptage net</b> à 2 cm.</p>`,
objs(S,M){const o=[{id:'chat',name:'le château de plomb',box:[30,290,110,94]},{id:'pin',name:'la pince',box:[150,350,70,34],pick:!S.held},{id:'sup',name:'le support de source',box:[230,290,60,94]}];
  if(S.src==='sup')o.push({id:'src',name:'la source',box:[244,300,32,30]});if(S.src==='chat'&&!S.held)o.push({id:'src',name:'la source',box:[70,300,30,24]});
  for(const k in SCR)if(S.scr!==k)o.push({id:k,name:'la '+SCR[k].n,box:[380+Object.keys(SCR).indexOf(k)*62,320,50,64],pick:true});
  if(S.scr)o.push({id:'slot',name:'l’écran en place',box:[292,286,22,98]});return o},
draw(S,M,E){let s=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
  s+=`<rect x="30" y="300" width="110" height="84" rx="6" style="fill:#5d636c;stroke:var(--ink);stroke-width:2"/><rect x="62" y="292" width="46" height="12" rx="3" style="fill:#4a4f57"/>`+T(85,350,'château',{s:12,b:1,c:'#fff'})+T(85,365,'de plomb',{s:12,b:1,c:'#fff'});
  if(S.src==='chat'&&!S.held)s+=`<circle cx="85" cy="300" r="9" style="fill:#e8c34a;stroke:var(--ink);stroke-width:1.5"/>`;
  /* pince */
  const px=S.held?260:185,py=S.held?240:368;s+=`<path d="M${px-35} ${py}L${px} ${py-6}M${px-35} ${py}L${px} ${py+6}" style="stroke:var(--ink);stroke-width:4;stroke-linecap:round"/>`;if(S.held)s+=`<circle cx="${px+6}" cy="${py}" r="9" style="fill:#e8c34a;stroke:var(--ink);stroke-width:1.5"/>`;
  s+=T(185,404,'pince',{s:10,c:'var(--mut)'});
  /* banc : support, écran, tube GM */
  s+=`<rect x="230" y="376" width="300" height="8" rx="3" style="fill:var(--line)"/>`;for(let d=2;d<=8;d+=2){const x=330-d*14;s+=`<line x1="${x}" y1="376" x2="${x}" y2="384" style="stroke:var(--ink)"/>`+T(x,398,d+' cm',{s:9,c:'var(--mut)'})}
  const sx=330-S.d*14;s+=`<rect x="${sx-8}" y="318" width="16" height="58" style="fill:var(--soft);stroke:var(--ink);stroke-width:1.5"/>`;if(S.src==='sup')s+=`<circle cx="${sx}" cy="312" r="9" style="fill:#e8c34a;stroke:var(--ink);stroke-width:1.5"/>`+T(sx,292,M?'':'',{s:10});
  if(S.scr)s+=`<rect x="${(sx+330)/2-5}" y="290" width="10" height="86" style="fill:${SCR[S.scr].c};stroke:var(--ink);stroke-width:1.2"/>`;
  s+=`<rect x="330" y="300" width="120" height="24" rx="12" style="fill:#d5dae2;stroke:var(--ink);stroke-width:1.6"/><rect x="326" y="302" width="8" height="20" rx="2" style="fill:#8c939d"/><line x1="450" y1="312" x2="500" y2="200" style="stroke:var(--ink);stroke-width:1.6"/>`+T(390,292,'tube Geiger-Müller',{s:10,c:'var(--mut)'});
  if(S.run&&S.src==='sup'&&Math.random()<.7)s+=`<circle cx="${sx+8+Math.random()*60}" cy="${312+(Math.random()-.5)*10}" r="2" style="fill:var(--energie)"/>`;
  /* compteur */
  s+=`<rect x="400" y="110" width="180" height="100" rx="12" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/><rect x="412" y="122" width="156" height="50" rx="6" style="fill:var(--card);stroke:var(--ink);stroke-width:1.5"/>`+T(560,156,S.N==null?'—':String(S.N),{s:24,b:1,a:'end'})+T(490,190,S.run?'comptage… '+Math.min(60,Math.round(S.run))+' s':'compteur · durée 60 s',{s:11,c:'var(--mut)'});
  /* écrans */
  Object.keys(SCR).forEach((k,i)=>{if(S.scr===k)return;const x=385+i*62;s+=`<rect x="${x}" y="330" width="40" height="54" style="fill:${SCR[k].c};stroke:var(--ink);stroke-width:1.2"/>`+T(x+20,398,{pap:'papier',al:'alu',pb:'plomb'}[k],{s:10,c:'var(--mut)'})});
  /* tableau */
  return s},
click(o,S,M,E){if(o==='src'&&S.hand!=='pin'&&!S.held){E.err('On ne touche jamais une source radioactive à la main : utilise la pince.','main');return true}
  if(o==='slot'&&!S.hand){const k=S.scr;S.scr=null;E.say('Tu retires la '+SCR[k].n+'.');return true}return false},
use(h,o,S,M,E){if(h===null)return false;
  if(h==='pin'){if(o==='src'){S.held=true;if(S.src==='sup')S.src=null;else S.src=null;return E.say('La source est tenue par la pince. Pose-la sur le support ou range-la dans le château.')}
    if(S.held&&o==='sup'){S.src='sup';S.held=false;S.hand=null;return E.ok('Source posée sur le support, face au tube Geiger.')}
    if(S.held&&o==='chat'){S.src='chat';S.held=false;S.hand=null;return E.ok('Source rangée dans le château de plomb.')}return E.say('La pince sert à manipuler la source.')}
  if(SCR[h]){if(o==='sup'||o==='slot'){if(S.scr)return E.say('Retire d’abord l’écran déjà en place.');S.scr=h;S.hand=null;return E.say('Écran ('+SCR[h].n+') placé entre la source et le tube.')}return E.say('L’écran se place entre la source et le tube (clique le support).')}
  return false},
controls(S,M){const C=[{label:'Distance source–tube',items:[{t:'− 2 cm',a:'d-'},{t:'+ 2 cm',a:'d+'}]},{label:'Compteur',items:[{t:'Compter pendant 60 s',a:'count'}]}];
  if(S.tab.length>=3)C.push({label:'Conclusion',items:[{t:'α',a:'ta'},{t:'β⁻',a:'tb'},{t:'γ',a:'tg'},{inp:'n',ph:'taux net n =',u:'coups/s'},{t:'Vérifier n',a:'check'}]});return C},
act(a,S,M,E){if(a==='d-'||a==='d+'){S.d=Math.max(2,Math.min(8,S.d+(a==='d+'?2:-2)));return E.say('Distance source–tube : '+S.d+' cm.')}
  if(a==='count'){if(S.held)return E.say('Pose d’abord la source.');let rate=M.bg;if(S.src==='sup'){const sc=SRC[M.k];let r=sc.range<S.d?0:M.R0*4/(S.d*S.d);if(S.scr)r*=sc.att[S.scr];rate+=r}
    S.N=null;S.run=.01;E.anim('count',3,{done:()=>{S.N=poisson(rate*60);S.run=0;const lab=S.src==='sup'?'source à '+S.d+' cm'+(S.scr?' + '+SCR[S.scr].n:''):'bruit de fond (source rangée)';S.tab.push([lab,S.N]);if(S.tab.length>8)S.tab.shift();if(S.src!=='sup')S.bgN=S.N;else if(!S.scr&&S.d===2)S.N2=S.N;if(S.scr)(S.scrs=S.scrs||{})[S.scr]=1;E.say('Comptage terminé : N = '+S.N+' coups en 60 s.')}});return}
  if(a[0]==='t'&&a.length===2){S.ans.t=a[1];return a[1]===M.k?E.ok('Exact : c’est un rayonnement '+SRC[M.k].n+'.'):E.err('Regarde quels écrans arrêtent le rayonnement : α est arrêté par le papier, β⁻ par l’aluminium, γ seulement atténué par le plomb.','type')}
  if(a==='check'){const v=E.inp('n');if(S.bgN==null||S.N2==null)return E.say('Il te faut le bruit de fond et le comptage à 2 cm sans écran.');const ref=(S.N2-S.bgN)/60;S.ans.n=v;return E.cmp(v,ref,Math.abs(v-ref)<=Math.max(.05*ref,.3))?E.ok('Bon : n = (N − N_bruit)/Δt ≈ '+E.fr(ref,1)+' coups/s.'):E.err('Taux net : n = (N − N_bruit) / Δt, avec Δt = 60 s.','n')}},
tick(dt,S){if(S.run){S.run+=dt*20;return true}return false},
hint(S,M){if(S.bgN==null)return 'Commence par le bruit de fond : source rangée, clique « Compter pendant 60 s ».';if(S.src!=='sup'&&!S.held)return 'Prends la pince, puis la source, puis pose-la sur le support.';
  if(S.N2==null)return 'Compte à 2 cm sans écran.';if(!S.scrs||Object.keys(S.scrs).length<3)return 'Place successivement chaque écran (papier, aluminium, plomb) et compte à chaque fois.';if(!S.ans.t)return 'Conclus : quel écran arrête le rayonnement ?';if(S.src!=='chat')return 'Range la source dans le château de plomb avec la pince.';return 'Calcule n = (N − N_bruit)/60 et clique « Terminer ».'},
bilan(S,M,E){const ref=S.N2!=null&&S.bgN!=null?(S.N2-S.bgN)/60:null;
  return{items:[[S.bgN!=null,'Bruit de fond mesuré'],[!E.has('main'),'Source manipulée uniquement avec la pince'],[S.N2!=null,'Comptage à 2 cm sans écran'],[S.scrs&&Object.keys(S.scrs).length>=3,'Effet des trois écrans testé'],[S.ans.t===M.k,'Rayonnement identifié','source : '+SRC[M.k].iso+' ('+SRC[M.k].n+')'],[ref!=null&&S.ans.n!=null&&Math.abs(S.ans.n-ref)<=Math.max(.05*ref,.3),'Taux de comptage net',ref!=null?'n ≈ '+E.fr(ref,1)+' coups/s':''],[S.src==='chat'&&!S.held,'Source rangée dans le château en fin de séance']],
    html:'<p class="small">Le comptage est aléatoire : deux mesures identiques ne donnent jamais exactement le même nombre.</p>'}},
demo:[['a','count'],['c','pin'],['c','src'],['c','sup'],['a','count'],['c','pap'],['c','sup'],['a','count'],['c','slot'],['c','al'],['c','sup'],['a','count'],['c','slot'],['c','pb'],['c','sup'],['a','count'],['c','slot'],['f',(S,M,B)=>B.act('t'+M.k)],['i','n',(S)=>String(((S.N2-S.bgN)/60).toFixed(2)).replace('.',',')],['a','check'],['c','pin'],['c','src'],['c','chat']]};
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
{/* Terminale ch04 : TP 5 du professeur, décroissance de la mousse de bière (modèle de la décroissance radioactive) */
//@include tpkit.js
ADD('mousse','Décroissance de la mousse de bière',{title:'Modéliser la décroissance de la mousse de bière',kick:'Paillasse virtuelle · éprouvette et chronomètre',
views:[{id:'graph',t:()=>'📈 ln h = f(t)',empty:'Note au moins 4 mesures.',draw:S=>S.pts.length<4?'':plot(80,40,440,290,[0,300],[0,2.5],[{pts:S.pts.map(p=>[p[0],Math.log(p[1])]),dots:1,c:'var(--matiere)'}],'t (s)','ln(h / 1 cm)',{tx:[0,60,120,180,240,300],ty:[0,.5,1,1.5,2,2.5]}).svg}],
mission(){return{h0:PICK([8,10,12]),tau:PICK([90,110,130])}},init(){return{t:0,pts:[],ans:null}},
missionHTML:M=>`<p><b>Mission :</b> la hauteur h de mousse dans une éprouvette diminue au cours du temps. Relève h toutes les 30 s, trace ln h = f(t) et vérifie que la décroissance est exponentielle comme celle des noyaux radioactifs. Déduis-en le « temps de demi-vie » t<sub>1/2</sub> de la mousse.</p>`,
objs(){return[]},
draw(S,M){const h=M.h0*Math.exp(-S.t/M.tau);return`<rect x="200" y="60" width="80" height="260" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/><rect x="202" y="240" width="76" height="78" style="fill:#e0a640"/><rect x="202" y="${240-h*12}" width="76" height="${h*12}" style="fill:#fffaf0;stroke:#ddd"/>`+T(240,345,'t = '+S.t+' s · h = '+fr(h,1)+' cm',{s:14,b:1})+LOG(S.pts.map(p=>p[0]+' s : '+fr(p[1],1)+' cm'),400,60,10)},
controls(){return[{label:'Mesure',items:[{t:'Noter h',a:'note'},{t:'Attendre 30 s',a:'w'}]},{label:'Résultat',items:[{inp:'t12',ph:'t½ =',u:'s'},{t:'Valider',a:'t'}]}]},
act(a,S,M,E){if(a==='w'){S.t=Math.min(300,S.t+30);return true}if(a==='note'){const h=Math.round(M.h0*Math.exp(-S.t/M.tau)*10)/10;S.pts=S.pts.filter(p=>p[0]!==S.t);S.pts.push([S.t,h]);return true}
 if(a==='t'){if(S.pts.length<5)return E.err('Fais au moins cinq relevés.','peu');const v=E.inp('t12'),r=M.tau*Math.log(2);S.ans=v;if(!E.cmp(v,r,Math.abs(v-r)<=r*.08))return E.err('ln h = ln h₀ − t/τ : la pente vaut −1/τ et t½ = τ × ln 2.','t');return E.ok('t½ ≈ '+fr(r,0)+' s : comme pour un échantillon radioactif, la moitié de la mousse disparaît en une durée constante.')}},
hint(){return 'Si ln h est une fonction affine du temps, la décroissance est exponentielle.'},
bilan(S,M,E){const r=M.tau*Math.log(2);return{items:[[S.pts.length>=5,'Relevés réguliers'],[S.ans!=null&&Math.abs(S.ans-r)<=r*.08,'Temps de demi-vie',fr(r,0)+' s']]}},
demo:[...Array(7).fill(0).map(()=>[['a','note'],['a','w']]).flat(),['i','t12',(S,M)=>fr(M.tau*Math.log(2),1)],['a','t']]});
}
