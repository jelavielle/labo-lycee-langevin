{/* Seconde ch05 : paillasse tirée du TP 11 du professeur */
//@include tpkit.js
const HAL=[['chlorure','Cl⁻','précipité blanc, qui noircit à la lumière','#f4f4f4'],['bromure','Br⁻','précipité blanc-crème','#efe6c8'],['iodure','I⁻','précipité jaune','#f3df6a']];
ADD('familles','Les familles chimiques',{title:'Identifier des ions halogénure',kick:'Paillasse virtuelle · test au nitrate d’argent',
mission(){return{ord:SHUF([0,1,2])}},init(){return{done:[],ans:{},cur:0,fam:null}},
missionHTML:()=>`<p><b>Mission :</b> trois flacons 1, 2 et 3 contiennent une solution de chlorure, de bromure ou d’iodure de sodium. Ajoute quelques gouttes de nitrate d’argent dans un échantillon de chaque flacon, observe et identifie l’ion. Conclus sur la famille de ces éléments.</p><table class="t">${HAL.map(h=>`<tr><td>${h[1]}</td><td>${h[2]}</td></tr>`).join('')}</table>`,
objs(){return[]},
draw(S,M){let s='';[0,1,2].forEach(i=>{const t=S.done.includes(i);s+=TUBE(120+i*150,80,200,t?HAL[M.ord[i]][3]:'#eef4fb',.6,'tube '+(i+1)+(S.ans[i]!=null?' : '+HAL[S.ans[i]][1]:''));if(t)for(let k=0;k<12;k++)s+=`<circle cx="${110+i*150+(k*7)%22}" cy="${245+(k*5)%25}" r="3" style="fill:${HAL[M.ord[i]][3]==='#f4f4f4'?'#ccc':HAL[M.ord[i]][3]};stroke:#999;stroke-width:.5"/>`;if(S.cur===i)s+=`<path d="M${110+i*150} 55 L${120+i*150} 70 L${130+i*150} 55" style="fill:var(--acc)"/>`});return s},
controls(){return[{label:'Tube',items:[0,1,2].map(i=>({t:'Tube '+(i+1),a:'c'+i}))},{label:'Test',items:[{t:'Ajouter du nitrate d’argent',a:'ag'}]},{label:'L’ion est…',items:HAL.map((h,i)=>({t:h[0]+' '+h[1],a:'h'+i}))},{label:'Famille',items:[{t:'Halogènes',a:'f1'},{t:'Gaz nobles',a:'f2'},{t:'Alcalins',a:'f3'}]}]},
act(a,S,M,E){if(a[0]==='c'){S.cur=+a[1];return true}if(a==='ag'){if(!S.done.includes(S.cur))S.done.push(S.cur);return E.say('Tube '+(S.cur+1)+' : '+HAL[M.ord[S.cur]][2]+'.')}
 if(a[0]==='h'){if(!S.done.includes(S.cur))return E.err('Fais d’abord le test sur ce tube.','vite');if(+a[1]!==M.ord[S.cur])return E.err('Compare la couleur du précipité au tableau.','faux');S.ans[S.cur]=+a[1];return E.ok('Exact.')}
 if(a[0]==='f'){if(Object.keys(S.ans).length<3)return E.say('Identifie d’abord les trois ions.');S.fam=a;if(a!=='f1')return E.err('Cl, Br et I sont dans l’avant-dernière colonne du tableau périodique.','fam');return E.ok('Les halogènes : ils sont dans la même colonne et ont des propriétés chimiques voisines (même test, précipités semblables).')}},
hint(){return 'Teste chaque tube, puis compare la couleur du précipité.'},
bilan(S,M,E){return{items:[[Object.keys(S.ans).length===3,'Trois ions identifiés'],[!E.has('faux')&&!E.has('vite'),'Conclusions appuyées sur les tests'],[S.fam==='f1','Famille','halogènes']]}},
demo:[0,1,2].map(i=>[['a','c'+i],['a','ag'],['f',(S,M,B)=>B.act('h'+M.ord[i])]]).flat().concat([['a','f1']])});
}
