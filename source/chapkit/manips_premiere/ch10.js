//@include manips/ch06.js
{/* Première ch10 : TP 13 du professeur, variation de vitesse et forces */
//@include tpkit.js
ADD('deltav','Variation de vitesse et forces',{title:'Relier la variation de vitesse à la somme des forces',kick:'Paillasse virtuelle · chronophotographie d’une chute',
mission(){return{m:PICK([.05,.1,.2]),tau:.04,i:PICK([3,4,5])}},init(){return{ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> une balle de masse m = ${fr(M.m*1000,0)} g tombe en chute libre ; les positions sont relevées toutes les τ = 40 ms. Calcule v<sub>${M.i-1}</sub> et v<sub>${M.i+1}</sub>, puis Δv = v<sub>${M.i+1}</sub> − v<sub>${M.i-1}</sub>. Compare m × Δv ÷ Δt à la valeur du poids P = m × g.</p>`,
objs(){return[]},
draw(S,M){const y=k=>.5*9.81*(k*M.tau)**2+.3*k*M.tau;let s='';for(let k=0;k<=8;k++){const Y=40+y(k)*600;s+=`<circle cx="220" cy="${Y}" r="7" style="fill:${Math.abs(k-M.i)<=2&&k!==M.i?'var(--acc)':'var(--mouvement)'}"/>`+T(250,Y+5,'M'+k+' : y = '+fr(y(k)*100,1)+' cm',{s:12,a:'start'})}return s},
controls(){return[{label:'Vitesses',items:[{inp:'v1',ph:'v'+'₋ =',u:'m/s'},{inp:'v2',ph:'v₊ =',u:'m/s'},{t:'Valider les vitesses',a:'v'}]},{label:'Comparer',items:[{inp:'f',ph:'m·Δv/Δt =',u:'N'},{t:'Valider',a:'f'}]}]},
act(a,S,M,E){const y=k=>.5*9.81*(k*M.tau)**2+.3*k*M.tau,vv=k=>(y(k+1)-y(k-1))/(2*M.tau);const v1=vv(M.i-1),v2=vv(M.i+1);
 if(a==='v'){const x1=E.inp('v1'),x2=E.inp('v2');if(!E.cmp(x1,v1,Math.abs(x1-v1)<=.03)||!E.cmp(x2,v2,Math.abs(x2-v2)<=.03))return E.err('v_k = M(k−1)M(k+1) ÷ (2τ), avec les positions de part et d’autre du point.','v');S.ans.v=1;return E.ok('Δv = '+fr(v2-v1,2)+' m/s pendant Δt = 2τ = 0,080 s.')}
 if(a==='f'){if(!S.ans.v)return E.say('Calcule d’abord les deux vitesses.');const r=M.m*(v2-v1)/(2*M.tau),x=E.inp('f');S.ans.f=x;if(!E.cmp(x,r,Math.abs(x-r)<=r*.05))return E.err('m × Δv ÷ Δt, avec m en kg et Δt = 2τ.','f');return E.ok('m·Δv/Δt = '+fr(r,2)+' N ≈ P = '+fr(M.m*9.81,2)+' N : la variation de vitesse a la direction et le sens de la somme des forces.')}},
hint(S,M){return 'Pour v_'+(M.i-1)+', utilise M'+(M.i-2)+' et M'+M.i+'.'},
bilan(S,M,E){return{items:[[!!S.ans.v,'Vitesses calculées'],[S.ans.f!=null&&!E.has('f'),'Lien Δv⃗ et ΣF⃗','m·Δv/Δt ≈ m·g']]}},
demo:[['f',(S,M,B)=>{const y=k=>.5*9.81*(k*M.tau)**2+.3*k*M.tau,vv=k=>(y(k+1)-y(k-1))/(2*M.tau);B.input('v1',fr(vv(M.i-1),3));B.input('v2',fr(vv(M.i+1),3));B.act('v');B.input('f',fr(M.m*(vv(M.i+1)-vv(M.i-1))/(2*M.tau),3));B.act('f')}]]});
}
