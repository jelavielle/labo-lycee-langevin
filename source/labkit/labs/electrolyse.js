{
const {fr,sig}=Lab;
const F=Chem.F,M=63.5,m0=12.000;
const S={I:.5,on:false,t:0,Q:0,speed:60,pts:[[0,0]],cu:.5,b:[]};
const dm=()=>S.Q*M/(2*F);
let acc=0;
function reset(){S.on=false;S.t=0;S.Q=0;S.pts=[[0,0]];S.cu=.5;C.api&&C.api.clearCur()}
const C={id:'electrolyse',kicker:'Terminale spécialité · Évolution forcée · Électrolyse',
title:'Labo : électrolyse d’une solution de sulfate de cuivre',
lead:'Un générateur force une transformation qui ne se ferait pas spontanément : du cuivre se dépose sur une électrode. Relie la masse déposée à la charge électrique qui a circulé.',
legend:'200 mL de sulfate de cuivre (Cu²⁺ + SO₄²⁻) à 0,50 mol/L. Cathode en cuivre pesée avant et pendant l’électrolyse, anode en graphite. M(Cu) = 63,5 g/mol ; F = 96 500 C/mol. Couleur bleue des ions Cu²⁺ conservée.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Électrolyseur relié à un générateur : dépôt de cuivre sur la cathode et bulles de dioxygène à l’anode',svg:`
<path d="M110 200v160q0 10 10 10h300q10 0 10-10v-160" class="w"/><path id="liq" d="M113 225h314v135q0 7-7 7h-300q-7 0-7-7z" style="fill:rgba(40,110,220,.45)"/>
<rect id="cat" x="170" y="150" width="16" height="190" rx="2" style="fill:#7a7a7a;stroke:var(--ink);stroke-width:1.5"/><rect id="dep" x="168" y="225" width="20" height="115" rx="3" style="fill:#b06a3a;opacity:0"/>
<rect x="355" y="150" width="14" height="190" rx="2" style="fill:#2b2b2b;stroke:var(--ink);stroke-width:1.5"/><g id="bub" style="fill:none;stroke:var(--ink);stroke-width:1.2"></g>
<path d="M178 150V70h52M310 70h52v80" class="w" style="stroke-width:2"/>
<rect x="230" y="40" width="80" height="60" rx="6" class="w" style="fill:var(--soft)"/><text x="244" y="66" class="sm">−</text><text x="290" y="66" class="sm">+</text><text x="270" y="92" text-anchor="middle" class="mu">générateur</text>
<text x="178" y="140" text-anchor="middle" class="sm">cathode</text><text x="362" y="140" text-anchor="middle" class="sm">anode</text>
<text x="270" y="392" text-anchor="middle" class="mu" id="dSt"></text>`,
  init(s){this.s=s;this.bub=s.querySelector('#bub');this.B=[]},
  update(dt){const s=this.s;if(S.on){const h=dt*S.speed;S.t+=h;S.Q+=S.I*h;S.cu=Math.max(0,.5-S.Q/(2*F)/.2);acc+=h;if(acc>=Math.max(30,S.speed/2)){acc=0;S.pts.push([S.t/60,dm()+Chem.noise(.0008)])}
      if(Math.random()<dt*S.I*30)this.B.push({x:350+Math.random()*25,y:335,r:2+Math.random()*2})}
    this.B.forEach(b=>b.y-=dt*80);this.B=this.B.filter(b=>b.y>228);this.bub.innerHTML=this.B.map(b=>`<circle cx="${b.x.toFixed(1)}" cy="${b.y.toFixed(1)}" r="${b.r.toFixed(1)}"/>`).join('');
    const d=Math.min(1,dm()/1.5);s.querySelector('#dep').style.opacity=Math.min(.9,dm()*3);s.querySelector('#dep').setAttribute('x',168-d*4);s.querySelector('#dep').setAttribute('width',20+d*8);
    s.querySelector('#liq').setAttribute('style','fill:rgba(40,110,220,'+(.08+S.cu*.75)+')');s.querySelector('#dSt').textContent=S.on?'Électrolyse en cours : I = '+fr(S.I,2)+' A':'Générateur éteint'}},
meters:[{label:'Intensité I',fn:()=>S.on?fr(S.I,2)+' A':'0,00 A'},{label:'Durée Δt',fn:()=>fr(S.t/60,1)+' min'},{label:'Charge Q = I·Δt',fn:()=>sig(S.Q,3)+' C'},{label:'Masse de la cathode',fn:()=>fr(m0+dm(),3)+' g'}],
graph:{xl:'Δt (min)',yl:'Δm (g)',xs:'Δt',xu:'min',ys:'Δm',yu:'g',xr:()=>[0,Math.max(30,Math.ceil(S.t/60/10)*10)],series:()=>{const s=[{pts:S.pts,mode:'both',w:1.2}];if(C.api.tool('tFit')&&S.pts.length>2){const f=C.api.fit(S.pts,true),x=S.t/60;s.push({pts:[[0,0],[x,f.a*x]],light:true,cursor:false})}return s},
  tools:[{id:'tFit',label:'Modéliser Δm = a × Δt'}],info:()=>{if(!C.api.tool('tFit')||S.pts.length<3)return'';const f=C.api.fit(S.pts,true);return'Δm = '+sig(f.a,3)+' × Δt   (g/min)'}},
note:{cols:['I (A)','Δt (min)','Q (C)','Δm (g)'],label:'Noter la pesée',row:()=>[fr(S.I,2),fr(S.t/60,1),sig(S.Q,3),fr(dm(),3)]},
controls:[
 {legend:'Générateur',items:[{type:'slider',id:'sI',label:'Intensité imposée',min:.1,max:1,step:.05,value:.5,fmt:v=>fr(v,2)+' A',on:v=>{S.I=v}},{id:'bOn',label:'Allumer / éteindre',on:()=>{S.on=!S.on},pressed:()=>S.on},{id:'bRe',label:'Nouvelle cathode, nouvelle solution',ghost:true,on:reset}]},
 {legend:'Temps',items:[{type:'slider',id:'sSp',label:'Accélération',min:0,max:2,step:1,value:1,fmt:v=>['1 s = 1 s','1 s = 1 min','1 s = 5 min'][v],on:v=>{S.speed=[1,60,300][v]}}]},
 {legend:'Données',items:[{type:'html',html:'<p class="info">Cathode : Cu²⁺ + 2 e⁻ → Cu<br>Anode : 2 H₂O → O₂ + 4 H⁺ + 4 e⁻</p><p class="info">M(Cu) = 63,5 g/mol · F = 96 500 C/mol<br>Q = I × Δt = n(e⁻) × F</p>'}]}],
idea:`<div class="card"><h3>Une évolution forcée</h3><p>La réaction 2 Cu²⁺ + 2 H₂O → 2 Cu + O₂ + 4 H⁺ ne se fait pas spontanément. Le générateur l’impose en fournissant de l’énergie électrique.</p><p class="small">Le système évolue dans le sens inverse du sens spontané.</p></div>
<div class="card"><h3>Les électrodes</h3><p>Cathode : réduction, reliée au pôle − du générateur.</p><p>Anode : oxydation, reliée au pôle +.</p><p class="small">Moyen mnémotechnique : « réduction à la cathode », deux consonnes.</p></div>
<div class="card"><h3>Le bilan de charge</h3><p class="f">Q = I × Δt = n(e⁻) × F</p><p class="f">n(Cu) = n(e⁻) / 2</p><p class="f">Δm = I Δt M / (2F)</p></div>`,
obs:['La masse déposée augmente proportionnellement à la durée.','Doubler l’intensité double la vitesse de dépôt.','Des bulles de dioxygène se forment à l’anode.','La solution pâlit très lentement : les ions Cu²⁺ sont consommés.'],
defis:[
 {q:'Quelle électrode est reliée au pôle − du générateur ?',ch:['L’anode, où a lieu l’oxydation','La cathode, où a lieu la réduction'],a:1,h:'Les électrons arrivent par le pôle − et sont captés par les ions Cu²⁺.'},
 {q:'Avec I = 0,50 A pendant 20 min, quelle charge a traversé le circuit ?',u:'C',a:600,tol:.02,h:'Q = I × Δt avec Δt en secondes.'},
 {q:'Quelle masse de cuivre s’est déposée au bout de ces 20 min ?',u:'g',a:.197,tol:.04,h:'n(e⁻) = Q / F, n(Cu) = n(e⁻) / 2, m = n × M. Vérifie sur la balance.'},
 {q:'Quelle durée faut-il pour déposer 1,00 g de cuivre avec I = 1,00 A ?',u:'min',a:50.7,tol:.03,h:'Δt = 2 F m / (M × I), puis convertis en minutes.'},
 {q:'Pourquoi parle-t-on d’évolution forcée ?',ch:['Parce que la réaction est rapide','Parce que le générateur impose le sens inverse du sens d’évolution spontanée','Parce qu’on chauffe la solution'],a:1,h:'Sans générateur, le cuivre ne se dépose pas spontanément.'}],
cr:{obj:'Ex. : relier la masse de métal déposée à la quantité d’électricité.',prot:'Montage, polarité, intensité choisie, pesées.',exp:'Tableau Δm(Δt), droite modélisée, comparaison à la masse calculée avec Q et F.',conc:'Validité de la relation Δm = I Δt M / 2F ; applications (cuivrage, raffinage, recharge d’accumulateurs).'}};
window.LABCFG=C;
}
