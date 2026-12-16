{
const {fr,sig,num,linfit}=Lab;
const h=6.626e-34,c=2.998e8,e=1.602e-19;
const MET={cs:['Césium',2.14],k:['Potassium',2.29],na:['Sodium',2.36],zn:['Zinc',4.30]};
const S={m:'na',lam:400,P:50,el:[],ph:[]};
const Eph=()=>h*c/(S.lam*1e-9)/e,W=()=>MET[S.m][1],Ec=()=>Math.max(0,Eph()-W()),emit=()=>Eph()>W();
const C={id:'photoelectrique',kicker:'Terminale spécialité · Ondes et signaux · La lumière : un flux de photons',
title:'Labo : l’effet photoélectrique',
lead:'Éclaire une plaque métallique : des électrons sont arrachés… ou pas ! Ce n’est pas l’intensité de la lumière qui décide, mais sa fréquence. Retrouve la constante de Planck.',
legend:'Chaque photon transporte l’énergie E = hν. Un électron n’est arraché que si E dépasse le travail d’extraction W du métal. Vitesse des électrons dessinée proportionnelle à √E<sub>c</sub>.'.replace(/<[^>]+>/g,''),
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Lampe émettant des photons vers une plaque métallique qui libère des électrons',svg:`<rect x="20" y="60" width="90" height="60" rx="8" class="w" style="fill:var(--soft)"/><text x="65" y="95" text-anchor="middle" class="mu">lampe</text>
<rect x="330" y="60" width="18" height="280" style="fill:var(--mut);opacity:.6;stroke:var(--ink)"/><text id="mn" x="339" y="360" text-anchor="middle" class="sm"></text>
<g id="phs" style="fill:none;stroke:var(--ink);stroke-width:1.6"></g><g id="els"></g>
${Chem.meter(370,40,155,92,'dE','E du photon')}<text id="dS" x="447" y="170" text-anchor="middle" class="sm"></text>`,
  init(s){this.s=s;this.t=0},update(dt){const s=this.s;this.t+=dt;const rate=S.P/10;
    if(Math.random()<dt*rate*3)S.ph.push({x:110,y:80+Math.random()*240*0+ (Math.random()*260),k:0});
    S.ph.forEach(p=>p.x+=dt*260);const hit=S.ph.filter(p=>p.x>=330);S.ph=S.ph.filter(p=>p.x<330);
    hit.forEach(p=>{if(emit())S.el.push({x:348,y:Math.min(330,Math.max(70,p.y)),v:40+Math.sqrt(Ec())*120*(.6+.4*Math.random()),a:(Math.random()-.5)*.8})});
    S.el.forEach(q=>{q.x+=Math.cos(q.a)*q.v*dt;q.y+=Math.sin(q.a)*q.v*dt});S.el=S.el.filter(q=>q.x<540&&q.y>0&&q.y<400);
    const wl=Math.min(1,Math.max(0,(S.lam-200)/500));const amp=6,per=8+wl*22;
    s.querySelector('#phs').innerHTML=S.ph.map(p=>{let d=`M${p.x-30} ${p.y}`;for(let i=0;i<=30;i+=2)d+=`L${p.x-30+i} ${(p.y+amp*Math.sin(i/per*2*Math.PI)).toFixed(1)}`;return`<path d="${d}"/>`}).join('');
    s.querySelector('#els').innerHTML=S.el.map(q=>`<circle cx="${q.x.toFixed(1)}" cy="${q.y.toFixed(1)}" r="4" class="dot"/>`).join('');
    s.querySelector('#mn').textContent=MET[S.m][0];s.querySelector('#dE').textContent=fr(Eph(),2)+' eV';s.querySelector('#dS').textContent=emit()?'électrons émis':'aucun électron émis'}},
meters:[{label:'Longueur d’onde λ',fn:()=>S.lam+' nm'},{label:'Fréquence ν',fn:()=>fr(c/(S.lam*1e-9)/1e14,2)+'×10¹⁴ Hz'},{label:'Énergie d’un photon',fn:()=>fr(Eph(),2)+' eV'},{label:'Énergie cinétique max E<sub>c</sub>',fn:()=>emit()?fr(Ec(),2)+' eV':'0 (pas d’émission)'}],
graph:{xl:'ν (×10¹⁴ Hz)',yl:'E_c max (eV)',xs:'ν',xu:'×10¹⁴ Hz',ys:'E_c',yu:'eV',xr:()=>[4,15],yr:()=>[0,4],
  series:()=>{const p=C.api.notes().filter(n=>n[0]===MET[S.m][0]).map(n=>[num(n[2]),num(n[3])]).filter(q=>isFinite(q[0])&&isFinite(q[1])&&q[1]>0);const s=[{pts:p.length?p:[[4,NaN]],mode:'dots'}];
    if(C.api.tool('tFit')&&p.length>=2){const f=linfit(p);s.push({pts:[[4,f.a*4+f.b],[15,f.a*15+f.b]],light:true,cursor:false})}return s},
  tools:[{id:'tFit',label:'Modéliser par une droite'}],info:()=>{const p=C.api.notes().filter(n=>n[0]===MET[S.m][0]).map(n=>[num(n[2]),num(n[3])]).filter(q=>isFinite(q[0])&&isFinite(q[1])&&q[1]>0);if(!C.api.tool('tFit')||p.length<2)return'Graphique tracé pour le métal choisi (points avec émission).';const f=linfit(p);return'pente = '+sig(f.a,3)+' eV par 10¹⁴ Hz ; ordonnée à l’origine = '+fr(f.b,2)+' eV'}},
note:{cols:['Métal','λ (nm)','ν (×10¹⁴ Hz)','E<sub>c</sub> max (eV)'],label:'Noter la mesure',row:()=>[MET[S.m][0],String(S.lam),fr(c/(S.lam*1e-9)/1e14,3),fr(Ec()+(emit()?Chem.noise(.005):0),3)]},
controls:[
 {legend:'Lumière',items:[{type:'slider',id:'sL',label:'Longueur d’onde λ',min:200,max:700,step:5,value:400,fmt:v=>v+' nm'+(v<380?' (UV)':''),on:v=>{S.lam=v}},{type:'slider',id:'sP',label:'Intensité lumineuse',min:5,max:100,step:5,value:50,fmt:v=>v+' %',on:v=>{S.P=v}}]},
 {legend:'Métal',items:[{type:'radio',id:'m',value:'na',opts:Object.entries(MET).map(([k,v])=>[k,v[0]+' · W = '+fr(v[1],2)+' eV']),on:v=>{S.m=v;S.el=[]}}]},
 {legend:'Données',items:[{type:'html',html:'<p class="info">E = h ν = h c / λ<br>h = 6,63×10⁻³⁴ J·s · c = 3,00×10⁸ m/s<br>1 eV = 1,602×10⁻¹⁹ J</p><p class="info">Bilan : h ν = W + E<sub>c,max</sub></p>'}]}],
idea:`<div class="card"><h3>Le photon</h3><p>La lumière est aussi un flux de particules, les photons, d’énergie :</p><p class="f">E = h ν = h c / λ</p><p class="small">Plus λ est petite, plus le photon est énergétique.</p></div>
<div class="card"><h3>L’effet photoélectrique</h3><p>Un photon cède toute son énergie à un électron du métal. Il ne l’arrache que si h ν &gt; W.</p><p class="f">E<sub>c,max</sub> = h ν − W</p></div>
<div class="card"><h3>Ce que l’onde n’explique pas</h3><p>Sous la fréquence seuil, aucune intensité, même énorme, n’arrache d’électron. Einstein l’explique en 1905 avec les photons (prix Nobel 1921).</p></div>`,
obs:['Avec le zinc, il faut de l’ultraviolet pour arracher des électrons.','Augmenter l’intensité augmente le nombre d’électrons, pas leur vitesse.','Diminuer λ augmente la vitesse des électrons.','Pour un métal donné, E<sub>c,max</sub> en fonction de ν est une droite de pente h.'],
defis:[
 {q:'Quelle est l’énergie d’un photon de longueur d’onde 500 nm ?',u:'eV',a:2.48,tol:.02,h:'E = h c / λ, puis convertis en eV.'},
 {q:'Quelle est la longueur d’onde seuil du sodium ?',u:'nm',a:525,tol:.02,h:'Cherche la plus grande λ pour laquelle des électrons sont émis, ou λ<sub>s</sub> = h c / W.'},
 {q:'Avec le sodium éclairé à 400 nm, quelle est l’énergie cinétique maximale des électrons ?',u:'eV',a:.74,tol:.04,h:'E<sub>c</sub> = h c / λ − W.'},
 {q:'Note E<sub>c,max</sub> pour plusieurs fréquences et détermine la constante de Planck (en ×10⁻³⁴ J·s).',u:'×10⁻³⁴ J·s',a:6.63,tol:.03,h:'La pente est en eV par 10¹⁴ Hz : multiplie par 1,602×10⁻¹⁹ puis divise par 10¹⁴.'},
 {q:'Avec le zinc éclairé à 400 nm, si on augmente fortement l’intensité…',ch:['des électrons finissent par être émis','aucun électron n’est émis : chaque photon reste trop peu énergétique','les électrons sont plus rapides'],a:1,h:'Compare l’énergie d’un photon à 400 nm au travail d’extraction du zinc.'}],
cr:{obj:'Ex. : mettre en évidence l’effet photoélectrique et mesurer h.',prot:'Métal choisi, longueurs d’onde testées, grandeur mesurée.',exp:'Seuil d’émission, droite Ec = f(ν), pente et ordonnée à l’origine.',conc:'Valeur de h, de W ; ce que révèle l’expérience sur la nature de la lumière.'}};
window.LABCFG=C;
}
