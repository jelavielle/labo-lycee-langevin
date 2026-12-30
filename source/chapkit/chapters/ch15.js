{
const {t:T,arrow,bubble,ease,seg,lerp}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const lens=(x,lab,f)=>`<line x1="${x}" y1="90" x2="${x}" y2="330" style="stroke:var(--acc);stroke-width:4"/><path d="M${x-8} 100L${x} 90L${x+8} 100M${x-8} 320L${x} 330L${x+8} 320" style="fill:none;stroke:var(--acc);stroke-width:3"/>`+T(x,78,lab,{b:1,s:14})+(f?T(x,352,f,{s:12,c:'var(--mut)'}):'');
const axis='<line x1="10" y1="210" x2="590" y2="210" style="stroke:var(--mut);stroke-dasharray:6 4"/>';
function single(p){let s=axis+lens(200,'lentille convergente','f′');const F=360;s+=`<line x1="${F}" y1="203" x2="${F}" y2="217" style="stroke:var(--ink);stroke-width:2"/>`+T(F,240,'F′',{b:1});const k=ease(p);
  [-80,-40,0,40,80].forEach(h=>{const y0=210-h;s+=`<line x1="20" y1="${y0}" x2="${lerp(20,200,Math.min(1,k*2))}" y2="${y0}" style="stroke:var(--energie);stroke-width:2"/>`;if(k>.5){const x=lerp(200,560,(k-.5)*2);s+=`<line x1="200" y1="${y0}" x2="${x}" y2="${y0+(210-y0)*(x-200)/(F-200)}" style="stroke:var(--energie);stroke-width:2"/>`}});return s+bubble(330,330,250,'les rayons parallèles convergent en F′')}
function lunette(p,al=4){const f1=220,f2=80,x1=120,x2=x1+f1+f2;let s=axis+lens(x1,'objectif L₁','f′₁ = 50 cm')+lens(x2,'oculaire L₂','f′₂ = 10 cm');const ta=Math.tan(al*Math.PI/180),yI=f1*ta,so=-yI/f2;
  s+=`<line x1="${x1+f1}" y1="203" x2="${x1+f1}" y2="217" style="stroke:var(--ink);stroke-width:2"/>`+T(x1+f1,245,'F′₁ = F₂',{b:1,s:13});const Y=y=>210-y;const k=ease(p);
  [-60,0,60].forEach(h=>{const y2=h+(yI-h)*(f1+f2)/f1;const pts=[[10,h+ta*(10-x1)],[x1,h],[x1+f1,yI],[x2,y2],[590,y2+so*(590-x2)]];const L=k*4;let d=`M${pts[0][0]} ${Y(pts[0][1])}`;
    for(let i=1;i<pts.length;i++){if(L<i-1)break;const t=Math.min(1,L-(i-1));d+=`L${lerp(pts[i-1][0],pts[i][0],t)} ${Y(lerp(pts[i-1][1],pts[i][1],t))}`}s+=`<path d="${d}" style="fill:none;stroke:var(--energie);stroke-width:2"/>`});
  if(p>.9)s+=bubble(170,20,260,'α′ = G × α avec G = f′₁ / f′₂ = 5');return s}
const SL_C=[
 {title:'Lentille convergente et foyer image',dur:5,html:`<p>Des rayons parallèles à l’axe optique convergent, après la lentille, au <b>foyer image F′</b>. OF′ = f′ est la distance focale.</p>`,frame:single},
 {title:'Image d’un objet à l’infini',dur:5,html:`<p>Un objet très éloigné (étoile, Lune) envoie des rayons parallèles. Son image se forme dans le <b>plan focal image</b> de la lentille.</p>`,frame:p=>lunette(Math.min(p,.5)*1.2)},
 {title:'La lunette afocale',dur:8,html:`<p>L’objectif donne une image intermédiaire dans son plan focal. Si celle-ci est dans le plan focal objet de l’oculaire (F′₁ = F₂), l’image finale est à l’infini : l’œil n’accommode pas.</p>`,frame:p=>lunette(p)},
 {title:'Le grossissement',dur:5,html:`<p class="f">G = α′ / α = f′₁ / f′₂</p><p>Pour grossir plus : objectif de grande focale, oculaire de courte focale.</p>`,frame:p=>lunette(1)+bubble(150,370,300,'G = 50 / 10 = 5')}];
function build(t,o){const F1=o?o.f1:50,F2=o?o.f2:10;const ph=Math.min(2,Math.floor(t)),f=Math.min(1,t-ph);let s=axis;const x1=120,e=ph===0?120:ph===1?lerp(120,300,ease(f)):300;s+=lens(x1,'objectif','')+(ph>=0?lens(x1+e,'oculaire',''):'');s+=`<line x1="${x1+220}" y1="200" x2="${x1+220}" y2="220" style="stroke:var(--ink);stroke-width:2"/>`+T(x1+220,245,'F′₁',{b:1,s:13})+`<line x1="${x1+e-80}" y1="200" x2="${x1+e-80}" y2="220" style="stroke:var(--mouvement);stroke-width:2"/>`+T(x1+e-80,190,'F₂',{b:1,s:13,c:'var(--mouvement)'});
  if(ph===0)s+=bubble(150,350,300,'placer les lentilles sur le banc optique');if(ph===1)s+=bubble(150,350,300,'déplacer l’oculaire jusqu’à F₂ = F′₁');if(ph===2)s+=bubble(150,350,300,'L₁L₂ = f′₁ + f′₂ = '+FR(F1+F2,F1+F2<100?0:0)+' cm : afocale');return s}
const SL_B=[{title:'Le banc optique',dur:4,html:`<p>On place l’objectif et l’oculaire sur un banc optique, face à un objet éloigné.</p>`,frame:p=>build(p)},{title:'Régler la distance',dur:6,html:`<p>On déplace l’oculaire jusqu’à voir une image nette sans accommoder : F₂ coïncide avec F′₁.</p>`,frame:p=>build(1+p)},{title:'Vérifier',dur:4,html:`<p>On mesure L₁L₂ = f′₁ + f′₂.</p>`,frame:p=>build(2+p)}];
const EXO={kick:'Exercice guidé',vars:()=>({f1:PICK([40,50,60,80,100,120]),f2:PICK([5,8,10,12.5,20]),al:PICK([.52,.5,.4,1.2]),f3:PICK([4,5,6,2.5])}),stages:[
 {title:'Construire la lunette',kind:'num',html:v=>`<p>Objectif : f′₁ = ${v.f1} cm ; oculaire : f′₂ = ${FR(v.f2,v.f2%1?1:0)} cm.</p>`,q:'À quelle distance placer les deux lentilles pour une lunette afocale ?',u:'cm',a:v=>v.f1+v.f2,tol:.001,hints:['F′₁ et F₂ doivent coïncider.'],frame:(p,c,v)=>build(p?2.9:0.4,v)},
 {title:'Le grossissement',kind:'num',html:v=>`<p>f′₁ = ${v.f1} cm ; f′₂ = ${FR(v.f2,v.f2%1?1:0)} cm.</p>`,q:'Calcule G.',a:v=>v.f1/v.f2,hints:['G = f′₁ / f′₂.'],tol:.001,frame:p=>lunette(p)},
 {title:'Un astre',kind:'num',html:v=>`<p>Lunette : f′₁ = ${v.f1} cm ; f′₂ = ${v.f2} cm. Diamètre apparent d’un astre à l’œil nu : α = ${FR(v.al,2)}°.</p>`,q:'Sous quel angle le voit-on dans la lunette ?',u:'°',a:v=>v.al*v.f1/v.f2,tol:.02,hints:['α′ = G × α.'],frame:p=>lunette(p)},
 {title:'Grossir davantage',kind:'choice',html:v=>`<p>On dispose d’un oculaire de ${FR(v.f3,v.f3%1?1:0)} cm.</p>`,q:v=>`Avec l’objectif de ${v.f1} cm, le grossissement devient…`,opts:v=>[FR(v.f3/v.f1,2),FR(v.f1/v.f3,1),FR(v.f1+v.f3,1)],a:1,frame:p=>lunette(p)},
 {title:'L’image finale',kind:'choice',html:`<p>Observe le sens des rayons émergents.</p>`,q:'L’image vue dans la lunette est…',opts:['droite','renversée'],a:1,frame:p=>lunette(p)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Construire la marche des rayons dans une lunette.</li><li>Régler une lunette afocale.</li><li>Calculer et utiliser le grossissement.</li></ul></div>`,frame:p=>lunette(p)}]};
window.CHAP={num:15,theme:'ondes',themeName:'Ondes et signaux',title:'Lunette astronomique',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'banc',label:'Régler une lunette',type:'slides',kick:'Animation',slides:SL_B},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Règle toi-même la lunette et mesure son grossissement.',items:[{t:'Lunette afocale',d:'Choix des lentilles, réglage, grossissement.',href:'../labs/lunette.html'}]}]};
}
