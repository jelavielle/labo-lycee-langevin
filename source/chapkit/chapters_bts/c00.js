{
/* BTS Ciel · Chapitre 0 · Unités, formules littérales et applications numériques */
//@include btskit.js
const D=MG.D,box=MG.box;
function base(p){const L=[['longueur','mètre','m'],['masse','kilogramme','kg'],['temps','seconde','s'],['intensité électrique','ampère','A'],['température','kelvin','K'],['quantité de matière','mole','mol'],['intensité lumineuse','candela','cd']];let s=T(300,34,'les 7 unités de base du Système international',{s:16,b:1});
  L.forEach(([g,u,sy],i)=>{if(p<i*.1)return;const y=52+i*46;s+=`<rect x="70" y="${y}" width="460" height="38" rx="10" style="fill:${i===3?'var(--acc-soft)':i%2?'var(--soft)':'var(--card)'};stroke:var(--line)"/>`+T(90,y+25,g,{s:15,b:1,a:'start'})+T(380,y+25,u,{s:15,a:'start'})+T(510,y+25,sy,{s:16,b:1,a:'end',c:AI})});return s}
function prefixes(p){const L=[['G','giga','10⁹'],['M','méga','10⁶'],['k','kilo','10³'],['m','milli','10⁻³'],['µ','micro','10⁻⁶'],['n','nano','10⁻⁹'],['p','pico','10⁻¹²']];let s='';L.forEach(([a,b,c],i)=>{if(p<i*.1)return;const y=30+i*50;s+=`<rect x="120" y="${y}" width="360" height="42" rx="10" style="fill:${i%2?'var(--soft)':'var(--acc-soft)'}"/>`+T(160,y+28,a,{s:22,b:1,c:AI})+T(240,y+28,b,{s:16,a:'start'})+T(460,y+28,c,{s:18,b:1,a:'end'})});
  if(p>.85)s+=T(300,400,'4,7 kΩ = 4,7×10³ Ω   ;   220 nF = 2,20×10⁻⁷ F',{s:16,b:1,c:AI});return s}
function cs(p){const L=[['0,00470','3 CS','les zéros de gauche ne comptent pas'],['4,70','3 CS','le zéro de droite compte'],['4,700×10³','4 CS','la notation scientifique lève l’ambiguïté'],['4700','2, 3 ou 4 ?','ambigu : préférer 4,7×10³']];let s=T(300,40,'compter les chiffres significatifs (CS)',{s:17,b:1});L.forEach(([a,b,c],i)=>{if(p<.1+i*.2)return;const y=70+i*80;s+=`<rect x="40" y="${y}" width="520" height="64" rx="12" style="fill:var(--soft)"/>`+T(70,y+30,a,{s:22,b:1,a:'start'})+T(530,y+30,b,{s:16,b:1,a:'end',c:AI})+T(70,y+54,c,{s:13,a:'start',c:MUT})});return s}
function chaineAN(p,R=4.7,C=220){return D([{p:['τ = R × C'],n:'formule littérale d’abord'},{p:['τ = 4,7×10³ × 220×10⁻⁹'],n:'valeurs en unités SI'},{p:['τ = 1,034×10⁻³ s'],n:'calculatrice'},{p:[box('τ = 1,0 ms',ACC)],n:'2 CS, comme la donnée la moins précise'}],{fs:22,x:40})(p)}
const SL=[
 {title:'Grandeur, valeur, unité',dur:11,html:`<p>Une <b>grandeur</b> physique (tension, intensité, durée…) s’exprime par une <b>valeur numérique</b> suivie d’une <b>unité</b> :</p><p class="f">U = 3,3 V</p><p>Une valeur sans unité n’a pas de sens physique.</p>`,frame:D([{p:['U = 3,3 V']},{p:['grandeur = valeur × unité'],n:'on écrit toujours l’unité'},{p:['I = 20 mA = 2,0×10⁻² A']}],{fs:24,x:50})},
 {title:'Les unités de base du SI',dur:12,html:`<p>Le <b>Système international</b> repose sur 7 unités de base. En électricité, l’unité de base est l’<b>ampère</b> : le volt, l’ohm ou le watt en dérivent.</p>`,frame:base},
 {title:'Les unités dérivées',dur:14,html:`<p>Une unité dérivée s’exprime à partir des unités de base grâce à une relation entre grandeurs.</p><p><b>Méthode :</b> partir d’une formule connue (P = U × I, E = m v² ÷ 2, P = E ÷ Δt) et remplacer chaque grandeur par son unité.</p>`,frame:D([{p:['P = ',{f:['E','Δt']},' ⇒ 1 W = 1 kg·m²·s⁻³'],n:'E en J = kg·m²·s⁻²'},{p:['P = U × I ⇒ 1 V = ',{f:['1 W','1 A']}]},{p:[box('1 V = 1 kg·m²·s⁻³·A⁻¹',ACC)]},{p:['1 Ω = 1 V·A⁻¹'],n:'loi d’Ohm'}],{fs:20,x:30})},
 {title:'Multiples et sous-multiples',dur:12,html:`<p>Les préfixes évitent d’écrire des puissances de dix : 1 kΩ = 10³ Ω, 1 µF = 10⁻⁶ F.</p><p>Dans une application numérique, on <b>convertit d’abord en unités SI</b>.</p>`,frame:prefixes},
 {title:'La notation scientifique',dur:11,html:`<p>Un nombre s’écrit a × 10ⁿ avec 1 ≤ a < 10 et n entier.</p><p>Rappels : 10ᵃ × 10ᵇ = 10ᵃ⁺ᵇ ; 10ᵃ ÷ 10ᵇ = 10ᵃ⁻ᵇ ; (10ᵃ)ᵇ = 10ᵃᵇ.</p>`,frame:D([{p:['0,000 220 F = 2,20×10⁻⁴ F']},{p:['47 000 Ω = 4,7×10⁴ Ω']},{p:['10³ × 10⁻⁹ = 10⁻⁶']},{p:[{f:['10⁻³','10⁻⁶']},' = 10³']}],{fs:22,x:50})},
 {title:'Les chiffres significatifs',dur:13,html:`<p><b>Règle des zéros :</b> les zéros à gauche du premier chiffre non nul ne sont pas significatifs ; ceux de droite le sont.</p><p>Le nombre de CS traduit la précision de la mesure.</p>`,frame:cs},
 {title:'Isoler la grandeur cherchée',dur:13,html:`<p>On isole la grandeur <b>avant</b> de remplacer par des valeurs. Techniques : ajouter ou retrancher le même terme des deux côtés ; multiplier ou diviser les deux membres ; produit en croix.</p>`,frame:D([{p:['U_{S} = E × ',{f:['R₂','R₁ + R₂']}]},{p:['U_{S} (R₁ + R₂) = E R₂'],n:'× (R₁ + R₂)'},{p:['U_{S} R₁ = (E − U_{S}) R₂'],n:'on regroupe les R₂'},{p:[box('R₂ = U_S R₁ / (E − U_S)',ACC)]}],{fs:20,x:30})},
 {title:'Rédiger une application numérique',dur:14,html:`<p><b>Méthode :</b> 1. formule littérale ; 2. valeurs en unités SI ; 3. calcul ; 4. résultat avec <b>autant de CS que la donnée la moins précise</b>, et son unité.</p>`,frame:chaineAN}];

const PF=[['k',3],['M',6],['m',-3],['µ',-6],['n',-9],['p',-12]];
const EXO={vars:()=>{const p=PICK(PF);return{p,v:PICK([2.2,4.7,6.8,15,33,47,220,470])}},stages:[
 {title:'Convertir',kind:'num',html:v=>`<p>Un composant porte l’indication ${fr(v.v,1).replace(',0','')} ${v.p[0]}Ω.</p>`,q:'Valeur en Ω (notation scientifique acceptée) ?',u:'Ω',a:v=>v.v*10**v.p[1],tol:.01,hints:['k = 10³, M = 10⁶, m = 10⁻³, µ = 10⁻⁶, n = 10⁻⁹, p = 10⁻¹².'],frame:prefixes},
 {title:'Chiffres significatifs',kind:'num',html:`<p>Combien de chiffres significatifs compte 0,004 70 ?</p>`,q:'Nombre de CS ?',a:3,tol:.001,hints:['Les zéros de gauche ne comptent pas ; celui de droite compte.'],frame:cs},
 {title:'Unité dérivée',kind:'choice',html:`<p>On sait que P = U × I et que 1 W = 1 kg·m²·s⁻³.</p>`,q:'Le volt s’écrit en unités de base :',opts:['kg·m²·s⁻³·A⁻¹','kg·m²·s⁻²','kg·m·s⁻²·A','A·s'],a:0,why:[,'C’est le joule.','Ce n’est pas cohérent avec U = P / I.','C’est le coulomb.'],hints:['U = P / I.'],frame:p=>base(1)},
 {title:'Application numérique',kind:'num',html:`<p>R = 4,7 kΩ ; C = 220 nF. Calculer τ = R × C.</p>`,q:'τ (en ms) ?',u:'ms',a:4.7e3*220e-9*1e3,tol:.03,hints:['Convertis en unités SI, calcule, puis exprime en ms.'],frame:p=>chaineAN(p)},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Utiliser les unités SI et leurs préfixes.</li><li>Écrire en notation scientifique avec le bon nombre de CS.</li><li>Isoler une grandeur et rédiger une application numérique.</li></ul></div>`,frame:p=>chaineAN(1)}]};

/* paillasse : lire des composants et faire l’AN */
const DEF={title:'Lire une nomenclature de composants',kick:'Paillasse virtuelle : unités et applications numériques',
mission(){return{R:PICK([[1.5,'k',3],[4.7,'k',3],[22,'k',3],[100,'k',3],[1,'M',6]]),C:PICK([[10,'n',-9],[47,'n',-9],[220,'n',-9],[1,'µ',-6],[4.7,'µ',-6]])}},
objs(){return[]},
init(){return{ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> la nomenclature d’une carte indique R = <b>${fr(M.R[0],1).replace(',0','')} ${M.R[1]}Ω</b> et C = <b>${fr(M.C[0],1).replace(',0','')} ${M.C[1]}F</b> pour un filtre RC.</p><ol><li>Convertis R et C en unités SI.</li><li>Calcule τ = R × C (en s).</li><li>Calcule f<sub>c</sub> = 1 ÷ (2π τ) (en Hz) et écris-la avec 2 chiffres significatifs.</li></ol><p class="small">Les réponses s’écrivent aussi 4,7e3 ou 4,7×10^3.</p>`,
draw(S,M){const R=M.R[0]*10**M.R[2],C=M.C[0]*10**M.C[2],tau=R*C;let s=BK.board(30,40,540,220)+BK.R(220,150,fr(M.R[0],1).replace(',0','')+' '+M.R[1]+'Ω')+BK.wire([[100,150],[190,150]])+BK.wire([[250,150],[380,150],[380,175]])+BK.C(380,205,fr(M.C[0],1).replace(',0','')+' '+M.C[1]+'F',true)+BK.wire([[380,235],[380,250],[100,250]]);
  s+=`<rect x="30" y="290" width="540" height="110" rx="12" style="fill:var(--soft)"/>`;const L=[['R',S.ans.R?sci(R)+' Ω':'?'],['C',S.ans.C?sci(C)+' F':'?'],['τ',S.ans.t?sci(tau)+' s':'?'],['f_{c}',S.ans.f?sci(1/(2*Math.PI*tau),2)+' Hz':'?']];L.forEach(([a,b],i)=>{s+=T(60+(i%2)*270,330+Math.floor(i/2)*40,a+' = '+b,{s:17,b:1,a:'start',c:b==='?'?MUT:AI})});return s},
controls(){return[{label:'Conversions',items:[{inp:'R',ph:'R =',u:'Ω',w:110},{inp:'C',ph:'C =',u:'F',w:110},{t:'Vérifier',a:'conv'}]},{label:'Applications numériques',items:[{inp:'t',ph:'τ =',u:'s',w:110},{inp:'f',ph:'f_c =',u:'Hz',w:110},{t:'Vérifier',a:'an'}]}]},
act(a,S,M,E){const R=M.R[0]*10**M.R[2],C=M.C[0]*10**M.C[2],tau=R*C,fc=1/(2*Math.PI*tau);
  if(a==='conv'){const r=E.inp('R'),c=E.inp('C');S.ans.R=E.cmp(r,R,Math.abs(r-R)<=.01*R);S.ans.C=E.cmp(c,C,Math.abs(c-C)<=.01*C);if(!S.ans.R)return E.err('k = 10³, M = 10⁶ : R = valeur × 10^n.','R');if(!S.ans.C)return E.err('m = 10⁻³, µ = 10⁻⁶, n = 10⁻⁹.','C');return E.ok('Conversions correctes.')}
  if(a==='an'){if(!S.ans.R||!S.ans.C)return E.err('Commence par les conversions.','conv');const t=E.inp('t'),f=E.inp('f');S.ans.t=E.cmp(t,tau,Math.abs(t-tau)<=.02*tau);if(!S.ans.t)return E.err('τ = R × C, avec R en Ω et C en F : le résultat est en secondes.','t');const f2=+fc.toPrecision(2);S.ans.f=E.cmp(f,fc,Math.abs(f-f2)<=1e-9*fc+.006*f2);if(!S.ans.f)return E.err('f_c = 1 / (2π τ), arrondie à 2 chiffres significatifs.','f');return E.ok('Exact : τ = '+sci(tau)+' s et f_c = '+sci(f2,2)+' Hz.')}},
hint(S,M){return 'Exemple : 4,7 kΩ = 4,7×10³ Ω ; 220 nF = 220×10⁻⁹ F = 2,20×10⁻⁷ F.'},
bilan(S,M){return{items:[[!!(S.ans.R&&S.ans.C),'Conversions en unités SI',''],[!!S.ans.t,'τ calculé',''],[!!S.ans.f,'f_c avec 2 CS','']],html:'<p class="small">Erreur classique : oublier de convertir les nF ou les kΩ avant le calcul.</p>'}},
demo:[['f',(S,M,B)=>{const R=M.R[0]*10**M.R[2],C=M.C[0]*10**M.C[2],tau=R*C;B.input('R',String(R).replace('.',','));B.input('C',C.toExponential(3).replace('.',','));B.act('conv');B.input('t',tau.toExponential(4).replace('.',','));B.input('f',(+(1/(2*Math.PI*tau)).toPrecision(2)).toExponential(1).replace('.',','));B.act('an')}]]};

window.CHAP={num:0,level:'bts',drill:'bts-c00',chip:'0',theme:'mouvement',themeName:'BTS Ciel',title:'Unités, formules littérales et applications numériques',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
{/* paillasse ajoutée : code couleur des résistances */
//@include tpkit.js
const CC=[['noir','#111'],['marron','#7b4a2a'],['rouge','#d22'],['orange','#f08a1c'],['jaune','#f2d21b'],['vert','#2a9a3c'],['bleu','#2554c7'],['violet','#7a3bb8'],['gris','#888'],['blanc','#f4f4f4']];
const E12=[10,12,15,18,22,27,33,39,47,56,68,82];
ADD('codecouleur','Code couleur des résistances',{title:'Lire le code couleur d’une résistance',kick:'Paillasse virtuelle : résistances et ohmmètre',
mission(){return{L:[0,1,2].map(()=>({v:PICK(E12),e:PICK([1,2,3,4]),t:PICK([5,10])}))}},init(){return{k:0}},
missionHTML:()=>`<p><b>Mission :</b> lis la valeur de trois résistances avec le code couleur (2 chiffres, multiplicateur, tolérance), puis vérifie que la mesure à l’ohmmètre est dans la tolérance.</p><table class="t">${CC.map((c,i)=>`<tr><td><span style="display:inline-block;width:14px;height:14px;background:${c[1]};border:1px solid #999"></span> ${c[0]}</td><td>${i}</td></tr>`).join('')}<tr><td>or / argent</td><td>± 5 % / ± 10 %</td></tr></table>`,
objs(){return[]},
draw(S,M){if(S.k>2)return T(300,200,'Les trois résistances sont lues.',{s:18,b:1});const r=M.L[S.k],d=String(r.v);const b=[+d[0],+d[1],r.e];let s=`<line x1="80" y1="180" x2="520" y2="180" style="stroke:#999;stroke-width:4"/><rect x="180" y="140" width="240" height="80" rx="30" style="fill:#e8d7b0;stroke:var(--ink)"/>`;
 b.forEach((c,i)=>s+=`<rect x="${215+i*35}" y="141" width="18" height="78" style="fill:${CC[c][1]}"/>`);s+=`<rect x="370" y="141" width="18" height="78" style="fill:${r.t===5?'#d4af37':'#c0c0c0'}"/>`;
 return s+T(300,280,'ohmmètre : '+fr(r.v*10**r.e*(1+(S.k%2?.012:-.018)),0)+' Ω',{s:15,b:1})},
controls(){return[{label:'Valeur',items:[{inp:'R',ph:'R =',u:'Ω'},{t:'Valider',a:'ok'}]}]},
act(a,S,M,E){if(S.k>2)return E.say('Terminé.');const r=M.L[S.k],R=r.v*10**r.e,x=E.inp('R');if(!E.cmp(x,R,Math.abs(x-R)<1e-6*R+.5))return E.err('Deux chiffres significatifs, puis × 10 puissance (3e anneau).','R');S.k++;return E.ok('R = '+fr(R,0)+' Ω ± '+r.t+' % : la mesure est bien dans la tolérance.')},
hint(){return 'Exemple : jaune, violet, rouge = 47 × 10² = 4 700 Ω.'},
bilan(S,M,E){return{items:[[S.k>2,'Trois valeurs lues'],[!E.has('R'),'Sans erreur']]}},
demo:[0,1,2].map(i=>[['i','R',(S,M)=>String(M.L[i].v*10**M.L[i].e)],['a','ok']]).flat()});
}
