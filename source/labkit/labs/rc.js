{
const {fr,sig}=Lab;
const E=5.0,RV=[1e3,2.2e3,4.7e3,10e3,22e3,47e3,100e3],CV=[[10e-6,'10 µF'],[22e-6,'22 µF'],[47e-6,'47 µF'],[100e-6,'100 µF'],[220e-6,'220 µF'],[0,'Condensateur X (inconnu)']];
const CX=68e-6;
const S={mode:location.hash==='#decharge'?'decharge':'charge',ri:3,ci:3,t:0,run:false,dur:5,acq:false,q0:location.hash==='#decharge'?1:0,pts:[]};
const R=()=>RV[S.ri],Cc=()=>CV[S.ci][0]||CX,tau=()=>R()*Cc();
const fR=r=>r>=1e3?fr(r/1e3,r<1e4?1:0)+' kΩ':fr(r,0)+' Ω';
const uC=t=>S.mode==='charge'?E*(1-Math.exp(-t/tau())):E*Math.exp(-t/tau());
const iC=t=>(S.mode==='charge'?1:-1)*E/R()*Math.exp(-t/tau());
const reset=()=>{S.t=0;S.run=false;S.pts=[];C.api&&C.api.clearCur()};
const W=`class="w" style="stroke-width:3;fill:none"`;
const C={id:'rc',kicker:'Terminale spécialité · Dynamique d’un système électrique · Circuit RC',
title:'Labo : charge et décharge d’un condensateur',
lead:'',legend:'Générateur E = 5,0 V. L’interrupteur K en position 1 charge le condensateur, en position 2 il le décharge dans la résistance. L’oscilloscope enregistre u_C(t).',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Circuit RC avec générateur, interrupteur à deux positions, résistance et condensateur',svg:`
<path d="M90 300V90h120" ${W}/><path d="M270 90h40" ${W}/><rect x="310" y="76" width="90" height="28" rx="3" class="w" style="fill:var(--card);stroke-width:3"/><text x="355" y="66" text-anchor="middle" class="sm" id="rl">R</text>
<path d="M400 90h50v80" ${W}/><path d="M425 170h50M425 182h50" style="stroke:var(--ink);stroke-width:5"/><path d="M450 182v118H90" ${W}/>
<text x="490" y="182" class="sm" id="cl">C</text><text x="405" y="160" class="mu">+</text>
<rect x="60" y="170" width="60" height="70" rx="8" class="w" style="fill:var(--soft);stroke-width:3"/><text x="90" y="200" text-anchor="middle" class="sm">E</text><text x="90" y="222" text-anchor="middle" class="mu">5,0 V</text>
<circle cx="210" cy="90" r="5" style="fill:var(--ink)"/><circle cx="270" cy="90" r="5" style="fill:var(--ink)"/><circle cx="240" cy="40" r="5" style="fill:var(--ink)"/>
<path d="M270 90v0" /><path d="M240 40h-40v-0" /><path d="M240 40V20H520V300H450" ${W} style="stroke-width:3;fill:none;stroke-dasharray:0"/>
<text x="196" y="118" class="mu">1</text><text x="246" y="34" class="mu">2</text>
<line id="lever" x1="270" y1="90" x2="214" y2="88" style="stroke:var(--acc);stroke-width:5;stroke-linecap:round"/><text x="270" y="122" text-anchor="middle" class="sm">K</text>
<g id="el"></g>
<rect x="160" y="320" width="220" height="64" rx="10" style="fill:var(--card);stroke:var(--line);stroke-width:2"/><text x="270" y="342" text-anchor="middle" class="mu">tension aux bornes de C</text><text id="uc" x="270" y="372" text-anchor="middle" style="font:700 22px var(--font,sans-serif);fill:var(--ink)">0,00 V</text>
<path d="M425 176l-10 0" />`,
 init(s){this.s=s;this.ph=0},
 update(dt){const s=this.s;const u=uC(S.t);s.querySelector('#uc').textContent=fr(S.run||S.t>0?u:(S.mode==='charge'?0:E),2)+' V';
  s.querySelector('#rl').textContent='R = '+fR(R());s.querySelector('#cl').textContent=S.ci===5?'C = ?':CV[S.ci][1];
  const lv=s.querySelector('#lever');if(S.mode==='charge'){lv.setAttribute('x2',214);lv.setAttribute('y2',88)}else{lv.setAttribute('x2',242);lv.setAttribute('y2',44)}
  const I=Math.abs(iC(S.t))*R()/E;this.ph=(this.ph+dt*I*3*(S.run?1:0))%1;
  const path=S.mode==='charge'?[[90,300],[90,90],[400,90],[450,90],[450,170]]:[[450,182],[450,300],[520,300],[520,20],[240,20],[240,40],[270,90],[400,90],[450,90],[450,170]];
  let L=0;const seg=[];for(let i=1;i<path.length;i++){const d=Math.hypot(path[i][0]-path[i-1][0],path[i][1]-path[i-1][1]);seg.push([L,d,path[i-1],path[i]]);L+=d}
  let h='';if(S.run&&I>.01){const n=18;for(let k=0;k<n;k++){let x=((k/n+this.ph)%1)*L;x=L-x;for(const[a,d,p,q]of seg)if(x>=a&&x<=a+d){const f=(x-a)/d;h+=`<circle cx="${p[0]+f*(q[0]-p[0])}" cy="${p[1]+f*(q[1]-p[1])}" r="4" style="fill:var(--ondes);opacity:${.3+.7*I}"/>`;break}}}
  s.querySelector('#el').innerHTML=h}},
meters:[{label:'u_C',fn:()=>fr(S.run||S.t>0?uC(S.t):(S.mode==='charge'?0:E),2)+' V'},{label:'Intensité i',fn:()=>S.run||S.t>0?sig(iC(S.t)*1e3,3)+' mA':'0 mA'},{label:'Temps t',fn:()=>fr(S.t,2)+' s'},{label:'Durée d’acquisition',fn:()=>fr(S.dur,0)+' s'}],
tick(dt){if(!S.run)return;const k=Math.max(.5,S.dur/6);const n=Math.max(1,Math.round(dt*k/(S.dur/600)));for(let j=0;j<n;j++){S.t+=dt*k/n;S.pts.push([S.t,uC(S.t)+.01*Math.sin(S.pts.length*12.99)])}if(S.t>=S.dur){S.t=S.dur;S.run=false}},
graph:{xl:'t (s)',yl:'u_C (V)',xs:'t',xu:'s',ys:'u_C',yu:'V',xr:()=>[0,S.dur],yr:()=>[0,6],
  series:()=>{const p=[[0,S.mode==='charge'?0:E],...S.pts];const s=[{pts:p,w:2}];const T=S.dur;
   if(C.api.tool('t63'))s.push({pts:[[0,E*.632],[T,E*.632]],dash:true,light:true,cursor:false,label:'63 % de E'});
   if(C.api.tool('t37'))s.push({pts:[[0,E*.368],[T,E*.368]],dash:true,light:true,cursor:false,label:'37 % de E'});
   if(C.api.tool('tE'))s.push({pts:[[0,E],[T,E]],dash:true,light:true,cursor:false,label:'E'});
   if(C.api.tool('tan')&&S.pts.length>2){const t1=tau();s.push({pts:S.mode==='charge'?[[0,0],[t1*1.25,E*1.25]]:[[0,E],[t1,0]],dash:true,light:true,cursor:false,label:'tangente à l’origine'})}
   return s},
  tools:[{id:'tE',label:'Asymptote E'},{id:'t63',label:'63 % de E'},{id:'t37',label:'37 % de E'},{id:'tan',label:'Tangente à t = 0'}],
  info:()=>S.pts.length?'Place le curseur pour lire τ : 63 % de E en charge, 37 % de E en décharge, ou l’intersection de la tangente.':'Choisis R et C, puis lance l’acquisition.'},
note:{cols:['Mode','R','C','τ lu (s)','R × C (s)'],label:'Noter τ (curseur)',row:()=>{const c=C.api.cur();if(!c||!S.pts.length)return'Lance une acquisition et place le curseur sur τ.';return[S.mode==='charge'?'Charge':'Décharge',fR(R()),CV[S.ci][1],fr(c.x,2),S.ci===5?'?':fr(tau(),2)]}},
controls:[
 {legend:'Interrupteur K',items:[{type:'radio',id:'mo',value:S.mode,opts:[['charge','Position 1 : charge'],['decharge','Position 2 : décharge']],on:v=>{S.mode=v;reset()}}]},
 {legend:'Composants',items:[{type:'slider',id:'sR',label:'Résistance R',min:0,max:6,step:1,value:S.ri,fmt:v=>fR(RV[v]),on:v=>{S.ri=v;reset()}},
   {type:'radio',id:'ca',label:'Condensateur',value:S.ci,opts:CV.map((c,i)=>[i,c[1]]),on:v=>{S.ci=+v;reset()}}]},
 {legend:'Acquisition',items:[{type:'slider',id:'sD',label:'Durée',min:1,max:60,step:1,value:5,fmt:v=>v+' s',on:v=>{S.dur=v;reset()}},
   {type:'row',items:[{id:'bGo',label:'Lancer',on:()=>{reset();S.run=true}},{id:'bRaz',label:'Effacer',ghost:true,on:reset}]}]}],
idea:`<div class="card"><h3>Charge</h3><p class="f">u<sub>C</sub>(t) = E (1 − e<sup>−t/τ</sup>)</p><p>u<sub>C</sub> part de 0 et tend vers E.</p></div>
<div class="card"><h3>Décharge</h3><p class="f">u<sub>C</sub>(t) = E e<sup>−t/τ</sup></p><p>u<sub>C</sub> part de E et tend vers 0.</p></div>
<div class="card"><h3>Temps caractéristique</h3><p class="f">τ = R C</p><p>À t = τ : 63 % de E en charge, 37 % de E en décharge. La tangente à l’origine coupe l’asymptote à t = τ. Au bout de 5τ, le régime permanent est atteint (à 1 % près).</p></div>`,
obs:['Les électrons ne traversent pas le condensateur : ils s’accumulent sur une armature.','L’intensité est maximale au début puis tend vers 0.','Doubler R ou doubler C double la durée de charge.','Choisis une durée d’acquisition d’environ 5τ à 10τ.'],
defis:[
 {q:'Avec R = 10 kΩ et C = 100 µF, mesure τ par la méthode des 63 %.',u:'s',a:1,tol:.06,h:'Active « 63 % de E » et place le curseur à l’intersection.'},
 {q:'Avec R = 47 kΩ et C = 220 µF, combien de temps faut-il pour que la charge soit quasi complète (5τ) ?',u:'s',a:51.7,tol:.05,h:'τ = R C, puis multiplie par 5.'},
 {q:'En décharge, R = 22 kΩ, C = 47 µF : mesure τ avec la méthode des 37 %.',u:'s',a:1.034,tol:.06,h:'Position 2, « 37 % de E », curseur à l’intersection.'},
 {q:'Avec R = 10 kΩ, mesure τ pour le condensateur X, puis déduis sa capacité.',u:'µF',a:68,tol:.06,h:'C = τ / R, avec τ en s et R en Ω, puis convertis en µF.'},
 {q:'Quelle est l’intensité maximale du courant de charge avec R = 1,0 kΩ ?',u:'mA',a:5,tol:.03,h:'À t = 0, u_C = 0 donc toute la tension E est aux bornes de R : i = E / R.'},
 {q:'Quelle est l’énergie stockée dans C = 220 µF chargé sous 5,0 V ?',u:'mJ',a:2.75,tol:.03,h:'E<sub>C</sub> = ½ C u<sub>C</sub>².'}],
cr:{obj:'Ex. : étudier la charge et la décharge d’un condensateur et vérifier que τ = RC.',prot:'Montage RC, choix de R et C, acquisition de u_C(t), méthodes des 63 % / 37 % et de la tangente.',exp:'Tableau τ mesuré / RC, détermination d’une capacité inconnue.',conc:'Influence de R et C, validité de τ = RC.'}};
window.LABCFG=C;
}
