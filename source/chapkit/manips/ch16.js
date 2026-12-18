{/* Paillasse ch16 : caractéristique d'un panneau photovoltaïque et rendement */
const {t:T,meter}=G;const VOC=6.0,AA=.42,SA=.0100;
const TM={pp:{x:120,y:110,n:'la borne + du panneau'},pm:{x:120,y:230,n:'la borne − du panneau'},aa:{x:270,y:300,n:'la borne A de l’ampèremètre'},ac:{x:320,y:300,n:'la borne COM de l’ampèremètre'},
  vv:{x:420,y:300,n:'la borne V du voltmètre'},vc:{x:470,y:300,n:'la borne COM du voltmètre'},r1:{x:300,y:110,n:'une borne de la boîte de résistances'},r2:{x:400,y:110,n:'l’autre borne de la boîte de résistances'}};
const RV=[1,2,5,10,15,18,20,22,25,27,30,35,40,50,60,80,100,150,200,500,1000];
const DEF={views:[{id:'graph',t:S=>'📈 Graphique'+(S.pts.length?' ('+S.pts.length+')':''),draw:(S,M,E)=>DEF.graph(S,M,E)}],title:'Tracer la caractéristique d’un panneau solaire',kick:'Paillasse virtuelle · conversion photovoltaïque',help:'Prends un fil, puis clique sur deux bornes. Pour retirer un fil, clique sur sa croix ✕ (ou utilise « Retirer le dernier fil » / « Débrancher tout »).',
mission(){const E=Math.round(600+Math.random()*300);return{E,Isc:.30*E/1000}},
init(){return{wires:[],wp:null,ri:8,lamp:false,sens:null,pts:[],ans:{},view:'bench',pu:false}},
missionHTML:M=>`<p><b>Mission :</b> trace la caractéristique I(U) d’un panneau photovoltaïque de surface <b>S = 100 cm²</b> éclairé par une lampe, en faisant varier la résistance de charge. Déduis la <b>puissance maximale</b> et le <b>rendement</b> η = P<sub>max</sub> / (E × S).</p>`,
objs(S){const o=Object.entries(TM).map(([id,t])=>({id,name:t.n,box:[t.x-10,t.y-10,20,20]}));o.push({id:'fil',name:'un fil',box:[20,384,80,28],pick:true},{id:'sens',name:'le solarimètre',box:S.sens==='pan'?[60,140,30,30]:[520,350,50,34],pick:true},{id:'pan',name:'le panneau',box:[40,90,80,160]});
  S.wires.forEach((w,i)=>{const a=TM[w[0]],b=TM[w[1]];o.push({id:'w'+i,name:'ce fil (retirer)',box:[(a.x+b.x)/2-11,(a.y+b.y)/2+37.5-11,22,22],nosel:true})});return o},
I(U,M,S){return M.Isc*(S.lamp?1:.02)*(1-Math.exp((U-VOC)/AA))},
op(S,M){const uf=(extra)=>{const p={};Object.keys(TM).forEach(k=>p[k]=k);const f=x=>p[x]===x?x:(p[x]=f(p[x]));S.wires.concat(extra||[]).forEach(([a,b])=>{const ra=f(a),rb=f(b);if(ra!==rb)p[ra]=rb});return k=>f(k)};const n=uf(),same=(a,b)=>n(a)===n(b);
  if(same('pp','pm'))return{short:true};
  const pair=(a,b,c,d)=>(same(a,c)&&same(b,d))||(same(a,d)&&same(b,c));
  if(pair('aa','ac','pp','pm'))return{ampPar:true};
  // boucle série panneau / ampèremètre / résistance (dans un ordre quelconque)
  const T=['pp','pm','aa','ac','r1','r2'],el={pp:'P',pm:'P',aa:'A',ac:'A',r1:'R',r2:'R'},nodes={};T.forEach(t=>{(nodes[n(t)]=nodes[n(t)]||[]).push(t)});const ns=Object.values(nodes);
  const loop=ns.length===3&&ns.every(g=>g.length===2&&el[g[0]]!==el[g[1]]);
  if(!loop&&same('aa','ac')===false&&pair('aa','ac','r1','r2')&&(same('pp','r1')||same('pp','r2')||same('pm','r1')||same('pm','r2')))return{ampR:true};
  let pot;const vm=pt=>{if(!pt)return null;const a=pt(n('vv')),b=pt(n('vc'));return a==null||b==null?0:a-b};
  if(!loop){const m=uf([['r1','r2'],['aa','ac']]);if(m('pp')===m('pm')){if(pair('r1','r2','pp','pm')){const R=RV[S.ri];let lo=0,hi=VOC+1;for(let i=0;i<50;i++){const u=(lo+hi)/2;if(u/R>this.I(u,M,S))hi=u;else lo=u}const U=(lo+hi)/2,P={[n('pp')]:U,[n('pm')]:0};const V=vm(k=>k in P?P[k]:null);return{open:true,noAmp:true,V}}return{open:true,V:0}}const Voc=VOC*(S.lamp?1:.6),pt=k=>{const r=[...Object.keys(TM)].find(t=>n(t)===k);if(!r)return null;return m(r)===m('pp')?Voc:m(r)===m('pm')?0:null};const V=vm(pt);return{open:true,V,voltPar:V!=null&&Math.abs(V)>1e-6}}
  const R=RV[S.ri];let lo=0,hi=VOC+1;for(let i=0;i<50;i++){const u=(lo+hi)/2;if(u/R>this.I(u,M,S))hi=u;else lo=u}const U=(lo+hi)/2,I=U/R;
  const gp=ns.find(g=>g.includes('pp')),gm=ns.find(g=>g.includes('pm')),gmid=ns.find(g=>g!==gp&&g!==gm);
  const ampFirst=gp.includes('aa')||gp.includes('ac');
  const P={[n(gp[0])]:U,[n(gm[0])]:0,[n(gmid[0])]:ampFirst?U:0};
  // sens du courant dans l'ampèremètre : il entre par la borne reliée au côté +
  const aIn=ampFirst?(gp.includes('aa')?'aa':'ac'):(gmid.includes('aa')?'aa':'ac');const Ia=aIn==='aa'?I:-I;
  const V=vm(k=>k in P?P[k]:null);
  return{ok:true,U,I,Ia,V,voltPar:Math.abs(V-U)<1e-9,voltNeg:Math.abs(V+U)<1e-9}},
draw(S,M,E){let s=`<rect width="600" height="420" style="fill:#f7f8fa"/>`;
  s+=`<rect x="40" y="90" width="80" height="160" rx="4" style="fill:#1f3c6e;stroke:var(--ink);stroke-width:2"/>`;for(let i=1;i<4;i++)s+=`<line x1="40" y1="${90+i*40}" x2="120" y2="${90+i*40}" style="stroke:#5b7bb5"/>`;s+=`<line x1="80" y1="90" x2="80" y2="250" style="stroke:#5b7bb5"/>`+T(80,270,'panneau',{s:10,c:'var(--mut)'});
  s+=`<circle cx="40" cy="30" r="18" style="fill:${S.lamp?'#ffe27a':'#ddd'};stroke:var(--ink)"/>`+T(70,34,S.lamp?'lampe allumée':'lampe éteinte',{s:10,a:'start'});if(S.lamp)s+=`<path d="M48 46L70 90M38 48L50 90" style="stroke:#ffd23f;stroke-width:2;opacity:.7"/>`;
  s+=`<rect x="290" y="96" width="120" height="30" rx="5" style="fill:#f1e3c8;stroke:var(--ink);stroke-width:1.6"/>`+T(350,116,'R = '+RV[S.ri]+' Ω',{s:12,b:1});
  const o=this.op(S,M);s+=meter(240,320,110,60,o.ok?E.fr(o.Ia*1000,1)+' mA':(o.ampPar||o.ampR)?E.fr(M.Isc*(S.lamp?1:.02)*1000,0)+' mA':'0,0 mA','ampèremètre');
  s+=meter(390,320,110,60,o.V!=null?E.fr(o.V,2)+' V':(o.ampPar||o.short)?'0,00 V':'0,00 V','voltmètre');
  for(const[id,t] of Object.entries(TM))s+=`<circle cx="${t.x}" cy="${t.y}" r="6" style="fill:${id==='pp'||id==='aa'||id==='vv'?'#d33':id==='pm'||id==='ac'||id==='vc'?'#222':'#888'};stroke:var(--ink)"/>`;
  S.wires.forEach(([a,b])=>{const p=TM[a],q=TM[b];s+=`<path d="M${p.x} ${p.y}C${p.x} ${p.y+50} ${q.x} ${q.y+50} ${q.x} ${q.y}" style="fill:none;stroke:${[a,b].some(x=>x==='pm'||x==='ac'||x==='vc')?'#222':'#c33'};stroke-width:2.4"/>`});
  S.wires.forEach(([a,b])=>{const p=TM[a],q=TM[b],mx=(p.x+q.x)/2,my=(p.y+q.y)/2+37.5;s+=`<g><circle cx="${mx}" cy="${my}" r="9" style="fill:#fff;stroke:var(--mouvement);stroke-width:1.8"/><path d="M${mx-4} ${my-4}L${mx+4} ${my+4}M${mx+4} ${my-4}L${mx-4} ${my+4}" style="stroke:var(--mouvement);stroke-width:2.2;stroke-linecap:round"/></g>`});
  if(S.wp)s+=`<circle cx="${TM[S.wp].x}" cy="${TM[S.wp].y}" r="11" style="fill:none;stroke:var(--acc);stroke-width:3"/>`;
  s+=`<rect x="24" y="388" width="72" height="22" rx="6" style="fill:var(--card);stroke:var(--line)"/><path d="M32 400q16-8 24 0t28 0" style="fill:none;stroke:#c33;stroke-width:2"/>`;
  const sx=S.sens==='pan'?60:524,sy=S.sens==='pan'?140:352;s+=`<rect x="${sx}" y="${sy}" width="30" height="30" rx="6" style="fill:#333"/><circle cx="${sx+15}" cy="${sy+12}" r="7" style="fill:#ccc"/>`+(S.sens==='pan'?T(sx+15,sy-6,S.lamp?M.E+' W/m²':'0 W/m²',{s:11,b:1,c:'var(--energie)'}):T(547,404,'solarimètre',{s:9,c:'var(--mut)'}));
  return s},
graph(S,M,E){const o=this.op(S,M),pu=S.pu,Im=Math.max(.05,M.Isc*1.15),Pm=Math.max(.05,M.Isc*VOC*.95);
  const nt=(m)=>{const st=[.01,.02,.05,.1,.2,.5,1,2].find(x=>m/x<=7)||1;const t=[];for(let v=0;v<=m+1e-9;v+=st)t.push(+v.toFixed(3));return t};
  const ym=pu?Pm:Im,pts=S.pts.map(p=>[p[0],pu?p[0]*p[1]:p[1]]);
  const P=G.plot(80,46,470,300,[0,6.5],[0,ym],[{pts,dots:1,c:pu?'var(--energie)':'var(--acc)'}],'U (V)',pu?'P (W)':'I (A)',{tx:[0,1,2,3,4,5,6],ty:nt(ym)});
  let s=`<rect width="600" height="420" style="fill:#fff"/>`+P.svg;
  if(o.ok&&S.lamp&&o.Ia>0){const y=pu?o.U*o.I:o.I;s+=`<circle cx="${P.X(o.U)}" cy="${P.Y(Math.min(y,ym))}" r="8" style="fill:none;stroke:var(--mouvement);stroke-width:2.5"/>`}
  s+=T(300,24,(pu?'P(U) : puissance électrique fournie':'Caractéristique I(U) du panneau')+' · '+S.pts.length+' point'+(S.pts.length>1?'s':''),{s:14,b:1});
  s+=T(300,410,o.ok&&S.lamp?'Cercle : point de fonctionnement actuel (R = '+RV[S.ri]+' Ω, U = '+E.fr(o.U,2)+' V, I = '+E.fr(o.Ia*1000,1)+' mA)':'Circuit ouvert ou lampe éteinte : pas de point de fonctionnement',{s:11,c:'var(--mut)'});
  return s},
click(o,S,M,E){if(/^w\d+$/.test(o)&&!S.wp){S.wires.splice(+o.slice(1),1);E.say('Fil retiré.');return true}
  if(S.hand==='fil'&&TM[o]){if(!S.wp){S.wp=o;E.say('Clique sur la seconde borne.');return true}if(S.wp===o){S.wp=null;return true}S.wires.push([S.wp,o]);S.wp=null;S.hand=null;const p=this.op(S,M);if(p.short)E.err('Court-circuit : les deux bornes du panneau sont reliées.','court');else if(p.ampPar)E.err('L’ampèremètre se branche en SÉRIE : branché en dérivation, il court-circuite le panneau.','ampPar');else if(p.ampR)E.err('L’ampèremètre est branché en dérivation sur la résistance : il la court-circuite. Il se branche en SÉRIE, avant ou après la résistance.','ampPar');else E.say('Fil branché.');return true}
  if(TM[o]&&!S.hand){E.say('Prends un fil (en bas à gauche), puis clique sur deux bornes.');return true}return false},
use(h,o,S,M,E){if(h==='sens'&&o==='pan'){S.sens='pan';S.hand=null;return E.say('Solarimètre posé contre le panneau : il mesure l’éclairement (puissance lumineuse reçue par m²).')}return false},
controls(S){const C=[];if(S.view==='graph')C.push({label:'Graphique',items:[{t:S.pu?'Tracer I(U)':'Tracer P(U)',a:'pu'}]});if(S.wires.length&&S.view!=='graph')C.push({label:'Câblage',items:[{t:'Retirer le dernier fil',a:'undo'},{t:'Débrancher tout',a:'unw'}]});C.push({label:'Éclairage',items:[{t:S.lamp?'Éteindre la lampe':'Allumer la lampe',a:'lamp'}]},{label:'Boîte de résistances',items:[{t:'◀ R plus petite',a:'r-'},{t:'R plus grande ▶',a:'r+'},{t:'Noter (U ; I)',a:'note'}]});
  if(S.pts.length>=8)C.push({label:'Exploitation',items:[{inp:'pm',ph:'P_max =',u:'W'},{inp:'eta',ph:'η =',u:'%'},{t:'Vérifier',a:'check'}]});return C},
act(a,S,M,E){if(a==='pu'){S.pu=!S.pu;return E.redraw()}if(a==='undo'){S.wires.pop();S.wp=null;return E.say('Dernier fil retiré.')}if(a==='unw'){S.wires=[];S.wp=null;return E.say('Tous les fils sont débranchés.')}if(a==='lamp'){S.lamp=!S.lamp;return E.redraw()}if(a==='r-'||a==='r+'){S.ri=Math.max(0,Math.min(RV.length-1,S.ri+(a==='r+'?1:-1)));return E.redraw()}
  if(a==='note'){const o=this.op(S,M);if(o.noAmp)return E.err('Il manque l’ampèremètre : il faut le placer en série dans la boucle (avant ou après la résistance) pour mesurer I.','circuit');if(!o.ok)return E.err('Le circuit n’est pas fermé correctement : le panneau, l’ampèremètre et la résistance doivent former une seule boucle (ampèremètre en série, avant ou après la résistance).','circuit');if(!S.lamp)return E.say('Allume la lampe !');if(o.Ia<0)return E.err('L’ampèremètre affiche une valeur négative : le courant entre par sa borne COM. Inverse ses deux fils (le courant doit entrer par A).','ampInv');if(o.voltNeg)return E.err('Le voltmètre affiche une tension négative : inverse ses fils (V du côté de la borne + du panneau).','voltInv');if(!o.voltPar)return E.err('Le voltmètre doit mesurer la tension U aux bornes du panneau (ou, ce qui revient au même, aux bornes de la résistance).','volt');
    if(S.pts.some(p=>p[2]===S.ri))return E.say('Ce point est déjà noté : change R.');S.pts.push([+o.U.toFixed(2),+o.I.toFixed(4),S.ri]);S.pts.sort((a,b)=>a[0]-b[0]);return E.say('U = '+E.fr(o.U,2)+' V ; I = '+E.fr(o.I*1000,1)+' mA ; P = '+E.fr(o.U*o.I,3)+' W.')}
  if(a==='check'){const pm=E.inp('pm'),eta=E.inp('eta');S.ans={pm,eta};let best=0;for(let u=0;u<VOC;u+=.01)best=Math.max(best,u*this.I(u,M,{lamp:true}));const ref=best;const Ei=S.sens==='pan'?M.E:null;
    if(!Ei)return E.err('Il faut mesurer l’éclairement E avec le solarimètre, posé contre le panneau.','sens');const okP=E.cmp(pm,ref,Math.abs(pm-ref)/ref<.08),okE=Math.abs(eta-pm/(Ei*SA)*100)<1.2&&okP;S.ref=ref;
    return okP&&okE?E.ok('Bravo : P_max ≈ '+E.fr(ref,2)+' W et η = P_max / (E S) ≈ '+E.fr(ref/(Ei*SA)*100,1)+' %.'):E.err(!okP?'P_max : la plus grande valeur de U × I parmi tes points.':'η = P_max / (E × S), avec S = 1,00×10⁻² m².','res')}},
hint(S,M){const o=this.op(S,M);if(!o.ok)return 'Une seule boucle : + du panneau → ampèremètre (entrée A, sortie COM) → résistance → − du panneau. L’ampèremètre peut aussi être placé après la résistance.';if(o.Ia<0)return 'Le courant doit entrer dans l’ampèremètre par la borne A.';if(!o.voltPar)return 'Voltmètre en dérivation, V côté +, COM côté − : aux bornes du panneau ou aux bornes de la résistance (c’est la même tension).';
  if(!S.lamp)return 'Allume la lampe.';if(S.sens!=='pan')return 'Pose le solarimètre contre le panneau pour connaître l’éclairement E.';if(S.pts.length<8)return 'Fais varier R (de petites à grandes valeurs) et note (U ; I) à chaque fois.';return 'Calcule P = U × I pour chaque point : P_max est le maximum. Puis η = P_max / (E × S).'},
bilan(S,M,E){let best=0;for(let u=0;u<VOC;u+=.01)best=Math.max(best,u*this.I(u,M,{lamp:true}));return{items:[[!E.has('ampPar')&&!E.has('court')&&!E.has('ampInv'),'Ampèremètre branché en série'],[this.op(S,M).voltPar,'Voltmètre branché en dérivation (panneau ou résistance)'],[S.sens==='pan','Éclairement mesuré au niveau du panneau','E = '+M.E+' W/m²'],[S.pts.length>=8,'Caractéristique I(U) tracée',S.pts.length+' points'],[S.ans.pm!=null&&Math.abs(S.ans.pm-best)/best<.08,'Puissance maximale','P_max ≈ '+E.fr(best,2)+' W'],[S.ans.eta!=null&&Math.abs(S.ans.eta-S.ans.pm/(M.E*SA)*100)<1.2,'Rendement','η ≈ '+E.fr(best/(M.E*SA)*100,1)+' %']],
  html:'<p class="small">Le panneau convertit l’énergie lumineuse en énergie électrique ; le reste est dissipé sous forme thermique.</p>'}},
demo:[...[['pp','aa'],['ac','r1'],['r2','pm'],['vv','pp'],['vc','pm']].map(([a,b])=>[['c','fil'],['c',a],['c',b]]).flat(),['a','lamp'],['c','sens'],['c','pan'],['f',S=>{S.ri=0}],...Array.from({length:14},()=>[['a','note'],['a','r+']]).flat(),
  ['f',(S,M,B)=>{let best=0;for(let u=0;u<VOC;u+=.01)best=Math.max(best,u*DEF.I(u,M,{lamp:true}));B.input('pm',best.toFixed(3).replace('.',','));B.input('eta',(best/(M.E*SA)*100).toFixed(1).replace('.',','))}],['a','check']]};
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
