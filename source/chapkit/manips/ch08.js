{/* Paillasse ch08 : observer un satellite de Jupiter et appliquer la 3e loi de Kepler */
const {t:T}=G;const PX=9,CX=300,CY=200,GG=6.674e-11,RJ=7.1492e7;
const MO=[{n:'Io',T:1.769,a:5.90},{n:'Europe',T:3.551,a:9.40},{n:'Ganymède',T:7.155,a:14.97}];
const DEF={views:[{id:'graph',t:S=>'📈 x = f(t)'+(S.pts.length?' ('+S.pts.length+')':''),empty:'Mesure la position du satellite à plusieurs dates pour tracer x(t).',draw:S=>{if(!S.pts.length)return '';const tm=Math.max(24,S.t),st=tm>96?24:tm>48?12:6,tx=[];for(let v=0;v<=tm;v+=st)tx.push(v);return G.plot(80,40,470,310,[0,tm],[-16,16],[{pts:S.pts.map(p=>[p.t,p.x]),dots:1,c:'var(--energie)'}],'t (h)','x (R_J)',{tx,ty:[-15,-10,-5,0,5,10,15]}).svg.replace(/r="6"/g,'r="4.5"')}}],title:'Peser Jupiter avec ses satellites',kick:'Paillasse virtuelle · lunette astronomique',help:'Fais la mise au point, puis clique « Mesurer » et clique sur le satellite étudié. Passe ensuite à l’observation suivante.',
mission(){const m=PICK(MO);return{m,phi:Math.random()*6.28,dt:Math.round(m.T*24/7),f0:Math.round(-4+Math.random()*8)}},
init(){return{t:0,focus:0,mode:'none',pts:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> suivre le satellite <b>${M.m.n}</b> de Jupiter. Toutes les <b>${M.dt} h</b>, mesure sa position x par rapport au centre de Jupiter (en rayons joviens R<sub>J</sub>). Déduis sa période T et le rayon a de son orbite, puis la <b>masse de Jupiter</b> par la 3ᵉ loi de Kepler.</p><p class="small">Données : G = 6,67×10⁻¹¹ m³·kg⁻¹·s⁻² ; R<sub>J</sub> = 7,15×10⁷ m ; 1 jour = 86 400 s.</p>`,
objs(){return[]},
xof(M,t){return M.m.a*Math.sin(2*Math.PI*t/(M.m.T*24)+M.phi)},
draw(S,M,E){const bl=Math.abs(S.focus-M.f0)*.9;let s=`<defs><filter id="fb"><feGaussianBlur stdDeviation="${bl.toFixed(2)}"/></filter><clipPath id="oc"><circle cx="${CX}" cy="${CY}" r="185"/></clipPath></defs><rect width="600" height="420" style="fill:#0e1117"/>`;
  s+=`<g clip-path="url(#oc)"><rect width="600" height="420" style="fill:#05070b"/><g filter="url(#fb)">`;
  const others=MO.filter(m=>m.n!==M.m.n);others.forEach((m,i)=>{const x=m.a*Math.sin(2*Math.PI*S.t/(m.T*24)+i*2.1);s+=`<circle cx="${CX+x*PX}" cy="${CY+(i?3:-2)}" r="3" style="fill:#c9c2b0"/>`});
  s+=`<ellipse cx="${CX}" cy="${CY}" rx="${PX}" ry="${PX*.94}" style="fill:#e5c79b"/><path d="M${CX-PX} ${CY-2}h${2*PX}M${CX-PX} ${CY+3}h${2*PX}" style="stroke:#b88a5a;stroke-width:1.4"/>`;
  const x=this.xof(M,S.t);s+=`<circle cx="${CX+x*PX}" cy="${CY+1}" r="3.4" style="fill:#fff"/></g>`;
  for(let k=-16;k<=16;k++){const xx=CX+k*PX;s+=`<line x1="${xx}" y1="${CY+40}" x2="${xx}" y2="${CY+40+(k%5?5:10)}" style="stroke:#6fd38a;stroke-width:1"/>`;if(k%5===0)s+=`<text x="${xx}" y="${CY+62}" text-anchor="middle" style="font:11px Arial;fill:#6fd38a">${k}</text>`}
  s+=`<line x1="${CX}" y1="${CY-60}" x2="${CX}" y2="${CY+38}" style="stroke:#6fd38a;stroke-width:.8;stroke-dasharray:3 3"/></g><circle cx="${CX}" cy="${CY}" r="185" style="fill:none;stroke:#333;stroke-width:8"/>`;
  s+=T(CX,CY+80,'réticule gradué en R_J',{s:11,c:'#6fd38a'})+T(20,30,'t = '+S.t+' h',{s:14,b:1,c:'#fff',a:'start'})+T(20,50,bl>.5?'image floue':'image nette',{s:12,c:bl>.5?'#ff8a80':'#9be7a8',a:'start'});
  S.pts.forEach(p=>{if(p.t===S.t)s+=`<path d="M${CX+p.x*PX} ${CY-12}v-10" style="stroke:#ff6b6b;stroke-width:2"/>`});
  if(S.mode==='mes')s+=`<rect x="200" y="380" width="200" height="26" rx="13" style="fill:var(--acc)"/>`+T(300,398,'clique sur '+M.m.n,{s:12,b:1,c:'#fff'});
  return s},
svgClick(x,y,S,M,E){if(S.mode!=='mes')return false;S.mode='none';const xr=(x-CX)/PX,tr=this.xof(M,S.t);
  if(Math.abs(S.focus-M.f0)>.6)E.err('L’image est floue : fais la mise au point avant de mesurer.','flou');
  if(Math.abs(xr-tr)>.6)return E.err('Ce n’est pas '+M.m.n+' : clique sur le satellite blanc.','mauvais');
  S.pts=S.pts.filter(p=>p.t!==S.t);S.pts.push({t:S.t,x:+xr.toFixed(1)});S.pts.sort((a,b)=>a.t-b.t);return E.say('t = '+S.t+' h : x = '+E.fr(xr,1)+' R_J.')},
controls(S){const C=[{label:'Mise au point',items:[{t:'◀',a:'f-'},{t:'▶',a:'f+'}]},{label:'Observation',items:[{t:'Mesurer x',a:'mes'},{t:'Observation suivante',a:'next'}]}];
  if(S.pts.length>=8)C.push({label:'Exploitation',items:[{inp:'T',ph:'T =',u:'jours'},{inp:'a',ph:'a =',u:'R_J'},{inp:'M',ph:'M_J =',u:'×10²⁷ kg',w:70},{t:'Vérifier',a:'check'}]});return C},
act(a,S,M,E){if(a==='f-'||a==='f+'){S.focus+=a==='f+'?1:-1;return E.redraw()}if(a==='mes'){S.mode='mes';return E.say('Clique sur le satellite '+M.m.n+'.')}
  if(a==='next'){if(!S.pts.some(p=>p.t===S.t))E.say('Tu n’as pas mesuré cette observation.');S.t+=M.dt;if(Math.random()<.3)S.focus+=PICK([-1,1]);return E.redraw()}
  if(a==='check'){const T=E.inp('T'),aa=E.inp('a'),Mj=E.inp('M');S.ans={T,a:aa,M:Mj};const mt=4*Math.PI**2*(M.m.a*RJ)**3/(GG*(M.m.T*86400)**2)/1e27;S.Mt=mt;
    const okT=E.cmp(T,M.m.T,Math.abs(T-M.m.T)/M.m.T<.08),okA=E.cmp(aa,M.m.a,Math.abs(aa-M.m.a)/M.m.a<.06),okM=Math.abs(Mj-4*Math.PI**2*(aa*RJ)**3/(GG*(T*86400)**2)/1e27)/mt<.05&&E.cmp(Mj,mt,Math.abs(Mj-mt)/mt<.25);
    if(okT&&okA&&okM)return E.ok('Bravo : M_J ≈ '+E.fr(mt,2)+'×10²⁷ kg.');return E.err(!okT?'T : durée d’une oscillation complète de x(t).':!okA?'a : amplitude de x(t) (écart maximal au centre).':'M_J = 4π² a³ / (G T²), avec a en m et T en s (R_J = 7,15×10⁷ m).','res')}},
hint(S,M){if(Math.abs(S.focus-M.f0)>.6)return 'Fais la mise au point (◀ ▶) jusqu’à ce que l’image soit nette.';if(S.pts.length<10)return 'Clique « Mesurer x », pointe le satellite, puis « Observation suivante ». Il faut au moins une période complète.';return 'Lis la période T (en jours) et l’amplitude a sur x(t), puis M_J = 4π² a³ / (G T²).'},
bilan(S,M,E){const span=S.pts.length?S.pts[S.pts.length-1].t-S.pts[0].t:0;
  return{items:[[!E.has('flou'),'Mise au point faite avant chaque mesure'],[!E.has('mauvais'),'Bon satellite pointé'],[S.pts.length>=8&&span>=M.m.T*24,'Au moins une période observée',S.pts.length+' mesures sur '+span+' h'],[S.ans.T!=null&&Math.abs(S.ans.T-M.m.T)/M.m.T<.08,'Période','T = '+E.fr(M.m.T,2)+' j'],[S.ans.a!=null&&Math.abs(S.ans.a-M.m.a)/M.m.a<.06,'Rayon de l’orbite','a = '+E.fr(M.m.a,1)+' R_J'],[S.ans.M!=null&&S.Mt&&Math.abs(S.ans.M-S.Mt)/S.Mt<.25,'Masse de Jupiter','M_J ≈ 1,90×10²⁷ kg']],
  html:'<p class="small">Pour un satellite en orbite circulaire : T² / a³ = 4π² / (G M_J).</p>'}},
demo:[['f',(S,M)=>{S.focus=M.f0}],...Array.from({length:12},()=>[['a','mes'],['p',(S,M)=>[CX+DEF.xof(M,S.t)*PX,CY]],['a','next'],['f',(S,M)=>{S.focus=M.f0}]]).flat(),
  ['i','T',(S,M)=>String(M.m.T).replace('.',',')],['i','a',(S,M)=>String(M.m.a).replace('.',',')],['i','M',(S,M)=>(4*Math.PI**2*(M.m.a*RJ)**3/(GG*(M.m.T*86400)**2)/1e27).toFixed(3).replace('.',',')],['a','check']]};
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
