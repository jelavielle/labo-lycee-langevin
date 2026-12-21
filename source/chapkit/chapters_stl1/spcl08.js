{
/* Première STL · SPCL · Chapitre 8 · Lentilles minces et focométrie */
//@use A chapters_premiere/ch06.js
const {t:T,ease,seg,arrow}=G;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',');
function stenope(p){let s='';s+=`<rect x="250" y="90" width="260" height="220" style="fill:#2a2a2a;stroke:var(--ink)"/><rect x="246" y="196" width="8" height="8" style="fill:#fff"/>`+T(250,330,'sténopé (petit trou)',{s:13,b:1});
  s+=`<line x1="110" y1="110" x2="110" y2="200" style="stroke:#e0a030;stroke-width:8"/><path d="M95 120 L110 95 L125 120 Z" style="fill:#e0a030"/>`+T(110,230,'objet',{s:13,b:1});
  if(p>.25)s+=`<line x1="110" y1="100" x2="500" y2="${200+100*(390/140)*.5}" style="stroke:#f2c94c;stroke-width:1.5;opacity:.8"/><line x1="110" y1="200" x2="500" y2="${200-0}" style="stroke:#f2c94c;stroke-width:1.5;opacity:.8"/>`;
  if(p>.5)s+=`<line x1="505" y1="200" x2="505" y2="${200+100*(255/140)*.5}" style="stroke:#e0a030;stroke-width:6"/>`+T(470,370,'image renversée',{s:13,b:1});
  if(p>.8)s+=T(300,50,'la lumière se propage en ligne droite : modèle du rayon lumineux',{s:15,b:1,c:'var(--acc-ink)'});return s}
function autocol(p){let s='';s+=`<line x1="40" x2="560" y1="200" y2="200" style="stroke:var(--mut);stroke-dasharray:6 4"/>`;s+=`<rect x="70" y="160" width="10" height="80" style="fill:#e0a030"/>`+T(75,260,'objet',{s:13,b:1});
  s+=`<ellipse cx="300" cy="200" rx="12" ry="90" style="fill:rgba(150,190,230,.5);stroke:var(--ink)"/>`+T(300,310,'lentille',{s:13,b:1});s+=`<rect x="470" y="100" width="12" height="200" style="fill:#aac"/>`+T(476,320,'miroir plan',{s:13,b:1});
  const k=ease(seg(p,.1,.6));[-30,0,30].forEach(h=>{s+=`<line x1="80" y1="${200+h*.3}" x2="${80+220*k}" y2="${200+h*.3+(h-h*.3)*k}" style="stroke:#e0a030;stroke-width:2"/>`;if(k>=1)s+=`<line x1="300" y1="${200+h}" x2="470" y2="${200+h}" style="stroke:#e0a030;stroke-width:2"/>`});
  if(p>.6)s+=arrow(300,95,80,95,'var(--acc)')+T(190,85,'f′',{s:18,b:1,c:'var(--acc-ink)'});if(p>.75)s+=T(300,370,'image nette sur l’objet : l’objet est dans le plan focal',{s:15,b:1,c:'var(--acc-ink)'});return s}
function bessel(p){let s='';const X=c=>60+c*4.4;s+=`<line x1="50" x2="560" y1="230" y2="230" style="stroke:var(--ink);stroke-width:3"/>`;s+=`<rect x="${X(0)-5}" y="190" width="10" height="40" style="fill:#e0a030"/>`+T(X(0),260,'objet',{s:13,b:1})+`<rect x="${X(100)-4}" y="140" width="8" height="90" style="fill:#ccc;stroke:var(--ink)"/>`+T(X(100),260,'écran',{s:13,b:1});
  const f=20,D=100,d=Math.sqrt(D*D-4*D*f),x1=(D-d)/2,x2=(D+d)/2;const k=p<.5?ease(seg(p,0,.4)):ease(seg(p,.5,.9));const xl=p<.5?x1*k:x1+(x2-x1)*k;s+=`<ellipse cx="${X(xl)}" cy="200" rx="8" ry="45" style="fill:rgba(150,190,230,.5);stroke:var(--ink)"/>`;
  if(p>.35)s+=`<line x1="${X(x1)}" x2="${X(x1)}" y1="250" y2="290" style="stroke:var(--matiere);stroke-width:2"/>`+T(X(x1),305,'position 1',{s:12,b:1,c:'var(--matiere)'});
  if(p>.85){s+=`<line x1="${X(x2)}" x2="${X(x2)}" y1="250" y2="290" style="stroke:var(--matiere);stroke-width:2"/>`+T(X(x2),305,'position 2',{s:12,b:1,c:'var(--matiere)'})+arrow(X(x1),285,X(x2),285,'var(--acc)')+T((X(x1)+X(x2))/2,280,'d',{s:15,b:1,c:'var(--acc-ink)'})}
  s+=T(300,80,'f′ = (D² − d²) ÷ (4D)',{s:22,b:1});s+=T(300,120,'possible si D > 4 f′',{s:15,c:'var(--mut)'});return s}
