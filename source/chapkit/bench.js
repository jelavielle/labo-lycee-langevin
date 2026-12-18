/* Paillasse manipulable : l'élève prend le matériel et réalise lui-même la dilution puis la mesure de pH.
   Bench(P,cfg) → {enter,tick}. Toutes les grandeurs sont simulées (volumes, concentrations, pH). */
window.Bench=(P,cfg)=>{
const G=window.G,T=G.t,W=G.W,{beaker,fiole,pipette,bottle,pissette,meter,electrode,drop,zoom,lerp,ease,seg}=G;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',').replace('-','−');
const SC=cfg.scenarios||[[10,100,10],[5,50,10],[4,100,25],[20,100,5],[5,100,20],[2,100,50],[10,50,5],[5,250,50],[25,250,10],[10,250,25]];
const PIPS=[5,10,20,25,50];
const col=(c,C0)=>`rgba(70,140,230,${(.12+.28*Math.min(1,c/C0)).toFixed(3)})`;
let M,S;
function mission(){const sc=PICK(SC),C0=PICK(cfg.c0||[.1,.05,.2,.5]);const F=sc[0],V1=sc[1],V0=sc[2];
  let others=PIPS.filter(x=>x!==V0);others=others.sort(()=>Math.random()-.5).slice(0,2);const rack=[V0,...others].sort((a,b)=>a-b);
  M={F,V1,V0,C0,C1:C0/F,rack};
  S={hand:null,flacon:{tilt:0},A:{v:0,c:C0},B:{v:0,c:0},pip:null,pipAt:'rack',prop:'bench',pv:0,pc:C0,vac:0,
     fv:0,fn:0,stop:false,mixed1:false,flips:0,homog:false,fill:'',elec:'support',read:null,readT:0,
     log:[],flags:{flacon:false,bouche:false,accident:0,trait:false,vide:true},delivered:null,anim:null,hold:null,done:false,msg:'',msgK:'info',dirty:true}}
