{
/* Première spécialité · Chapitre 7 · Structure et polarité des molécules */
const {t:T,arrow,bubble,ease,seg,lerp}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const COL={H:'#f2f2f2',C:'#3a3f47',N:'#3b6fd8',O:'#e4572e',Cl:'#4caf50',F:'#9ad14b',S:'#e3c33b',B:'#e0a0a0'};
const CHI={H:2.20,C:2.55,N:3.04,O:3.44,F:3.98,Cl:3.16,S:2.58,Na:.93,K:.82,Br:2.96};
const nrm=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)};
const TET=[[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]].map(nrm),TRI=[[1,0,0],[-.5,.866,0],[-.5,-.866,0]],LIN=[[1,0,0],[-1,0,0]];
/* molécules : centre, ligands, directions, doublets non liants, type, géométrie, polaire */
const MOL={CH4:{c:'C',L:['H','H','H','H'],D:TET,E:0,ty:'AX₄',geo:'tétraédrique',pol:false,n:'méthane'},
 NH3:{c:'N',L:['H','H','H'],D:TET.slice(0,3),E:1,ED:[TET[3]],ty:'AX₃E',geo:'pyramidale',pol:true,n:'ammoniac'},
 H2O:{c:'O',L:['H','H'],D:TET.slice(0,2),E:2,ED:TET.slice(2),ty:'AX₂E₂',geo:'coudée',pol:true,n:'eau'},
 CO2:{c:'C',L:['O','O'],D:LIN,E:0,ty:'AX₂',geo:'linéaire',pol:false,n:'dioxyde de carbone',dbl:true},
 CH2O:{c:'C',L:['O','H','H'],D:TRI,E:0,ty:'AX₃',geo:'triangulaire plane',pol:true,n:'méthanal'},
 CCl4:{c:'C',L:['Cl','Cl','Cl','Cl'],D:TET,E:0,ty:'AX₄',geo:'tétraédrique',pol:false,n:'tétrachlorométhane'},
 HCl:{c:'Cl',L:['H'],D:[[1,0,0]],E:3,ED:[[-1,0,0],[0,1,0],[0,-1,0]],ty:'AX₁E₃',geo:'linéaire',pol:true,n:'chlorure d’hydrogène'}};
const FORM={CH4:'CH₄',NH3:'NH₃',H2O:'H₂O',CO2:'CO₂',CH2O:'CH₂O',CCl4:'CCl₄',HCl:'HCl'};
function ball(cx,cy,k,ang,tilt=.35,sc=90,lone=true){const m=MOL[k];const ca=Math.cos(ang),sa=Math.sin(ang),ct=Math.cos(tilt),st=Math.sin(tilt);
  const P=v=>{const x=v[0]*ca+v[2]*sa,z=-v[0]*sa+v[2]*ca,y=v[1]*ct-z*st,z2=v[1]*st+z*ct;return[cx+x*sc,cy-y*sc,z2]};
  const items=[[0,`<circle cx="${cx}" cy="${cy}" r="24" style="fill:${COL[m.c]};stroke:var(--ink);stroke-width:1.5"/>`+T(cx,cy+6,m.c,{s:15,b:1,c:m.c==='H'?'#222':'#fff'})]];
  m.L.forEach((a,i)=>{const [x,y,z]=P(m.D[i]);const r=a==='H'?14:20;items.push([z,`<line x1="${cx}" y1="${cy}" x2="${x}" y2="${y}" style="stroke:#777;stroke-width:${m.dbl?10:6}"/><circle cx="${x}" cy="${y}" r="${r}" style="fill:${COL[a]};stroke:var(--ink);stroke-width:1.5"/>`+T(x,y+5,a,{s:r>15?14:12,b:1,c:a==='H'?'#222':'#fff'})])});
  if(lone)(m.ED||[]).forEach(d=>{const [x,y,z]=P(d.map(q=>q*.7));items.push([z,`<ellipse cx="${x}" cy="${y}" rx="17" ry="11" transform="rotate(${Math.atan2(y-cy,x-cx)*180/Math.PI} ${x} ${y})" style="fill:rgba(250,200,60,.55);stroke:#c99a10"/>`])});
  items.sort((a,b)=>a[0]-b[0]);return items.map(q=>q[1]).join('')}
