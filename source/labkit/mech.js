{
const Mech={};
Mech.g=9.81;
/* flèche SVG */
Mech.arrow=(x1,y1,x2,y2,w=2,dash)=>{const dx=x2-x1,dy=y2-y1,L=Math.hypot(dx,dy);if(L<2)return'';const ux=dx/L,uy=dy/L,h=Math.min(10,L*.4),bx=x2-ux*h,by=y2-uy*h;
  return `<path d="M${x1.toFixed(1)} ${y1.toFixed(1)}L${bx.toFixed(1)} ${by.toFixed(1)}" style="stroke:var(--ink);stroke-width:${w};fill:none${dash?';stroke-dasharray:5 4':''}"/><path d="M${x2.toFixed(1)} ${y2.toFixed(1)}L${(bx-uy*h*.45).toFixed(1)} ${(by+ux*h*.45).toFixed(1)}L${(bx+uy*h*.45).toFixed(1)} ${(by-ux*h*.45).toFixed(1)}z" style="fill:var(--ink)"/>`};
Mech.grid=(x0,y0,w,h,step)=>{let s='';for(let x=x0;x<=x0+w+.1;x+=step)s+=`<line x1="${x}" y1="${y0}" x2="${x}" y2="${y0+h}"/>`;for(let y=y0;y<=y0+h+.1;y+=step)s+=`<line x1="${x0}" y1="${y}" x2="${x0+w}" y2="${y}"/>`;return `<g style="stroke:var(--line);stroke-width:1">${s}</g>`};
/* repère O, x, y avec vecteurs unitaires i⃗ et j⃗ */
Mech.rep=(ox,oy,o={})=>{const lx=o.lx==null?90:o.lx,ly=o.ly==null?90:o.ly,yd=o.ydown?1:-1,u=o.u||30;let s='';
  const head=(x1,y1,x2,y2,h,w,col)=>{const a=Math.atan2(y2-y1,x2-x1);return`<path d="M${x1} ${y1}L${x2} ${y2}M${(x2-h*Math.cos(a-.42)).toFixed(1)} ${(y2-h*Math.sin(a-.42)).toFixed(1)}L${x2} ${y2}L${(x2-h*Math.cos(a+.42)).toFixed(1)} ${(y2-h*Math.sin(a+.42)).toFixed(1)}" style="fill:none;stroke:${col};stroke-width:${w};stroke-linecap:round;stroke-linejoin:round"/>`};
  if(lx)s+=head(ox,oy,ox+lx,oy,8,1.5,'var(--ink)')+`<text x="${ox+lx-2}" y="${oy+(yd<0?16:-7)}" text-anchor="end" class="sm">${o.xl||'x'}</text>`;
  if(ly)s+=head(ox,oy,ox,oy+yd*ly,8,1.5,'var(--ink)')+`<text x="${ox-7}" y="${oy+yd*ly+(yd<0?6:12)}" text-anchor="end" class="sm">${o.yl||'y'}</text>`;
  s+=`<circle cx="${ox}" cy="${oy}" r="2.5" style="fill:var(--ink)"/><text x="${ox-6}" y="${oy+(yd<0?15:-5)}" text-anchor="end" class="sm">O</text>`;
  if(lx)s+=head(ox,oy,ox+u,oy,6,2.8,'var(--acc)')+`<text x="${ox+u/2}" y="${oy+(yd<0?16:-7)}" text-anchor="middle" class="sm" style="fill:var(--acc)">i⃗</text>`;
  if(ly)s+=head(ox,oy,ox,oy+yd*u,6,2.8,'var(--acc)')+`<text x="${ox+9}" y="${oy+yd*u/2+5}" class="sm" style="fill:var(--acc)">j⃗</text>`;
  return `<g class="rep">${s}</g>`};
window.Mech=Mech;
}
{
const {fr,sig,num,linfit}=Lab;
Mech.waveLab=function(MODE){
  const DIF=MODE==='dif';
  const LAS={r:['Laser rouge',650],v:['Laser vert',532],b:['Laser violet',405],x:['Laser inconnu',594]};
  const SL=DIF?[['40 µm',40],['60 µm',60],['80 µm',80],['100 µm',100],['150 µm',150],['200 µm',200],['Cheveu',72]]:[['b = 0,20 mm',200],['b = 0,30 mm',300],['b = 0,50 mm',500],['b = 0,70 mm',700],['b = 1,0 mm',1000]];
  const S={las:'r',sl:3,D:2,gm:'I'};if(!DIF)S.sl=2;
  const lam=()=>LAS[S.las][1]*1e-9,w=()=>SL[S.sl][1]*1e-6;
  const I=x=>{const u=x/(lam()*S.D);if(DIF){const z=Math.PI*w()*u;return z===0?1:(Math.sin(z)/z)**2}const z=Math.PI*60e-6*u,env=z===0?1:(Math.sin(z)/z)**2;return env*Math.cos(Math.PI*w()*u)**2};
  const half=()=>DIF?0.06:0.012;/* demi-largeur affichée de l’écran en m */
  const C={id:DIF?'diffraction':'interferences',kicker:'Terminale spécialité · Ondes et signaux · Propriétés des ondes',
  title:DIF?'Labo : diffraction par une fente':'Labo : interférences, fentes d’Young',
  lead:DIF?'Un faisceau laser traverse une fente fine : sur l’écran, la tache s’étale. Mesure la largeur de la tache centrale, vérifie θ = λ/a et mesure le diamètre d’un cheveu.':'Deux fentes très proches éclairées par un laser donnent des franges alternativement brillantes et sombres. Mesure l’interfrange et vérifie i = λD/b.',
  legend:DIF?'Sur l’écran dessiné, plus une zone est contrastée sur le fond, plus la lumière y est intense. Le graphique donne le profil d’intensité le long de l’écran.':'Fentes de largeur 60 µm séparées de b. Sur l’écran dessiné, les zones les plus contrastées sur le fond sont les franges brillantes. Mesure plusieurs interfranges pour plus de précision.',
  scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:DIF?'Laser, fente et figure de diffraction sur un écran':'Laser, fentes d’Young et franges d’interférences sur un écran',svg:`<rect x="20" y="70" width="90" height="40" rx="6" class="w" style="fill:var(--soft)"/><text x="65" y="95" text-anchor="middle" class="mu">laser</text>
  <line x1="110" y1="90" x2="200" y2="90" style="stroke:var(--ink);stroke-width:2"/><rect x="200" y="40" width="10" height="100" style="fill:var(--ink)"/><rect x="200" y="${DIF?86:82}" width="10" height="${DIF?8:4}" style="fill:var(--bg)"/>${DIF?'':'<rect x="200" y="96" width="10" height="4" style="fill:var(--bg)"/>'}
  <path id="cone" style="fill:var(--mut);opacity:.15"/><rect x="500" y="20" width="10" height="140" style="fill:var(--soft);stroke:var(--line)"/><text x="505" y="178" text-anchor="middle" class="mu">écran</text>
  <line x1="210" y1="200" x2="500" y2="200" class="w" style="stroke-width:1.2"/><text id="dD" x="355" y="194" text-anchor="middle" class="mu"></text>
  <g transform="translate(20,230)"><rect width="500" height="110" rx="6" style="fill:var(--bg);stroke:var(--line)"/><g id="pat"></g><g id="rul" style="stroke:var(--mut);stroke-width:1"></g></g><text id="dS" x="270" y="372" text-anchor="middle" class="mu"></text>`,
    init(s){this.s=s;this.k=''},update(){const key=S.las+S.sl+S.D;if(key===this.k)return;this.k=key;const s=this.s,H=half();let h='';const N=250;
      for(let i=0;i<N;i++){const x=-H+2*H*(i+.5)/N,v=Math.min(1,I(x)*(DIF?1:1));h+=`<rect x="${(i*2).toFixed(0)}" y="8" width="2.2" height="94" style="fill:var(--ink);opacity:${Math.pow(v,.6).toFixed(3)}"/>`}
      s.querySelector('#pat').innerHTML=`<g transform="translate(0,0)">${h}</g>`;let r='';const st=DIF?.01:.002;for(let x=-H;x<=H+1e-9;x+=st){const px=(x+H)/(2*H)*500;r+=`<line x1="${px.toFixed(1)}" y1="102" x2="${px.toFixed(1)}" y2="${Math.abs(Math.round(x/st))%5===0?92:97}"/>`}s.querySelector('#rul').innerHTML=r;
      s.querySelector('#dS').textContent='graduations : '+(DIF?'1 cm':'2 mm')+' · écran vu de face';s.querySelector('#dD').textContent='D = '+fr(S.D,2)+' m';
      const th=DIF?lam()/w():lam()/60e-6;const sp=Math.min(70,th*290*8);s.querySelector('#cone').setAttribute('d',`M210 90L500 ${90-sp}L500 ${90+sp}z`)}},
  meters:[{label:'Laser',fn:()=>LAS[S.las][0]+(S.las==='x'?' · λ = ?':' · λ = '+LAS[S.las][1]+' nm')},{label:DIF?'Fente':'Fentes',fn:()=>SL[S.sl][0]+(DIF&&S.sl===6?' (diamètre inconnu)':'')},{label:'Distance fente-écran D',fn:()=>fr(S.D,2)+' m'},{label:'Mesures notées',fn:()=>String(C.api.notes().length)}],
  graph:{get xl(){return S.gm==='I'?'x (mm)':'1/a (mm⁻¹)'},get yl(){return S.gm==='I'?'intensité relative':'θ (mrad)'},get xs(){return S.gm==='I'?'x':'1/a'},get xu(){return S.gm==='I'?'mm':'mm⁻¹'},get ys(){return S.gm==='I'?'I':'θ'},
    xr:()=>S.gm==='I'?[-half()*1000,half()*1000]:null,yr:()=>S.gm==='I'?[0,1.05]:null,
    series:()=>{if(S.gm==='I'){const p=[];const H=half();for(let i=0;i<=600;i++){const x=-H+2*H*i/600;p.push([x*1000,I(x)])}return[{pts:p,w:1.6}]}
      const p=C.api.notes().map(n=>[1/num(n[1])*1000,num(n[4])]).filter(q=>isFinite(q[0])&&isFinite(q[1]));const s=[{pts:p.length?p:[[0,NaN]],mode:'dots'}];if(C.api.tool('tFit')&&p.length>=2){const f=linfit(p,true),xm=Math.max(...p.map(q=>q[0]));s.push({pts:[[0,0],[xm,f.a*xm]],light:true,cursor:false})}return s},
    tools:DIF?[{id:'tFit',label:'Modéliser θ = k × (1/a)'}]:[],info:()=>{if(S.gm!=='I'&&C.api.tool('tFit')){const p=C.api.notes().map(n=>[1/num(n[1])*1000,num(n[4])]).filter(q=>isFinite(q[0])&&isFinite(q[1]));if(p.length>=2){const k=linfit(p,true).a;return'pente = '+sig(k,3)+' mrad·mm, soit λ = '+fr(k*1000,0)+' nm'}}return S.gm==='I'?'Place le curseur sur les minima pour mesurer '+(DIF?'la largeur L de la tache centrale.':'plusieurs interfranges.'):''}},
  note:DIF?{cols:['Fente','a (µm)','D (m)','L (mm)','θ = L/(2D) (mrad)'],label:'Noter : L mesurée = 2 × |x| du curseur',row:()=>{const c=C.api.cur();if(!c||S.gm!=='I')return'Place le curseur sur le premier minimum (graphique d’intensité).';const L=2*Math.abs(c.x);return[SL[S.sl][0],S.sl===6?'?':String(SL[S.sl][1]),fr(S.D,2),fr(L,1),fr(L/(2*S.D),2)]}}
    :{cols:['b (mm)','D (m)','laser','x curseur (mm)'],label:'Noter la position du curseur',row:()=>{const c=C.api.cur();if(!c)return'Place le curseur sur une frange.';return[fr(SL[S.sl][1]/1000,2),fr(S.D,2),LAS[S.las][0],fr(c.x,2)]}},
  controls:[
   {legend:'Source',items:[{type:'radio',id:'las',value:'r',opts:Object.entries(LAS).map(([k,v])=>[k,v[0]+(k==='x'?' (λ à trouver)':' · '+v[1]+' nm')]),on:v=>{S.las=v}}]},
   {legend:DIF?'Fente et distance':'Fentes et distance',items:[{type:'radio',id:'sl',value:String(S.sl),opts:SL.map((x,i)=>[String(i),x[0]]),on:v=>{S.sl=+v}},{type:'slider',id:'sD',label:'Distance D',min:1,max:3,step:.25,value:2,fmt:v=>fr(v,2)+' m',on:v=>{S.D=v}}]},
   {legend:'Graphique',items:[{type:'radio',id:'gm',value:'I',opts:DIF?[['I','Profil d’intensité sur l’écran'],['T','θ en fonction de 1/a (mesures notées)']]:[['I','Profil d’intensité sur l’écran']],on:v=>{S.gm=v;C.api.clearCur()}},{type:'html',html:DIF?'<p class="info">θ = λ / a<br>tan θ ≈ θ = L / (2D)</p>':'<p class="info">Interfrange : i = λ D / b<br>Mesurer n interfranges : i = (distance) / n</p>'}]}],
  idea:DIF?`<div class="card"><h3>La diffraction</h3><p>Une onde qui rencontre une ouverture de taille comparable à sa longueur d’onde est diffractée : elle s’étale.</p><p class="small">Plus l’ouverture est petite, plus l’étalement est grand.</p></div>
  <div class="card"><h3>L’écart angulaire</h3><p class="f">θ = λ / a</p><p>θ : demi-angle sous lequel on voit la tache centrale depuis la fente (en rad).</p></div>
  <div class="card"><h3>Sur l’écran</h3><p>Pour de petits angles, tan θ ≈ θ = L / (2D), d’où :</p><p class="f">L = 2 λ D / a</p><p class="small">Un fil fin diffracte comme une fente de même largeur.</p></div>`
  :`<div class="card"><h3>Les interférences</h3><p>Deux ondes cohérentes (même source) se superposent. Selon leur décalage, elles s’ajoutent (frange brillante) ou s’annulent (frange sombre).</p></div>
  <div class="card"><h3>Conditions</h3><p>Brillante : différence de marche δ = k λ.</p><p>Sombre : δ = (k + ½) λ.</p><p class="small">Pour les fentes d’Young : δ = b x / D.</p></div>
  <div class="card"><h3>L’interfrange</h3><p class="f">i = λ D / b</p><p>Distance entre deux franges brillantes consécutives. Les franges sont modulées par la figure de diffraction de chaque fente.</p></div>`,
  obs:DIF?['Quand a diminue, la tache centrale s’élargit.','Quand λ augmente (rouge), la tache s’élargit.','La tache centrale est deux fois plus large que les taches secondaires.','Éloigner l’écran agrandit la figure, mais θ ne change pas.']:['Les franges sont régulièrement espacées.','Rapprocher les fentes (b plus petit) écarte les franges.','Avec le laser violet, les franges sont plus serrées qu’avec le rouge.','L’intensité des franges diminue loin du centre : c’est la diffraction par chaque fente.'],
  defis:DIF?[
   {q:'Laser rouge, fente de 100 µm, D = 2,00 m : mesure la largeur L de la tache centrale.',u:'mm',a:26,tol:.04,h:'Place le curseur sur un des deux premiers minima : L = 2 × |x|.'},
   {q:'Calcule l’écart angulaire θ correspondant.',u:'mrad',a:6.5,tol:.04,h:'θ = λ / a, ou L / (2D).'},
   {q:'Note L pour plusieurs fentes, trace θ en fonction de 1/a. Quelle longueur d’onde en déduis-tu ?',u:'nm',a:650,tol:.04,h:'Passe en mode « θ en fonction de 1/a » et modélise par une droite passant par l’origine.'},
   {q:'Avec la fente de 100 µm et D = 2,00 m, détermine λ du laser inconnu.',u:'nm',a:594,tol:.03,h:'λ = a L / (2D).'},
   {q:'Laser rouge, D = 2,00 m : détermine le diamètre du cheveu.',u:'µm',a:72,tol:.05,h:'Mesure L pour « Cheveu », puis a = 2 λ D / L.'}]
  :[
   {q:'Laser rouge, b = 0,50 mm, D = 2,00 m : mesure l’interfrange i.',u:'mm',a:2.6,tol:.04,h:'Mesure la distance entre deux franges éloignées et divise par le nombre d’interfranges.'},
   {q:'Si on rapproche les fentes (b = 0,20 mm), l’interfrange…',ch:['diminue','augmente','ne change pas'],a:1,h:'i = λD/b.'},
   {q:'Avec b = 0,50 mm et D = 2,00 m, détermine λ du laser inconnu.',u:'nm',a:594,tol:.03,h:'λ = i b / D.'},
   {q:'Au centre de l’écran (x = 0), on observe…',ch:['une frange sombre','une frange brillante : la différence de marche est nulle','rien'],a:1,h:'δ = b x / D = 0 au centre.'},
   {q:'Laser violet (λ = 405 nm), b = 0,30 mm, D = 1,50 m : quel est l’interfrange ?',u:'mm',a:2.03,tol:.04,h:'i = λ D / b avec λ = 405 nm.'}],
  cr:DIF?{obj:'Ex. : vérifier la relation θ = λ/a et mesurer le diamètre d’un cheveu.',prot:'Montage, mesure de L, distances.',exp:'Tableau a, L, θ ; courbe θ = f(1/a) ; diamètre du cheveu.',conc:'La relation est-elle vérifiée ? Incertitude sur L.'}:{obj:'Ex. : vérifier la relation i = λD/b.',prot:'Montage, mesure de plusieurs interfranges.',exp:'Valeurs de i selon b, D et λ ; longueur d’onde du laser inconnu.',conc:'Validité de la relation, précision de la mesure sur plusieurs interfranges.'}};
  return C};
}
