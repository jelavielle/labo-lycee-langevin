{
const {fr,sig,linfit}=Lab;
const ISO={i131:{n:'Iode 131',t:8.02,u:'j',e:'β⁻',tmax:48,dt:1},rn222:{n:'Radon 222',t:3.82,u:'j',e:'α',tmax:24,dt:.5},c14:{n:'Carbone 14',t:5730,u:'ans',e:'β⁻',tmax:30000,dt:1000},de:{n:'Dés à 6 faces (modèle)',t:Math.log(2)/-Math.log(5/6),u:'lancers',e:'—',tmax:20,dt:1,dice:true}};
const NN=400;
const S={iso:'i131',alive:[],t:0,run:false,pts:[],speed:1,decays:0,lastAct:0};
const lam=()=>Math.log(2)/ISO[S.iso].t;
function reset(){S.alive=Array(NN).fill(1);S.t=0;S.run=false;S.pts=[[0,NN]];S.flash=new Float32Array(NN);S.lastAct=0;C.api&&C.api.clearCur()}
function step(h){const I=ISO[S.iso],p=I.dice?1/6:1-Math.exp(-lam()*h);let d=0;for(let i=0;i<NN;i++)if(S.alive[i]&&Math.random()<p){S.alive[i]=0;S.flash[i]=1;d++}S.t+=h;S.lastAct=d/h;S.pts.push([+S.t.toPrecision(6),S.alive.reduce((a,b)=>a+b,0)])}
const N=()=>S.alive.reduce((a,b)=>a+b,0);
let acc=0;
const sq=Array.from({length:NN},(_,i)=>`<rect x="${30+(i%20)*16}" y="${30+Math.floor(i/20)*16}" width="13" height="13" rx="3"/>`).join('');
const C={id:'radioactivite',kicker:'Terminale spécialité · Décroissance radioactive',
title:'Labo : décroissance radioactive et demi-vie',
lead:'400 noyaux instables, une désintégration au hasard. Observe la population décroître, mesure la demi-vie et vérifie la loi exponentielle.',
legend:'Chaque carré est un noyau : plein s’il n’est pas encore désintégré, vide sinon. On ne peut pas prédire quel noyau va se désintégrer, seulement la proportion moyenne.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Grille de 400 noyaux dont certains se désintègrent au hasard',svg:`<g id="grid" style="stroke:var(--ink);stroke-width:1.2">${sq}</g>
${Chem.meter(370,40,150,92,'dN','noyaux restants N')}${Chem.meter(370,150,150,92,'dTt','temps écoulé')}
<text id="dI" x="445" y="290" text-anchor="middle" class="sm"></text><text id="dE" x="445" y="316" text-anchor="middle" class="mu"></text>`,
  init(s){this.r=[...s.querySelectorAll('#grid rect')];this.s=s},
  update(dt){const I=ISO[S.iso];if(S.run){acc+=dt*S.speed;const per=I.dice?.6:.25;while(acc>=per){acc-=per;if(S.t+1e-9>=I.tmax){S.run=false;break}step(I.dt)}}
    for(let i=0;i<NN;i++){const f=S.flash[i];if(f>0)S.flash[i]=Math.max(0,f-dt*1.5);this.r[i].style.fill=S.alive[i]?'var(--ink)':f>0?'var(--mut)':'transparent';this.r[i].style.opacity=S.alive[i]?1:f>0?f:.35}
    this.s.querySelector('#dN').textContent=N();this.s.querySelector('#dTt').textContent=sig(S.t,3)+' '+I.u;this.s.querySelector('#dI').textContent=I.n;this.s.querySelector('#dE').textContent=I.dice?'un dé « se désintègre » s’il tombe sur 6':'désintégration '+I.e}},
meters:[{label:'Noyaux restants N',fn:()=>String(N())},{label:'Temps t',fn:()=>sig(S.t,3)+' '+ISO[S.iso].u},{label:'Proportion N/N₀',fn:()=>fr(N()/NN*100,1)+' %'},{label:'Désintégrations au dernier pas',fn:()=>String(Math.round(S.lastAct*ISO[S.iso].dt))}],
graph:{get xl(){return 't ('+ISO[S.iso].u+')'},get yl(){return C.api.tool('tLn')?'ln N':'N'},xs:'t',get xu(){return ISO[S.iso].u},get ys(){return C.api.tool('tLn')?'ln N':'N'},
  xr:()=>[0,ISO[S.iso].tmax],yr:()=>C.api.tool('tLn')?[0,6.5]:[0,420],
  series:()=>{const ln=C.api.tool('tLn'),p=S.pts.filter(q=>!ln||q[1]>0).map(q=>[q[0],ln?Math.log(q[1]):q[1]]),s=[{pts:p,mode:'both',w:1.2}];
    if(C.api.tool('tMod')){const m=[];const T=ISO[S.iso].tmax;for(let k=0;k<=60;k++){const t=T*k/60,n=NN*Math.exp(-lam()*t);m.push([t,ln?Math.log(n):n])}s.push({pts:m,light:true,cursor:false,label:'N₀ e^(−λt)'})}
    if(C.api.tool('tHalf')&&!ln)s.push({pts:[[0,NN/2],[ISO[S.iso].tmax,NN/2]],dash:true,light:true,cursor:false,label:'N₀/2'},{pts:[[0,NN/4],[ISO[S.iso].tmax,NN/4]],dash:true,light:true,cursor:false,label:'N₀/4'});return s},
  tools:[{id:'tHalf',label:'Niveaux N₀/2 et N₀/4'},{id:'tMod',label:'Modèle N₀ e<sup>−λt</sup>'},{id:'tLn',label:'Tracer ln N'}],
  info:()=>{if(C.api.tool('tLn')&&S.pts.length>3){const f=linfit(S.pts.filter(q=>q[1]>0).map(q=>[q[0],Math.log(q[1])]));return f?'Droite modélisée : pente = '+sig(f.a,3)+' '+ISO[S.iso].u+'⁻¹ (soit −λ)':''}return''}},
note:{cols:['Noyau','t','N'],label:'Noter le point du curseur',row:()=>{const c=C.api.cur();if(!c||c.y==null)return'Place d’abord le curseur sur la courbe.';return[ISO[S.iso].n,sig(c.x,3)+' '+ISO[S.iso].u,String(Math.round(c.y))]}},
controls:[
 {legend:'Échantillon',items:[{type:'radio',id:'iso',value:'i131',opts:Object.entries(ISO).map(([k,v])=>[k,v.n+(v.dice?'':' · '+v.e)]),on:v=>{S.iso=v;reset()}}]},
 {legend:'Expérience',items:[{id:'bGo',label:'Lancer / mettre en pause',on:()=>{if(S.t>=ISO[S.iso].tmax)reset();S.run=!S.run},pressed:()=>S.run},{id:'bStep',label:'Avancer d’un pas',on:()=>{S.run=false;if(S.t<ISO[S.iso].tmax)step(ISO[S.iso].dt)}},{id:'bRe',label:'Nouvel échantillon (400 noyaux)',ghost:true,on:reset},{type:'slider',id:'sSp',label:'Vitesse',min:0,max:2,step:1,value:0,fmt:v=>'×'+[1,3,8][v],on:v=>{S.speed=[1,3,8][v]}}]},
 {legend:'Loi de décroissance',items:[{type:'html',html:'<p class="info">N(t) = N₀ e<sup>−λt</sup><br>t<sub>1/2</sub> = ln 2 / λ</p><p class="info">Activité : A = λ N, en becquerels (Bq) = désintégrations par seconde.</p>'}]}],
idea:`<div class="card"><h3>Un phénomène aléatoire</h3><p>On ne peut pas prévoir quand un noyau donné se désintègre. Mais sur un grand nombre de noyaux, une proportion fixe se désintègre pendant chaque durée.</p></div>
<div class="card"><h3>La loi de décroissance</h3><p class="f">dN/dt = −λ N</p><p class="f">N(t) = N₀ e<sup>−λt</sup></p><p class="small">λ : constante radioactive, propre à chaque noyau.</p></div>
<div class="card"><h3>La demi-vie</h3><p>t<sub>1/2</sub> : durée au bout de laquelle la moitié des noyaux initialement présents se sont désintégrés.</p><p class="f">t<sub>1/2</sub> = ln 2 / λ</p><p class="small">Après n demi-vies, il reste N₀ / 2ⁿ noyaux.</p></div>`,
obs:['Deux échantillons identiques ne donnent pas exactement la même courbe : c’est le hasard.','Au bout d’une demi-vie, il reste environ 200 noyaux ; au bout de deux, environ 100.','ln N en fonction de t donne une droite de pente −λ.','Les dés suivent la même loi : chaque lancer, un dé a une chance sur six de « se désintégrer ».'],
defis:[
 {q:'Avec l’iode 131, détermine graphiquement la demi-vie.',u:'jours',a:8.02,tol:.15,h:'Active « Niveaux N₀/2 » et place le curseur là où la courbe coupe N₀/2. Le hasard donne une petite dispersion.'},
 {q:'Calcule la constante radioactive λ de l’iode 131.',u:'j⁻¹',a:.0864,tol:.03,h:'λ = ln 2 / t<sub>1/2</sub> avec t<sub>1/2</sub> = 8,02 j.'},
 {q:'Quelle proportion de noyaux d’iode 131 reste-t-il au bout de 24 jours (3 demi-vies) ?',u:'%',a:12.5,tol:.05,h:'Après n demi-vies, N/N₀ = 1/2ⁿ.'},
 {q:'Pourquoi deux expériences identiques ne donnent-elles pas la même courbe ?',ch:['Le programme est mal réglé','La désintégration d’un noyau est aléatoire','Les noyaux s’influencent entre eux'],a:1,h:'Relance plusieurs fois le même échantillon et compare.'},
 {q:'Avec les dés, au bout de combien de lancers reste-t-il environ la moitié des dés ?',u:'lancers',a:3.8,tol:.2,h:'Chaque lancer, il reste 5/6 des dés : cherche n tel que (5/6)ⁿ = 1/2.'},
 {q:'Le carbone 14 a une demi-vie de 5730 ans. Un échantillon ne contient plus que 25 % de son carbone 14 initial. Quel est son âge ?',u:'ans',a:11460,tol:.03,h:'25 % = 1/4 = (1/2)². Combien de demi-vies ?'}],
init(){reset()},
cr:{obj:'Ex. : vérifier la loi de décroissance radioactive et mesurer une demi-vie.',prot:'Échantillon choisi, durée et pas des mesures, nombre d’expériences réalisées.',exp:'Courbe N(t), lecture de t1/2, droite ln N = f(t) et valeur de λ, comparaison des deux méthodes.',conc:'La loi exponentielle est-elle vérifiée ? Influence du hasard et du nombre de noyaux.'}};
window.LABCFG=C;
}
