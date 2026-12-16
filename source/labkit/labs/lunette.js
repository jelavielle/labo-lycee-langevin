{
const {fr,sig,num,linfit}=Lab;
const F1=[20,30,50],F2=[5,10];
const S={f1:50,f2:10,e:60,al:2};
const rad=d=>d*Math.PI/180,deg=r=>r*180/Math.PI;
function trace(h){const a=Math.tan(rad(S.al));let y=h-a*12,th=a;const P=[[-12,y]];y=h;P.push([0,y]);th=th-y/S.f1;let y2=y+th*S.e;P.push([S.e,y2]);const th2=th-y2/S.f2;P.push([S.e+18,y2+th2*18]);return{P,th2}}
const rays=()=>[-1.6,0,1.6].map(trace);
const out=()=>{const r=rays();return{a:S.al*r[1].th2/Math.tan(rad(S.al)),par:Math.max(...r.map(x=>x.th2))-Math.min(...r.map(x=>x.th2))<2e-3}};
const C={id:'lunette',kicker:'Terminale spécialité · Ondes et signaux · Lunette astronomique',
title:'Labo : la lunette astronomique afocale',
lead:'Deux lentilles convergentes forment une lunette. Règle la distance entre l’objectif et l’oculaire pour obtenir une lunette afocale, puis mesure son grossissement.',
legend:'Objet à l’infini (étoile, Lune) : les rayons incidents sont parallèles et inclinés de α. Échelles horizontale et verticale différentes pour la lisibilité ; les angles sont exagérés.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Schéma optique de la lunette : objectif, oculaire, rayons lumineux et foyers',svg:`<line x1="10" y1="200" x2="530" y2="200" style="stroke:var(--mut);stroke-width:1;stroke-dasharray:6 4"/><g id="ray" style="fill:none;stroke:var(--ink);stroke-width:1.6"></g><g id="ln"></g><g id="fc"></g><text id="st" x="270" y="388" text-anchor="middle" class="sm"></text>`,
  init(s){this.s=s;this.k=''},update(){const key=S.f1+','+S.f2+','+S.e+','+S.al;if(key===this.k)return;this.k=key;const s=this.s;
    const tot=12+S.e+18,kx=500/tot,ky=40,X=x=>20+(x+12)*kx,Y=y=>200-y*ky;
    s.querySelector('#ray').innerHTML=rays().map(r=>`<path d="M${r.P.map(p=>X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('L')}"/>`).join('');
    const lens=(x,lab,f)=>`<line x1="${X(x)}" y1="${Y(2.6)}" x2="${X(x)}" y2="${Y(-2.6)}" style="stroke:var(--ink);stroke-width:3"/><path d="M${X(x)-6} ${Y(2.6)+8}L${X(x)} ${Y(2.6)}L${X(x)+6} ${Y(2.6)+8}M${X(x)-6} ${Y(-2.6)-8}L${X(x)} ${Y(-2.6)}L${X(x)+6} ${Y(-2.6)-8}" style="fill:none;stroke:var(--ink);stroke-width:2"/><text x="${X(x)}" y="${Y(2.6)-12}" text-anchor="middle" class="sm">${lab}</text><text x="${X(x)}" y="${Y(-2.6)+22}" text-anchor="middle" class="mu">f' = ${f} cm</text>`;
    s.querySelector('#ln').innerHTML=lens(0,'L₁ objectif',S.f1)+lens(S.e,'L₂ oculaire',S.f2);
    const mk=(x,t)=>`<line x1="${X(x)}" y1="195" x2="${X(x)}" y2="205" style="stroke:var(--ink);stroke-width:2"/><text x="${X(x)}" y="${t?186:222}" text-anchor="middle" class="mu">${['F₁′','F₂'][t?0:1]}</text>`;
    s.querySelector('#fc').innerHTML=mk(S.f1,1)+mk(S.e-S.f2,0);const o=out();s.querySelector('#st').textContent=o.par?'Lunette afocale : les rayons émergents sont parallèles':'Rayons émergents non parallèles : l’œil au repos voit flou'}},
meters:[{label:'Distance L₁L₂',fn:()=>S.e+' cm'},{label:'Angle incident α',fn:()=>fr(S.al,1)+'°'},{label:'Angle émergent α′',fn:()=>fr(Math.abs(out().a),1)+'°'},{label:'Rapport α′/α',fn:()=>fr(Math.abs(out().a)/S.al,2)}],
graph:{xl:'α (°)',yl:'α′ (°)',xs:'α',xu:'°',ys:'α′',yu:'°',xr:()=>[0,5],
  series:()=>{const p=C.api.notes().filter(n=>n[0]===S.f1+' / '+S.f2).map(n=>[num(n[2]),num(n[3])]).filter(q=>isFinite(q[0])&&isFinite(q[1]));const s=[{pts:p.length?p:[[0,NaN]],mode:'dots'}];if(C.api.tool('tFit')&&p.length>=2){const f=linfit(p,true);s.push({pts:[[0,0],[5,5*f.a]],light:true,cursor:false})}return s},
  tools:[{id:'tFit',label:'Modéliser α′ = G × α'}],info:()=>{const p=C.api.notes().filter(n=>n[0]===S.f1+' / '+S.f2).map(n=>[num(n[2]),num(n[3])]).filter(q=>isFinite(q[0])&&isFinite(q[1]));return C.api.tool('tFit')&&p.length>=2?'G = '+fr(linfit(p,true).a,2)+' (pour cette paire de lentilles)':'Graphique tracé pour la paire de lentilles choisie.'}},
note:{cols:['f′₁ / f′₂ (cm)','L₁L₂ (cm)','α (°)','α′ (°)'],label:'Noter α et α′',row:()=>out().par?[S.f1+' / '+S.f2,String(S.e),fr(S.al,1),fr(Math.abs(out().a),2)]:'Règle d’abord la lunette en mode afocal.'},
controls:[
 {legend:'Lentilles',items:[{type:'radio',id:'f1',value:'50',opts:F1.map(f=>[String(f),'Objectif f′₁ = '+f+' cm']),on:v=>{S.f1=+v}},{type:'radio',id:'f2',value:'10',opts:F2.map(f=>[String(f),'Oculaire f′₂ = '+f+' cm']),on:v=>{S.f2=+v}}]},
 {legend:'Réglage',items:[{type:'slider',id:'sE',label:'Distance objectif-oculaire',min:20,max:65,step:1,value:60,fmt:v=>v+' cm',on:v=>{S.e=v}},{type:'slider',id:'sA',label:'Angle d’incidence α',min:.5,max:4,step:.5,value:2,fmt:v=>fr(v,1)+'°',on:v=>{S.al=v}}]},
 {legend:'Rappels',items:[{type:'html',html:'<p class="info">Lunette afocale : le foyer image F₁′ de l’objectif est confondu avec le foyer objet F₂ de l’oculaire.</p><p class="info">Grossissement : G = α′ / α = f′₁ / f′₂</p>'}]}],
idea:`<div class="card"><h3>L’objectif</h3><p>Il donne d’un objet à l’infini une image intermédiaire A₁B₁ dans son plan focal image (en F₁′).</p><p class="small">C’est une lentille de grande distance focale.</p></div>
<div class="card"><h3>L’oculaire</h3><p>Il joue le rôle de loupe : si A₁B₁ est dans son plan focal objet (F₂), l’image finale est à l’infini.</p><p>L’œil observe alors sans accommoder : la lunette est <b>afocale</b>.</p></div>
<div class="card"><h3>Le grossissement</h3><p class="f">G = α′ / α = f′₁ / f′₂</p><p class="small">Pour grossir davantage, on prend un objectif de plus grande focale ou un oculaire de plus petite focale.</p></div>`,
obs:['Si la distance L₁L₂ n’est pas égale à f′₁ + f′₂, les rayons émergents divergent ou convergent.','Les rayons émergents sont plus inclinés que les rayons incidents : l’objet paraît plus grand.','L’image finale est renversée (rayons qui se croisent).','Remplacer l’oculaire de 10 cm par celui de 5 cm double le grossissement.'],
defis:[
 {q:'Avec f′₁ = 50 cm et f′₂ = 10 cm, quelle distance L₁L₂ rend la lunette afocale ?',u:'cm',a:60,tol:.001,h:'F₁′ doit coïncider avec F₂ : L₁L₂ = f′₁ + f′₂.'},
 {q:'Note α′ pour plusieurs angles α et détermine le grossissement de cette lunette.',u:'',a:5,tol:.03,h:'Trace α′ en fonction de α et modélise par une droite passant par l’origine.'},
 {q:'La Lune a un diamètre apparent de 0,52°. Sous quel angle la voit-on dans cette lunette ?',u:'°',a:2.6,tol:.03,h:'α′ = G × α.'},
 {q:'Pour obtenir le plus grand grossissement possible avec ces lentilles, on choisit…',ch:['f′₁ = 20 cm et f′₂ = 10 cm','f′₁ = 50 cm et f′₂ = 5 cm','f′₁ = 30 cm et f′₂ = 5 cm'],a:1,h:'G = f′₁ / f′₂.'},
 {q:'Dans une lunette afocale, l’image intermédiaire A₁B₁ se forme…',ch:['au foyer image de l’objectif, confondu avec le foyer objet de l’oculaire','sur l’oculaire','à l’infini'],a:0,h:'Regarde où se croisent les rayons entre les deux lentilles.'}],
cr:{obj:'Ex. : réaliser une lunette afocale et mesurer son grossissement.',prot:'Choix des lentilles, réglage de la distance, mesure des angles.',exp:'Distance afocale, tableau (α, α′), valeur de G mesurée et calculée.',conc:'Comparer G mesuré et f′1/f′2 ; comment augmenter G.'}};
window.LABCFG=C;
}