/* ----- grandeurs dérivées ----- */
const Vp=()=>S.pip?M.rack[S.pip-1]:M.V0;
const tolP=()=>Math.max(.03,Vp()*.003),tolF=()=>Math.max(.08,M.V1*.001);
const fLev=v=>{const k=v/M.V1;return k<=.96?k/.96:1+(k-.96)/.04*.2};
const fc=()=>S.fv?S.fn/S.fv:0;
/* ----- géométrie ----- */
const X={flacon:55,A:105,rack:[195,213,231],prop:268,fiole:330,bouchon:384,pis:422,B:478,elec:563};
const FS=.9,FBY=384,TIP_RACK=383,L=200;
function pipPos(){switch(S.pipAt){case'A-in':return{cx:X.A+32,tip:378};case'A-out':return{cx:X.A+52,tip:300};case'fiole':return{cx:X.fiole,tip:236};case'B':return{cx:X.B+28,tip:300};case'held':return{cx:285,tip:250};default:return{cx:X.rack[S.pip-1],tip:TIP_RACK}}}
/* ----- messages ----- */
function say(t,k='info'){S.msg=t;S.msgK=k;S.dirty=true;renderSide()}
function err(t,code){S.log.push({t,code});say('⚠ '+t,'err')}
/* ----- dessin ----- */
const hit=(o,x,y,w,h,extra='')=>`<rect class="hit" data-o="${o}" x="${x}" y="${y}" width="${w}" height="${h}" rx="10" ${extra}/>`;
function scene(){let s=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
  const a=S.anim,ap=a?Math.min(1,a.t/a.d):0;
  /* flacon S₀ */
  let tilt=0,lift=0;if(a&&a.k==='pourA'){tilt=70*ease(seg(ap,0,.25))*(1-ease(seg(ap,.8,1)));lift=-70*ease(seg(ap,0,.2))*(1-ease(seg(ap,.85,1)))}
  s+=`<g transform="translate(${a&&a.k==='pourA'?40*ease(seg(ap,0,.2))*(1-ease(seg(ap,.85,1))):0},${lift})">`+bottle(X.flacon,384,'S₀',col(M.C0,M.C0),tilt,.7)+`</g>`;
  if(a&&a.k==='pourA'&&ap>.25&&ap<.8)s+=`<path d="M${X.flacon+75} ${300+lift}Q${X.flacon+85} ${290+lift} ${X.A+30} ${330}" style="stroke:${col(M.C0,M.C0)};stroke-width:6;fill:none"/>`;
  s+=T(X.flacon,404,'flacon S₀',{s:11,c:'var(--mut)'});
  /* bécher A */
  s+=beaker(X.A,290,64,94,Math.min(.9,S.A.v/60),col(S.A.c||M.C0,M.C0),'')+T(X.A+32,404,'bécher',{s:11,c:'var(--mut)'});
  /* support de pipettes */
  s+=`<rect x="${X.rack[0]-14}" y="374" width="${X.rack[2]-X.rack[0]+28}" height="10" rx="3" style="fill:var(--line)"/>`;
  M.rack.forEach((v,i)=>{if(S.pip===i+1&&S.pipAt!=='rack')return;s+=pipette(X.rack[i],TIP_RACK-6,L,0,col(M.C0,M.C0),false)});
  M.rack.forEach((v,i)=>{s+=T(X.rack[i],400,String(v),{s:11,b:1,c:'var(--mut)'})});s+=T(X.rack[1],414,'pipettes (mL)',{s:10,c:'var(--mut)'});
  /* propipette posée */
  if(S.prop==='bench')s+=`<g transform="rotate(-70 ${X.prop} 362)"><ellipse cx="${X.prop}" cy="362" rx="13" ry="19" style="fill:var(--acc);opacity:.9"/><rect x="${X.prop-5}" y="376" width="10" height="10" style="fill:var(--acc)"/></g>`+T(X.prop+4,404,'propipette',{s:10,c:'var(--mut)'});
  /* fiole */
  let rot=0;if(a&&a.k==='shake')rot=10*Math.sin(ap*Math.PI*10);if(a&&a.k==='flip')rot=180*(1-Math.cos(2*Math.PI*a.n*ap))/2;
  let ftilt=0;if(a&&a.k==='pourB')ftilt=-75*ease(seg(ap,0,.25))*(1-ease(seg(ap,.8,1)));
  s+=`<g transform="${a&&a.k==='pourB'?`translate(${70*ease(seg(ap,0,.2))*(1-ease(seg(ap,.85,1)))},${-80*ease(seg(ap,0,.2))*(1-ease(seg(ap,.85,1)))}) `:''}rotate(${rot+ftilt} ${X.fiole} 300)">`+fiole(X.fiole,FBY,FS,fLev(S.fv),col(fc()||0,M.C0),'',S.stop)+`</g>`;
  if(a&&a.k==='pourB'&&ap>.25&&ap<.8)s+=`<path d="M${X.fiole+40} 170Q${X.B+10} 190 ${X.B+28} 330" style="stroke:${col(fc(),M.C0)};stroke-width:5;fill:none"/>`;
  s+=T(X.fiole,404,'fiole '+fr(M.V1,1)+' mL',{s:11,c:'var(--mut)'});
  if(!S.stop)s+=`<rect x="${X.bouchon-8}" y="372" width="16" height="12" rx="3" style="fill:var(--acc)"/>`+T(X.bouchon,416,'bouchon',{s:10,c:'var(--mut)'});
  /* pissette */
  const pHeld=S.hand==='pis'&&S.fill;
  if(pHeld){const k=S.hold==='pour'||S.hold==='drip'?1:0,ang=-(35+12*k);
    s+=`<g transform="rotate(${ang} 421 217) translate(842,0) scale(-1,1)">`+pissette(421,267,0).replace(/<text[\s\S]*?<\/text>/g,'')+`</g>`;
    if(S.hold==='pour')s+=`<path d="M338 194Q332 196 ${X.fiole} 212" style="stroke:rgba(120,180,240,.8);stroke-width:4;fill:none"/>`;
    if(S.hold==='drip'&&(performance.now()/180|0)%2)s+=drop(X.fiole,206,'rgba(120,180,240,.8)')}
  else s+=pissette(X.pis,384,0);
  s+=T(X.pis,404,'eau distillée',{s:10,c:'var(--mut)'});
  /* bécher B */
  s+=beaker(X.B,300,56,84,Math.min(.9,S.B.v/50),col(S.B.c,M.C0),'')+T(X.B+28,404,'bécher propre',{s:10,c:'var(--mut)'});
  /* pH-mètre + électrode */
  const disp=S.read==null?'—':fr(S.read,2);s+=meter(440,12,150,78,disp,'pH-mètre');
  s+=`<line x1="590" y1="384" x2="590" y2="120" style="stroke:var(--ink);stroke-width:3"/><line x1="590" y1="124" x2="${X.elec}" y2="124" style="stroke:var(--ink);stroke-width:3"/>`;
  const ey=S.elec==='B'?270:S.elec==='A'?270:130,ex=S.elec==='B'?X.B+38:S.elec==='A'?X.A+44:X.elec;
  s+=`<path d="M${ex} ${ey}Q${ex} 100 ${520} 90" style="stroke:var(--ink);stroke-width:1.6;fill:none"/>`+electrode(ex,ey,100);
  /* pipette en main / en place */
  if(S.pip&&S.pipAt!=='rack'){const p=pipPos();let tip=p.tip,cx=p.cx;if(a&&a.k==='move'){tip=lerp(a.from.tip,p.tip,ease(ap));cx=lerp(a.from.cx,p.cx,ease(ap))}
    s+=pipette(cx,tip,L,S.pv/Vp(),col(S.pc,M.C0),S.prop==='on');
    if((S.hold==='E'||S.hold==='Vfull')&&S.pv>0&&(performance.now()/160|0)%2)s+=drop(cx,tip+12,col(S.pc,M.C0));
    s+=T(cx+22,tip-L*.85+4,'trait',{s:10,a:'start',c:'var(--mut)'})}
  /* loupe */
  if(S.pip&&S.pipAt!=='rack'&&S.pv/Vp()>.8)s+=menZoom((S.pv-Vp())/(tolP()/4),col(S.pc,M.C0),'pipette');
  else if(S.fv>M.V1*.9)s+=menZoom((S.fv-M.V1)/(tolF()/5),col(fc(),M.C0),'fiole');
  /* zones cliquables */
  s+=`<g class="hits">`+hit('flacon',X.flacon-38,270,76,114)+hit('A',X.A-4,282,72,102)+M.rack.map((v,i)=>S.pip===i+1&&S.pipAt!=='rack'?'':hit('pip'+(i+1),X.rack[i]-8,180,16,204)).join('')+
    (S.prop==='bench'?hit('prop',X.prop-22,340,44,44):'')+hit('fiole',X.fiole-42,180,84,204)+(!S.stop?hit('bouchon',X.bouchon-12,362,24,22):'')+hit('pis',X.pis-30,290,60,94)+hit('B',X.B-4,292,64,92)+hit('elec',S.elec==='support'?X.elec-12:ex-12,S.elec==='support'?120:ey-10,24,120)+
    (S.pip&&S.pipAt!=='rack'?(()=>{const p=pipPos();return hit('pip',p.cx-12,p.tip-L-40,24,L+40)})():'')+`</g>`;
  /* sélection */
  if(S.hand&&!(S.hand==='pis'&&S.fill)){const b={flacon:[X.flacon-38,270,76,114],pis:[X.pis-30,290,60,94],prop:[X.prop-22,340,44,44],bouchon:[X.bouchon-12,362,24,22],fiole:[X.fiole-42,180,84,204],elec:[ex-14,ey-10,28,120]}[S.hand];
    let bb=b;if(S.hand==='pip'){const p=pipPos();bb=[p.cx-14,p.tip-L-42,28,L+44]}
    if(bb)s+=`<rect x="${bb[0]}" y="${bb[1]}" width="${bb[2]}" height="${bb[3]}" rx="10" style="fill:none;stroke:var(--acc);stroke-width:3;stroke-dasharray:6 4"/>`}
  return s}
