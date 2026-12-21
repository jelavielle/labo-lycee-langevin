{/* Première ch09 : TP 11 du professeur, célérité du son */
//@include tpkit.js
ADD('celerite','Mesurer la célérité du son',{title:'Mesurer la célérité du son et son incertitude',kick:'Paillasse virtuelle · salves, deux récepteurs et oscilloscope',
mission(){return{v:PICK([340,343,346]),d:PICK([.5,.6,.8])}},init(){return{L:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> deux récepteurs sont distants de d = ${fr(M.d*100,0)} cm (± 0,5 cm). Un émetteur envoie des salves : mesure le retard Δt plusieurs fois, calcule la célérité moyenne, puis son incertitude-type u(v) = s ÷ √n (s : écart-type des valeurs).</p>`,
objs(){return[]},
draw(S,M){let s=`<rect x="40" y="70" width="40" height="40" rx="6" style="fill:#555"/>`+T(60,130,'émetteur',{s:12})+`<rect x="160" y="80" width="12" height="24" style="fill:#333"/><rect x="${160+M.d*300}" y="80" width="12" height="24" style="fill:#333"/>`+T(166+M.d*150,130,'d = '+fr(M.d*100,0)+' cm',{s:13,b:1});
 return s+LOG(S.L.map((x,i)=>'n°'+(i+1)+' : Δt = '+fr(x*1000,3)+' ms → v = '+fr(M.d/x,0)+' m/s'),330,60,10)},
controls(){return[{label:'Mesure',items:[{t:'Mesurer Δt',a:'m'}]},{label:'Résultat',items:[{inp:'v',ph:'v moyenne =',u:'m/s'},{inp:'u',ph:'u(v) =',u:'m/s'},{t:'Valider',a:'ok'}]}]},
act(a,S,M,E){if(a==='m'){S.L.push(M.d/M.v*(1+(Math.random()-.5)*.03));return true}
 if(a==='ok'){if(S.L.length<5)return E.err('Fais au moins cinq mesures pour une évaluation de type A.','peu');const vs=S.L.map(x=>M.d/x),n=vs.length,mo=vs.reduce((p,q)=>p+q)/n,sd=Math.sqrt(vs.reduce((p,q)=>p+(q-mo)**2,0)/(n-1)),u=sd/Math.sqrt(n);const v=E.inp('v'),uu=E.inp('u');S.ans={v,uu,mo,u};
  if(!E.cmp(v,mo,Math.abs(v-mo)<=1.5))return E.err('Fais la moyenne des célérités calculées.','v');if(!E.cmp(uu,u,Math.abs(uu-u)<=Math.max(.3,u*.25)))return E.err('u(v) = écart-type ÷ √n (calculatrice : σn−1).','u');return E.ok('v = '+fr(mo,0)+' m/s avec u(v) = '+fr(u,1)+' m/s.')}},
hint(){return 'Pour chaque mesure, v = d ÷ Δt.'},
bilan(S,M,E){return{items:[[S.L.length>=5,'Mesures répétées'],[S.ans.v!=null&&Math.abs(S.ans.v-S.ans.mo)<=1.5,'Valeur moyenne'],[S.ans.uu!=null&&Math.abs(S.ans.uu-S.ans.u)<=Math.max(.3,S.ans.u*.25),'Incertitude-type']]}},
demo:[['a','m'],['a','m'],['a','m'],['a','m'],['a','m'],['a','m'],['f',(S,M,B)=>{const vs=S.L.map(x=>M.d/x),n=vs.length,mo=vs.reduce((p,q)=>p+q)/n,sd=Math.sqrt(vs.reduce((p,q)=>p+(q-mo)**2,0)/(n-1));B.input('v',fr(mo,2));B.input('u',fr(sd/Math.sqrt(n),3));B.act('ok')}]]});
}
