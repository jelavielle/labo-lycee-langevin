{
/* Première spécialité · Chapitre 8 · Composés organiques */
const {t:T,arrow,bubble,ease,seg,lerp,plot}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const ALC=['méthane','éthane','propane','butane','pentane','hexane','heptane','octane','nonane','décane'];
/* chaîne topologique : n carbones, ramifications [[indice (1..n), longueur]], groupe {at, g:'OH'|'=O'|'COOH'} */
function topo(x0,y0,n,br=[],k=1,o={}){const dx=o.dx||52,dy=o.dy||26,hl=o.hl||[];const P=i=>[x0+i*dx,y0+(i%2?-dy:dy)];let s='';
  for(let i=0;i<n-1;i++){if(i/(n-1)>k)break;const a=P(i),b=P(i+1);s+=`<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" style="stroke:${hl.includes(i)?'var(--acc)':'var(--ink)'};stroke-width:${hl.includes(i)?5:3};stroke-linecap:round"/>`}
  br.forEach(([j,L],bi)=>{const a=P(j-1),up=(j-1)%2?-1:1,side=br.filter(b=>b[0]===j).length>1?(bi%2?.5:-.5):0;let prev=a;for(let m=1;m<=L;m++){const q=[a[0]+side*dx+(m%2?0:dx*.45),a[1]+up*(40+(m-1)*30)];s+=`<line x1="${prev[0]}" y1="${prev[1]}" x2="${q[0]}" y2="${q[1]}" style="stroke:var(--energie);stroke-width:3;stroke-linecap:round"/>`;prev=q}});
  if(o.num)for(let i=0;i<n;i++){const a=P(i);s+=T(a[0],a[1]+(i%2?-12:22),String(o.rev?n-i:i+1),{s:13,b:1,c:'var(--acc-ink)'})}
  if(o.g){const a=P(o.g.at-1),up=(o.g.at-1)%2?-1:1;if(o.g.g==='OH')s+=`<line x1="${a[0]}" y1="${a[1]}" x2="${a[0]}" y2="${a[1]+up*40}" style="stroke:var(--matiere);stroke-width:3"/>`+T(a[0],a[1]+up*40+(up>0?18:-6),'OH',{s:16,b:1,c:'var(--matiere)'});
    if(o.g.g==='=O')s+=`<line x1="${a[0]-3}" y1="${a[1]}" x2="${a[0]-3}" y2="${a[1]+up*38}" style="stroke:var(--matiere);stroke-width:3"/><line x1="${a[0]+3}" y1="${a[1]}" x2="${a[0]+3}" y2="${a[1]+up*38}" style="stroke:var(--matiere);stroke-width:3"/>`+T(a[0],a[1]+up*38+(up>0?18:-6),'O',{s:16,b:1,c:'var(--matiere)'});
    if(o.g.g==='COOH'){s+=`<line x1="${a[0]-3}" y1="${a[1]}" x2="${a[0]-3}" y2="${a[1]+up*38}" style="stroke:var(--matiere);stroke-width:3"/><line x1="${a[0]+3}" y1="${a[1]}" x2="${a[0]+3}" y2="${a[1]+up*38}" style="stroke:var(--matiere);stroke-width:3"/><line x1="${a[0]}" y1="${a[1]}" x2="${a[0]+dx}" y2="${a[1]-up*dy*0}" style="stroke:var(--matiere);stroke-width:3"/>`+T(a[0],a[1]+up*38+(up>0?18:-6),'O',{s:16,b:1,c:'var(--matiere)'})+T(a[0]+dx+16,a[1]+6,'OH',{s:16,b:1,c:'var(--matiere)'})}
    if(o.g.g==='NH2')s+=`<line x1="${a[0]}" y1="${a[1]}" x2="${a[0]}" y2="${a[1]+up*40}" style="stroke:var(--matiere);stroke-width:3"/>`+T(a[0],a[1]+up*40+(up>0?18:-6),'NH₂',{s:16,b:1,c:'var(--matiere)'})}
  return s}
/* 1. types de chaînes */
function chaines(p){let s='';s+=topo(30,150,5,[],ease(seg(p,0,.3)),{dx:40})+T(110,230,'linéaire',{b:1,s:15})+T(110,250,'pentane',{s:12,c:'var(--mut)'});
  if(p>.3)s+=topo(250,150,4,[[2,1]],ease(seg(p,.3,.6)),{dx:40})+T(310,230,'ramifiée',{b:1,s:15})+T(310,250,'2-méthylbutane',{s:12,c:'var(--mut)'});
  if(p>.6){let d='';for(let i=0;i<=6;i++){const a=i*Math.PI/3+Math.PI/6;d+=(i?'L':'M')+(500+45*Math.cos(a))+' '+(150+45*Math.sin(a))}s+=`<path d="${d}" style="fill:none;stroke:var(--ink);stroke-width:3"/>`+T(500,230,'cyclique',{b:1,s:15})+T(500,250,'cyclohexane',{s:12,c:'var(--mut)'})}
  if(p>.8)s+=bubble(40,320,520,'écriture topologique : chaque sommet est un C, les H ne sont pas écrits');return s}
/* 2. de la semi-développée à la topologique */
function versTopo(p){let s=T(300,90,'CH₃ – CH₂ – CH₂ – CH₂ – CH₃',{s:24,b:1});const k=ease(seg(p,.25,.75));
  for(let i=0;i<5;i++){const xs=145+i*78,x=196+i*52,y=230+(i%2?-26:26);s+=`<circle cx="${lerp(xs,x,k)}" cy="${lerp(100,y,k)}" r="${lerp(16,5,k)}" style="fill:var(--ink);opacity:${lerp(.15,1,k)}"/>`}
  if(k>.95)s+=topo(196,230,5);if(p>.8)s+=T(300,320,'zigzag : le carbone est tétraédrique',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 3. alcanes */
function alcanes(p){let s=T(300,40,'alcanes : C_{n}H_{2n+2}, liaisons simples uniquement',{s:18,b:1});ALC.forEach((nm,i)=>{if(p<i*.08)return;const x=i<5?60:330,y=90+(i%5)*55;s+=T(x,y,(i+1)+' C',{a:'start',s:15,b:1,c:'var(--acc-ink)'})+T(x+50,y,nm,{a:'start',s:17})+T(x+160,y,'C'+(i+1>1?String(i+1).replace(/\d/g,c=>'₀₁₂₃₄₅₆₇₈₉'[c]):'')+'H'+String(2*i+4).replace(/\d/g,c=>'₀₁₂₃₄₅₆₇₈₉'[c]),{a:'start',s:15,c:'var(--mut)'})});return s}
/* 4. nommer un alcane ramifié */
function nommer(p){let s='';const hl=p>.2?[0,1,2,3]:[];s+=topo(190,250,5,[[2,1],[3,1]],1,{hl,num:p>.45,dx:55});
  if(p>.2)s+=T(300,80,'① chaîne la plus longue : 5 C → pentane',{s:15,b:1,c:'var(--acc-ink)'});if(p>.45)s+=T(300,105,'② numéroter : ramifications en 2 et 3 (le plus petit possible)',{s:15,b:1});
  if(p>.65)s+=T(300,130,'③ deux groupes méthyl → di',{s:15,b:1,c:'var(--energie)'});if(p>.82)s+=T(300,380,'2,3-diméthylpentane',{s:26,b:1,c:'var(--acc-ink)'});return s}
/* 5. isomères */
function isomeres(p){let s=topo(70,180,4,[],ease(seg(p,0,.3)))+T(150,270,'butane',{b:1,s:16});if(p>.3)s+=topo(370,180,3,[[2,1]],ease(seg(p,.3,.6)))+T(420,270,'2-méthylpropane',{b:1,s:16});
  if(p>.65)s+=T(300,70,'même formule brute C₄H₁₀',{s:20,b:1});if(p>.8)s+=bubble(110,320,380,'isomères : même formule brute, enchaînements différents');return s}
/* 6. familles */
const FAM=[['alcool','–OH','-ol','éthanol',{at:2,g:'OH'},2],['aldéhyde','C=O en bout','-al','éthanal',{at:2,g:'=O'},2],['cétone','C=O dans la chaîne','-one','propanone',{at:2,g:'=O'},3],['acide carboxylique','–COOH','acide …-oïque','acide éthanoïque',{at:2,g:'COOH'},2],['amine','–NH₂','-amine','éthanamine',{at:2,g:'NH2'},2]];
function familles(p,only=-1){let s='';if(only>=0){const [f,g,term,ex,G,n]=FAM[only];return topo(220,200,Math.max(n,2),[],1,{g:G,dx:60,dy:26})}
  const cur=Math.min(4,Math.floor(p*5.5));FAM.forEach(([f,g,term,ex],i)=>{if(p<i*.15)return;const y=60+i*66;s+=`<rect x="20" y="${y-24}" width="300" height="56" rx="10" style="fill:${i===cur?'var(--acc-soft)':'none'};stroke:${i===cur?'var(--acc)':'var(--line)'}"/>`+T(34,y-2,f,{a:'start',s:16,b:1})+T(34,y+20,g+' · '+term,{a:'start',s:13,c:'var(--mut)'})});
  const [f,g,term,ex,G,n]=FAM[cur];s+=topo(380,210,Math.max(n,2),[],1,{g:G,dx:60,dy:26})+T(460,330,ex,{s:18,b:1,c:'var(--acc-ink)'});return s}
/* 7. spectre infrarouge */
const BANDS={OH:[3350,280,.75],OHac:[3000,500,.6],CO:[1715,40,.85],CH:[2950,70,.45],NH:[3350,120,.4]};
const COMP={ethanol:{n:'éthanol',b:['OH','CH'],fam:'alcool'},ethanal:{n:'éthanal',b:['CO','CH'],fam:'aldéhyde'},propanone:{n:'propanone',b:['CO','CH'],fam:'cétone'},acide:{n:'acide éthanoïque',b:['OHac','CO','CH'],fam:'acide carboxylique'}};
function spectreIR(p,k='ethanol',lab=true){const c=COMP[k];const pts=[];const sE=lerp(4000,600,ease(seg(p,0,.7)));for(let w=4000;w>=sE;w-=10){let T0=95;c.b.forEach(b=>{const [m,wd,d]=BANDS[b];T0-=100*d*Math.exp(-(((w-m)/wd)**2))});pts.push([w,Math.max(2,T0+3*Math.sin(w/37))])}
  const P=plot(60,40,500,270,[4000,600],[0,100],[{pts}],'σ (cm⁻¹)','transmittance (%)',{tx:[4000,3000,2000,1000],ty:[0,50,100]});let s=P.svg.replace(/x="(\d+(\.\d+)?)"/g,(m,v)=>m);
  /* axe inversé : plot gère xr décroissant */
  if(lab&&p>.75){if(c.b.includes('OH'))s+=T(P.X(3350),P.Y(15),'O–H (large)',{s:13,b:1,c:'var(--acc-ink)'});if(c.b.includes('OHac'))s+=T(P.X(3000),P.Y(30),'O–H acide (très large)',{s:13,b:1,c:'var(--acc-ink)'});if(c.b.includes('CO'))s+=T(P.X(1715),P.Y(5),'C=O',{s:13,b:1,c:'var(--acc-ink)'});s+=T(P.X(2950),P.Y(40),'C–H',{s:12,c:'var(--mut)'})}
  return s}
const SL_C=[
 {title:'La chaîne carbonée',dur:8,html:`<p>Un composé organique contient surtout du carbone et de l’hydrogène. Valences : H forme 1 liaison, O 2, N 3, C 4.</p><p>La chaîne carbonée peut être <b>linéaire</b>, <b>ramifiée</b> ou <b>cyclique</b>.</p>`,frame:chaines},
 {title:'L’écriture topologique',dur:8,html:`<p>Le carbone, tétraédrique, donne aux chaînes une forme en <b>zigzag</b>.</p><p>En écriture topologique, on ne dessine que les liaisons C–C : chaque sommet ou extrémité est un carbone, les H liés aux C ne sont pas écrits ; les autres atomes sont écrits.</p>`,frame:versTopo},
 {title:'Les alcanes',dur:9,html:`<p>Un <b>alcane</b> ne contient que des C et des H liés par des liaisons simples. Formule brute : C<sub>n</sub>H<sub>2n+2</sub>.</p><p>Les groupes ramifiés (alkyles) : méthyl –CH₃, éthyl –C₂H₅, propyl –C₃H₇.</p>`,frame:alcanes},
 {title:'Nommer un alcane ramifié',dur:10,html:`<ol><li>Repérer la chaîne principale, la plus longue : elle donne le nom de base.</li><li>Nommer les groupes alkyles fixés dessus.</li><li>Numéroter pour que les indices soient les plus petits possible.</li><li>Écrire : indice – groupe – alcane. Groupes identiques : di, tri… ; différents : ordre alphabétique.</li></ol>`,frame:nommer},
 {title:'Les isomères',dur:7,html:`<p>Deux molécules sont <b>isomères</b> si elles ont la même formule brute mais des enchaînements d’atomes différents.</p><p>Exemple : le butane et le 2-méthylpropane, C₄H₁₀.</p>`,frame:isomeres},
 {title:'Groupes caractéristiques et familles',dur:11,html:`<ul><li><b>alcool</b> : –OH → -ol</li><li><b>aldéhyde</b> : C=O en bout de chaîne → -al</li><li><b>cétone</b> : C=O dans la chaîne → -one</li><li><b>acide carboxylique</b> : –COOH → acide …-oïque</li><li><b>amine</b> : –NH₂ → -amine</li></ul>`,frame:p=>familles(p)},
 {title:'La spectroscopie infrarouge',dur:10,html:`<p>Un spectre IR donne la transmittance en fonction du nombre d’onde σ (cm⁻¹). Chaque type de liaison absorbe dans une zone caractéristique :</p><ul><li>O–H alcool : bande large vers 3 200–3 400 cm⁻¹ ;</li><li>O–H acide : bande très large, 2 500–3 200 cm⁻¹ ;</li><li>C=O : bande fine et intense vers 1 650–1 750 cm⁻¹ ;</li><li>C–H : vers 2 800–3 000 cm⁻¹.</li></ul>`,frame:p=>spectreIR(p,'ethanol')}];

/* exercice guidé */
const NAMES=[[4,[[2,1]],'2-méthylbutane'],[5,[[2,1]],'2-méthylpentane'],[5,[[3,1]],'3-méthylpentane'],[5,[[2,1],[3,1]],'2,3-diméthylpentane'],[6,[[2,1],[4,1]],'2,4-diméthylhexane'],[4,[[2,1],[2,1]],'2,2-diméthylbutane']].filter(x=>x[2]!=='2,2-diméthylbutane');
const EXO={kick:'Exercice',vars:()=>({nm:PICK(NAMES),fam:Math.floor(Math.random()*4),ir:PICK(['ethanol','propanone','acide'])}),stages:[
 {title:'Nommer un alcane',kind:'choice',html:`<p>Voici une molécule en écriture topologique (la chaîne ramifiée est en orange).</p>`,q:'Quel est son nom ?',opts:v=>[v.nm[2],v.nm[2].replace(/^(\d)/,m=>String(v.nm[0]-+m+1)),'hexane'].filter((x,i,a)=>a.indexOf(x)===i),a:0,hints:['Cherche la chaîne la plus longue, puis numérote pour avoir les plus petits indices.'],frame:(p,c,v)=>topo(160,200,v.nm[0],v.nm[1],1,{num:!!p})},
 {title:'La formule brute',kind:'num',html:v=>`<p>${v.nm[2]} est un alcane à ${v.nm[0]+v.nm[1].length} atomes de carbone.</p>`,q:'Combien d’atomes d’hydrogène contient-il ?',a:v=>2*(v.nm[0]+v.nm[1].length)+2,tol:.001,hints:['Alcane : C<sub>n</sub>H<sub>2n+2</sub>.'],frame:(p,c,v)=>topo(160,200,v.nm[0],v.nm[1])},
 {title:'Une famille',kind:'choice',html:v=>`<p>Voici une molécule.</p>`,q:'À quelle famille appartient-elle ?',opts:['alcool','aldéhyde','cétone','acide carboxylique'],a:v=>v.fam,hints:['Repère le groupe caractéristique, en rouge.','Un C=O en bout de chaîne : aldéhyde ; dans la chaîne : cétone.'],frame:(p,c,v)=>familles(1,v.fam)},
 {title:'Un spectre IR',kind:'choice',html:`<p>On analyse un liquide inconnu par spectroscopie infrarouge.</p>`,q:'Quelle liaison est révélée par la bande la plus marquée ?',opts:v=>['O–H (alcool)','C=O','O–H (acide), très large, avec C=O'],a:v=>({ethanol:0,propanone:1,acide:2})[v.ir],hints:['O–H : large vers 3 300 cm⁻¹ ; C=O : fine vers 1 700 cm⁻¹.'],frame:(p,c,v)=>spectreIR(1,v.ir,false)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Lire une formule topologique.</li><li>Nommer un alcane ramifié.</li><li>Reconnaître une famille par son groupe caractéristique.</li><li>Exploiter un spectre infrarouge.</li></ul></div><p>Dans <b>Manipuler</b>, identifie un flacon inconnu au spectromètre IR.</p>`,frame:p=>familles(1)}]};

/* paillasse : identifier un flacon au spectromètre IR */
const DEF={title:'Identifier un liquide par spectroscopie IR',kick:'Paillasse virtuelle : spectroscopie IR',
mission(){return{k:PICK(Object.keys(COMP))}},
init(){return{run:0,done:false,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un flacon a perdu son étiquette. Il contient de l’éthanol, de l’éthanal, de la propanone ou de l’acide éthanoïque. Enregistre son spectre IR, puis identifie sa <b>famille</b>.</p><p class="small">Indice : éthanal et propanone ont tous deux une liaison C=O. Tu peux aussi faire le test à la 2,4-DNPH (positif pour aldéhyde et cétone) et à la liqueur de Fehling (positif pour l’aldéhyde seulement).</p>`,
objs(){return[]},
draw(S,M){let s=S.run>0?spectreIR(Math.min(1,S.run),M.k,false):T(300,200,'Lance l’acquisition du spectre.',{s:18,c:'var(--mut)'});if(S.test)s+=T(300,395,S.test,{s:14,b:1,c:'var(--acc-ink)'});return s},
tick(dt,S){if(S.run>0&&S.run<1){S.run+=dt*.4;if(S.run>=1){S.run=1;S.done=true}return true}return false},
controls(S,M){return[{label:'Analyses',items:[{t:'Enregistrer le spectre IR',a:'run'},{t:'Test 2,4-DNPH',a:'dnph'},{t:'Test liqueur de Fehling',a:'feh'}]},{label:'Famille',items:['alcool','aldéhyde','cétone','acide carboxylique'].map((f,i)=>({t:f,a:'f'+i}))}]},
act(a,S,M,E){const c=COMP[M.k];if(a==='run'){S.run=.01;return E.say('Acquisition du spectre…')}
  if(a==='dnph'){S.dn=1;S.test=(c.fam==='aldéhyde'||c.fam==='cétone')?'2,4-DNPH : précipité jaune-orangé (groupe C=O d’aldéhyde ou de cétone)':'2,4-DNPH : pas de précipité';return true}
  if(a==='feh'){S.fe=1;S.test=c.fam==='aldéhyde'?'Fehling (chauffé) : précipité rouge brique (aldéhyde)':'Fehling : la solution reste bleue';return true}
  if(a[0]==='f'){const f=['alcool','aldéhyde','cétone','acide carboxylique'][+a[1]];S.ans.f=f;if(!S.done)return E.say('Enregistre d’abord le spectre.');return f===c.fam?E.ok('Exact : c’est '+c.n+' ('+f+').'):E.err('Regarde les bandes O–H (large) et C=O (fine, vers 1 700 cm⁻¹). Pour départager aldéhyde et cétone, utilise la liqueur de Fehling.','fam')}},
hint(S,M){if(!S.done)return 'Clique « Enregistrer le spectre IR ».';const c=COMP[M.k];if(c.b.includes('CO')&&!c.b.includes('OHac')&&!S.fe)return 'Il y a une bande C=O : aldéhyde ou cétone ? Fais le test à la liqueur de Fehling.';return 'Bande large vers 3 300 cm⁻¹ : O–H ; très large de 2 500 à 3 200 avec C=O : acide.'},
bilan(S,M,E){const c=COMP[M.k];return{items:[[S.done,'Spectre IR enregistré'],[S.ans.f===c.fam,'Famille identifiée',c.n+' : '+c.fam]],html:'<p class="small">Le spectre IR révèle les liaisons ; les tests chimiques départagent aldéhyde et cétone.</p>'}},
demo:[['a','run'],['f',(S,M)=>{S.run=1;S.done=true;S.ans.f=COMP[M.k].fam}]]};

window.CHAP={num:8,level:'premiere',chip:'8',theme:'matiere',themeName:'Première spé · Constitution et transformations de la matière',title:'Composés organiques',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