/* loupe sur le ménisque : off = écart (px) du bas du ménisque au-dessus du trait */
function menZoom(off,c,what){off=Math.max(-70,Math.min(70,off));const cx=95,cy=80,r=60,y=cy-off;
  return zoom(cx,cy,r,`<rect x="${cx-18}" y="${y-4.5}" width="36" height="140" style="fill:${c}"/><path d="M${cx-18} ${y-4.5}q18 9 36 0" style="fill:var(--card)"/><path d="M${cx-18} ${y-4.5}q18 9 36 0" style="fill:none;stroke:#555;stroke-width:1.4"/><line x1="${cx-40}" y1="${cy}" x2="${cx+40}" y2="${cy}" style="stroke:var(--ink);stroke-width:2.5"/><line x1="${cx-18}" y1="${cy-r}" x2="${cx-18}" y2="${cy+r}" style="stroke:var(--ink);stroke-width:2.5"/><line x1="${cx+18}" y1="${cy-r}" x2="${cx+18}" y2="${cy+r}" style="stroke:var(--ink);stroke-width:2.5"/>`)+T(cx,cy+r+14,'loupe : '+what,{s:11,b:1,c:'var(--acc-ink)'})}
/* ----- actions ----- */
const NAMES={flacon:'le flacon de S₀',pip:'la pipette',prop:'la propipette',pis:'la pissette',bouchon:'le bouchon',fiole:'la fiole jaugée',elec:'l’électrode du pH-mètre',A:'le bécher',B:'le bécher propre'};
function anim(k,d,o={}){S.anim={k,t:0,d,...o};S.dirty=true}
function click(o){if(S.anim||S.done)return;
  if(/^pip\d$/.test(o)&&S.hand&&S.hand!=='pip'&&S.hand!=='prop')return say('Commence par reposer '+NAMES[S.hand]+' (clique dessus).');
  if(/^pip\d$/.test(o)){const i=+o[3];const withProp=S.hand==='prop';if(S.pip&&S.pip!==i){if(S.pv>0)return err('Repose d’abord la pipette que tu utilises (elle contient du liquide).');S.pipAt='rack'}
    S.pip=i;if(S.pipAt==='rack'){S.pipAt='held';S.pv=0}if(withProp){S.prop='on';S.vac=0;S.hand=null;return say('Propipette fixée sur la pipette jaugée de '+M.rack[i-1]+' mL. Ses trois valves : A (chasser l’air), S (aspirer), E (vider).','ok')}S.hand='pip';return say(`Tu tiens la pipette jaugée de ${M.rack[i-1]} mL${S.prop==='on'?' (avec propipette)':''}. Clique sur l’endroit où l’amener.`)}
  if(o==='pip'&&S.hand==='prop'){S.prop='on';S.vac=0;S.hand=null;return say('Propipette fixée sur la pipette. Ses trois valves : A (chasser l’air), S (aspirer), E (vider).','ok')}
  if(o==='pip'&&S.hand&&S.hand!=='pip')return say('Commence par reposer '+NAMES[S.hand]+' (clique dessus).');
  if(o==='pip'){S.hand=S.hand==='pip'?null:'pip';return say(S.hand?'Pipette en main : clique sur un récipient.':'Pipette lâchée.')}
  const h=S.hand;
  if(!h){if(['flacon','pis','prop','bouchon','fiole','elec'].includes(o)){S.hand=o;return say('Tu prends '+NAMES[o]+'. Clique maintenant sur ce avec quoi tu veux l’utiliser.')}
    if(o==='A'||o==='B')return say('C’est '+NAMES[o]+'. Prends d’abord un objet, puis clique sur le bécher.');return}
  if(h===o){S.hand=null;return say('Tu reposes '+NAMES[o]+'.')}
  /* flacon */
  if(h==='flacon'){if(o==='A'){if(S.A.v>30)return say('Le bécher contient déjà assez de solution mère.');anim('pourA',1.8,{done:()=>{S.A.v=Math.max(S.A.v,M.V0*1.6+15);S.A.c=M.C0;S.hand=null;say('Un peu de S₀ est versé dans le bécher : on ne pipette jamais directement dans le flacon.','ok')}});return}
    if(o==='fiole')return err('On ne verse pas la solution mère « à l’œil » dans la fiole : il faut en prélever un volume précis avec une pipette jaugée.','flaconFiole');
    if(o==='B')return err('Le bécher propre servira à la mesure du pH de S₁ : verse plutôt S₀ dans l’autre bécher.','flaconB');
    return say('Le flacon ne s’utilise qu’avec un bécher.')}
  /* propipette */
  if(h==='prop'){if(o==='pip'||/^pip/.test(o)){if(!S.pip)return say('Prends d’abord une pipette.');S.prop='on';S.vac=0;S.hand=null;return say('Propipette fixée sur la pipette. Ses trois valves : A (chasser l’air), S (aspirer), E (vider).','ok')}
    return say('La propipette se fixe en haut de la pipette jaugée.')}
  /* pipette */
  if(h==='pip'){const from=pipPos();
    if(o==='flacon'){S.flags.flacon=true;return err('Jamais de pipette dans le flacon : tu risques de polluer toute la solution mère. Verse d’abord un peu de S₀ dans un bécher.','pipFlacon')}
    if(o==='A'){if(S.A.v<5)return err('Le bécher est vide : verse d’abord un peu de solution mère dedans.','Avide');
      const to=S.pipAt==='A-in'?'A-out':'A-in';S.pipAt=to;anim('move',.6,{from});S.hand=null;return say(to==='A-in'?'Pointe de la pipette dans la solution. Utilise la propipette pour aspirer.':'Pipette sortie du liquide, pointe contre la paroi du bécher : ajuste le niveau avec la valve E.')}
    if(o==='fiole'){if(S.stop)return say('La fiole est bouchée.');S.pipAt='fiole';anim('move',.7,{from});S.hand=null;
      if(S.pv>0){const d=S.pv-Vp();if(Math.abs(d)>tolP()&&!S.flags.trait){S.flags.trait=true;err(`Le bas du ménisque n’était pas sur le trait de jauge (écart ≈ ${fr(d,2)} mL) : le volume prélevé est faux.`,'trait')}}
      return say('Pipette au-dessus de la fiole, pointe contre la paroi. Vide-la avec la valve E (sans souffler la dernière goutte).')}
    if(o==='B')return err('Le bécher propre est réservé à la mesure du pH de la solution fille.','pipB');
    return say('Amène la pipette au-dessus d’un récipient.')}
  /* pissette */
  if(h==='pis'){if(o==='fiole'){if(S.stop)return say('Débouche la fiole pour ajouter de l’eau.');S.fill='on';return say('Pissette au-dessus de la fiole. Maintiens « Verser » ou « Goutte à goutte ». Observe la loupe près du trait.')}
    if(o==='A')return err('Ajouter de l’eau dans le bécher dilue la solution mère : C₀ ne serait plus connue !','eauA');
    if(o==='pip'||/^pip/.test(o))return say('La pipette a déjà été rincée : on peut l’utiliser directement.');
    return say('La pissette sert à compléter la fiole jaugée.')}
  /* bouchon */
  if(h==='bouchon'){if(o==='fiole'){if(S.pipAt==='fiole'){return say('Retire d’abord la pipette de la fiole.')}S.stop=true;S.fill='';S.hand=null;return say('Fiole bouchée. Tu peux l’agiter ou la retourner.','ok')}return say('Le bouchon va sur la fiole.')}
  /* fiole */
  if(h==='fiole'){if(o==='B'){if(S.stop)return say('Débouche d’abord la fiole.');if(S.fv<M.V1*.5)return say('La fiole ne contient pas encore la solution fille.');
      if(!S.homog)err('La solution n’a pas été homogénéisée : la concentration n’est pas la même partout dans la fiole.','pasHomog');
      if(Math.abs(S.fv-M.V1)>tolF())err('La fiole n’a pas été complétée exactement au trait de jauge.','pasTrait');
      anim('pourB',2,{done:()=>{const v=Math.min(40,S.fv-1),c=fc();S.B.v=v;S.B.c=c*(S.homog?1:1+.35*(Math.random()-.3));S.fn=c*(S.fv-v);S.fv-=v;S.hand=null;say('Un peu de S₁ est versé dans le bécher propre. Plonge l’électrode du pH-mètre.','ok')}});return}
    if(o==='A')return err('Ne mélange pas la solution fille avec la solution mère !','fioleA');
    return say('Pour mesurer le pH, verse un peu de S₁ dans le bécher propre.')}
  /* électrode */
  if(h==='elec'){if(o==='B'){if(S.B.v<10)return say('Le bécher propre est vide.');S.elec='B';S.hand=null;S.read=7;S.readT=0;return say('Électrode plongée : attends que la valeur se stabilise.')}
    if(o==='fiole')return err('On ne plonge pas l’électrode dans la fiole jaugée : verse un peu de S₁ dans un bécher.','elecFiole');
    if(o==='A'){S.elec='A';S.hand=null;S.read=7;S.readT=0;return say('Tu mesures le pH de la solution mère S₀.')}
    return say('L’électrode se plonge dans un bécher.')}
  say('Cette action n’est pas possible.')}
