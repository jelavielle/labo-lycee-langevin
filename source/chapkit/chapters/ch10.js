{
const {t:T,beaker,arrow,bubble,ease,seg,lerp,plot,spectro,tube}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const fb=(pH,pK)=>1/(1+10**(pK-pH));
const bbt=pH=>{const f=fb(pH,7.1),a=[230,205,40],b=[40,80,200];return`rgb(${a.map((v,i)=>Math.round(v+(b[i]-v)*f)).join(',')})`};
function predom(p,pK=4.8,A='CH₃COOH',B='CH₃COO⁻'){let s='';const X=v=>60+v/14*480;s+=`<rect x="60" y="180" width="${X(pK)-60}" height="50" style="fill:var(--matiere);opacity:.8"/><rect x="${X(pK)}" y="180" width="${540-X(pK)}" height="50" style="fill:var(--mouvement);opacity:.8"/>`+T((60+X(pK))/2,212,A+' prédomine',{b:1,c:'#fff',s:14})+T((X(pK)+540)/2,212,B+' prédomine',{b:1,c:'#fff',s:14});
  for(let i=0;i<=14;i+=2)s+=T(X(i),255,String(i),{s:13,c:'var(--mut)'});s+=T(X(pK),170,'pKa = '+fr(pK,1),{b:1});const ph=lerp(1,13,(Math.sin(p*Math.PI*2-1.5)+1)/2);s+=`<path d="M${X(ph)} 240l-9 18h18z" style="fill:var(--ink)"/>`;
  const f=fb(ph,pK);s+=T(300,320,'pH = '+fr(ph,1)+' : '+fr((1-f)*100,0)+' % '+A+' · '+fr(f*100,0)+' % '+B,{b:1,s:15});s+=T(300,80,'pH = pKa + log([A⁻]/[AH])',{b:1,s:20});return s}
function distri(p,pK=4.8){const a=[],b=[];for(let x=0;x<=14;x+=.1){if(x>lerp(0,14,ease(seg(p,0,.7))))break;const f=fb(x,pK);a.push([x,100*(1-f)]);b.push([x,100*f])}const P=plot(80,40,460,290,[0,14],[0,100],[{pts:a,c:'var(--matiere)',label:'AH'},{pts:b,c:'var(--mouvement)',label:'A⁻'}],'pH','%',{tx:[0,2,4,6,8,10,12,14],ty:[0,25,50,75,100]});let s=P.svg;
  if(p>.75)s+=`<line x1="${P.X(pK)}" y1="40" x2="${P.X(pK)}" y2="330" style="stroke:var(--ink);stroke-width:2;stroke-dasharray:6 4"/>`+bubble(P.X(pK)+10,60,140,'croisement : pKa');return s}
function strength(p){let s='';const L=[['HCl','acide fort',-7],['CH₃COOH','4,8',4.8],['NH₄⁺','9,2',9.2],['H₂O','—',14]];L.forEach(([n,v,pk],i)=>{if(p>i*.2)s+=`<rect x="80" y="${50+i*70}" width="${lerp(20,440,1-Math.min(14,Math.max(0,pk))/14)}" height="46" rx="10" style="fill:var(--acc);opacity:${.95-i*.18}"/>`+T(92,80+i*70,n+(pk<14&&pk>0?' (pKa '+v+')':' : '+v),{a:'start',b:1,c:'#fff'})});s+=T(300,350,'plus Ka est grand (pKa petit), plus l’acide est fort',{b:1,s:15});return s}
const SL_C=[
 {title:'Constante d’acidité Ka',dur:6,html:`<p>La réaction d’un acide faible avec l’eau est limitée : AH + H₂O ⇄ A⁻ + H₃O⁺</p><p class="f">K<sub>A</sub> = [A⁻][H₃O⁺] / ([AH] c°)</p><p class="f">pK<sub>A</sub> = −log K<sub>A</sub></p>`,frame:strength},
 {title:'Domaines de prédominance',dur:8,html:`<p class="f">pH = pK<sub>A</sub> + log([A⁻]/[AH])</p><p>pH &lt; pK<sub>A</sub> : AH prédomine ; pH &gt; pK<sub>A</sub> : A⁻ prédomine.</p>`,frame:p=>predom(p)},
 {title:'Diagramme de distribution',dur:7,html:`<p>Il donne le pourcentage de chaque forme en fonction du pH. Les courbes se croisent à pH = pK<sub>A</sub>.</p>`,frame:p=>distri(p)},
 {title:'Les indicateurs colorés',dur:7,html:`<p>Un indicateur coloré est un couple HInd/Ind⁻ dont les deux formes ont des couleurs différentes. Sa zone de virage est d’environ pK<sub>i</sub> ± 1.</p><p class="small">BBT : jaune en milieu acide, bleu en milieu basique, vert vers pH 7.</p>`,frame:p=>{let s='';for(let i=0;i<9;i++){const ph=4+i*.75;s+=tube(70+i*58,330,.7,bbt(ph),fr(ph,1))}if(p>.5)s+=bubble(150,40,300,'zone de virage du BBT : 6,0 – 7,6');return s}}];
function pki(t){const ph=Math.min(2,Math.floor(t)),f=Math.min(1,t-ph);let s='';const P=[4,5,6,6.5,7,7.5,8,9,10];
  if(ph===0){P.forEach((x,i)=>{if(f>i*.1)s+=tube(60+i*58,330,.7,bbt(x),fr(x,1))});s+=bubble(110,40,380,'même quantité de BBT dans des tampons de pH connu');return s}
  if(ph===1){const k=Math.min(8,Math.floor(f*9));P.forEach((x,i)=>s+=tube(60+i*58,380,.6,bbt(x),fr(x,1)));s+=`<rect x="${60+k*58-22}" y="250" width="44" height="160" rx="10" style="fill:none;stroke:var(--acc);stroke-width:3"/>`+spectro(170,40,fr(1.2*fb(P[k],7.1)+.02,3),'λ = 620 nm',bbt(P[k]));return s}
  const pts=P.map(x=>[x,1.2*fb(x,7.1)+.02]).filter((q,i)=>f>i*.07);const Pl=plot(80,40,460,290,[3,11],[0,1.4],[{pts,dots:1}],'pH','A (620 nm)',{tx:[3,4,5,6,7,8,9,10,11],ty:[0,.2,.4,.6,.8,1,1.2,1.4]});s=Pl.svg;if(f>.7)s+=`<path d="M${Pl.X(3)} ${Pl.Y(.62)}H${Pl.X(7.1)}V${Pl.Y(0)}" style="fill:none;stroke:var(--acc);stroke-width:2.5;stroke-dasharray:6 4"/>`+bubble(Pl.X(7.1)-60,Pl.Y(0)-60,150,'pKi = 7,1');return s}
const SL_A=[
 {title:'Préparer les solutions',dur:5,html:`<p>On ajoute la même quantité de BBT dans une série de solutions tampons de pH connus.</p>`,frame:p=>pki(p)},
 {title:'Mesurer l’absorbance',dur:7,html:`<p>À 620 nm, seule la forme basique Ind⁻ (bleue) absorbe : A est proportionnelle à [Ind⁻].</p>`,frame:p=>pki(1+p)},
 {title:'Déterminer pKi',dur:7,html:`<p>À pH = pK<sub>i</sub>, la moitié de l’indicateur est sous forme basique : A = A<sub>max</sub> / 2.</p>`,frame:p=>pki(2+p)}];
const EXO={kick:'Exercice guidé',vars:()=>({ph0:PICK([2.6,2.9,3.4,3.9,5.6,6.3,7.2]),dp:PICK([-1,-.5,.5,1,1.5,2])}),stages:[
 {title:'Quelle forme prédomine ?',kind:'choice',html:v=>`<p>Acide éthanoïque : pK<sub>A</sub> = 4,8. Une solution contenant le couple CH₃COOH / CH₃COO⁻ a un pH de ${fr(v.ph0,1)}.</p>`,q:'Quelle forme prédomine ?',opts:['CH₃COOH','CH₃COO⁻','Les deux à égalité'],a:v=>v.ph0<4.8?0:1,hints:['pH &lt; pK<sub>A</sub> : la forme acide prédomine.'],frame:p=>predom(.3)},
 {title:v=>'Une solution à pH '+fr(4.8+v.dp,1),kind:'num',html:v=>`<p>pH − pK<sub>A</sub> = ${fr(v.dp,1)}.</p>`,q:'Calcule le rapport [CH₃COO⁻]/[CH₃COOH].',a:v=>10**v.dp,tol:.02,hints:['log([A⁻]/[AH]) = pH − pK<sub>A</sub>.'],frame:p=>distri(1)},
 {title:'En pourcentage',kind:'num',html:v=>`<p>[A⁻] = ${fr(10**v.dp,2)} × [AH].</p>`,q:'Quel pourcentage de l’acide est sous forme CH₃COO⁻ ?',u:'%',a:v=>10**v.dp/(1+10**v.dp)*100,tol:.02,hints:v=>['% = r / (r + 1) × 100 avec r = '+fr(10**v.dp,2)+'.'],frame:p=>distri(1)},
 {title:'Le pKi du BBT',kind:'num',html:`<p>Voici l’absorbance à 620 nm de solutions de BBT de pH différents. A<sub>max</sub> = 1,22.</p>`,q:'Détermine pK<sub>i</sub>.',a:7.1,tol:.025,hints:['Cherche le pH pour lequel A = A<sub>max</sub>/2 ≈ 0,61.'],frame:p=>pki(p?2.99:1.99)},
 {title:'Comparer deux acides',kind:'choice',html:`<p>Acide méthanoïque : pK<sub>A</sub> = 3,8. Acide éthanoïque : pK<sub>A</sub> = 4,8.</p>`,q:'Lequel est le plus fort ?',opts:['L’acide méthanoïque','L’acide éthanoïque'],a:0,why:['','Plus le pK<sub>A</sub> est petit, plus l’acide est fort.'],frame:strength},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Utiliser K<sub>A</sub> et pK<sub>A</sub>.</li><li>Prévoir l’espèce prédominante.</li><li>Lire un diagramme de distribution.</li><li>Déterminer le pK<sub>i</sub> d’un indicateur.</li></ul></div>`,frame:p=>distri(1)}]};
window.CHAP={num:10,theme:'matiere',themeName:'Constitution et transformations de la matière',title:'Force des acides et des bases',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'pki',label:'Déterminer un pKi',type:'slides',kick:'Animation',slides:SL_A},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'labo',label:'Labo libre',type:'labs',kick:'Labo libre',title:'Expérimente librement',html:'Mesure toi-même l’absorbance du BBT et trace les diagrammes de distribution.',items:[{t:'Diagramme de distribution et pKi',d:'BBT, acide éthanoïque, ion ammonium.',href:'../labs/diagramme-distribution.html'}]}]};
}
