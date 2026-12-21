{/* Première ch06 : TP 8 du professeur, relation de conjugaison */
//@include tpkit.js
ADD('conjugaison','Relation de conjugaison',{title:'Vérifier la relation de conjugaison',kick:'Paillasse virtuelle · banc d’optique',
views:[{id:'graph',t:()=>'📈 1/OA′ = f(1/OA)',empty:'Note au moins 3 mesures.',draw:S=>S.pts.length<3?'':plot(80,40,440,290,[-6,0],[0,12],[{pts:S.pts,dots:1,c:'var(--ondes)'}],'1/OA (m⁻¹)','1/OA′ (m⁻¹)',{tx:[-6,-5,-4,-3,-2,-1,0],ty:[0,2,4,6,8,10,12]}).svg}],
mission(){return{f:PICK([.1,.125,.15])}},init(){return{OA:-.3,E:.3,pts:[],ans:null}},
missionHTML:()=>`<p><b>Mission :</b> place l’objet à différentes distances OA de la lentille, cherche l’image nette sur l’écran et relève OA′. Trace 1/OA′ = f(1/OA) : la relation de conjugaison prévoit une droite de pente 1. Déduis-en la vergence C = 1/f′ de la lentille.</p>`,
objs(){return[]},
draw(S,M){const OAp=1/(1/M.f+1/S.OA),net=Math.abs(S.E-OAp)<.004,sc=600,o=280;let s=`<line x1="20" y1="180" x2="580" y2="180" style="stroke:var(--line)"/><line x1="${o}" y1="90" x2="${o}" y2="270" style="stroke:#3a7dbd;stroke-width:3"/>`;
 s+=`<line x1="${o+S.OA*sc}" y1="180" x2="${o+S.OA*sc}" y2="140" style="stroke:#e8743b;stroke-width:4"/>`+T(o+S.OA*sc,128,'objet',{s:13,b:1,c:'#e8743b'})+`<rect x="${Math.min(570,o+S.E*sc)}" y="90" width="8" height="180" style="fill:#555"/>`;
 const g=OAp/S.OA,blur=Math.min(1,Math.abs(S.E-OAp)*25);s+=`<line x1="${Math.min(565,o+S.E*sc)}" y1="180" x2="${Math.min(565,o+S.E*sc)}" y2="${180-40*g}" style="stroke:#e8743b;stroke-width:${4+blur*14};opacity:${1-blur*.8}"/>`;
 return s+T(300,40,'OA = '+fr(S.OA*100,1)+' cm   ·   OA′ = '+fr(S.E*100,1)+' cm'+(net?'   ·   image nette':''),{s:14,b:1})+LOG(S.pts.map(p=>fr(-100/p[0],1)+' cm → '+fr(100/p[1],1)+' cm'),40,300,3)},
controls(){return[{label:'Objet',items:[{t:'objet −5 cm',a:'o-'},{t:'objet +5 cm',a:'o+'}]},{label:'Écran',items:[{t:'écran −1 cm',a:'e-'},{t:'écran +1 cm',a:'e+'},{t:'écran −0,2 cm',a:'e--'},{t:'écran +0,2 cm',a:'e++'},{t:'Noter (OA ; OA′)',a:'note'}]},{label:'Résultat',items:[{inp:'C',ph:'C =',u:'δ'},{t:'Valider',a:'C'}]}]},
act(a,S,M,E){const d={'o-':[-.05,0],'o+':[.05,0],'e-':[0,-.01],'e+':[0,.01],'e--':[0,-.002],'e++':[0,.002]}[a];if(d){S.OA=Math.max(-.6,Math.min(-M.f-.03,S.OA+d[0]));S.E=Math.max(.05,Math.min(.9,S.E+d[1]));S.OA=Math.round(S.OA*1000)/1000;S.E=Math.round(S.E*1000)/1000;return true}
 const OAp=1/(1/M.f+1/S.OA);if(a==='note'){if(Math.abs(S.E-OAp)>.004)return E.err('L’image n’est pas nette : règle d’abord la position de l’écran.','net');S.pts=S.pts.filter(p=>Math.abs(p[0]-1/S.OA)>1e-6);S.pts.push([1/S.OA,1/S.E]);return E.say('Mesure notée.')}
 if(a==='C'){if(S.pts.length<3)return E.err('Fais au moins trois mesures.','peu');const v=E.inp('C');S.ans=v;if(!E.cmp(v,1/M.f,Math.abs(v-1/M.f)<=.4))return E.err('L’ordonnée à l’origine de la droite vaut 1/f′ = C.','C');return E.ok('C = '+fr(1/M.f,1)+' δ, soit f′ = '+fr(M.f*100,1)+' cm : 1/OA′ − 1/OA = 1/f′.')}},
hint(){return 'Déplace l’écran par petits pas jusqu’à l’image la plus nette.'},
bilan(S,M,E){return{items:[[S.pts.length>=3,'Plusieurs positions de l’objet'],[S.ans!=null&&Math.abs(S.ans-1/M.f)<=.4,'Vergence',fr(1/M.f,1)+' δ']]}},
demo:[-.3,-.4,-.5].map(oa=>['f',(S,M,B)=>{S.OA=oa;S.E=Math.round(1/(1/M.f+1/oa)*1000)/1000;B.act('note')}]).concat([['i','C',(S,M)=>fr(1/M.f,2)],['a','C']])});
}
