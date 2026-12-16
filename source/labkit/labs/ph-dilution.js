{
const {fr,sig,sci,linfit,num}=Lab;
const SP={hcl:{n:'Acide chlorhydrique',t:'a',pKa:null,f:'H₃O⁺ + Cl⁻'},ac:{n:'Acide éthanoïque',t:'a',pKa:4.76,f:'CH₃COOH'},nh:{n:'Ammoniac',t:'b',pKa:9.25,f:'NH₃'},so:{n:'Soude',t:'b',pKa:null,f:'Na⁺ + HO⁻'}};
const S={sp:'hcl',k:0,flash:0};
const c=()=>0.1/10**S.k;
let ph=0,acc=1;
const pHn=()=>Chem.pHsol(c(),SP[S.sp].t,SP[S.sp].pKa);
const pts=sp=>C.api?C.api.notes().filter(n=>n[0]===SP[sp].n).map(n=>[-Math.log10(num(n[1])),num(n[2])]).filter(p=>isFinite(p[0])&&isFinite(p[1])):[];
const ce=x=>sci(x,2);
const C={id:'ph-dilution',kicker:'Terminale spécialité · Réactions acide-base',
title:'Labo : mesurer un pH, diluer une solution',
lead:'Mesure le pH de solutions d’acides et de bases, dilue-les par 10 et compare : un acide fort et un acide faible ne réagissent pas du tout pareil à la dilution.',
legend:'Chaque dilution : on prélève 10,0 mL à la pipette jaugée et on complète à 100,0 mL en fiole jaugée. Concentration apportée initiale : 0,10 mol/L.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Fiole jaugée, bécher et pH-mètre',svg:`
${Chem.meter(330,30,190,96,'dP','pH-mètre')}
<path d="M330 80h-60q-40 0-40 40v120" class="w" style="stroke-width:2"/><rect x="225" y="160" width="10" height="160" rx="3" class="dot"/>
${Chem.beaker(170,240,130,120,'bk')}
<g transform="translate(40,90)"><path d="M30 0v120l-28 70q-4 14 10 14h76q14 0 10-14l-28-70v-120" class="w" style="stroke-width:2.2"/><line x1="24" y1="40" x2="66" y2="40" class="w" style="stroke-width:1.5"/>
<path id="fl" d="M8 190l25-62h24l25 62q2 8-6 8h-62q-8 0-6-8z" style="fill:var(--mut);opacity:.2"/><text x="45" y="230" text-anchor="middle" class="mu">fiole 100 mL</text></g>
<text id="dC" x="235" y="385" text-anchor="middle" class="sm"></text>
<text id="dil" x="85" y="60" text-anchor="middle" class="sm"></text>`,
  init(s){this.s=s},update(dt){const s=this.s;acc+=dt;if(acc>.4){acc=0;ph=pHn()+Chem.noise(.01)}s.querySelector('#dP').textContent=fr(ph,2);
    s.querySelector('#dC').textContent=SP[S.sp].n+' · C = '+ce(c())+' mol/L';S.flash=Math.max(0,S.flash-dt);s.querySelector('#dil').textContent=S.flash>0?'dilution ×10…':''}},
meters:[{label:'Solution',fn:()=>SP[S.sp].n},{label:'Concentration apportée C',fn:()=>ce(c())+' mol/L'},{label:'pH',fn:()=>fr(ph,2)},{label:'[H₃O⁺] = 10<sup>−pH</sup>',fn:()=>sci(10**-ph,2)+' mol/L'}],
graph:{xl:'−log C',yl:'pH',xs:'−log C',ys:'pH',xr:()=>[0,6],yr:()=>[0,14],
  series:()=>{const s=[];for(const k in SP){const p=pts(k);if(p.length)s.push({pts:p,mode:'both',w:1.4,label:SP[k].n.split(' ')[0]+(SP[k].n.split(' ')[1]?' '+SP[k].n.split(' ')[1].slice(0,4)+'.':''),cursor:false})}if(!s.length)s.push({pts:[[0,NaN]]});return s},
  tools:[{id:'tFit',label:'Pente pour la solution choisie'}],
  info:()=>{if(!C.api.tool('tFit'))return'Chaque solution notée trace sa propre courbe.';const p=pts(S.sp);if(p.length<2)return'Note au moins deux dilutions de cette solution.';const f=linfit(p);return SP[S.sp].n+' : pente = '+fr(f.a,2)+' (une dilution par 10 fait varier le pH de '+fr(Math.abs(f.a),2)+')'}},
note:{cols:['Solution','C (mol/L)','pH'],label:'Noter le pH de cette solution',row:()=>[SP[S.sp].n,String(+c().toPrecision(3)).replace('.',','),fr(ph,2)],empty:'Note le pH de chaque solution à chaque dilution.'},
controls:[
 {legend:'Solution',items:[{type:'radio',id:'sp',value:'hcl',opts:Object.entries(SP).map(([k,v])=>[k,v.n+' ('+v.f+')'+(v.pKa?' · pK<sub>A</sub> = '+fr(v.pKa,2):'')]),on:v=>{S.sp=v;S.k=0;acc=1}}]},
 {legend:'Dilution',items:[{id:'bDil',label:'Diluer 10 fois',on:()=>{if(S.k>=5){C.api.readout('Solution déjà très diluée : recommence.');return}S.k++;S.flash=1;acc=1}},{id:'bRe',label:'Reprendre la solution à 0,10 mol/L',ghost:true,on:()=>{S.k=0;acc=1}},{type:'info',id:'iD',fn:()=>'Dilutions successives : '+S.k+' · facteur total '+(10**S.k).toLocaleString('fr-FR')}]},
 {legend:'Rappels',items:[{type:'html',html:'<p class="info">pH = −log([H₃O⁺] / c°) avec c° = 1 mol/L<br>[H₃O⁺] = c° × 10<sup>−pH</sup></p><p class="info">Taux d’avancement final d’un acide HA : τ = [H₃O⁺]<sub>f</sub> / C</p>'}]}],
idea:`<div class="card"><h3>Le pH</h3><p class="f">pH = −log([H₃O⁺]/c°)</p><p>Plus la solution est acide, plus [H₃O⁺] est grande et plus le pH est petit. À 25 °C, une solution neutre a un pH de 7.</p></div>
<div class="card"><h3>Acide fort, acide faible</h3><p>Un acide fort réagit totalement avec l’eau : [H₃O⁺] = C et pH = −log C.</p><p>Un acide faible ne réagit que partiellement : son pH est plus grand que −log C.</p></div>
<div class="card"><h3>Effet de la dilution</h3><p>Diluer 10 fois un acide fort augmente son pH d’une unité.</p><p>Pour un acide faible, le pH augmente d’environ 0,5 seulement : la dilution favorise sa dissociation.</p></div>`,
obs:['Pour l’acide chlorhydrique, chaque dilution par 10 ajoute exactement 1 au pH.','Pour l’acide éthanoïque à la même concentration, le pH est plus élevé : il est moins dissocié.','Pour les bases, le pH diminue à la dilution et tend vers 7.','Très dilué, un acide ne peut pas dépasser pH 7 : l’eau impose sa propre ionisation.'],
defis:[
 {q:'Mesure le pH de l’acide chlorhydrique à 0,10 mol/L.',u:'',a:1.00,tol:.03,h:'Choisis l’acide chlorhydrique, sans dilution, et lis le pH-mètre.'},
 {q:'Mesure le pH de l’acide éthanoïque à 0,10 mol/L.',u:'',a:2.88,tol:.02,h:'Même concentration, autre acide.'},
 {q:'Calcule le taux d’avancement final de la réaction de l’acide éthanoïque (0,10 mol/L) avec l’eau, en %.',u:'%',a:1.31,tol:.08,h:'τ = [H₃O⁺]<sub>f</sub> / C = 10<sup>−pH</sup> / 0,10.'},
 {q:'Pour l’acide éthanoïque, de combien le pH augmente-t-il quand on le dilue 10 fois ?',u:'',a:.5,tol:.1,h:'Note le pH à 0,10 puis à 0,010 mol/L, ou trace la courbe et active « Pente ».'},
 {q:'Quel est le pH de la soude à 1,0×10<sup>−2</sup> mol/L ?',u:'',a:12.0,tol:.01,h:'Choisis la soude et dilue une fois.'},
 {q:'L’ammoniac est une base…',ch:['forte, car son pH est supérieur à 7','faible, car son pH est inférieur à celui de la soude à la même concentration','neutre'],a:1,h:'Compare le pH de l’ammoniac et de la soude, tous deux à 0,10 mol/L.'}],
cr:{obj:'Ex. : distinguer acide fort et acide faible par des mesures de pH et des dilutions.',prot:'Étalonnage du pH-mètre, protocole de dilution (pipette jaugée 10 mL, fiole 100 mL), ordre des mesures.',exp:'Tableau pH = f(C) pour chaque solution, pente de pH = f(−log C), calcul de τ.',conc:'Conclure sur le caractère fort ou faible de chaque espèce.'}};
window.LABCFG=C;
}
