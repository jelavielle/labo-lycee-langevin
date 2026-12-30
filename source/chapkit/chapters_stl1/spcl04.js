{
/* Première STL · SPCL · Chapitre 4 · Analyses physico-chimiques */
//@use A chapters/ch02.js
//@use B chapters_premiere/ch08.js
const {t:T,ease,seg,arrow}=G;
const fr=(x,d)=>Number(x).toFixed(d).replace('.',',');
const ION={'Cu²⁺':{r:'soude',c:'#3a7bd5',n:'précipité bleu'},'Fe²⁺':{r:'soude',c:'#4f7a3a',n:'précipité vert'},'Fe³⁺':{r:'soude',c:'#b5551b',n:'précipité rouille'},'Zn²⁺':{r:'soude',c:'#f4f4f4',n:'précipité blanc'},'Cl⁻':{r:'nitrate d’argent',c:'#f4f4f4',n:'précipité blanc qui noircit à la lumière'},'SO₄²⁻':{r:'chlorure de baryum',c:'#f4f4f4',n:'précipité blanc'}};
function tube(x,y,liq,ppt,lab){return `<rect x="${x-20}" y="${y}" width="40" height="190" rx="20" style="fill:#f8fbff;stroke:var(--ink);stroke-width:2"/>`+(liq?`<rect x="${x-18}" y="${y+90}" width="36" height="98" rx="17" style="fill:${liq}"/>`:'')+(ppt?`<ellipse cx="${x}" cy="${y+170}" rx="15" ry="10" style="fill:${ppt};stroke:#999"/>`:'')+(lab?T(x,y+215,lab,{s:13,b:1}):'')}
function tests(p){let s='';Object.entries(ION).forEach(([k,o],i)=>{if(p<i*.12)return;const x=60+i*96;s+=tube(x,60,'rgba(200,220,240,.6)',o.c,k)+T(x,310,o.r,{s:11,c:'var(--mut)'})});
  if(p>.8)s+=T(300,370,'un réactif + une observation caractéristique → l’ion est identifié',{s:15,b:1,c:'var(--acc-ink)'});return s}
function temoin(p){let s='';s+=tube(180,70,'rgba(120,170,230,.5)',p>.3?'#3a7bd5':null,'échantillon')+tube(330,70,'rgba(120,170,230,.5)',p>.5?'#3a7bd5':null,'témoin Cu²⁺')+tube(480,70,'rgba(240,240,240,.6)',null,'eau (blanc)');
  if(p>.75)s+=T(330,360,'même observation que le témoin : l’échantillon contient Cu²⁺',{s:15,b:1,c:'var(--acc-ink)'});return s}
function kofler(p){let s='';s+=`<defs><linearGradient id="kof" x1="0" x2="1"><stop offset="0" stop-color="#ffe0a0"/><stop offset="1" stop-color="#d74a2a"/></linearGradient></defs><rect x="60" y="180" width="480" height="40" rx="6" style="fill:url(#kof);stroke:var(--ink)"/>`;
  [50,100,150,200,250].forEach((t,i)=>{s+=T(80+i*110,245,t+' °C',{s:12,c:'var(--mut)'})});const x=80+(122-50)/200*440*ease(seg(p,.2,.7));
  s+=`<circle cx="${x}" cy="200" r="8" style="fill:#fff;stroke:#555"/>`;if(p>.7)s+=`<line x1="${80+(122-50)/200*440}" x2="${80+(122-50)/200*440}" y1="150" y2="230" style="stroke:var(--mouvement);stroke-width:2"/>`+T(80+(122-50)/200*440,140,'T(fusion) ≈ 122 °C : acide benzoïque',{s:14,b:1});
  if(p>.85)s+=T(300,320,'banc Kofler étalonné : comparer à la valeur tabulée',{s:15,b:1,c:'var(--acc-ink)'});return s}
function rho(p){let s='';s+=T(300,80,'ρ = m/V',{s:26,b:1});s+=`<rect x="120" y="190" width="140" height="30" rx="4" style="fill:#ddd;stroke:var(--ink)"/><rect x="160" y="130" width="60" height="60" rx="4" style="fill:rgba(150,190,230,.5);stroke:var(--ink)"/>`+T(190,250,p>.3?'m = 15,82 g':'',{s:15,b:1});
  if(p>.4)s+=T(420,160,'V = 20,0 mL (pipette)',{s:15,b:1});if(p>.6)s+=T(420,200,'ρ = 0,791 g/mL',{s:17,b:1,c:'var(--acc-ink)'});if(p>.8)s+=T(300,320,'valeur tabulée : éthanol 0,789 g/mL, eau 0,998 g/mL',{s:14});return s}
const SLX=[
 {title:'Identifier un ion par un test',dur:12,html:`<p>Un <b>test caractéristique</b> associe un réactif à une observation (précipité coloré, changement de couleur, gaz).</p><ul><li>soude : Cu²⁺ (bleu), Fe²⁺ (vert), Fe³⁺ (rouille), Zn²⁺ (blanc) ;</li><li>nitrate d’argent : Cl⁻ (blanc, noircit à la lumière) ;</li><li>chlorure de baryum : SO₄²⁻ (blanc).</li></ul>`,frame:tests},
 {title:'Le témoin',dur:9,html:`<p>On réalise le même test sur un <b>témoin</b> (solution qui contient l’espèce recherchée) et sur un <b>blanc</b>. La comparaison rend la conclusion fiable.</p>`,frame:temoin},
 {title:'Température de changement d’état',dur:10,html:`<p>La température de fusion d’un solide pur est caractéristique. On la mesure au <b>banc Kofler</b> : une impureté abaisse et étale la fusion.</p>`,frame:kofler},
 {title:'Masse volumique',dur:9,html:`<p class="f">ρ = \\frac{m}{V}</p><p>On pèse un volume connu de liquide (pipette jaugée, balance) puis on compare à la valeur tabulée.</p>`,frame:rho}];

/* exercice guidé */
const EXO={vars:()=>({m:RND(15,17,2),V:PICK([20,25]),k:Math.floor(Math.random()*4)}),stages:[
 {title:'Un test à la soude',kind:'choice',html:v=>`<p>On ajoute de la soude à une solution : il se forme un ${['précipité bleu','précipité rouille','précipité vert','précipité blanc'][v.k]}.</p>`,q:'Quel ion contient-elle ?',opts:['Cu²⁺','Fe³⁺','Fe²⁺','Zn²⁺'],a:v=>v.k,hints:['Bleu : Cu²⁺ ; rouille : Fe³⁺ ; vert : Fe²⁺ ; blanc : Zn²⁺.'],frame:tests},
 {title:'Le rôle du témoin',kind:'choice',html:'<p>On teste en parallèle une solution qui contient l’ion recherché.</p>',q:'Cette solution est…',opts:['un témoin','un blanc','un étalon de pH'],a:0,hints:['Le blanc ne contient pas l’espèce ; le témoin la contient.'],frame:temoin},
 {title:'La masse volumique',kind:'num',html:v=>`<p>${v.V} mL d’un liquide ont une masse de ${fr(v.m,2)} g.</p>`,q:'Masse volumique (en g/mL) ?',u:'g/mL',a:v=>v.m/v.V,tol:.005,hints:['ρ = m / V.'],frame:rho},
 {title:'Identifier le liquide',kind:'choice',html:v=>`<p>ρ = ${fr(v.m/v.V,3)} g/mL. Valeurs tabulées : cyclohexane 0,779 ; éthanol 0,789 ; acétone 0,784 ; eau 0,998 ; glycérol 1,26.</p>`,q:'La masse volumique seule permet-elle d’identifier le liquide à coup sûr ?',opts:['oui','non : plusieurs liquides ont des valeurs proches'],a:v=>v.m/v.V>.74&&v.m/v.V<.83?1:0,hints:['Compare avec l’incertitude de ta mesure.'],frame:rho},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Identifier des ions par des tests, avec un témoin.</li><li>Utiliser une température de fusion ou une masse volumique.</li><li>Exploiter des spectres UV-visible et IR.</li></ul></div><p>Dans <b>Manipuler</b>, identifie les ions d’une solution inconnue.</p>`,frame:tests}]};

/* paillasse : tests d’ions */
const SALTS=[['Cu²⁺','SO₄²⁻','sulfate de cuivre(II)'],['Fe³⁺','Cl⁻','chlorure de fer(III)'],['Fe²⁺','SO₄²⁻','sulfate de fer(II)'],['Zn²⁺','Cl⁻','chlorure de zinc'],['Cu²⁺','Cl⁻','chlorure de cuivre(II)'],['Zn²⁺','SO₄²⁻','sulfate de zinc']];
const R3=['soude','nitrate d’argent','chlorure de baryum'];
const DEF={title:'Identifier les ions d’une solution',kick:'Paillasse virtuelle : tests d’ions',
mission(){return{s:PICK(SALTS)}},
init(){return{tubes:[],ca:null,an:null}},
missionHTML:M=>`<p><b>Mission :</b> une solution S contient un sel dissous (un cation et un anion). Verse quelques gouttes de chaque réactif dans un nouveau tube de S, observe, puis identifie le cation et l’anion.</p>`,
objs(){return[]},
draw(S,M){let s=`<rect x="40" y="320" width="520" height="16" rx="4" style="fill:#8b6b4a"/>`;const sol=M.s[0]==='Cu²⁺'?'rgba(90,150,230,.55)':M.s[0]==='Fe³⁺'?'rgba(220,170,60,.5)':M.s[0]==='Fe²⁺'?'rgba(150,200,140,.45)':'rgba(230,240,250,.7)';
  s+=tube(90,110,sol,null,'S');S.tubes.forEach((r,i)=>{const x=190+i*90;let ppt=null;if(r===0)ppt=ION[M.s[0]].c;if(r===1&&M.s[1]==='Cl⁻')ppt='#f4f4f4';if(r===2&&M.s[1]==='SO₄²⁻')ppt='#f4f4f4';s+=tube(x,110,sol,ppt,'+ '+['soude','AgNO₃','BaCl₂'][r])});
  if(!S.tubes.length)s+=T(330,200,'ajoute un réactif dans un tube de S',{s:15,c:'var(--mut)'});return s},
controls(){return[{label:'Réactifs',items:R3.map((r,i)=>({t:'Tube + '+r,a:'r'+i})).concat([{t:'Vider les tubes',a:'clr'}])},{label:'Cation',items:['Cu²⁺','Fe²⁺','Fe³⁺','Zn²⁺'].map(c=>({t:c,a:'C'+c}))},{label:'Anion',items:['Cl⁻','SO₄²⁻'].map(c=>({t:c,a:'A'+c}))}]},
act(a,S,M,E){if(a==='clr'){S.tubes=[];return E.say('Tubes vidés.')}
  if(a[0]==='r'){const r=+a[1];if(S.tubes.length>=4)return E.say('Plus de tube libre : vide les tubes.');S.tubes.push(r);let o='pas de précipité.';if(r===0)o=ION[M.s[0]].n+'.';if(r===1&&M.s[1]==='Cl⁻')o=ION['Cl⁻'].n+'.';if(r===2&&M.s[1]==='SO₄²⁻')o=ION['SO₄²⁻'].n+'.';return E.say('Avec le '+R3[r]+' : '+o)}
  if(a[0]==='C'){if(!S.tubes.includes(0))return E.err('Fais d’abord le test qui identifie les cations métalliques.','test');S.ca=a.slice(1)===M.s[0];return S.ca?E.ok('Exact : le cation est '+M.s[0]+'.'):E.err('Compare la couleur du précipité obtenu avec la soude au tableau du cours.','cat')}
  if(a[0]==='A'){if(!(S.tubes.includes(1)&&S.tubes.includes(2)))return E.err('Teste les deux réactifs des anions avant de conclure.','test2');S.an=a.slice(1)===M.s[1];return S.an?E.ok('Exact : l’anion est '+M.s[1]+'. La solution S est du '+M.s[2]+'.'):E.err('Quel réactif a donné un précipité blanc ?','an')}},
hint(S){if(!S.tubes.includes(0))return 'La soude révèle les cations métalliques.';return 'Nitrate d’argent pour Cl⁻, chlorure de baryum pour SO₄²⁻.'},
bilan(S,M){return{items:[[!!S.ca,'Cation identifié',M.s[0]],[!!S.an,'Anion identifié',M.s[1]]],html:'<p class="small">Solution S : '+M.s[2]+'.</p>'}},
demo:[['a','r0'],['a','r1'],['a','r2'],['f',(S,M,B)=>{B.act('C'+M.s[0]);B.act('A'+M.s[1])}]]};

window.CHAP={num:4,level:'stl1',fam:'spcl',drill:'stl1-spcl4',chip:'4',theme:'matiere',themeName:'Première STL · Sciences physiques et chimiques en laboratoire',title:'Analyses physico-chimiques',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:[...SLX,...STL.sl(A,'cours',0,1),...STL.sl(B,'cours',6)]},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Tests d’ions 🖐',type:'manip',def:DEF},
 STL.tab(B,'paillasse',{id:'ir',label:'Spectre IR 🖐'})]};

/* paillasses ajoutées dans les pages sources */
{const C=window.CHAP;{const t=STL.tab(B,'groupes');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='groupes'))C.tabs.splice(k+1,0,t)}}
}
