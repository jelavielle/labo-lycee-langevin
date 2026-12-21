{/* Première ch08 : tests caractéristiques des groupes caractéristiques */
//@include tpkit.js
const MOL=[['éthanal','aldéhyde',{dnph:1,fehl:1,bbt:0}],['propanone','cétone',{dnph:1,fehl:0,bbt:0}],['acide éthanoïque','acide carboxylique',{dnph:0,fehl:0,bbt:1}],['éthanol','alcool',{dnph:0,fehl:0,bbt:0}]];
const TS={dnph:['2,4-DNPH','précipité jaune-orangé','rien'],fehl:['liqueur de Fehling à chaud','précipité rouge brique','la solution reste bleue'],bbt:['bleu de bromothymol','jaune (milieu acide)','vert']};
ADD('groupes','Identifier un groupe caractéristique',{title:'Identifier des composés organiques par des tests',kick:'Paillasse virtuelle · tests caractéristiques',
mission(){return{ord:SHUF([0,1,2,3])}},init(){return{cur:0,res:{},ans:{}}},
missionHTML:()=>`<p><b>Mission :</b> quatre flacons 1 à 4 contiennent un alcool, un aldéhyde, une cétone et un acide carboxylique. Réalise les tests et identifie la famille de chaque composé.</p><table class="t">${Object.values(TS).map(t=>`<tr><td>${t[0]}</td><td>test positif : ${t[1]}</td></tr>`).join('')}</table>`,
objs(){return[]},
draw(S,M){let s='';[0,1,2,3].forEach(i=>{s+=TUBE(90+i*120,90,190,'#f3f3ec',.6,'flacon '+(i+1)+(S.ans[i]!=null?' : '+MOL[S.ans[i]][1].split(' ')[0]:''));if(S.cur===i)s+=`<path d="M${80+i*120} 65 L${90+i*120} 80 L${100+i*120} 65" style="fill:var(--acc)"/>`});
 return s+LOG(Object.keys(S.res).map(k=>'flacon '+(+k.split('_')[0]+1)+' · '+TS[k.split('_')[1]][0]+' : '+S.res[k]),40,330,1)},
controls(){return[{label:'Flacon',items:[0,1,2,3].map(i=>({t:'Flacon '+(i+1),a:'c'+i}))},{label:'Test',items:Object.keys(TS).map(k=>({t:TS[k][0],a:'t_'+k}))},{label:'Famille',items:MOL.map((m,i)=>({t:m[1],a:'f'+i}))}]},
act(a,S,M,E){if(a[0]==='c'){S.cur=+a[1];return true}const m=MOL[M.ord[S.cur]];
 if(a.startsWith('t_')){const k=a.slice(2),r=m[2][k]?TS[k][1]:TS[k][2];S.res[S.cur+'_'+k]=r;return E.say('Flacon '+(S.cur+1)+', '+TS[k][0]+' : '+r+'.')}
 if(a[0]==='f'){if(!Object.keys(S.res).some(x=>x.startsWith(S.cur+'_')))return E.err('Fais d’abord des tests sur ce flacon.','vite');if(+a[1]!==M.ord[S.cur])return E.err('Ce n’est pas cohérent avec tes tests.','faux');S.ans[S.cur]=+a[1];return E.ok(Object.keys(S.ans).length===4?'Les quatre composés sont identifiés !':'Exact : '+m[0]+', famille des '+m[1]+'s.')}},
hint(){return 'DNPH positif : aldéhyde ou cétone. Fehling positif : aldéhyde. BBT jaune : acide.'},
bilan(S,M,E){return{items:[[Object.keys(S.ans).length===4,'Quatre composés identifiés'],[!E.has('faux')&&!E.has('vite'),'Conclusions appuyées sur les tests']]}},
demo:[0,1,2,3].map(i=>[['a','c'+i],['a','t_dnph'],['a','t_fehl'],['a','t_bbt'],['f',(S,M,B)=>B.act('f'+M.ord[i])]]).flat()});
}