function pushAct(k){if(S.anim||S.done)return;
  if(k==='A'){if(S.prop!=='on')return say('Fixe d’abord la propipette sur la pipette.');S.vac=1;return say('Tu appuies sur A en pressant la poire : l’air est chassé.','ok')}
  if(k==='raise'){click('A');return}
  if(k==='Vfull'){if(S.pipAt!=='fiole')return err('« Vider complètement » se fait au-dessus de la fiole jaugée.','videHors');if(!S.pv)return say('La pipette est vide.');S.hold='Vfull';return}
  if(k==='rack'){if(!S.pip)return;if(S.pv>0&&S.pipAt!=='fiole')return err('Vide la pipette avant de la reposer.','reposePleine');S.pipAt='rack';S.pv=0;S.pip=S.pip;S.hand=null;S.prop=S.prop==='on'?'bench':S.prop;S.pip=null;return say('Pipette reposée sur son support.')}
  if(k==='shake'){if(!S.stop)return say('Bouche d’abord la fiole !');anim('shake',1.2,{done:()=>{if(S.fv>M.V1*.4&&S.fv<M.V1-tolF())S.mixed1=true;say('Premier mélange effectué.','ok')}});return}
  if(k==='flip'){if(!S.stop)return say('Bouche d’abord la fiole !');anim('flip',2.4,{n:3,done:()=>{if(Math.abs(S.fv-M.V1)<=tolF()||S.fv>M.V1){S.flips+=3;S.homog=S.flips>=3}else if(S.fv<M.V1-tolF())say('La fiole n’est pas encore complétée au trait : on homogénéise à la fin.');if(S.homog)say('Solution homogène : S₁ est prête.','ok')}});return}
  if(k==='unstop'){if(!S.stop)return;S.stop=false;return say('Fiole débouchée.')}
  if(k==='drop1'){if(S.fill!=='on')return;S.fv+=.05;checkFill();S.dirty=true;return}
  if(k==='stopPis'){S.fill='';S.hand=null;return say('Tu reposes la pissette.')}
  if(k==='reset'){if(S.stop)S.stop=false;S.fv=0;S.fn=0;S.mixed1=false;S.flips=0;S.homog=false;S.flags.over=false;return say('Fiole vidée et rincée : tu peux recommencer la préparation.')}
  if(k==='end')return finish()}
