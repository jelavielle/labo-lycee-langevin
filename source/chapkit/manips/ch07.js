{/* Paillasse ch07 : lance-balle, papier carbone, portée et v₀ */
const {t:T,zoom}=G;const g=9.81,K=90,OX=60,OY=372,X=m=>OX+m*K;
const DEF={title:'Mesurer la vitesse de lancement',kick:'Paillasse virtuelle · tir parabolique',help:'Règle le lanceur, place le papier carbone, tire, puis mesure la portée au mètre ruban.',
mission(){const base=3.2+Math.random()*.4;return{v:[base,base*1.22,base*1.44].map(v=>Math.round(v*100)/100),cr:PICK([1,2,3])}},
init(){return{cran:1,al:30,mode:'none',carb:null,marks:[],fly:null,zoomM:null,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> déterminer la vitesse de lancement <b>v₀</b> du lanceur réglé sur le <b>cran ${M.cr}</b>. La balle part du point O, au niveau du sol. Repère : origine O, axe x horizontal, axe y vertical vers le haut. g = 9,81 m/s².</p>`,
objs(S){const o=[{id:'carbone',name:'le papier carbone',box:S.carb!=null?[S.carb,372,64,10]:[470,394,70,14],pick:true},{id:'ruban',name:'le mètre ruban',box:[548,388,40,26],pick:true}];S.marks.forEach((m,i)=>o.push({id:'m'+i,name:'la trace n°'+(i+1),box:[X(m)-8,362,16,16]}));return o},
draw(S,M,E){let s=`<rect x="0" y="372" width="600" height="48" style="fill:var(--soft)"/><line x1="0" y1="372" x2="600" y2="372" style="stroke:var(--line);stroke-width:2"/>`+G.rep(OX,OY,{lx:520,ly:300,u:32});
  const a=S.al*Math.PI/180;s+=`<g transform="rotate(${-S.al} ${OX} ${OY})"><rect x="${OX-6}" y="${OY-9}" width="56" height="18" rx="4" style="fill:#5a6472;stroke:var(--ink);stroke-width:1.5"/></g><path d="M${OX+40} ${OY}A40 40 0 0 0 ${OX+40*Math.cos(a)} ${OY-40*Math.sin(a)}" style="fill:none;stroke:var(--mut)"/>`+T(OX+48,OY-8,'α = '+S.al+'°',{s:12,b:1,a:'start'});
  s+=`<rect x="14" y="384" width="80" height="26" rx="6" style="fill:var(--card);stroke:var(--line)"/>`+T(54,402,'cran '+S.cran,{s:13,b:1});
  if(S.carb!=null)s+=`<rect x="${S.carb}" y="369" width="64" height="5" style="fill:#333"/>`;else s+=`<rect x="472" y="398" width="64" height="6" style="fill:#333"/>`+T(504,416,'papier carbone',{s:9,c:'var(--mut)'});
  s+=`<rect x="550" y="392" width="34" height="18" rx="5" style="fill:#f2c94c;stroke:var(--ink)"/>`+T(567,416,'ruban',{s:9,c:'var(--mut)'});
  S.marks.forEach(m=>{s+=`<circle cx="${X(m)}" cy="370" r="3.5" style="fill:#111"/>`});
  if(S.fly){const f=S.fly,t=Math.min(f.t,f.T);let d='';for(let u=0;u<=t;u+=f.T/60){d+=(u?'L':'M')+X(f.v*Math.cos(a)*u).toFixed(1)+' '+(OY-(f.v*Math.sin(a)*u-g*u*u/2)*K).toFixed(1)}s+=`<path d="${d}" style="fill:none;stroke:var(--acc);stroke-width:2;stroke-dasharray:4 4"/>`;s+=`<circle cx="${X(f.v*Math.cos(a)*t)}" cy="${OY-(f.v*Math.sin(a)*t-g*t*t/2)*K-6}" r="6" style="fill:#f2f2f2;stroke:var(--ink);stroke-width:1.5"/>`}
  if(S.zoomM!=null){const m=S.marks[S.zoomM],cx=300,cy=110,pxcm=8;let z=`<rect x="${cx-90}" y="${cy-10}" width="180" height="40" style="fill:#f2c94c"/>`;const c0=Math.floor(m*100)-11;for(let c=c0;c<=c0+23;c++){const x=cx+(c-m*100)*pxcm;z+=`<line x1="${x}" y1="${cy-10}" x2="${x}" y2="${cy-10+(c%10?8:c%5?12:16)}" style="stroke:#222;stroke-width:1.2"/>`;if(c%5===0)z+=`<text x="${x}" y="${cy+20}" text-anchor="middle" style="font:700 10px Arial">${(c/100).toFixed(2).replace('.',',')}</text>`}
    z+=`<circle cx="${cx}" cy="${cy-22}" r="5" style="fill:#111"/>`;s+=zoom(cx,cy,70,z)+T(cx,cy+86,'loupe : ruban sous la trace (m)',{s:11,b:1,c:'var(--acc-ink)'})}
  return s},
svgClick(x,y,S,M,E){if(S.mode!=='carb')return false;if(y<300){return E.say('Pose le papier carbone sur le sol.')}S.carb=Math.max(80,Math.min(530,x-32));S.mode='none';S.hand=null;return E.say('Papier carbone posé au sol : la balle y laissera une trace.')},
use(h,o,S,M,E){if(h===null){if(/^m\d/.test(o))return E.say('Prends le mètre ruban, puis clique sur la trace.');return false}
  if(h==='ruban'&&/^m\d/.test(o)){S.zoomM=+o.slice(1);S.hand=null;return E.say('Lis la position de la trace sur le ruban (origine du ruban en O).')}return false},
click(o,S,M,E){if(o==='carbone'&&!S.hand){S.hand='carbone';S.mode='carb';E.say('Clique sur le sol à l’endroit où tu poses le papier carbone.');return true}return false},
controls(S,M){const C=[{label:'Lanceur',items:[{t:'Cran 1',a:'c1'},{t:'Cran 2',a:'c2'},{t:'Cran 3',a:'c3'},{t:'α − 5°',a:'a-'},{t:'α + 5°',a:'a+'}]},{label:'Tir',items:[{t:'Tirer',a:'tir'},{t:'Effacer les traces',a:'clr'}]}];
  if(S.marks.length)C.push({label:'Exploitation',items:[{inp:'D',ph:'portée D =',u:'m'},{inp:'v',ph:'v₀ =',u:'m/s'},{t:'Vérifier',a:'check'}]});return C},
act(a,S,M,E){if(/^c\d$/.test(a)){S.cran=+a[1];return E.say('Lanceur sur le cran '+S.cran+'.')}if(a==='a-'||a==='a+'){S.al=Math.max(15,Math.min(75,S.al+(a==='a+'?5:-5)));return E.redraw()}
  if(a==='clr'){S.marks=[];S.zoomM=null;return E.say('Traces effacées.')}
  if(a==='tir'){if(S.hand)return E.say('Repose d’abord ce que tu tiens.');const v=M.v[S.cran-1]*(1+(Math.random()-.5)*.02),al=S.al*Math.PI/180,T2=2*v*Math.sin(al)/g,D=v*v*Math.sin(2*al)/g;
    S.fly={v,T:T2,t:0,D};E.anim('fly',1.6,{done:()=>{S.fly=null;const ok=S.carb!=null&&X(D)>=S.carb&&X(D)<=S.carb+64;if(ok){S.marks.push(+D.toFixed(3));S.cranUsed=S.cran;S.alUsed=S.al;E.ok('Trace n°'+S.marks.length+' sur le papier carbone.')}else E.err('La balle est tombée hors du papier carbone : pas de trace. Déplace-le.','horsCarbone')}});return}
  if(a==='check'){const D=E.inp('D'),v=E.inp('v');const Dm=S.marks.reduce((a,b)=>a+b,0)/S.marks.length;S.ans={D,v,Dm};const vt=Math.sqrt(Dm*g/Math.sin(2*S.alUsed*Math.PI/180));
    if(S.cranUsed!==M.cr)return E.err('Tes tirs n’ont pas été faits avec le cran demandé ('+M.cr+').','cran');
    if(!E.cmp(D,Dm,!(Math.abs(D-Dm)>.02)))return E.err('Relis la portée : position moyenne des traces au ruban (à 1 cm près).','D');
    return E.cmp(v,vt,Math.abs(v-vt)/vt<.03)?E.ok('Bravo : v₀ = √(\\frac{g D}{sin 2α}) ≈ '+E.fr(vt,2)+' m/s.'):E.err('Utilise D = v₀² sin(2α) / g, donc v₀ = √(g D / sin 2α).','v')}},
tick(dt,S){if(S.fly){S.fly.t=S.fly.T*Math.min(1,E_t(S));return true}return false},
hint(S,M){if(S.cran!==M.cr)return 'Règle le lanceur sur le cran '+M.cr+'.';if(S.carb==null)return 'Prends le papier carbone et pose-le au sol, là où tu penses que la balle va tomber (fais un premier tir pour repérer).';
  if(S.marks.length<3)return 'Fais au moins trois tirs identiques pour vérifier la reproductibilité.';if(S.zoomM==null)return 'Prends le mètre ruban et clique sur une trace pour lire sa position.';return 'Calcule la portée moyenne D, puis v₀ = √(g D / sin 2α).'},
bilan(S,M,E){const Dm=S.marks.length?S.marks.reduce((a,b)=>a+b,0)/S.marks.length:0,vt=Dm?Math.sqrt(Dm*g/Math.sin(2*(S.alUsed||45)*Math.PI/180)):0;
  return{items:[[S.cranUsed===M.cr,'Lanceur réglé sur le cran '+M.cr],[S.marks.length>=3,'Au moins trois tirs (reproductibilité)',S.marks.length+' trace(s)'],[S.zoomM!=null,'Portée mesurée au mètre ruban'],[S.ans.D!=null&&Math.abs(S.ans.D-Dm)<=.02,'Portée moyenne D',Dm?'D = '+E.fr(Dm,2)+' m':''],[S.ans.v!=null&&Math.abs(S.ans.v-vt)/vt<.03,'Vitesse de lancement','v₀ = '+E.fr(M.v[M.cr-1],2)+' m/s']],
  html:'<p class="small">Dans le repère (O, i⃗, j⃗) : x(t) = v₀ cos α · t ; y(t) = −½ g t² + v₀ sin α · t. La portée vaut D = v₀² sin(2α) / g.</p>'}},
demo:[['f',(S,M,B)=>{B.act('c'+M.cr);while(S.al<45)B.act('a+')}],['f',(S,M,B)=>{const D=M.v[M.cr-1]**2/g;S.hand='carbone';S.mode='carb';B.svgClick(X(D),371)}],['a','tir'],['a','tir'],['a','tir'],['c','ruban'],['c','m0'],
  ['i','D',(S)=>(S.marks.reduce((a,b)=>a+b,0)/S.marks.length).toFixed(2).replace('.',',')],['i','v',(S)=>Math.sqrt((S.marks.reduce((a,b)=>a+b,0)/S.marks.length)*g/Math.sin(2*S.alUsed*Math.PI/180)).toFixed(2).replace('.',',')],['a','check']]};
function E_t(S){return S.anim&&S.anim.k==='fly'?S.anim.t/S.anim.d:1}
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