const SLX=[
 {title:'Chambre noire et sténopé',dur:10,html:`<p>Une boîte noire percée d’un petit trou (<b>sténopé</b>) donne d’un objet une image réelle renversée. Elle s’explique par la propagation rectiligne de la lumière : c’est le <b>modèle du rayon lumineux</b>.</p>`,frame:stenope},
 {title:'Focométrie : l’autocollimation',dur:11,html:`<p>On accole un miroir plan à la lentille et on déplace l’ensemble jusqu’à obtenir une image nette <b>sur l’objet lui-même</b>.</p><p>L’objet est alors dans le plan focal objet : la distance objet-lentille vaut f′.</p>`,frame:autocol},
 {title:'Focométrie : la méthode de Bessel',dur:12,html:`<p>On fixe la distance objet-écran D (avec D > 4f′). Il existe deux positions de la lentille donnant une image nette, séparées de d :</p><p class="f">f′ = \\frac{D² − d²}{4 D}</p><p>Cette méthode ne demande pas de repérer le centre optique : elle est plus précise.</p>`,frame:bessel}];

/* paillasse : méthode de Bessel */
const BX=c=>40+c*3.4;
const DEF={title:'Méthode de Bessel : mesurer f′',kick:'Paillasse virtuelle · banc d’optique',
mission(){return{f:PICK([8,10,12.5,15,20,25])}},
init(){return{D:60,xl:20,p1:null,p2:null,ans:null}},
missionHTML:M=>`<p><b>Mission :</b> mesure la distance focale f′ d’une lentille convergente par la méthode de Bessel. Choisis la distance objet-écran D (attention : il faut D > 4f′), trouve les <b>deux positions</b> de la lentille donnant une image nette, note-les, puis calcule f′ = (D² − d²) / (4D).</p>`,
objs(){return[]},
err(S,M){const OA=-S.xl;const inv=1/M.f+1/OA;if(Math.abs(inv)<1e-9)return 1e3;const OAp=1/inv;if(OAp<=0)return 1e3;return S.xl+OAp-S.D},
draw(S,M){let s=`<line x1="30" x2="570" y1="300" y2="300" style="stroke:var(--ink);stroke-width:4"/>`;for(let c=0;c<=150;c+=10)s+=`<line x1="${BX(c)}" x2="${BX(c)}" y1="300" y2="${c%50?308:314}" style="stroke:var(--ink)"/>`+(c%50?'':T(BX(c),332,c+' cm',{s:12,c:'var(--mut)'}));
  s+=`<rect x="${BX(0)-8}" y="220" width="16" height="80" style="fill:#555"/><text x="${BX(0)}" y="250" text-anchor="middle" style="font:bold 26px Arial;fill:#e0a030">F</text>`;
  s+=`<ellipse cx="${BX(S.xl)}" cy="250" rx="7" ry="42" style="fill:rgba(150,190,230,.6);stroke:var(--ink)"/>`+T(BX(S.xl),210,fr(S.xl,1)+' cm',{s:12,b:1});
  s+=`<rect x="${BX(S.D)-4}" y="190" width="8" height="110" style="fill:#ddd;stroke:var(--ink)"/>`+T(BX(S.D),182,'D = '+fr(S.D,0)+' cm',{s:12,b:1});
  const e=Math.abs(DEF.err(S,M));const OA=-S.xl,OAp=1/(1/M.f+1/OA),g=OAp/OA;const bl=Math.min(10,e*1.2);
  s+=`<defs><filter id="blB"><feGaussianBlur stdDeviation="${bl.toFixed(2)}"/></filter></defs><rect x="400" y="20" width="170" height="140" rx="8" style="fill:#f5f5f5;stroke:var(--line)"/>`+T(485,175,'sur l’écran',{s:12,c:'var(--mut)'});
  if(e<200&&OAp>0){const sz=Math.max(8,Math.min(110,26*Math.abs(g)));s+=`<text x="485" y="${90+sz*.35}" text-anchor="middle" filter="url(#blB)" transform="rotate(180 485 90)" style="font:bold ${sz}px Arial;fill:#e0a030;opacity:${Math.max(.15,1-e/40)}">F</text>`}else s+=T(485,95,'pas d’image',{s:13,c:'var(--mut)'});
  [S.p1,S.p2].forEach((q,i)=>{if(q!==null)s+=`<line x1="${BX(q)}" x2="${BX(q)}" y1="300" y2="350" style="stroke:var(--matiere);stroke-width:3"/>`+T(BX(q),370,'position '+(i+1),{s:12,b:1,c:'var(--matiere)'})});
  s+=T(200,60,e<.8?'image nette':'image floue',{s:16,b:1,c:e<.8?'var(--matiere)':'var(--mut)'});return s},
controls(){return[{label:'Écran (distance D)',items:[{t:'D − 10',a:'D-10'},{t:'D − 1',a:'D-1'},{t:'D + 1',a:'D1'},{t:'D + 10',a:'D10'}]},{label:'Lentille',items:[{t:'− 5 cm',a:'L-5'},{t:'− 1 cm',a:'L-1'},{t:'− 0,1 cm',a:'L-0.1'},{t:'+ 0,1 cm',a:'L0.1'},{t:'+ 1 cm',a:'L1'},{t:'+ 5 cm',a:'L5'}]},{label:'Mesures',items:[{t:'Noter position 1',a:'n1'},{t:'Noter position 2',a:'n2'},{inp:'f',ph:'f′ =',u:'cm'},{t:'Vérifier',a:'check'}]}]},
act(a,S,M,E){if(a[0]==='D'){S.D=Math.max(20,Math.min(150,S.D+ +a.slice(1)));S.p1=S.p2=null;if(S.xl>=S.D)S.xl=S.D-2;return true}
  if(a[0]==='L'){S.xl=Math.round(Math.max(1,Math.min(S.D-1,S.xl+ +a.slice(1)))*10)/10;return true}
  if(a==='n1'||a==='n2'){const e=Math.abs(DEF.err(S,M));if(e>=.8)return E.err('L’image n’est pas nette : ajuste la lentille avant de noter.','flou');if(a==='n2'&&S.p1!==null&&Math.abs(S.xl-S.p1)<1)return E.err('C’est la même position : cherche l’autre position nette.','meme');S[a==='n1'?'p1':'p2']=S.xl;return E.ok('Position notée : '+fr(S.xl,1)+' cm.')}
  if(a==='check'){if(S.D<=4*M.f)return E.err('Avec D ≤ 4f′, il n’y a pas deux positions nettes : éloigne l’écran.','D');if(S.p1===null||S.p2===null)return E.err('Note les deux positions nettes de la lentille.','pos');const d=Math.abs(S.p2-S.p1),fc=(S.D*S.D-d*d)/(4*S.D);const v=E.inp('f');
   S.ans=E.cmp(v,fc,Math.abs(v-fc)<=.03*fc)&&Math.abs(fc-M.f)<=.05*M.f;return S.ans?E.ok('f′ = '+fr(fc,1)+' cm. Valeur du fabricant : '+fr(M.f,1)+' cm.'):E.err('f′ = (D² − d²) / (4D), avec d = '+fr(d,1)+' cm et D = '+fr(S.D,0)+' cm.','calc')}},
hint(S,M){if(S.D<=4*M.f)return 'Éloigne l’écran : il faut D > 4f′.';return 'Déplace la lentille depuis l’objet vers l’écran : l’image devient nette deux fois.'},
bilan(S,M){return{items:[[S.D>4*M.f,'Distance objet-écran suffisante','D = '+fr(S.D,0)+' cm'],[S.p1!==null&&S.p2!==null,'Deux positions nettes notées',''],[!!S.ans,'f′ calculée',fr(M.f,1)+' cm']],html:'<p class="small">Recommencer pour plusieurs valeurs de D permet une évaluation de type A de l’incertitude.</p>'}},
demo:[['f',(S,M,B)=>{const D=Math.ceil(4.6*M.f/10)*10+10;while(S.D<D)B.act('D1');const d=Math.sqrt(D*D-4*D*M.f);S.xl=Math.round((D-d)/2*10)/10;B.act('n1');S.xl=Math.round((D+d)/2*10)/10;B.act('n2');const dd=Math.abs(S.p2-S.p1);B.input('f',fr((D*D-dd*dd)/(4*D),2));B.act('check')}]]};

window.CHAP={num:8,level:'stl1',fam:'spcl',drill:'stl1-spcl8',chip:'8',theme:'ondes',themeName:'Première STL · Sciences physiques et chimiques en laboratoire',title:'Lentilles minces et focométrie',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:[SLX[0],...STL.sl(A,'cours',0,1,2,3,4,5),SLX[1],SLX[2]]},
 STL.tab(A,'exercice'),
 STL.tab(A,'paillasse',{label:'Image nette 🖐'}),
 {id:'bessel',label:'Méthode de Bessel 🖐',type:'manip',def:DEF}]};

/* paillasses ajoutées dans les pages sources */
{const C=window.CHAP;{const t=STL.tab(A,'conjugaison');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='conjugaison'))C.tabs.splice(k+1,0,t)}}
}