function checkFill(){if(S.fv>M.V1*.9&&!S.mixed1&&!S.flags.nomix){S.flags.nomix=true;err('Avant de compléter près du trait, bouche et agite une première fois (vers les trois quarts).','pasMelange')}
  if(S.fv>M.V1+tolF()&&!S.flags.over){S.flags.over=true;S.hold=null;err('Trait de jauge dépassé : la solution est trop diluée. Vide et rince la fiole pour recommencer.','depasse')}}
/* ----- boucle ----- */
function tick(dt){if(!S)return;let ch=false;
  if(S.anim){S.anim.t+=dt;ch=true;if(S.anim.t>=S.anim.d){const d=S.anim.done;S.anim=null;d&&d()}}
  const h=S.hold;
  if(h==='S'){if(S.prop!=='on'){S.hold=null;err('On n’aspire jamais à la bouche : fixe une propipette.','bouche')}
    else if(S.pipAt!=='A-in'){S.hold=null;say('La pointe de la pipette doit plonger dans la solution du bécher.')}
    else if(S.vac<=0){S.hold=null;say('La poire est pleine d’air : appuie d’abord sur A.')}
    else{const r=Vp()*.32*dt;S.pv+=r;S.vac-=r/(Vp()*1.6);S.A.v=Math.max(0,S.A.v-r);S.pc=S.A.c;ch=true;
      if(S.pv>Vp()*1.17){S.flags.accident++;S.pv=0;S.hold=null;S.prop='bench';err('Trop aspiré : le liquide est monté dans la propipette ! Elle est à rincer et sécher. Recommence le prélèvement.','propipette')}}}
  if(h==='E'||h==='Vfull'){const b=.12*Math.max(1,Vp()/10),r=(h==='Vfull'?Math.max(4,Vp()*.45):b*(1+6*Math.min(1,Math.max(0,(S.pv/Vp()-1.012)/.08))))*dt;const out=Math.min(S.pv,r);S.pv-=out;ch=true;
    if(S.pipAt==='fiole'){S.fv+=out;S.fn+=out*S.pc;if(S.delivered==null)S.delivered=0;S.delivered+=out;S.usedPip=Vp()}else if(S.pipAt==='A-out'||S.pipAt==='A-in')S.A.v+=out;
    if(h==='E'&&S.pipAt==='A-in'){S.hold=null;say('Sors d’abord la pointe du liquide (clique la pipette puis le bécher) pour ajuster goutte à goutte.')}
    if(S.pv<=0){S.pv=0;S.hold=null;if(S.pipAt==='fiole')say('Pipette vidée dans la fiole. La dernière goutte reste dans la pointe : c’est normal. Repose la pipette.','ok')}}
  if(h==='pour'||h==='drip'){if(S.fill!=='on'||S.stop){S.hold=null}else{S.fv+=(h==='pour'?Math.max(4,M.V1*.06):.35)*dt;checkFill();ch=true}}
  if(S.read!=null&&S.elec!=='support'){S.readT+=dt;const tgt=pHof(S.elec==='B'?S.B.c:S.A.c);const k=Math.exp(-S.readT*2.4);const nv=tgt+(7-tgt)*k+(S.readT<3?.02*Math.sin(S.readT*9):0);if(Math.abs(nv-S.read)>.004){S.read=nv;ch=true}}
  if(ch||S.dirty){S.dirty=false;draw()}}
