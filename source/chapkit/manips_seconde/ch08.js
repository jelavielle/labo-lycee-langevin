{/* Seconde ch08 : paillasses tirées des TP 15 à 17 du professeur */
//@include tpkit.js
/* TP15 : la nature du son */
ADD('cloche','Le son dans le vide',{title:'Le son peut-il se propager dans le vide ?',kick:'Paillasse virtuelle · cloche à vide',
mission(){return{}},init(){return{p:1013,on:false,lv:[],ans:null}},
missionHTML:()=>`<p><b>Mission :</b> un réveil qui sonne est placé sous une cloche reliée à une pompe à vide. Fais le vide progressivement en relevant le niveau sonore perçu, puis laisse rentrer l’air. Conclus.</p>`,
objs(){return[]},
draw(S){const dB=S.on?Math.round(20+50*S.p/1013):0;let s=`<path d="M170 300 L170 140 Q300 40 430 140 L430 300 Z" style="fill:#eef6fc;opacity:.7;stroke:var(--ink);stroke-width:2"/><rect x="140" y="300" width="320" height="14" style="fill:#777"/><circle cx="300" cy="250" r="34" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/>`+T(300,256,'⏰',{s:24});
 if(S.on&&S.p>50)for(let k=1;k<=3;k++)s+=`<path d="M${345+k*18} ${230-k*6} q10 20 0 40" style="fill:none;stroke:var(--ondes);stroke-width:2;opacity:${S.p/1013}"/>`;
 s+=`<line x1="460" y1="307" x2="530" y2="307" style="stroke:#777;stroke-width:5"/>`+BOX(500,250,90,50,'pompe');return s+T(300,40,'pression : '+S.p+' hPa · sonomètre : '+(S.on?dB+' dB':'—'),{s:14,b:1})+LOG(S.lv,40,80,6)},
controls(){return[{label:'Réveil',items:[{t:'Faire sonner',a:'on'}]},{label:'Pompe',items:[{t:'Pomper (retirer de l’air)',a:'pump'},{t:'Laisser rentrer l’air',a:'air'},{t:'Noter le niveau sonore',a:'note'}]},{label:'Conclusion',items:[{t:'Le son a besoin d’un milieu matériel',a:'c1'},{t:'Le son se propage dans le vide',a:'c2'}]}]},
act(a,S,M,E){if(a==='on'){S.on=true;return true}if(a==='pump'){S.p=Math.max(5,Math.round(S.p*.35));return true}if(a==='air'){S.p=1013;return true}
 if(a==='note'){if(!S.on)return E.say('Fais d’abord sonner le réveil.');S.lv.push(S.p+' hPa : '+Math.round(20+50*S.p/1013)+' dB');return true}
 if(a==='c1'||a==='c2'){if(S.lv.length<3||!S.lv.some(x=>parseInt(x)<50))return E.err('Fais plusieurs relevés, jusqu’à une pression très faible.','peu');S.ans=a;if(a==='c2')return E.err('Quand il n’y a presque plus d’air, on n’entend presque plus rien.','c');return E.ok('Le son est une vibration qui se propage de proche en proche dans un milieu matériel : pas de son dans le vide.')}},
hint(){return 'Pompe plusieurs fois en notant le niveau sonore à chaque fois.'},
bilan(S,M,E){return{items:[[S.lv.length>=3,'Relevés à différentes pressions'],[S.ans==='c1','Conclusion','un milieu matériel est nécessaire']]}},
demo:[['a','on'],['a','note'],['a','pump'],['a','note'],['a','pump'],['a','note'],['a','pump'],['a','note'],['a','c1']]});

/* TP17 : mesure de la vitesse du son */
ADD('vson','Mesurer la vitesse du son',{title:'Mesurer la vitesse du son dans l’air',kick:'Paillasse virtuelle · deux microphones et oscilloscope',
views:[{id:'graph',t:()=>'📈 d = f(Δt)',empty:'Fais au moins 3 mesures.',draw:S=>S.pts.length<3?'':plot(80,40,440,290,[0,6],[0,2],[{pts:S.pts,dots:1,c:'var(--ondes)'}],'Δt (ms)','d (m)',{tx:[0,1,2,3,4,5,6],ty:[0,.5,1,1.5,2]}).svg}],
mission(){return{v:PICK([340,343,346])}},init(){return{d:.5,pts:[],ans:null}},
missionHTML:()=>`<p><b>Mission :</b> deux micros sont alignés avec une source qui émet un clap. L’oscilloscope mesure le retard Δt entre les deux signaux. Fais varier la distance d entre les micros, relève Δt, trace d = f(Δt) et déduis-en la vitesse du son.</p>`,
objs(){return[]},
draw(S,M){const dt=S.d/M.v*1000;const X=d=>120+d*200;let s=`<circle cx="60" cy="120" r="18" style="fill:var(--card);stroke:var(--ink)"/>`+T(60,126,'🔊',{s:16})+`<rect x="${X(0)-6}" y="105" width="12" height="30" style="fill:#333"/><rect x="${X(S.d)-6}" y="105" width="12" height="30" style="fill:#333"/>`+T(X(S.d/2),160,'d = '+fr(S.d,2)+' m',{s:14,b:1});
 s+=`<rect x="60" y="200" width="420" height="130" style="fill:#0d1a12"/>`;const sig=(off,y,c)=>{let p='';for(let i=0;i<=200;i++){const t=i/200*8,u=t-off;p+=(i?'L':'M')+(60+i*2.1)+' '+(y-(u>0&&u<1.5?18*Math.sin(u*14)*Math.exp(-u*2):0))}return`<path d="${p}" style="fill:none;stroke:${c};stroke-width:2"/>`};
 return s+sig(1,240,'#ffd23f')+sig(1+dt,295,'#4fd1ff')+T(270,348,'base de temps : 1 ms/div · Δt = '+fr(dt,2)+' ms',{s:13,b:1})+LOG(S.pts.map(p=>fr(p[1],2)+' m : '+fr(p[0],2)+' ms'),500,60,8)},
controls(){return[{label:'Distance',items:[{t:'+ 0,25 m',a:'p'},{t:'− 0,25 m',a:'m'},{t:'Clap et noter Δt',a:'note'}]},{label:'Résultat',items:[{inp:'v',ph:'v =',u:'m/s'},{t:'Valider',a:'v'}]}]},
act(a,S,M,E){if(a==='p'){S.d=Math.min(2,S.d+.25);return true}if(a==='m'){S.d=Math.max(.25,S.d-.25);return true}
 if(a==='note'){S.pts.push([Math.round(S.d/M.v*1e5)/100,S.d]);return true}
 if(a==='v'){if(S.pts.length<3)return E.err('Fais au moins trois mesures pour tracer une droite.','peu');const v=E.inp('v');S.ans=v;if(!E.cmp(v,M.v,Math.abs(v-M.v)<=6))return E.err('La pente de d = f(Δt) est la vitesse : attention, Δt est en ms.','v');return E.ok('v ≈ '+M.v+' m/s dans l’air à 20 °C.')}},
hint(){return 'v = d ÷ Δt : convertis Δt en secondes.'},
bilan(S,M,E){return{items:[[S.pts.length>=3,'Plusieurs distances testées'],[S.ans!=null&&Math.abs(S.ans-M.v)<=6,'Vitesse du son',M.v+' m/s']]}},
demo:[['a','note'],['a','p'],['a','note'],['a','p'],['a','p'],['a','note'],['i','v',(S,M)=>String(M.v)],['a','v']]});

/* TP16 : produire un son avec Arduino */
const NT=[['la₃',440],['do₄',523],['mi₄',659],['sol₃',392]];
ADD('arduino','Produire un son avec Arduino',{title:'Programmer la fréquence d’un son',kick:'Paillasse virtuelle · carte Arduino et haut-parleur',
mission(){return{n:PICK(NT)}},init(){return{f:0,up:false,T:null,ok:false}},
missionHTML:M=>`<p><b>Mission :</b> la fonction <code>tone(8, f)</code> fait vibrer le haut-parleur à la fréquence f (en Hz). Écris le programme qui joue la note <b>${M.n[0]}</b> (f = ${M.n[1]} Hz), téléverse-le, puis mesure la période du signal à l’oscilloscope pour vérifier.</p>`,
objs(){return[]},
draw(S,M){let s=`<rect x="40" y="60" width="240" height="120" rx="8" style="fill:#1b2b44"/>`+T(160,95,'void loop() {',{s:13,c:'#cde',a:'middle'})+T(160,125,'tone(8, '+(S.f||'?')+');',{s:15,b:1,c:'#ffd23f'})+T(160,155,'}',{s:13,c:'#cde'});
 s+=`<rect x="320" y="60" width="240" height="150" style="fill:#0d1a12"/>`;if(S.up&&S.f){let p='';const per=1000/S.f;for(let i=0;i<=240;i++){const t=i/240*5;p+=(i?'L':'M')+(320+i)+' '+(135-40*Math.sign(Math.sin(2*Math.PI*t/per)))}s+=`<path d="${p}" style="fill:none;stroke:#4fd1ff;stroke-width:2"/>`}
 return s+T(440,232,'0,5 ms/div',{s:12,c:'var(--mut)'})+T(300,300,S.up?'♪ le haut-parleur joue '+(S.f?S.f+' Hz':'rien'):'programme non téléversé',{s:15,b:1})},
controls(){return[{label:'Programme',items:[{inp:'f',ph:'f =',u:'Hz'},{t:'Écrire et téléverser',a:'up'}]},{label:'Vérifier',items:[{inp:'T',ph:'T mesurée =',u:'ms'},{t:'Valider la période',a:'T'}]}]},
act(a,S,M,E){if(a==='up'){const f=E.inp('f');if(!(f>20&&f<20000))return E.say('Écris une fréquence audible (entre 20 Hz et 20 kHz).');S.f=Math.round(f);S.up=true;return S.f===M.n[1]?E.ok('Programme téléversé : on entend la note.'):E.err('Ce n’est pas la note demandée : relis sa fréquence.','f')}
 if(a==='T'){if(!S.up||S.f!==M.n[1])return E.say('Téléverse d’abord le bon programme.');const v=E.inp('T'),r=1000/M.n[1];S.T=v;if(!E.cmp(v,r,Math.abs(v-r)<=.06))return E.err('T = 1 ÷ f, en millisecondes.','T');S.ok=true;return E.ok('T = '+fr(r,2)+' ms : f = 1 ÷ T = '+M.n[1]+' Hz, c’est bien '+M.n[0]+'.')}},
hint(){return 'Plus la fréquence est grande, plus le son est aigu ; T = 1 / f.'},
bilan(S,M,E){return{items:[[S.f===M.n[1],'Programme correct','tone(8, '+M.n[1]+')'],[S.ok,'Période vérifiée',fr(1000/M.n[1],2)+' ms']]}},
demo:[['i','f',(S,M)=>String(M.n[1])],['a','up'],['i','T',(S,M)=>fr(1000/M.n[1],3)],['a','T']]});
}
