{
/* BTS Ciel · Chapitre 7 · Transmittance isochrone (fonction de transfert) d’un système linéaire (plan C7 de Dje) */
//@include btskit.js
//@use G3 chapters_bts_src/sig03.js
const D=MG.D,box=MG.box;const rcF=STL.sl(G3,'cours',2)[0].frame;
const H={pb1:x=>1/Math.hypot(1,x),ph1:x=>x/Math.hypot(1,x),pb2:(x,Q)=>1/Math.hypot(1-x*x,x/Q),pbd:(x,Q)=>(x/Q)/Math.hypot(1-x*x,x/Q),ph2:(x,Q)=>x*x/Math.hypot(1-x*x,x/Q)};
function courbe(p,kind='pb1',Q=.707,o={}){const fn=x=>H[kind](x,Q);const xs=Array.from({length:301},(_,i)=>i/100);const k=Math.max(2,Math.round(301*ease(seg(p,0,.6))));
  let s=plot(90,60,420,240,[0,3],[0,o.ym||1.2],[{pts:xs.slice(0,k).map(x=>[x,fn(x)]),c:ACC}],o.xl||'f ÷ f_{C}','T = |T(jω)|',{tx:[0,1,2,3],ty:[0,.5,.707,1].filter(v=>v<=(o.ym||1.2))});const X=x=>90+x/3*420,Y=v=>300-v/(o.ym||1.2)*240;
  if(p>.65&&o.cut){const T0=o.T0||1;s+=`<line x1="90" y1="${Y(T0/Math.SQRT2)}" x2="510" y2="${Y(T0/Math.SQRT2)}" style="stroke:${C3};stroke-width:2;stroke-dasharray:6 4"/>`+T(510,Y(T0/Math.SQRT2)-8,'T₀ ÷ √2',{s:14,b:1,a:'end',c:C3});o.cut.forEach(x=>{s+=`<line x1="${X(x)}" y1="${Y(0)}" x2="${X(x)}" y2="${Y(T0/Math.SQRT2)}" style="stroke:${C3};stroke-width:2"/>`})}
  if(p>.8&&o.lab)s+=T(300,370,o.lab,{s:15,b:1,c:AI});return s}
function reso(p){const Qs=[.5,.707,2,5],cs=[MUT,C2,ACC,C3];let s=plot(90,50,420,250,[0,3],[0,5.5],Qs.map((Q,i)=>({pts:Array.from({length:Math.max(2,Math.round(301*ease(seg(p,0,.7))))},(_,j)=>[j/100,H.pb2(j/100,Q)]),c:cs[i]})),'f ÷ f₀','T',{tx:[0,1,2,3],ty:[0,1,2,3,4,5]});
  Qs.forEach((Q,i)=>{s+=T(500,70+i*22,'Q = '+fr(Q,Q<1?Q===.707?3:1:0),{s:13,b:1,a:'end',c:cs[i]})});if(p>.8)s+=T(300,360,'passe-bas d’ordre 2 : résonance en amplitude si Q > 1 ÷ √2',{s:15,b:1,c:AI});return s}
function bande(p,Q=3){const x1=(-1/Q+Math.sqrt(1/Q/Q+4))/2,x2=x1+1/Q;return courbe(p,'pbd',Q,{xl:'f ÷ f₀',cut:[x1,x2],lab:'Q = f₀ ÷ Δf avec Δf = f_{C2} − f_{C1}'})}
const SL=[
 {title:'La transmittance isochrone',dur:13,html:`<p>En régime sinusoïdal forcé, un système linéaire est caractérisé par sa <b>transmittance isochrone</b> (fonction de transfert) :</p><p class="f">T(jω) = \\frac{s}{e}</p><p>Son module T = S<sub>m</sub> ÷ E<sub>m</sub> est l’amplification ; son argument, le déphasage de s par rapport à e.</p>`,frame:D([{p:['T(jω) = ',{f:['s','e']}]},{p:['|T(jω)| = ',{f:['S_{m}','E_{m}']}],n:'amplification'},{p:['arg T(jω) = φ_{s} − φ_{e}'],n:'déphasage'}],{fs:22,x:40})},
 {title:'Méthode : T(jω) par un pont diviseur',dur:15,html:`<p><b>Méthode (FM21) :</b> 1. repérer le pont diviseur ; 2. écrire s = e × Z₂ ÷ (Z₁ + Z₂) ; 3. remplacer les impédances ; 4. multiplier haut et bas pour faire apparaître la forme canonique.</p>`,frame:D([{p:['T = ',{f:['Z_{C}','Z_{R} + Z_{C}']},' = ',{f:['1 ÷ (jCω)','R + 1 ÷ (jCω)']}]},{p:['T = ',{f:['1','1 + jRCω']}],n:'on multiplie haut et bas par jCω'},{p:[box('T(jω) = 1 / (1 + jω/ω_C)',ACC)],n:'ω_C = 1 / (RC)'}],{fs:20,x:24})},
 {...STL.sl(G3,'cours',2)[0],title:'Exemple : le RC passe-bas',html:`<p>Pour le RC avec sortie aux bornes de C : T(jω) = 1 ÷ (1 + jRCω), soit T₀ = 1 et ω<sub>C</sub> = 1 ÷ (RC).</p>`},
 {title:'Nature du filtrage à partir de T(jω)',dur:13,html:`<p>On cherche les limites de |T| quand ω → 0 et ω → ∞ :</p><ul><li>T → T₀ en BF et 0 en HF : passe-bas ;</li><li>0 en BF et T₀ en HF : passe-haut ;</li><li>0 aux deux extrêmes : passe-bande.</li></ul>`,frame:D([{p:['T = ',{f:['1','1 + jRCω']}]},{p:['ω → 0 : T → 1'],n:'BF'},{p:['ω → ∞ : T → 0'],n:'HF'},{p:[box('passe-bas',ACC)]}],{fs:22,x:40})},
 {title:'Ordre d’un système',dur:11,html:`<p>L’<b>ordre</b> est la plus grande puissance de jω au dénominateur de T(jω), écrite sous forme canonique. RC ou RL : ordre 1 ; RLC : ordre 2.</p>`,frame:D([{p:[{f:['1','1 + jRCω']},' : ordre 1']},{p:[{f:['1','1 − LCω² + jRCω']},' : ordre 2'],n:'(jω)² = −ω²'}],{fs:22,x:40})},
 {title:'Formes canoniques',dur:15,html:`<p>Ordre 1 (s = jω ÷ ω<sub>C</sub>) et ordre 2 (ω₀ : pulsation propre, Q : facteur de qualité) :</p>`,frame:D([{p:['passe-bas 1 : ',{f:['T₀','1 + jω/ω_{C}']}]},{p:['passe-haut 1 : ',{f:['T₀ jω/ω_{C}','1 + jω/ω_{C}']}]},{p:['passe-bas 2 : ',{f:['T₀','1 − ω²/ω₀² + jω/(Qω₀)']}]},{p:['passe-bande 2 : ',{f:['T₀ jω/(Qω₀)','1 − ω²/ω₀² + jω/(Qω₀)']}]}],{fs:17,x:20})},
 {title:'Lire une courbe T(f)',dur:14,html:`<p><b>Méthode (FM23) :</b> la forme de la courbe donne la nature du filtrage ; |T₀| se lit sur le palier ; la <b>fréquence de coupure à −3 dB</b> est celle où T = T₀ ÷ √2 ≈ 0,707 T₀.</p>`,frame:p=>courbe(p,'pb1',.707,{cut:[1],lab:'passe-bas : T₀ = 1 ; T = 0,707 à f = f_{C}'})},
 {title:'Le passe-haut',dur:10,html:`<p>Même méthode : le palier T₀ est atteint aux hautes fréquences.</p>`,frame:p=>courbe(p,'ph1',.707,{cut:[1],lab:'passe-haut : T = 0,707 T₀ à f = f_{C}'})},
 {title:'Résonance pour un ordre 2',dur:14,html:`<p>Pour un passe-bas d’ordre 2, un facteur de qualité Q > 1 ÷ √2 crée une <b>résonance en amplitude</b> : T dépasse T₀ près de f₀. À f = f₀, T = Q × T₀.</p>`,frame:reso},
 {title:'Déterminer Q graphiquement',dur:14,html:`<p><b>Méthode (FM23) :</b> pour un passe-bande, lire f₀ au maximum, puis les deux fréquences de coupure f<sub>C1</sub> et f<sub>C2</sub> à T<sub>max</sub> ÷ √2 :</p><p class="f">Q = \\frac{f₀}{Δf}   avec   Δf = f_{C2} − f_{C1}</p>`,frame:p=>bande(p)}];

const EXO={vars:()=>({R:PICK([1,2.2,4.7,10]),C:PICK([10,22,47,100]),T0:PICK([.5,1,2]),f0:PICK([1,2,5,10]),df:PICK([.5,1,2])}),stages:[
 {title:'Pulsation de coupure',kind:'num',html:v=>`<p>T(jω) = 1 ÷ (1 + jRCω) avec R = ${fr(v.R,1)} kΩ et C = ${v.C} nF.</p>`,q:'ω<sub>C</sub> (en rad/s) ?',u:'rad/s',a:v=>1/(v.R*1e3*v.C*1e-9),tol:.01,hints:['ω_C = 1 / (RC).'],frame:p=>rcF(1)},
 {title:'Fréquence de coupure',kind:'num',html:v=>`<p>Même système.</p>`,q:'f<sub>C</sub> (en Hz) ?',u:'Hz',a:v=>1/(2*Math.PI*v.R*1e3*v.C*1e-9),tol:.01,hints:['f_C = ω_C / (2π).'],frame:p=>courbe(1,'pb1',.707,{cut:[1]})},
 {title:'Valeur à la coupure',kind:'num',html:v=>`<p>Un passe-bas a T₀ = ${fr(v.T0,1)}.</p>`,q:'T à la fréquence de coupure ?',a:v=>v.T0/Math.SQRT2,tol:.01,hints:['T(f_C) = T₀ / √2.'],frame:p=>courbe(1,'pb1',.707,{cut:[1]})},
 {title:'Facteur de qualité',kind:'num',html:v=>`<p>Un passe-bande a f₀ = ${v.f0} kHz et une bande passante Δf = ${fr(v.df,1)} kHz.</p>`,q:'Q ?',a:v=>v.f0/v.df,tol:.01,hints:['Q = f₀ / Δf.'],frame:p=>bande(1)},
 {title:'Ordre et nature',kind:'choice',html:`<p>T(jω) = jRCω ÷ (1 + jRCω).</p>`,q:'Ce système est :',opts:['un passe-haut d’ordre 1','un passe-bas d’ordre 1','un passe-bande d’ordre 2','un passe-haut d’ordre 2'],a:0,why:[,'En BF, T → 0.','Le dénominateur est de degré 1.','Le dénominateur est de degré 1.'],hints:['Limites en ω → 0 et ω → ∞ ; degré du dénominateur.'],frame:p=>courbe(1,'ph1')},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Établir T(jω) par un pont diviseur et l’écrire sous forme canonique.</li><li>Trouver la nature et l’ordre d’un filtre.</li><li>Lire T₀, f<sub>C</sub>, f₀ et Q sur une courbe T(f).</li></ul></div>`,frame:reso}]};

/* paillasse : RLC passe-bande, relevé de T(f) */
const FQ=[.2,.4,.6,.7,.8,.85,.9,.95,1,1.05,1.1,1.15,1.2,1.3,1.5,2,3,5];
const DEF2={title:'Caractériser un filtre passe-bande RLC',kick:'Paillasse virtuelle : GBF, oscilloscope, courbe T(f)',
mission(){for(;;){const C=PICK([10,22,47,100])*1e-9,L=PICK([10,22,47])*1e-3,R=PICK([100,220,330,470,680]),Q=Math.sqrt(L/C)/R;if(Q>=1&&Q<=5)return{C,L,R,f0:1/(2*Math.PI*Math.sqrt(L*C)),Q}}},
objs(){return[]},
init(){return{k:8,pts:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> un circuit RLC série (sortie aux bornes de R = ${M.R} Ω, C = ${Math.round(M.C*1e9)} nF, L inconnue) est attaqué par un GBF d’amplitude E<sub>m</sub> = 2,00 V.</p><ol><li>Fais varier f, relève S<sub>m</sub> et place au moins 6 points T = S<sub>m</sub> ÷ E<sub>m</sub>.</li><li>Détermine f₀ (maximum) et le facteur de qualité Q.</li><li>Déduis L de f₀ = 1 ÷ (2π√(LC)).</li></ol>`,
draw(S,M){const x=FQ[S.k],f=x*M.f0,Tv=H.pbd(x,M.Q);let s=BK.osc(30,30,230,150,[{f:t=>2*Math.cos(2*Math.PI*t),vd:1,c:'#ffd54a'},{f:t=>2*Tv*Math.cos(2*Math.PI*t+Math.atan2(1-x*x,x/M.Q)),vd:1,c:'#5ad1ff'}],.2,1,{lab:false});
  s+=T(300,60,'GBF : '+eng(f,'Hz',3),{s:16,b:1,a:'start'})+T(300,92,'E_{m} = 2,00 V',{s:15,a:'start'})+T(300,122,'S_{m} = '+fr(2*Tv,3)+' V',{s:16,b:1,a:'start',c:'#1f8fb8'});
  s+=plot(80,220,460,150,[0,5*M.f0],[0,1.15],[{pts:S.pts.map(([ff,t])=>[ff,t]),dots:1,c:C3}],'f (Hz)','T',{tx:[0,M.f0,2*M.f0,3*M.f0,5*M.f0].map(v=>Math.round(v)),ty:[0,.5,.707,1]});return s},
controls(){return[{label:'GBF',items:[{t:'◀ f',a:'f-'},{t:'f ▶',a:'f+'}]},{label:'Relevé',items:[{inp:'T',ph:'T =',w:80},{t:'Placer le point',a:'pt'}]},{label:'Exploitation',items:[{inp:'f0',ph:'f₀ =',u:'Hz'},{inp:'Q',ph:'Q =',w:80},{inp:'L',ph:'L =',u:'mH'},{t:'Vérifier',a:'chk'}]}]},
act(a,S,M,E){if(a==='f-'||a==='f+'){S.k=Math.max(0,Math.min(FQ.length-1,S.k+(a==='f+'?1:-1)));return true}
  if(a==='pt'){const x=FQ[S.k],T0=H.pbd(x,M.Q),t=E.inp('T');if(!E.cmp(t,T0,Math.abs(t-T0)<=.02))return E.err('T = S_m / E_m, avec E_m = 2,00 V.','T');if(S.pts.some(q=>Math.abs(q[0]-x*M.f0)<1e-6))return E.err('Point déjà placé.','dbl');S.pts.push([x*M.f0,T0]);S.pts.sort((p,q)=>p[0]-q[0]);return E.ok('Point placé ('+S.pts.length+').')}
  if(a==='chk'){if(S.pts.length<6)return E.err('Place au moins 6 points, de part et d’autre du maximum.','pts');const f0=E.inp('f0'),q=E.inp('Q'),l=E.inp('L');S.ans.f=E.cmp(f0,M.f0,Math.abs(f0-M.f0)<=.04*M.f0);if(!S.ans.f)return E.err('f₀ : fréquence du maximum de T (T = 1 pour un RLC passif).','f0');S.ans.q=E.cmp(q,M.Q,Math.abs(q-M.Q)<=.15*M.Q);if(!S.ans.q)return E.err('Q = f₀ / Δf, Δf entre les deux fréquences où T = 0,707.','Q');const L0=M.L*1e3;S.ans.l=E.cmp(l,L0,Math.abs(l-L0)<=.08*L0);if(!S.ans.l)return E.err('L = 1 / (4π² f₀² C).','L');return E.ok('f₀ = '+fr(M.f0,0)+' Hz ; Q = '+fr(M.Q,2)+' ; L = '+fr(L0,0)+' mH.')}},
hint(S,M){return 'Resserre les points autour du maximum pour bien lire les deux fréquences où T = 0,707.'},
bilan(S,M){return{items:[[S.pts.length>=6,'Courbe T(f) relevée',S.pts.length+' points'],[!!S.ans.f,'f₀',''],[!!S.ans.q,'Facteur de qualité',''],[!!S.ans.l,'Inductance déduite','']],html:'<p class="small">Plus Q est grand, plus le filtre est sélectif : c’est le principe de la sélection d’une station radio.</p>'}},
demo:[['f',(S,M,B)=>{while(B.S.k>0)B.act('f-');for(let i=0;i<FQ.length;i++){B.input('T',fr(H.pbd(FQ[B.S.k],M.Q),3));B.act('pt');B.act('f+')}B.input('f0',fr(M.f0,1));B.input('Q',fr(M.Q,3));B.input('L',fr(M.L*1e3,2));B.act('chk')}]]};

window.CHAP={num:7,level:'bts',drill:'bts-c07',chip:'7',theme:'ondes',themeName:'BTS Ciel',title:'Transmittance isochrone (fonction de transfert)',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 {id:'q',label:'Le facteur de qualité',type:'slides',kick:'Animation',slides:[1,3,8].map(Q=>({title:'Passe-bande, Q = '+Q,dur:7,html:'<p>Plus Q est grand, plus la bande passante est étroite.</p>',frame:p=>bande(p,Q)})).concat([{title:'Résonance d’un passe-bas d’ordre 2',dur:9,html:'<p>Courbes pour plusieurs valeurs de Q.</p>',frame:reso}])},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler : passe-bande RLC 🖐',type:'manip',def:DEF2}]};
}
