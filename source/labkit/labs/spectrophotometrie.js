{
const {fr,sig,num,linfit}=Lab;
const SOL=[['Blanc (eau)',0],['S1',1],['S2',2],['S3',4],['S4',6],['S5',8],['S6',10],['X : sirop dilué 20 fois',5.6],['Sirop pur',112]];
const eps=l=>0.110*Math.exp(-(((l-638)/36)**2))+0.018*Math.exp(-(((l-410)/30)**2));
const S={sel:1,lam:500,blank:null,spec:[],specName:'',mode:'spec'};
const Atrue=(c,l)=>eps(l)*c+(0.045+0.00002*(l-400));
const meas=(c,l)=>{const base=S.blank===l?Atrue(0,l):0;const A=Atrue(c,l)-base;return -Math.log10(10**-A+0.002)};
let Ar=0,acc=0;
const solC=()=>SOL[S.sel][1];
const tint=c=>Math.min(.92,c/12);
const cal=()=>C.api?C.api.notes().filter(n=>/^S\d/.test(n[0])).map(n=>[num(n[1]),num(n[3])]).filter(p=>isFinite(p[0])&&isFinite(p[1])):[];
const xA=()=>{const n=C.api?C.api.notes().filter(n=>/^X/.test(n[0])):[];return n.length?num(n[n.length-1][3]):null};
const tubes=SOL.map((s,i)=>{const x=36+i*56;return `<g data-i="${i}" style="cursor:pointer"><rect x="${x-20}" y="250" width="40" height="120" fill="transparent"/><path d="M${x-12} 262v90q0 12 12 12t12-12v-90" class="w" style="stroke-width:2"/><path class="tl" d="M${x-10} 290v62q0 10 10 10t10-10v-62z" style="fill:rgba(30,80,200,${tint(s[1])})"/><text x="${x}" y="388" text-anchor="middle" class="mu tlab">${s[0].split(' ')[0].replace('Blanc','Blanc').replace('Sirop','Sirop')}</text></g>`}).join('');
const C={id:'spectrophotometrie',kicker:'Terminale spécialité · Méthodes d’analyse physique · Dosage par étalonnage',
title:'Labo : dosage spectrophotométrique du colorant E131',
lead:'Trace le spectre du colorant bleu d’un sirop de menthe, choisis la bonne longueur d’onde, réalise une gamme étalon et déduis-en la concentration du sirop.',
legend:'Clique sur un tube pour le placer dans le spectrophotomètre. Gamme étalon de colorant E131 (bleu patenté V) en µmol/L. La couleur bleue des solutions est conservée : c’est elle que l’on mesure.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Spectrophotomètre et portoir de tubes à essais contenant la gamme étalon',svg:`
<rect x="70" y="24" width="400" height="180" rx="12" class="w" style="fill:var(--soft)"/>
<rect x="96" y="46" width="200" height="76" rx="6" class="w" style="fill:var(--bg);stroke-width:1.5"/>
<text id="dA" x="284" y="82" text-anchor="end" style="fill:var(--ink);font:700 30px Arial,'Helvetica Neue',Helvetica,sans-serif">A = —</text>
<text id="dL" x="284" y="110" text-anchor="end" class="mu">λ = — nm</text>
<text x="110" y="148" class="mu">Spectrophotomètre</text>
<rect x="340" y="54" width="90" height="110" rx="6" class="w" style="fill:var(--bg);stroke-width:1.5"/>
<line x1="320" y1="120" x2="450" y2="120" style="stroke:var(--mut);stroke-width:3;stroke-dasharray:6 4"/>
<rect x="370" y="76" width="30" height="70" class="w" style="fill:var(--bg);stroke-width:2"/><rect id="cuv" x="372" y="92" width="26" height="52" style="fill:rgba(30,80,200,0)"/>
<text id="dS" x="385" y="186" text-anchor="middle" class="sm">—</text>
<text x="300" y="150" class="mu" id="dB"></text>
<rect x="8" y="240" width="520" height="160" rx="8" fill="none" style="stroke:var(--line)"/>${tubes}<rect id="selbox" x="0" y="246" width="48" height="150" rx="6" fill="none" style="stroke:var(--ink);stroke-width:2.5"/>`,
  init(s){for(const g of s.querySelectorAll('[data-i]'))g.onclick=()=>{S.sel=+g.dataset.i;C.api.refresh()};this.s=s},
  update(dt){const s=this.s,c=solC();acc+=dt;if(acc>.25){acc=0;Ar=meas(c,S.lam)+Chem.noise(.002)}
    s.querySelector('#dA').textContent='A = '+(Ar>2.5?'> 2,5':fr(Ar,3));s.querySelector('#dL').textContent='λ = '+S.lam+' nm';
    s.querySelector('#cuv').setAttribute('style','fill:rgba(30,80,200,'+tint(c)+')');s.querySelector('#dS').textContent=SOL[S.sel][0].split(' ')[0];
    s.querySelector('#selbox').setAttribute('x',36+S.sel*56-24);s.querySelector('#dB').textContent=S.blank===S.lam?'blanc fait':'blanc à faire'}},
meters:[{label:'Solution dans la cuve',fn:()=>SOL[S.sel][0]},{label:'Concentration',fn:()=>S.sel===7||S.sel===8?'inconnue':fr(solC(),0)+' µmol/L'},{label:'Longueur d’onde',fn:()=>S.lam+' nm'},{label:'Absorbance A',fn:()=>Ar>2.5?'> 2,5':fr(Ar,3)}],
graph:{get xl(){return S.mode==='spec'?'λ (nm)':'C (µmol/L)'},yl:'A',get xs(){return S.mode==='spec'?'λ':'C'},get xu(){return S.mode==='spec'?'nm':'µmol/L'},ys:'A',
  xr:()=>S.mode==='spec'?[400,750]:null,yr:()=>S.mode==='spec'?null:null,
  series:()=>{if(S.mode==='spec')return[{pts:S.spec.length?S.spec:[[400,NaN]],label:S.specName}];const p=cal(),s=[{pts:p.length?p:[[0,NaN]],mode:'dots'}];
    if(C.api.tool('tFit')&&p.length>=2){const f=linfit(p,true),xm=Math.max(...p.map(q=>q[0]))*1.1;s.push({pts:[[0,0],[xm,f.a*xm]],light:true,cursor:false})}
    const a=xA();if(a!=null&&isFinite(a)){const xm=Math.max(10,...p.map(q=>q[0]))*1.1;s.push({pts:[[0,a],[xm,a]],dash:true,light:true,cursor:false,label:'A de X'})}return s},
  tools:[{id:'tFit',label:'Modéliser A = k × C (étalonnage)'}],
  info:()=>{if(S.mode==='spec')return S.spec.length?'Spectre de '+S.specName+' : place le curseur sur le maximum.':'Choisis une solution colorée et clique sur « Tracer le spectre ».';const p=cal();if(!C.api.tool('tFit'))return p.length+' point(s) d’étalonnage';if(p.length<2)return'Note au moins deux étalons.';const f=linfit(p,true);return'A = '+sig(f.a,3)+' × C   (k en L/µmol)   ;   R² = '+fr(f.r2,4)}},
note:{cols:['Solution','C (µmol/L)','λ (nm)','A'],label:'Noter l’absorbance de cette solution',row:()=>{if(S.sel===0)return'Inutile de noter le blanc : il sert à régler le zéro.';if(S.blank!==S.lam)return'Fais d’abord le blanc à cette longueur d’onde.';if(Ar>2.5)return'Absorbance hors de la plage de mesure : la solution est trop concentrée.';
  return[SOL[S.sel][0].split(' ')[0],S.sel>=7?'?':fr(solC(),0),String(S.lam),fr(Ar,3)]},empty:'Mesure les étalons S1 à S6 puis la solution X, à la même longueur d’onde.'},
controls:[
 {legend:'Spectrophotomètre',items:[{type:'slider',id:'sL',label:'Longueur d’onde λ',min:400,max:750,step:1,value:500,fmt:v=>v+' nm',on:v=>{S.lam=v}},
   {id:'bBlank',label:'Faire le blanc (cuve d’eau)',on:()=>{S.blank=S.lam;S.sel=0;C.api.readout('Blanc fait à '+S.lam+' nm : l’absorbance de la cuve et de l’eau est retirée.')}},
   {type:'info',id:'iBl',fn:()=>S.blank===S.lam?'Blanc réalisé à cette longueur d’onde.':'<b>Le blanc n’est pas fait à cette longueur d’onde.</b>'}]},
 {legend:'Graphique',items:[{type:'radio',id:'gm',value:'spec',opts:[['spec','Spectre A = f(λ)'],['cal','Droite d’étalonnage A = f(C)']],on:v=>{S.mode=v;C.api.clearCur()}},
   {id:'bSpec',label:'Tracer le spectre de la solution',on:()=>{const c=solC();S.spec=[];for(let l=400;l<=750;l+=2)S.spec.push([l,Math.min(2.6,eps(l)*c+Chem.noise(.002))]);S.specName=SOL[S.sel][0].split(' ')[0];S.mode='spec';document.querySelector('input[name=gm][value=spec]').checked=true}}]},
 {legend:'Données',items:[{type:'html',html:'<p class="info">Cuve de largeur ℓ = 1,00 cm.<br>Sirop : solution X = sirop dilué 20 fois.<br>M(E131) = 1159 g/mol.</p><p class="info">Loi de Beer-Lambert : A = ε × ℓ × C, valable pour des solutions diluées.</p>'}]}],
idea:`<div class="card"><h3>L’absorbance</h3><p>Une solution colorée absorbe une partie de la lumière. Le spectre A = f(λ) montre quelles longueurs d’onde sont absorbées.</p><p class="small">Une solution bleue absorbe surtout dans le rouge-orangé (couleur complémentaire).</p></div>
<div class="card"><h3>Loi de Beer-Lambert</h3><p class="f">A = ε × ℓ × C = k × C</p><p>On travaille à λ<sub>max</sub>, là où l’absorbance est la plus grande : la mesure est la plus sensible.</p><p class="small">Le blanc retire l’absorbance de la cuve et du solvant.</p></div>
<div class="card"><h3>Le dosage par étalonnage</h3><p>On mesure A pour des solutions de concentrations connues, on trace A = f(C), puis on reporte l’absorbance de la solution inconnue.</p><p class="small">Si A est trop grande, on dilue la solution : la loi n’est plus valable.</p></div>`,
obs:['Sans blanc, toutes les absorbances sont décalées d’environ 0,05 : la droite ne passe plus par l’origine.','Changer de longueur d’onde impose de refaire le blanc.','Le sirop pur sature l’appareil : il faut le diluer avant la mesure.','À λ = 500 nm, les étalons absorbent peu : la droite est très peu pentue et la mesure imprécise.'],
defis:[
 {q:'Trace le spectre de S6 et détermine la longueur d’onde du maximum d’absorption λ<sub>max</sub>.',u:'nm',a:638,tol:.012,h:'Choisis S6, clique sur « Tracer le spectre », puis place le curseur sur le sommet de la courbe.'},
 {q:'À quoi sert le blanc ?',ch:['À étalonner la concentration','À retirer l’absorbance de la cuve et du solvant','À choisir la longueur d’onde'],a:1,h:'Mesure S3 sans blanc puis avec blanc : de combien l’absorbance change-t-elle ?'},
 {q:'Réalise l’étalonnage à λ<sub>max</sub> et donne le coefficient k de la droite A = k × C.',u:'L/µmol',a:.110,tol:.05,h:'Fais le blanc à 638 nm, note S1 à S6, passe en mode « Droite d’étalonnage » et active la modélisation.'},
 {q:'Détermine la concentration de la solution X.',u:'µmol/L',a:5.6,tol:.05,h:'Note l’absorbance de X à la même longueur d’onde, puis C<sub>X</sub> = A<sub>X</sub> / k (ou lecture graphique).'},
 {q:'La solution X est le sirop dilué 20 fois. Déduis-en la concentration en quantité de matière de E131 dans le sirop.',u:'µmol/L',a:112,tol:.05,h:'X est le sirop dilué 20 fois.'},
 {q:'Calcule la concentration en masse de E131 dans le sirop (M = 1 159 g/mol).',u:'mg/L',a:130,tol:.06,h:'C<sub>m</sub> = C × M, avec C en mol/L et M = 1159 g/mol. Convertis en mg/L.'}],
cr:{obj:'Ex. : déterminer la concentration en colorant E131 d’un sirop de menthe.',prot:'Choix de λ, rôle du blanc, préparation de la gamme étalon, dilution du sirop.',exp:'Spectre et λmax, tableau de mesures, droite d’étalonnage et coefficient k, calcul de C_X puis du sirop.',conc:'Résultat final avec son unité, validité de Beer-Lambert, sources d’erreur.'}};
window.LABCFG=C;
}
