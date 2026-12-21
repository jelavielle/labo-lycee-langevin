{/* Première ch15 : champ électrostatique entre deux plaques */
//@include tpkit.js
ADD('champ','Champ entre deux plaques',{title:'Mesurer un champ électrostatique uniforme',kick:'Paillasse virtuelle · condensateur plan et sonde de tension',
views:[{id:'graph',t:()=>'📈 V = f(x)',empty:'Note au moins 3 mesures.',draw:(S,M)=>S.pts.length<3?'':plot(80,40,440,290,[0,M.d*100],[0,M.U],[{pts:S.pts.map(p=>[p[0]*100,p[1]]),dots:1,c:'var(--mouvement)'}],'x (cm)','V (V)',{tx:[0,1,2,3,4,5,6].filter(v=>v<=M.d*100),ty:[0,M.U/4,M.U/2,3*M.U/4,M.U].map(v=>Math.round(v))}).svg}],
mission(){return{U:PICK([100,200,300]),d:PICK([.04,.05,.06])}},init(){return{x:0,pts:[],ans:null}},
missionHTML:M=>`<p><b>Mission :</b> deux plaques parallèles distantes de d = ${fr(M.d*100,0)} cm sont soumises à U = ${M.U} V. Déplace une sonde entre les plaques et relève le potentiel V(x) par rapport à la plaque négative. Déduis-en la valeur du champ E et vérifie E = U ÷ d.</p>`,
objs(){return[]},
draw(S,M){const X=v=>120+v/M.d*360;let s=`<rect x="110" y="60" width="10" height="240" style="fill:#3a7dbd"/><rect x="480" y="60" width="10" height="240" style="fill:#c33"/>`+T(115,330,'−',{s:20,b:1})+T(485,330,'+',{s:20,b:1});for(let k=0;k<5;k++)s+=`<line x1="470" y1="${90+k*45}" x2="130" y2="${90+k*45}" style="stroke:var(--line);stroke-width:2"/><path d="M130 ${90+k*45} l10 -5 v10 z" style="fill:var(--mut)"/>`;
 return s+`<circle cx="${X(S.x)}" cy="180" r="7" style="fill:var(--acc)"/>`+T(X(S.x),160,'x = '+fr(S.x*100,1)+' cm · V = '+fr(M.U*S.x/M.d,1)+' V',{s:13,b:1})},
controls(){return[{label:'Sonde',items:[{t:'+ 0,5 cm',a:'p'},{t:'− 0,5 cm',a:'m'},{t:'Noter (x ; V)',a:'note'}]},{label:'Résultat',items:[{inp:'E',ph:'E =',u:'V/m'},{t:'Valider',a:'E'}]}]},
act(a,S,M,E){if(a==='p'){S.x=Math.min(M.d,Math.round((S.x+.005)*1000)/1000);return true}if(a==='m'){S.x=Math.max(0,Math.round((S.x-.005)*1000)/1000);return true}
 if(a==='note'){S.pts=S.pts.filter(p=>p[0]!==S.x);S.pts.push([S.x,M.U*S.x/M.d]);S.pts.sort((p,q)=>p[0]-q[0]);return true}
 if(a==='E'){if(S.pts.length<3)return E.err('Fais au moins trois mesures.','peu');const x=E.inp('E'),r=M.U/M.d;S.ans=x;if(!E.cmp(x,r,Math.abs(x-r)<=r*.03))return E.err('E est la pente de V = f(x), x en mètres.','E');return E.ok('E = '+fr(r,0)+' V/m = U ÷ d : le champ est uniforme entre les plaques.')}},
hint(){return 'V augmente de façon affine : sa pente est E.'},
bilan(S,M,E){return{items:[[S.pts.length>=3,'Potentiel relevé en plusieurs points'],[S.ans!=null&&Math.abs(S.ans-M.U/M.d)<=M.U/M.d*.03,'Valeur du champ',fr(M.U/M.d,0)+' V/m']]}},
demo:[['a','note'],['a','p'],['a','p'],['a','note'],['a','p'],['a','p'],['a','note'],['i','E',(S,M)=>String(M.U/M.d)],['a','E']]});
}