/* 1. formules */
function formules(p){let s=T(110,60,'brute',{s:14,c:'var(--mut)'})+T(110,100,'C₂H₄O₂',{s:26,b:1});
  if(p>.25){s+=T(300,60,'développée',{s:14,c:'var(--mut)'});const x=240,y=180;s+=`<path d="M${x} ${y}h40M${x+40} ${y-40}v80M${x+40} ${y}h50M${x+90} ${y}l0 0" style="stroke:var(--ink);stroke-width:2"/>`+T(x-10,y+5,'H',{s:18,b:1})+`<circle cx="${x+40}" cy="${y}" r="12" style="fill:var(--card)"/>`+T(x+40,y+5,'C',{s:18,b:1})+T(x+40,y-48,'H',{s:18,b:1})+T(x+40,y+62,'H',{s:18,b:1})+T(x+97,y+5,'C',{s:18,b:1})+`<path d="M${x+100} ${y-12}v-28M${x+106} ${y-12}v-28M${x+110} ${y}h30" style="stroke:var(--ink);stroke-width:2"/>`+T(x+103,y-48,'O',{s:18,b:1})+T(x+150,y+5,'O',{s:18,b:1})+`<path d="M${x+162} ${y}h22" style="stroke:var(--ink);stroke-width:2"/>`+T(x+194,y+5,'H',{s:18,b:1})}
  if(p>.55)s+=T(300,310,'semi-développée',{s:14,c:'var(--mut)'})+T(300,350,'CH₃ – COOH',{s:26,b:1});
  if(p>.8)s+=bubble(40,375,520,'acide éthanoïque : 3 façons d’écrire la même molécule');return s}
/* 2. Lewis */
function lewis(p){let s='';const x=300,y=190;s+=T(x,y+12,'O',{s:44,b:1});const k=ease(seg(p,.1,.5));
  s+=`<line x1="${x-70}" y1="${y+40}" x2="${x-22}" y2="${y+10}" style="stroke:var(--ink);stroke-width:3"/><line x1="${x+70}" y1="${y+40}" x2="${x+22}" y2="${y+10}" style="stroke:var(--ink);stroke-width:3"/>`+T(x-84,y+56,'H',{s:30,b:1})+T(x+84,y+56,'H',{s:30,b:1});
  if(k>0)s+=`<line x1="${x-18}" y1="${y-34}" x2="${x+18}" y2="${y-34}" style="stroke:var(--energie);stroke-width:4;opacity:${k}"/><line x1="${x-34}" y1="${y-22}" x2="${x-34}" y2="${y+4}" style="stroke:var(--energie);stroke-width:4;opacity:${k}" transform="rotate(-30 ${x-34} ${y-9})"/>`;
  if(p>.4)s+=T(x+120,y-40,'2 doublets non liants',{a:'start',s:14,b:1,c:'var(--energie)'})+T(x+120,y+70,'2 doublets liants',{a:'start',s:14,b:1});
  if(p>.7)s+=bubble(70,330,460,'O est entouré de 4 doublets : règle de l’octet ; H : règle du duet');return s}
/* 3. VSEPR : les doublets se repoussent */
function vsepr(p){const k=ease(seg(p,0,.6));let s='';const D=TET.map((d,i)=>{const t=[[.95,.3,0],[.9,-.3,.1],[.85,.1,-.4],[.9,0,.4]][i];return nrm(t.map((q,j)=>lerp(q,d[j],k)))});
  const ang=p*2.5,ca=Math.cos(ang),sa=Math.sin(ang);const P=v=>{const x=v[0]*ca+v[2]*sa;return[300+x*110,210-v[1]*110,-v[0]*sa+v[2]*ca]};
  const it=D.map(d=>{const [x,y,z]=P(d);return[z,`<line x1="300" y1="210" x2="${x}" y2="${y}" style="stroke:#999;stroke-width:3"/><ellipse cx="${(300+x)/2}" cy="${(210+y)/2}" rx="${30}" ry="18" transform="rotate(${Math.atan2(y-210,x-300)*180/Math.PI} ${(300+x)/2} ${(210+y)/2})" style="fill:rgba(80,140,230,.35);stroke:var(--mouvement)"/>`]});
  it.push([0,`<circle cx="300" cy="210" r="20" style="fill:${COL.C};stroke:var(--ink)"/>`]);it.sort((a,b)=>a[0]-b[0]);s+=it.map(q=>q[1]).join('');
  if(p>.6)s+=bubble(60,30,480,'les doublets se repoussent : ils s’écartent au maximum');if(p>.75)s+=T(300,390,'4 doublets → tétraèdre, angles de 109,5°',{b:1,s:17,c:'var(--acc-ink)'});return s}
