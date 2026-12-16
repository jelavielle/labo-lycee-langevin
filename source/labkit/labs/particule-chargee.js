{
const {fr,sig,sci}=Lab;
const e=1.602e-19,PART={el:{n:'Électron',q:-e,m:9.109e-31},pr:{n:'Proton',q:e,m:1.673e-27}};
const S={mode:'dev',p:'el',U:200,v0:2e7,run:false,t:0,tr:[]};
const d=.04,L=.08;
const E=()=>S.U/d,acc=()=>Math.abs(PART[S.p].q)*E()/PART[S.p].m;
const yExit=()=>S.mode==='dev'?Math.sign(-PART[S.p].q)*0+acc()*L*L/(2*S.v0*S.v0):0;
const vAcc=()=>Math.sqrt(2*Math.abs(PART[S.p].q)*S.U/PART[S.p].m);
function reset(){S.run=false;S.t=0;S.tr=[];C.api&&C.api.clearCur()}
/* scène : 1 cm = 40 px pour x ; ordonnée amplifiée ×1 */
const X=x=>110+x*4000,Y=y=>200-y*4000;
const C={id:'particule-chargee',kicker:'Terminale spécialité · Forces et champ uniforme · Champ électrique',
title:'Labo : particule chargée dans un champ électrique uniforme',
lead:'Entre deux plaques chargées règne un champ électrique uniforme. Accélère une particule, puis dévie-la : c’est le principe des anciens téléviseurs et des accélérateurs de particules.',
legend:'Plaques parallèles de longueur L = 8,0 cm séparées de d = 4,0 cm, sous une tension U. Le poids de la particule est négligeable devant la force électrique. Électron : e = 1,60×10⁻¹⁹ C, m = 9,11×10⁻³¹ kg ; proton : m = 1,67×10⁻²⁷ kg.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Deux plaques parallèles chargées et trajectoire d’une particule',svg:`<g id="pl"></g><g id="fl"></g><path id="trj" style="fill:none;stroke:var(--ink);stroke-width:2.2"/><circle id="pt" r="6" class="w" style="fill:var(--bg)"/><g id="fv"></g><text id="lb" x="520" y="390" text-anchor="end" class="mu"></text>`,
  init(s){this.s=s},update(dt){const s=this.s,P=PART[S.p],a=acc(),sg=Math.sign(P.q);
    let pl='',fl='';if(S.mode==='dev'){pl=`<rect x="${X(0)}" y="${Y(d/2)-8}" width="${L*4000}" height="8" style="fill:var(--ink)"/><rect x="${X(0)}" y="${Y(-d/2)}" width="${L*4000}" height="8" style="fill:var(--ink)"/><text x="${X(L)+10}" y="${Y(d/2)}" class="lb">+</text><text x="${X(L)+10}" y="${Y(-d/2)+14}" class="lb">−</text>`;
      for(let i=1;i<6;i++)fl+=Mech.arrow(X(L*i/6),Y(d/2)+2,X(L*i/6),Y(-d/2)-2,1.2,true);fl+=`<text x="${X(L*.5)+6}" y="${Y(0)+40}" class="sm">E⃗</text>`}
    else{pl=`<rect x="${X(0)-8}" y="${Y(.03)}" width="8" height="240" style="fill:var(--ink)"/><rect x="${X(.08)}" y="${Y(.03)}" width="8" height="240" style="fill:var(--ink)"/><rect x="${X(.08)}" y="${Y(.003)}" width="8" height="24" style="fill:var(--bg)"/><text x="${X(0)-28}" y="${Y(.035)}" class="lb">${sg<0?'−':'+'}</text><text x="${X(.08)+12}" y="${Y(.035)}" class="lb">${sg<0?'+':'−'}</text>`;
      for(let i=1;i<5;i++)fl+=Mech.arrow(sg<0?X(.08)-4:X(0)+4,Y(.03-i*.012),sg<0?X(0)+4:X(.08)-4,Y(.03-i*.012),1.2,true)}
    s.querySelector('#pl').innerHTML=Mech.rep(X(0),Y(0),{lx:400,ly:150})+pl;s.querySelector('#fl').innerHTML=fl;
    if(S.run){S.t+=dt;const T=S.t*1.2;/* paramètre de 0 à 1 */const u=Math.min(1,T);
      if(S.mode==='dev'){const xmax=.095,tt=u*xmax/S.v0;const x=S.v0*tt,tin=L/S.v0;let y;const dir=-Math.sign(P.q);/* + en haut : électron monte */ if(tt<=tin)y=dir*a*tt*tt/2;else{const yL=dir*a*tin*tin/2,vy=dir*a*tin;y=yL+vy*(tt-tin)}
        if(Math.abs(y)>=d/2&&x<=L){y=Math.sign(y)*d/2;S.run=false;C.api.readout('La particule heurte une plaque : diminue U ou augmente v₀.')}S.tr.push([x,y]);if(u>=1)S.run=false}
      else{const tf=Math.sqrt(2*.08/a),tt=u*tf,x=a*tt*tt/2;S.tr.push([x,0]);if(u>=1)S.run=false}}
    const tr=S.tr;s.querySelector('#trj').setAttribute('d',tr.length?'M'+tr.map(p=>X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('L'):'');
    const q=tr.length?tr[tr.length-1]:[S.mode==='dev'?-.01:0,0];const c=s.querySelector('#pt');c.setAttribute('cx',X(q[0]));c.setAttribute('cy',Y(q[1]));
    let f='';if(C.api.tool('tF')&&(S.mode!=='dev'||(q[0]>=0&&q[0]<=L))){const dir=S.mode==='dev'?-Math.sign(P.q):1;f=S.mode==='dev'?Mech.arrow(X(q[0]),Y(q[1]),X(q[0]),Y(q[1])-dir*40,2.4)+`<text x="${X(q[0])+6}" y="${Y(q[1])-dir*40}" class="sm">F⃗</text>`:Mech.arrow(X(q[0]),Y(q[1]),X(q[0])+40,Y(q[1]),2.4)+`<text x="${X(q[0])+44}" y="${Y(q[1])-6}" class="sm">F⃗</text>`}
    s.querySelector('#fv').innerHTML=f;s.querySelector('#lb').textContent=P.n+(S.mode==='dev'?' · v₀ = '+sci(S.v0,2)+' m/s':' · partie du repos')}},
meters:[{label:'Champ E = U/d',fn:()=>sig(E(),3)+' V/m'},{label:'Force électrique F = |q| E',fn:()=>sci(Math.abs(PART[S.p].q)*E(),2)+' N'},{label:'Accélération a = F/m',fn:()=>sci(acc(),2)+' m/s²'},{label:'Déviation en sortie, ou vitesse finale',fn:()=>S.mode==='dev'?(Math.abs(yExit())>=d/2?'heurte une plaque':fr(yExit()*1000,1)+' mm'):sci(vAcc(),3)+' m/s'}],
graph:{xl:'x (cm)',yl:'y (mm)',xs:'x',xu:'cm',ys:'y',yu:'mm',xr:()=>[0,10],yr:()=>[-25,25],series:()=>[{pts:S.mode==='dev'&&S.tr.length?S.tr.map(p=>[p[0]*100,p[1]*1000]):[[0,NaN]]},{pts:[[0,20],[8,20]],light:true,cursor:false,label:'plaque'},{pts:[[0,-20],[8,-20]],light:true,cursor:false}],tools:[{id:'tF',label:'Afficher la force électrique'}],info:()=>S.mode==='dev'?'Trajectoire parabolique entre les plaques, rectiligne ensuite.':'Mode accélération : la trajectoire est rectiligne.'},
note:{cols:['Particule','Mode','U (V)','v₀ (m/s)','Résultat'],label:'Noter ce résultat',row:()=>[PART[S.p].n,S.mode==='dev'?'déviation':'accélération',String(S.U),S.mode==='dev'?sci(S.v0,2):'0',S.mode==='dev'?fr(yExit()*1000,1)+' mm':sci(vAcc(),3)+' m/s']},
controls:[
 {legend:'Expérience',items:[{type:'radio',id:'mode',value:'dev',opts:[['acc','Accélération (canon : particule partant du repos)'],['dev','Déviation (entrée horizontale entre les plaques)']],on:v=>{S.mode=v;reset()}},{type:'radio',id:'p',value:'el',opts:[['el','Électron'],['pr','Proton']],on:v=>{S.p=v;reset()}},{id:'bGo',label:'Envoyer la particule',on:()=>{reset();S.run=true}}]},
 {legend:'Réglages',items:[{type:'slider',id:'sU',label:'Tension U',min:50,max:2000,step:50,value:200,fmt:v=>v+' V',on:v=>{S.U=v;reset()}},{type:'slider',id:'sV',label:'Vitesse d’entrée v₀ (déviation)',min:1,max:6,step:.5,value:2,fmt:v=>fr(v,1)+'×10⁷ m/s',on:v=>{S.v0=v*1e7;reset()}}]},
 {legend:'Données',items:[{type:'html',html:'<p class="info">e = 1,602×10⁻¹⁹ C<br>m(électron) = 9,11×10⁻³¹ kg<br>m(proton) = 1,67×10⁻²⁷ kg</p><p class="info">F⃗ = q E⃗ · E = U/d<br>Énergie gagnée : |q| U = ½ m v²</p>'}]}],
idea:`<div class="card"><h3>Le champ électrique uniforme</h3><p>Entre deux plaques parallèles, E⃗ est perpendiculaire aux plaques, orienté de la plaque + vers la plaque −.</p><p class="f">E = U / d</p></div>
<div class="card"><h3>La force électrique</h3><p class="f">F⃗ = q E⃗</p><p>Un électron (q &lt; 0) subit une force opposée à E⃗ : il est attiré par la plaque +.</p><p class="small">Le poids est négligeable : pour un électron, F/P ≈ 10¹⁴.</p></div>
<div class="card"><h3>Deux applications</h3><p>Accélération : |q| U = ½ m v² (canon à électrons, accélérateur).</p><p>Déviation : mouvement parabolique entre les plaques, comme un tir dans le champ de pesanteur.</p></div>`,
obs:['L’électron est dévié vers la plaque positive, le proton vers la plaque négative.','Doubler U double la déviation.','Doubler v₀ divise la déviation par 4.','Le proton, 1836 fois plus lourd, est beaucoup moins dévié.'],
defis:[
 {q:'Avec U = 200 V, calcule la valeur du champ électrique entre les plaques.',u:'V/m',a:5000,tol:.02,h:'E = U / d avec d = 4,0 cm = 0,040 m.'},
 {q:'Quelle est l’accélération d’un électron dans ce champ ?',u:'×10¹⁴ m/s²',a:8.79,tol:.03,h:'a = e E / m. Donne la valeur en multiple de 10¹⁴ m/s².'},
 {q:'En mode accélération, avec U = 1000 V, quelle vitesse atteint l’électron ?',u:'×10⁷ m/s',a:1.88,tol:.03,h:'e U = ½ m v², donc v = √(2 e U / m).'},
 {q:'En mode déviation, électron, U = 200 V, v₀ = 2,0×10⁷ m/s : quelle est la déviation à la sortie des plaques ?',u:'mm',a:7.0,tol:.04,h:'y = a L² / (2 v₀²) avec L = 0,080 m.'},
 {q:'Vers quelle plaque l’électron est-il dévié ?',ch:['La plaque positive','La plaque négative','Il n’est pas dévié'],a:0,h:'F⃗ = q E⃗ avec q &lt; 0 : la force est opposée au champ.'},
 {q:'Dans les mêmes conditions, un proton est…',ch:['autant dévié','beaucoup moins dévié et dans l’autre sens','plus dévié dans le même sens'],a:1,h:'Compare les masses et les signes des charges.'}],
init(){reset()},
cr:{obj:'Ex. : étudier le mouvement d’une particule chargée dans un champ électrique uniforme.',prot:'Réglages (U, v0, particule) et grandeurs mesurées.',exp:'Valeurs de E, F, a ; vitesse d’accélération ; déviation mesurée et calculée.',conc:'Analogie avec le champ de pesanteur ; applications.'}};
window.LABCFG=C;
}
