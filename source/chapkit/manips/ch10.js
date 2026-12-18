{/* Paillasse ch10 : pKi du bleu de bromothymol (pH-mètre + spectrophotomètre) */
const {t:T,tube,pissette,spectro,meter,electrode}=G;const PKI=7.1,N=6,TX=i=>40+i*46;
const colAt=(ph,d)=>{if(!d)return'rgba(230,235,240,.5)';const f=1/(1+10**(PKI-ph));const r=Math.round(230*(1-f)+40*f),g=Math.round(200*(1-f)+110*f),b=Math.round(40*(1-f)+200*f);return`rgba(${r},${g},${b},.7)`};
const DEF={views:[{id:'graph',t:S=>{const n=Object.keys(S.A).filter(k=>S.phm[k]!=null).length;return '📈 A = f(pH)'+(n?' ('+n+')':'')},empty:'Mesure le pH et l’absorbance de plusieurs tubes pour tracer A = f(pH).',draw:S=>{const pts=Object.keys(S.A).filter(k=>S.phm[k]!=null).map(k=>[S.phm[k],S.A[k]]);return pts.length?G.plot(80,40,470,310,[5,9],[0,1],[{pts,dots:1}],'pH','A',{tx:[5,5.5,6,6.5,7,7.5,8,8.5,9],ty:[0,.2,.4,.6,.8,1]}).svg.replace(/r="6"/g,'r="4.5"'):''}}],title:'Déterminer le pK_i du BBT',kick:'Paillasse virtuelle · indicateur coloré',
mission(){const ph=[];for(let i=0;i<N;i++)ph.push(+(5.6+i*.6+(Math.random()-.5)*.3).toFixed(2));return{ph,Am:.85+Math.random()*.1}},
init(){return{dr:Array(N).fill(0),e:'sup',eRinsed:true,last:null,phm:{},cuve:{c:null,w:false,inn:false},A:{},ans:null}},
missionHTML:M=>`<p><b>Mission :</b> les ${N} tubes contiennent des solutions tampons de pH différents. Ajoute <b>5 gouttes de BBT</b> dans chaque tube, mesure le <b>pH</b> et l’<b>absorbance à 620 nm</b> (forme basique bleue), puis détermine <b>pK<sub>i</sub></b>.</p>`,
objs(S){const o=[];for(let i=0;i<N;i++)o.push({id:'t'+i,name:'le tube n°'+(i+1),box:[TX(i)-14,270,28,114],pick:true});
  o.push({id:'cg',name:'le flacon compte-gouttes de BBT',box:[310,330,40,54],pick:true},{id:'pis',name:'la pissette',box:[356,290,56,94],pick:true},{id:'pap',name:'le papier absorbant',box:[420,360,50,24],pick:true},
    {id:'cuve',name:'la cuve',box:S.cuve.inn?[514,70,32,74]:[480,320,28,64],pick:!S.cuve.inn},{id:'spec',name:'le spectrophotomètre',box:[330,40,250,130]},{id:'elec',name:'l’électrode du pH-mètre',box:S.e==='sup'?[560,200,26,120]:[TX(+S.e)-12,180,24,100],pick:true});return o},
draw(S,M,E){let s=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
  for(let i=0;i<N;i++)s+=tube(TX(i),384,.75,colAt(M.ph[i],S.dr[i]),'')+T(TX(i),404,String(i+1),{s:11,b:1})+(S.dr[i]?T(TX(i),262,S.dr[i]+' gt',{s:9,c:'var(--mut)'}):'');
  s+=`<rect x="318" y="346" width="24" height="38" rx="4" style="fill:rgba(60,130,90,.6);stroke:var(--ink)"/><rect x="324" y="334" width="12" height="12" style="fill:#333"/>`+T(330,404,'BBT',{s:10,c:'var(--mut)'});
  s+=pissette(384,384)+`<rect x="424" y="364" width="44" height="20" rx="4" style="fill:#fff;stroke:var(--line)"/>`;
  const ci=S.cuve.c;if(!S.cuve.inn)s+=`<rect x="482" y="322" width="24" height="60" rx="2" style="fill:${ci==null?'var(--card)':colAt(M.ph[ci],S.dr[ci])};stroke:var(--ink);stroke-width:1.5"/>`;
  const a=S.cuve.inn&&ci!=null?(S.dr[ci]?M.Am*S.dr[ci]/5/(1+10**(PKI-M.ph[ci])):0)+(S.cuve.w?0:.04):null;S.read=a;s+=spectro(330,40,a==null?'—':E.fr(a,3),'λ = 620 nm',S.cuve.inn&&ci!=null?colAt(M.ph[ci],S.dr[ci]):'');
  const ph=S.e!=='sup'?M.ph[+S.e]+(S.eRinsed?0:.15):null;S.phr=ph;s+=meter(20,20,130,66,ph==null?'—':E.fr(ph,2),'pH-mètre');
  const ex=S.e==='sup'?572:TX(+S.e),ey=S.e==='sup'?210:190;s+=`<path d="M${ex} ${ey}Q${ex} 120 140 70" style="stroke:var(--ink);stroke-width:1.4;fill:none"/>`+electrode(ex,ey,90);
  const pts=Object.keys(S.A).filter(k=>S.phm[k]!=null).map(k=>[S.phm[k],S.A[k]]);
  return s},
use(h,o,S,M,E){if(h===null)return false;
  if(h==='cg'&&/^t\d$/.test(o)){const i=+o[1];S.dr[i]+=5;S.hand=null;if(S.dr[i]>5)E.err('Le tube n°'+(i+1)+' a reçu plus de 5 gouttes : la quantité d’indicateur doit être la même dans tous les tubes.','gouttes');else E.say('5 gouttes de BBT dans le tube n°'+(i+1)+'.');return}
  if(h==='elec'&&/^t\d$/.test(o)){const i=+o[1];if(S.last!=null&&S.last!==i&&!S.eRinsed)E.err('Rince l’électrode à l’eau distillée entre deux solutions.','rince');S.e=String(i);S.last=i;S.hand=null;return E.say('Électrode dans le tube n°'+(i+1)+' : lis le pH puis « Noter le pH ».')}
  if(h==='elec'&&o==='pis'){S.eRinsed=true;return E.ok('Électrode rincée à l’eau distillée (et essuyée).')}
  if(h==='pis'){if(o==='elec'){S.eRinsed=true;S.hand=null;return E.ok('Électrode rincée (et essuyée).')}if(o==='cuve'){S.cuve.c=null;S.cuve.w=false;S.hand=null;return E.say('Cuve rincée.')}return E.say('La pissette sert à rincer l’électrode ou la cuve.')}
  if(/^t\d$/.test(h)&&o==='cuve'){const i=+h[1];if(S.cuve.inn)return E.say('Sors d’abord la cuve.');if(S.cuve.c!=null&&S.cuve.c!==i)return E.err('Rince la cuve (pissette) avant de la remplir avec une autre solution.','rinceCuve');S.cuve.c=i;S.cuve.w=false;S.hand=null;return E.say('Cuve remplie avec le tube n°'+(i+1)+'.')}
  if(h==='pap'&&o==='cuve'){S.cuve.w=true;S.hand=null;return E.ok('Cuve essuyée.')}
  if(h==='cuve'&&o==='spec'){if(S.cuve.c==null)return E.say('La cuve est vide.');S.cuve.inn=true;S.hand=null;if(!S.cuve.w)E.err('Essuie la cuve avant de mesurer.','trace');return E.say('Cuve en place.')}
  return false},
click(o,S,M,E){if(o==='cuve'&&S.cuve.inn&&!S.hand){S.cuve.inn=false;S.hand='cuve';E.say('Tu sors la cuve.');return true}if(o==='elec'&&!S.hand&&S.e!=='sup'){S.hand='elec';S.e='sup';S.eRinsed=false;E.say('Électrode sortie : pense à la rincer.');return true}return false},
controls(S){const C=[];if(S.e!=='sup')C.push({label:'pH-mètre',items:[{t:'Noter le pH',a:'nph'}]});if(S.cuve.inn)C.push({label:'Spectrophotomètre (blanc déjà fait)',items:[{t:'Noter A',a:'na'}]});
  if(Object.keys(S.A).length>=5)C.push({label:'Exploitation',items:[{inp:'pk',ph:'pK_i =',u:''},{t:'Vérifier',a:'check'}]});return C},
act(a,S,M,E){if(a==='nph'){const i=+S.e;if(!S.dr[i])E.err('Ajoute d’abord le BBT dans ce tube.','bbt');S.phm[i]=+S.phr.toFixed(2);return E.say('Tube n°'+(i+1)+' : pH = '+E.fr(S.phr,2)+'.')}
  if(a==='na'){const i=S.cuve.c;if(!S.dr[i])E.err('Ce tube ne contient pas de BBT.','bbt');S.A[i]=+S.read.toFixed(3);return E.say('Tube n°'+(i+1)+' : A = '+E.fr(S.read,3)+'.')}
  if(a==='check'){const v=E.inp('pk');S.ans=v;return E.cmp(v,PKI,Math.abs(v-PKI)<=.2)?E.ok('Bravo : à pH = pK_i, les deux formes sont en quantités égales : A = A_max / 2.'):E.err('pK_i est l’abscisse du point où A vaut la moitié de A_max.','pk')}},
hint(S){if(S.dr.some(d=>!d))return 'Ajoute 5 gouttes de BBT dans chaque tube (flacon, puis tube).';if(Object.keys(S.phm).length<N)return 'Mesure le pH de chaque tube (électrode, puis tube, « Noter le pH ») en rinçant l’électrode entre deux tubes.';
  if(Object.keys(S.A).length<N)return 'Mesure l’absorbance de chaque tube : tube → cuve, papier → cuve, cuve → spectrophotomètre, « Noter A ». Rince la cuve entre deux tubes.';return 'Lis l’abscisse du point d’ordonnée A_max/2 sur la courbe A(pH).'},
bilan(S,M,E){return{items:[[S.dr.every(d=>d===5),'Même quantité d’indicateur dans chaque tube'],[Object.keys(S.phm).length>=N,'pH de chaque tube mesuré'],[!E.has('rince'),'Électrode rincée entre deux mesures'],[Object.keys(S.A).length>=N,'Absorbance de chaque tube mesurée'],[!E.has('trace')&&!E.has('rinceCuve'),'Cuve rincée et essuyée'],[S.ans!=null&&Math.abs(S.ans-PKI)<=.2,'pK_i du BBT','pK_i ≈ 7,1']],
  html:'<p class="small">La zone de virage du BBT s’étend environ de pK_i − 1 à pK_i + 1 : du jaune (forme acide) au bleu (forme basique).</p>'}},
demo:[...Array.from({length:N},(_,i)=>[['c','cg'],['c','t'+i]]).flat(),...Array.from({length:N},(_,i)=>[['c','elec'],['c','t'+i],['a','nph'],['c','elec'],['c','pis'],['c','elec']]).flat(),
  ...Array.from({length:N},(_,i)=>[['c','t'+i],['c','cuve'],['c','pap'],['c','cuve'],['c','cuve'],['c','spec'],['a','na'],['c','cuve'],['f',S=>{S.hand=null}],['c','pis'],['c','cuve']]).flat(),['i','pk','7,1'],['a','check']]};
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
