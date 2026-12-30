{
/* Seconde · Chapitre 6 · Structure électronique et stabilité */
const {t:T,arrow,bubble,ease,seg,lerp}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const SUP=n=>String(n).replace(/\d/g,c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c]);
const EL=[null,['H','hydrogène'],['He','hélium'],['Li','lithium'],['Be','béryllium'],['B','bore'],['C','carbone'],['N','azote'],['O','oxygène'],['F','fluor'],['Ne','néon'],['Na','sodium'],['Mg','magnésium'],['Al','aluminium'],['Si','silicium'],['P','phosphore'],['S','soufre'],['Cl','chlore'],['Ar','argon']];
const conf=Z=>{const sh=[['1s',2],['2s',2],['2p',6],['3s',2],['3p',6]];let r=Z,o=[];for(const [n,m] of sh){if(r<=0)break;const k=Math.min(r,m);o.push(n+SUP(k));r-=k}return o.join(' ')||'—'};
const val=Z=>Z<=2?Z:Z<=10?Z-2:Z-10;
const ionCharge=Z=>{const v=val(Z);if(Z===2||Z===10||Z===18)return 0;if(Z<=4||(Z>=11&&Z<=13)||Z===3)return v;if(Z===1)return 1;return v>=5?v-8:0};
const chg=q=>q===0?'':(Math.abs(q)>1?SUP(Math.abs(q)):'')+(q>0?'⁺':'⁻');
/* couches électroniques en cercles */
function shells(cx,cy,ne,R=[40,75,110],col='var(--acc)'){let s=`<circle cx="${cx}" cy="${cy}" r="16" style="fill:var(--mouvement)"/>`;const cap=[2,8,8];let r=ne;R.forEach((rr,i)=>{s+=`<circle cx="${cx}" cy="${cy}" r="${rr}" style="fill:none;stroke:var(--line);stroke-dasharray:4 4"/>`;const k=Math.max(0,Math.min(cap[i],r));for(let j=0;j<k;j++){const a=-Math.PI/2+j*2*Math.PI/cap[i];s+=`<circle cx="${cx+rr*Math.cos(a)}" cy="${cy+rr*Math.sin(a)}" r="6" style="fill:${col}"/>`}r-=cap[i]});return s}
/* 1. familles */
function familles(p){let s='';const F=[['alcalins','1 électron de valence',[3,11],'#f6d2a8'],['halogènes','7 électrons de valence',[9,17],'#cfe8c4'],['gaz nobles','couche externe pleine',[2,10,18],'#d6e4f5']];
  F.forEach(([n,d,Zs,c],i)=>{if(p<i*.25)return;const x=100+i*200;s+=`<rect x="${x-80}" y="60" width="160" height="${70+Zs.length*60}" rx="10" style="fill:${c};stroke:var(--ink)"/>`+T(x,88,n,{s:16,b:1})+T(x,108,d,{s:11});Zs.forEach((Z,j)=>s+=T(x,150+j*60,EL[Z][0],{s:24,b:1})+T(x,172+j*60,conf(Z),{s:11}))});
  if(p>.85)s+=T(300,380,'même colonne : même nombre d’électrons de valence, propriétés voisines',{s:14,b:1,c:'var(--acc-ink)'});return s}
/* 2. gaz nobles stables */
function nobles(p){let s=shells(150,210,2,[45])+T(150,330,'He : duet',{s:15,b:1})+shells(430,210,10)+T(430,350,'Ne : octet',{s:15,b:1});if(p>.5)s+=T(300,40,'gaz nobles : couche externe saturée, très stables',{s:17,b:1,c:'var(--acc-ink)'});return s}
/* 3. formation d’un ion */
function ion(p,Z=11){const q=ionCharge(Z);const ne0=Z,ne1=Z-q;const k=ease(seg(p,.3,.7));const ne=Math.round(lerp(ne0,ne1,k));let s=shells(220,210,ne);
  if(q>0&&k>0&&k<1)s+=`<circle cx="${220+110+40*k}" cy="${210-60*k}" r="6" style="fill:var(--acc)"/>`;s+=T(480,110,EL[Z][0]+' : '+conf(Z),{s:15,b:1});if(p>.7)s+=T(480,160,EL[Z][0]+chg(q)+' : '+conf(Z-q),{s:15,b:1,c:'var(--acc-ink)'})+T(480,200,q>0?'perd '+q+' électron'+(q>1?'s':''):'gagne '+(-q)+' électron'+(q<-1?'s':''),{s:14});
  if(p>.85)s+=T(480,250,'même configuration que '+EL[[2,10,18].find(n=>n===Z-q)||2][0],{s:14,b:1,c:'var(--matiere)'});return s}
