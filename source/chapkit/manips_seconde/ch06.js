{/* Seconde ch06 : formule d'un solide ionique */
//@include tpkit.js
const CAT=[['Na⁺','sodium',1],['Mg²⁺','magnésium',2],['Al³⁺','aluminium',3],['Ca²⁺','calcium',2]],AN=[['Cl⁻','chlorure',1],['O²⁻','oxyde',2]];
const sub=n=>n>1?'₂₃'[n-2]:'';const nom=(c,a)=>(a[0][0]==='C'?'chlorure':'oxyde')+' de '+c[1];
ADD('ionique','Formule d’un solide ionique',{title:'Écrire la formule d’un solide ionique',kick:'Paillasse virtuelle · assembler des ions',
mission(){const L=SHUF([[0,0],[1,0],[2,1],[3,1],[1,1],[2,0]]).slice(0,3);return{L}},init(){return{k:0,nc:0,na:0}},
missionHTML:()=>`<p><b>Mission :</b> un solide ionique est électriquement neutre. Pour chaque composé, ajoute des cations et des anions jusqu’à obtenir un ensemble neutre, puis valide la formule.</p>`,
objs(){return[]},
draw(S,M){if(S.k>2)return T(300,200,'Les trois formules sont écrites.',{s:18,b:1});const [ci,ai]=M.L[S.k],c=CAT[ci],a=AN[ai];let s=BOX(150,20,300,50,nom(c,a),'ions '+c[0]+' et '+a[0]);
 for(let i=0;i<S.nc;i++)s+=`<circle cx="${110+i*60}" cy="160" r="24" style="fill:#e7f0fb;stroke:#3a7dbd"/>`+T(110+i*60,166,c[0],{s:14,b:1});
 for(let i=0;i<S.na;i++)s+=`<circle cx="${110+i*60}" cy="240" r="28" style="fill:#fbe9e7;stroke:#c0504d"/>`+T(110+i*60,246,a[0],{s:14,b:1});
 const q=S.nc*c[2]-S.na*a[2];return s+T(300,320,'charge totale : '+(q>0?'+':'')+q,{s:16,b:1,c:q?'#c0504d':'#2e8b57'})},
controls(){return[{label:'Ions',items:[{t:'+ cation',a:'c+'},{t:'− cation',a:'c-'},{t:'+ anion',a:'a+'},{t:'− anion',a:'a-'}]},{label:'Formule',items:[{t:'Valider la formule',a:'ok'}]}]},
act(a,S,M,E){if(S.k>2)return E.say('Terminé.');if(a==='c+')S.nc=Math.min(6,S.nc+1);if(a==='c-')S.nc=Math.max(0,S.nc-1);if(a==='a+')S.na=Math.min(6,S.na+1);if(a==='a-')S.na=Math.max(0,S.na-1);if(a!=='ok')return true;
 const [ci,ai]=M.L[S.k],c=CAT[ci],x=AN[ai];if(!S.nc||!S.na)return E.say('Ajoute des cations et des anions.');if(S.nc*c[2]!==S.na*x[2])return E.err('L’ensemble n’est pas neutre : la charge totale doit être nulle.','neutre');
 const g=(p,q)=>q?g(q,p%q):p,d=g(S.nc,S.na);if(d>1)return E.err('C’est neutre, mais on écrit la plus petite proportion entière : divise par '+d+'.','min');
 const f=c[0].replace(/[⁺²³]/g,'')+sub(S.nc)+x[0].replace(/[⁻²]/g,'')+sub(S.na);S.k++;S.nc=0;S.na=0;return E.ok('Formule : '+f+'.'+(S.k>2?' Bravo !':''))},
hint(S,M){return 'Charge des cations × nombre = charge des anions × nombre.'},
bilan(S,M,E){return{items:[[S.k>2,'Trois formules écrites'],[!E.has('neutre'),'Neutralité respectée du premier coup'],[!E.has('min'),'Proportions les plus simples']]}},
demo:[0,1,2].map(i=>['f',(S,M,B)=>{const [ci,ai]=M.L[i],a=CAT[ci][2],b=AN[ai][2],g=(p,q)=>q?g(q,p%q):p,l=a*b/g(a,b);S.nc=l/a;S.na=l/b;B.act('ok')}])});
}
