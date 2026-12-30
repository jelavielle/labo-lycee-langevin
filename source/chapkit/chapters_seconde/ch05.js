{
/* Seconde · Chapitre 5 · Les atomes */
const {t:T,arrow,bubble,ease,seg,lerp}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const SUP=n=>String(n).replace(/\d/g,c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c]),SUB=n=>String(n).replace(/\d/g,c=>'₀₁₂₃₄₅₆₇₈₉'[c]);
const EL=[null,['H','hydrogène',1],['He','hélium',4],['Li','lithium',7],['Be','béryllium',9],['B','bore',11],['C','carbone',12],['N','azote',14],['O','oxygène',16],['F','fluor',19],['Ne','néon',20],['Na','sodium',23],['Mg','magnésium',24],['Al','aluminium',27],['Si','silicium',28],['P','phosphore',31],['S','soufre',32],['Cl','chlore',35],['Ar','argon',40]];
const nuc=(A,Z,X)=>SUP(A)+SUB(Z)+X;
const conf=Z=>{const sh=[['1s',2],['2s',2],['2p',6],['3s',2],['3p',6]];let r=Z,o=[];for(const [n,m] of sh){if(r<=0)break;const k=Math.min(r,m);o.push(n+SUP(k));r-=k}return o.join(' ')};
/* dessin d’un noyau + électrons */
function atome(cx,cy,Zp,Nn,Ne,R=110,t=0,k=1){let s='';const nn=Zp+Nn;for(let i=0;i<nn;i++){const a=i*2.4,r=4*Math.sqrt(i);s+=`<circle cx="${cx+r*Math.cos(a)}" cy="${cy+r*Math.sin(a)}" r="6" style="fill:${i<Zp*(nn?1:0)&&i%2===0&&i/2<Zp||(i<Zp&&Nn===0)?'var(--mouvement)':'#999'};stroke:var(--ink);stroke-width:.8"/>`}
  for(let i=0;i<Ne;i++){const a=t*2+i*2*Math.PI/Ne,r=R*(i<2?.45:i<10?.75:1);s+=`<circle cx="${cx+r*Math.cos(a)*k}" cy="${cy+r*Math.sin(a)}" r="5" style="fill:var(--acc)"/>`}return s}
function nucleus(cx,cy,Z,N,r0=5){let s='';const tot=Z+N;const list=[];for(let i=0;i<tot;i++)list.push(i%2===0&&list.filter(x=>x).length<Z||tot-i<=Z-list.filter(x=>x).length);
  list.forEach((pr,i)=>{const a=i*2.4,r=r0*.9*Math.sqrt(i);s+=`<circle cx="${cx+r*Math.cos(a)}" cy="${cy+r*Math.sin(a)}" r="${r0+1}" style="fill:${pr?'var(--mouvement)':'#aaa'};stroke:var(--ink);stroke-width:.8"/>`});return s}
/* 1. constitution */
function constit(p){let s=`<circle cx="230" cy="210" r="150" style="fill:#e8f0fa;opacity:.6"/>`+nucleus(230,210,6,6,6);const n=Math.floor(ease(seg(p,.2,.6))*6);for(let i=0;i<n;i++){const a=p*8+i*1.3,r=60+(i*37%80);s+=`<circle cx="${230+r*Math.cos(a)}" cy="${210+r*Math.sin(a)}" r="5" style="fill:var(--acc)"/>`}
  s+=`<circle cx="450" cy="120" r="8" style="fill:var(--mouvement)"/>`+T(470,125,'proton : charge +e',{s:13,b:1,a:'start'})+`<circle cx="450" cy="160" r="8" style="fill:#aaa"/>`+T(470,165,'neutron : neutre',{s:13,b:1,a:'start'})+`<circle cx="450" cy="200" r="6" style="fill:var(--acc)"/>`+T(470,205,'électron : charge −e',{s:13,b:1,a:'start'});
  if(p>.7)s+=T(470,260,'Z protons, Z électrons :',{s:13,a:'start'})+T(470,280,'l’atome est neutre',{s:13,b:1,a:'start',c:'var(--acc-ink)'});return s}
