{/* Première ch05 : énergie d'un photon, LED et constante de Planck */
//@include tpkit.js
const LED=[['rouge',630],['orange',600],['jaune',590],['vert',525],['bleu',470]];
ADD('led','Constante de Planck avec des LED',{title:'Estimer la constante de Planck avec des LED',kick:'Paillasse virtuelle · générateur réglable et LED',
views:[{id:'graph',t:()=>'📈 E = f(1/λ)',empty:'Note au moins 3 LED.',draw:S=>S.pts.length<3?'':plot(80,40,440,290,[0,2.4],[0,4.5e-19*1e19],[{pts:S.pts.map(p=>[p[0],p[1]*1e19]),dots:1,c:'var(--ondes)'}],'1/λ (×10⁶ m⁻¹)','E (×10⁻¹⁹ J)',{tx:[0,.5,1,1.5,2],ty:[0,1,2,3,4]}).svg}],
mission(){return{}},init(){return{i:0,U:0,pts:[],ans:null}},
missionHTML:()=>`<p><b>Mission :</b> une LED ne s’allume que si la tension dépasse une tension seuil U<sub>s</sub>. L’énergie d’un photon émis vaut alors E = e × U<sub>s</sub> (e = 1,60 × 10⁻¹⁹ C). Pour chaque LED, augmente la tension jusqu’à ce qu’elle s’allume, note U<sub>s</sub>, trace E = f(1/λ) et déduis-en h = pente ÷ c (c = 3,00 × 10⁸ m/s).</p>`,
objs(){return[]},
draw(S){const l=LED[S.i],us=1240/l[1];const on=S.U>=us-.02;let s=`<circle cx="200" cy="170" r="40" style="fill:${on?`hsl(${l[1]>600?10+(630-l[1]):l[1]>560?55:l[1]>500?120:220},90%,55%)`:'#ddd'};stroke:var(--ink)"/>`+T(200,240,'LED '+l[0]+' (λ = '+l[1]+' nm)',{s:14,b:1})+`<rect x="120" y="270" width="160" height="50" rx="6" style="fill:#333"/>`+T(200,302,fr(S.U,2)+' V',{s:18,b:1,c:'#7fffb0'});
 return s+LOG(S.pts.map(p=>LED.find(x=>Math.abs(1000/x[1]-p[0])<1e-6)[0]+' : U = '+fr(p[1]/1.6e-19,2)+' V'),400,60,6)},
controls(){return[{label:'LED',items:LED.map((l,i)=>({t:l[0],a:'l'+i}))},{label:'Tension',items:[{t:'+ 0,1 V',a:'u1'},{t:'+ 0,01 V',a:'u01'},{t:'Remettre à 0',a:'u0'},{t:'Noter U seuil',a:'note'}]},{label:'Résultat',items:[{inp:'h',ph:'h =',u:'J·s'},{t:'Valider',a:'h'}]}]},
act(a,S,M,E){if(a[0]==='l'){S.i=+a.slice(1);S.U=0;return true}if(a==='u1'){S.U+=.1;return true}if(a==='u01'){S.U+=.01;return true}if(a==='u0'){S.U=0;return true}
 const us=1240/LED[S.i][1];if(a==='note'){if(S.U<us-.02)return E.say('La LED est éteinte : augmente la tension.');if(S.U>us+.06)return E.err('Tu as dépassé le seuil : redescends à 0 et augmente doucement (0,01 V) pour repérer l’allumage.','seuil');const x=1000/LED[S.i][1];S.pts=S.pts.filter(p=>p[0]!==x);S.pts.push([x,S.U*1.6e-19]);return E.say('U seuil ≈ '+fr(S.U,2)+' V.')}
 if(a==='h'){if(S.pts.length<3)return E.err('Mesure au moins trois LED.','peu');const v=E.inp('h');S.ans=v;if(!E.cmp(v,6.6e-34,v>6.1e-34&&v<7.1e-34))return E.err('Pente = E ÷ (1/λ) = h × c : divise la pente par c. Attention aux puissances de 10.','h');return E.ok('h ≈ 6,6 × 10⁻³⁴ J·s : E = h × c ÷ λ.')}},
hint(){return 'Approche le seuil avec des pas de 0,1 V puis de 0,01 V.'},
bilan(S,M,E){return{items:[[S.pts.length>=3,'Plusieurs LED étudiées'],[S.ans!=null&&S.ans>6.1e-34&&S.ans<7.1e-34,'Constante de Planck','h ≈ 6,6 × 10⁻³⁴ J·s']]}},
demo:[0,2,4].map(i=>[['a','l'+i],['f',(S,M,B)=>{const us=1240/LED[i][1];S.U=Math.floor(us*10)/10;while(S.U<us-.02)S.U+=.01;B.act('note')}]]).flat().concat([['i','h','6,62e-34'],['a','h']])});
}
