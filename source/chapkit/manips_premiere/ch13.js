{/* Première ch13 : dissolution d'un solide ionique */
//@include tpkit.js
const SOL=[['NaCl','chlorure de sodium',58.5,[['Na⁺',1],['Cl⁻',1]]],['CaCl₂','chlorure de calcium',111,[['Ca²⁺',1],['Cl⁻',2]]],['Na₂SO₄','sulfate de sodium',142,[['Na⁺',2],['SO₄²⁻',1]]],['FeCl₃','chlorure de fer (III)',162.2,[['Fe³⁺',1],['Cl⁻',3]]]];
ADD('dissolution','Dissoudre un solide ionique',{title:'Préparer une solution ionique et calculer les concentrations des ions',kick:'Paillasse virtuelle · balance et fiole jaugée',
mission(){return{s:PICK([0,1,2,3]),c:PICK([.05,.1,.2])}},init(){return{m:0,in:false,ans:{}}},
missionHTML:M=>{const s=SOL[M.s];return`<p><b>Mission :</b> prépare V = 100,0 mL d’une solution de ${s[1]} ${s[0]} de concentration en soluté apporté C = ${fr(M.c,2)} mol/L (M = ${fr(s[2],1)} g/mol). Écris l’équation de dissolution, puis donne les concentrations des ions.</p>`},
objs(){return[]},
draw(S,M){const s=SOL[M.s];return `<rect x="60" y="270" width="200" height="40" rx="8" style="fill:#444"/><rect x="90" y="280" width="140" height="22" style="fill:#111"/>`+T(160,297,fr(S.m,2)+' g',{s:14,b:1,c:'#7fffb0'})+`<path d="M380 120 L380 210 Q330 240 340 290 L460 290 Q470 240 420 210 L420 120" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/><line x1="374" y1="150" x2="426" y2="150" style="stroke:#d33"/>`+(S.in?`<path d="M342 280 L458 280 Q465 245 420 215 L380 215 Q335 245 342 280 Z" style="fill:#e8f1fa"/>`:'')+T(400,320,'fiole jaugée 100,0 mL',{s:12})},
controls(){return[{label:'Pesée',items:[{t:'+ 0,1 g',a:'m1'},{t:'+ 0,01 g',a:'m01'},{t:'− 0,01 g',a:'m-'},{t:'Introduire et compléter au trait de jauge',a:'in'}]},{label:'Concentrations',items:[{inp:'cp',ph:'[cation] =',u:'mol/L'},{inp:'cm',ph:'[anion] =',u:'mol/L'},{t:'Valider',a:'ok'}]}]},
act(a,S,M,E){const s=SOL[M.s],mt=M.c*.1*s[2];if(a==='m1'){S.m+=.1;return true}if(a==='m01'){S.m+=.01;return true}if(a==='m-'){S.m=Math.max(0,S.m-.01);return true}
 if(a==='in'){if(Math.abs(S.m-mt)>.015)return E.err('La masse ne convient pas : m = C × V × M = '+fr(M.c,2)+' × 0,1000 × '+fr(s[2],1)+'.','m');S.in=true;return E.ok('Solution préparée : '+s[0]+' → '+s[3].map(x=>(x[1]>1?x[1]+' ':'')+x[0]).join(' + ')+'.')}
 if(a==='ok'){if(!S.in)return E.say('Prépare d’abord la solution.');const p=E.inp('cp'),q=E.inp('cm'),rp=M.c*s[3][0][1],rq=M.c*s[3][1][1];S.ans={p,q};if(!E.cmp(p,rp,Math.abs(p-rp)<=.002)||!E.cmp(q,rq,Math.abs(q-rq)<=.002))return E.err('Utilise les coefficients de l’équation de dissolution : [ion] = coefficient × C.','c');S.ans.ok=1;return E.ok('['+s[3][0][0]+'] = '+fr(rp,2)+' mol/L et ['+s[3][1][0]+'] = '+fr(rq,2)+' mol/L.')}},
hint(S,M){return 'm = C × V × M, puis lis les coefficients de l’équation de dissolution.'},
bilan(S,M,E){const s=SOL[M.s];return{items:[[S.in,'Solution préparée',fr(M.c*.1*s[2],2)+' g'],[!!S.ans.ok,'Concentrations des ions']]}},
demo:[['f',(S,M,B)=>{S.m=Math.round(M.c*.1*SOL[M.s][2]*100)/100;B.act('in');const s=SOL[M.s];B.input('cp',fr(M.c*s[3][0][1],3));B.input('cm',fr(M.c*s[3][1][1],3));B.act('ok')}]]});
}
