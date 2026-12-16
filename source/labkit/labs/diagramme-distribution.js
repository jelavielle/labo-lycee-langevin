{
const {fr,sig,num}=Lab;
const CP={bbt:{n:'Bleu de bromothymol (HInd / Ind⁻)',pK:7.1,a:'HInd',b:'Ind⁻'},ac:{n:'Acide éthanoïque (CH₃COOH / CH₃COO⁻)',pK:4.76,a:'CH₃COOH',b:'CH₃COO⁻'},nh:{n:'Ion ammonium (NH₄⁺ / NH₃)',pK:9.25,a:'NH₄⁺',b:'NH₃'}};
const PH=[];for(let p=4;p<=10.001;p+=.5)PH.push(+p.toFixed(1));
const S={i:6,cp:'bbt',gm:'A'};
const fb=(pH,pK=7.1)=>1/(1+10**(pK-pH));
const Ab=pH=>1.20*fb(pH)+0.02*(1-fb(pH));
let A=0,acc=1;
const pts=()=>C.api?C.api.notes().map(n=>[num(n[0]),num(n[1])]).filter(p=>isFinite(p[0])&&isFinite(p[1])).sort((a,b)=>a[0]-b[0]):[];
const tubes=PH.map((p,i)=>{const x=24+i*38.5,f=fb(p),c=Chem.mix([230,205,40],[40,80,200],f);return `<g data-i="${i}" style="cursor:pointer"><rect x="${x-17}" y="240" width="34" height="150" fill="transparent"/><path d="M${x-9} 262v80q0 10 9 10t9-10v-80" class="w" style="stroke-width:1.6"/><path d="M${x-7} 285v57q0 8 7 8t7-8v-57z" style="fill:rgb(${c})"/><text x="${x}" y="375" text-anchor="middle" class="mu" style="font-size:12px">${fr(p,1)}</text></g>`}).join('');
const C={id:'diagramme-distribution',kicker:'Terminale spécialité · Force des acides et des bases',
title:'Labo : diagramme de distribution et pK<sub>i</sub> du BBT',
lead:'Le bleu de bromothymol change de couleur selon le pH. En mesurant son absorbance dans des solutions tampons, retrouve son pK<sub>i</sub> et construis les diagrammes de distribution.',
legend:'Chaque tube contient la même quantité de BBT dans une solution tampon de pH connu (indiqué sous le tube). Clique sur un tube pour le placer dans le spectrophotomètre réglé à 615 nm. Couleurs de l’indicateur conservées.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Spectrophotomètre et série de tubes de BBT du jaune au bleu',svg:`${Chem.meter(60,30,220,96,'dA','absorbance à 615 nm')}${Chem.meter(310,30,170,96,'dP','pH du tampon')}
<rect x="210" y="150" width="120" height="70" rx="10" class="w" style="fill:var(--soft)"/><rect id="cv" x="258" y="160" width="24" height="52" style="fill:rgb(40,80,200)"/>
<rect x="6" y="236" width="528" height="160" rx="8" fill="none" style="stroke:var(--line)"/>${tubes}<rect id="sb" x="0" y="244" width="36" height="140" rx="6" fill="none" style="stroke:var(--ink);stroke-width:2.5"/>`,
  init(s){this.s=s;for(const g of s.querySelectorAll('[data-i]'))g.onclick=()=>{S.i=+g.dataset.i;acc=1;C.api.refresh()}},
  update(dt){const s=this.s,p=PH[S.i];acc+=dt;if(acc>.3){acc=0;A=Ab(p)+Chem.noise(.003)}s.querySelector('#dA').textContent=fr(A,3);s.querySelector('#dP').textContent=fr(p,1);
    s.querySelector('#cv').setAttribute('style','fill:rgb('+Chem.mix([230,205,40],[40,80,200],fb(p))+')');s.querySelector('#sb').setAttribute('x',24+S.i*38.5-18)}},
meters:[{label:'pH du tampon',fn:()=>fr(PH[S.i],1)},{label:'Absorbance A (615 nm)',fn:()=>fr(A,3)},{label:'Couleur observée',fn:()=>{const f=fb(PH[S.i]);return f<.2?'jaune':f>.8?'bleu':'vert'}},{label:'Points notés',fn:()=>String(pts().length)}],
graph:{get xl(){return 'pH'},get yl(){return S.gm==='A'?'A (615 nm)':'proportion (%)'},xs:'pH',get ys(){return S.gm==='A'?'A':'%'},xr:()=>[3,11],yr:()=>S.gm==='A'?[0,1.4]:[0,100],
  series:()=>{if(S.gm==='A'){const p=pts(),s=[{pts:p.length?p:[[4,NaN]],mode:'both',w:1.4}];if(C.api.tool('tHalf')&&p.length){const m=Math.max(...p.map(q=>q[1]));s.push({pts:[[3,m/2],[11,m/2]],dash:true,light:true,cursor:false,label:'A_max / 2'})}return s}
    const c=CP[S.cp],a=[],b=[];for(let x=3;x<=11.001;x+=.05){const f=fb(x,c.pK);a.push([x,100*(1-f)]);b.push([x,100*f])}return[{pts:a,label:c.a},{pts:b,light:true,label:c.b},{pts:[[c.pK,0],[c.pK,100]],dash:true,light:true,cursor:false,label:'pK = '+fr(c.pK,2)}]},
  tools:[{id:'tHalf',label:'Niveau A<sub>max</sub> / 2'}],info:()=>S.gm==='A'?'Note l’absorbance de chaque tube, puis cherche le pH où A = A<sub>max</sub>/2.'.replace(/<[^>]+>/g,''):'Courbe pleine : forme acide ; courbe grise : forme basique.'},
note:{cols:['pH','A'],label:'Noter l’absorbance de ce tube',row:()=>[fr(PH[S.i],1),fr(A,3)]},
controls:[
 {legend:'Graphique',items:[{type:'radio',id:'gm',value:'A',opts:[['A','Absorbance du BBT en fonction du pH'],['D','Diagramme de distribution']],on:v=>{S.gm=v;C.api.clearCur()}}]},
 {legend:'Diagramme de distribution',items:[{type:'radio',id:'cp',value:'bbt',opts:Object.entries(CP).map(([k,v])=>[k,v.n]),on:v=>{S.cp=v}}]},
 {legend:'Rappels',items:[{type:'html',html:'<p class="info">pH = pK<sub>A</sub> + log([A⁻]/[AH])</p><p class="info">À 615 nm, seule la forme basique Ind⁻ (bleue) absorbe : A est proportionnelle à [Ind⁻].</p>'}]}],
idea:`<div class="card"><h3>Constante d’acidité</h3><p class="f">K<sub>A</sub> = [A⁻][H₃O⁺] / ([AH] c°)</p><p class="f">pH = pK<sub>A</sub> + log([A⁻]/[AH])</p></div>
<div class="card"><h3>Domaines de prédominance</h3><p>pH &lt; pK<sub>A</sub> : la forme acide AH prédomine.</p><p>pH &gt; pK<sub>A</sub> : la forme basique A⁻ prédomine.</p><p>pH = pK<sub>A</sub> : [AH] = [A⁻], 50 % chacune.</p></div>
<div class="card"><h3>Diagramme de distribution</h3><p>Il représente le pourcentage de chaque forme en fonction du pH. Les deux courbes se croisent à pH = pK<sub>A</sub>.</p><p class="small">Pour un indicateur, la zone de virage est environ pK<sub>i</sub> ± 1.</p></div>`,
obs:['En milieu acide, le BBT est jaune et n’absorbe presque pas à 615 nm.','En milieu basique, il est bleu : l’absorbance atteint un palier.','La couleur verte correspond au mélange des deux formes, autour de pH 7.','Les trois diagrammes ont la même forme : seule la position du croisement change.'],
defis:[
 {q:'Note l’absorbance des 13 tubes et détermine le pK<sub>i</sub> du BBT.',u:'',a:7.1,tol:.025,h:'pK<sub>i</sub> est le pH pour lequel A = A<sub>max</sub>/2 : la moitié de l’indicateur est sous forme basique.'},
 {q:'À pH = 8,1, quel pourcentage de BBT est sous forme basique Ind⁻ ?',u:'%',a:90.9,tol:.02,h:'pH − pK<sub>i</sub> = 1, donc [Ind⁻]/[HInd] = 10. Quelle proportion cela représente-t-il ?'},
 {q:'Dans une solution de pH 7, quelle forme du couple de l’acide éthanoïque (pK<sub>A</sub> = 4,76) prédomine ?',ch:['CH₃COOH','CH₃COO⁻','Les deux à égalité'],a:1,h:'Compare pH et pK<sub>A</sub> = 4,76 ou regarde le diagramme de distribution.'},
 {q:'Quel pourcentage d’acide éthanoïque (pK<sub>A</sub> = 4,76) est sous forme CH₃COO⁻ à pH 3,76 ?',u:'%',a:9.1,tol:.04,h:'pH = pK<sub>A</sub> − 1 : [A⁻]/[AH] = 0,1.'},
 {q:'Pour un couple acide/base, à pH = pK<sub>A</sub>…',ch:['seule la forme acide est présente','les deux formes ont la même concentration','la solution est neutre'],a:1,h:'Regarde le croisement des courbes du diagramme de distribution.'}],
cr:{obj:'Ex. : déterminer le pKi du bleu de bromothymol par spectrophotométrie.',prot:'Préparation des solutions tampons, choix de λ = 615 nm, mesures.',exp:'Tableau A = f(pH), courbe, détermination de pKi, lien avec le diagramme de distribution.',conc:'Valeur de pKi et zone de virage ; utilisation comme indicateur coloré.'}};
window.LABCFG=C;
}
