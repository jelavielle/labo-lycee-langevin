{/* Première ch16 : puissance et rendement d'un moteur */
//@include tpkit.js
ADD('moteur','Rendement d’un moteur',{title:'Mesurer le rendement d’un petit moteur',kick:'Paillasse virtuelle · moteur qui soulève une masse',
mission(){return{m:PICK([.1,.2,.3]),h:.5,eta:RND(.25,.45,2),U:PICK([6,9,12])}},init(){return{run:false,t:null,I:null,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un moteur alimenté sous U = ${M.U} V soulève une masse m = ${fr(M.m*1000,0)} g de h = 50 cm. Mesure l’intensité I et la durée Δt de la montée, puis calcule la puissance électrique reçue, la puissance mécanique utile et le rendement.</p><p class="small">P<sub>élec</sub> = U × I ; P<sub>méca</sub> = m × g × h ÷ Δt ; g = 9,81 N/kg</p>`,
objs(){return[]},
I(M){return M.m*9.81*M.h/(M.eta*M.U*2.5)},
draw(S,M){const y=S.run?120:300;return`<rect x="380" y="60" width="90" height="60" rx="8" style="fill:#666"/>`+T(425,95,'M',{s:18,b:1,c:'#fff'})+`<line x1="425" y1="120" x2="425" y2="${y}" style="stroke:var(--ink)"/><rect x="405" y="${y}" width="40" height="40" style="fill:#c9a24a"/>`+T(425,y+26,fr(M.m*1000,0)+' g',{s:12,b:1})+`<rect x="80" y="80" width="160" height="60" rx="8" style="fill:#333"/>`+T(160,118,S.I!=null?fr(S.I,3)+' A':'— A',{s:18,b:1,c:'#7fffb0'})+T(160,170,S.t!=null?'Δt = '+fr(S.t,2)+' s':'chronomètre : —',{s:15,b:1})},
controls(){return[{label:'Mesures',items:[{t:'Lancer la montée',a:'go'}]},{label:'Calculs',items:[{inp:'pe',ph:'P élec =',u:'W'},{inp:'pm',ph:'P méca =',u:'W'},{inp:'eta',ph:'η =',u:'%'},{t:'Valider',a:'ok'}]}]},
act(a,S,M,E){if(a==='go'){S.run=true;S.I=DEF_M.I(M);S.t=2.5;return E.say('Montée terminée : I = '+fr(S.I,3)+' A ; Δt = 2,50 s.')}
 if(a==='ok'){if(!S.run)return E.say('Fais d’abord la mesure.');const pe=M.U*S.I,pm=M.m*9.81*M.h/S.t,e=pm/pe*100;const x=E.inp('pe'),y=E.inp('pm'),z=E.inp('eta');S.ans={x,y,z};
  if(!E.cmp(x,pe,Math.abs(x-pe)<=pe*.03))return E.err('P élec = U × I.','pe');if(!E.cmp(y,pm,Math.abs(y-pm)<=pm*.03))return E.err('P méca = m × g × h ÷ Δt, en unités SI.','pm');if(!E.cmp(z,e,Math.abs(z-e)<=1.5))return E.err('η = P méca ÷ P élec × 100.','eta');S.ans.ok=1;return E.ok('η = '+fr(e,0)+' % : le reste est dissipé par effet Joule et frottements.')}},
hint(){return 'Commence par P élec = U × I.'},
bilan(S,M,E){return{items:[[S.run,'Mesures réalisées'],[!!S.ans.ok,'Puissances et rendement',fr(M.eta*100,0)+' %']]}},
demo:[['a','go'],['f',(S,M,B)=>{const pe=M.U*S.I,pm=M.m*9.81*M.h/S.t;B.input('pe',fr(pe,3));B.input('pm',fr(pm,4));B.input('eta',fr(pm/pe*100,2));B.act('ok')}]]});
const DEF_M=window.CHAP.tabs.find(t=>t.id==='moteur').def;
}
