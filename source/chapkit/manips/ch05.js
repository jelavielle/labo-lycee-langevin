{/* Paillasse ch05 : suivi cinétique par spectrophotométrie (formation de I₂) */
const {t:T,beaker,pissette,spectro}=G;
const I2=a=>`rgba(170,95,20,${Math.min(.8,.05+a*.55).toFixed(3)})`;
const DEF={views:[{id:'graph',t:S=>'📈 A = f(t)'+(S.pts.length?' ('+S.pts.length+')':''),empty:'Lance le suivi au spectrophotomètre pour tracer A = f(t).',draw:S=>S.pts.length?G.plot(80,40,470,310,[0,30],[0,1.4],[{pts:S.pts,c:'var(--acc)',w:2.5}],'t (min)','A',{tx:[0,5,10,15,20,25,30],ty:[0,.2,.4,.6,.8,1,1.2,1.4]}).svg:''}],title:'Suivre une transformation lente',kick:'Paillasse virtuelle · cinétique',
mission(){const th=PICK([20,25,30,35,40]),k20=.11+Math.random()*.04;return{th,k:k20*2**((th-20)/10),Amax:1+Math.random()*.15}},
init(){return{bath:20,inB:{ki:false,h2:false},tb:{ki:20,h2:20},mixed:false,tmix:null,t0:null,cuve:{c:null,w:false,inn:false},blank:false,acq:false,tc:0,pts:[],ans:null,wall:0}},
missionHTML:M=>`<p><b>Mission :</b> mélanger une solution d’iodure de potassium acidifiée et de l’eau oxygénée à <b>θ = ${M.th} °C</b>, suivre l’absorbance du diiode formé (λ = 470 nm) et déterminer le <b>temps de demi-réaction t<sub>1/2</sub></b>.</p>`,
objs(S,M){const o=[{id:'ki',name:'le bécher d’iodure de potassium',box:S.inB.ki?[190,300,56,70]:[30,300,60,84],pick:!S.mixed},{id:'h2',name:'le bécher d’eau oxygénée',box:S.inB.h2?[250,300,56,70]:[100,300,60,84],pick:!S.mixed},{id:'bain',name:'le bain thermostaté',box:[180,280,136,104]},
  {id:'cuve',name:'la cuve',box:S.cuve.inn?[514,70,32,74]:[330,300,30,84],pick:!S.cuve.inn},{id:'pis',name:'la pissette',box:[380,290,56,94],pick:true},{id:'pap',name:'le papier absorbant',box:[446,350,56,34],pick:true},{id:'spec',name:'le spectrophotomètre',box:[330,40,250,130]}];
  if(S.mixed)o[0].pick=true;return o},
draw(S,M,E){let s=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
  const A=t=>t<0?0:M.Amax*(1-Math.exp(-(S.kEff||M.k)*t));const amix=S.mixed?A(S.tc):0;
  const disp=S.cuve.inn&&S.cuve.c?(S.cuve.c==='eau'?(S.blank?0:.06):A(S.tc)+(S.blank?0:.06)+(S.cuve.w?0:.04)):null;S.read=disp;
  s+=spectro(330,40,disp==null?'—':E.fr(Math.max(0,disp),3),'λ = 470 nm',S.cuve.inn&&S.cuve.c?(S.cuve.c==='eau'?G.WATER:I2(amix)):'');
  s+=`<rect x="180" y="300" width="136" height="84" rx="8" style="fill:rgba(120,180,240,.25);stroke:var(--ink);stroke-width:2"/>`+T(248,404,'bain à '+S.bath+' °C',{s:11,b:1,c:'var(--mut)'});
  const kx=S.inB.ki?190:30,hx=S.inB.h2?250:100;
  if(!(S.mixed))s+=beaker(hx,S.inB.h2?306:314,56,S.inB.h2?64:70,.5,'rgba(200,220,240,.35)','');
  s+=beaker(kx,S.inB.ki?306:314,56,S.inB.ki?64:70,S.mixed?.8:.4,S.mixed?I2(amix):'rgba(240,240,220,.3)','');
  s+=T(kx+28,S.inB.ki?296:300,S.mixed?'mélange':'KI · '+Math.round(S.tb.ki)+' °C',{s:10,b:1});if(!S.mixed)s+=T(hx+28,S.inB.h2?296:300,'H₂O₂ · '+Math.round(S.tb.h2)+' °C',{s:10,b:1});
  if(!S.cuve.inn)s+=`<rect x="333" y="318" width="24" height="64" rx="2" style="fill:${!S.cuve.c?'var(--card)':S.cuve.c==='eau'?G.WATER:I2(amix)};stroke:var(--ink);stroke-width:1.6"/>`+T(345,404,'cuve',{s:10,c:'var(--mut)'});
  s+=pissette(408,384)+`<rect x="450" y="364" width="48" height="20" rx="4" style="fill:#fff;stroke:var(--line)"/>`+T(474,404,'papier',{s:10,c:'var(--mut)'});
  s+=`<rect x="500" y="190" width="90" height="44" rx="10" style="fill:var(--soft);stroke:var(--ink);stroke-width:1.6"/>`+T(545,218,S.t0==null?'00:00':String(Math.floor(S.tc)).padStart(2,'0')+':'+String(Math.floor(S.tc%1*60)).padStart(2,'0'),{s:18,b:1})+T(545,248,'chronomètre (min:s)',{s:9,c:'var(--mut)'});
  return s},
use(h,o,S,M,E){if(h===null)return false;
  if(h==='ki'||h==='h2'){if(o==='bain'){S.inB[h]=true;S.hand=null;return E.say('Bécher placé dans le bain thermostaté : attends l’équilibre thermique.')}
    if(h==='h2'&&o==='ki'){if(Math.abs(S.tb.ki-M.th)>1||Math.abs(S.tb.h2-M.th)>1){E.err('Les réactifs ne sont pas encore à '+M.th+' °C : attends l’équilibre thermique avant de mélanger.','temp')}S.mixed=true;S.tmix=S.wall;S.tc=0;S.hand=null;return E.say('Mélange réalisé : déclenche le chronomètre tout de suite !')}
    if(h==='ki'&&S.mixed&&o==='cuve'){if(S.cuve.inn)return E.say('Sors d’abord la cuve.');if(S.cuve.c==='eau')S.cuve.c=null;S.cuve.c='mix';S.cuve.w=false;S.hand=null;return E.say('Cuve remplie avec le mélange : essuie-la et place-la vite dans le spectrophotomètre.')}
    return E.say('Pose le bécher dans le bain, ou verse l’eau oxygénée dans le bécher d’iodure pour démarrer la réaction.')}
  if(h==='pis'){if(o==='cuve'){if(S.cuve.c==='mix')return E.say('La cuve contient déjà le mélange.');S.cuve.c='eau';S.cuve.w=false;S.hand=null;return E.say('Cuve remplie d’eau pour le blanc.')}return E.say('La pissette remplit la cuve pour le blanc.')}
  if(h==='pap'){if(o==='cuve'&&!S.cuve.inn){S.cuve.w=true;S.hand=null;return E.ok('Cuve essuyée.')}return E.say('Le papier sert à essuyer la cuve.')}
  if(h==='cuve'){if(o==='spec'){if(!S.cuve.c)return E.say('La cuve est vide.');S.cuve.inn=true;S.hand=null;if(!S.cuve.w)E.err('Cuve non essuyée : les traces faussent l’absorbance.','trace');return E.say('Cuve en place.')}return E.say('La cuve se place dans le spectrophotomètre.')}
  return false},
click(o,S,M,E){if(o==='cuve'&&S.cuve.inn&&!S.hand){S.cuve.inn=false;S.hand='cuve';if(S.acq){S.acq=false;E.say('Acquisition interrompue.')}else E.say('Tu sors la cuve.');return true}return false},
controls(S,M){const C=[{label:'Thermostat du bain',items:[{t:'− 5 °C',a:'b-'},{t:'+ 5 °C',a:'b+'}]},{label:'Chronomètre',items:[{t:'Top départ',a:'chrono'}]}];
  if(S.cuve.inn)C.push({label:'Spectrophotomètre',items:[{t:'Faire le blanc',a:'blank'},{t:'Lancer l’acquisition A(t)',a:'acq'}]});
  if(S.tc>20&&S.pts.length)C.push({label:'Exploitation',items:[{inp:'th',ph:'t₁/₂ =',u:'min'},{t:'Vérifier',a:'check'}]});return C},
act(a,S,M,E){if(a==='b-'||a==='b+'){if(S.mixed)return E.say('La réaction est lancée : ne change plus la température.');S.bath=Math.max(15,Math.min(50,S.bath+(a==='b+'?5:-5)));return E.say('Thermostat réglé à '+S.bath+' °C.')}
  if(a==='chrono'){if(!S.mixed)return E.say('Le chronomètre se déclenche au moment du mélange.');if(S.t0!=null)return;S.t0=S.tmix;if(S.wall-S.tmix>2.5){E.err('Chronomètre déclenché trop tard : la date t = 0 doit être celle du mélange.','chrono')}else E.ok('Chronomètre lancé au mélange : t = 0.');return}
  if(a==='blank'){if(S.cuve.c!=='eau')return E.err('Le blanc se fait avec l’eau (le solvant).','blancFaux');S.blank=true;return E.ok('Blanc fait.')}
  if(a==='acq'){if(S.cuve.c!=='mix')return E.say('Mets le mélange dans la cuve pour suivre la réaction.');if(!S.blank)E.err('Le blanc n’a pas été fait : toutes les absorbances sont décalées.','pasBlanc');if(S.t0==null)E.err('Le chronomètre n’a pas été déclenché au mélange : impossible de dater les mesures.','chrono');S.acq=true;return E.say('Acquisition en cours (le temps est accéléré).')}
  if(a==='check'){const v=E.inp('th'),ref=Math.log(2)/M.k;S.ans=v;return E.cmp(v,ref,Math.abs(v-ref)/ref<=.1)?E.ok('Bravo : t₁/₂ ≈ '+E.fr(ref,1)+' min, lu pour A = A_max/2.'):E.err('t₁/₂ se lit à l’abscisse du point d’ordonnée A_max / 2.','th')}},
tick(dt,S,M,E){S.wall+=dt;let ch=false;for(const k of ['ki','h2']){const tg=S.inB[k]?S.bath:20;if(Math.abs(S.tb[k]-tg)>.05){S.tb[k]+=(tg-S.tb[k])*Math.min(1,dt*.8);ch=true}}
  if(S.mixed){const m=Math.abs(S.bath-M.th)<1&&S.inB.ki?M.k:M.k*2**((S.tb.ki-M.th)/10);S.tc+=dt*3;S.kEff=m;ch=true;if(S.acq&&S.cuve.inn&&S.tc<=30){const A=S.read;if(!S.pts.length||S.tc-S.pts[S.pts.length-1][0]>.25)S.pts.push([S.tc,+Math.max(0,A+(Math.random()-.5)*.008).toFixed(3)])}}
  return ch},
hint(S,M){if(!S.blank)return 'Fais d’abord le blanc : cuve remplie d’eau, essuyée, dans le spectrophotomètre, puis « Faire le blanc ».';if(S.bath!==M.th)return 'Règle le thermostat sur '+M.th+' °C.';
  if(!S.inB.ki||!S.inB.h2)return 'Place les deux béchers dans le bain pour les amener à la température voulue.';if(!S.mixed)return 'Quand les deux béchers sont à '+M.th+' °C, verse l’eau oxygénée dans l’iodure (bécher H₂O₂, puis bécher KI).';
  if(S.t0==null)return 'Déclenche le chronomètre immédiatement !';if(!S.acq)return 'Remplis la cuve avec le mélange (bécher, puis cuve), essuie-la, place-la et lance l’acquisition.';return 'Attends le plateau, puis lis t₁/₂ pour A = A_max / 2.'},
bilan(S,M,E){const ref=Math.log(2)/M.k;return{items:[[S.blank&&!E.has('pasBlanc'),'Blanc réalisé'],[S.bath===M.th&&!E.has('temp'),'Réactifs à la bonne température avant le mélange','θ = '+M.th+' °C'],[S.t0!=null&&!E.has('chrono'),'Chronomètre déclenché au mélange'],[!E.has('trace'),'Cuve essuyée'],[S.pts.length>20,'Courbe A(t) enregistrée jusqu’au plateau'],[S.ans!=null&&Math.abs(S.ans-ref)/ref<=.1,'Temps de demi-réaction','t₁/₂ ≈ '+E.fr(ref,1)+' min']],
  html:'<p class="small">La température est un facteur cinétique : plus elle est élevée, plus t₁/₂ est court.</p>'}},
demo:[['c','pis'],['c','cuve'],['c','pap'],['c','cuve'],['c','cuve'],['c','spec'],['a','blank'],['c','cuve'],['f',(S,M,B)=>{S.hand=null;while(S.bath<M.th)B.act('b+');while(S.bath>M.th)B.act('b-')}],['c','ki'],['c','bain'],['c','h2'],['c','bain'],['t',10],['c','h2'],['c','ki'],['a','chrono'],['c','ki'],['c','cuve'],['c','pap'],['c','cuve'],['c','cuve'],['c','spec'],['a','acq'],['t',11],['i','th',(S,M)=>(Math.log(2)/M.k).toFixed(2).replace('.',',')],['a','check']]};
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
