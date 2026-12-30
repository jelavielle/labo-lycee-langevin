{
/* Seconde · Chapitre 3 · Décrire un mouvement */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const sb=j=>String(j).replace(/\d/g,c=>'₀₁₂₃₄₅₆₇₈₉'[c]);
const dot=(x,y,c='var(--ink)',r=5)=>`<circle cx="${x}" cy="${y}" r="${r}" style="fill:${c}"/>`;
/* 1. référentiel : vélo et valve */
function valve(p){let s='';const t=p*4;const xc=80+t*100;const R=50;s+=`<line x1="20" x2="580" y1="${200+R}" y2="${200+R}" style="stroke:var(--ink);stroke-width:3"/>`;
  s+=`<circle cx="${xc}" cy="200" r="${R}" style="fill:none;stroke:var(--ink);stroke-width:4"/><circle cx="${xc}" cy="200" r="5" style="fill:var(--ink)"/>`;
  let d='';for(let u=0;u<=t;u+=.02){const a=u*100/R;d+=(u?'L':'M')+(80+u*100-R*Math.sin(a))+' '+(200+R*Math.cos(a))}const a=t*100/R;s+=`<path d="${d}" style="fill:none;stroke:var(--mouvement);stroke-width:2.5"/>`+dot(xc-R*Math.sin(a),200+R*Math.cos(a),'var(--mouvement)',7);
  s+=T(300,60,'trajectoire de la valve dans le référentiel terrestre : une cycloïde',{s:15,b:1,c:'var(--mouvement)'});if(p>.6)s+=T(300,330,'dans le référentiel du vélo : un cercle',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 2. types de mouvement : chronophotographies */
function types(p){let s='';const rows=[['rectiligne uniforme',i=>[60+i*55,80]],['rectiligne accéléré',i=>[60+i*i*5,170]],['rectiligne ralenti',i=>[60+i*(17-i)*3.4,260]],['circulaire uniforme',i=>[495+60*Math.cos(i*.7),200+60*Math.sin(i*.7)]]];
  rows.forEach(([n,f],r)=>{if(p<r*.2)return;const k=Math.floor(ease(seg(p,r*.2,r*.2+.3))*9);for(let i=0;i<=k&&i<9;i++){const [x,y]=f(i);s+=dot(x,y,r===3?'var(--acc)':'var(--ink)')}if(r<3)s+=T(60,f(0)[1]-20,n,{s:14,b:1,a:'start'});else s+=T(495,300,n,{s:14,b:1,c:'var(--acc-ink)'})});
  if(p>.85)s+=T(220,360,'positions à intervalles de temps égaux',{s:13,c:'var(--mut)'});return s}
/* 3. vecteur vitesse */
function vvec(p){const P=[];for(let i=0;i<7;i++)P.push([70+i*75,280-i*i*5]);let s='';P.forEach((q,i)=>s+=dot(q[0],q[1],i===3?'var(--acc)':'var(--ink)')+T(q[0]-6,q[1]+22,'M'+sb(i),{s:12,b:1}));
  const a=P[3],b=P[4];if(p>.25)s+=`<line x1="${a[0]}" y1="${a[1]}" x2="${lerp(a[0],b[0],ease(seg(p,.25,.5)))}" y2="${lerp(a[1],b[1],ease(seg(p,.25,.5)))}" style="stroke:var(--mut);stroke-dasharray:5 4;stroke-width:2"/>`;
  if(p>.55){const k=ease(seg(p,.55,.8));s+=arrow(a[0],a[1],a[0]+(b[0]-a[0])*1.2*k,a[1]+(b[1]-a[1])*1.2*k,'var(--acc)');if(p>.8)s+=T(a[0]+(b[0]-a[0])*1.2+18,a[1]+(b[1]-a[1])*1.2-6,'v⃗₃',{s:16,b:1,c:'var(--acc-ink)',a:'start'})}
  if(p>.85)s+=bubble(110,40,380,'v₃ = M₃M₄ / Δt, direction de M₃ vers M₄');return s}
/* 4. vitesse moyenne vs instantanée */
function vmoy(p){const pts=[];for(let i=0;i<=60;i++){const t=i/60*60;const v=t<10?13*t:t<40?130:t<50?130-11*(t-40):20;pts.push([t,v])}const Pl=plot(80,40,460,280,[0,60],[0,150],[{pts:pts.filter(q=>q[0]<=p*60),c:'var(--energie)',w:3}],'t (min)','v (km/h)',{tx:[0,10,20,30,40,50,60],ty:[0,50,100,150]});
  let s=Pl.svg;if(p>.7)s+=`<line x1="${Pl.X(0)}" x2="${Pl.X(60)}" y1="${Pl.Y(98)}" y2="${Pl.Y(98)}" style="stroke:var(--acc);stroke-width:2.5;stroke-dasharray:7 5"/>`+T(Pl.X(30),Pl.Y(98)+20,'vitesse moyenne : 98 km/h',{s:14,b:1,c:'var(--acc-ink)'});
  if(p>.85)s+=T(300,380,'v_{moy} = d / Δt ne dit rien de la nature du mouvement',{s:15,b:1});return s}
/* 5. conversion */
function conv(p){let s='';s+=T(300,90,'1 km/h = 1 000 m ÷ 3 600 s',{s:22,b:1});if(p>.3)s+=T(300,150,'÷ 3,6 : km/h → m/s',{s:22,b:1,c:'var(--acc-ink)'});if(p>.5)s+=T(300,200,'× 3,6 : m/s → km/h',{s:22,b:1,c:'var(--energie)'});if(p>.75)s+=T(300,280,'90 km/h = 90 ÷ 3,6 = 25 m/s',{s:20,b:1});return s}
const SL_C=[
 {title:'Système et référentiel',dur:14,html:`<p>Le <b>système</b> est l’objet étudié, souvent modélisé par un point.</p><p>Un <b>référentiel</b> est un objet de référence par rapport auquel on étudie le mouvement d’un système. Il est défini par trois éléments :</p><ol><li>un <b>solide indéformable</b>, qui sert d’origine ;</li><li>un <b>espace</b> repéré par trois axes indépendants les uns des autres ;</li><li>une <b>horloge</b>, pour repérer les dates.</li></ol><p>Exemples : référentiel terrestre, géocentrique, héliocentrique. La <b>trajectoire</b> dépend du référentiel : le mouvement est <b>relatif</b>.</p>`,frame:valve},
 {title:'Nature d’un mouvement',dur:10,html:`<p>Sur une chronophotographie (positions à intervalles réguliers Δt) :</p><ul><li>trajectoire <b>rectiligne</b>, <b>circulaire</b> ou <b>curviligne</b> ;</li><li>vitesse <b>constante</b> (uniforme), <b>croissante</b> (accéléré) ou <b>décroissante</b> (ralenti).</li></ul>`,frame:types},
 {title:'Le vecteur vitesse',dur:11,html:`<p>Le vecteur vitesse au point M<sub>i</sub> :</p><ul><li>origine : M<sub>i</sub> ;</li><li>direction : la droite (M<sub>i</sub>M<sub>i+1</sub>), tangente à la trajectoire ;</li><li>sens : celui du mouvement ;</li><li>valeur : v<sub>i</sub> = M<sub>i</sub>M<sub>i+1</sub> / Δt.</li></ul>`,frame:vvec},
 {title:'Vitesse moyenne et vitesse instantanée',dur:10,html:`<p class="f">v_{moy} = \\frac{d}{Δt}</p><p>La vitesse moyenne se calcule sur tout le trajet ; elle ne renseigne pas sur la nature du mouvement. La vitesse instantanée (compteur) est la vitesse à un instant donné.</p>`,frame:vmoy},
 {title:'Convertir km/h et m/s',dur:8,html:`<p>1 km/h = 1 000 m / 3 600 s, donc on divise par 3,6 pour passer des km/h aux m/s.</p>`,frame:conv}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>({d:PICK([3.6,4.8,5.4,7.2]),dt:PICK([.04,.05,.1]),ech:PICK([.1,.2]),D:PICK([12,18,42,100]),h:PICK([.25,.5,1,1.5]),kmh:PICK([36,54,72,90,108,130])}),stages:[
 {title:'Nature du mouvement',kind:'choice',html:`<p>Sur une chronophotographie, les positions sont alignées et de plus en plus espacées.</p>`,q:'Le mouvement est :',opts:['rectiligne accéléré','rectiligne uniforme','rectiligne ralenti','circulaire'],a:0,hints:['Positions alignées : rectiligne. Espacement croissant : la vitesse augmente.'],frame:p=>types(p?1:.45)},
 {title:'Valeur de la vitesse',kind:'num',html:v=>`<p>Sur le document, M₃M₄ = ${fr(v.d,1)} cm, échelle 1 cm ↔ ${fr(v.ech,1)} m, Δt = ${fr(v.dt*1000,0)} ms.</p>`,q:'Calcule v₃.',u:'m/s',a:v=>v.d*v.ech/v.dt,tol:.02,hints:['Distance réelle = longueur × échelle.','v₃ = M₃M₄ / Δt, avec Δt en s.'],frame:vvec},
 {title:'Vitesse moyenne',kind:'num',html:v=>`<p>Un cycliste parcourt ${v.D} km en ${fr(v.h,2)} h.</p>`,q:'Vitesse moyenne, en km/h ?',u:'km/h',a:v=>v.D/v.h,tol:.01,hints:['v<sub>moy</sub> = d / Δt.'],frame:vmoy},
 {title:'Conversion',kind:'num',html:v=>`<p>Une voiture roule à ${v.kmh} km/h.</p>`,q:'Convertis en m/s.',u:'m/s',a:v=>v.kmh/3.6,tol:.01,hints:['On divise par 3,6.'],frame:conv},
 {title:'Relativité',kind:'choice',html:`<p>Un passager est assis dans un bus qui roule.</p>`,q:'Dans le référentiel du bus, le passager est :',opts:['immobile','en mouvement'],a:0,frame:valve},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Choisir un référentiel.</li><li>Décrire la nature d’un mouvement.</li><li>Calculer une vitesse et tracer un vecteur vitesse.</li></ul></div><p>Dans <b>Manipuler</b>, utilise deux capteurs pour mesurer des vitesses.</p>`,frame:types}]};

/* paillasse : deux cellules et un chariot */
const DEF={title:'Mesurer des vitesses avec des cellules',kick:'Paillasse virtuelle : chronomètre à cellules',
mission(){const k=PICK(['uniforme','accéléré','ralenti']);return{k,v0:k==='ralenti'?1.4:k==='accéléré'?.3:.8,a:k==='uniforme'?0:k==='accéléré'?.5:-.45}},
init(){return{x1:.2,run:0,res:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un chariot de longueur <b>L = 10,0 cm</b> passe devant une cellule qui mesure sa durée de passage Δt. Place la cellule à plusieurs positions, déduis la vitesse v = L / Δt à chaque endroit, puis donne la <b>nature du mouvement</b>.</p>`,
objs(){return[]},
pos(t,M){return M.v0*t+.5*M.a*t*t},
draw(S,M,E){let s=`<rect x="30" y="250" width="540" height="10" style="fill:#ccc;stroke:var(--ink)"/>`;for(let x=0;x<=1.6;x+=.2)s+=`<line x1="${40+x*320}" x2="${40+x*320}" y1="260" y2="${x*10%2<1e-9||Math.abs(x*10%2-2)<1e-6?272:266}" style="stroke:var(--ink)"/>`+T(40+x*320,290,fr(x,1),{s:11,c:'var(--mut)'});s+=T(560,310,'x (m)',{s:11,c:'var(--mut)'});
  const cx=40+S.x1*320;s+=`<rect x="${cx-4}" y="150" width="8" height="100" style="fill:#555"/><circle cx="${cx}" cy="215" r="5" style="fill:${S.blink?'#e33':'#7a0'}"/>`+T(cx,140,'cellule',{s:12,b:1});
  const t=S.run;const x=Math.min(1.6,DEF.pos(t,M));s+=`<rect x="${40+x*320-32}" y="215" width="32" height="30" rx="4" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`;
  s+=`<rect x="400" y="40" width="170" height="56" rx="8" style="fill:#111"/>`+T(485,76,S.last!=null?'Δt = '+fr(S.last*1000,1)+' ms':'Δt = ---',{s:18,b:1,c:'#7fffb0'});
  if(S.res.length){s+=T(150,40,'relevés',{s:13,b:1});S.res.slice(-5).forEach((r,i)=>s+=T(150,62+i*18,'x = '+fr(r[0],2)+' m : Δt = '+fr(r[1]*1000,1)+' ms',{s:12}))}return s},
tick(dt,S,M){if(S.go){S.run+=dt*1.2;const x=DEF.pos(S.run,M);if(x>=1.6||S.run>8){S.go=false;S.run=0}return true}return false},
controls(S,M){return[{label:'Cellule',items:[{t:'← 0,1 m',a:'m'},{t:'0,1 m →',a:'p'}]},{label:'Expérience',items:[{t:'Lâcher le chariot',a:'go'}]},{label:'Nature du mouvement',items:[{t:'uniforme',a:'k_uniforme'},{t:'accéléré',a:'k_accéléré'},{t:'ralenti',a:'k_ralenti'}]}]},
act(a,S,M,E){if(a==='m'||a==='p'){S.x1=Math.round(Math.max(.1,Math.min(1.4,S.x1+(a==='p'?.1:-.1)))*10)/10;return true}
  if(a==='go'){const xa=S.x1-.1,xb=S.x1;const ta=DEF.tAt(xa,M),tb=DEF.tAt(xb,M);if(!isFinite(tb))return E.say('Le chariot s’arrête avant la cellule : rapproche-la.');S.last=tb-ta;S.res.push([S.x1,S.last]);S.go=true;S.run=0;return E.say('v = L / Δt = '+fr(.1/S.last,2)+' m/s à x = '+fr(S.x1,1)+' m.')}
  if(a.startsWith('k_')){const xs=new Set(S.res.map(r=>r[0]));if(xs.size<2)return E.say('Mesure Δt à au moins deux positions différentes.');S.ans.ok=a.slice(2)===M.k;return S.ans.ok?E.ok('Exact : mouvement '+M.k+'.'):E.err('Compare les vitesses v = L / Δt aux différentes positions.','k')}},
tAt(x,M){if(M.a===0)return x/M.v0;const D=M.v0*M.v0+2*M.a*x;if(D<0)return Infinity;return(-M.v0+Math.sqrt(D))/M.a},
hint(S,M){if(S.res.length<2)return 'Place la cellule près du départ, lâche le chariot, puis recommence plus loin.';return 'Δt plus court : le chariot va plus vite.'},
bilan(S,M,E){return{items:[[new Set(S.res.map(r=>r[0])).size>=2,'Mesures à plusieurs positions'],[!!S.ans.ok,'Nature du mouvement trouvée','mouvement '+M.k]],html:'<p class="small">v = L / Δt : plus la durée de passage est courte, plus la vitesse est grande.</p>'}},
demo:[['a','go'],['f',(S)=>{S.go=false}],['a','p'],['a','p'],['a','p'],['a','go'],['f',(S)=>{S.go=false}],['f',(S,M,B)=>B.act('k_'+M.k)]]};

window.CHAP={num:3,level:'seconde',chip:'3',theme:'mouvement',themeName:'Seconde · Mouvement et interactions',title:'Décrire un mouvement',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Étudie des chronophotographies.',items:[{t:'Chronophotographie',d:'Positions et vecteurs vitesse.',href:'../labs/chronophotographie.html'}]}]};
}
