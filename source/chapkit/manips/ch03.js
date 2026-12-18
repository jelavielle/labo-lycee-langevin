{/* Paillasse ch03 : titrage pH-métrique avec une burette */
const {t:T,beaker,pissette,burette,meter,electrode,zoom,drop}=G;
const SODE='rgba(150,190,240,.45)',ACI='rgba(240,200,120,.28)',BX=300,BT=40,BL=230;
const Kw=1e-14;
function pHof(Ca,Va,Cb,Vb,Ka){const Vt=Va+40+Vb,na=Cb*Vb/Vt,ca=Ca*Va/Vt;let lo=-14,hi=0;for(let i=0;i<60;i++){const m=(lo+hi)/2,h=10**m;const f=na+h-Kw/h-(Ka?ca*Ka/(Ka+h):ca);if(f>0)hi=m;else lo=m}return -(lo+hi)/2}
const DEF={views:[{id:'graph',t:S=>'📈 Courbe pH = f(V)'+(S.pts.length?' ('+S.pts.length+')':''),empty:'Verse la solution titrante et note le pH pour tracer la courbe.',draw:S=>S.pts.length?G.plot(80,40,470,310,[0,25],[0,14],[{pts:S.pts,dots:1,c:'var(--acc)'}],'V versé (mL)','pH',{tx:[0,5,10,15,20,25],ty:[0,2,4,6,8,10,12,14]}).svg.replace(/r="6"/g,'r="4.5"'):''}],title:'Titrer une solution d’acide',kick:'Paillasse virtuelle · titrage pH-métrique',
mission(){const weak=Math.random()<.5;return{weak,Ka:weak?10**-4.76:0,nom:weak?'acide éthanoïque':'acide chlorhydrique',Ca:Math.round((.06+Math.random()*.09)*1000)/1000,Cb:.100,Va:10.0}},
init(M){return{rW:false,rS:false,r:null,bub:false,under:null,tit:{x:470,bar:false},stir:false,elec:'sup',Vt:0,pts:[],r0:null,cbEff:M.Cb,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> le bécher contient <b>V<sub>A</sub> = 10,0 mL</b> d’une solution d’<b>${M.nom}</b> (et de l’eau). Titre-la par la soude à <b>C<sub>B</sub> = 0,100 mol/L</b> en suivant le pH, puis détermine sa concentration C<sub>A</sub>.</p>`,
objs(S,M){return[{id:'fl',name:'le bécher de soude',box:[22,300,76,84],pick:true},{id:'pis',name:'la pissette d’eau distillée',box:[160,290,56,94],pick:true},
  {id:'bur',name:'la burette',box:[BX-14,BT-4,28,BL+40]},{id:'pou',name:'le bécher poubelle',box:S.under==='pou'?[BX-36,300,72,72]:[372,318,60,66],pick:true},{id:'tit',name:'le bécher à titrer',box:S.under==='tit'?[BX-40,292,80,80]:[440,300,76,84],pick:true},
  {id:'bar',name:'le barreau aimanté',box:[530,362,40,22],pick:!S.tit.bar},{id:'elec',name:'l’électrode du pH-mètre',box:S.elec==='in'?[BX+14,200,24,120]:[552,110,24,130],pick:true}]},
draw(S,M,E){let s=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
  s+=`<rect x="${BX+30}" y="376" width="100" height="8" rx="3" style="fill:var(--ink)"/><line x1="${BX+60}" y1="376" x2="${BX+60}" y2="20" style="stroke:var(--ink);stroke-width:5"/><line x1="${BX+60}" y1="80" x2="${BX+8}" y2="80" style="stroke:var(--ink);stroke-width:3"/>`;
  s+=`<rect x="${BX-60}" y="372" width="120" height="12" rx="4" style="fill:var(--soft);stroke:var(--ink);stroke-width:1.6"/><circle cx="${BX+46}" cy="378" r="3" style="fill:${S.stir?'#2e9d5b':'var(--mut)'}"/>`;
  const lev=S.r==null?0:Math.max(0,Math.min(1.08,1-S.r/25));s+=burette(BX,BT,Math.min(1,lev),SODE,BL);if(S.r!=null&&S.r<0)s+=`<rect x="${BX-7}" y="${BT+8+S.r/25*(BL-16)}" width="14" height="${-S.r/25*(BL-16)}" style="fill:${SODE}"/>`;
  if(S.bub)s+=`<circle cx="${BX}" cy="${BT+BL+16}" r="3" style="fill:#fff;stroke:var(--ink);stroke-width:1"/>`;
  if((S.hold==='open'||S.hold==='drip'||E.ap('chase'))&&(performance.now()/150|0)%2)s+=drop(BX,BT+BL+38,SODE);
  s+=beaker(26,316,68,68,.6,SODE,'')+`<path d="M26 318l-8 -6" style="stroke:var(--ink);stroke-width:2.4;stroke-linecap:round"/>`+T(60,404,'soude',{s:10,c:'var(--mut)'});s+=pissette(188,384)+T(188,404,'eau',{s:10,c:'var(--mut)'});
  const pou=S.under==='pou'?[BX-34,304]:[374,320],tit=S.under==='tit'?[BX-38,296]:[442,304];
  s+=beaker(pou[0],pou[1],60,68,.18,'rgba(150,150,150,.25)','')+T(pou[0]+30,404,'poubelle',{s:10,c:'var(--mut)'});
  s+=beaker(tit[0],tit[1],76,76,.6,ACI,'')+T(tit[0]+38,404,'à titrer',{s:10,c:'var(--mut)'});
  if(S.tit.bar)s+=`<rect x="${tit[0]+28}" y="${tit[1]+66}" width="20" height="5" rx="2.5" transform="rotate(${S.stir?(performance.now()/3)%360:0} ${tit[0]+38} ${tit[1]+68})" style="fill:var(--ink)"/>`;else s+=`<rect x="540" y="372" width="20" height="6" rx="3" style="fill:var(--ink)"/>`+T(550,404,'barreau',{s:10,c:'var(--mut)'});
  /* pH-mètre */
  const ph=S.elec==='in'&&S.under==='tit'?S.ph:null;s+=meter(440,12,150,78,ph==null?'—':E.fr(ph,2),'pH-mètre');
  const ex=S.elec==='in'?BX+26:564,ey=S.elec==='in'?210:120;s+=`<path d="M${ex} ${ey}Q${ex} 100 520 90" style="stroke:var(--ink);stroke-width:1.6;fill:none"/>`+electrode(ex,ey,110);
  /* loupe du zéro */
  if(S.r!=null&&S.r<1.2&&!S.pts.length){const cy=180,cx=100,off=-S.r*40;s+=zoom(cx,cy,55,`<rect x="${cx-16}" y="${cy+off-4.5}" width="32" height="120" style="fill:${SODE}"/><path d="M${cx-16} ${cy+off-4.5}q16 9 32 0" style="fill:var(--card)"/><path d="M${cx-16} ${cy+off-4.5}q16 9 32 0" style="fill:none;stroke:#555;stroke-width:1.4"/><line x1="${cx-30}" y1="${cy}" x2="${cx+30}" y2="${cy}" style="stroke:var(--ink);stroke-width:2.5"/><line x1="${cx-16}" y1="${cy-55}" x2="${cx-16}" y2="${cy+55}" style="stroke:var(--ink);stroke-width:2.5"/><line x1="${cx+16}" y1="${cy-55}" x2="${cx+16}" y2="${cy+55}" style="stroke:var(--ink);stroke-width:2.5"/>`)+T(cx+40,cy+4,'0',{s:13,b:1,a:'start'})+T(cx,cy+70,'loupe : zéro',{s:11,b:1,c:'var(--acc-ink)'})}
  if(S.r!=null&&S.r>=0)s+=T(BX+70,170,'V lu = '+E.fr(S.r,2)+' mL',{s:12,b:1,a:'start'});
  return s},
use(h,o,S,M,E){
  if(h===null)return false;
  if(h==='pis'){if(o==='bur'){if(S.r!=null&&S.r<20)return E.say('La burette est déjà remplie.');S.rW=true;S.hand=null;return E.say('Burette rincée à l’eau distillée (robinet ouvert au-dessus de la poubelle).')}if(o==='tit')return E.say('Inutile : le volume d’eau ajouté au bécher ne change pas la quantité d’acide.');return E.say('La pissette sert à rincer.')}
  if(h==='fl'){if(o==='bur'){
      if(!S.rS){S.rS=true;S.hand=null;if(!S.rW)E.err('Rince d’abord la burette à l’eau distillée, puis avec la soude.','rinceEau');return E.ok('Burette rincée avec un peu de soude (on vide à la poubelle) : elle ne diluera pas la solution titrante.')}
      if(S.under!=='pou'&&S.under!==null)return E.say('Place la poubelle sous la burette pendant le remplissage.');S.r=-1.6;S.bub=true;S.hand=null;S.cbEff=S.rS?M.Cb:M.Cb*.96;return E.ok('Burette remplie au-dessus du zéro, en versant doucement grâce au bec du bécher. Chasse la bulle, puis ajuste le zéro.')}
    if(o==='tit')return E.err('On ne verse pas la soude « à l’œil » : il faut mesurer le volume versé avec la burette.','direct');return E.say('Ce bécher de soude sert à rincer puis à remplir la burette.')}
  if(h==='pou'||h==='tit'){if(o==='bur'){if(S.under&&S.under!==h){return E.say('Il y a déjà un bécher sous la burette : reprends-le d’abord.')}S.under=h;S.hand=null;return E.say(h==='pou'?'Bécher poubelle sous la burette.':'Bécher à titrer sur l’agitateur, sous la burette.')}return E.say('Pose le bécher sous la burette (clique la burette).')}
  if(h==='bar'){if(o==='tit'){S.tit.bar=true;S.hand=null;return E.ok('Barreau aimanté dans le bécher.')}return E.say('Le barreau va dans le bécher à titrer.')}
  if(h==='elec'){if(o==='tit'){if(S.under!=='tit')return E.say('Place d’abord le bécher à titrer sous la burette.');S.elec='in';S.hand=null;return E.ok('Électrode plongée (sans toucher le barreau).')}return E.say('L’électrode se plonge dans le bécher à titrer.')}
  return false},
click(o,S,M,E){if((o==='pou'||o==='tit')&&!S.hand&&S.under===o){S.under=null;if(o==='tit'&&S.elec==='in')S.elec='sup';S.hand=o;E.say('Tu reprends le bécher.');return true}if(o==='elec'&&S.elec==='in'&&!S.hand){S.elec='sup';E.say('Électrode remise sur son support.');return true}return false},
controls(S,M){const C=[];if(S.r!=null){C.push({label:'Robinet de la burette',items:[{t:'Ouvrir (maintenir)',h:'open'},{t:'Goutte à goutte (maintenir)',h:'drip'},{t:'Chasser la bulle',a:'chase'}]})}
  if(S.under==='tit')C.push({label:'Agitateur',items:[{t:S.stir?'Arrêter l’agitation':'Mettre l’agitation',a:'stir'}]});
  if(S.under==='tit'&&S.elec==='in')C.push({label:'Mesures',items:[{t:'Noter (V ; pH)',a:'note'}]});
  if(S.pts.length>=8)C.push({label:'Exploitation',items:[{inp:'ve',ph:'V_E =',u:'mL'},{inp:'ca',ph:'C_A =',u:'mol/L'},{t:'Vérifier',a:'check'}]});return C},
act(a,S,M,E){if(a==='stir'){if(!S.tit.bar&&!S.stir)return E.say('Mets d’abord le barreau aimanté dans le bécher.');S.stir=!S.stir;return E.say(S.stir?'Agitation douce en marche.':'Agitation arrêtée.')}
  if(a==='chase'){if(!S.bub)return E.say('Il n’y a pas de bulle d’air sous le robinet.');if(S.under!=='pou')return E.err('On chasse la bulle au-dessus du bécher poubelle !','bullePou');E.anim('chase',.8,{done:()=>{S.bub=false;S.r+=.6;E.ok('Bulle chassée (robinet ouvert en grand un court instant).')}});return}
  if(a==='note'){if(S.r0==null)return;if(!S.stir&&!E.has('agit'))E.err('Sans agitation, la solution n’est pas homogène : la mesure de pH est fausse.','agit');const V=+S.r.toFixed(2);if(S.pts.some(p=>Math.abs(p[0]-V)<.01))return E.say('Ce volume est déjà noté : verse encore un peu de soude.');S.pts.push([V,+S.ph.toFixed(2)]);S.pts.sort((a,b)=>a[0]-b[0]);return E.say('Noté : V = '+E.fr(V,2)+' mL ; pH = '+E.fr(S.ph,2)+'.')}
  if(a==='check'){const ve=E.inp('ve'),ca=E.inp('ca'),VE=M.Ca*M.Va/M.Cb;S.ans={ve,ca};const okV=E.cmp(ve,VE,Math.abs(ve-VE)<=.35),okC=E.cmp(ca,M.Ca,Math.abs(ca-M.Ca)/M.Ca<=.05);
    if(okV&&okC)return E.ok('Bravo : V_E ≈ '+E.fr(VE,1)+' mL et C_A = C_B V_E / V_A = '+E.fr(M.Ca,3)+' mol/L.');return E.err(!okV?'V_E se lit au maximum de la dérivée dpH/dV ou par la méthode des tangentes parallèles.':'À l’équivalence : C_A V_A = C_B V_E.','resultat')}},
tick(dt,S,M,E){let ch=false;
  if(S.hold==='open'||S.hold==='drip'){if(S.r==null){S.hold=null;return}const dv=(S.hold==='open'?.7:.05)*dt;
    if(!S.under){S.hold=null;E.err('Il n’y a pas de bécher sous la burette !','renverse');return true}
    S.r+=dv;if(S.bub&&S.under==='tit'){S.bub=false;S.bubV=.3;E.err('La bulle d’air n’a pas été chassée : le volume lu ne correspond pas au volume versé.','bulle')}
    if(S.under==='tit'){if(S.r0==null){S.r0=S.r-dv;if(Math.abs(S.r0)>.05)E.err('Le zéro n’était pas ajusté : bas du ménisque sur la graduation 0 avant de titrer.','zero')}let d=dv;if(S.bubV>0){const k=Math.min(S.bubV,d);S.bubV-=k;d-=k}S.Vt+=d}
    if(S.r>25){S.r=25;S.hold=null;E.say('La burette est vide.')}ch=true}
  const ph=pHof(M.Ca,M.Va,S.cbEff,S.Vt,M.Ka);const tgt=S.stir?ph:ph-.25*Math.sin(performance.now()/700);if(S.ph==null||Math.abs(S.ph-tgt)>.005){S.ph=S.ph==null?tgt:S.ph+(tgt-S.ph)*Math.min(1,dt*6);ch=true}
  return ch},
hint(S,M){if(!S.rW)return 'Rince la burette : pissette puis burette.';if(!S.rS)return 'Rince la burette avec un peu de soude : bécher de soude, puis burette.';
  if(S.r==null)return 'Place le bécher poubelle sous la burette, puis remplis-la : bécher de soude, puis burette.';if(S.bub)return 'Chasse la bulle d’air au-dessus de la poubelle.';
  if(Math.abs(S.r)>.05&&S.r0==null)return 'Ajuste le zéro : maintiens « Goutte à goutte » et relâche quand le bas du ménisque est sur 0 (loupe).';
  if(S.under!=='tit')return 'Reprends la poubelle (clique dessus) et place le bécher à titrer sous la burette.';if(!S.tit.bar)return 'Ajoute le barreau aimanté.';if(S.elec!=='in')return 'Plonge l’électrode dans le bécher.';if(!S.stir)return 'Mets l’agitation en marche.';
  if(S.pts.length<8)return 'Verse la soude par petits ajouts (1 mL, puis goutte à goutte près du saut) et note (V ; pH) après chaque ajout.';return 'Repère l’équivalence (méthode des tangentes parallèles ou maximum de dpH/dV), puis C_A = C_B V_E / V_A.'},
bilan(S,M,E){const VE=M.Ca*M.Va/M.Cb,near=S.pts.filter(p=>Math.abs(p[0]-VE)<1.5).length;
  return{items:[[S.rW&&S.rS&&!E.has('rinceEau'),'Burette rincée à l’eau puis avec la soude'],[!E.has('bulle'),'Bulle d’air chassée'],[!E.has('zero')&&S.r0!=null,'Zéro ajusté (bas du ménisque)'],[S.stir&&!E.has('agit'),'Agitation pendant le titrage'],[S.pts.length>=10&&near>=3,'Mesures resserrées autour de l’équivalence',S.pts.length+' points, dont '+near+' près du saut'],[S.ans.ve!=null&&Math.abs(S.ans.ve-VE)<=.35,'Volume équivalent','V_E = '+E.fr(VE,1)+' mL'],[S.ans.ca!=null&&Math.abs(S.ans.ca-M.Ca)/M.Ca<=.05,'Concentration de l’acide','C_A = '+E.fr(M.Ca,3)+' mol/L']],
    html:`<p class="small">${M.weak?'Acide faible : à la demi-équivalence, pH = pK<sub>A</sub> ≈ 4,8.':'Acide fort : pH = 7 à l’équivalence.'}</p>`}},
demo:[['c','pis'],['c','bur'],['c','fl'],['c','bur'],['c','pou'],['c','bur'],['c','fl'],['c','bur'],['a','chase'],['h','drip',60,(S)=>S.r>=0],['f',S=>{S.r=0}],['c','pou'],['c','pou'],['c','tit'],['c','bur'],['c','bar'],['c','tit'],['c','elec'],['c','tit'],['a','stir'],['t',.5],
  ['f',(S,M,B)=>{const VE=M.Ca*M.Va/M.Cb;const vs=[0,2,4,6];for(let v=8;v<25;v+=Math.abs(v-VE)<1.6?.2:1.5)vs.push(v);for(const v of vs){if(v>24)break;while(S.r<v-.001){S.hold='open';B.tick(Math.min(.05,(v-S.r)/.7+.0001))}S.hold=null;for(let i=0;i<10;i++)B.tick(.1);B.act('note')}}],
  ['i','ve',(S,M)=>(M.Ca*M.Va/M.Cb).toFixed(2).replace('.',',')],['i','ca',(S,M)=>String(M.Ca).replace('.',',')],['a','check']]};
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