/* 4. géométries */
function geometries(p){let s='';const L=['CH4','NH3','H2O','CO2'];L.forEach((k,i)=>{if(p<i*.18)return;const cx=80+i*147,cy=180;s+=ball(cx,cy,k,p*1.6+i,.35,52,true);s+=T(cx,300,FORM[k],{b:1,s:18})+T(cx,322,MOL[k].ty,{s:14,c:'var(--acc-ink)',b:1})+T(cx,344,MOL[k].geo,{s:13})});
  if(p>.85)s+=bubble(90,370,420,'les doublets non liants comptent dans la géométrie');return s}
/* 5. électronégativité */
function electroneg(p){let s='';const E=[['H',2.20],['C',2.55],['N',3.04],['O',3.44],['F',3.98],['Cl',3.16],['Na',.93]];E.forEach(([el,c],i)=>{const k=ease(seg(p,i*.08,i*.08+.4));const x=55+i*78;s+=`<rect x="${x-22}" y="${330-c*60*k}" width="44" height="${c*60*k}" rx="5" style="fill:${COL[el]||'#bbb'};stroke:var(--ink)"/>`+T(x,352,el,{b:1,s:16})+(k>.95?T(x,322-c*60,fr(c,2),{s:12,b:1}):'')});
  s+=`<line x1="20" x2="580" y1="330" y2="330" style="stroke:var(--ink)"/>`;if(p>.75)s+=bubble(70,30,460,'χ : capacité à attirer les électrons d’une liaison ; F est le plus électronégatif');return s}
/* 6. liaison polarisée */
function polarisee(p){let s='';const k=ease(seg(p,.2,.7));const xO=220,xH=380,y=200;const cx=lerp(300,250,k);
  s+=`<ellipse cx="${cx}" cy="${y}" rx="${lerp(70,90,k)}" ry="40" style="fill:rgba(250,200,60,.4);stroke:#c99a10"/>`;
  s+=`<circle cx="${xO}" cy="${y}" r="42" style="fill:${COL.O};stroke:var(--ink)"/>`+T(xO,y+8,'O',{s:24,b:1,c:'#fff'})+`<circle cx="${xH}" cy="${y}" r="26" style="fill:${COL.H};stroke:var(--ink)"/>`+T(xH,y+7,'H',{s:20,b:1});
  if(p>.6)s+=T(xO,y-55,'δ⁻',{s:24,b:1,c:'var(--mouvement)'})+T(xH,y-38,'δ⁺',{s:24,b:1,c:'var(--energie)'});
  if(p>.7)s+=T(300,310,'Δχ = 3,44 − 2,20 = 1,24',{s:20,b:1});if(p>.85)s+=T(300,345,'Δχ entre 0,4 et 1,7 : liaison polarisée',{s:16,c:'var(--acc-ink)',b:1});return s}
/* 7. molécule polaire ou non */
function polaire(p){let s='';s+=ball(160,190,'H2O',0,0,70,false)+ball(450,190,'CO2',0,0,70,false);
  if(p>.3)s+=`<circle cx="160" cy="190" r="6" style="fill:var(--mouvement)"/>`+T(140,182,'G⁻',{s:13,b:1,c:'var(--mouvement)'})+`<circle cx="${160+70*.577}" cy="190" r="6" style="fill:var(--energie)"/>`+T(160+70*.577+4,214,'G⁺',{s:13,b:1,c:'var(--energie)'});
  if(p>.5)s+=`<circle cx="450" cy="190" r="7" style="fill:var(--ink)"/>`+T(450,230,'G⁺ = G⁻',{s:13,b:1});
  if(p>.65)s+=T(160,330,'H₂O : polaire',{b:1,s:18,c:'var(--acc-ink)'})+T(450,330,'CO₂ : apolaire',{b:1,s:18});
  if(p>.8)s+=bubble(40,360,520,'polaire si les barycentres des charges δ⁺ et δ⁻ ne sont pas confondus');return s}
