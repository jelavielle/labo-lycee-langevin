{
/* Première spécialité · Chapitre 17 · Description d’un fluide au repos */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const rnd=(i,k)=>{const x=Math.sin(i*127.1+k*311.7)*43758.5453;return x-Math.floor(x)};
/* particules dans une boîte */
function boite(x,y,w,h,n,t,{gas=true,speed=1,col='var(--acc)'}={}){let s=`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="6" style="fill:#f6f8fb;stroke:var(--ink);stroke-width:2.5"/>`;
  for(let i=0;i<n;i++){let px,py;if(gas){const vx=(rnd(i,1)-.5)*2*speed,vy=(rnd(i,2)-.5)*2*speed;const W=w-16,H=h-16;const fx=((rnd(i,3)*W+vx*t*160)%(2*W)+2*W)%(2*W),fy=((rnd(i,4)*H+vy*t*160)%(2*H)+2*H)%(2*H);px=x+8+(fx>W?2*W-fx:fx);py=y+8+(fy>H?2*H-fy:fy)}
   else{const c=Math.floor((w-10)/15);px=x+12+(i%c)*15+2*Math.sin(t*20+i);py=y+h-12-Math.floor(i/c)*15+2*Math.cos(t*17+i)}s+=`<circle cx="${px}" cy="${py}" r="6" style="fill:${col}"/>`}return s}
/* 1. micro / macro */
function micro(p){let s=boite(60,90,200,220,40,p*3,{gas:false})+T(160,340,'liquide : entités au contact',{s:14,b:1});s+=boite(340,90,200,220,14,p*3,{gas:true})+T(440,340,'gaz : entités très espacées',{s:14,b:1});
  if(p>.6)s+=bubble(90,30,420,'mouvement désordonné permanent : agitation thermique');return s}
/* 2. force pressante */
function pressante(p){let s=boite(80,80,280,240,16,p*3,{gas:true,speed:1.4});s+=`<rect x="360" y="80" width="16" height="240" style="fill:#c9ccd2;stroke:var(--ink)"/>`;
  if(p>.3){const k=ease(seg(p,.3,.6));for(let i=0;i<4;i++)s+=arrow(376,110+i*60,376+60*k,110+i*60,'var(--energie)')}
  if(p>.55)s+=T(450,60,'F perpendiculaire',{s:14,b:1,a:'start'})+T(450,80,'à la paroi, du fluide',{s:14,b:1,a:'start'})+T(450,100,'vers la paroi',{s:14,b:1,a:'start'});if(p>.75)s+=T(460,370,'F = P × S',{s:24,b:1,c:'var(--acc-ink)',a:'start'})+T(460,395,'P en Pa, S en m²',{s:13,c:'var(--mut)',a:'start'});
  if(p>.88)s+=T(200,370,'1 bar = 10⁵ Pa',{s:14,b:1});return s}
/* seringue */
function seringue(x,y,V,Vmax=60,col='var(--acc)',t=0,n=12){const L=260*V/Vmax;let s=`<rect x="${x}" y="${y}" width="280" height="60" rx="6" style="fill:none;stroke:var(--ink);stroke-width:2.5"/><rect x="${x-26}" y="${y+24}" width="26" height="12" style="fill:#ccc;stroke:var(--ink)"/>`;
  s+=boite(x+2,y+2,L,56,n,t,{gas:true,speed:1.4,col}).replace(/stroke:var\(--ink\);stroke-width:2\.5/,'stroke:none');s+=`<rect x="${x+L}" y="${y+2}" width="12" height="56" style="fill:#555"/><rect x="${x+L+12}" y="${y+26}" width="${300-L}" height="8" style="fill:#888"/><rect x="${x+L+300-L+12}" y="${y+8}" width="10" height="44" style="fill:#555"/>`;return s}
/* 3. loi de Mariotte */
function mariotte(p){const V=lerp(60,20,ease(seg(p,.05,.6)));const P=1.0*60/V;let s=seringue(60,60,V,60,'var(--acc)',p*3);
  s+=`<circle cx="30" cy="90" r="0"/>`+T(200,160,'V = '+fr(V,0)+' mL   P = '+fr(P,2)+' bar',{s:16,b:1});
  const pts=[];for(let v=60;v>=V;v-=1)pts.push([v,60/v]);const Pl=plot(120,190,400,170,[0,70],[0,3.5],[{pts,c:'var(--energie)',w:3}],'V (mL)','P (bar)',{tx:[0,20,40,60],ty:[0,1,2,3]});s+=Pl.svg;
  if(p>.7)s+=T(470,170,'P × V = constante',{s:18,b:1,c:'var(--acc-ink)'});return s}
/* 4. loi fondamentale : plongeur */
function plongee(p){let s=`<rect x="60" y="80" width="300" height="320" style="fill:#7fb0de;opacity:.45"/><line x1="60" x2="360" y1="80" y2="80" style="stroke:var(--acc);stroke-width:3"/>`+T(370,84,'surface : P₀',{s:13,b:1,a:'start'});
  for(let i=1;i<=3;i++){s+=`<line x1="55" x2="65" y1="${80+i*100}" y2="${80+i*100}" style="stroke:var(--ink)"/>`+T(50,84+i*100,i*10+' m',{s:12,a:'end'})}
  const h=30*ease(seg(p,.05,.8));const y=80+h*10;s+=`<ellipse cx="210" cy="${y}" rx="26" ry="12" style="fill:#222"/><circle cx="240" cy="${y-6}" r="9" style="fill:#f0c9a0"/>`;
  const P=1.013+h/10*1.0;s+=`<rect x="420" y="160" width="160" height="60" rx="8" style="fill:#111"/>`+T(500,198,fr(P,2)+' bar',{s:22,b:1,c:'#7fffb0'})+T(500,240,'profondeur : '+fr(h,1)+' m',{s:14,b:1});
  if(p>.85)s+=T(470,300,'P = P₀ + ρ g h',{s:22,b:1,c:'var(--acc-ink)'})+T(470,330,'+ 1 bar tous les 10 m d’eau',{s:14,b:1});return s}
/* 5. même niveau, même pression */
function niveaux(p){let s='';const k=ease(seg(p,0,.6));const lvl=lerp(330,160,k);const tubes=[[90,150],[270,300],[400,520]];
  tubes.forEach(([a,b])=>s+=`<rect x="${a}" y="${lvl}" width="${b-a}" height="${330-lvl}" style="fill:#7fb0de;opacity:.55"/>`);s+=`<rect x="90" y="330" width="430" height="40" style="fill:#7fb0de;opacity:.55"/>`;
  s+=`<path d="M90 90 L90 370 L520 370 L520 90 M400 90 L400 330 L300 330 L300 90 M270 90 L270 330 L150 330 L150 90" style="fill:none;stroke:var(--ink);stroke-width:3"/>`;
  if(p>.6){[[120,260],[285,260],[460,260]].forEach(([x,y],i)=>s+=`<circle cx="${x}" cy="${y}" r="6" style="fill:var(--energie)"/>`+T(x,y+22,'ABC'[i],{s:14,b:1}));s+=`<line x1="80" x2="530" y1="260" y2="260" style="stroke:var(--energie);stroke-dasharray:6 5"/>`}
  if(p>.8)s+=T(300,50,'même plan horizontal, même fluide : même pression',{s:16,b:1,c:'var(--acc-ink)'});return s}

const SL_C=[
 {title:'Un fluide, deux échelles',dur:9,html:`<p>Un fluide (liquide ou gaz) n’a pas de forme propre et peut s’écouler.</p><ul><li>Échelle <b>microscopique</b> : entités en mouvement désordonné, au contact (liquide) ou très espacées (gaz).</li><li>Échelle <b>macroscopique</b> : masse volumique ρ = m / V, température (T en K = θ en °C + 273,15), pression.</li></ul>`,frame:micro},
 {title:'Force pressante et pression',dur:10,html:`<p>Un fluide exerce sur une surface S une force pressante :</p><ul><li>perpendiculaire à la surface ;</li><li>orientée du fluide vers la surface ;</li><li>de valeur F = P × S.</li></ul><p>La pression traduit les chocs des entités sur les parois. P₀ = 1,013 × 10⁵ Pa.</p>`,frame:pressante},
 {title:'La loi de Mariotte',dur:11,html:`<p>Pour une quantité de gaz donnée, à température constante :</p><p class="f">P × V = constante     P_{1} V_{1} = P_{2} V_{2}</p><p>Si le volume diminue, les chocs sur les parois sont plus fréquents : la pression augmente.</p>`,frame:mariotte},
 {title:'La loi fondamentale de la statique des fluides',dur:12,html:`<p>Fluide incompressible au repos (axe z vers le haut) :</p><p class="f">P_{B} − P_{A} = ρ × g × (z_{A} − z_{B})</p><p>À la profondeur h : P = P₀ + ρ g h. Dans l’eau, la pression augmente d’environ 1 bar tous les 10 m.</p>`,frame:plongee},
 {title:'Même niveau, même pression',dur:8,html:`<p>Tous les points d’un même plan horizontal d’un même fluide au repos sont à la même pression : c’est pourquoi l’eau est au même niveau dans des vases communicants.</p><p class="small">La loi ne s’applique pas directement aux gaz, compressibles.</p>`,frame:niveaux}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>{const P1=PICK([1.0,1.2,1.5]),V1=PICK([40,50,60]),V2=PICK([20,25,30]);const h=PICK([5,12,18,25]);const S=PICK([.5,1,2])*1e-2;return{P1,V1,V2,P2:P1*V1/V2,h,S}},stages:[
 {title:'Force pressante',kind:'num',html:v=>`<p>Un hublot de surface S = ${fr(v.S*1e4,0)} × 10⁻⁴ m² est soumis, côté air, à la pression P₀ = 1,0 × 10⁵ Pa.</p>`,q:'Calcule la force pressante exercée par l’air.',u:'N',a:v=>1e5*v.S,tol:.01,hints:['F = P × S.'],frame:p=>pressante(1)},
 {title:'Loi de Mariotte',kind:'num',html:v=>`<p>Une seringue bouchée contient ${v.V1} mL d’air à P₁ = ${fr(v.P1,1)} bar. On comprime lentement (température constante) jusqu’à V₂ = ${v.V2} mL.</p>`,q:'Calcule la pression P₂.',u:'bar',a:v=>v.P2,tol:.01,hints:['P₁ V₁ = P₂ V₂.'],frame:p=>mariotte(1)},
 {title:'Pression en plongée',kind:'num',html:v=>`<p>Un plongeur descend à ${v.h} m de profondeur. ρ = 1,0 × 10³ kg·m⁻³, g = 9,8 N·kg⁻¹, P₀ = 1,013 × 10⁵ Pa.</p>`,q:'Calcule la pression qu’il subit, en bar.',u:'bar',a:v=>(1.013e5+1e3*9.8*v.h)/1e5,tol:.01,hints:['P = P₀ + ρ g h, en Pa.','1 bar = 10⁵ Pa.'],frame:p=>plongee(1)},
 {title:'Même pression ?',kind:'choice',html:`<p>A, B et C sont dans l’eau au repos, sur un même plan horizontal.</p>`,q:'Comparer leurs pressions :',opts:['P_A = P_B = P_C','P_B est la plus grande','cela dépend de la forme du récipient'],a:0,hints:['Même fluide au repos, même altitude.'],frame:p=>niveaux(1)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer une force pressante.</li><li>Utiliser la loi de Mariotte.</li><li>Appliquer P<sub>B</sub> − P<sub>A</sub> = ρ g (z<sub>A</sub> − z<sub>B</sub>).</li></ul></div><p>Dans <b>Manipuler</b>, vérifie la loi de Mariotte avec une seringue.</p>`,frame:plongee}]};

/* paillasse : loi de Mariotte */
const DEF={views:[{id:'graph',t:()=>'📈 P = f(1/V)',empty:'Relève au moins 2 mesures.',draw:(S,M)=>S.pts.length<2?'':plot(80,40,470,310,[0,.07],[0,3],[{pts:S.pts.map(q=>[1/q[0],q[1]]),dots:1,c:'var(--energie)'}],'1/V (mL⁻¹)','P (bar)',{tx:[0,.02,.04,.06],ty:[0,1,2,3]}).svg}],
title:'Vérifier la loi de Mariotte',kick:'Paillasse virtuelle : seringue et pressiomètre',
mission(){return{k:PICK([48,54,60,66]),Vq:PICK([18,22,26])}},
init(){return{V:60,pts:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> une seringue reliée à un pressiomètre contient de l’air. Fais varier le volume <b>lentement</b>, relève plusieurs couples (V ; P), puis détermine la constante P × V (en bar·mL) et prévois la pression pour <b>V = ${M.Vq} mL</b>.</p><p class="small">Le volume du tuyau est négligeable. L’onglet graphique trace P en fonction de 1/V.</p>`,
objs(){return[]},
P(S,M){return M.k/S.V},
draw(S,M,E){let s=seringue(80,120,S.V,70,'var(--acc)',Date.now()/3000,14);s+=`<line x1="54" x2="30" y1="150" y2="150" style="stroke:var(--ink);stroke-width:4"/><rect x="20" y="40" width="160" height="64" rx="8" style="fill:#111"/>`+T(100,80,fr(DEF.P(S,M),3)+' bar',{s:20,b:1,c:'#7fffb0'});
  for(let v=0;v<=70;v+=10)s+=`<line x1="${80+260*v/70}" x2="${80+260*v/70}" y1="180" y2="188" style="stroke:var(--ink)"/>`+T(80+260*v/70,204,String(v),{s:11,c:'var(--mut)'});s+=T(380,204,'mL',{s:11,c:'var(--mut)'});
  s+=T(240,250,'V = '+S.V+' mL',{s:18,b:1});if(S.pts.length){s+=T(470,60,'relevés',{s:13,b:1});S.pts.slice(-8).forEach((q,i)=>s+=T(470,82+i*20,q[0]+' mL ; '+fr(q[1],3)+' bar',{s:12}))}return s},
controls(S,M){return[{label:'Volume',items:[{t:'− 5 mL',a:'m5'},{t:'− 1 mL',a:'m1'},{t:'+ 1 mL',a:'p1'},{t:'+ 5 mL',a:'p5'},{t:'Noter (V ; P)',a:'note'}]},{label:'Résultats',items:[{inp:'k',ph:'P × V =',u:'bar·mL'},{inp:'Pq',ph:'P =',u:'bar'},{t:'Vérifier',a:'check'}]}]},
act(a,S,M,E){const st={m5:-5,m1:-1,p1:1,p5:5}[a];if(st!=null){S.V=Math.max(15,Math.min(70,S.V+st));return true}
  if(a==='note'){if(S.pts.some(q=>q[0]===S.V))return E.say('Déjà noté : change le volume.');S.pts.push([S.V,DEF.P(S,M)]);return true}
  if(a==='check'){if(S.pts.length<4)return E.say('Relève au moins 4 couples (V ; P).');const k=E.inp('k'),pq=E.inp('Pq');S.ans={k,pq};const ok1=E.cmp(k,M.k,Math.abs(k-M.k)<=.03*M.k),ok2=E.cmp(pq,M.k/M.Vq,Math.abs(pq-M.k/M.Vq)<=.03*M.k/M.Vq);S.ans.ok=ok1&&ok2;return S.ans.ok?E.ok('Exact : P × V ≈ '+M.k+' bar·mL, donc P = '+fr(M.k/M.Vq,2)+' bar pour '+M.Vq+' mL.'):E.err(ok1?'P = constante / V.':'Calcule P × V pour chaque relevé : la valeur doit être la même.','calc')}},
hint(S,M){if(S.pts.length<4)return 'Note des couples (V ; P) pour des volumes variés.';return 'P × V est constant : P est proportionnelle à 1/V (droite passant par l’origine).'},
bilan(S,M,E){return{items:[[S.pts.length>=4,'Au moins 4 mesures'],[S.ans.k!=null&&Math.abs(S.ans.k-M.k)<=.03*M.k,'Constante P × V trouvée',M.k+' bar·mL'],[S.ans.pq!=null&&Math.abs(S.ans.pq-M.k/M.Vq)<=.03*M.k/M.Vq,'Prévision correcte','P = '+fr(M.k/M.Vq,2)+' bar']],html:'<p class="small">On comprime lentement pour que la température reste constante.</p>'}},
demo:[['a','note'],['a','m5'],['a','m5'],['a','note'],['a','m5'],['a','m5'],['a','note'],['a','m5'],['a','m5'],['a','note'],['i','k',(S,M)=>String(M.k)],['i','Pq',(S,M)=>fr(M.k/M.Vq,3)],['a','check']]};

window.CHAP={num:17,level:'premiere',chip:'17',theme:'mouvement',themeName:'Première spé · Mouvement et interactions',title:'Fluides au repos',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Étudie la poussée d’Archimède, conséquence de la pression dans un fluide.',items:[{t:'Poussée d’Archimède',d:'Masse volumique, flottaison.',href:'../labs/archimede.html'}]}]};
}
