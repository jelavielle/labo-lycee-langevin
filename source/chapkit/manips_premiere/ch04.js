{/* Première ch04 : synthèse additive sur un écran (prolongement du TP 6) */
//@include tpkit.js
const TG=[['jaune',[255,255,0]],['cyan',[0,255,255]],['magenta',[255,0,255]],['blanc',[255,255,255]],['orange',[255,128,0]],['rose',[255,128,255]]];
ADD('pixels','Les pixels d’un écran',{title:'Reproduire une couleur avec trois sous-pixels',kick:'Paillasse virtuelle · loupe sur un écran',
mission(){return{ord:SHUF([0,1,2,3,4,5]).slice(0,3)}},init(){return{k:0,c:[0,0,0]}},
missionHTML:()=>`<p><b>Mission :</b> un pixel d’écran est formé de trois sous-pixels rouge, vert et bleu dont on règle l’intensité (0 à 255). Reproduis les trois couleurs demandées par <b>synthèse additive</b>.</p>`,
objs(){return[]},
draw(S,M){if(S.k>2)return T(300,200,'Les trois couleurs sont reproduites.',{s:18,b:1});const t=TG[M.ord[S.k]];let s=T(150,40,'couleur demandée : '+t[0],{s:15,b:1})+`<rect x="70" y="60" width="160" height="110" rx="10" style="fill:rgb(${t[1]})"/>`+T(450,40,'ton pixel',{s:15,b:1})+`<rect x="370" y="60" width="160" height="110" rx="10" style="fill:rgb(${S.c})"/>`;
 ['#f00','#0c0','#00f'].forEach((c,i)=>{s+=`<rect x="${200+i*70}" y="210" width="50" height="120" rx="6" style="fill:${c};opacity:${.08+.92*S.c[i]/255}"/>`+T(225+i*70,350,String(S.c[i]),{s:13,b:1})});return s},
controls(){return[{label:'Rouge',items:[{t:'R 0',a:'r0'},{t:'R 128',a:'r128'},{t:'R 255',a:'r255'}]},{label:'Vert',items:[{t:'V 0',a:'g0'},{t:'V 128',a:'g128'},{t:'V 255',a:'g255'}]},{label:'Bleu',items:[{t:'B 0',a:'b0'},{t:'B 128',a:'b128'},{t:'B 255',a:'b255'}]},{label:'Valider',items:[{t:'Valider la couleur',a:'ok'}]}]},
act(a,S,M,E){if(S.k>2)return E.say('Terminé.');const i='rgb'.indexOf(a[0]);if(i>=0&&a!=='ok'){S.c[i]=+a.slice(1);return true}
 if(a==='ok'){const t=TG[M.ord[S.k]][1];if(t.some((v,j)=>v!==S.c[j]))return E.err('Ce n’est pas encore la bonne couleur : quelles lumières colorées faut-il superposer ?','c');S.k++;S.c=[0,0,0];return E.ok(S.k>2?'Bravo ! Rouge + vert = jaune, vert + bleu = cyan, rouge + bleu = magenta.':'Exact. Couleur suivante.')}},
hint(){return 'Synthèse additive : R + V = jaune ; V + B = cyan ; R + B = magenta ; R + V + B = blanc.'},
bilan(S,M,E){return{items:[[S.k>2,'Trois couleurs reproduites'],[!E.has('c'),'Du premier coup']]}},
demo:[0,1,2].map(i=>['f',(S,M,B)=>{S.c=TG[M.ord[i]][1].slice();B.act('ok')}])});
}