/* 2. structure lacunaire */
function lacunaire(p){let s='';const k=ease(seg(p,0,.6));s+=`<ellipse cx="300" cy="230" rx="${260*k}" ry="${150*k}" style="fill:#d9ead3;stroke:var(--matiere);stroke-width:2"/>`;if(p>.3)s+=`<circle cx="300" cy="230" r="2" style="fill:var(--mouvement)"/>`+arrow(330,160,303,226,'var(--mouvement)')+T(340,150,'une bille au centre du stade',{s:14,b:1,a:'start',c:'var(--mouvement)'});
  if(p>.65)s+=T(300,40,'r_{atome} ≈ 10⁻¹⁰ m ; r_{noyau} ≈ 10⁻¹⁵ m',{s:17,b:1})+T(300,68,'rapport ≈ 10⁵ : l’atome est essentiellement vide',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 3. notation */
function notation(p,A=23,Z=11,X='Na'){let s=T(220,230,X,{s:90,b:1});if(p>.2)s+=T(150,175,String(A),{s:36,b:1,c:'var(--energie)'})+T(150,270,String(Z),{s:36,b:1,c:'var(--mouvement)'});
  if(p>.4)s+=T(330,140,'A = '+A+' : nombre de nucléons',{s:16,b:1,c:'var(--energie)',a:'start'});if(p>.6)s+=T(330,280,'Z = '+Z+' : nombre de protons',{s:16,b:1,c:'var(--mouvement)',a:'start'});if(p>.8)s+=T(330,210,'N = A − Z = '+(A-Z)+' neutrons',{s:16,b:1,a:'start'});return s}
/* 4. isotopes */
function isotopes(p){let s='';[[6,6,12],[6,7,13],[6,8,14]].forEach(([Z,N,A],i)=>{if(p<i*.25)return;const x=110+i*190;s+=nucleus(x,190,Z,N,7)+T(x,300,nuc(A,Z,'C'),{s:24,b:1})+T(x,330,N+' neutrons',{s:13,c:'var(--mut)'})});if(p>.8)s+=T(300,60,'isotopes : même Z, A différents',{s:18,b:1,c:'var(--acc-ink)'});return s}
/* 5. configuration électronique */
function config(p,Z=11){const sh=[['1s',2],['2s',2],['2p',6],['3s',2],['3p',6]];let s='';let n=Math.floor(ease(seg(p,0,.8))*Z+.0001);let r=n;sh.forEach(([lab,m],i)=>{const y=340-i*60;const x0=120;s+=T(80,y+6,lab,{s:16,b:1});for(let b=0;b<m/2;b++){const bx=x0+b*60;s+=`<rect x="${bx}" y="${y-20}" width="50" height="36" rx="4" style="fill:none;stroke:var(--ink);stroke-width:1.5"/>`;
   for(let e=0;e<2;e++){const idx=e===0?b:m/2+b;const fill=Math.max(0,Math.min(m,r));if(idx<fill)s+=arrow(bx+15+e*20,e?y-12:y+10,bx+15+e*20,e?y+10:y-12,e?'var(--mouvement)':'var(--acc)')}}r-=m});
  s+=T(470,80,nuc(EL[Z][2],Z,EL[Z][0]),{s:28,b:1})+T(470,130,'Z = '+Z+' électrons',{s:14});if(p>.85)s+=T(470,190,conf(Z),{s:18,b:1,c:'var(--acc-ink)'})+T(470,230,'valence : couche n = 3',{s:13,c:'var(--mut)'});return s}
/* 6. tableau périodique (3 premières lignes) */
function tableau(p,hl=11){let s='';const pos=Z=>Z<=2?[0,Z===1?0:17]:Z<=10?[1,Z<=4?Z-3:Z+7]:[2,Z<=12?Z-11:Z-1];const cols=[0,1,12,13,14,15,16,17];
  for(let Z=1;Z<=18;Z++){if(Z/18>ease(seg(p,0,.6))+.01)continue;const [r,c]=pos(Z);const ci=cols.indexOf(c);const x=40+ci*66,y=80+r*80;s+=`<rect x="${x}" y="${y}" width="60" height="70" rx="6" style="fill:${Z===hl?'#ffe2b8':'#fff'};stroke:var(--ink)"/>`+T(x+30,y+20,String(Z),{s:11,c:'var(--mut)'})+T(x+30,y+48,EL[Z][0],{s:20,b:1})}
  if(p>.65)s+=T(300,360,'ligne = période (couche externe n) ; colonne = même nombre d’électrons de valence',{s:13,b:1,c:'var(--acc-ink)'});if(p>.8)s+=T(300,390,'Na : 1s² 2s² 2p⁶ 3s¹ → 3ᵉ période, 1ʳᵉ colonne',{s:14,b:1});return s}

const SL_C=[
 {title:'La constitution de l’atome',dur:9,html:`<p>Un atome est formé :</p><ul><li>d’un <b>noyau</b> chargé positivement, fait de <b>nucléons</b> : protons (charge +e) et neutrons (neutres) ;</li><li>d’<b>électrons</b> (charge −e) autour du noyau.</li></ul><p>Il est <b>électriquement neutre</b> : autant d’électrons que de protons. e = 1,6 × 10⁻¹⁹ C.</p>`,frame:constit},
 {title:'Une structure lacunaire',dur:9,html:`<p>Le rayon de l’atome (environ 10⁻¹⁰ m) est environ <b>100 000 fois</b> plus grand que celui du noyau (environ 10⁻¹⁵ m) : l’atome est essentiellement vide.</p>`,frame:lacunaire},
 {title:'L’écriture conventionnelle du noyau',dur:10,html:`<p>Le noyau de l’élément X se note avec A en haut à gauche et Z en bas à gauche :</p><ul><li>Z : numéro atomique, nombre de protons ;</li><li>A : nombre de masse, nombre de nucléons ;</li><li>N = A − Z : nombre de neutrons.</li></ul><p>m<sub>atome</sub> ≈ A × m<sub>nucléon</sub>, avec m<sub>nucléon</sub> = 1,67 × 10⁻²⁷ kg.</p>`,frame:p=>notation(p)},
 {title:'Les isotopes',dur:8,html:`<p>Des noyaux de même Z mais de A différents sont des <b>isotopes</b> du même élément : ils ont le même nombre de protons mais pas le même nombre de neutrons.</p>`,frame:isotopes},
 {title:'La configuration électronique',dur:12,html:`<p>Les électrons se répartissent en sous-couches, remplies dans l’ordre :</p><p><b>1s → 2s → 2p → 3s → 3p</b></p><p>s : 2 électrons au plus ; p : 6 au plus. Les électrons de la couche la plus externe sont les <b>électrons de valence</b>.</p>`,frame:p=>config(p)},
 {title:'Le tableau périodique',dur:10,html:`<p>Les éléments sont classés par Z croissant. La <b>période</b> (ligne) correspond à la couche externe ; une <b>colonne</b> regroupe des éléments ayant le même nombre d’électrons de valence, aux propriétés chimiques voisines.</p>`,frame:p=>tableau(p)}];

/* exercice guidé */
const NUCS=[[23,11],[27,13],[35,17],[32,16],[24,12],[19,9],[16,8],[14,7],[12,6],[31,15]];
const EXO={kick:'Exercice',vars:()=>{const [A,Z]=PICK(NUCS);return{A,Z,X:EL[Z][0]}},stages:[
 {title:'Les protons',kind:'num',html:v=>`<p>On considère le noyau <b>${nuc(v.A,v.Z,v.X)}</b>.</p>`,q:'Combien de protons contient-il ?',a:v=>v.Z,tol:.001,hints:['Z, en bas à gauche.'],frame:(p,c,v)=>notation(1,v.A,v.Z,v.X)},
 {title:'Les neutrons',kind:'num',html:v=>`<p>Noyau ${nuc(v.A,v.Z,v.X)}.</p>`,q:'Combien de neutrons ?',a:v=>v.A-v.Z,tol:.001,hints:['N = A − Z.'],frame:(p,c,v)=>notation(1,v.A,v.Z,v.X)},
 {title:'Masse de l’atome',kind:'num',html:v=>`<p>Noyau ${nuc(v.A,v.Z,v.X)} ; m<sub>nucléon</sub> = 1,67 × 10⁻²⁷ kg.</p>`,q:'Masse approchée de l’atome (écris par exemple 3,8×10^-26) ?',u:'kg',a:v=>v.A*1.67e-27,tol:.02,hints:['m ≈ A × m<sub>nucléon</sub> : la masse des électrons est négligeable.'],frame:(p,c,v)=>notation(1,v.A,v.Z,v.X)},
 {title:'Configuration électronique',kind:'choice',html:v=>`<p>Atome de ${EL[v.Z][1]} (Z = ${v.Z}).</p>`,q:'Sa configuration électronique est :',opts:v=>{const c=[conf(v.Z),conf(v.Z+1),conf(Math.max(1,v.Z-1))];return v.Z%3===0?c:v.Z%3===1?[c[1],c[0],c[2]]:[c[2],c[1],c[0]]},a:v=>v.Z%3===0?0:v.Z%3===1?1:2,hints:['Remplis 1s, 2s, 2p, 3s, 3p dans l’ordre avec Z électrons.'],frame:(p,c,v)=>p?config(1,v.Z):''},
 {title:'Électrons de valence',kind:'num',html:v=>`<p>${EL[v.Z][1]} : ${conf(v.Z)}.</p>`,q:'Combien d’électrons de valence ?',a:v=>v.Z<=2?v.Z:v.Z<=10?v.Z-2:v.Z-10,tol:.001,hints:['Compte les électrons de la couche de plus grand n.'],frame:(p,c,v)=>config(1,v.Z)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Décrire un atome et son noyau.</li><li>Exploiter l’écriture conventionnelle.</li><li>Écrire une configuration électronique et situer un élément.</li></ul></div><p>Dans <b>Manipuler</b>, construis des atomes et des ions.</p>`,frame:p=>tableau(1)}]};

/* paillasse : construire un atome ou un ion */
const TGT=[[23,11,0],[23,11,1],[35,17,0],[35,17,-1],[37,17,0],[24,12,2],[16,8,-2],[27,13,3],[12,6,0],[13,6,0],[19,9,-1],[40,18,0]];
const DEF={title:'Construire un atome ou un ion',kick:'Paillasse virtuelle : atomistique',
mission(){const L=[...TGT].sort(()=>Math.random()-.5).slice(0,3);return{L}},
init(){return{i:0,p:0,n:0,e:0,done:0,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> construis successivement les trois entités demandées en ajoutant protons, neutrons et électrons. Valide chacune quand elle est complète.</p><p>${M.L.map((t,i)=>`<b>${i+1}.</b> ${nuc(t[0],t[1],EL[t[1]][0])}${t[2]?(Math.abs(t[2])>1?SUP(Math.abs(t[2])):'')+(t[2]>0?'⁺':'⁻'):''}`).join(' &nbsp; ')}</p>`,
objs(){return[]},
draw(S,M,E){const t=M.L[Math.min(S.i,2)];let s=`<circle cx="230" cy="220" r="170" style="fill:#eef4fb"/>`+(S.p+S.n?nucleus(230,220,S.p,S.n,6):'');for(let i=0;i<S.e;i++){const r=i<2?70:i<10?115:155;const k=i<2?2:i<10?8:8;const j=i<2?i:i<10?i-2:i-10;const a=j*2*Math.PI/k+(i<2?0:i<10?.2:.4);s+=`<circle cx="${230+r*Math.cos(a)}" cy="${220+r*Math.sin(a)}" r="6" style="fill:var(--acc)"/>`}
  [70,115,155].forEach(r=>s+=`<circle cx="230" cy="220" r="${r}" style="fill:none;stroke:var(--line);stroke-dasharray:4 4"/>`);
  const q=S.p-S.e;s+=T(500,70,'cible '+(Math.min(S.i,2)+1)+'/3',{s:13,c:'var(--mut)'})+T(500,110,nuc(t[0],t[1],EL[t[1]][0])+(t[2]?(Math.abs(t[2])>1?SUP(Math.abs(t[2])):'')+(t[2]>0?'⁺':'⁻'):''),{s:30,b:1});
  s+=T(500,180,'protons : '+S.p,{s:15,b:1,c:'var(--mouvement)'})+T(500,205,'neutrons : '+S.n,{s:15,b:1})+T(500,230,'électrons : '+S.e,{s:15,b:1,c:'var(--acc-ink)'})+T(500,270,'charge : '+(q===0?'0':(q>0?'+':'−')+(Math.abs(q)>1?Math.abs(q):'')+'e'),{s:15,b:1});
  if(S.i>=3)s+=T(500,330,'les trois sont réussies !',{s:15,b:1,c:'var(--matiere)'});return s},
controls(S,M){return[{label:'Protons',items:[{t:'+ p',a:'p+'},{t:'− p',a:'p-'}]},{label:'Neutrons',items:[{t:'+ n',a:'n+'},{t:'− n',a:'n-'},{t:'+5 n',a:'n5'}]},{label:'Électrons',items:[{t:'+ e⁻',a:'e+'},{t:'− e⁻',a:'e-'}]},{label:'',items:[{t:'Valider cette entité',a:'ok'}]}]},
act(a,S,M,E){if(S.i>=3)return E.say('Mission terminée : clique sur « Terminer ».');const d={'p+':['p',1],'p-':['p',-1],'n+':['n',1],'n-':['n',-1],'n5':['n',5],'e+':['e',1],'e-':['e',-1]}[a];if(d){S[d[0]]=Math.max(0,Math.min(40,S[d[0]]+d[1]));return true}
  if(a==='ok'){const t=M.L[S.i];const okp=S.p===t[1],okn=S.n===t[0]-t[1],oke=S.e===t[1]-t[2];if(okp&&okn&&oke){S.i++;S.done++;Object.assign(S,{p:0,n:0,e:0});return S.i>=3?E.ok('Bravo, les trois entités sont correctes !'):E.ok('Correct ! Passe à la suivante.')}
   return E.err(!okp?'Le nombre de protons est donné par Z.':!okn?'Neutrons : N = A − Z.':'Électrons : un ion positif a perdu des électrons, un ion négatif en a gagné.','build')}},
hint(S,M){const t=M.L[Math.min(S.i,2)];return 'Z = '+t[1]+' protons ; N = A − Z ; électrons = Z − charge.'},
bilan(S,M,E){return{items:[[S.done>=1,'Première entité construite'],[S.done>=2,'Deuxième entité construite'],[S.done>=3,'Troisième entité construite']],html:'<p class="small">Un ion se forme en perdant ou en gagnant des électrons : le noyau ne change pas.</p>'}},
demo:[...[0,1,2].map(k=>['f',(S,M,B)=>{const t=M.L[S.i];S.p=t[1];S.n=t[0]-t[1];S.e=t[1]-t[2];B.act('ok')}])]};

window.CHAP={num:5,level:'seconde',chip:'5',theme:'matiere',themeName:'Seconde · Constitution et transformations de la matière',title:'Les atomes',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
