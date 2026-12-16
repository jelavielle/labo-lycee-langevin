{
const {fr,sig,num,linfit}=Lab;
const SOL=[['Eau distillée',0],['S1',1],['S2',2],['S3',4],['S4',6],['S5',8],['S6',10],['S7',50],['X : sérum dilué 20 fois',7.7]];
const sigma=c=>{const cm=c*1e-3;return (126.45-89.1*Math.sqrt(cm))*cm+0.0015};/* mS/cm, c en mmol/L */
const S={sel:1};let sr=0,acc=0;
const solC=()=>SOL[S.sel][1];
const cal=()=>C.api?C.api.notes().filter(n=>/^S\d/.test(n[0])).map(n=>[num(n[1]),num(n[2])]).filter(p=>isFinite(p[0])&&isFinite(p[1])):[];
const calLin=()=>cal().filter(p=>p[0]<=10.0001);
const xS=()=>{const n=C.api?C.api.notes().filter(n=>/^X/.test(n[0])):[];return n.length?num(n[n.length-1][2]):null};
const bk=SOL.map((s,i)=>{const x=36+i*58;return `<g data-i="${i}" style="cursor:pointer"><rect x="${x-24}" y="240" width="48" height="150" fill="transparent"/><path d="M${x-20} 300v52q0 6 6 6h28q6 0 6-6v-52" class="w" style="stroke-width:2"/><path d="M${x-18} 318v34q0 4 4 4h28q4 0 4-4v-34z" style="fill:var(--mut);opacity:.25"/><text x="${x}" y="378" text-anchor="middle" class="mu">${s[0].split(' ')[0].replace('Eau','Eau')}</text></g>`}).join('');
const C={id:'conductimetrie',kicker:'Terminale spécialité · Méthodes d’analyse physique · Dosage par étalonnage',
title:'Labo : dosage conductimétrique du sérum physiologique',
lead:'Mesure la conductivité de solutions étalons de chlorure de sodium, vérifie la loi de Kohlrausch et ses limites, puis dose un sérum physiologique.',
legend:'Clique sur un bécher pour y plonger la cellule du conductimètre. Étalons de chlorure de sodium (Na⁺ + Cl⁻) en mmol/L, à 25 °C.',
scene:{viewBox:'0 0 540 400',ratio:'540/400',alt:'Conductimètre et série de béchers de solutions étalons',svg:`
<rect x="250" y="24" width="250" height="120" rx="12" class="w" style="fill:var(--soft)"/>
<rect x="270" y="42" width="210" height="60" rx="6" class="w" style="fill:var(--bg);stroke-width:1.5"/>
<text id="dS" x="466" y="84" text-anchor="end" style="fill:var(--ink);font:700 28px Arial,'Helvetica Neue',Helvetica,sans-serif">—</text>
<text x="270" y="128" class="mu">Conductimètre · 25 °C</text>
<path id="cable" d="" class="w" style="stroke-width:2"/><g id="cell"><rect x="-5" y="0" width="10" height="70" rx="3" class="dot"/><rect x="-8" y="62" width="16" height="16" rx="2" class="w" style="fill:var(--bg);stroke-width:1.5"/></g>
<rect x="8" y="236" width="520" height="160" rx="8" fill="none" style="stroke:var(--line)"/>${bk}`,
  init(s){for(const g of s.querySelectorAll('[data-i]'))g.onclick=()=>{S.sel=+g.dataset.i;C.api.refresh()};this.s=s;this.x=36+58},
  update(dt){const s=this.s,tx=36+S.sel*58;this.x+=(tx-this.x)*Math.min(1,dt*8);s.querySelector('#cell').setAttribute('transform',`translate(${this.x.toFixed(1)},262)`);
    s.querySelector('#cable').setAttribute('d',`M${this.x.toFixed(1)} 262 Q ${this.x.toFixed(1)} 200 300 144`);
    acc+=dt;const settle=Math.abs(tx-this.x)<1;if(acc>.3){acc=0;sr=settle?sigma(solC())*(1+Chem.noise(.003)):NaN}
    s.querySelector('#dS').textContent=isFinite(sr)?(sr<1?fr(sr*1000,0)+' µS/cm':fr(sr,3)+' mS/cm'):'…'}},
meters:[{label:'Solution',fn:()=>SOL[S.sel][0]},{label:'Concentration',fn:()=>S.sel===8?'inconnue':fr(solC(),0)+' mmol/L'},{label:'Conductivité σ',fn:()=>isFinite(sr)?sig(sr,3)+' mS/cm':'stabilisation…'},{label:'Température',fn:()=>'25,0 °C'}],
graph:{xl:'C (mmol/L)',yl:'σ (mS/cm)',xs:'C',xu:'mmol/L',ys:'σ',yu:'mS/cm',
  xr:()=>C.api.tool('tAll')?[0,52]:[0,11],yr:()=>C.api.tool('tAll')?[0,6]:[0,1.4],
  series:()=>{const all=C.api.tool('tAll'),p=all?cal():calLin(),s=[{pts:p.length?p:[[0,NaN]],mode:'dots'}];
    if(C.api.tool('tFit')&&calLin().length>=2){const f=linfit(calLin(),true),xm=all?52:11;s.push({pts:[[0,0],[xm,f.a*xm]],light:true,cursor:false,label:'σ = k × C'})}
    const x=xS();if(x!=null&&isFinite(x))s.push({pts:[[0,x],[all?52:11,x]],dash:true,light:true,cursor:false,label:'σ de X'});return s},
  tools:[{id:'tFit',label:'Modéliser σ = k × C (étalons ≤ 10 mmol/L)'},{id:'tAll',label:'Afficher S7 (50 mmol/L)'}],
  info:()=>{const p=calLin();if(!C.api.tool('tFit'))return p.length+' étalon(s) ≤ 10 mmol/L noté(s)';if(p.length<2)return'Note au moins deux étalons.';const f=linfit(p,true);return'σ = '+sig(f.a,3)+' × C   (k en mS·cm⁻¹·L·mmol⁻¹)   ;   R² = '+fr(f.r2,4)}},
note:{cols:['Solution','C (mmol/L)','σ (mS/cm)'],label:'Noter la conductivité de cette solution',row:()=>{if(!isFinite(sr))return'Attends que la mesure se stabilise.';return[SOL[S.sel][0].split(' ')[0],S.sel===8?'?':fr(solC(),0),sig(sr,3)]},empty:'Mesure les étalons du plus dilué au plus concentré, puis la solution X.'},
controls:[
 {legend:'Mesure',items:[{type:'info',id:'iS',fn:()=>'Cellule plongée dans : <b>'+SOL[S.sel][0]+'</b>'},{type:'html',html:'<p class="info">Clique sur un bécher du portoir pour y plonger la cellule. Attends la stabilisation avant de noter.</p>'}]},
 {legend:'Données',items:[{type:'html',html:'<p class="info">Sérum physiologique : solution de chlorure de sodium à 0,9 % en masse (étiquette).<br>X = sérum dilué 20 fois.<br>M(NaCl) = 58,4 g/mol</p>'}]},
 {legend:'Loi de Kohlrausch',items:[{type:'html',html:'<p class="info">σ = λ(Na⁺)[Na⁺] + λ(Cl⁻)[Cl⁻] = k × C</p><p class="info">Valable pour des solutions <b>diluées</b> (C ≲ 10 mmol/L).</p>'}]}],
idea:`<div class="card"><h3>La conductivité</h3><p>Une solution ionique conduit le courant grâce à ses ions. Le conductimètre mesure sa conductivité σ.</p><p class="small">L’eau distillée conduit très peu : σ ≈ quelques µS/cm.</p></div>
<div class="card"><h3>Loi de Kohlrausch</h3><p>Pour une solution diluée d’un seul soluté ionique :</p><p class="f">σ = k × C</p><p>La conductivité est proportionnelle à la concentration.</p></div>
<div class="card"><h3>Le dosage par étalonnage</h3><p>On trace σ = f(C) avec des étalons, on mesure σ de la solution inconnue et on lit (ou calcule) sa concentration.</p><p class="small">Une solution trop concentrée doit être diluée : la loi n’est plus vérifiée.</p></div>`,
obs:['Les étalons jusqu’à 10 mmol/L sont presque alignés avec l’origine.','S7 (50 mmol/L) est nettement sous la droite : la loi de Kohlrausch n’est plus valable.','C’est pour cela que le sérum (154 mmol/L) doit être dilué avant la mesure.','Rincer la cellule et aller du plus dilué au plus concentré limite les erreurs (ici, la simulation ne le pénalise pas).'],
defis:[
 {q:'Mesure les étalons S1 à S6 et donne le coefficient k de la droite σ = k × C.',u:'mS·cm⁻¹·L·mmol⁻¹',a:.1187,tol:.04,h:'Note S1 à S6, puis active la modélisation. k est la pente de la droite.'},
 {q:'Que constates-tu pour S7 (50 mmol/L) ?',ch:['Il est sur la droite','Il est nettement sous la droite : la loi n’est plus valable','Il est au-dessus de la droite'],a:1,h:'Note S7 et coche « Afficher S7 ».'},
 {q:'Détermine la concentration de la solution X.',u:'mmol/L',a:7.71,tol:.04,h:'Note σ de X puis C<sub>X</sub> = σ<sub>X</sub> / k, ou lis l’abscisse à l’intersection avec la droite.'},
 {q:'La solution X est le sérum dilué 20 fois. Déduis-en la concentration en quantité de matière de NaCl du sérum.',u:'mmol/L',a:154,tol:.04,h:'X est le sérum dilué 20 fois.'},
 {q:'Calcule la concentration en masse de NaCl du sérum (M(NaCl) = 58,5 g/mol), puis compare à l’étiquette (0,9 %).',u:'g/L',a:9.0,tol:.04,h:'C<sub>m</sub> = C × M. Attention : C en mol/L. L’étiquette indique 0,9 %, soit environ 9 g/L.'}],
cr:{obj:'Ex. : vérifier la teneur en NaCl d’un sérum physiologique par conductimétrie.',prot:'Préparation de la gamme étalon, dilution du sérum, ordre des mesures, précautions.',exp:'Tableau de mesures, droite d’étalonnage, k, C_X puis concentration du sérum, en mol/L et en g/L.',conc:'Comparer à l’étiquette, discuter la validité de Kohlrausch (point S7).'}};
window.LABCFG=C;
}