const pHof=c=>c>0?Math.min(7,-Math.log10(c)+.004):7;
/* ----- bilan ----- */
function finish(){const V=S.delivered||0;const ok=(b,t,d)=>`<li class="${b?'okk':'bad'}">${b?'✔':'✘'} ${t}${d?` <small>${d}</small>`:''}</li>`;
  const codes=new Set(S.log.map(l=>l.code));
  const items=[ok(S.usedPip===M.V0,'Bonne pipette jaugée',`V₀ = ${fr(M.V0,1)} mL`),ok(!codes.has('pipFlacon'),'Pas de pipette dans le flacon de solution mère'),ok(!codes.has('bouche')&&!codes.has('propipette'),'Propipette bien utilisée'),
    ok(Math.abs(V-M.V0)<=tolP()*1.5,'Volume prélevé exact',`versé dans la fiole : ${fr(V,2)} mL`),ok(!codes.has('pasMelange'),'Premier mélange avant de compléter'),ok(!codes.has('depasse')&&!codes.has('pasTrait'),'Ménisque sur le trait de la fiole'),ok(!codes.has('pasHomog')&&S.homog,'Solution homogénéisée')].concat(cfg.noPH?[]:[ok(S.read!=null&&S.elec==='B','pH de S₁ mesuré',S.read!=null?'pH = '+fr(S.read,2):'')]);
  const Cth=M.C1,Cobt=S.B.c||fc();
  S.done=true;S.hand=null;
  q('.bscroll').innerHTML=`<p class="lab">Bilan de ta manipulation</p><ul class="bil">${items.join('')}</ul><p>Concentration visée : <b>C₁ = ${SCI(Cth)} ${cfg.unit||'mol/L'}</b>${cfg.noPH?'':', soit pH = '+fr(pHof(Cth),2)+' pour un acide fort'}.</p>${Cobt?`<p>Concentration réellement obtenue : <b>${SCI(Cobt)} ${cfg.unit||'mol/L'}</b>${Math.abs(Cobt/Cth-1)<.01?' : bravo, c’est exact !':' : l’écart vient des gestes signalés ci-dessus.'}</p>`:''}<p class="small">${S.log.length} remarque(s) pendant la manipulation · ${S.hints||0} coup(s) de pouce.</p>`;
  renderCtrl()}
