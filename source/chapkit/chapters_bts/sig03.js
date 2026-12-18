{
/* BTS Ciel · Ondes et signaux · Chapitre 3 · Filtrage analogique */
//@include btskit.js
const PB=fc=>f=>-10*Math.log10(1+(f/fc)**2),PH=fc=>f=>-10*Math.log10(1+(fc/f)**2),PB2=fc=>f=>-10*Math.log10(1+(f/fc)**4);
function rcpb(p,hp=0){let s=BK.wire([[120,110],[200,110]])+(hp?BK.C(230,110,'C'):BK.R(230,110,'R'))+BK.wire([[260,110],[380,110],[380,160]])+(hp?BK.R(380,190,'R',true):BK.C(380,190,'C',true))+BK.wire([[380,220],[380,290],[120,290]])+BK.wire([[380,110],[470,110]])+BK.wire([[380,290],[470,290]]);
  s+=`<circle cx="120" cy="110" r="5" style="fill:var(--card);stroke:${INK};stroke-width:2"/><circle cx="120" cy="290" r="5" style="fill:var(--card);stroke:${INK};stroke-width:2"/><circle cx="470" cy="110" r="5" style="fill:var(--card);stroke:${INK};stroke-width:2"/><circle cx="470" cy="290" r="5" style="fill:var(--card);stroke:${INK};stroke-width:2"/>`;
  if(p>.2)s+=BK.U(100,280,100,120,'u_{e}',C1,-1)+BK.U(490,280,490,120,'u_{s}',C2,1);if(p>.5)s+=T(300,360,hp?'passe-haut : C bloque les basses fréquences':'passe-bas : C court-circuite les hautes fréquences',{s:17,b:1,c:AI});return s}
function bodePB(p,fc=1000,hp=0){const fn=hp?PH(fc):PB(fc);let s=BK.bode(80,50,460,260,10,1e5,-40,5,fn,ease(seg(p,0,.6)),{gs:10});const X=f=>BK.bx(80,460,10,1e5,f),Y=g=>310-(g+40)/45*260;
  if(p>.6){s+=`<line x1="80" y1="${Y(-3)}" x2="540" y2="${Y(-3)}" style="stroke:${C3};stroke-width:2;stroke-dasharray:6 5"/><line x1="${X(fc)}" y1="50" x2="${X(fc)}" y2="310" style="stroke:${C3};stroke-width:2;stroke-dasharray:6 5"/>`+T(X(fc)+6,Y(-3)+20,'f_{c}, −3 dB',{s:14,b:1,a:'start',c:C3})}
  if(p>.8)s+=T(310,370,hp?'pente +20 dB par décade sous f_{c}':'pente −20 dB par décade au-delà de f_{c}',{s:16,b:1,c:AI})+T(310,400,'f_{c} = 1 ÷ (2πRC)',{s:16,b:1});return s}
function filtre(p,fc=300){const T0=0.01;const sig=t=>Math.sin(2*Math.PI*100*t)+.4*Math.sin(2*Math.PI*3000*t);const H=f=>1/Math.sqrt(1+(f/fc)**2),ph=f=>-Math.atan(f/fc);const out=t=>H(100)*Math.sin(2*Math.PI*100*t+ph(100))+.4*H(3000)*Math.sin(2*Math.PI*3000*t+ph(3000));
  let s=plot(70,40,460,140,[0,20],[-1.6,1.6],[{pts:Array.from({length:801},(_,i)=>[i/40,sig(i/40000)]),c:MUT,w:1.5}],'','u_{e}',{ty:[-1,0,1]});if(p>.35)s+=plot(70,220,460,140,[0,20],[-1.6,1.6],[{pts:Array.from({length:801},(_,i)=>[i/40,out(i/40000)]),c:ACC}],'t (ms)','u_{s}',{ty:[-1,0,1]});
  if(p>.7)s+=T(300,410,'passe-bas f_{c} = '+eng(fc,'Hz',2)+' : le bruit à 3 kHz est atténué de '+fr(-20*Math.log10(H(3000)),0)+' dB',{s:15,b:1,c:AI});return s}
function gain(p){const L=[['H = U_{s} ÷ U_{e}','transmittance (sans unité)'],['G = 20 log H','gain en dB'],['H = 1 ⇒ G = 0 dB','signal transmis'],['H = 1 ÷ √2 ⇒ G = −3 dB','fréquence de coupure'],['H = 0,1 ⇒ G = −20 dB','tension divisée par 10']];let s='';L.forEach(([a,b],i)=>{if(p<i*.15)return;s+=`<rect x="60" y="${40+i*68}" width="480" height="56" rx="12" style="fill:${i%2?'var(--soft)':'var(--acc-soft)'}"/>`+T(85,74+i*68,a,{s:19,b:1,a:'start'})+T(520,74+i*68,b,{s:14,c:MUT,a:'end'})});return s}
function ordres(p){let s=BK.bode(80,50,460,260,10,1e5,-60,5,[PB(1000),PB2(1000)],ease(seg(p,0,.6)),{gs:20,cs:[ACC,C2]});if(p>.6)s+=T(450,150,'1er ordre : −20 dB par décade',{s:14,b:1,c:AI,a:'end'})+T(450,250,'2e ordre : −40 dB par décade',{s:14,b:1,c:C2,a:'end'});if(p>.8)s+=T(310,385,'un filtre d’ordre 2 sépare mieux le signal du bruit',{s:16,b:1});return s}
function bande(p){const f0=2000,Q=2;const fn=f=>-10*Math.log10(1+Q*Q*(f/f0-f0/f)**2);let s=BK.bode(80,50,460,260,10,1e5,-40,5,fn,ease(seg(p,0,.6)),{gs:10});if(p>.7)s+=T(310,370,'passe-bande centré sur f₀ : sélectionne un canal',{s:16,b:1,c:AI})+T(310,400,'bande passante Δf = f_{c2} − f_{c1} ; facteur de qualité Q = f₀ ÷ Δf',{s:14,b:1});return s}
const SL=[
 {title:'À quoi sert un filtre ?',dur:11,html:`<p>Un filtre <b>laisse passer</b> certaines fréquences et en <b>atténue</b> d’autres : supprimer le bruit d’un capteur, isoler un canal radio, éviter le repliement avant un CAN, séparer graves et aigus.</p>`,frame:p=>filtre(p)},
 {title:'Transmittance et gain',dur:12,html:`<p>En régime sinusoïdal, la <b>transmittance</b> H = U<sub>s</sub> ÷ U<sub>e</sub> dépend de la fréquence. On l’exprime souvent en décibels :</p><p class="f">G = 20 log H</p>`,frame:gain},
 {title:'Le filtre RC passe-bas',dur:13,html:`<p>Pont diviseur d’impédances entre R et C :</p><p class="f">H = \\frac{1}{1 + j f ÷ f_{c}}  avec  f_{c} = \\frac{1}{2πRC}</p><p>À basse fréquence, C se comporte comme un circuit ouvert : H ≈ 1. À haute fréquence, comme un fil : H → 0.</p>`,frame:p=>rcpb(p)},
 {title:'Le diagramme de Bode',dur:14,html:`<p>On trace G en fonction de f sur une échelle <b>logarithmique</b>. Pour le passe-bas du premier ordre :</p><ul><li>G ≈ 0 dB pour f ≪ f<sub>c</sub> ;</li><li>G = −3 dB à f = f<sub>c</sub> ;</li><li>pente −20 dB par décade pour f ≫ f<sub>c</sub>.</li></ul>`,frame:p=>bodePB(p)},
 {title:'Le filtre passe-haut',dur:11,html:`<p>En échangeant R et C, on obtient un <b>passe-haut</b> : même f<sub>c</sub> = 1 ÷ (2πRC), pente +20 dB par décade sous f<sub>c</sub>. Il supprime la composante continue (condensateur de liaison).</p>`,frame:p=>bodePB(p,1000,1)},
 {title:'Ordre d’un filtre',dur:11,html:`<p>En cascadant des cellules ou avec un ALI (filtre actif), on obtient des filtres d’<b>ordre 2</b> ou plus : la pente atteint −40 dB par décade, −60 dB par décade…</p>`,frame:ordres},
 {title:'Le filtre passe-bande',dur:11,html:`<p>Un circuit RLC ou un filtre actif sélectionne une bande de fréquences autour de f₀. C’est le principe de la sélection d’un canal en radio.</p>`,frame:bande}];

const EXO={vars:()=>({R:PICK([1,2.2,4.7,10]),C:PICK([10,22,47,100]),H:PICK([.5,.2,.05,.01]),k:PICK([10,100])}),stages:[
 {title:'Fréquence de coupure',kind:'num',html:v=>`<p>Passe-bas RC : R = ${fr(v.R,1)} kΩ, C = ${v.C} nF.</p>`,q:'f<sub>c</sub> (en Hz) ?',u:'Hz',a:v=>1/(2*Math.PI*v.R*1e3*v.C*1e-9),tol:.02,hints:['f_c = 1 / (2πRC), R en Ω et C en F.'],frame:p=>rcpb(1)},
 {title:'Gain en décibels',kind:'num',html:v=>`<p>La transmittance vaut H = ${fr(v.H,2)}.</p>`,q:'Gain G (en dB) ?',u:'dB',a:v=>20*Math.log10(v.H),tol:.02,hints:['G = 20 log H : il est négatif si H < 1.'],frame:gain},
 {title:'Loin de la coupure',kind:'num',html:v=>`<p>Passe-bas du 1er ordre ; on se place à f = ${v.k} f<sub>c</sub>.</p>`,q:'Gain approximatif (en dB) ?',u:'dB',a:v=>-20*Math.log10(v.k),tol:.03,hints:['Pente −20 dB par décade : une décade = fréquence × 10.'],frame:p=>bodePB(1)},
 {title:'Choisir un filtre',kind:'choice',html:`<p>Un capteur de température délivre une tension lentement variable, perturbée par un bruit à 50 Hz et au-delà.</p>`,q:'Quel filtre placer avant le CAN ?',opts:['Un passe-bas de fréquence de coupure de l’ordre du hertz.','Un passe-haut de fréquence de coupure 1 kHz.','Un passe-bande centré sur 50 Hz.','Aucun filtre.'],a:0,why:[,'Il supprimerait le signal utile.','Il garderait justement le bruit.','Le bruit serait conservé.'],hints:['Le signal utile est très basse fréquence.'],frame:p=>filtre(1)},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer une fréquence de coupure et un gain en dB.</li><li>Lire et tracer un diagramme de Bode.</li><li>Choisir le type de filtre adapté.</li></ul></div><p>Dans <b>Manipuler</b>, relève un diagramme de Bode.</p>`,frame:p=>bodePB(1)}]};

/* paillasse : relevé de Bode, identification de C */
const FQ=[20,50,100,200,500,1000,2000,5000,1e4,2e4,5e4];
const DEF={title:'Relever le diagramme de Bode d’un filtre',kick:'Paillasse virtuelle · GBF, oscilloscope, échelle log',
mission(){return{C:PICK([22,33,47,68,100,150]),R:4700,hp:PICK([0,1])}},
objs(){return[]},
init(){return{k:5,pts:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un filtre RC ${M.hp?'passe-haut':'passe-bas'} (R = 4,7 kΩ, C inconnu) est attaqué par un GBF sinusoïdal d’amplitude 2,0 V.</p><ol><li>Pour au moins <b>6 fréquences</b> réparties sur plusieurs décades, relève U<sub>s</sub> et place le point (G = 20 log(U<sub>s</sub> ÷ U<sub>e</sub>)).</li><li>Détermine f<sub>c</sub> (G = −3 dB).</li><li>Déduis C.</li></ol>`,
draw(S,M){const fc=1/(2*Math.PI*M.R*M.C*1e-9),f=FQ[S.k],x=f/fc,H=M.hp?x/Math.sqrt(1+x*x):1/Math.sqrt(1+x*x);let s=BK.osc(30,30,230,150,[{f:t=>2*Math.sin(2*Math.PI*t),vd:1,c:'#ffd54a'},{f:t=>2*H*Math.sin(2*Math.PI*t+(M.hp?Math.atan(1/x):-Math.atan(x))),vd:1,c:'#5ad1ff'}],.2,1,{lab:false});
  s+=T(300,60,'GBF : '+eng(f,'Hz',3),{s:16,b:1,a:'start'})+T(300,92,'U_{e} = 2,00 V',{s:15,a:'start'})+T(300,122,'U_{s} = '+fr(2*H,3)+' V',{s:16,b:1,a:'start',c:'#1f8fb8'});
  s+=BK.bode(80,220,460,150,10,1e5,-30,5,[],1,{gs:10,pts:S.pts});return s},
controls(){return[{label:'GBF',items:[{t:'◀ f',a:'f-'},{t:'f ▶',a:'f+'}]},{label:'Relevé',items:[{inp:'G',ph:'G =',u:'dB'},{t:'Placer le point',a:'pt'}]},{label:'Exploitation',items:[{inp:'fc',ph:'f_c =',u:'Hz'},{inp:'C',ph:'C =',u:'nF'},{t:'Vérifier',a:'chk'}]}]},
act(a,S,M,E){if(a==='f-'||a==='f+'){S.k=Math.max(0,Math.min(FQ.length-1,S.k+(a==='f+'?1:-1)));return true}
  const fc=1/(2*Math.PI*M.R*M.C*1e-9);
  if(a==='pt'){const f=FQ[S.k],x=f/fc,H=M.hp?x/Math.sqrt(1+x*x):1/Math.sqrt(1+x*x),G0=20*Math.log10(H),g=E.inp('G');if(!E.cmp(g,G0,Math.abs(g-G0)<=.3))return E.err('G = 20 log(U_s / U_e), avec U_s affiché et U_e = 2,00 V.','G');if(S.pts.some(q=>q[0]===f))return E.err('Point déjà placé pour cette fréquence.','dbl');S.pts.push([f,G0]);return E.ok('Point placé : '+eng(f,'Hz',3)+', G = '+fr(G0,1)+' dB ('+S.pts.length+' points).')}
  if(a==='chk'){if(S.pts.length<6)return E.err('Place au moins 6 points.','pts');const x=E.inp('fc'),c=E.inp('C');const of=E.cmp(x,fc,Math.abs(x-fc)<=.12*fc),oc=E.cmp(c,M.C,Math.abs(c-M.C)<=.12*M.C);S.ans.ok=of&&oc;if(!of)return E.err('f_c est la fréquence où G = −3 dB (interpole entre deux points).','fc');if(!oc)return E.err('C = 1 / (2π R f_c).','C');return E.ok('f_c ≈ '+fr(fc,0)+' Hz et C ≈ '+M.C+' nF.')}},
hint(S,M){return 'Prends des points de part et d’autre de la coupure : là où G passe de 0 dB à des valeurs nettement négatives.'},
bilan(S,M){return{items:[[S.pts.length>=6,'Diagramme relevé',S.pts.length+' points'],[!!S.ans.ok,'f_c et C déterminés','C = '+M.C+' nF']],html:'<p class="small">L’échelle logarithmique permet de voir plusieurs décades et de lire les pentes de 20 dB par décade.</p>'}},
demo:[['f',(S,M,B)=>{const fc=1/(2*Math.PI*M.R*M.C*1e-9);while(B.S.k>0)B.act('f-');for(let i=0;i<8;i++){const f=FQ[B.S.k],x=f/fc,H=M.hp?x/Math.sqrt(1+x*x):1/Math.sqrt(1+x*x);B.input('G',fr(20*Math.log10(H),2));B.act('pt');B.act('f+')}B.input('fc',fr(fc,1));B.input('C',M.C);B.act('chk')}]]};

window.CHAP={num:3,level:'bts',fam:'sig',drill:'bts-sig03',chip:'3',theme:'ondes',themeName:'BTS Ciel · Ondes et signaux',title:'Filtrage analogique',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'bruit',label:'Filtrer un bruit',type:'slides',kick:'Animation',slides:[{title:'Un signal bruité',dur:10,html:'<p>Un signal utile à 100 Hz, perturbé par un bruit à 3 kHz, traverse un passe-bas de fréquence de coupure 300 Hz.</p>',frame:p=>filtre(p)},{title:'Coupure trop haute',dur:9,html:'<p>Avec f<sub>c</sub> = 3 kHz, le bruit passe presque intégralement.</p>',frame:p=>filtre(p,3000)}]},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