const SL_C=[
 {title:'Les formules d’une molécule',dur:8,html:`<ul><li><b>Brute</b> : nature et nombre des atomes.</li><li><b>Développée</b> : toutes les liaisons covalentes.</li><li><b>Semi-développée</b> : sans les liaisons avec H.</li></ul><p class="small">Aucune ne montre la géométrie réelle.</p>`,frame:formules},
 {title:'Le schéma de Lewis',dur:8,html:`<p>Il représente les <b>doublets liants</b> (liaisons) et <b>non liants</b> de la couche de valence.</p><p>Chaque atome tend à s’entourer de 4 doublets (règle de l’<b>octet</b>) ; l’hydrogène, d’un seul (règle du <b>duet</b>).</p><p class="small">Une charge formelle ⊕ ou ⊖ indique un électron en moins ou en trop ; une lacune (rectangle) un doublet manquant.</p>`,frame:lewis},
 {title:'La théorie VSEPR',dur:9,html:`<p>Les doublets de la couche de valence, chargés négativement, se <b>repoussent</b> : ils s’orientent pour être le plus éloignés possible.</p><p>On compte autour de l’atome central A les atomes liés X et les doublets non liants E. Une liaison double compte pour une seule direction.</p>`,frame:vsepr},
 {title:'La géométrie des molécules',dur:10,html:`<ul><li>AX₄ (CH₄) : tétraédrique, 109,5°</li><li>AX₃E (NH₃) : pyramidale</li><li>AX₂E₂ (H₂O) : coudée</li><li>AX₃ (CH₂O) : triangulaire plane, 120°</li><li>AX₂ (CO₂) : linéaire, 180°</li></ul><p class="small">En représentation de Cram : trait plein dans le plan, triangle plein en avant, triangle hachuré en arrière.</p>`,frame:geometries},
 {title:'L’électronégativité',dur:8,html:`<p>L’électronégativité χ d’un élément traduit sa capacité à attirer les électrons d’une liaison.</p><p>Dans la classification, elle augmente de gauche à droite et de bas en haut. Le fluor est le plus électronégatif.</p>`,frame:electroneg},
 {title:'Liaison polarisée',dur:8,html:`<p>On calcule Δχ entre les deux atomes :</p><ul><li>Δχ &lt; 0,4 : liaison non polarisée ;</li><li>0,4 ≤ Δχ &lt; 1,7 : liaison <b>polarisée</b>, charges partielles δ⁻ (atome le plus électronégatif) et δ⁺ ;</li><li>Δχ ≥ 1,7 : liaison ionique.</li></ul>`,frame:polarisee},
 {title:'Molécule polaire ou apolaire',dur:9,html:`<p>Une molécule est <b>polaire</b> si elle a des liaisons polarisées et si le barycentre G⁺ des charges δ⁺ n’est pas confondu avec celui G⁻ des charges δ⁻.</p><p>CO₂ a deux liaisons polarisées, mais par symétrie G⁺ = G⁻ : elle est apolaire. H₂O, coudée, est polaire.</p>`,frame:polaire}];

