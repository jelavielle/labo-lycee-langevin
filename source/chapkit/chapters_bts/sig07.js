{
/* BTS Ciel · Ondes et signaux · Chapitre 7 · Transmission en espace libre et modulation */
//@include btskit.js
function onde(p){let s='';const k=2*Math.PI/120,ph=p*12;let dE='',dB='';for(let x=60;x<=540;x+=3){const u=Math.sin(k*(x-60)-ph);dE+=(x>60?'L':'M')+x+' '+(200-70*u);dB+=(x>60?'L':'M')+(x+.5*30*u)+' '+(200+22*u)}
  s+=`<line x1="40" y1="200" x2="570" y2="200" style="stroke:${INK};stroke-width:1.5"/>`+arrow(540,200,575,200,INK)+`<path d="${dE}" style="fill:none;stroke:${C2};stroke-width:3"/><path d="${dB}" style="fill:none;stroke:${C3};stroke-width:3"/>`;
  s+=T(80,100,'champ E⃗',{s:15,b:1,c:C2,a:'start'})+T(80,300,'champ B⃗',{s:15,b:1,c:C3,a:'start'})+T(560,230,'propagation',{s:13,b:1,a:'end'})+`<path d="M180 340H300" style="stroke:${ACC};stroke-width:3"/>`+T(240,330,'λ',{s:18,b:1,c:ACC});
  return s+T(300,390,'λ = c ÷ f ;  c = 3,00×10⁸ m·s⁻¹ dans le vide et l’air',{s:16,b:1,c:AI})}
function bandes(p){const L=[['LoRa, Sigfox','868 MHz',.868],['RFID UHF','868 MHz',.868],['GPS','1,575 GHz',1.575],['Bluetooth, Wi-Fi','2,4 GHz',2.4],['Wi-Fi 5','5 GHz',5],['4G, 5G','0,7 à 3,5 GHz',3.5]];let s='';L.forEach(([a,b,f],i)=>{if(p<i*.12)return;const y=50+i*55;s+=`<rect x="60" y="${y}" width="480" height="44" rx="10" style="fill:${i%2?'var(--soft)':'var(--acc-soft)'}"/>`+T(80,y+28,a,{s:16,b:1,a:'start'})+T(330,y+28,b,{s:15,a:'start'})+T(520,y+28,'λ ≈ '+fr(30/f,0)+' cm',{s:14,b:1,a:'end',c:AI})});return s}
function antenne(p){let s=`<line x1="300" y1="300" x2="300" y2="${300-130*ease(seg(p,0,.4))}" style="stroke:${INK};stroke-width:5"/><rect x="200" y="300" width="200" height="14" style="fill:var(--line)"/>`+T(300,340,'plan de masse',{s:13,c:MUT});
  if(p>.4)s+=`<path d="M330 300V170" style="stroke:${C2};stroke-width:2"/>`+T(340,240,'λ ÷ 4',{s:16,b:1,c:C2,a:'start'});if(p>.55)for(let r=1;r<4;r++){const rr=r*40+((p*200)%40);s+=`<path d="M${300-rr} 235A${rr} ${rr} 0 0 1 ${300+rr} 235" style="fill:none;stroke:${ACC};stroke-width:2;opacity:${1-r*.25}"/>`}
  if(p>.75)s+=T(300,385,'868 MHz : λ = 34,6 cm ⇒ antenne quart d’onde de 8,6 cm',{s:16,b:1,c:AI});return s}
function friis(p){let s=`<circle cx="90" cy="200" r="34" style="fill:var(--acc-soft);stroke:${ACC};stroke-width:2"/>`+T(90,206,'E',{s:18,b:1})+`<circle cx="510" cy="200" r="34" style="fill:var(--acc-soft);stroke:${ACC};stroke-width:2"/>`+T(510,206,'R',{s:18,b:1});
  for(let r=1;r<=5;r++){const rr=r*70*ease(seg(p,0,.6));s+=`<circle cx="90" cy="200" r="${rr}" style="fill:none;stroke:${C2};stroke-width:1.5;opacity:${1-r*.16}"/>`}
  if(p>.5)s+=T(300,60,'la puissance se répartit sur une sphère de rayon d',{s:15,b:1})+T(300,330,'A_{EL} (dB) = 20 log(4πd ÷ λ)',{s:18,b:1,c:AI});if(p>.75)s+=T(300,370,'P_{r} = P_{e} + G_{e} + G_{r} − A_{EL} − pertes',{s:17,b:1})+T(300,400,'doubler la distance coûte 6 dB',{s:14,c:MUT});return s}
function modul(p,kind='ask'){const bits=[1,0,1,1,0,0,1,0];const f=t=>{const b=bits[Math.min(7,Math.floor(t))];return kind==='ask'?(b?1:.2)*Math.sin(2*Math.PI*6*t):kind==='fsk'?Math.sin(2*Math.PI*(b?8:4)*t):Math.sin(2*Math.PI*6*t+(b?0:Math.PI))};
  let s='';bits.forEach((b,i)=>{s+=T(90+i*55+27,60,String(b),{s:18,b:1,c:b?ACC:MUT})});s+=plot(90,80,440,80,[0,8],[-.2,1.2],[{pts:Array.from({length:801},(_,i)=>[i/100,bits[Math.min(7,Math.floor(i/100))]]),c:INK}],'','données',{});
  s+=plot(90,200,440,140,[0,8],[-1.3,1.3],[{pts:Array.from({length:Math.max(2,Math.round(1601*ease(seg(p,0,.7))))},(_,i)=>[i/200,f(i/200)]),c:ACC}],'t (en bits)','porteuse modulée',{});
  return s+T(300,395,{ask:'ASK : l’amplitude porte l’information',fsk:'FSK : la fréquence porte l’information',psk:'PSK : la phase porte l’information'}[kind],{s:16,b:1,c:AI})}
const SL=[
 {title:'L’onde électromagnétique',dur:12,html:`<p>Une antenne parcourue par un courant variable émet une <b>onde électromagnétique</b> : un champ électrique et un champ magnétique qui se propagent, même dans le vide, à c = 3,00 × 10⁸ m/s.</p><p class="f">λ = \\frac{c}{f}</p>`,frame:onde},
 {title:'Les bandes de fréquences',dur:11,html:`<p>Le spectre radio est partagé et réglementé. Les objets connectés utilisent des <b>bandes libres</b> (ISM) : 868 MHz en Europe pour LoRa et Sigfox, 2,4 GHz pour Bluetooth et Wi-Fi.</p><p>La puissance émise y est limitée (par exemple 25 mW, soit 14 dBm, à 868 MHz).</p>`,frame:bandes},
 {title:'L’antenne',dur:12,html:`<p>Une antenne efficace a une taille liée à λ : l’antenne <b>quart d’onde</b> mesure λ ÷ 4.</p><p>Le <b>gain</b> d’une antenne (en dBi) traduit sa directivité : elle concentre la puissance dans certaines directions, sans en créer.</p>`,frame:antenne},
 {title:'L’affaiblissement en espace libre',dur:14,html:`<p>La puissance émise se répartit sur des sphères de plus en plus grandes : elle décroît en 1 ÷ d². En dB :</p><p class="f">A_{EL} = 20 log(\\frac{4πd}{λ})</p><p>Obstacles, murs et végétation ajoutent des pertes.</p>`,frame:friis},
 {title:'Le bilan de liaison',dur:13,html:`<p>On additionne gains et pertes en dB :</p><p class="f">P_{r} = P_{e} + G_{e} + G_{r} − A_{EL} − L_{câbles}</p><p>La liaison fonctionne si P<sub>r</sub> dépasse la <b>sensibilité</b> du récepteur, avec une marge contre les évanouissements.</p>`,frame:friis},
 {title:'Moduler une porteuse',dur:13,html:`<p>Les données ne sont pas émises telles quelles : elles <b>modulent</b> une onde porteuse de haute fréquence, adaptée à l’antenne et à la bande autorisée.</p><p>En ASK, on fait varier l’amplitude ; en FSK la fréquence ; en PSK la phase.</p>`,frame:p=>modul(p,'ask')},
 {title:'FSK et PSK',dur:11,html:`<p>La FSK et la PSK résistent mieux aux bruits d’amplitude que l’ASK. LoRa utilise une modulation à étalement de spectre (chirp) : très bonne sensibilité, mais débit faible.</p><p>Compromis général : <b>portée contre débit</b>.</p>`,frame:p=>modul(p,p<.5?'fsk':'psk')}];

const EXO={vars:()=>({f:PICK([.868,2.4,5,.433]),d:PICK([.5,1,2,5]),Pe:PICK([10,14,20]),G:PICK([0,2,3]),A:PICK([100,110,120])}),stages:[
 {title:'Longueur d’onde',kind:'num',html:v=>`<p>Une liaison utilise une porteuse de ${fr(v.f*1000,0)} MHz.</p>`,q:'Longueur d’onde (en cm) ?',u:'cm',a:v=>3e8/(v.f*1e9)*100,tol:.01,hints:['λ = c / f, f en Hz.'],frame:onde},
 {title:'Antenne quart d’onde',kind:'num',html:v=>`<p>Même fréquence : ${fr(v.f*1000,0)} MHz.</p>`,q:'Longueur d’une antenne quart d’onde (en cm) ?',u:'cm',a:v=>3e8/(v.f*1e9)*25,tol:.01,hints:['ℓ = λ / 4.'],frame:antenne},
 {title:'Affaiblissement',kind:'num',html:v=>`<p>Distance d = ${fr(v.d,1)} km, porteuse ${fr(v.f*1000,0)} MHz.</p>`,q:'Affaiblissement en espace libre (en dB) ?',u:'dB',a:v=>20*Math.log10(4*Math.PI*v.d*1000/(3e8/(v.f*1e9))),tol:.01,hints:['A = 20 log(4πd / λ), d et λ en mètres.'],frame:friis},
 {title:'Puissance reçue',kind:'num',html:v=>`<p>P<sub>e</sub> = ${v.Pe} dBm ; antennes de ${v.G} dBi chacune ; affaiblissement total ${v.A} dB.</p>`,q:'P<sub>r</sub> (en dBm) ?',u:'dBm',a:v=>v.Pe+2*v.G-v.A,tol:.01,hints:['P_r = P_e + G_e + G_r − A.'],frame:friis},
 {title:'Quelle modulation ?',kind:'choice',html:`<p>Une porteuse garde une amplitude et une fréquence constantes, mais change de phase de 180° à chaque bit 0.</p>`,q:'De quelle modulation s’agit-il ?',opts:['PSK','ASK','FSK','Aucune modulation'],a:0,why:[,'L’amplitude est constante.','La fréquence est constante.','La phase change : c’est une modulation.'],hints:['Quelle grandeur de la porteuse varie ?'],frame:p=>modul(1,'psk')},
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Relier fréquence, longueur d’onde et taille d’antenne.</li><li>Faire un bilan de liaison radio en dB.</li><li>Reconnaître les modulations ASK, FSK, PSK.</li></ul></div><p>Dans <b>Manipuler</b>, dimensionne une liaison LoRa.</p>`,frame:friis}]};

/* paillasse : bilan de liaison LoRa */
const SF=[{n:7,s:-123,d:5470},{n:9,s:-129,d:1760},{n:10,s:-132,d:980},{n:12,s:-137,d:250}],ANT=[0,2,5];
const DEF={title:'Dimensionner une liaison LoRa',kick:'Paillasse virtuelle · bilan de liaison radio',
mission(){return{d:PICK([1,2,4,8,15]),Lo:PICK([10,15,20]),Pe:14}},
objs(){return[]},
init(){return{s:0,g:0,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un capteur agricole doit joindre une passerelle LoRa à <b>${M.d} km</b> (868 MHz). L’émetteur fournit 14 dBm (maximum autorisé) ; la passerelle a une antenne de 5 dBi ; les obstacles ajoutent <b>${M.Lo} dB</b> de pertes. On veut une marge de 10 dB.</p><ol><li>Calcule l’affaiblissement en espace libre.</li><li>Choisis l’antenne du capteur et le facteur d’étalement SF (plus SF est grand, meilleure est la sensibilité, mais plus lent est le débit et plus l’émission consomme).</li><li>Valide le réglage au <b>plus petit SF</b> possible.</li></ol>`,
draw(S,M){const lam=3e8/868e6,A=20*Math.log10(4*Math.PI*M.d*1000/lam),sf=SF[S.s],Pr=M.Pe+ANT[S.g]+5-A-M.Lo;let s=`<g transform="translate(0,-40) scale(1,.8)">${friis(.55)}</g>`;
  s+=`<rect x="20" y="270" width="560" height="140" rx="12" style="fill:var(--soft)"/>`+T(40,300,'d = '+M.d+' km · antenne capteur '+ANT[S.g]+' dBi · SF'+sf.n+' (sensibilité '+sf.s+' dBm, '+sf.d+' bit/s)',{s:14,b:1,a:'start'});
  if(S.ans.a){s+=T(40,335,'A_{EL} = '+fr(A,1)+' dB ;  P_{r} = '+fr(Pr,1)+' dBm',{s:16,b:1,a:'start'})+T(40,370,'marge = '+fr(Pr-sf.s,1)+' dB',{s:16,b:1,a:'start',c:Pr-sf.s>=10?AI:C3})}return s},
controls(){return[{label:'Calcul',items:[{inp:'a',ph:'A_EL =',u:'dB'},{t:'Vérifier',a:'calc'}]},{label:'Antenne du capteur',items:ANT.map((g,i)=>({t:g+' dBi',a:'g'+i}))},{label:'Facteur d’étalement',items:SF.map((x,i)=>({t:'SF'+x.n,a:'s'+i}))},{label:'Conclusion',items:[{t:'Valider la liaison',a:'ok'}]}]},
act(a,S,M,E){const lam=3e8/868e6,A=20*Math.log10(4*Math.PI*M.d*1000/lam);if(a[0]==='g'){S.g=+a.slice(1);return true}if(a[0]==='s'){S.s=+a.slice(1);return true}
  if(a==='calc'){const x=E.inp('a');S.ans.a=E.cmp(x,A,Math.abs(x-A)<=.3);return S.ans.a?E.ok('A_EL = '+fr(A,1)+' dB (λ = '+fr(lam*100,1)+' cm).'):E.err('A_EL = 20 log(4π d / λ), avec d en m et λ = c / f.','a')}
  if(a==='ok'){if(!S.ans.a)return E.err('Calcule d’abord l’affaiblissement.','calc');const mg=s=>M.Pe+ANT[S.g]+5-A-M.Lo-SF[s].s;if(mg(S.s)<10)return E.err('Marge insuffisante : '+fr(mg(S.s),1)+' dB.','mg');
   const bs=SF.findIndex(x=>M.Pe+5+5-A-M.Lo-x.s>=10);
   if(S.s!==bs)return E.err('La liaison passe, mais avec la meilleure antenne un SF plus petit suffirait (émission plus courte, moins d’énergie).','sf');S.ans.ok=true;return E.ok('Liaison validée en SF'+SF[S.s].n+' : marge '+fr(mg(S.s),1)+' dB, débit '+SF[S.s].d+' bit/s.')}},
hint(S,M){return 'Une antenne plus directive coûte peu d’énergie ; augmenter SF allonge chaque émission. Prends d’abord la meilleure antenne.'},
bilan(S,M){return{items:[[!!S.ans.a,'Affaiblissement calculé',''],[!!S.ans.ok,'Réglage optimal','plus petit SF avec marge de 10 dB']],html:'<p class="small">Chaque cran de SF double environ la durée d’émission, donc l’énergie consommée par message.</p>'}},
demo:[['f',(S,M,B)=>{const lam=3e8/868e6,A=20*Math.log10(4*Math.PI*M.d*1000/lam);B.input('a',fr(A,2));B.act('calc');B.act('g2');const bs=SF.findIndex(x=>14+5+5-A-M.Lo-x.s>=10);B.act('s'+(bs<0?3:bs));B.act('ok')}]]};

window.CHAP={num:7,level:'bts',fam:'sig',drill:'bts-sig07',chip:'7',theme:'ondes',themeName:'BTS Ciel · Ondes et signaux',title:'Transmission en espace libre et modulation',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'modulations',label:'ASK, FSK, PSK',type:'slides',kick:'Animation',slides:[['ask','Modulation d’amplitude'],['fsk','Modulation de fréquence'],['psk','Modulation de phase']].map(([k,t])=>({title:t,dur:8,html:'<p>Les mêmes 8 bits, transmis par la porteuse.</p>',frame:p=>modul(p,k)}))},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