/* ----- interface ----- */
P.innerHTML=`<div class="stagebox bench"><svg viewBox="0 0 600 420" role="img" aria-label="Paillasse : clique sur le matériel pour manipuler"></svg></div>
<div class="side"><p class="kick">Paillasse virtuelle · à toi de manipuler</p><h2>Prépare la solution, comme en vrai</h2><div class="scroll"><div class="bscroll"></div><div class="bctrl"></div></div>
<div class="ctrl"><button class="b-tip">Coup de pouce</button><button class="b-new">🎲 Nouvelle mission</button><button class="b-end">Terminer : voir le bilan</button></div></div>`;
const q=x=>P.querySelector(x),svg=q('svg');
svg.addEventListener('click',e=>{const t=e.target.closest('[data-o]');if(t)click(t.dataset.o)});
function draw(){svg.innerHTML=scene()}
function renderSide(){if(S.done)return;const sc=q('.bscroll');
  sc.innerHTML=`<div class="mission"><p><b>Mission :</b> préparer <b>V₁ = ${fr(M.V1,1)} mL</b> de solution S₁ ${cfg.sol||'d’acide chlorhydrique'} à <b>C₁ = ${SCI(M.C1)} ${cfg.unit||'mol/L'}</b> à partir de la solution mère S₀ à <b>C₀ = ${SCI(M.C0)} ${cfg.unit||'mol/L'}</b>${cfg.noPH?'':', puis mesurer son pH'}.</p></div>
  <p class="small">Clique sur un objet pour le prendre, puis sur l’endroit où tu veux l’utiliser. Clique à nouveau dessus pour le reposer.</p>
  <p class="hand">En main : <b>${S.hand?NAMES[S.hand]:'rien'}</b></p>
  <div class="msg ${S.msgK}" aria-live="polite">${S.msg||'À toi de jouer !'}</div>`;renderCtrl()}
function renderCtrl(){const c=q('.bctrl');let h='';
  if(!S.done){
    if(S.pip&&S.pipAt!=='rack'&&S.prop==='on')h+=`<div class="grp"><span>Propipette</span><button data-a="A">A : chasser l’air</button><button data-h="S">S : aspirer (maintenir)</button><button data-h="E">E : couler goutte à goutte (maintenir)</button>${S.pipAt==='fiole'?'<button data-a="Vfull">E : vider complètement</button>':''}</div>`;
    else if(S.pip&&S.pipAt!=='rack')h+=`<div class="grp"><span>Pipette</span><button data-h="S">Aspirer</button></div>`;
    if(S.pip&&S.pipAt!=='rack')h+=`<div class="grp"><span>Pipette</span><button data-a="rack">Reposer la pipette</button></div>`;
    if(S.fill==='on')h+=`<div class="grp"><span>Pissette</span><button data-h="pour">Verser (maintenir)</button><button data-h="drip">Goutte à goutte (maintenir)</button><button data-a="drop1">1 goutte</button><button data-a="stopPis">Reposer</button></div>`;
    if(S.fv>0)h+=`<div class="grp"><span>Fiole</span>${S.stop?'<button data-a="shake">Agiter</button><button data-a="flip">Retourner 3 fois</button><button data-a="unstop">Déboucher</button>':''}<button data-a="reset">Vider et rincer</button></div>`}
  c.innerHTML=h;
  c.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>pushAct(b.dataset.a));
  c.querySelectorAll('[data-h]').forEach(b=>{const on=e=>{e.preventDefault();if(S.anim||S.done)return;if(b.dataset.h==='pour'||b.dataset.h==='drip'){if(S.fill!=='on')return}
      if(b.dataset.h==='E'&&S.pv<=0)return say('La pipette est vide.');S.hold=b.dataset.h;b.classList.add('held');try{b.setPointerCapture(e.pointerId)}catch(_){}},off=()=>{if(S.hold===b.dataset.h)S.hold=null;b.classList.remove('held');renderSide()};
    b.addEventListener('pointerdown',on);b.addEventListener('pointerup',off);b.addEventListener('pointercancel',off);b.addEventListener('lostpointercapture',off);
    b.addEventListener('keydown',e=>{if(e.key===' '||e.key==='Enter'){if(!e.repeat)on(e)}});b.addEventListener('keyup',e=>{if(e.key===' '||e.key==='Enter')off()})})}
