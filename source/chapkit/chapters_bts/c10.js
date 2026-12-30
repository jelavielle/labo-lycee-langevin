{
/* BTS Ciel · Chapitre 10 · Numérisation d’une tension (plan C10 de Dje) */
//@include btskit.js
//@use G4 chapters_bts_src/sig04.js
const D=MG.D,box=MG.box;const F=i=>STL.sl(G4,'cours',i)[0].frame;
function types(p){const sig=t=>1.6+1.2*Math.sin(2*Math.PI*t)+.3*Math.sin(6*Math.PI*t);const q=.5;let s='';const L=['analogique','échantillonné','quantifié','numérique'];
  L.forEach((n,i)=>{if(p<i*.2)return;const x=40+(i%2)*285,y=40+Math.floor(i/2)*185;s+=T(x+120,y+8,n,{s:15,b:1});const X=t=>x+t*240,Y=u=>y+150-u/3.3*120;s+=`<line x1="${x}" y1="${y+150}" x2="${x+240}" y2="${y+150}" style="stroke:${INK}"/>`;
   if(i===0){let d='';for(let k=0;k<=200;k++){const t=k/200;d+=(k?'L':'M')+X(t)+' '+Y(sig(t))}s+=`<path d="${d}" style="fill:none;stroke:${ACC};stroke-width:2.5"/>`}
   else if(i<3)for(let k=0;k<=16;k++){const t=k/16,u=i===1?sig(t):Math.floor(sig(t)/q)*q;s+=`<line x1="${X(t)}" y1="${Y(0)}" x2="${X(t)}" y2="${Y(u)}" style="stroke:${ACC};stroke-width:2"/><circle cx="${X(t)}" cy="${Y(u)}" r="4" style="fill:${ACC}"/>`}
   else for(let k=0;k<8;k++){const t=k/8,u=Math.floor(sig(t)/q);s+=T(x+15+k*29,y+100,u.toString(2).padStart(3,'0'),{s:12,b:1,c:AI})}});return s}
function specE(p,f=1,fe=5){const L=[[f,1]];for(let k=1;k<=3;k++){L.push([k*fe-f,1]);L.push([k*fe+f,1])}const X=v=>60+v/16*480;let s=BK.spec(60,70,480,200,L.filter(q=>q[0]<=16),16,1.4,ease(seg(p,0,.6)),{tx:[0,f,fe,2*fe,3*fe],txl:v=>v===f?'f':v?(v/fe)+'f_{e}':'0',xl:'fréquence'});
  if(p>.65)s+=`<rect x="60" y="70" width="${X(fe/2)-60}" height="200" style="fill:${C2};opacity:.12"/>`+T(X(fe/4),92,'0 à f_{e} ÷ 2',{s:13,b:1,c:C2});if(p>.8)s+=T(300,330,'le spectre échantillonné contient f et les raies k f_{e} ± f',{s:15,b:1,c:AI})+T(300,360,'pas de recouvrement si f_{e} − f ≥ f, soit f_{e} ≥ 2 f_{max}',{s:15,b:1});return s}
function can(p,se=2.04,n=8,Umin=0,Umax=10){const q=(Umax-Umin)/2**n,M=Math.floor((se-Umin)/q);return D([{p:['ΔU = U_{CAN,max} − U_{CAN,min} = 10 V']},{p:['q = ',{f:['ΔU','2ⁿ']},' = ',{f:['10','256']},' = 39,1 mV']},{p:['X = ',{f:['s_{e} − U_{CAN,min}','q']},' = ',{f:[fr(se,2),'0,0391']},' = '+fr((se-Umin)/q,1)]},{p:[box('M = '+M+' = '+M.toString(2).padStart(n,'0')+' en binaire',ACC)],n:'partie entière de X'}],{fs:18,x:20})(p)}
function snr(p){const pts=[4,8,10,12,16,24].map(n=>[n,6.02*n+1.76]);let s=plot(90,60,420,250,[0,25],[0,160],[{pts,c:ACC,dots:1}],'n (bits)','SNR_{dB}',{tx:[0,8,12,16,24],ty:[0,50,100,150]});if(p>.6)s+=T(300,370,'SNR_{dB} ≈ 6 × n : chaque bit gagne 6 dB',{s:16,b:1,c:AI})+T(300,398,'CD audio (16 bits) : environ 96 dB',{s:14,c:MUT});return s}
const SL=[
 {title:'Les différents types de signaux',dur:14,html:`<p>Un signal <b>analogique</b> varie continûment. <b>Échantillonné</b>, il n’est connu qu’à des instants réguliers. <b>Quantifié</b>, ses valeurs sont arrondies à des niveaux. <b>Numérique</b>, chaque valeur est codée par un nombre binaire.</p>`,frame:types},
 {title:'Grandeurs caractéristiques',dur:13,html:`<p class="f">f_{e} = \\frac{1}{T_{e}}   ;   N_{tot} = Δt × f_{e}   ;   N = \\frac{f_{e}}{f}</p><p>N<sub>tot</sub> : nombre d’échantillons pendant Δt ; N : nombre d’échantillons par période d’un signal de fréquence f.</p>`,frame:F(1)},
 {title:'Spectre d’un signal échantillonné',dur:14,html:`<p>Le spectre d’un signal échantillonné contient les raies du signal et leurs « copies » aux fréquences :</p><p class="f">k × f_{e} ± f_{n}   (k entier non nul)</p>`,frame:p=>specE(p)},
 {title:'Condition de réversibilité : Shannon',dur:13,html:`<p class="f">f_{e} ≥ 2 × f_{max}</p><p>Échantillonnage correct ⇔ opération réversible ⇔ f<sub>e</sub> ≥ 2 f<sub>max</sub>. On restitue alors le signal avec un filtre passe-bas qui ne garde que les fréquences inférieures à f<sub>e</sub> ÷ 2.</p>`,frame:F(2)},
 {title:'Le repliement de spectre',dur:12,html:`<p>Si f<sub>e</sub> < 2 f<sub>max</sub>, des raies k f<sub>e</sub> − f tombent dans la bande utile : une fausse fréquence apparaît.</p>`,frame:F(3)},
 {title:'Le filtre anti-repliement',dur:13,html:`<p><b>Méthode :</b> avant l’échantillonneur, un passe-bas de fréquence de coupure f<sub>c</sub> comprise entre la plus haute fréquence utile et f<sub>e</sub> ÷ 2 supprime ce qui pourrait se replier.</p><p class="small">Exemple : signal utile jusqu’à 3 kHz, f<sub>e</sub> = 8 kHz : 3,0 kHz < f<sub>c</sub> < 4,0 kHz.</p>`,frame:F(0)},
 {title:'Signal non périodique',dur:10,html:`<p>Pour un signal non périodique dont le spectre est limité à f<sub>max</sub>, la même condition f<sub>e</sub> ≥ 2 f<sub>max</sub> s’applique : c’est le cas de la voix (3,4 kHz en téléphonie, f<sub>e</sub> = 8 kHz).</p>`,frame:p=>specE(p,1.5,4)},
 {title:'Le système bloqueur',dur:11,html:`<p>Le CAN a besoin d’une durée T<sub>CAN</sub> pour convertir. Le <b>bloqueur</b> maintient la valeur échantillonnée constante pendant ce temps. Il faut :</p><p class="f">T_{e} > T_{CAN}</p>`,frame:F(4)},
 {title:'Le CAN : résolution',dur:14,html:`<p>Un CAN de n bits sur la plage ΔU = U<sub>CAN,max</sub> − U<sub>CAN,min</sub> a une résolution (quantum) :</p><p class="f">q = \\frac{ΔU}{2ⁿ}</p>`,frame:p=>F(5)(p)},
 {title:'Méthode : nombre en sortie du CAN',dur:16,html:`<p>M<sub>(10)</sub> est la <b>partie entière</b> de :</p><p class="f">X = \\frac{s_{e} − U_{CAN,min}}{q}</p><p>puis on le convertit en binaire sur n bits.</p>`,frame:p=>can(p)},
 {title:'Le CNA : restitution',dur:14,html:`<p>Pour un CNA de n bits sur ΔU : q = ΔU ÷ (2ⁿ − 1). Le nombre M<sub>(10)</sub> donne la tension :</p><p class="f">x = U_{CNA,min} + M_{(10)} × q</p><p>(ou + q ÷ 2 selon la règle de quantification choisie).</p>`,frame:D([{p:['q = ',{f:['ΔU','2ⁿ − 1']},' = ',{f:['10','255']},' = 39,2 mV']},{p:['x = 0 + 82 × 0,0392']},{p:[box('x = 3,22 V',ACC)]}],{fs:20,x:30})},
 {title:'Erreur de quantification',dur:12,html:`<p class="f">b = s_{e} − x</p><p>Avec la quantification par défaut, 0 ≤ b < q ; centrée, −q ÷ 2 ≤ b < q ÷ 2. Cette erreur se comporte comme un <b>bruit</b> ajouté au signal.</p>`,frame:F(4)},
 {title:'Rapport signal sur bruit d’un CAN',dur:12,html:`<p>Pour un signal qui occupe toute la plage du CAN :</p><p class="f">SNR_{dB} ≈ 6 × n</p><p>Chaque bit supplémentaire améliore le SNR d’environ 6 dB.</p>`,frame:snr}];

const EXO={vars:()=>({fe:PICK([8,10,44.1,48]),f:PICK([1,2,4]),n:PICK([8,10,12]),dU:PICK([3.3,5,10]),se:PICK([1.23,2.04,2.71,3.05]),dt:PICK([.5,1,2])}),stages:[
 {title:'Nombre d’échantillons',kind:'num',html:v=>`<p>f<sub>e</sub> = ${fr(v.fe,1)} kHz ; durée d’acquisition ${fr(v.dt,1)} s.</p>`,q:'N<sub>tot</sub> ?',a:v=>v.fe*1000*v.dt,tol:.01,hints:['N_tot = Δt × f_e.'],frame:F(1)},
 {title:'Échantillons par période',kind:'num',html:v=>`<p>Signal de ${v.f} kHz échantillonné à ${fr(v.fe,1)} kHz.</p>`,q:'N ?',a:v=>v.fe/v.f,tol:.01,hints:['N = f_e / f.'],frame:F(1)},
 {title:'Quantum',kind:'num',html:v=>`<p>CAN ${v.n} bits ; ΔU = ${fr(v.dU,1)} V.</p>`,q:'q (en mV) ?',u:'mV',a:v=>v.dU/2**v.n*1000,tol:.01,hints:['q = ΔU / 2ⁿ.'],frame:p=>can(1)},
 {title:'Nombre en sortie',kind:'num',html:v=>`<p>Même CAN (U<sub>CAN,min</sub> = 0 V) ; s<sub>e</sub> = ${fr(v.se,2)} V.</p>`,q:'M<sub>(10)</sub> ?',a:v=>Math.floor(v.se/(v.dU/2**v.n)),tol:.0001,hints:['M = partie entière de s_e / q.'],frame:p=>can(1)},
 {title:'SNR',kind:'num',html:v=>`<p>CAN ${v.n} bits.</p>`,q:'SNR<sub>dB</sub> approximatif ?',u:'dB',a:v=>6*v.n,tol:.02,hints:['SNR_dB ≈ 6n.'],frame:snr},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Distinguer signaux analogique, échantillonné, quantifié, numérique.</li><li>Appliquer Shannon et dimensionner un filtre anti-repliement.</li><li>Calculer q, le nombre en sortie d’un CAN, la tension d’un CNA et le SNR.</li></ul></div>`,frame:types}]};

/* paillasse : conversion CAN puis CNA */
const DEF2={title:'Convertir une tension avec un CAN, puis la restituer',kick:'Paillasse virtuelle : CAN et CNA',
mission(){return{n:PICK([3,4,8]),dU:PICK([3.3,5]),se:RND(.4,3.2,3)}},
objs(){return[]},
init(){return{ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un capteur délivre s<sub>e</sub> = <b>${fr(M.se,3)} V</b>. Un CAN de <b>${M.n} bits</b> sur 0 – ${fr(M.dU,1)} V le numérise, puis un CNA de mêmes caractéristiques le restitue.</p><ol><li>Calcule le quantum du CAN q = ΔU ÷ 2ⁿ.</li><li>Calcule M<sub>(10)</sub> puis M<sub>(2)</sub> (sur ${M.n} bits).</li><li>Calcule la tension restituée x = M × q′ avec q′ = ΔU ÷ (2ⁿ − 1), puis l’erreur b = s<sub>e</sub> − x.</li></ol>`,
draw(S,M){const q=M.dU/2**M.n,Mx=Math.floor(M.se/q),q2=M.dU/(2**M.n-1),x=Mx*q2;let s=BK.chain([['s_{e}',fr(M.se,3)+' V'],['CAN',M.n+' bits'],['M',S.ans.m?Mx.toString(2).padStart(M.n,'0'):'?'],['CNA',M.n+' bits'],['x',S.ans.x?fr(x,3)+' V':'?']],40,1,100,14);
  const N=2**M.n,Y=u=>340-u/M.dU*200;s+=`<line x1="60" y1="340" x2="560" y2="340" style="stroke:${INK}"/>`;if(N<=16)for(let k=0;k<=N;k++)s+=`<line x1="60" y1="${Y(k*q)}" x2="560" y2="${Y(k*q)}" style="stroke:var(--line);stroke-dasharray:3 4"/>`+(k<N?T(52,Y(k*q)+4,k.toString(2).padStart(M.n,'0'),{s:11,a:'end',c:MUT}):'');
  s+=`<line x1="120" y1="${Y(M.se)}" x2="540" y2="${Y(M.se)}" style="stroke:${ACC};stroke-width:3"/>`+T(545,Y(M.se)+4,'s_{e}',{s:14,b:1,a:'start',c:ACC});if(S.ans.x)s+=`<line x1="120" y1="${Y(x)}" x2="540" y2="${Y(x)}" style="stroke:${C2};stroke-width:3;stroke-dasharray:7 5"/>`+T(545,Y(x)+18,'x',{s:14,b:1,a:'start',c:C2});return s},
controls(){return[{label:'CAN',items:[{inp:'q',ph:'q =',u:'mV'},{inp:'m',ph:'M(10) =',w:80},{inp:'b2',ph:'M(2) =',w:110},{t:'Vérifier',a:'can'}]},{label:'CNA',items:[{inp:'x',ph:'x =',u:'V'},{inp:'b',ph:'b =',u:'mV'},{t:'Vérifier',a:'cna'}]}]},
act(a,S,M,E){const q=M.dU/2**M.n,Mx=Math.floor(M.se/q),q2=M.dU/(2**M.n-1),x=Mx*q2;
  if(a==='can'){const qq=E.inp('q'),m=E.inp('m');S.ans.q=E.cmp(qq,q*1000,Math.abs(qq-q*1000)<=.005*q*1000);if(!S.ans.q)return E.err('q = ΔU / 2ⁿ, puis en mV.','q');if(!E.cmp(m,Mx,m===Mx))return E.err('M(10) = partie entière de s_e / q (on ne l’arrondit pas au plus proche).','m');const raw=String((S.inputs||{}).b2||'');if(raw.replace(/\s/g,'')!==Mx.toString(2).padStart(M.n,'0'))return E.err('Écris M en binaire sur exactement '+M.n+' bits (zéros à gauche compris).','bin');S.ans.m=true;return E.ok('M = '+Mx+' = '+Mx.toString(2).padStart(M.n,'0')+'.')}
  if(a==='cna'){if(!S.ans.m)return E.err('Termine d’abord la conversion par le CAN.','can');const xx=E.inp('x'),bb=E.inp('b');S.ans.x=E.cmp(xx,x,Math.abs(xx-x)<=.003);if(!S.ans.x)return E.err('q′ = ΔU / (2ⁿ − 1) ; x = M × q′.','x');const b0=(M.se-x)*1000;S.ans.b=E.cmp(bb,b0,Math.abs(bb-b0)<=2);if(!S.ans.b)return E.err('b = s_e − x, en mV (elle peut être négative avec q′).','b');return E.ok('x = '+fr(x,3)+' V ; erreur b = '+fr(b0,0)+' mV.')}},
hint(S,M){return 'Avec peu de bits, l’erreur de quantification est grande : compare 3 bits et 8 bits.'},
bilan(S,M){return{items:[[!!S.ans.q,'Quantum',''],[!!S.ans.m,'Nombre en sortie du CAN','décimal et binaire'],[!!S.ans.x,'Tension restituée',''],[!!S.ans.b,'Erreur de quantification','']],html:'<p class="small">Le CAN de ton cours a un quantum ΔU ÷ 2ⁿ, le CNA un quantum ΔU ÷ (2ⁿ − 1).</p>'}},
demo:[['f',(S,M,B)=>{const q=M.dU/2**M.n,Mx=Math.floor(M.se/q),x=Mx*M.dU/(2**M.n-1);B.input('q',fr(q*1000,3));B.input('m',Mx);B.input('b2',Mx.toString(2).padStart(M.n,'0'));B.act('can');B.input('x',fr(x,4));B.input('b',fr((M.se-x)*1000,2));B.act('cna')}]]};

window.CHAP={num:10,level:'bts',drill:'bts-c10',chip:'10',theme:'ondes',themeName:'BTS Ciel',title:'Numérisation d’une tension',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 STL.tab(G4,'shannon'),
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'can',label:'Manipuler : CAN et CNA 🖐',type:'manip',def:DEF2},
 STL.tab(G4,'paillasse',{label:'Manipuler : choisir fe et n 🖐'})]};
}
