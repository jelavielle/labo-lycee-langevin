{/* Paillasse ch02 : dosage par étalonnage spectrophotométrique */
const {t:T,beaker,pissette,tube,spectro}=G;
const SP=[{n:'bleu patenté (E131)',l:640,c:[40,90,220]},{n:'permanganate de potassium',l:528,c:[150,40,160]},{n:'jaune de tartrazine (E102)',l:428,c:[225,175,20]}];
const CI=[1,2,3,4,5];/* ×10⁻⁵ mol/L */
const A=(S,M,c)=>c*M.k*Math.exp(-(((S.lam-M.sp.l)/42)**2));
const col=(M,c)=>`rgba(${M.sp.c.join(',')},${Math.min(.85,.08+c/5*.6).toFixed(3)})`;
const TX=i=>40+i*44;
const DEF={views:[{id:'graph',t:S=>'📈 Droite d’étalonnage ('+Object.keys(S.meas).filter(k=>k!=='X').length+')',draw:S=>DEF.calib(S),empty:'Mesure d’abord l’absorbance des solutions étalons.'}],title:'Doser une solution par étalonnage',kick:'Paillasse virtuelle · spectrophotométrie',
mission(){const sp=PICK(SP);return{sp,k:.2+Math.random()*.03,cx:Math.round((1.4+Math.random()*3.2)*100)/100}},
init(M){return{lam:500,blank:null,cuve:{c:null,w:false,inn:false},meas:{},lamUsed:[],trace:false,ans:null}},
missionHTML:M=>`<p><b>Mission :</b> la solution S contient du <b>${M.sp.n}</b> à une concentration inconnue C<sub>S</sub>. Avec les 5 solutions étalons (1,0 à 5,0 ×10⁻⁵ mol/L), trace la droite d’étalonnage A = f(C) et détermine C<sub>S</sub>.</p>`,
objs(S,M){const o=CI.map((c,i)=>({id:'t'+i,name:'l’étalon n°'+(i+1)+' ('+c+',0×10⁻⁵ mol/L)',box:[TX(i)-14,270,28,114],pick:true}));o.push({id:'tX',name:'la solution S à doser',box:[TX(5)-14,270,28,114],pick:true});
  o.push({id:'cuve',name:'la cuve',box:S.cuve.inn?[514,70,32,74]:[300,300,30,84],pick:!S.cuve.inn},{id:'pis',name:'la pissette d’eau distillée',box:[352,290,56,94],pick:true},{id:'pap',name:'le papier absorbant',box:[424,350,60,34],pick:true},{id:'spec',name:'le spectrophotomètre',box:[330,40,250,130]},{id:'pou',name:'le bécher poubelle',box:[500,300,64,84]});return o},
draw(S,M,E){let s=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
  const a=S.cuve.inn&&S.cuve.c!==null?(S.cuve.c==='eau'?0:A(S,M,S.cuve.c==='X'?M.cx:CI[S.cuve.c]))+(S.blank===null?.08:S.blank===S.lam?0:.03*Math.abs(S.lam-S.blank)/50+.01)+(S.cuve.w?0:.04):null;
  const disp=a===null?'—':E.fr(Math.max(0,a),3);S.read=a;
  s+=spectro(330,40,disp,'λ = '+S.lam+' nm',S.cuve.inn&&S.cuve.c!==null?(S.cuve.c==='eau'?G.WATER:col(M,S.cuve.c==='X'?M.cx:CI[S.cuve.c])):'');
  if(S.blank!==null)s+=T(400,128,'blanc fait à '+S.blank+' nm',{s:10,c:'var(--mut)'});
  CI.forEach((c,i)=>{s+=tube(TX(i),384,.75,col(M,c),'')+T(TX(i),404,String(c),{s:11,b:1,c:'var(--mut)'})});s+=tube(TX(5),384,.75,col(M,M.cx),'')+T(TX(5),404,'S',{s:12,b:1});s+=T(TX(2)+20,416,'étalons (×10⁻⁵ mol/L)',{s:10,c:'var(--mut)'});
  if(!S.cuve.inn){s+=`<rect x="303" y="318" width="24" height="64" rx="2" style="fill:${S.cuve.c===null?'var(--card)':S.cuve.c==='eau'?G.WATER:col(M,S.cuve.c==='X'?M.cx:CI[S.cuve.c])};stroke:var(--ink);stroke-width:1.6"/>`+(S.cuve.c!==null&&!S.cuve.w?`<circle cx="310" cy="345" r="3" style="fill:rgba(120,100,80,.35)"/><circle cx="320" cy="360" r="2.5" style="fill:rgba(120,100,80,.35)"/>`:'')+T(315,404,'cuve',{s:11,c:'var(--mut)'})}
  s+=pissette(380,384)+T(380,404,'eau',{s:10,c:'var(--mut)'});
  s+=`<rect x="428" y="364" width="52" height="20" rx="4" style="fill:#fff;stroke:var(--line)"/><path d="M434 370h40M434 376h40" style="stroke:var(--line)"/>`+T(454,404,'papier',{s:10,c:'var(--mut)'});
  s+=beaker(504,310,56,74,.2,'rgba(150,150,150,.25)','')+T(532,404,'poubelle',{s:10,c:'var(--mut)'});
  /* graphe d'étalonnage */
  const pts=Object.entries(S.meas).filter(([k])=>k!=='X').map(([k,v])=>[CI[+k],v]);
  if(pts.length>=3)S.slope=pts.reduce((a,p)=>a+p[0]*p[1],0)/pts.reduce((a,p)=>a+p[0]*p[0],0);
  return s},
calib(S){const pts=Object.entries(S.meas).filter(([k])=>k!=='X').map(([k,v])=>[CI[+k],v]);let s='';if(!pts.length)return '';
  {const P=G.plot(80,40,470,310,[0,6],[0,1.4],[{pts,dots:1}],'C (×10⁻⁵ mol/L)','A',{tx:[0,1,2,3,4,5,6],ty:[0,.2,.4,.6,.8,1,1.2,1.4]});s+=P.svg;
    if(pts.length>=3){const k=S.slope;s+=`<line x1="${P.X(0)}" y1="${P.Y(0)}" x2="${P.X(6)}" y2="${P.Y(Math.min(1.4,6*k))}" style="stroke:var(--acc);stroke-width:2"/>`;
      if(S.meas.X!=null){const xs=S.meas.X/k;s+=`<path d="M${P.X(0)} ${P.Y(S.meas.X)}H${P.X(xs)}V${P.Y(0)}" style="fill:none;stroke:var(--energie);stroke-width:2;stroke-dasharray:5 4"/>`+T(P.X(0)+6,P.Y(S.meas.X)-6,'A_S',{s:12,b:1,a:'start',c:'var(--energie)'})}}}
  return s},
use(h,o,S,M,E){
  if(h===null){if(o==='cuve'&&S.cuve.inn){S.cuve.inn=false;S.hand='cuve';E.say('Tu sors la cuve du spectrophotomètre.');return}return false}
  if(/^t/.test(h)){if(o!=='cuve')return E.say('On verse la solution dans la cuve (aux trois quarts).');if(S.cuve.inn)return E.say('Sors d’abord la cuve du spectrophotomètre.');const c=h==='tX'?'X':+h.slice(1);
    if(S.cuve.c!==null&&S.cuve.c!==c){return E.err('La cuve contient déjà une autre solution : vide-la et rince-la avec la nouvelle solution avant de la remplir.','rince')}
    S.cuve.c=c;S.cuve.w=false;S.hand=null;return E.say('Cuve remplie aux trois quarts. Essuie ses faces avant de l’introduire.')}
  if(h==='pis'){if(o==='cuve'){if(S.cuve.inn)return E.say('Sors d’abord la cuve.');if(S.cuve.c!==null&&S.cuve.c!=='eau')return E.err('Vide d’abord la cuve dans le bécher poubelle.','rince');S.cuve.c='eau';S.cuve.w=false;S.hand=null;return E.say('Cuve remplie d’eau distillée : c’est le « blanc ».')}
    if(/^t/.test(o))return E.err('Ajouter de l’eau dans un étalon changerait sa concentration !','eauTube');return E.say('La pissette sert à remplir la cuve pour le blanc ou à la rincer.')}
  if(h==='pap'){if(o==='cuve'){if(S.cuve.inn)return E.say('Sors d’abord la cuve.');S.cuve.w=true;S.hand=null;return E.ok('Faces de la cuve essuyées : pas de traces de doigts ni de gouttes.')}return E.say('Le papier sert à essuyer la cuve.')}
  if(h==='cuve'){if(o==='spec'){if(S.cuve.c===null)return E.say('La cuve est vide.');S.cuve.inn=true;S.hand=null;if(!S.cuve.w)E.err('La cuve n’a pas été essuyée : les traces faussent l’absorbance.','trace');else E.say('Cuve en place, faces lisses dans le faisceau. Lis l’absorbance.');return}
    if(o==='pou'){S.cuve.c=null;S.cuve.w=false;S.hand=null;return E.say('Cuve vidée et rincée.')}return E.say('La cuve se place dans le spectrophotomètre.')}
  return false},
controls(S,M){const C=[{label:'Longueur d’onde',items:[{t:'−10 nm',a:'l-10'},{t:'−1',a:'l-1'},{t:'+1',a:'l+1'},{t:'+10 nm',a:'l+10'}]}];
  if(S.cuve.inn)C.push({label:'Spectrophotomètre',items:[{t:'Faire le blanc (zéro)',a:'blank'},{t:'Noter la mesure',a:'meas'},{t:'Sortir la cuve',a:'out'}]});
  if(S.meas.X!=null)C.push({label:'Résultat',items:[{inp:'cs',ph:'C_S =',u:'×10⁻⁵ mol/L'},{t:'Vérifier',a:'check'}]});return C},
act(a,S,M,E){if(a[0]==='l'){S.lam=Math.max(380,Math.min(780,S.lam+ +a.slice(1)));return E.redraw()}
  if(a==='out'){S.cuve.inn=false;return E.say('Cuve sortie.')}
  if(a==='blank'){if(S.cuve.c!=='eau')return E.err('Le blanc se fait avec une cuve remplie d’eau distillée (le solvant).','blancFaux');S.blank=S.lam;return E.ok('Blanc fait à '+S.lam+' nm : l’appareil affiche maintenant A = 0 pour le solvant.')}
  if(a==='meas'){const c=S.cuve.c;if(c===null||c==='eau')return E.say('Mets une solution colorée dans la cuve pour mesurer.');if(S.blank===null)E.err('Tu n’as pas fait le blanc : l’absorbance du solvant et de la cuve s’ajoute.','pasBlanc');else if(S.blank!==S.lam)E.err('Le blanc a été fait à une autre longueur d’onde : refais-le à '+S.lam+' nm.','blancLam');
    if(!S.cuve.w)S.trace=true;S.meas[c]=+Math.max(0,S.read).toFixed(3);S.lamUsed.push(S.lam);return E.ok((c==='X'?'Solution S':'Étalon n°'+(c+1))+' : A = '+E.fr(S.meas[c],3)+' (noté sur le graphique).')}
  if(a==='check'){const v=E.inp('cs');if(isNaN(v))return E.say('Écris ta valeur de C_S.');S.ans=v;const ok=E.cmp(v,M.cx,Math.abs(v-M.cx)/M.cx<.06);return ok?E.ok('Bravo : C_S ≈ '+E.fr(M.cx,2)+'×10⁻⁵ mol/L.'):E.err('Ce n’est pas cohérent avec ta droite : lis l’abscisse du point d’ordonnée A_S.','resultat')}},
hint(S,M){if(S.blank===null)return 'Règle λ au maximum d’absorption : mets un étalon concentré dans la cuve et fais varier λ jusqu’à ce que A soit maximale. Puis fais le blanc avec de l’eau.';
  if(Object.keys(S.meas).filter(k=>k!=='X').length<4)return 'Mesure les étalons un par un : vider la cuve (poubelle), la remplir, l’essuyer, l’introduire, puis « Noter la mesure ».';
  if(S.meas.X==null)return 'Mesure maintenant l’absorbance A_S de la solution S, avec les mêmes réglages.';return 'Lis sur la droite l’abscisse correspondant à A_S, puis écris C_S.'},
bilan(S,M,E){const n=Object.keys(S.meas).filter(k=>k!=='X').length,lamOk=S.lamUsed.length&&S.lamUsed.every(l=>Math.abs(l-M.sp.l)<=15);
  return{items:[[lamOk,'Longueur d’onde réglée au maximum d’absorption','λ_max ≈ '+M.sp.l+' nm'],[S.blank!==null&&!E.has('pasBlanc')&&!E.has('blancLam'),'Blanc réalisé avec le solvant'],[!S.trace&&!E.has('trace'),'Cuve essuyée à chaque mesure'],[!E.has('rince'),'Cuve vidée et rincée entre deux solutions'],[n>=4,'Droite d’étalonnage tracée',n+' étalon(s) mesuré(s)'],[S.meas.X!=null,'Absorbance de S mesurée'],[S.ans!=null&&Math.abs(S.ans-M.cx)/M.cx<.06,'Concentration C_S trouvée','C_S = '+E.fr(M.cx,2)+'×10⁻⁵ mol/L']],
    html:`<p class="small">Loi de Beer-Lambert : A = k × C. On travaille à λ_max pour avoir la meilleure sensibilité.</p>`}},
demo:[['f',(S,M)=>{S.lam=M.sp.l}],['c','pis'],['c','cuve'],['c','pap'],['c','cuve'],['c','cuve'],['c','spec'],['a','blank'],['a','out'],['c','cuve'],['c','pou'],
  ...[0,1,2,3,4].flatMap(i=>[['c','t'+i],['c','cuve'],['c','pap'],['c','cuve'],['c','cuve'],['c','spec'],['a','meas'],['a','out'],['c','cuve'],['c','pou']]),
  ['c','tX'],['c','cuve'],['c','pap'],['c','cuve'],['c','cuve'],['c','spec'],['a','meas'],['i','cs',(S,M)=>(S.meas.X/S.slope).toFixed(2).replace('.',',')],['a','check']]};
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
