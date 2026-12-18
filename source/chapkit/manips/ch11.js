{/* Paillasse ch11 : diffraction par une fente, mesure de λ */
const {t:T}=G;const AS=[40,60,80,100,120],D=2.00,SX=40,SW=520,MM=120,PXM=SW/MM,SY=40,CXs=SX+SW/2;
const DEF={views:[{id:'graph',t:S=>'📈 L = f(1/a)'+(Object.keys(S.pts).length?' ('+Object.keys(S.pts).length+')':''),empty:'Mesure la largeur L de la tache centrale pour plusieurs fentes.',draw:S=>{const P=Object.entries(S.pts).map(([a,L])=>[1000/(+a),L]);return P.length?G.plot(80,40,470,310,[0,26],[0,75],[{pts:P,dots:1}],'1/a (mm⁻¹)','L (mm)',{tx:[0,5,10,15,20,25],ty:[0,15,30,45,60,75]}).svg.replace(/r="6"/g,'r="4.5"'):''}}],title:'Mesurer la longueur d’onde d’un laser',kick:'Paillasse virtuelle · diffraction',help:'Place une fente, allume le laser, puis clique « Mesurer L » et clique sur les deux bords de la tache centrale.',
mission(){return{lam:PICK([532,633,650])}},
init(){return{slit:null,on:false,mode:'none',c1:null,pts:{},ans:null}},
missionHTML:M=>`<p><b>Mission :</b> l’écran est à <b>D = 2,00 m</b> de la fente. Pour plusieurs fentes de largeur a, mesure la largeur <b>L</b> de la tache centrale, trace L en fonction de 1/a et déduis la <b>longueur d’onde λ</b> du laser (L = 2 λ D / a).</p>`,
objs(S){const o=AS.map((a,i)=>S.slit===a?null:{id:'f'+a,name:'la fente de '+a+' µm',box:[300+i*56,352,44,30],pick:true}).filter(Boolean);o.push({id:'sup',name:'le support de fente',box:[220,180,24,90]});if(S.slit)o.push({id:'fin',name:'la fente en place',box:[220,180,24,90]});o.push({id:'sw',name:'l’interrupteur du laser',box:[30,250,40,24]});return o},
draw(S,M,E){let s=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><rect width="600" height="384" style="fill:#f7f7f5"/>`;
  /* écran vu de face (bande) */
  s+=`<rect x="${SX}" y="${SY}" width="${SW}" height="80" style="fill:#14161a"/>`;
  if(S.on&&S.slit){const L=2*M.lam*1e-9*D/(S.slit*1e-6)*1000;const col=M.lam<560?'80,255,120':'255,60,60';for(let x=0;x<SW;x+=2){const u=(x-SW/2)/PXM,b=Math.PI*u/(L/2);const I=b===0?1:(Math.sin(b)/b)**2;if(I>.004)s+=`<rect x="${SX+x}" y="${SY+10}" width="2" height="60" style="fill:rgba(${col},${Math.min(1,Math.sqrt(I)).toFixed(3)})"/>`}}
  for(let mm=0;mm<=MM;mm++){const x=SX+mm*PXM;s+=`<line x1="${x}" y1="${SY+80}" x2="${x}" y2="${SY+80+(mm%10?5:mm%5?8:12)}" style="stroke:var(--ink);stroke-width:.8"/>`;if(mm%10===0)s+=T(x,SY+106,String(mm-60),{s:10,c:'var(--mut)'})}
  s+=T(SX+SW,SY+122,'écran vu de face (mm)',{s:11,b:1,c:'var(--mut)',a:'end'});
  if(S.c1!=null)s+=`<line x1="${S.c1}" y1="${SY}" x2="${S.c1}" y2="${SY+80}" style="stroke:#fff;stroke-width:2"/>`;
  /* banc vu de côté */
  s+=`<line x1="20" y1="280" x2="580" y2="280" style="stroke:var(--ink);stroke-width:3"/>`;
  s+=`<rect x="30" y="200" width="90" height="34" rx="6" style="fill:#3b3f46"/>`+T(75,222,'laser',{s:12,b:1,c:'#fff'})+`<rect x="34" y="254" width="32" height="16" rx="8" style="fill:${S.on?'#2e9d5b':'#999'}"/>`+T(50,294,S.on?'allumé':'éteint',{s:10,c:'var(--mut)'});
  if(S.on){const col=M.lam<560?'#3ed36b':'#ff3b3b';s+=`<line x1="120" y1="217" x2="${S.slit?232:560}" y2="217" style="stroke:${col};stroke-width:2.5"/>`;if(S.slit)s+=`<path d="M232 217L560 ${217-24}M232 217L560 ${217+24}" style="stroke:${col};stroke-width:1;opacity:.5"/>`}
  s+=`<rect x="226" y="190" width="12" height="90" style="fill:#8b8f96"/>`+(S.slit?`<rect x="222" y="196" width="20" height="44" style="fill:#2b2f36"/>`+T(232,180,'a = '+S.slit+' µm',{s:11,b:1}):'')+T(232,296,'fente',{s:10,c:'var(--mut)'});
  s+=`<rect x="560" y="170" width="10" height="110" style="fill:#ddd;stroke:var(--ink)"/>`+T(565,296,'écran',{s:10,c:'var(--mut)'});
  s+=`<path d="M232 260H565" style="stroke:var(--mut);stroke-dasharray:4 4"/>`+T(400,254,'D = 2,00 m',{s:11,b:1,c:'var(--mut)'});
  AS.forEach((a,i)=>{if(S.slit===a)return;s+=`<rect x="${304+i*56}" y="356" width="36" height="24" rx="3" style="fill:#2b2f36"/>`+T(322+i*56,398,a+' µm',{s:10,c:'var(--mut)'})});
  if(S.mode==='m1'||S.mode==='m2')s+=`<rect x="180" y="132" width="240" height="24" rx="12" style="fill:var(--acc)"/>`+T(300,149,S.mode==='m1'?'clique sur le bord gauche de la tache centrale':'clique sur le bord droit',{s:11,b:1,c:'#fff'});
  return s},
svgClick(x,y,S,M,E){if(S.mode==='m1'){S.c1=x;S.mode='m2';return E.say('Clique maintenant sur le bord droit de la tache centrale.')}if(S.mode==='m2'){const L=Math.abs(x-S.c1)/PXM;S.c1=null;S.mode='none';const Lt=2*M.lam*1e-9*D/(S.slit*1e-6)*1000;
  if(Math.abs(L-Lt)>2)E.err('Mesure imprécise : la tache centrale va d’une extinction à l’autre (premiers minimums de part et d’autre).','mesure');S.pts[S.slit]=+L.toFixed(1);return E.say('a = '+S.slit+' µm : L = '+E.fr(L,1)+' mm.')}return false},
use(h,o,S,M,E){if(h===null){if(o==='sw'){S.on=!S.on;return E.say(S.on?'Laser allumé. Ne regarde jamais le faisceau directement.':'Laser éteint.')}return false}
  if(/^f\d/.test(h)&&(o==='sup'||o==='fin')){if(S.slit)return E.say('Retire d’abord la fente en place.');S.slit=+h.slice(1);S.hand=null;return E.say('Fente de '+S.slit+' µm en place.')}return false},
click(o,S,M,E){if(o==='fin'&&!S.hand){E.say('Fente de '+S.slit+' µm retirée.');S.slit=null;return true}if(o==='sw'&&S.hand){S.on=!S.on;E.say(S.on?'Laser allumé.':'Laser éteint.');return true}return false},
controls(S){const C=[{label:'Mesure',items:[{t:'Mesurer L',a:'mes'}]}];if(Object.keys(S.pts).length>=4)C.push({label:'Exploitation',items:[{inp:'lam',ph:'λ =',u:'nm'},{t:'Vérifier',a:'check'}]});return C},
act(a,S,M,E){if(a==='mes'){if(!S.on||!S.slit)return E.say('Allume le laser et place une fente.');S.mode='m1';return E.say('Clique sur le bord gauche de la tache centrale.')}
  if(a==='check'){const v=E.inp('lam');S.ans=v;return E.cmp(v,M.lam,Math.abs(v-M.lam)/M.lam<.05)?E.ok('Bravo : λ = pente / (2D) ≈ '+M.lam+' nm.'):E.err('La pente de L = f(1/a) vaut 2λD : λ = pente / (2D). Attention aux unités (mm, µm, m).','lam')}},
hint(S){if(!S.slit)return 'Prends une fente et place-la sur le support.';if(!S.on)return 'Allume le laser (interrupteur).';if(Object.keys(S.pts).length<4)return 'Mesure L pour au moins quatre fentes différentes.';return 'Trace L en fonction de 1/a : c’est une droite de pente 2λD.'},
bilan(S,M,E){const n=Object.keys(S.pts).length;return{items:[[n>=4,'Au moins quatre fentes étudiées',n+' fente(s)'],[!E.has('mesure'),'Largeur de la tache centrale mesurée entre les deux extinctions'],[S.ans!=null&&Math.abs(S.ans-M.lam)/M.lam<.05,'Longueur d’onde du laser','λ = '+M.lam+' nm']],
  html:'<p class="small">Mesure : '+Object.entries(S.pts).map(([a,L])=>'a = '+a+' µm → L = '+E.fr(L,1)+' mm').join(' ; ')+'.</p>'}},
demo:[['c','sw'],...AS.slice(0,5).map(a=>[['c','f'+a],['c','sup'],['a','mes'],['p',(S,M)=>[CXs-2*M.lam*1e-9*D/(a*1e-6)*1000/2*PXM,SY+40]],['p',(S,M)=>[CXs+2*M.lam*1e-9*D/(a*1e-6)*1000/2*PXM,SY+40]],['c','fin']]).flat(),['i','lam',(S,M)=>String(M.lam)],['a','check']]};
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
