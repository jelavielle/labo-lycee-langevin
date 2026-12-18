{/* Paillasse ch06 : pointage vidéo d'une chronophotographie */
const {t:T}=G;const TAU=.05,N=12,SC=200,RX=545,RT=70;
const DEF={views:[{id:'graph',t:S=>'📈 v_y = f(t)',empty:'Étalonne l’échelle et pointe au moins 4 positions successives pour obtenir v_y(t).',draw:S=>{if(!(S.pts.length>=4&&S.s2))return '';const V=DEF.vy(S);return V.length>=2?G.plot(80,40,470,310,[0,.6],[-6,4],[{pts:V,dots:1,c:'var(--energie)'}],'t (s)','v_y (m/s)',{tx:[0,.1,.2,.3,.4,.5,.6],ty:[-6,-4,-2,0,2,4]}).svg.replace(/r="6"/g,'r="4.5"'):''}}],title:'Pointer une vidéo et mesurer g',kick:'Paillasse virtuelle · pointage vidéo',help:'Choisis un outil (origine, étalonnage, pointage), puis clique dans l’image. Le pointage passe automatiquement à l’image suivante.',
mission(){const kind=PICK(['chute','lancer']);const x0=kind==='chute'?250+Math.random()*80:80+Math.random()*40,y0=kind==='chute'?50:150+Math.random()*30;const vx=kind==='chute'?0:1.3+Math.random()*.5,vy=kind==='chute'?0:1.6+Math.random()*.8,g=9.81;
  const P=[];for(let i=0;i<N;i++){const t=i*TAU;P.push([x0+vx*t*SC,y0-(vy*t-g*t*t/2)*SC])}return{kind,P,g}},
init(){return{mode:'none',img:0,O:null,s1:null,s2:null,pts:[],ans:null}},
missionHTML:M=>`<p><b>Mission :</b> la vidéo montre ${M.kind==='chute'?'une bille lâchée sans vitesse':'une balle lancée'} (une image toutes les <b>τ = 50 ms</b>), avec une règle de <b>1,00 m</b> dans le plan du mouvement. Place un repère, étalonne l’échelle, pointe le centre de la balle sur chaque image, puis déduis <b>g</b> de v<sub>y</sub>(t).</p>`,
objs(){return[]},
toM(S,p){const k=1/Math.hypot(S.s2[0]-S.s1[0],S.s2[1]-S.s1[1]);return[(p[0]-S.O[0])*k,-(p[1]-S.O[1])*k]},
draw(S,M,E){let s=`<rect x="10" y="14" width="580" height="392" rx="10" style="fill:#2b2f36"/><rect x="20" y="24" width="560" height="372" rx="6" style="fill:#3a404a"/>`;
  s+=`<rect x="${RX-6}" y="${RT}" width="12" height="${SC}" style="fill:#e8a33a"/>`;for(let i=0;i<=10;i++)s+=`<line x1="${RX-6}" y1="${RT+i*SC/10}" x2="${RX+(i%5?0:8)}" y2="${RT+i*SC/10}" style="stroke:#222;stroke-width:1.5"/>`;s+=T(RX+12,RT+SC+18,'1,00 m',{s:12,b:1,c:'#fff',a:'end'});
  const p=M.P[Math.min(S.img,N-1)];s+=`<circle cx="${p[0]}" cy="${p[1]}" r="11" style="fill:#f2f2f2;stroke:#111;stroke-width:1.5"/>`;
  s+=`<rect x="20" y="370" width="160" height="26" rx="6" style="fill:rgba(0,0,0,.45)"/>`+T(28,388,'image '+(S.img+1)+'/'+N+' · t = '+E.fr(S.img*TAU,2)+' s',{s:12,b:1,c:'#fff',a:'start'});
  if(S.O){const k=S.s1&&S.s2?1:0;s+=G.rep(S.O[0],S.O[1],{lx:200,ly:150,c:'#fff',cu:'#7fb2ff'})}
  if(S.s1)s+=`<circle cx="${S.s1[0]}" cy="${S.s1[1]}" r="4" style="fill:#7fffb0"/>`;if(S.s2)s+=`<circle cx="${S.s2[0]}" cy="${S.s2[1]}" r="4" style="fill:#7fffb0"/><line x1="${S.s1[0]}" y1="${S.s1[1]}" x2="${S.s2[0]}" y2="${S.s2[1]}" style="stroke:#7fffb0;stroke-width:2"/>`;
  S.pts.forEach(q=>{s+=`<path d="M${q.px[0]-7} ${q.px[1]}h14M${q.px[0]} ${q.px[1]-7}v14" style="stroke:#ff6b6b;stroke-width:2"/>`});
  if(S.mode!=='none')s+=`<rect x="200" y="30" width="200" height="26" rx="13" style="fill:var(--acc)"/>`+T(300,48,{origin:'clique sur l’origine O',scale1:'clique sur le haut de la règle',scale2:'clique sur le bas de la règle',point:'clique sur le centre de la balle'}[S.mode],{s:12,b:1,c:'#fff'});
  return s},
vy(S){const P=S.pts.slice().sort((a,b)=>a.i-b.i).map(q=>({i:q.i,m:this.toM(S,q.px)}));const V=[];for(let j=1;j<P.length-1;j++)if(P[j+1].i-P[j-1].i===2)V.push([P[j].i*TAU,(P[j+1].m[1]-P[j-1].m[1])/(2*TAU)]);return V},
svgClick(x,y,S,M,E){if(S.mode==='none')return false;
  if(S.mode==='origin'){S.O=[x,y];S.mode='none';return E.say('Origine placée. Les axes x (vers la droite) et y (vers le haut) sont tracés.')}
  if(S.mode==='scale1'){S.s1=[x,y];S.mode='scale2';return E.say('Clique maintenant sur l’autre extrémité de la règle.')}
  if(S.mode==='scale2'){S.s2=[x,y];S.mode='none';const d=Math.hypot(S.s2[0]-S.s1[0],S.s2[1]-S.s1[1]);if(Math.abs(d-SC)/SC>.03)E.err('L’étalonnage est imprécis : clique exactement sur les deux extrémités de la règle de 1,00 m.','echelle');else E.ok('Échelle : 1,00 m ↔ '+Math.round(d)+' px.');return}
  if(S.mode==='point'){if(!S.O||!S.s2){S.mode='none';return E.say('Place d’abord l’origine et étalonne l’échelle.')}S.pts=S.pts.filter(q=>q.i!==S.img);S.pts.push({i:S.img,px:[x,y]});const e=Math.hypot(x-M.P[S.img][0],y-M.P[S.img][1]);
    if(e>9)E.err('Pointe bien le centre de la balle (écart de '+Math.round(e)+' px).','pointage');else E.say('Image '+(S.img+1)+' pointée.');if(S.img<N-1)S.img++;else{S.mode='none';E.ok('Pointage terminé : '+S.pts.length+' positions.')}return}},
controls(S){const C=[{label:'Outils',items:[{t:'Placer l’origine',a:'origin'},{t:'Étalonner l’échelle',a:'scale'},{t:'Pointer',a:'point'}]},{label:'Vidéo',items:[{t:'◀ Image précédente',a:'prev'},{t:'Image suivante ▶',a:'next'}]}];
  if(S.pts.length>=8)C.push({label:'Exploitation',items:[{inp:'g',ph:'g =',u:'m/s²'},{t:'Vérifier',a:'check'}]});return C},
act(a,S,M,E){if(a==='origin'){S.mode='origin';return E.say('Clique sur l’origine du repère (en général la première position de la balle).')}if(a==='scale'){S.mode='scale1';return E.say('Clique sur une extrémité de la règle.')}
  if(a==='point'){S.mode='point';return E.say('Clique sur le centre de la balle, image par image.')}if(a==='prev'){S.img=Math.max(0,S.img-1);return E.redraw()}if(a==='next'){S.img=Math.min(N-1,S.img+1);return E.redraw()}
  if(a==='check'){const v=E.inp('g');S.ans=v;const V=DEF.vy(S);const n=V.length,mx=V.reduce((a,p)=>a+p[0],0)/n,my=V.reduce((a,p)=>a+p[1],0)/n;const sl=V.reduce((a,p)=>a+(p[0]-mx)*(p[1]-my),0)/V.reduce((a,p)=>a+(p[0]-mx)**2,0);S.gm=-sl;
    return E.cmp(v,S.gm,Math.abs(v-S.gm)/S.gm<.06)&&Math.abs(v-9.81)<1?E.ok('Bravo : la pente de v_y(t) vaut −g, ici g ≈ '+E.fr(S.gm,2)+' m/s².'):E.err('g est l’opposé de la pente de la droite v_y(t) (ta pente : '+E.fr(sl,2)+' m/s²).','g')}},
hint(S,M){if(!S.O)return 'Clique « Placer l’origine », puis sur la position de la balle à t = 0.';if(!S.s2)return 'Clique « Étalonner l’échelle », puis sur les deux extrémités de la règle orange.';if(S.pts.length<N)return 'Clique « Pointer », puis sur le centre de la balle à chaque image.';return 'La vitesse v_y décroît linéairement : g est l’opposé du coefficient directeur.'},
bilan(S,M,E){const errs=S.pts.map(q=>Math.hypot(q.px[0]-M.P[q.i][0],q.px[1]-M.P[q.i][1])),em=errs.length?errs.reduce((a,b)=>a+b,0)/errs.length:99,d=S.s2?Math.hypot(S.s2[0]-S.s1[0],S.s2[1]-S.s1[1]):0;
  return{items:[[S.O&&Math.hypot(S.O[0]-M.P[0][0],S.O[1]-M.P[0][1])<15,'Origine du repère à la position initiale'],[S.s2&&Math.abs(d-SC)/SC<=.03,'Échelle étalonnée sur la règle'],[S.pts.length>=N,'Toutes les images pointées',S.pts.length+'/'+N],[em<6,'Pointage précis','écart moyen : '+E.fr(em,1)+' px'],[S.ans!=null&&S.gm&&Math.abs(S.ans-S.gm)/S.gm<.06&&Math.abs(S.ans-9.81)<1,'Valeur de g déduite de v_y(t)','g = 9,81 m/s²']],
  html:'<p class="small">v_y,i ≈ (y_{i+1} − y_{i−1}) / (2τ). Avec l’axe y vers le haut, v_y(t) est une droite de pente −g.</p>'}},
demo:[['a','origin'],['p',(S,M)=>M.P[0]],['a','scale'],['p',()=>[RX,RT]],['p',()=>[RX,RT+SC]],['a','point'],...Array.from({length:N},(_,i)=>['p',(S,M)=>[M.P[S.img][0]+1,M.P[S.img][1]-1]]),['i','g',(S)=>{const V=DEF.vy(S);const n=V.length,mx=V.reduce((a,p)=>a+p[0],0)/n,my=V.reduce((a,p)=>a+p[1],0)/n;return(-V.reduce((a,p)=>a+(p[0]-mx)*(p[1]-my),0)/V.reduce((a,p)=>a+(p[0]-mx)**2,0)).toFixed(2).replace('.',',')}],['a','check']]};
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
