{
/* Première spécialité · Chapitre 11 · Aspects énergétiques des phénomènes mécaniques */
const {t:T,arrow,bubble,ease,seg,lerp}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const g=9.81;
const bars=(x,y,vals,max,labels,cols,H=150)=>{let s=`<line x1="${x-10}" x2="${x+vals.length*56}" y1="${y}" y2="${y}" style="stroke:var(--ink)"/>`;vals.forEach((v,i)=>{const h=Math.max(0,v)/max*H;s+=`<rect x="${x+i*56}" y="${y-h}" width="40" height="${h}" rx="4" style="fill:${cols[i]}"/>`+T(x+i*56+20,y+18,labels[i],{s:13,b:1})});return s};
/* 1. énergie cinétique : chariot qui accélère */
function ecin(p){const v=6*ease(p),x=40+250*ease(p)*ease(p);let s=`<line x1="20" x2="580" y1="260" y2="260" style="stroke:var(--ink);stroke-width:3"/><rect x="${x}" y="200" width="90" height="50" rx="8" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/><circle cx="${x+20}" cy="254" r="9" style="fill:var(--ink)"/><circle cx="${x+70}" cy="254" r="9" style="fill:var(--ink)"/>`;
  if(v>.3)s+=arrow(x+90,225,x+90+v*12,225,'var(--acc)')+T(x+100+v*12,220,'v = '+fr(v,1)+' m·s⁻¹',{s:13,b:1,a:'start',c:'var(--acc-ink)'});
  const Ec=.5*20*v*v;s+=bars(470,360,[Ec],360,['E_{c}'],['var(--energie)'],80)+T(490,270,fr(Ec,0)+' J',{s:14,b:1})+T(150,90,'E_{c} = ½ m v²',{s:22,b:1})+T(150,330,'m = 20 kg',{s:14,c:'var(--mut)'});
  if(p>.85)s+=bubble(60,30,320,'v double → E_c quadruple');return s}
/* 2. travail d’une force constante selon l’angle */
function travail(p,aDeg=null){const a=aDeg!=null?aDeg:lerp(0,180,ease(p));const r=a*Math.PI/180;let s=`<line x1="40" x2="560" y1="270" y2="270" style="stroke:var(--ink);stroke-width:3"/>`;const x=200;
  s+=`<rect x="${x-40}" y="230" width="80" height="40" rx="6" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`+arrow(x+60,300,x+220,300,'var(--mut)')+T(x+140,322,'déplacement AB',{s:13,c:'var(--mut)'});
  s+=arrow(x,250,x+110*Math.cos(r),250-110*Math.sin(r),'var(--energie)')+T(x+130*Math.cos(r),250-130*Math.sin(r),'F',{s:16,b:1,c:'var(--energie)'});
  s+=`<path d="M${x+40} 250 A40 40 0 0 0 ${x+40*Math.cos(r)} ${250-40*Math.sin(r)}" style="fill:none;stroke:var(--acc);stroke-width:2"/>`+T(x+56,236,'α = '+Math.round(a)+'°',{s:13,b:1,c:'var(--acc-ink)',a:'start'});
  const W=Math.cos(r);s+=T(300,80,'W = F × AB × cos α',{s:22,b:1});s+=T(300,120,Math.abs(W)<.04?'W = 0 : la force ne travaille pas':W>0?'W positif : travail moteur':'W négatif : travail résistant',{s:17,b:1,c:Math.abs(W)<.04?'var(--mut)':W>0?'var(--matiere)':'var(--mouvement)'});return s}
/* 3. travail du poids : deux chemins */
function poids(p){let s='';s+=`<path d="M80 100 L520 300" style="fill:none;stroke:var(--matiere);stroke-width:3"/><path d="M80 100 C 200 380, 330 60, 520 300" style="fill:none;stroke:var(--mouvement);stroke-width:3;stroke-dasharray:7 5"/>`;
  s+=T(70,92,'A',{s:16,b:1,a:'end'})+T(530,310,'B',{s:16,b:1,a:'start'});s+=`<line x1="40" x2="40" y1="100" y2="300" style="stroke:var(--ink)"/>`+arrow(40,320,40,70,'var(--ink)')+T(50,72,'z',{s:14,b:1,a:'start'});
  s+=`<line x1="34" x2="80" y1="100" y2="100" style="stroke:var(--mut);stroke-dasharray:4 4"/><line x1="34" x2="520" y1="300" y2="300" style="stroke:var(--mut);stroke-dasharray:4 4"/>`+T(26,104,'z_{A}',{s:13,a:'end'})+T(26,304,'z_{B}',{s:13,a:'end'});
  const k=ease(seg(p,.1,.7));const bx=lerp(80,520,k),by=lerp(100,300,k);s+=`<circle cx="${bx}" cy="${by-12}" r="11" style="fill:var(--energie)"/>`;
  if(p>.7)s+=T(330,370,'W_{AB}(P⃗) = m g (z_{A} − z_{B})',{s:20,b:1})+T(330,395,'le même par les deux chemins : force conservative',{s:14,b:1,c:'var(--acc-ink)'});return s}
/* 4. TEC : chariot freiné */
function tec(p){const L=lerp(0,1,ease(seg(p,0,.8)));const v0=8,f=60,m=40,d=m*v0*v0/2/f;const x=40+L*360;const v=Math.sqrt(Math.max(0,v0*v0-2*f/m*d*L));
  let s=`<line x1="20" x2="580" y1="230" y2="230" style="stroke:var(--ink);stroke-width:3"/><rect x="${x}" y="180" width="70" height="44" rx="8" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`+arrow(x,200,x-60,200,'var(--mouvement)')+T(x-40,190,'f',{s:15,b:1,c:'var(--mouvement)'});
  if(v>.2)s+=arrow(x+70,200,x+70+v*8,200,'var(--acc)');s+=bars(140,380,[.5*m*v*v,.5*m*v0*v0-.5*m*v*v],.5*m*v0*v0,['E_{c}','|W(f)|'],['var(--energie)','var(--mouvement)'],100);
  s+=T(400,80,'ΔE_{c} = Σ W',{s:22,b:1});if(p>.85)s+=T(400,330,'le frottement fait diminuer E_c',{s:15,b:1,c:'var(--acc-ink)'})+T(400,354,'jusqu’à l’arrêt',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 5. énergie mécanique : skatepark */
function skate(p,fric=0){const tt=p*2*Math.PI*2.2;let s0='';const amp=Math.exp(-fric*tt*.06);const th=amp*Math.cos(tt);const R=230,cx=190,cy=110;const x=cx+(R-13)*Math.sin(th),y=cy+(R-13)*Math.cos(th)+12;
  let s=`<path d="M${cx-R*Math.sin(1.05)} ${cy+R*Math.cos(1.05)} A${R} ${R} 0 0 0 ${cx+R*Math.sin(1.05)} ${cy+R*Math.cos(1.05)}" style="fill:none;stroke:var(--ink);stroke-width:4"/>`;
  s+=`<circle cx="${x}" cy="${y-12}" r="12" style="fill:var(--energie)"/>`;const z=1-Math.cos(th),z0=1-Math.cos(1),Em=1-Math.cos(amp),Epp=z,Ec=Math.max(0,Em-z);
  s+=bars(380,380,[Ec,Epp,Em,z0-Em],z0,['E_{c}','E_{pp}','E_{m}','Q'],['var(--energie)','var(--matiere)','var(--acc)','var(--mouvement)'],120);
  return s}
const SL_C=[
 {title:'L’énergie cinétique',dur:8,html:`<p>L’énergie cinétique d’un système en translation est liée à sa masse et à sa vitesse :</p><p class="f">E_{c} = \\frac{1}{2} m v²</p><p>E<sub>c</sub> en J, m en kg, v en m·s⁻¹. Elle dépend du référentiel.</p>`,frame:ecin},
 {title:'Le travail d’une force constante',dur:11,html:`<p class="f">W_{AB}(<span class="v">F</span>) = <span class="v">F</span>·<span class="v">AB</span> = F × AB × cos α</p><ul><li>α < 90° : travail <b>moteur</b> (W > 0) ;</li><li>α = 90° : W = 0 ;</li><li>α > 90° : travail <b>résistant</b> (W < 0).</li></ul>`.replace(/ < /g,' &lt; '),frame:p=>travail(p)},
 {title:'Le travail du poids',dur:10,html:`<p class="f">W_{AB}(<span class="v">P</span>) = m g (z_{A} − z_{B})</p><p>Il ne dépend que des altitudes de départ et d’arrivée, pas du chemin suivi : le poids est une force <b>conservative</b>. Moteur à la descente, résistant à la montée.</p><p>Frottement de valeur f sur une longueur ℓ : W = −f × ℓ, qui dépend du chemin (force non conservative).</p>`,frame:poids},
 {title:'Le théorème de l’énergie cinétique',dur:10,html:`<p>Dans un référentiel galiléen :</p><p class="f">ΔE_{c} = E_{c}(B) − E_{c}(A) = ΣW_{AB}(<span class="v">F</span>)</p><ol><li>Système et référentiel.</li><li>Bilan des forces.</li><li>Travail de chaque force.</li><li>Appliquer le théorème et en déduire l’inconnue.</li></ol>`,frame:tec},
 {title:'Énergie potentielle et énergie mécanique',dur:11,html:`<p class="f">E_{pp} = m g z    E_{m} = E_{c} + E_{pp}</p><p>Sans frottement, l’énergie mécanique se <b>conserve</b> : E<sub>c</sub> et E<sub>pp</sub> s’échangent.</p>`,frame:p=>skate(p,0)},
 {title:'Avec des frottements',dur:10,html:`<p class="f">ΔE_{m} = ΣW(<span class="v">F</span><sub>non conservatives</sub>)</p><p>Avec des frottements, l’énergie mécanique <b>diminue</b> : une partie est convertie en énergie thermique Q.</p>`,frame:p=>skate(p,1)}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>{const m=PICK([.5,.8,1.2,2]),h=PICK([1.5,2,2.5,3.2,4]),f=PICK([.5,1,1.5]),L=PICK([4,5,6]);return{m,h,f,L,v:Math.sqrt(2*g*h)}},stages:[
 {title:'Énergie potentielle',kind:'num',html:v=>`<p>Une bille de masse m = ${fr(v.m,1)} kg est lâchée sans vitesse d’une hauteur h = ${fr(v.h,1)} m au-dessus du sol (origine des altitudes). g = 9,81 N·kg⁻¹.</p>`,q:'Calcule son énergie potentielle de pesanteur au départ.',u:'J',a:v=>v.m*g*v.h,tol:.02,hints:['E<sub>pp</sub> = m g z.'],frame:p=>skate(0,0)},
 {title:'Travail du poids',kind:'num',html:v=>`<p>La bille arrive au sol (z = 0).</p>`,q:'Calcule le travail du poids pendant la chute.',u:'J',a:v=>v.m*g*v.h,tol:.02,hints:['W<sub>AB</sub>(P⃗) = m g (z<sub>A</sub> − z<sub>B</sub>).','Le travail est moteur : il est positif.'],frame:p=>poids(1)},
 {title:'Vitesse au sol',kind:'num',html:v=>`<p>On néglige les frottements. La bille part sans vitesse.</p>`,q:'Avec le théorème de l’énergie cinétique, calcule sa vitesse en arrivant au sol.',u:'m·s⁻¹',a:v=>v.v,tol:.02,hints:['½ m v² − 0 = m g h.','v = √(2 g h).'],frame:p=>skate(.25,0)},
 {title:'Un frottement',kind:'num',html:v=>`<p>Un palet de masse ${fr(v.m,1)} kg glisse sur ${v.L} m ; la force de frottement vaut f = ${fr(v.f,1)} N.</p>`,q:'Calcule le travail de la force de frottement.',u:'J',a:v=>-v.f*v.L,tol:.02,hints:['W(f) = −f × ℓ : il est négatif (résistant).'],frame:p=>travail(0,180)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer E<sub>c</sub>, E<sub>pp</sub>, E<sub>m</sub>.</li><li>Calculer le travail d’une force constante.</li><li>Appliquer le théorème de l’énergie cinétique.</li></ul></div><p>Dans <b>Manipuler</b>, lâche une bille sur une rampe et vérifie la conservation de l’énergie.</p>`,frame:p=>skate(.6,0)}]};

/* paillasse : rampe et cellule photoélectrique */
const DEF={title:'Rampe et conservation de l’énergie',kick:'Paillasse virtuelle : énergie mécanique',
mission(){return{m:PICK([.05,.08,.1]),vt:PICK([2.4,2.8,3.1,3.4]),fr:PICK([.04,.06,.08])}},
init(){return{h:.2,run:0,last:null,mes:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> une bille de masse <b>m = ${fr(M.m*1000,0)} g</b> roule sur une rampe. Une cellule en bas mesure sa vitesse. Trouve la hauteur de lâcher pour qu’elle arrive à <b>v = ${fr(M.vt,1)} m·s⁻¹</b>, puis calcule l’énergie perdue par frottement pour ce lâcher.</p><p class="small">g = 9,81 N·kg⁻¹. Aide : sans frottement, v = √(2 g h).</p>`,
objs(){return[]},
vmes(S,M){return Math.sqrt(Math.max(0,2*g*S.h*(1-M.fr)))},
draw(S,M,E){const H=60+S.h*400;let s=`<path d="M60 ${380-H} C 160 ${380-H}, 200 380, 330 380 L560 380" style="fill:none;stroke:var(--ink);stroke-width:4"/><line x1="40" x2="40" y1="380" y2="${380-H}" style="stroke:var(--mut)"/>`+T(46,380-H/2,'h = '+fr(S.h,2)+' m',{s:14,b:1,a:'start'});
  const k=S.run>0?Math.min(1,S.run):0;let bx,by;if(k<.6){const u=k/.6;const t=u;bx=Math.pow(1-t,3)*60+3*(1-t)*(1-t)*t*160+3*(1-t)*t*t*200+t*t*t*330;by=Math.pow(1-t,3)*(380-H)+3*(1-t)*(1-t)*t*(380-H)+3*(1-t)*t*t*380+t*t*t*380}else{bx=330+(k-.6)/.4*220;by=380}
  s+=`<circle cx="${bx}" cy="${by-10}" r="10" style="fill:var(--energie)"/><rect x="420" y="330" width="14" height="50" style="fill:var(--matiere)"/>`+T(427,320,'cellule',{s:12,c:'var(--mut)'});
  s+=`<rect x="360" y="60" width="200" height="60" rx="8" style="fill:#111"/>`+T(460,100,S.last!=null?fr(S.last,2)+' m/s':'--,-- m/s',{s:22,b:1,c:'#7fffb0'});
  if(S.mes.length){s+=T(150,60,'mesures',{s:13,b:1});S.mes.slice(-5).forEach((q,i)=>s+=T(150,82+i*20,'h = '+fr(q[0],2)+' m → v = '+fr(q[1],2)+' m/s',{s:12}))}return s},
tick(dt,S){if(S.run>0&&S.run<1){S.run+=dt*.9;if(S.run>=1){S.run=1;S.last=S.pend;S.mes.push([S.h,S.pend])}return true}return false},
controls(S,M){return[{label:'Hauteur de lâcher',items:[{t:'− 0,05 m',a:'m5'},{t:'− 0,01',a:'m1'},{t:'+ 0,01',a:'p1'},{t:'+ 0,05 m',a:'p5'},{t:'Lâcher la bille',a:'go'}]},{label:'Énergie perdue',items:[{inp:'Q',ph:'|ΔE_m| =',u:'J'},{t:'Vérifier',a:'check'}]}]},
act(a,S,M,E){const st={m5:-.05,m1:-.01,p1:.01,p5:.05}[a];if(st!=null){S.h=Math.round(Math.max(.05,Math.min(.8,S.h+st))*100)/100;return true}
  if(a==='go'){S.run=.01;S.pend=DEF.vmes(S,M);return E.say('La bille roule…')}
  if(a==='check'){const v=S.last;if(v==null)return E.say('Lâche d’abord la bille.');if(Math.abs(v-M.vt)>.05)return E.err('La vitesse mesurée ('+fr(v,2)+' m/s) n’est pas encore '+fr(M.vt,1)+' m/s : ajuste la hauteur.','h');const Q=M.m*g*S.h-.5*M.m*v*v,q=E.inp('Q');S.ans.Q=q;S.ans.ok=E.cmp(q,Q,Math.abs(q-Q)<=Math.max(.04*Q,.002));return S.ans.ok?E.ok('Exact : E_m perd '+fr(Q,3)+' J, convertis en énergie thermique.'):E.err('|ΔE_m| = m g h − ½ m v², avec m en kg.','Q')}},
hint(S,M){if(S.last==null)return 'Choisis une hauteur et lâche la bille.';if(Math.abs(S.last-M.vt)>.05)return S.last<M.vt?'Trop lent : monte un peu la hauteur de lâcher.':'Trop rapide : baisse la hauteur.';return 'Compare E_pp au départ (m g h) et E_c à l’arrivée (½ m v²).'},
bilan(S,M,E){const ok=S.last!=null&&Math.abs(S.last-M.vt)<=.05;return{items:[[S.mes.length>=1,'Au moins un lâcher mesuré'],[ok,'Vitesse cible atteinte','v = '+fr(M.vt,1)+' m/s'],[!!S.ans.ok,'Énergie perdue calculée']],html:'<p class="small">Avec des frottements, la bille arrive moins vite que ne le prévoit v = √(2 g h).</p>'}},
demo:[['f',(S,M)=>{let best=.05,bd=9;for(let h=.05;h<=.8;h+=.01){const v=Math.sqrt(2*g*h*(1-M.fr));if(Math.abs(v-M.vt)<bd){bd=Math.abs(v-M.vt);best=Math.round(h*100)/100}}S.h=best;S.last=Math.sqrt(2*g*best*(1-M.fr));S.mes.push([best,S.last]);S.run=1}],['i','Q',(S,M)=>(M.m*g*S.h-.5*M.m*S.last*S.last).toFixed(4).replace('.',',')],['a','check']]};

window.CHAP={num:11,level:'premiere',chip:'11',theme:'energie',themeName:'Première spé · L’énergie : conversions et transferts',title:'Énergie mécanique',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