/* exercice guidé */
const KEYS=['NH3','H2O','CH4','CO2','CH2O','HCl'];
const EXO={kick:'Exercice',vars:()=>({k:PICK(KEYS)}),stages:[
 {title:v=>'La molécule '+FORM[v.k],kind:'num',html:v=>`<p>Molécule de ${MOL[v.k].n}, ${FORM[v.k]}. Atome central : ${MOL[v.k].c}.</p>`,q:'Combien d’atomes sont liés à l’atome central ?',a:v=>MOL[v.k].L.length,tol:.001,hints:['Compte les atomes autour de l’atome central.'],frame:(p,c,v)=>ball(300,200,v.k,p*2,.35,110,false)},
 {title:'Les doublets non liants',kind:'num',html:v=>`<p>Schéma de Lewis de ${FORM[v.k]} : l’atome ${MOL[v.k].c} respecte la règle de l’octet.</p>`,q:'Combien de doublets non liants porte l’atome central ?',a:v=>MOL[v.k].E,tol:.001,hints:v=>['4 doublets au total autour de l’atome central (une double liaison compte pour 2 doublets).','Doublets non liants = 4 − doublets liants.'],frame:(p,c,v)=>ball(300,200,v.k,p*2,.35,110,true)},
 {title:'La géométrie',kind:'choice',html:v=>`<p>${FORM[v.k]} est de type ${MOL[v.k].ty}.</p>`,q:'Quelle est sa géométrie ?',opts:['tétraédrique','pyramidale','coudée','triangulaire plane','linéaire'],a:v=>['tétraédrique','pyramidale','coudée','triangulaire plane','linéaire'].indexOf(MOL[v.k].geo),hints:['Les doublets se repoussent au maximum ; seule la position des atomes définit la forme.'],frame:(p,c,v)=>ball(300,200,v.k,p*2+1,.35,110,true)},
 {title:'Les liaisons',kind:'choice',html:v=>`<p>χ(H) = 2,20 ; χ(C) = 2,55 ; χ(N) = 3,04 ; χ(O) = 3,44 ; χ(Cl) = 3,16.</p>`,q:v=>'La liaison '+MOL[v.k].c+'–'+MOL[v.k].L[0]+' est-elle polarisée ?',opts:['oui','non'],a:v=>Math.abs(CHI[MOL[v.k].c]-CHI[MOL[v.k].L[0]])>=.4?0:1,hints:['Calcule Δχ et compare à 0,4.'],frame:(p,c,v)=>ball(300,200,v.k,1,.35,110,false)},
 {title:'La polarité',kind:'choice',html:v=>`<p>${FORM[v.k]} est ${MOL[v.k].geo}.</p>`,q:'La molécule est-elle polaire ?',opts:['polaire','apolaire'],a:v=>MOL[v.k].pol?0:1,hints:['Liaisons polarisées ? Si oui, la géométrie rend-elle G⁺ et G⁻ confondus ?'],frame:(p,c,v)=>ball(300,200,v.k,p*2,.35,110,true)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Écrire les formules d’une molécule.</li><li>Compter doublets liants et non liants.</li><li>Prévoir une géométrie avec la VSEPR.</li><li>Repérer une liaison polarisée et une molécule polaire.</li></ul></div><p>Dans <b>Manipuler</b>, fais tourner les modèles moléculaires.</p>`,frame:p=>geometries(1)}]};

/* paillasse : modèles moléculaires à faire tourner */
const DEF={title:'Modèles moléculaires',kick:'Paillasse virtuelle : géométrie et polarité',
mission(){return{k:PICK(Object.keys(MOL))}},
init(){return{ang:0,spin:true,lone:false,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> voici le modèle moléculaire de <b>${MOL[M.k].n}</b> (${FORM[M.k]}). Fais-le tourner, affiche les doublets non liants, puis indique son <b>type VSEPR</b>, sa <b>géométrie</b> et s’il est <b>polaire</b>.</p>`,
objs(){return[]},
draw(S,M){let s=ball(300,200,M.k,S.ang,.4,120,S.lone);s+=T(300,390,FORM[M.k]+' · '+MOL[M.k].n,{s:16,b:1});return s},
tick(dt,S){if(S.spin){S.ang+=dt*.8;return true}return false},
controls(S,M){return[{label:'Modèle',items:[{t:S.spin?'⏸ Arrêter':'▶ Tourner',a:'spin'},{t:S.lone?'Masquer les doublets':'Afficher les doublets non liants',a:'lone'}]},{label:'Géométrie',items:['tétraédrique','pyramidale','coudée','triangulaire plane','linéaire'].map((g,i)=>({t:g,a:'g'+i}))},{label:'Polarité',items:[{t:'polaire',a:'p1'},{t:'apolaire',a:'p0'}]}]},
act(a,S,M,E){const G=['tétraédrique','pyramidale','coudée','triangulaire plane','linéaire'];if(a==='spin'){S.spin=!S.spin;return true}if(a==='lone'){S.lone=!S.lone;S.seen=1;return true}
  if(a[0]==='g'){const g=G[+a[1]];S.ans.g=g;return g===MOL[M.k].geo?E.ok('Oui : '+MOL[M.k].ty+', géométrie '+g+'.'):E.err('Compte les atomes liés X et les doublets non liants E autour de '+MOL[M.k].c+'.','geo')}
  if(a[0]==='p'){S.ans.p=a[1]==='1';return S.ans.p===MOL[M.k].pol?E.ok(MOL[M.k].pol?'Polaire : G⁺ et G⁻ ne sont pas confondus.':'Apolaire : la symétrie confond G⁺ et G⁻ (ou les liaisons ne sont pas polarisées).'):E.err('Regarde si les liaisons sont polarisées, puis si la forme est symétrique.','pol')}},
hint(S,M){if(!S.seen)return 'Affiche les doublets non liants : ils comptent pour la géométrie.';return 'Type '+MOL[M.k].ty+' : '+MOL[M.k].L.length+' atome(s) lié(s) et '+MOL[M.k].E+' doublet(s) non liant(s).'},
bilan(S,M,E){return{items:[[!!S.seen,'Doublets non liants observés'],[S.ans.g===MOL[M.k].geo,'Géométrie trouvée',MOL[M.k].ty+' : '+MOL[M.k].geo],[S.ans.p===MOL[M.k].pol,'Polarité trouvée',MOL[M.k].pol?'polaire':'apolaire']],html:''}},
demo:[['a','lone'],['f',(S,M)=>{S.ans.g=MOL[M.k].geo;S.ans.p=MOL[M.k].pol}]]};

window.CHAP={num:7,level:'premiere',chip:'7',theme:'matiere',themeName:'Première spé · Constitution et transformations de la matière',title:'Structure et polarité des molécules',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
