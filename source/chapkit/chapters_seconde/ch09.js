{
/* Seconde · Chapitre 9 · Optique : réfraction, lentilles, spectres */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const rad=d=>d*Math.PI/180,deg=r=>r*180/Math.PI;
const ray=(x1,y1,x2,y2,c='#e0302a',w=2.5,dash='')=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" style="stroke:${c};stroke-width:${w};${dash?'stroke-dasharray:'+dash:''}"/>`;
const mid=(x1,y1,x2,y2,c='#e0302a')=>{const mx=(x1+x2)/2,my=(y1+y2)/2,a=Math.atan2(y2-y1,x2-x1);return `<path d="M${mx+8*Math.cos(a)} ${my+8*Math.sin(a)} L${mx-8*Math.cos(a)+5*Math.sin(a)} ${my-8*Math.sin(a)-5*Math.cos(a)} L${mx-8*Math.cos(a)-5*Math.sin(a)} ${my-8*Math.sin(a)+5*Math.cos(a)}Z" style="fill:${c}"/>`};
/* 1. propagation rectiligne */
function rectiligne(p){let s=`<circle cx="80" cy="200" r="16" style="fill:#ffd23f;stroke:var(--ink)"/>`;[200,320,440].forEach((x,i)=>s+=`<rect x="${x-6}" y="80" width="12" height="${105}" style="fill:#555"/><rect x="${x-6}" y="215" width="12" height="105" style="fill:#555"/>`);
  const k=ease(seg(p,.1,.6));s+=ray(96,200,96+(480-96)*k,200,'#f2b705',6);if(k>.98)s+=`<circle cx="520" cy="200" r="10" style="fill:#f2b705;opacity:.6"/>`+`<rect x="530" y="80" width="8" height="240" style="fill:#ddd;stroke:var(--ink)"/>`;
  if(p>.65)s+=T(300,360,'dans un milieu homogène et transparent, la lumière se propage en ligne droite',{s:14,b:1,c:'var(--acc-ink)'})+T(300,50,'c = 3,00 × 10⁸ m/s dans le vide (et l’air)',{s:15,b:1});return s}
/* 2. réfraction */
function refraction(p,i1d=null,n1=1,n2=1.5){const i1=i1d!=null?rad(i1d):rad(lerp(10,70,ease(p)));const i2=Math.asin(n1*Math.sin(i1)/n2);const I=[300,210];let s=`<rect x="40" y="210" width="520" height="170" style="fill:#d6e9f7"/>`+T(70,190,'air : n₁ = '+fr(n1,2),{s:13,b:1,a:'start'})+T(70,240,'verre : n₂ = '+fr(n2,2),{s:13,b:1,a:'start'});
  s+=ray(300,50,300,370,'var(--mut)',1.5,'6 5')+T(310,62,'normale',{s:12,c:'var(--mut)',a:'start'});const L=180;const A=[I[0]-L*Math.sin(i1),I[1]-L*Math.cos(i1)],B=[I[0]+L*Math.sin(i2),I[1]+L*Math.cos(i2)];s+=ray(A[0],A[1],I[0],I[1])+mid(A[0],A[1],I[0],I[1])+ray(I[0],I[1],B[0],B[1])+mid(I[0],I[1],B[0],B[1]);
  s+=`<path d="M300 150 A60 60 0 0 0 ${300-60*Math.sin(i1)} ${210-60*Math.cos(i1)}" style="fill:none;stroke:var(--energie);stroke-width:2"/>`+T(300-75*Math.sin(i1/2),210-75*Math.cos(i1/2),'i₁',{s:15,b:1,c:'var(--energie)'});
  s+=`<path d="M300 270 A60 60 0 0 0 ${300+60*Math.sin(i2)} ${210+60*Math.cos(i2)}" style="fill:none;stroke:var(--matiere);stroke-width:2"/>`+T(300+78*Math.sin(i2/2),214+78*Math.cos(i2/2),'i₂',{s:15,b:1,c:'var(--matiere)'});
  s+=T(470,110,'i₁ = '+Math.round(deg(i1))+'°',{s:15,b:1,c:'var(--energie)'})+T(470,300,'i₂ = '+fr(deg(i2),1)+'°',{s:15,b:1,c:'var(--matiere)'});return s}
/* lentille convergente */
const lens=(x,y0=60,y1=340)=>`<line x1="${x}" x2="${x}" y1="${y0}" y2="${y1}" style="stroke:var(--acc);stroke-width:3"/><path d="M${x-9} ${y0+12} L${x} ${y0} L${x+9} ${y0+12}" style="fill:none;stroke:var(--acc);stroke-width:3"/><path d="M${x-9} ${y1-12} L${x} ${y1} L${x+9} ${y1-12}" style="fill:none;stroke:var(--acc);stroke-width:3"/>`;
const axis=(y=200)=>`<line x1="20" x2="580" y1="${y}" y2="${y}" style="stroke:var(--ink);stroke-width:1.5"/>`;
/* 3. foyer */
function foyer(p){const O=320,f=120;let s=axis()+lens(O);s+=T(O-f,222,'F',{s:14,b:1})+T(O+f,222,'F′',{s:14,b:1})+`<circle cx="${O-f}" cy="200" r="3"/><circle cx="${O+f}" cy="200" r="3"/>`;const k=ease(seg(p,.1,.7));
  [-90,-45,45,90].forEach(h=>{const y=200+h;const xe=lerp(40,O+f+140,k);if(xe<=O)s+=ray(40,y,xe,y);else{s+=ray(40,y,O,y);const t=(xe-O)/f;s+=ray(O,y,O+f*Math.min(t,2.2),y-h*Math.min(t,2.2))}});
  if(p>.75)s+=T(O+f+10,150,'foyer image F′',{s:14,b:1,c:'#c0392b',a:'start'})+T(O+f/2,250,'f′ = OF′',{s:14,b:1})+T(300,380,'vergence C = 1 / f′ (en dioptries δ, f′ en m)',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 4. construction d’image */
function image(p,xa=-240,h=-70,f=100){const O=320;const xi=1/(1/f+1/xa);const gam=xi/xa;const A=[O+xa,200],Bp=[O+xa,200+h],Ai=[O+xi,200],Bi=[O+xi,200+h*gam];let s=axis()+lens(O)+`<circle cx="${O-f}" cy="200" r="3"/><circle cx="${O+f}" cy="200" r="3"/>`+T(O-f,222,'F',{s:13,b:1})+T(O+f,222,'F′',{s:13,b:1})+T(O+6,222,'O',{s:13,b:1,a:'start'});
  s+=arrow(A[0],A[1],Bp[0],Bp[1],'var(--ink)')+T(A[0],222,'A',{s:13,b:1})+T(Bp[0]-12,Bp[1],'B',{s:13,b:1});
  if(p>.15){s+=ray(Bp[0],Bp[1],O,Bp[1]);s+=ray(O,Bp[1],lerp(O,Bi[0]+60,ease(seg(p,.15,.35))),lerp(Bp[1],Bi[1]+60*(Bi[1]-Bp[1])/(Bi[0]-O),ease(seg(p,.15,.35))))}
  if(p>.35){const k=ease(seg(p,.35,.55));const e=[lerp(Bp[0],Bi[0]+40,k),lerp(Bp[1],Bi[1]+40*(Bi[1]-Bp[1])/(Bi[0]-Bp[0]),k)];s+=ray(Bp[0],Bp[1],e[0],e[1],'#e07b2a')}
  if(p>.55){const yF=Bi[1];s+=ray(Bp[0],Bp[1],O,yF,'#2a8ce0')+ray(O,yF,lerp(O,Bi[0]+60,ease(seg(p,.55,.75))),yF,'#2a8ce0')}
  if(p>.8)s+=arrow(Ai[0],Ai[1],Bi[0],Bi[1],'var(--mouvement)')+T(Ai[0],222-(Bi[1]>200?40:0),'A′',{s:13,b:1,c:'var(--mouvement)'})+T(Bi[0]+14,Bi[1]+5,'B′',{s:13,b:1,c:'var(--mouvement)',a:'start'})+T(300,380,'image réelle, renversée ; γ = A′B′ / AB = '+fr(gam,2),{s:14,b:1,c:'var(--acc-ink)'});return s}
/* 5. œil réduit */
function oeil(p){let s=`<ellipse cx="320" cy="200" rx="140" ry="120" style="fill:#f8efe6;stroke:var(--ink);stroke-width:2"/>`+axis()+lens(200,110,290)+`<rect x="458" y="120" width="8" height="160" style="fill:#c0392b"/>`;s+=T(200,95,'cristallin → lentille',{s:13,b:1})+T(470,100,'rétine → écran',{s:13,b:1,c:'var(--mouvement)'})+T(150,300,'iris → diaphragme',{s:13,b:1,a:'end'});
  const k=ease(seg(p,.3,.75));const near=k>0;[-60,-30,30,60].forEach(h=>{const y=200+h;s+=(k<.02?ray(40,y,200,y):ray(60,200+(h-0)*(1-k)*0+0,200,y).replace('y1="'+(200+h)+'"','y1="'+(lerp(200+h,200,k))+'"'))+ray(200,y,462,200)});
  s+=T(110,330,k<.5?'objet lointain':'objet proche',{s:13,b:1});s+=T(330,330,k<.5?'cristallin au repos':'cristallin bombé : f′ plus petite',{s:13,c:'var(--mut)'});
  if(p>.8)s+=T(320,370,'accommodation : le cristallin se bombe pour voir net de près',{s:14,b:1,c:'var(--acc-ink)'});return s}
/* 6. dispersion */
function prisme(p){let s=`<path d="M300 80 L400 300 L200 300 Z" style="fill:rgba(200,225,245,.6);stroke:var(--ink);stroke-width:2"/>`;const k=ease(seg(p,.1,.4));s+=ray(40,220,lerp(40,250,k),lerp(220,190,k),'#fff',6)+ray(40,220,lerp(40,250,k),lerp(220,190,k),'#bbb',2);
  if(p>.4){const cols=['#e03030','#f08a24','#f2d024','#3cb44b','#2a7de1','#7b3fc4'];cols.forEach((c,i)=>{const k2=ease(seg(p,.4,.8));s+=ray(250,190,lerp(250,360,k2),lerp(190,200+i*4,k2),c,2)+ray(360,200+i*4,lerp(360,560,k2),lerp(200+i*4,230+i*24,k2),c,3)})}
  if(p>.85)s+=T(300,360,'la lumière blanche est polychromatique : spectre continu',{s:14,b:1,c:'var(--acc-ink)'});return s}
const SL_C=[
 {title:'Propagation rectiligne de la lumière',dur:9,html:`<p>Dans un milieu <b>homogène et transparent</b>, la lumière se propage en ligne droite. On la modélise par des <b>rayons</b>.</p><p>Vitesse : c = 3,00 × 10⁸ m/s dans le vide, presque autant dans l’air.</p>`,frame:rectiligne},
 {title:'La réfraction : loi de Snell-Descartes',dur:12,html:`<p>À la traversée d’une surface entre deux milieux, la lumière change de direction : c’est la <b>réfraction</b>. Les angles sont mesurés par rapport à la <b>normale</b>.</p><p class="f">n_{1} × sin i_{1} = n_{2} × sin i_{2}</p><p>n : indice de réfraction (air 1,00 ; eau 1,33 ; verre 1,5).</p>`,frame:p=>refraction(p)},
 {title:'Lumière blanche et spectres',dur:9,html:`<p>Un prisme <b>disperse</b> la lumière blanche : elle est composée de radiations de couleurs (longueurs d’onde) différentes. Spectre visible : environ 400 nm (violet) à 800 nm (rouge).</p><p>Un corps chaud émet un spectre continu ; un gaz excité émet un spectre de raies.</p>`,frame:prisme}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>({i1:PICK([20,30,40,50,60]),n2:PICK([1.33,1.5]),f:PICK([.05,.1,.2,.25]),AB:PICK([1,2]),g:PICK([-.5,-2,-1.5])}),stages:[
 {title:'Réfraction',kind:'num',html:v=>`<p>Un rayon passe de l’air (n₁ = 1,00) dans ${v.n2===1.33?'l’eau':'le verre'} (n₂ = ${fr(v.n2,2)}) avec un angle d’incidence i₁ = ${v.i1}°.</p>`,q:'Calcule l’angle de réfraction i₂.',u:'°',a:v=>deg(Math.asin(Math.sin(rad(v.i1))/v.n2)),tol:.02,hints:['sin i₂ = n₁ sin i₁ / n₂.','Puis i₂ = arcsin(…) : calculatrice en degrés.'],frame:(p,c,v)=>refraction(1,v.i1,1,v.n2)},
 {title:'Sens de déviation',kind:'choice',html:`<p>En entrant dans un milieu plus réfringent (n₂ plus grand que n₁)…</p>`,q:'le rayon réfracté :',opts:['se rapproche de la normale','s’écarte de la normale','n’est pas dévié'],a:0,frame:p=>refraction(1,50,1,1.5)},
 {title:'Vergence',kind:'num',html:v=>`<p>Une lentille a une distance focale f′ = ${fr(v.f*100,0)} cm.</p>`,q:'Calcule sa vergence.',u:'δ',a:v=>1/v.f,tol:.01,hints:['C = 1 / f′, avec f′ en mètres.'],frame:foyer},
 {title:'Grandissement',kind:'num',html:v=>`<p>Un objet AB = ${v.AB} cm donne une image renversée de grandissement γ = ${fr(v.g,1)}.</p>`,q:'Quelle est la taille de l’image (valeur absolue), en cm ?',u:'cm',a:v=>Math.abs(v.g*v.AB),tol:.01,hints:['A′B′ = |γ| × AB.'],frame:p=>image(1)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Appliquer la loi de Snell-Descartes.</li><li>Construire l’image d’un objet par une lentille convergente.</li><li>Relier lentille et œil.</li></ul></div><p>Dans <b>Manipuler</b>, mesure l’indice d’un demi-cylindre de plexiglas.</p>`,frame:prisme}]};

/* paillasse : indice d’un demi-cylindre */
const DEF={views:[{id:'graph',t:()=>'📈 sin i₁ = f(sin i₂)',empty:'Note au moins 2 mesures.',draw:(S,M)=>S.pts.length<2?'':plot(80,40,470,310,[0,.8],[0,1],[{pts:S.pts.map(q=>[Math.sin(rad(q[1])),Math.sin(rad(q[0]))]),dots:1,c:'#e0302a'}],'sin i₂','sin i₁',{tx:[0,.2,.4,.6,.8],ty:[0,.2,.4,.6,.8,1]}).svg}],
title:'Mesurer l’indice de réfraction du plexiglas',kick:'Paillasse virtuelle : rapporteur et demi-cylindre',
mission(){return{n:PICK([1.45,1.49,1.52])}},
init(){return{i1:20,pts:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un rayon laser arrive au centre de la face plane d’un demi-cylindre de plexiglas. Fais varier l’angle d’incidence i₁, relève l’angle de réfraction i₂ sur le rapporteur, puis détermine l’indice n du plexiglas (n<sub>air</sub> = 1,00).</p>`,
objs(){return[]},
i2(S,M){return Math.round(deg(Math.asin(Math.sin(rad(S.i1))/M.n))*2)/2},
draw(S,M,E){const C=[260,210],R=160;let s=`<circle cx="${C[0]}" cy="${C[1]}" r="${R+22}" style="fill:none;stroke:var(--line)"/>`;for(let a=0;a<360;a+=10){const r=rad(a);s+=`<line x1="${C[0]+(R+14)*Math.cos(r)}" y1="${C[1]+(R+14)*Math.sin(r)}" x2="${C[0]+(R+22)*Math.cos(r)}" y2="${C[1]+(R+22)*Math.sin(r)}" style="stroke:var(--ink)"/>`}
  s+=`<path d="M${C[0]-R} ${C[1]} A${R} ${R} 0 0 0 ${C[0]+R} ${C[1]} Z" style="fill:rgba(200,225,245,.7);stroke:var(--ink);stroke-width:2"/>`+ray(C[0],C[1]-R-30,C[0],C[1]+R+30,'var(--mut)',1.2,'6 5');
  const i1=rad(S.i1),i2=rad(DEF.i2(S,M));s+=ray(C[0]-(R+20)*Math.sin(i1),C[1]-(R+20)*Math.cos(i1),C[0],C[1],'#e0302a',3)+ray(C[0],C[1],C[0]+(R+20)*Math.sin(i2),C[1]+(R+20)*Math.cos(i2),'#e0302a',3);
  for(let d=0;d<=90;d+=10){s+=T(C[0]-(R+36)*Math.sin(rad(d)),C[1]-(R+36)*Math.cos(rad(d))+4,String(d),{s:10,c:'var(--mut)'})+T(C[0]+(R+36)*Math.sin(rad(d)),C[1]+(R+36)*Math.cos(rad(d))+4,String(d),{s:10,c:'var(--mut)'})}
  s+=T(500,60,'i₁ = '+S.i1+'°',{s:18,b:1});if(S.pts.length){s+=T(510,100,'relevés',{s:13,b:1});S.pts.slice(-8).forEach((q,i)=>s+=T(510,122+i*20,q[0]+'° → '+fr(q[1],1)+'°',{s:12}))}return s},
controls(S,M){return[{label:'Angle d’incidence',items:[{t:'− 10°',a:'m10'},{t:'− 1°',a:'m1'},{t:'+ 1°',a:'p1'},{t:'+ 10°',a:'p10'},{t:'Noter (i₁ ; i₂)',a:'note'}]},{label:'Résultat',items:[{inp:'n',ph:'n =',u:''},{t:'Vérifier',a:'check'}]}]},
act(a,S,M,E){const st={m10:-10,m1:-1,p1:1,p10:10}[a];if(st!=null){S.i1=Math.max(0,Math.min(80,S.i1+st));return true}
  if(a==='note'){if(S.pts.some(q=>q[0]===S.i1))return E.say('Déjà noté.');if(S.i1===0)return E.say('À incidence nulle, le rayon n’est pas dévié : choisis un autre angle.');S.pts.push([S.i1,DEF.i2(S,M)]);return true}
  if(a==='check'){if(S.pts.length<3)return E.say('Relève au moins 3 couples d’angles.');const n=E.inp('n');S.ans.n=n;S.ans.ok=E.cmp(n,M.n,Math.abs(n-M.n)<=.04);return S.ans.ok?E.ok('Exact : n ≈ '+fr(M.n,2)+' (pente de sin i₁ = f(sin i₂)).'):E.err('n = sin i₁ / sin i₂ (calculatrice en degrés), ou la pente du graphique.','n')}},
hint(S,M){if(S.pts.length<3)return 'Note plusieurs couples (i₁ ; i₂), par exemple tous les 10°.';return 'n₁ sin i₁ = n sin i₂ avec n₁ = 1 : n = sin i₁ / sin i₂.'},
bilan(S,M,E){return{items:[[S.pts.length>=3,'Au moins 3 mesures'],[!!S.ans.ok,'Indice déterminé','n = '+fr(M.n,2)]],html:'<p class="small">Le rayon arrive au centre du demi-cylindre : il n’est pas dévié en ressortant par la face courbe.</p>'}},
demo:[['a','note'],['a','p10'],['a','note'],['a','p10'],['a','note'],['i','n',(S,M)=>fr(M.n,2)],['a','check']]};

window.CHAP={num:9,level:'seconde',chip:'9',theme:'ondes',themeName:'Seconde · Ondes et signaux',title:'Optique',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
