{
/* BTS Ciel · Chapitre 6 · Impédances électriques, adaptations d’impédances (plan C06 de Dje) */
//@include btskit.js
//@use E4 chapters_bts_src/elec04.js
//@use E2 chapters_bts_src/elec02.js
const D=MG.D,box=MG.box;const F=i=>STL.sl(E4,'cours',i)[0].frame;
function bfhf(p){const L=[['bobine L','Z_{L} = jLω','fil (Z → 0)','interrupteur ouvert'],['condensateur C','Z_{C} = 1 ÷ (jCω)','interrupteur ouvert','fil (Z → 0)'],['résistance R','Z_{R} = R','R','R']];let s=T(160,40,'dipôle',{s:15,b:1})+T(330,40,'basses fréquences',{s:15,b:1})+T(500,40,'hautes fréquences',{s:15,b:1});
  L.forEach(([a,b,c,d],i)=>{if(p<.1+i*.25)return;const y=70+i*95;s+=`<rect x="30" y="${y}" width="545" height="80" rx="12" style="fill:${i%2?'var(--soft)':'var(--acc-soft)'}"/>`+T(160,y+32,a,{s:16,b:1})+T(160,y+58,b,{s:14,c:MUT})+T(330,y+45,c,{s:15,b:1,c:AI})+T(500,y+45,d,{s:15,b:1,c:AI})});return s}
function pontZ(p){let s=BK.wire([[120,110],[200,110]])+BK.R(230,110,'R')+BK.wire([[260,110],[380,110],[380,160]])+BK.C(380,190,'C',true)+BK.wire([[380,220],[380,290],[120,290]])+BK.wire([[380,110],[470,110]])+BK.wire([[380,290],[470,290]]);
  s+=BK.U(100,280,100,120,'e',C1,-1)+BK.U(490,280,490,120,'u_{C}',C2,1);if(p>.3)s+=T(300,345,'u_{C} = e × Z_{C} ÷ (Z_{R} + Z_{C})',{s:18,b:1,c:AI});if(p>.6)s+=T(300,380,'BF : C ouvert ⇒ u_{C} = e ;  HF : C fil ⇒ u_{C} = 0 : passe-bas',{s:15,b:1});return s}
function casc(p){let s=BK.box(40,140,170,90,'système 1','Z_{s}')+arrow(210,185,290,185,INK)+BK.box(290,140,170,90,'système 2','Z_{e}');if(p>.4)s+=T(300,280,'adaptation en tension : Z_{e} ≫ Z_{s}',{s:18,b:1,c:AI})+T(300,315,'presque toute la tension de sortie du système 1 arrive au système 2',{s:15});if(p>.75)s+=T(300,355,'ex. : oscilloscope (1 MΩ) sur un GBF (50 Ω) : chute négligeable',{s:14,c:MUT});return s}
function pR(p,Rs=50){const E=2;const pts=Array.from({length:200},(_,i)=>{const R=1+i*1.5;return[R,E*E*R/((R+Rs)**2)*1000]});const k=Math.max(2,Math.round(200*ease(seg(p,0,.6))));let s=plot(90,60,420,250,[0,300],[0,22],[{pts:pts.slice(0,k),c:ACC}],'R_{charge} (Ω)','P (mW)',{tx:[0,50,100,200,300],ty:[0,5,10,15,20]});
  const X=R=>90+R/300*420;if(p>.65)s+=`<line x1="${X(Rs)}" y1="60" x2="${X(Rs)}" y2="310" style="stroke:${C3};stroke-width:2;stroke-dasharray:6 4"/>`+T(X(Rs)+8,80,'R = R_{s} = 50 Ω',{s:14,b:1,a:'start',c:C3});if(p>.8)s+=T(300,370,'adaptation en puissance : la puissance reçue est maximale pour R = R_{s}',{s:15,b:1,c:AI});return s}
function arqs(p){let s=BK.wire([[60,200],[540,200]],INK,3);const v=ease(seg(p,0,.8));s+=`<circle cx="${60+480*v}" cy="200" r="9" style="fill:${ACC}"/>`+T(300,170,'l’onde électrique parcourt le circuit en Δt = L ÷ c',{s:15,b:1});if(p>.5)s+=T(300,260,'ARQS : T ≫ Δt, soit f ≪ 10⁹ Hz pour un circuit de quelques cm',{s:16,b:1,c:AI})+T(300,295,'l’intensité est alors la même en tout point d’une branche',{s:14,c:MUT});return s}
const SL=[
 {title:'L’approximation des régimes quasi stationnaires',dur:13,html:`<p>Les lois de Kirchhoff restent valables en régime variable si la durée de propagation Δt dans le circuit est négligeable devant la période :</p><p class="f">T ≫ Δt</p><p>C’est l’<b>ARQS</b> : pour des circuits de laboratoire, f ≪ 10⁹ Hz.</p>`,frame:arqs},
 {title:'Régime transitoire et régime sinusoïdal forcé',dur:11,html:`<p>À la mise sous tension, un circuit passe par un <b>régime transitoire</b>. Ensuite, attaqué par une sinusoïde, toutes ses tensions et intensités sont sinusoïdales de <b>même fréquence</b> : c’est le <b>régime sinusoïdal forcé</b>, cadre de ce chapitre.</p>`,frame:F(2)},
 {title:'La notation complexe',dur:13,html:`<p>À u(t) = U<sub>m</sub> cos(ωt + φ), on associe le nombre complexe :</p><p class="f">u = U_{m} e^{j(ωt + φ)}</p><p>u(t) est sa partie réelle. j² = −1 et j = e<sup>jπ/2</sup>.</p>`,frame:F(3)},
 {title:'L’impédance complexe',dur:13,html:`<p class="f">u = Z × i  ⇔  Z = \\frac{u}{i}</p><p class="f">Z = |Z| × e^{jφ}</p><p>|Z| = U<sub>m</sub> ÷ I<sub>m</sub> (en Ω) ; φ est le déphasage de u par rapport à i.</p>`,frame:F(3)},
 {title:'La bobine idéale',dur:11,html:`<p class="f">Z_{L} = jLω   ;   |Z_{L}| = Lω   ;   φ = +π/2</p><p>La tension est en <b>avance</b> d’un quart de période sur l’intensité.</p>`,frame:F(5)},
 {title:'Le condensateur idéal',dur:11,html:`<p class="f">Z_{C} = \\frac{1}{jCω}   ;   |Z_{C}| = \\frac{1}{Cω}   ;   φ = −π/2</p><p>La tension est en <b>retard</b> d’un quart de période sur l’intensité.</p>`,frame:F(5)},
 {title:'Le conducteur ohmique',dur:9,html:`<p class="f">Z_{R} = R   ;   φ = 0</p><p>Tension et intensité sont en phase.</p>`,frame:F(5)},
 {title:'Forme algébrique',dur:12,html:`<p class="f">Z = R + jX</p><p>R est la partie réelle (résistance), X la partie imaginaire (réactance). |Z| = √(R² + X²) ; tan φ = X ÷ R.</p>`,frame:F(6)},
 {title:'Comportements en BF et en HF',dur:14,html:`<p>À basse fréquence, Lω → 0 : la bobine se comporte comme un <b>fil</b> ; 1 ÷ (Cω) → ∞ : le condensateur comme un <b>interrupteur ouvert</b>. À haute fréquence, c’est l’inverse.</p>`,frame:bfhf},
 {title:'Méthode : nature du filtrage',dur:14,html:`<p><b>Méthode :</b> remplacer chaque dipôle par son équivalent BF, puis HF, et regarder si la sortie vaut l’entrée ou 0.</p><ul><li>sortie = entrée en BF et 0 en HF : passe-bas ;</li><li>0 en BF et entrée en HF : passe-haut ;</li><li>0 aux deux extrêmes : passe-bande.</li></ul>`,frame:pontZ},
 {title:'Associations d’impédances',dur:12,html:`<p>Les règles du régime continu restent vraies avec des nombres complexes :</p>`,frame:D([{p:['série : Z_{éq} = Z₁ + Z₂']},{p:['parallèle : ',{f:['1','Z_{éq}']},' = ',{f:['1','Z₁']},' + ',{f:['1','Z₂']}]},{p:['Z_{éq} = ',{f:['Z₁ Z₂','Z₁ + Z₂']}],n:'deux impédances en parallèle'}],{fs:21,x:40})},
 {title:'Le pont diviseur d’impédances',dur:12,html:`<p class="f">u_{s} = e × \\frac{Z₂}{Z₁ + Z₂}</p><p>C’est l’outil de base pour obtenir la transmittance d’un filtre (chapitre 7).</p>`,frame:pontZ},
 {title:'Impédances d’entrée et de sortie',dur:12,html:`<p>Vu de son entrée, un système se comporte comme une impédance <b>Z<sub>e</sub></b>. Vu de sa sortie, comme un générateur de Thévenin d’impédance <b>Z<sub>s</sub></b>.</p>`,frame:casc},
 {title:'Modèle de Thévenin d’un GBF',dur:12,html:`<p>Un GBF se modélise par une source idéale e en série avec sa <b>résistance de sortie</b> R<sub>s</sub> = 50 Ω. La tension délivrée dépend donc de la charge.</p>`,frame:STL.sl(E2,'cours',2)[0].frame},
 {title:'Adaptation en tension',dur:11,html:`<p>Pour transmettre une <b>tension</b> sans perte entre deux systèmes en cascade :</p><p class="f">Z_{e} ≫ Z_{s}</p>`,frame:casc},
 {title:'Adaptation en puissance',dur:13,html:`<p>Pour transmettre le maximum de <b>puissance</b> (antenne, haut-parleur, câble 50 Ω) :</p><p class="f">R_{charge} = R_{s}</p><p>La charge reçoit alors e<sub>eff</sub>² ÷ (4R<sub>s</sub>).</p>`,frame:p=>pR(p)}];

const EXO={vars:()=>({L:PICK([1,4.7,10]),C:PICK([10,47,100]),f:PICK([1,5,10]),R:PICK([100,220,470]),X:PICK([100,220,330])}),stages:[
 {title:'Impédance d’une bobine',kind:'num',html:v=>`<p>L = ${fr(v.L,1)} mH ; f = ${v.f} kHz.</p>`,q:'|Z<sub>L</sub>| (en Ω) ?',u:'Ω',a:v=>2*Math.PI*v.f*1e3*v.L*1e-3,tol:.01,hints:['|Z_L| = Lω = 2πfL.'],frame:F(5)},
 {title:'Impédance d’un condensateur',kind:'num',html:v=>`<p>C = ${v.C} nF ; f = ${v.f} kHz.</p>`,q:'|Z<sub>C</sub>| (en Ω) ?',u:'Ω',a:v=>1/(2*Math.PI*v.f*1e3*v.C*1e-9),tol:.01,hints:['|Z_C| = 1 / (Cω).'],frame:F(5)},
 {title:'Module',kind:'num',html:v=>`<p>Z = ${v.R} + j${v.X} (en Ω).</p>`,q:'|Z| (en Ω) ?',u:'Ω',a:v=>Math.hypot(v.R,v.X),tol:.01,hints:['|Z| = √(R² + X²).'],frame:p=>F(6)(p)},
 {title:'Argument',kind:'num',html:v=>`<p>Z = ${v.R} + j${v.X} (en Ω).</p>`,q:'φ (en rad) ?',u:'rad',a:v=>Math.atan(v.X/v.R),tol:.01,hints:['tan φ = X / R.'],frame:p=>F(6)(p)},
 {title:'Nature du filtrage',kind:'choice',html:`<p>Pont diviseur : une bobine L en haut, une résistance R en bas ; la sortie est prise aux bornes de R.</p>`,q:'Nature du filtrage ?',opts:['Passe-bas','Passe-haut','Passe-bande','Aucun filtrage'],a:0,why:[,'En HF la bobine est un interrupteur ouvert : la sortie est nulle.','La sortie n’est pas nulle en BF.','La sortie dépend de f.'],hints:['BF : bobine = fil ; HF : bobine = interrupteur ouvert.'],frame:bfhf},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Utiliser la notation complexe et les impédances de R, L, C.</li><li>Trouver la nature d’un filtre par les équivalents BF/HF.</li><li>Choisir une adaptation d’impédances en tension ou en puissance.</li></ul></div>`,frame:p=>pR(1)}]};

/* paillasse : résistance de sortie d’un GBF et adaptation en puissance */
const RL=[10,22,33,47,56,68,82,100,150,220,470,1000,1e6];
const DEF2={title:'Mesurer la résistance de sortie d’un GBF',kick:'Paillasse virtuelle : modèle de Thévenin, adaptations',
mission(){return{Rs:PICK([47,50,56]),E:PICK([2,4,5])}},
objs(){return[]},
init(){return{k:12,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un GBF délivre une sinusoïde. Un voltmètre TRMS mesure U<sub>eff</sub> aux bornes d’une résistance de charge variable.</p><ol><li>À vide (1 MΩ), relève la tension efficace E<sub>eff</sub>.</li><li><b>Méthode de la demi-tension :</b> trouve la charge pour laquelle U<sub>eff</sub> ≈ E<sub>eff</sub> ÷ 2 : elle vaut R<sub>s</sub>.</li><li>Calcule la puissance maximale que le GBF peut fournir à une charge adaptée.</li></ol>`,
draw(S,M){const R=RL[S.k],Ee=M.E/Math.SQRT2,U=Ee*R/(R+M.Rs),P=U*U/R;let s=`<rect x="40" y="60" width="200" height="220" rx="14" style="fill:none;stroke:${MUT};stroke-width:2;stroke-dasharray:7 5"/>`+T(140,50,'GBF',{s:15,b:1,c:MUT});
  s+=BK.wire([[90,140],[90,100],[150,100]])+BK.gen(90,170,'e','ac')+BK.R(180,100,'R_{s} ?')+BK.wire([[210,100],[330,100],[330,145]])+BK.R(330,175,'',true)+T(350,180,R>=1e6?'1 MΩ':R+' Ω',{s:15,b:1,a:'start'})+BK.wire([[330,205],[330,250],[90,250],[90,200]]);
  s+=BK.dmm(440,40,fr(U,3),'V AC+DC','V~');s+=`<rect x="40" y="310" width="520" height="90" rx="12" style="fill:var(--soft)"/>`+T(60,342,'charge : '+(R>=1e6?'1 MΩ (à vide)':R+' Ω'),{s:15,b:1,a:'start'})+T(60,372,'P reçue = U_{eff}² ÷ R = '+fr(P*1000,2)+' mW',{s:15,a:'start'});return s},
controls(){return[{label:'Charge',items:[{t:'◀',a:'k-'},{t:'▶',a:'k+'},{t:'À vide',a:'vide'}]},{label:'Exploitation',items:[{inp:'E',ph:'E_eff =',u:'V'},{inp:'R',ph:'R_s =',u:'Ω'},{inp:'P',ph:'P_max =',u:'mW'},{t:'Vérifier',a:'ok'}]}]},
act(a,S,M,E){if(a==='k-'){S.k=Math.max(0,S.k-1);return true}if(a==='k+'){S.k=Math.min(RL.length-1,S.k+1);return true}if(a==='vide'){S.k=RL.length-1;return true}
  if(a==='ok'){const Ee=M.E/Math.SQRT2,e=E.inp('E'),r=E.inp('R'),p=E.inp('P');S.ans.e=E.cmp(e,Ee,Math.abs(e-Ee)<=.02*Ee);if(!S.ans.e)return E.err('À vide, le voltmètre affiche E_eff (aucun courant, pas de chute dans R_s).','E');S.ans.r=E.cmp(r,M.Rs,Math.abs(r-M.Rs)<=6);if(!S.ans.r)return E.err('Cherche la charge pour laquelle U_eff ≈ E_eff / 2 : elle est égale à R_s.','R');const Pm=Ee*Ee/(4*M.Rs)*1000;S.ans.p=E.cmp(p,Pm,Math.abs(p-Pm)<=.06*Pm);if(!S.ans.p)return E.err('P_max = E_eff² / (4 R_s).','P');return E.ok('R_s ≈ '+M.Rs+' Ω ; P_max = '+fr(Pm,1)+' mW.')}},
hint(S,M){return 'Quand R = R_s, le pont diviseur partage E_eff en deux moitiés égales.'},
bilan(S,M){return{items:[[!!S.ans.e,'E_eff mesurée à vide',''],[!!S.ans.r,'R_s trouvée','méthode de la demi-tension'],[!!S.ans.p,'Puissance maximale','adaptation en puissance']],html:'<p class="small">C’est pourquoi les câbles et les entrées des appareils radio sont en 50 Ω.</p>'}},
demo:[['f',(S,M,B)=>{const Ee=M.E/Math.SQRT2;B.input('E',fr(Ee,3));B.input('R',M.Rs);B.input('P',fr(Ee*Ee/(4*M.Rs)*1000,3));B.act('ok')}]]};

window.CHAP={num:6,level:'bts',drill:'bts-c06',chip:'6',theme:'energie',themeName:'BTS Ciel',title:'Impédances électriques, adaptations d’impédances',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 STL.tab(E4,'fresnel'),
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 STL.tab(E4,'paillasse',{label:'Manipuler : identifier un condensateur 🖐'}),
 {id:'gbf',label:'Manipuler : résistance de sortie 🖐',type:'manip',def:DEF2}]};
}
