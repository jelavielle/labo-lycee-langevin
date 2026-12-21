{/* Seconde ch10 : paillasses tirées des TP 21 et 22 du professeur */
//@include tpkit.js
/* TP21 : lois en électricité */
ADD('lois','Loi des nœuds et loi des mailles',{title:'Vérifier la loi des nœuds et la loi des mailles',kick:'Paillasse virtuelle · ampèremètre et voltmètre',
mission(){const E0=PICK([6,9,12]),R1=PICK([100,150,220]),R2=PICK([330,470]),R3=PICK([220,330]);const Rp=R2*R3/(R2+R3),I=E0/(R1+Rp),U2=I*Rp;return{E0,R1,R2,R3,I,U1:I*R1,U2,I2:U2/R2,I3:U2/R3}},init(){return{m:{},ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> le générateur (E = ${M.E0} V) alimente R₁ en série avec R₂ et R₃ en dérivation. Mesure les intensités I, I₂, I₃ et les tensions U<sub>G</sub>, U₁, U₂, puis vérifie les deux lois.</p>`,
objs(){return[]},
draw(S,M){const k=(x,y,l)=>`<rect x="${x-30}" y="${y-12}" width="60" height="24" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/>`+T(x,y+5,l,{s:13,b:1});let s=`<path d="M80 80 H300 M300 80 H480 V140 M480 140 V260 H80 V80" style="fill:none;stroke:var(--ink);stroke-width:2"/><path d="M380 140 H580 V240 H380 Z" style="fill:none;stroke:var(--ink);stroke-width:2"/>`;
 s+=`<circle cx="80" cy="170" r="22" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/>`+T(80,176,'G',{s:14,b:1})+k(220,80,'R₁')+k(380,190,'R₂')+k(580,190,'R₃');
 const L={I:'I',I2:'I₂',I3:'I₃',UG:'U_G',U1:'U₁',U2:'U₂'};return s+T(300,330,Object.keys(S.m).map(x=>L[x]+' = '+S.m[x]).join('   '),{s:13,b:1})},
controls(){return[{label:'Ampèremètre en série avec…',items:[{t:'le générateur (I)',a:'I'},{t:'R₂ (I₂)',a:'I2'},{t:'R₃ (I₃)',a:'I3'}]},{label:'Voltmètre en dérivation sur…',items:[{t:'le générateur',a:'UG'},{t:'R₁',a:'U1'},{t:'R₂',a:'U2'}]},{label:'Les lois',items:[{inp:'n',ph:'I₂ + I₃ =',u:'mA'},{t:'Vérifier la loi des nœuds',a:'noeud'},{inp:'u',ph:'U₁ + U₂ =',u:'V'},{t:'Vérifier la loi des mailles',a:'maille'}]}]},
act(a,S,M,E){const v={I:[M.I*1000,'mA',1],I2:[M.I2*1000,'mA',1],I3:[M.I3*1000,'mA',1],UG:[M.E0,'V',2],U1:[M.U1,'V',2],U2:[M.U2,'V',2]};if(v[a]){S.m[a]=fr(v[a][0],v[a][2])+' '+v[a][1];return true}
 if(a==='noeud'){if(!S.m.I||!S.m.I2||!S.m.I3)return E.say('Mesure d’abord I, I₂ et I₃.');const x=E.inp('n');if(!E.cmp(x,M.I*1000,Math.abs(x-M.I*1000)<=.3))return E.err('Additionne I₂ et I₃ (en mA).','n');S.ans.n=1;return E.ok('I₂ + I₃ = I : loi des nœuds vérifiée.')}
 if(a==='maille'){if(!S.m.UG||!S.m.U1||!S.m.U2)return E.say('Mesure d’abord U_G, U₁ et U₂.');const x=E.inp('u');if(!E.cmp(x,M.E0,Math.abs(x-M.E0)<=.05))return E.err('Additionne U₁ et U₂.','u');S.ans.u=1;return E.ok('U₁ + U₂ = U_G : loi des mailles vérifiée.')}},
hint(){return 'Ampèremètre en série, voltmètre en dérivation.'},
bilan(S,M,E){return{items:[[Object.keys(S.m).length===6,'Six grandeurs mesurées'],[!!S.ans.n,'Loi des nœuds'],[!!S.ans.u,'Loi des mailles']]}},
demo:[['a','I'],['a','I2'],['a','I3'],['a','UG'],['a','U1'],['a','U2'],['i','n',(S,M)=>fr(M.I*1000,2)],['a','noeud'],['i','u',(S,M)=>fr(M.E0,2)],['a','maille']]});

/* TP22 : la thermistance */
const RT=t=>10000*Math.exp(3900*(1/(t+273.15)-1/298.15));
ADD('thermistance','Étalonner une thermistance',{title:'Étalonner une thermistance pour mesurer une température',kick:'Paillasse virtuelle · bain thermostaté et ohmmètre',
views:[{id:'graph',t:()=>'📈 R = f(θ)',empty:'Note au moins 3 mesures.',draw:S=>S.pts.length<3?'':plot(80,40,440,290,[0,80],[0,35],[{pts:S.pts.map(p=>[p[0],p[1]/1000]),dots:0,c:'var(--energie)'},{pts:S.pts.map(p=>[p[0],p[1]/1000]),dots:1,c:'var(--energie)'}],'θ (°C)','R (kΩ)',{tx:[0,20,40,60,80],ty:[0,5,10,15,20,25,30,35]}).svg}],
mission(){return{tx:PICK([32,37,45,55])}},init(){return{th:10,pts:[],ans:null}},
missionHTML:M=>`<p><b>Mission :</b> plonge la thermistance dans un bain dont tu règles la température, relève sa résistance et trace la courbe d’étalonnage R = f(θ). Plonge-la ensuite dans le liquide inconnu et déduis sa température.</p>`,
objs(){return[]},
draw(S,M){return BECH(110,130,180,170,'#e7f0fb',.7,'bain')+THERMO(240,70,200,S.th,0,90)+`<rect x="330" y="130" width="160" height="80" rx="8" style="fill:#333"/>`+T(410,178,fr(RT(S.th)/1000,2)+' kΩ',{s:18,b:1,c:'#7fffb0'})+T(410,232,'ohmmètre',{s:12})+LOG(S.pts.map(p=>fr(p[0],0)+' °C : '+fr(p[1]/1000,2)+' kΩ'),470,260,4)},
controls(S){return[{label:'Bain',items:[{t:'+ 10 °C',a:'p'},{t:'− 10 °C',a:'m'},{t:'Noter (θ ; R)',a:'note'}]},{label:'Liquide inconnu',items:[{t:'Mesurer R dans le liquide',a:'x'},{inp:'tx',ph:'θ =',u:'°C'},{t:'Valider',a:'tx'}]}]},
act(a,S,M,E){if(a==='p'){S.th=Math.min(80,S.th+10);return true}if(a==='m'){S.th=Math.max(0,S.th-10);return true}if(a==='note'){S.pts.push([S.th,RT(S.th)]);S.pts.sort((x,y)=>x[0]-y[0]);return true}
 if(a==='x'){if(S.pts.length<5)return E.err('Termine d’abord la courbe d’étalonnage (au moins 5 points).','peu');S.rx=RT(M.tx);return E.say('Dans le liquide inconnu : R = '+fr(S.rx/1000,2)+' kΩ. Lis la température sur ta courbe.')}
 if(a==='tx'){if(!S.rx)return E.say('Mesure d’abord R dans le liquide.');const v=E.inp('tx');S.ans=v;if(!E.cmp(v,M.tx,Math.abs(v-M.tx)<=3))return E.err('Place R sur l’axe vertical et lis l’abscisse du point de la courbe.','tx');return E.ok('θ ≈ '+M.tx+' °C : la résistance de la thermistance diminue quand la température augmente (CTN).')}},
hint(){return 'Fais varier la température du bain de 10 °C en 10 °C.'},
bilan(S,M,E){return{items:[[S.pts.length>=5,'Courbe d’étalonnage tracée'],[S.ans!=null&&Math.abs(S.ans-M.tx)<=3,'Température déduite',M.tx+' °C']]}},
demo:[['a','note'],['a','p'],['a','note'],['a','p'],['a','note'],['a','p'],['a','note'],['a','p'],['a','note'],['a','p'],['a','note'],['a','x'],['i','tx',(S,M)=>String(M.tx)],['a','tx']]});
}
