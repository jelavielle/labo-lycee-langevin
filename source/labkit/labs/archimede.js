{
const {fr,sig,num,linfit}=Lab;const g=Mech.g;
const MAT={al:['Aluminium',2700],fe:['Fer',7870],pl:['Plastique (PVC)',1380],bo:['Bois (pin)',600]};
const LIQ={eau:['Eau',1000],sal:['Eau salée',1200],hu:['Huile',920],et:['Éthanol',790],x:['Liquide inconnu',1050]};
const V=100e-6;
const S={mat:'al',liq:'eau',f:0,cur:0};
const P=()=>MAT[S.mat][1]*V*g;
const Vim=()=>{const fl=Math.min(1,MAT[S.mat][1]/LIQ[S.liq][1]);return V*Math.min(S.f,MAT[S.mat][1]<LIQ[S.liq][1]&&S.f>=fl?fl:S.f)};
const Pi=()=>LIQ[S.liq][1]*Vim()*g;
const F=()=>Math.max(0,P()-Pi());
const floats=()=>MAT[S.mat][1]<LIQ[S.liq][1]&&S.f>=MAT[S.mat][1]/LIQ[S.liq][1];
let Fr=0,acc=1;
const C={id:'archimede',kicker:'Terminale spécialité · Mécanique des fluides',
title:'Labo : la poussée d’Archimède',
lead:'Accroche un objet à un dynamomètre et plonge-le progressivement dans un liquide : la force indiquée diminue. Mesure la poussée d’Archimède et relie-la au volume immergé et à la masse volumique du liquide.',
legend:'Objets cylindriques de volume V = 100 cm³. Le dynamomètre indique la tension du fil. Tu fais descendre l’objet avec le curseur « Immersion ».',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Dynamomètre retenant un cylindre plongé dans un bécher de liquide',svg:`<line x1="40" y1="20" x2="300" y2="20" class="w" style="stroke-width:5"/><line x1="170" y1="20" x2="170" y2="40" class="w"/>
<rect x="150" y="40" width="40" height="110" rx="6" class="w" style="fill:var(--soft)"/><path id="spr" class="w" style="stroke-width:1.6"/><g id="ticks" style="stroke:var(--ink);stroke-width:1"></g><text id="dF" x="200" y="100" class="sm"></text>
<line id="str" x1="170" y1="150" x2="170" y2="200" class="w" style="stroke-width:1.4"/><rect id="obj" x="145" y="200" width="50" height="80" rx="3" class="w" style="fill:var(--mut);fill-opacity:.55"/>
<path d="M90 230v150q0 8 8 8h144q8 0 8-8v-150" class="w"/><rect id="liq" x="93" y="300" width="154" height="85" style="fill:var(--mut);opacity:.22"/>
<g id="fv"></g>${Chem.meter(330,40,190,92,'dD','dynamomètre')}<text id="dL" x="425" y="170" text-anchor="middle" class="sm"></text><text id="dO" x="425" y="196" text-anchor="middle" class="mu"></text>`,
  init(s){this.s=s;let t='';for(let i=0;i<=10;i++)t+=`<line x1="150" y1="${50+i*9}" x2="${i%5?156:160}" y2="${50+i*9}"/>`;s.querySelector('#ticks').innerHTML=t},
  update(dt){const s=this.s;S.cur+=(S.f-S.cur)*Math.min(1,dt*6);acc+=dt;if(acc>.3){acc=0;Fr=F()*(1+Chem.noise(.004))}
    const surf=300,fim=floats()?Vim()/V:S.cur;const objY=220-(S.cur<.001?20:0)+80*fim;s.querySelector('#obj').setAttribute('y',objY);s.querySelector('#str').setAttribute('y2',objY);
    const ext=40+Math.min(100,F()*20);let d=`M170 ${46}`;const n=12;for(let i=1;i<=n;i++)d+=`L${i%2?160:180} ${46+ext*i/n}`;s.querySelector('#spr').setAttribute('d',d);s.querySelector('#str').setAttribute('y1',46+ext);
    s.querySelector('#liq').setAttribute('y',surf-(Vim()/V)*8);s.querySelector('#liq').setAttribute('height',385-surf+(Vim()/V)*8);
    s.querySelector('#dD').textContent=fr(Fr,2)+' N';s.querySelector('#dL').textContent=MAT[S.mat][0]+' dans : '+LIQ[S.liq][0];s.querySelector('#dO').textContent=floats()?'l’objet flotte, le fil est détendu':'';
    let v='';if(C.api.tool('tF')){const cy=objY+40;v=Mech.arrow(170,cy,170,cy+P()*14,2)+`<text x="176" y="${cy+P()*14}" class="sm">P</text>`;if(Pi()>0)v+=Mech.arrow(185,cy,185,cy-Pi()*14,2,true)+`<text x="190" y="${cy-Pi()*14}" class="sm">Π</text>`;if(F()>0)v+=Mech.arrow(155,cy,155,cy-F()*14,2)+`<text x="122" y="${cy-F()*14}" class="sm">T</text>`}s.querySelector('#fv').innerHTML=v}},
meters:[{label:'Indication du dynamomètre F',fn:()=>fr(Fr,2)+' N'},{label:'Volume immergé V<sub>im</sub>',fn:()=>fr(Vim()*1e6,0)+' cm³'},{label:'Objet',fn:()=>MAT[S.mat][0]},{label:'Liquide',fn:()=>LIQ[S.liq][0]+(S.liq==='x'?'':' · ρ = '+LIQ[S.liq][1]+' kg/m³')}],
graph:{xl:'V_im (cm³)',yl:'Π = P − F (N)',xs:'V_im',xu:'cm³',ys:'Π',yu:'N',xr:()=>[0,100],
  series:()=>{const p=C.api.notes().filter(n=>n[1]===LIQ[S.liq][0]).map(n=>[num(n[2]),num(n[4])]).filter(q=>isFinite(q[0])&&isFinite(q[1]));const s=[{pts:p.length?p:[[0,NaN]],mode:'dots'}];if(C.api.tool('tFit')&&p.length>=2){const f=linfit(p,true);s.push({pts:[[0,0],[100,f.a*100]],light:true,cursor:false})}return s},
  tools:[{id:'tFit',label:'Modéliser Π = k × V<sub>im</sub>'},{id:'tF',label:'Afficher les forces'}],
  info:()=>{const p=C.api.notes().filter(n=>n[1]===LIQ[S.liq][0]).map(n=>[num(n[2]),num(n[4])]).filter(q=>isFinite(q[0])&&isFinite(q[1]));if(!C.api.tool('tFit')||p.length<2)return'Graphique tracé pour le liquide sélectionné. Note P à vide (immersion 0 %) puis plusieurs immersions.';const f=linfit(p,true);return'Π = '+sig(f.a,3)+' × V_im   (N/cm³)'}},
note:{cols:['Objet','Liquide','V<sub>im</sub> (cm³)','F (N)','Π = P − F (N)'],label:'Noter la mesure',row:()=>[MAT[S.mat][0],LIQ[S.liq][0],fr(Vim()*1e6,0),fr(Fr,2),fr(Math.max(0,P()-Fr),2)],empty:'Commence par noter le poids P (objet hors du liquide), puis plusieurs immersions.'},
controls:[
 {legend:'Immersion',items:[{type:'slider',id:'sF',label:'Immersion de l’objet',min:0,max:100,step:5,value:0,fmt:v=>v+' %',on:v=>{S.f=v/100;acc=1}},{type:'info',id:'iP',fn:()=>'Poids de l’objet : P = '+fr(P(),2)+' N (mesuré hors du liquide)'}]},
 {legend:'Objet',items:[{type:'radio',id:'mat',value:'al',opts:Object.entries(MAT).map(([k,v])=>[k,v[0]+' · ρ = '+v[1]+' kg/m³']),on:v=>{S.mat=v;acc=1}}]},
 {legend:'Liquide',items:[{type:'radio',id:'liq',value:'eau',opts:Object.entries(LIQ).map(([k,v])=>[k,v[0]+(k==='x'?' (ρ à trouver)':' · ρ = '+v[1]+' kg/m³')]),on:v=>{S.liq=v;acc=1}},{type:'html',html:'<p class="info">g = 9,81 N/kg</p>'}]}],
idea:`<div class="card"><h3>La poussée d’Archimède</h3><p>Tout corps immergé dans un fluide subit une force verticale, vers le haut, égale au poids du fluide déplacé.</p><p class="f">Π⃗ = −ρ<sub>fluide</sub> V<sub>immergé</sub> g⃗</p><p class="f">Π = ρ<sub>fluide</sub> × g × V<sub>immergé</sub></p></div>
<div class="card"><h3>La mesurer</h3><p>Hors du liquide, le dynamomètre indique le poids P. Immergé, il indique F = P − Π.</p><p class="f">Π = P − F</p><p class="small">Elle ne dépend pas de la matière de l’objet, seulement du volume immergé et du fluide.</p></div>
<div class="card"><h3>Flotter ou couler</h3><p>Un objet flotte si sa masse volumique est inférieure à celle du liquide. À l’équilibre, Π = P :</p><p class="f">V<sub>im</sub> / V = ρ<sub>objet</sub> / ρ<sub>liquide</sub></p></div>`,
obs:['Plus l’objet est immergé, plus la poussée est grande.','Une fois entièrement immergé, la profondeur ne change plus rien.','À volume égal, l’aluminium et le fer subissent la même poussée.','Le bois flotte dans l’eau : il ne s’enfonce qu’à 60 %.'],
defis:[
 {q:'Quel est le poids du cylindre d’aluminium ?',u:'N',a:2.65,tol:.02,h:'Immersion 0 % : le dynamomètre indique le poids.'},
 {q:'Quelle est la poussée d’Archimède sur ce cylindre entièrement immergé dans l’eau ?',u:'N',a:.981,tol:.03,h:'Π = P − F, ou ρ V g avec V = 100 cm³ = 1,00×10⁻⁴ m³.'},
 {q:'Avec le liquide inconnu, détermine sa masse volumique.',u:'kg/m³',a:1050,tol:.02,h:'Mesure Π pour l’objet entièrement immergé, puis ρ = Π / (V g).'},
 {q:'La poussée d’Archimède subie par le cylindre de fer entièrement immergé dans l’eau est…',ch:['plus grande que pour l’aluminium','la même que pour l’aluminium','plus petite'],a:1,h:'Π ne dépend que du volume immergé et du liquide.'},
 {q:'Le cylindre de bois flotte dans l’eau. Quel pourcentage de son volume est immergé ?',u:'%',a:60,tol:.03,h:'À l’équilibre, Π = P : ρ<sub>eau</sub> V<sub>im</sub> = ρ<sub>bois</sub> V.'}],
cr:{obj:'Ex. : établir l’expression de la poussée d’Archimède.',prot:'Mesure du poids, immersion progressive, changement de liquide et d’objet.',exp:'Tableau Π = f(V_im), droite et pente, comparaison avec ρ g ; masse volumique du liquide inconnu.',conc:'Facteurs dont dépend la poussée ; condition de flottaison.'}};
window.LABCFG=C;
}