window.addEventListener('pointerup',()=>{if(S&&S.hold&&S.hold!=='Vfull'){S.hold=null;P.querySelectorAll('.held').forEach(b=>b.classList.remove('held'));renderSide()}});
q('.b-new').onclick=()=>{mission();renderSide();draw()};
q('.b-end').onclick=()=>pushAct('end');
q(".b-tip").onclick=()=>{if(S.done)return;S.hints=(S.hints||0)+1;say('💡 '+nextHint())};
function nextHint(){const tp=tolP(),tf=tolF();
  if(S.A.v<5&&S.delivered==null)return 'Commence par verser un peu de S₀ dans le bécher : clique sur le flacon, puis sur le bécher.';
  if(S.delivered==null){
    if(!S.pip||S.pipAt==='rack')return 'Calcule V₀ = V₁ / F, puis prends la pipette jaugée de ce volume sur le support.';
    if(Vp()!==M.V0)return 'Vérifie ta pipette : il faut prélever V₀ = V₁ / F. Repose-la et prends la bonne.';
    if(S.prop!=='on')return 'Fixe la propipette : clique sur la propipette, puis sur la pipette.';
    if(S.pv<Vp()&&S.pipAt!=='A-in')return 'Plonge la pointe dans la solution : clique sur la pipette, puis sur le bécher.';
    if(S.pv<Vp())return 'Appuie sur A pour chasser l’air, puis maintiens S pour aspirer un peu au-dessus du trait.';
    if(S.pv>Vp()+tp&&S.pipAt==='A-in')return 'Sors la pointe du liquide : clique sur la pipette, puis sur le bécher.';
    if(S.pv>Vp()+tp)return 'Maintiens E et relâche dès que le bas du ménisque touche le trait (regarde la loupe).';
    return 'Le volume est ajusté : amène la pipette au-dessus de la fiole (clique la pipette, puis la fiole) et vide-la.'}
  if(S.pip&&S.pv>.01)return 'Vide complètement la pipette dans la fiole avec la valve E.';
  if(S.pip&&S.pipAt!=='rack')return 'Repose la pipette sur son support.';
  if(S.fv<M.V1*.7)return 'Ajoute de l’eau distillée jusqu’aux trois quarts : clique sur la pissette, puis sur la fiole.';
  if(!S.mixed1&&S.fv<M.V1-tf)return 'Bouche la fiole (bouchon, puis fiole) et agite pour un premier mélange.';
  if(S.fv<M.V1-tf)return (S.stop?'Débouche la fiole, puis c':'C')+'omplète goutte à goutte jusqu’à ce que le bas du ménisque soit sur le trait (loupe).';
  if(!S.homog)return 'Bouche la fiole et retourne-la plusieurs fois pour homogénéiser.';
  if(cfg.noPH)return 'Ta solution S₁ est prête : clique sur « Terminer : voir le bilan ».';
  if(S.B.v<10)return (S.stop?'Débouche la fiole, puis v':'V')+'erse un peu de S₁ dans le bécher propre : clique sur la fiole, puis sur le bécher propre.';
  if(S.elec!=='B')return 'Plonge l’électrode : clique sur l’électrode, puis sur le bécher propre.';
  return 'Attends que la valeur se stabilise, puis clique sur « Terminer : voir le bilan ».'}
mission();renderSide();draw();
window.__BENCH={get S(){return S},get M(){return M},click,pushAct,tick};
return{enter(){S.dirty=true},tick}};
