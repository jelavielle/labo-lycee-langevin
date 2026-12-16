{
const {fr,sig,sci}=Lab;
const CV=[.01,.05,.1,.5,1],RV=[['inf','circuit ouvert'],['10','10 Ω'],['100','100 Ω'],['1000','1 kΩ']];
const V=0.100,r=2,F=Chem.F;
const S={cu0:.1,zn0:.1,cu:.1,zn:.1,R:'inf',bridge:true,t:0,Q:0,speed:600,pts:[],ph:0};
const emf=()=>1.10+0.0296*Math.log10(Math.max(S.cu,1e-12)/Math.max(S.zn,1e-12));
const I=()=>S.bridge&&S.R!=='inf'?Math.max(0,emf())/(+S.R+r):0;
const U=()=>emf()-r*I();
function reset(){S.cu=S.cu0;S.zn=S.zn0;S.t=0;S.Q=0;S.pts=[[0,U()]];C.api&&C.api.clearCur()}
let acc=0;
const C={id:'pile-daniell',kicker:'Terminale spécialité · Évolution spontanée d’un système chimique',
title:'Labo : la pile Daniell',
lead:'Une lame de zinc, une lame de cuivre, deux solutions et un pont salin. Mesure la tension à vide, fais débiter la pile et suis-la jusqu’à ce qu’elle soit usée.',
legend:'Chaque bécher contient 100 mL de solution. F = 96 500 C/mol. La couleur bleue est celle des ions Cu²⁺ ; elle pâlit quand ils sont consommés. Les points noirs dans les fils sont des électrons.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Pile Daniell : deux béchers reliés par un pont salin, lames de zinc et de cuivre reliées à un voltmètre et une résistance',svg:`
<path d="M80 250v120q0 8 8 8h124q8 0 8-8v-120" class="w"/><path d="M320 250v120q0 8 8 8h124q8 0 8-8v-120" class="w"/>
<path id="lZn" d="M83 280h134v94h-134z" style="fill:var(--mut);opacity:.12"/><path id="lCu" d="M323 280h134v94h-134z" style="fill:rgba(40,110,220,.4)"/>
<rect id="pZn" x="120" y="200" width="18" height="160" rx="2" style="fill:#9a9a9a;stroke:var(--ink);stroke-width:1.5"/>
<rect id="pCu" x="402" y="200" width="18" height="160" rx="2" style="fill:#5d5d5d;stroke:var(--ink);stroke-width:1.5"/>
<path id="br" d="M190 330V230q0-30 30-30h100q30 0 30 30v100" style="fill:none;stroke:var(--mut);stroke-width:16;stroke-linecap:round;opacity:.5"/>
<text x="150" y="396" text-anchor="middle" class="mu">Zn²⁺ + SO₄²⁻</text><text x="390" y="396" text-anchor="middle" class="mu">Cu²⁺ + SO₄²⁻</text>
<text x="129" y="192" text-anchor="middle" class="sm">Zn</text><text x="411" y="192" text-anchor="middle" class="sm">Cu</text><text x="270" y="190" text-anchor="middle" class="mu">pont salin (K⁺ + NO₃⁻)</text>
<path d="M129 200V60h80M331 60h80v140" class="w" style="stroke-width:2"/>
<rect x="209" y="40" width="122" height="56" rx="6" class="w" style="fill:var(--soft)"/><text id="dU" x="320" y="76" text-anchor="end" style="fill:var(--ink);font:700 22px Arial,'Helvetica Neue',Helvetica,sans-serif">—</text><text x="270" y="112" text-anchor="middle" class="mu">voltmètre</text>
<text id="dR" x="270" y="140" text-anchor="middle" class="sm"></text>
<text x="104" y="74" class="sm" id="sgZ"></text><text x="425" y="74" class="sm" id="sgC"></text>
<g id="el"></g>`,
  init(s){this.s=s;const g=s.querySelector('#el');g.innerHTML=Array.from({length:14},()=>'<circle r="3.4" class="dot"/>').join('');this.d=[...g.children]},
  update(dt){const s=this.s;if(I()>0||S.R!=='inf'){const h=dt*S.speed;const i=I();const dn=Math.min(i*h/(2*F)/V,S.cu);S.cu-=dn;S.zn+=dn;S.Q+=i*h;S.t+=h;
      acc+=h;if(acc>=Math.max(60,S.speed/4)){acc=0;S.pts.push([S.t/3600,U()]);if(S.pts.length>2000)S.pts.shift()}}
    s.querySelector('#dU').textContent=fr(U(),3)+' V';s.querySelector('#dR').textContent=S.R==='inf'?'circuit ouvert : I = 0':'résistance '+RV.find(x=>x[0]===S.R)[1]+' · I = '+sig(I()*1000,3)+' mA';
    s.querySelector('#lCu').setAttribute('style','fill:rgba(40,110,220,'+Math.min(.8,.08+S.cu*2.2)+')');
    s.querySelector('#pZn').setAttribute('width',Math.max(4,18-8*(S.zn-S.zn0)*10).toFixed(1));s.querySelector('#pCu').setAttribute('width',(18+8*(S.cu0-S.cu)*10).toFixed(1));
    s.querySelector('#br').style.opacity=S.bridge?.5:0;s.querySelector('#sgZ').textContent='−';s.querySelector('#sgC').textContent='+';
    S.ph+=dt*Math.min(1,I()*12)*60;const P=[[129,200],[129,60],[209,60]],Q=[[331,60],[411,60],[411,200]];
    this.d.forEach((c,k)=>{const L=8;const pos=((S.ph+k*35)%490);let x,y;if(pos<140){x=129;y=200-pos}else if(pos<220){x=129+(pos-140);y=60}else if(pos<270){x=-99;y=-99}else if(pos<350){x=331+(pos-270);y=60}else{x=411;y=60+(pos-350)}c.setAttribute('cx',x);c.setAttribute('cy',y);c.style.display=I()>0?'':'none'})}},
meters:[{label:'Tension U aux bornes',fn:()=>fr(U(),3)+' V'},{label:'Intensité I',fn:()=>sig(I()*1000,3)+' mA'},{label:'[Cu²⁺] · [Zn²⁺]',fn:()=>sig(S.cu,2)+' · '+sig(S.zn,2)+' mol/L'},{label:'Quotient Q<sub>r</sub> = [Zn²⁺]/[Cu²⁺]',fn:()=>S.cu<1e-6?sci(S.zn/Math.max(S.cu,1e-30),1):sig(S.zn/S.cu,3)},{label:'Charge débitée Q',fn:()=>sig(S.Q,3)+' C'},{label:'Durée de fonctionnement',fn:()=>fr(S.t/3600,2)+' h'}],
graph:{xl:'t (h)',yl:'U (V)',xs:'t',xu:'h',ys:'U',yu:'V',yr:()=>[0,1.3],series:()=>[{pts:S.pts.length>1?S.pts:[[0,NaN]]}],tools:[],info:()=>S.cu<1e-5?'La pile est usée : les ions Cu²⁺ sont épuisés, Qr a atteint K.':''},
note:{cols:['[Cu²⁺]₀','[Zn²⁺]₀','R','U (V)','I (mA)'],label:'Noter U et I',row:()=>[sig(S.cu0,2),sig(S.zn0,2),RV.find(x=>x[0]===S.R)[1],fr(U(),3),sig(I()*1000,3)]},
controls:[
 {legend:'Solutions initiales',items:[{type:'slider',id:'sCu',label:'[Cu²⁺]₀',min:0,max:4,step:1,value:2,fmt:v=>fr(CV[v],2)+' mol/L',on:v=>{S.cu0=CV[v];reset()}},{type:'slider',id:'sZn',label:'[Zn²⁺]₀',min:0,max:4,step:1,value:2,fmt:v=>fr(CV[v],2)+' mol/L',on:v=>{S.zn0=CV[v];reset()}},{id:'bRe',label:'Pile neuve',ghost:true,on:reset}]},
 {legend:'Circuit extérieur',items:[{type:'radio',id:'R',value:'inf',opts:RV,on:v=>{S.R=v}},{type:'check',id:'cBr',label:'Pont salin en place',value:true,on:b=>{S.bridge=b}}]},
 {legend:'Temps',items:[{type:'slider',id:'sSp',label:'Accélération',min:0,max:3,step:1,value:1,fmt:v=>['1 s = 1 s','1 s = 10 min','1 s = 1 h','1 s = 4 h'][v],on:v=>{S.speed=[1,600,3600,14400][v]}},{type:'html',html:'<p class="info">K = 10<sup>37</sup> pour Cu²⁺ + Zn → Cu + Zn²⁺<br>F = 96 500 C/mol</p>'}]}],
idea:`<div class="card"><h3>Le sens d’évolution</h3><p class="f">Cu²⁺ + Zn → Cu + Zn²⁺</p><p>Q<sub>r</sub> = [Zn²⁺] / [Cu²⁺]. Si Q<sub>r</sub> &lt; K, le système évolue dans le sens direct.</p><p class="small">K = 10³⁷ : la réaction est quasi totale.</p></div>
<div class="card"><h3>La pile</h3><p>On sépare les deux couples : les électrons passent par le circuit extérieur, du zinc (pôle −, oxydation, anode) au cuivre (pôle +, réduction, cathode).</p><p>Le pont salin ferme le circuit et assure l’électroneutralité.</p></div>
<div class="card"><h3>La capacité</h3><p>Charge maximale que la pile peut débiter :</p><p class="f">Q<sub>max</sub> = n(e⁻)<sub>max</sub> × F</p><p class="small">Ici n(e⁻) = 2 × n(Cu²⁺)<sub>initial</sub> si Cu²⁺ est limitant.</p></div>`,
obs:['À vide, la tension vaut environ 1,10 V : c’est la force électromotrice (tension à vide).','Sans pont salin, plus aucun courant ne circule.','La lame de zinc s’amincit, celle de cuivre s’épaissit, la solution bleue pâlit.','Quand Cu²⁺ est épuisé, la tension chute brutalement : Q<sub>r</sub> a atteint K, la pile est usée.'],
defis:[
 {q:'Avec [Cu²⁺]₀ = [Zn²⁺]₀ = 0,10 mol/L, quelle est la tension à vide de la pile ?',u:'V',a:1.10,tol:.02,h:'Circuit ouvert : le voltmètre affiche la tension à vide.'},
 {q:'Quel est le pôle positif de la pile ?',ch:['La lame de zinc','La lame de cuivre','Le pont salin'],a:1,h:'Les électrons sortent de la lame où a lieu l’oxydation, le pôle −.'},
 {q:'Dans le circuit extérieur, les électrons circulent…',ch:['du cuivre vers le zinc','du zinc vers le cuivre','dans les deux sens'],a:1,h:'Le zinc est oxydé : Zn → Zn²⁺ + 2 e⁻.'},
 {q:'Retire le pont salin avec une résistance branchée. Que se passe-t-il ?',ch:['Le courant augmente','Le courant s’annule : le circuit est ouvert','Rien ne change'],a:1,h:'Le pont salin permet aux ions de circuler entre les deux béchers.'},
 {q:'Calcule la capacité de la pile (charge maximale) avec [Cu²⁺]₀ = 0,10 mol/L et 100 mL de solution.',u:'C',a:1930,tol:.02,h:'n(Cu²⁺) = C × V ; n(e⁻) = 2 n(Cu²⁺) ; Q<sub>max</sub> = n(e⁻) × F. Vérifie en faisant débiter la pile jusqu’au bout.'},
 {q:'Avec R = 10 Ω, combien d’heures environ la pile fonctionne-t-elle ?',u:'h',a:5.9,tol:.1,h:'Fais débiter la pile en accéléré et lis la durée quand la tension chute. Ou : Δt ≈ Q<sub>max</sub> / I.'}],
init(){reset()},
cr:{obj:'Ex. : étudier le fonctionnement et la capacité d’une pile Daniell.',prot:'Constitution de la pile, branchement du voltmètre, résistance utilisée.',exp:'Tension à vide, polarité, sens des électrons, Qr initial comparé à K, capacité calculée et mesurée.',conc:'Bilan : pourquoi la pile s’use, comment augmenter sa capacité.'}};
window.LABCFG=C;
}
