{
/* BTS Ciel · Chapitre 9 · Systèmes comportant un ALI (plan C9 de Dje) */
//@include btskit.js
//@use G5 chapters_bts_src/sig05.js
const D=MG.D,box=MG.box;const F=i=>STL.sl(G5,'cours',i)[0].frame;
function desc(p){let s=`<path d="M220 120L220 300L380 210z" style="fill:var(--card);stroke:${INK};stroke-width:2.5"/>`+T(238,175,'−',{s:22,b:1})+T(238,262,'+',{s:22,b:1})+BK.wire([[120,170],[220,170]])+BK.wire([[120,250],[220,250]])+BK.wire([[380,210],[480,210]]);
  s+=T(110,175,'v⁻',{s:16,b:1,a:'end'})+T(110,255,'v⁺',{s:16,b:1,a:'end'})+T(490,215,'s',{s:16,b:1,a:'start'});if(p>.3)s+=BK.wire([[300,90],[300,165]])+T(300,80,'+V_{CC}',{s:14,b:1})+BK.wire([[300,255],[300,330]])+T(300,350,'−V_{CC}',{s:14,b:1});
  if(p>.55)s+=T(560,120,'ε = v⁺ − v⁻',{s:16,b:1,a:'end',c:AI});if(p>.75)s+=T(300,395,'ALI idéal : i⁺ = i⁻ = 0 ; en régime linéaire ε = 0',{s:15,b:1,c:AI});return s}
function somm(p,R1=10,R2=20,R=10){let s=`<path d="M300 150L300 290L420 220z" style="fill:var(--card);stroke:${INK};stroke-width:2.5"/>`+T(315,190,'−',{s:20,b:1})+T(315,262,'+',{s:20,b:1});
  s+=BK.wire([[60,130],[110,130]])+BK.R(140,130,'R₁ = '+R1+' kΩ')+BK.wire([[170,130],[240,130],[240,185],[300,185]]);s+=BK.wire([[60,230],[110,230]])+BK.R(140,230,'R₂ = '+R2+' kΩ')+BK.wire([[170,230],[240,230],[240,185]])+BK.dot(240,185);
  s+=BK.wire([[240,185],[240,80],[320,80]])+BK.R(350,80,'R = '+R+' kΩ')+BK.wire([[380,80],[460,80],[460,220]])+BK.wire([[420,220],[520,220]])+BK.dot(460,220)+BK.wire([[300,255],[280,255],[280,275]])+BK.gnd(280,275);
  s+=T(52,135,'e₁',{s:16,b:1,a:'end'})+T(52,235,'e₂',{s:16,b:1,a:'end'})+T(530,225,'s',{s:16,b:1,a:'start'});if(p>.5)s+=T(300,350,'s = −R × (e₁ ÷ R₁ + e₂ ÷ R₂)',{s:19,b:1,c:AI});if(p>.8)s+=T(300,385,'loi des nœuds en v⁻ = 0 (masse virtuelle)',{s:14,c:MUT});return s}
function pbActif(p){const fc=1000,T0=10;return BK.bode(80,50,460,250,10,1e5,-20,25,f=>20*Math.log10(T0)-10*Math.log10(1+(f/fc)**2),ease(seg(p,0,.6)),{gs:10})+(p>.7?T(310,370,'filtre actif : T(jω) = −Z_{boucle} ÷ Z_{inverseuse} ; |T₀| = 10 > 1',{s:15,b:1,c:AI}):'')}
function gbw(p){const GBW=1e6;const Gs=[1,10,100];const cs=[MUT,ACC,C3];return BK.bode(80,50,460,250,100,1e7,-10,45,Gs.map(g=>f=>20*Math.log10(g)-10*Math.log10(1+(f*g/GBW)**2)),ease(seg(p,0,.6)),{gs:10,cs})+Gs.map((g,i)=>T(520,70+i*22,'|G| = '+g,{s:13,b:1,a:'end',c:cs[i]})).join('')+(p>.75?T(310,370,'|G| × f_{C} = constante = facteur de mérite (ici 1 MHz)',{s:15,b:1,c:AI}):'')}
const SL=[
 {title:'Description de l’ALI',dur:13,html:`<p>Un <b>amplificateur linéaire intégré</b> a deux entrées (v⁺ non inverseuse, v⁻ inverseuse), une sortie s et deux bornes d’alimentation ±V<sub>CC</sub>. Sa tension différentielle d’entrée est ε = v⁺ − v⁻.</p>`,frame:desc},
 {title:'L’ALI idéal',dur:13,html:`<p class="f">i⁺ = i⁻ = 0 A</p><p>En <b>régime linéaire</b> :</p><p class="f">v⁺ = v⁻  soit  ε = 0</p><p>La sortie reste comprise entre −V<sub>sat</sub> et +V<sub>sat</sub>.</p>`,frame:desc},
 {title:'Régime linéaire ou saturé ?',dur:13,html:`<p><b>Méthode :</b> un système à ALI peut fonctionner en régime linéaire s’il existe une liaison (rétroaction) entre la sortie et l’entrée <b>inverseuse</b> v⁻. Sans rétroaction, ou avec rétroaction sur v⁺, l’ALI sature : c’est un comparateur.</p>`,frame:F(7)},
 {title:'Le système sommateur',dur:14,html:`<p>Plusieurs entrées attaquent l’entrée inverseuse à travers R₁, R₂. La loi des nœuds en v⁻ (masse virtuelle) donne :</p><p class="f">s = −R × (\\frac{e₁}{R₁} + \\frac{e₂}{R₂})</p><p>C’est la base d’un mélangeur audio ou d’un ajout d’offset.</p>`,frame:p=>somm(p)},
 {title:'Rappel : régime sinusoïdal forcé',dur:10,html:`<p>Pour un système à ALI attaqué par une sinusoïde, on remplace les dipôles par leurs impédances complexes : T(jω) = s ÷ e, et |T(jω)| = S<sub>m</sub> ÷ E<sub>m</sub>.</p>`,frame:F(4)},
 {title:'Transmittance d’un système à ALI',dur:14,html:`<p><b>Méthode (FM25) :</b> pour le montage inverseur généralisé :</p><p class="f">T(jω) = −\\frac{Z_{boucle}}{Z_{inverseuse}}</p><p>Avec deux résistances : T = −R₂ ÷ R₁, constante. Avec R₂ ∥ C dans la boucle : passe-bas actif.</p>`,frame:F(4)},
 {title:'Filtre actif',dur:12,html:`<p>Un filtre actif peut <b>amplifier</b> dans sa bande passante (|T₀| > 1, G₀ > 0 dB) et a une impédance de sortie très faible : il ne se laisse pas perturber par la charge.</p>`,frame:pbActif},
 {title:'Le système suiveur',dur:11,html:`<p class="f">s = e   ;   T(jω) = 1</p><p>Il ne prélève aucun courant à la source : il sert d’adaptateur d’impédance entre deux étages.</p>`,frame:F(5)},
 {...STL.sl(G5,'cours',3)[0],title:'Le non-inverseur'},
 {title:'Produit gain-bande passante',dur:14,html:`<p>Un ALI réel a un <b>facteur de mérite</b> (produit gain-bande passante) constant : pour un inverseur,</p><p class="f">|T₀| × f_{C} = constante</p><p>Avec un ALI de 1 MHz, un gain de 100 n’a plus que 10 kHz de bande passante.</p>`,frame:gbw}];

const EXO={vars:()=>({R1:PICK([1,2.2,4.7,10]),R2:PICK([10,22,47,100]),e:PICK([.1,.2,.5]),e1:PICK([.5,1,2]),e2:PICK([1,2,3]),G:PICK([10,20,50,100]),B:PICK([1,3,10])}),stages:[
 {title:'Régime linéaire',kind:'choice',html:`<p>Un ALI a sa sortie reliée par une résistance à son entrée v⁻.</p>`,q:'Dans quel régime peut-il fonctionner ?',opts:['Régime linéaire : v⁺ = v⁻.','Régime saturé uniquement.','Il ne fonctionne pas.','Régime linéaire avec i⁻ ≠ 0.'],a:0,why:[,'Il y a une rétroaction sur v⁻.','Il fonctionne.','ALI idéal : i⁻ = 0.'],hints:['Rétroaction sur l’entrée inverseuse.'],frame:desc},
 {title:'Inverseur',kind:'num',html:v=>`<p>Inverseur : R₁ = ${fr(v.R1,1)} kΩ, R₂ = ${v.R2} kΩ.</p>`,q:'T ?',a:v=>-v.R2/v.R1,tol:.01,hints:['T = −R₂ / R₁.'],frame:F(4)},
 {title:'Sommateur',kind:'num',html:v=>`<p>Sommateur : R = 10 kΩ, R₁ = 10 kΩ, R₂ = 5 kΩ ; e₁ = ${v.e1} V ; e₂ = ${v.e2} V (continues).</p>`,q:'s (en V) ?',u:'V',a:v=>-10*(v.e1/10+v.e2/5),tol:.01,hints:['s = −R(e₁/R₁ + e₂/R₂).'],frame:p=>somm(1,10,5,10)},
 {title:'Non-inverseur',kind:'num',html:v=>`<p>Non-inverseur : R₁ = ${fr(v.R1,1)} kΩ, R₂ = ${v.R2} kΩ ; e = ${fr(v.e,1)} V.</p>`,q:'s (en V) ?',u:'V',a:v=>(1+v.R2/v.R1)*v.e,tol:.01,hints:['s = (1 + R₂/R₁) e.'],frame:F(3)},
 {title:'Bande passante',kind:'num',html:v=>`<p>Facteur de mérite de l’ALI : ${v.B} MHz ; gain |T₀| = ${v.G}.</p>`,q:'f<sub>C</sub> (en kHz) ?',u:'kHz',a:v=>v.B*1000/v.G,tol:.01,hints:['f_C = facteur de mérite / |T₀|.'],frame:gbw},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Utiliser le modèle de l’ALI idéal et savoir s’il est en régime linéaire.</li><li>Établir la sortie d’un sommateur et la transmittance d’un système à ALI.</li><li>Utiliser le produit gain-bande passante.</li></ul></div>`,frame:p=>somm(1)}]};

/* paillasse : réaliser un sommateur */
const E12=[1,1.2,1.5,1.8,2.2,2.7,3.3,3.9,4.7,5.6,6.8,8.2,10,12,15,18,22,27,33,39,47,56,68,82,100];
const DEF2={title:'Réaliser un sommateur',kick:'Paillasse virtuelle : ALI en régime linéaire',
mission(){return{a:PICK([.5,1,2,4.7,10]),b:PICK([.5,1,2,10]),A:PICK([.2,.5]),U:PICK([.1,.2,.3])}},
objs(){return[]},
init(){return{i:12,j:12,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> on veut obtenir s = −(${fr(M.a,1)} e₁ + ${fr(M.b,1)} e₂), avec R = 10 kΩ dans la boucle. e₁ est une sinusoïde d’amplitude ${fr(M.A,1)} V, e₂ une tension continue de ${fr(M.U,1)} V.</p><ol><li>Calcule R₁ et R₂.</li><li>Choisis-les dans la série E12 (en kΩ) et observe s à l’oscilloscope.</li><li>Vérifie que l’ALI (alimenté en ±15 V) ne sature pas.</li></ol>`,
draw(S,M){const R1=E12[S.i],R2=E12[S.j];const s=t=>Math.max(-14,Math.min(14,-10*(M.A*Math.cos(2*Math.PI*t)/R1+M.U/R2)));let g=`<g transform="translate(-20,-35) scale(.72)">${somm(0,R1,R2,10)}</g>`;
  g+=BK.osc(390,30,200,160,[{f:t=>M.A*Math.cos(2*Math.PI*t*1000),vd:1,c:'#ffd54a'},{f:t=>s(t*1000),vd:1,c:'#5ad1ff'}],5e-4,1,{lab:false})+T(490,215,'CH1 : e₁ ; CH2 : s (1 V par div)',{s:12,b:1});
  const sm=10*(M.A/R1+M.U/R2);g+=`<rect x="20" y="250" width="560" height="150" rx="12" style="fill:var(--soft)"/>`+T(40,282,'R₁ = '+R1+' kΩ ; R₂ = '+R2+' kΩ',{s:16,b:1,a:'start'})+T(40,314,'s = −('+fr(10/R1,2)+' e₁ + '+fr(10/R2,2)+' e₂)',{s:16,b:1,a:'start',c:AI})+T(40,346,'|s|_{max} = '+fr(sm,2)+' V'+(sm>14?' : saturation !':''),{s:15,a:'start',c:sm>14?C3:INK});return g},
controls(){return[{label:'R₁ (kΩ, E12)',items:[{t:'◀',a:'i-'},{t:'▶',a:'i+'}]},{label:'R₂ (kΩ, E12)',items:[{t:'◀',a:'j-'},{t:'▶',a:'j+'}]},{label:'Calcul et validation',items:[{inp:'r1',ph:'R₁ =',u:'kΩ'},{inp:'r2',ph:'R₂ =',u:'kΩ'},{t:'Vérifier',a:'ok'}]}]},
act(a,S,M,E){if(a[1]==='-'||a[1]==='+'){const k=a[0]==='i'?'i':'j';S[k]=Math.max(0,Math.min(E12.length-1,S[k]+(a[1]==='+'?1:-1)));return true}
  if(a==='ok'){const r1=10/M.a,r2=10/M.b,x=E.inp('r1'),y=E.inp('r2');S.ans.c=E.cmp(x,r1,Math.abs(x-r1)<=.02*r1)&&E.cmp(y,r2,Math.abs(y-r2)<=.02*r2);if(!S.ans.c)return E.err('Le coefficient de e₁ vaut R / R₁ : R₁ = R / coefficient.','r');
   const n1=E12.reduce((b,v)=>Math.abs(v-r1)<Math.abs(b-r1)?v:b),n2=E12.reduce((b,v)=>Math.abs(v-r2)<Math.abs(b-r2)?v:b);if(E12[S.i]!==n1||E12[S.j]!==n2)return E.err('Règle R₁ et R₂ sur les valeurs E12 les plus proches du calcul ('+n1+' kΩ et '+n2+' kΩ).','e12');S.ans.ok=true;return E.ok('Sommateur réalisé : s = −('+fr(10/n1,2)+' e₁ + '+fr(10/n2,2)+' e₂).')}},
hint(S,M){return 'R₁ = 10 kΩ / '+fr(M.a,1)+' et R₂ = 10 kΩ / '+fr(M.b,1)+'.'},
bilan(S,M){return{items:[[!!S.ans.c,'R₁ et R₂ calculées',''],[!!S.ans.ok,'Montage réalisé avec des valeurs normalisées','']],html:'<p class="small">La sortie est inversée : on ajoute un inverseur de gain −1 pour obtenir +(a e₁ + b e₂).</p>'}},
demo:[['f',(S,M,B)=>{const r1=10/M.a,r2=10/M.b;const n1=E12.reduce((b,v)=>Math.abs(v-r1)<Math.abs(b-r1)?v:b),n2=E12.reduce((b,v)=>Math.abs(v-r2)<Math.abs(b-r2)?v:b);while(E12[B.S.i]<n1)B.act('i+');while(E12[B.S.i]>n1)B.act('i-');while(E12[B.S.j]<n2)B.act('j+');while(E12[B.S.j]>n2)B.act('j-');B.input('r1',fr(r1,3));B.input('r2',fr(r2,3));B.act('ok')}]]};

window.CHAP={num:9,level:'bts',drill:'bts-c09',chip:'9',theme:'energie',themeName:'BTS Ciel',title:'Systèmes comportant un ALI',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 STL.tab(G5,'ali'),
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'sommateur',label:'Manipuler : sommateur 🖐',type:'manip',def:DEF2},
 STL.tab(G5,'paillasse',{label:'Manipuler : adapter un capteur 🖐'})]};
}