/* 4. tableau récapitulatif des ions */
function ions(p){let s='';const L=[[3,'Li⁺'],[11,'Na⁺'],[12,'Mg²⁺'],[13,'Al³⁺'],[8,'O²⁻'],[9,'F⁻'],[16,'S²⁻'],[17,'Cl⁻']];L.forEach(([Z,t],i)=>{if(p<i*.1)return;const x=80+(i%4)*145,y=110+Math.floor(i/4)*140;s+=`<rect x="${x-55}" y="${y-45}" width="110" height="100" rx="10" style="fill:${i<4?'#f6d2a8':'#cfe8c4'};stroke:var(--ink)"/>`+T(x,y,t,{s:26,b:1})+T(x,y+35,EL[Z][0]+' (Z = '+Z+')',{s:12})});
  if(p>.85)s+=T(300,390,'métaux : cations ; non-métaux : anions',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* Lewis */
const pair=(x,y,a)=>{const dx=Math.cos(a),dy=Math.sin(a),px=-dy*9,py=dx*9;return `<line x1="${x+dx*24+px}" y1="${y+dy*24+py}" x2="${x+dx*24-px}" y2="${y+dy*24-py}" style="stroke:var(--ink);stroke-width:3"/>`};
const bond=(a,b,dbl=false)=>{const L=Math.hypot(b[0]-a[0],b[1]-a[1]),u=[(b[0]-a[0])/L,(b[1]-a[1])/L];const p=[a[0]+u[0]*20,a[1]+u[1]*20],q=[b[0]-u[0]*20,b[1]-u[1]*20];if(!dbl)return `<line x1="${p[0]}" y1="${p[1]}" x2="${q[0]}" y2="${q[1]}" style="stroke:var(--ink);stroke-width:3"/>`;const n=[-u[1]*5,u[0]*5];return `<line x1="${p[0]+n[0]}" y1="${p[1]+n[1]}" x2="${q[0]+n[0]}" y2="${q[1]+n[1]}" style="stroke:var(--ink);stroke-width:3"/><line x1="${p[0]-n[0]}" y1="${p[1]-n[1]}" x2="${q[0]-n[0]}" y2="${q[1]-n[1]}" style="stroke:var(--ink);stroke-width:3"/>`};
const atomT=(x,y,X,c='var(--ink)')=>T(x,y+9,X,{s:26,b:1,c});
const LEW={H2O:{at:[['O',300,200],['H',220,260],['H',380,260]],b:[[0,1],[0,2]],lp:[[0,-Math.PI/2-.4],[0,-Math.PI/2+.4+Math.PI*0]].map((x,i)=>[0,i?-Math.PI/4:-3*Math.PI/4])},
 CH4:{at:[['C',300,200],['H',300,110],['H',300,290],['H',210,200],['H',390,200]],b:[[0,1],[0,2],[0,3],[0,4]],lp:[]},
 NH3:{at:[['N',300,200],['H',220,250],['H',380,250],['H',300,290]],b:[[0,1],[0,2],[0,3]],lp:[[0,-Math.PI/2]]},
 CO2:{at:[['O',190,200],['C',300,200],['O',410,200]],b:[[1,0,1],[1,2,1]],lp:[[0,Math.PI-.8],[0,Math.PI+.8],[2,-.8],[2,.8]]},
 HCl:{at:[['H',240,200],['Cl',340,200]],b:[[0,1]],lp:[[1,0],[1,-Math.PI/2],[1,Math.PI/2]]}};
function lewis(p,k='H2O'){const L=LEW[k];let s='';L.b.forEach(([i,j,d],n)=>{if(p>.2+n*.1)s+=bond([L.at[i][1],L.at[i][2]],[L.at[j][1],L.at[j][2]],!!d)});L.at.forEach(([X,x,y],i)=>s+=`<circle cx="${x}" cy="${y}" r="20" style="fill:#fff"/>`+atomT(x,y,X));if(p>.6)L.lp.forEach(([i,a])=>s+=pair(L.at[i][1],L.at[i][2],a));return s}
function lewis2(p){let s='';if(p>.3)s+=T(80,330,'doublet liant',{s:15,b:1,c:'var(--acc-ink)'})+arrow(90,315,160,268,'var(--acc)');if(p>.6)s+=T(330,130,'doublet non liant',{s:15,b:1,c:'var(--energie)'})+arrow(260,135,198,200,'var(--energie)');s+=`<g transform="translate(-90,30) scale(1)">${lewis(p,'H2O')}</g>`;if(p>.7)s+=`<g transform="translate(170,30)">${lewis(1,'NH3')}</g>`;
  if(p>.85)s+=T(300,380,'chaque atome : duet (H) ou octet (C, N, O, Cl…)',{s:15,b:1,c:'var(--acc-ink)'});return s}
const SL_C=[
 {title:'Électrons de valence et familles',dur:10,html:`<p>Les électrons de valence sont ceux de la couche externe. Les éléments d’une même <b>colonne</b> ont le même nombre d’électrons de valence et des propriétés chimiques voisines : <b>famille</b> (alcalins, halogènes, gaz nobles).</p>`,frame:familles},
 {title:'La stabilité des gaz nobles',dur:9,html:`<p>Les gaz nobles (He, Ne, Ar) sont chimiquement très stables : leur couche externe est saturée, avec <b>2 électrons</b> (duet, pour He) ou <b>8 électrons</b> (octet).</p><p>Les autres atomes tendent à acquérir la configuration du gaz noble le plus proche.</p>`,frame:nobles},
 {title:'Former un ion monoatomique',dur:11,html:`<p>Un atome peut <b>perdre</b> des électrons (il devient un <b>cation</b>, chargé +) ou en <b>gagner</b> (il devient un <b>anion</b>, chargé −), pour obtenir la configuration du gaz noble le plus proche.</p><p>Na (1s² 2s² 2p⁶ 3s¹) perd 1 électron : Na⁺ a la configuration de Ne.</p>`,frame:p=>ion(p,11)},
 {title:'Un anion : le chlorure',dur:9,html:`<p>Cl (1s² 2s² 2p⁶ 3s² 3p⁵) gagne 1 électron : Cl⁻ a la configuration de l’argon.</p>`,frame:p=>ion(p,17)},
 {title:'Les ions à connaître',dur:8,html:`<p>Colonnes 1, 2, 13 : cations X⁺, X²⁺, X³⁺. Colonnes 16, 17 : anions X²⁻, X⁻.</p>`,frame:ions},
 {title:'La liaison covalente et le schéma de Lewis',dur:12,html:`<p>Une <b>liaison covalente</b> est la mise en commun de deux électrons (un <b>doublet liant</b>) entre deux atomes. Les électrons de valence non engagés forment des <b>doublets non liants</b>.</p><p>Nombre de liaisons : H 1 ; O 2 ; N 3 ; C 4 ; Cl 1.</p>`,frame:lewis2},
 {title:'Quelques molécules',dur:10,html:`<p>Dans un schéma de Lewis, chaque atome respecte la règle du <b>duet</b> (H) ou de l’<b>octet</b>.</p><p>CH₄, CO₂ (avec deux doubles liaisons), HCl…</p>`,frame:p=>{let s='';const K=['CH4','CO2','HCl'];const k=Math.min(2,Math.floor(p*3));return lewis(1,K[k])+T(300,360,['méthane CH₄','dioxyde de carbone CO₂','chlorure d’hydrogène HCl'][k],{s:17,b:1})}}];

/* exercice guidé */
const ZS=[3,8,9,11,12,13,16,17];
const EXO={kick:'Exercice',vars:()=>({Z:PICK(ZS),mol:PICK(['H2O','NH3','CH4','HCl'])}),stages:[
 {title:'Configuration',kind:'choice',html:v=>`<p>Élément ${EL[v.Z][1]}, Z = ${v.Z}.</p>`,q:'Configuration électronique ?',opts:v=>{const c=[conf(v.Z),conf(v.Z+1),conf(v.Z-1)];return v.Z%2?c:[c[1],c[0],c[2]]},a:v=>v.Z%2?0:1,hints:['1s, 2s, 2p, 3s, 3p dans l’ordre.'],frame:(p,c,v)=>p?shells(300,210,v.Z):''},
 {title:'Électrons de valence',kind:'num',html:v=>`<p>${EL[v.Z][0]} : ${conf(v.Z)}.</p>`,q:'Nombre d’électrons de valence ?',a:v=>val(v.Z),tol:.001,hints:['Électrons de la couche de plus grand numéro.'],frame:(p,c,v)=>shells(300,210,v.Z)},
 {title:'L’ion formé',kind:'choice',html:v=>`<p>L’atome de ${EL[v.Z][1]} tend à acquérir la configuration du gaz noble le plus proche.</p>`,q:'Quel ion forme-t-il ?',opts:v=>{const q=ionCharge(v.Z);const X=EL[v.Z][0];return [X+chg(q),X+chg(-q),X+chg(q>0?q+1:q-1)]},a:0,hints:['Peu d’électrons de valence : il les perd. Beaucoup : il en gagne pour atteindre 8.'],frame:(p,c,v)=>p?ion(1,v.Z):shells(300,210,v.Z)},
 {title:'Doublets d’une molécule',kind:'num',html:v=>`<p>Molécule ${({H2O:'H₂O',NH3:'NH₃',CH4:'CH₄',HCl:'HCl'})[v.mol]}.</p>`,q:'Combien de doublets non liants porte l’atome central (ou l’atome autre que H) ?',a:v=>({H2O:2,NH3:1,CH4:0,HCl:3})[v.mol],tol:.001,hints:['Octet : 4 doublets au total autour de O, N, C, Cl.','Doublets non liants = 4 − nombre de liaisons.'],frame:(p,c,v)=>p?lewis(1,v.mol):lewis(.5,v.mol)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Relier électrons de valence, colonne et famille.</li><li>Prévoir l’ion formé par un atome.</li><li>Établir un schéma de Lewis simple.</li></ul></div><p>Dans <b>Manipuler</b>, forme des ions stables.</p>`,frame:ions}]};

/* paillasse : former des ions stables */
const DEF={title:'Former des ions stables',kick:'Paillasse virtuelle : électrons de valence',
mission(){const L=[...ZS].sort(()=>Math.random()-.5).slice(0,3);return{L}},
init(){return{i:0,ne:null,done:0}},
missionHTML:M=>`<p><b>Mission :</b> pour chacun des trois atomes, retire ou ajoute des électrons jusqu’à obtenir la configuration du <b>gaz noble le plus proche</b>, puis valide l’ion obtenu.</p><p>${M.L.map((Z,i)=>`<b>${i+1}.</b> ${EL[Z][1]} (Z = ${Z})`).join(' ; ')}</p>`,
objs(){return[]},
draw(S,M,E){const Z=M.L[Math.min(S.i,2)];if(S.ne==null)S.ne=Z;let s=shells(220,210,S.ne,[45,90,135]);const q=Z-S.ne;s+=T(470,90,EL[Z][0]+chg(q),{s:34,b:1})+T(470,130,'Z = '+Z+' ; '+S.ne+' électrons',{s:14})+T(470,170,conf(S.ne),{s:15,b:1,c:'var(--acc-ink)'});
  const ok=[2,10,18].includes(S.ne);s+=T(470,220,ok?'configuration de '+EL[S.ne][0]+' !':'',{s:14,b:1,c:'var(--matiere)'});if(S.i>=3)s+=T(470,300,'les trois ions sont formés',{s:15,b:1,c:'var(--matiere)'});return s},
controls(S,M){return[{label:'Électrons',items:[{t:'Retirer un électron',a:'rm'},{t:'Ajouter un électron',a:'add'}]},{label:'',items:[{t:'Valider cet ion',a:'ok'}]}]},
act(a,S,M,E){if(S.i>=3)return E.say('Mission terminée.');const Z=M.L[S.i];if(S.ne==null)S.ne=Z;if(a==='rm'){S.ne=Math.max(0,S.ne-1);return true}if(a==='add'){S.ne=Math.min(20,S.ne+1);return true}
  if(a==='ok'){const q=Z-S.ne;if(q===ionCharge(Z)){S.i++;S.done++;S.ne=S.i<3?M.L[S.i]:S.ne;return E.ok(EL[Z][0]+chg(q)+' : bravo !')}if([2,10,18].includes(S.ne))return E.err('Cette configuration est bien celle d’un gaz noble, mais pas du plus proche : il faudrait échanger moins d’électrons.','far');return E.err('Ce n’est pas la configuration d’un gaz noble.','cfg')}},
hint(S,M){const Z=M.L[Math.min(S.i,2)];const v=val(Z);return v<=3?'Peu d’électrons de valence : retire-les.':'Il manque peu d’électrons pour avoir 8 électrons de valence : ajoute-les.'},
bilan(S,M,E){return{items:[[S.done>=1,'Premier ion formé'],[S.done>=2,'Deuxième ion formé'],[S.done>=3,'Troisième ion formé'],[!E.has('far'),'Gaz noble le plus proche choisi']],html:'<p class="small">Les métaux forment des cations, les non-métaux des anions.</p>'}},
demo:[0,1,2].map(()=>['f',(S,M,B)=>{const Z=M.L[S.i];S.ne=Z-ionCharge(Z);B.act('ok')}])};

window.CHAP={num:6,level:'seconde',chip:'6',theme:'matiere',themeName:'Seconde · Constitution et transformations de la matière',title:'Structure électronique et stabilité',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
