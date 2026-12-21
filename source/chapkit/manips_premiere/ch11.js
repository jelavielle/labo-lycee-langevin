{/* Première ch11 : énergie d'un pendule */
//@include tpkit.js
ADD('pendule','Énergies d’un pendule',{title:'Suivre les énergies d’un pendule',kick:'Paillasse virtuelle · pointage vidéo d’un pendule',
mission(){return{L:PICK([.5,.8,1]),a0:PICK([20,30,40]),m:PICK([.1,.2]),fr:Math.random()<.5}},init(){return{k:0,pts:[],ans:null}},
missionHTML:M=>`<p><b>Mission :</b> une bille de ${fr(M.m*1000,0)} g est suspendue à un fil de ${fr(M.L*100,0)} cm et lâchée avec un angle de ${M.a0}°. Fais défiler la vidéo, relève les énergies cinétique et potentielle de pesanteur, puis dis si l’énergie mécanique se conserve.</p>`,
objs(){return[]},
st(M,k){const t=k*.1,w=Math.sqrt(9.81/M.L),dmp=M.fr?Math.exp(-t*.12):1,a=M.a0*Math.PI/180*dmp*Math.cos(w*t),z=M.L*(1-Math.cos(a)),ep=M.m*9.81*z,em=M.m*9.81*M.L*(1-Math.cos(M.a0*Math.PI/180*dmp)),ec=Math.max(0,em-ep);return{a,ep,ec}},
draw(S,M){const q=DP.st(M,S.k),x=300+220*Math.sin(q.a),y=40+220*Math.cos(q.a);let s=`<line x1="300" y1="40" x2="${x}" y2="${y}" style="stroke:var(--ink)"/><circle cx="${x}" cy="${y}" r="12" style="fill:var(--mouvement)"/>`;const em=q.ec+q.ep,mx=M.m*9.81*M.L*(1-Math.cos(M.a0*Math.PI/180));
 [['Ec',q.ec,'#e8743b'],['Epp',q.ep,'#3a7dbd'],['Em',em,'#2e8b57']].forEach((b,i)=>{const h=b[1]/mx*90;s+=`<rect x="${470+i*40}" y="${340-h}" width="28" height="${h}" style="fill:${b[2]}"/>`+T(484+i*40,355,b[0],{s:12,b:1})});return s+T(150,340,'t = '+fr(S.k*.1,1)+' s',{s:14,b:1})},
controls(){return[{label:'Vidéo',items:[{t:'Image suivante (+0,1 s)',a:'n'},{t:'+1 s',a:'n10'},{t:'Noter Ec, Epp, Em',a:'note'}]},{label:'Conclusion',items:[{t:'Em se conserve',a:'c1'},{t:'Em diminue',a:'c0'}]}]},
act(a,S,M,E){if(a==='n'){S.k++;return true}if(a==='n10'){S.k+=10;return true}if(a==='note'){const q=DP.st(M,S.k);S.pts.push(S.k);return E.say('t = '+fr(S.k*.1,1)+' s : Ec = '+fr(q.ec*1000,1)+' mJ ; Epp = '+fr(q.ep*1000,1)+' mJ ; Em = '+fr((q.ec+q.ep)*1000,1)+' mJ.')}
 if(a==='c1'||a==='c0'){if(S.pts.length<3||S.k<40)return E.err('Relève les énergies à plusieurs instants, sur au moins 4 s.','peu');S.ans=a;if((a==='c0')!==M.fr)return E.err('Compare Em au début et à la fin de tes relevés.','c');return E.ok(M.fr?'Em diminue : des frottements dissipent de l’énergie.':'Em reste constante : les frottements sont négligeables, Ec et Epp s’échangent.')}},
hint(){return 'Em = Ec + Epp ; compare les valeurs relevées.'},
bilan(S,M,E){return{items:[[S.pts.length>=3,'Énergies relevées à plusieurs instants'],[S.ans!=null&&(S.ans==='c0')===M.fr,'Conclusion sur Em',M.fr?'diminue (frottements)':'conservée']]}},
demo:[['a','note'],['a','n10'],['a','n10'],['a','note'],['a','n10'],['a','n10'],['a','note'],['f',(S,M,B)=>B.act(M.fr?'c0':'c1')]]});
const DP=window.CHAP.tabs.find(t=>t.id==='pendule').def;
}
