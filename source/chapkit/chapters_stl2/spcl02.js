{
/* Terminale STL · SPCL · Chapitre 2 · Solubilité et précipitation */
//@include stl2kit.js
function bech(p,pp=0){let s=`<path d="M200 90V330Q200 350 220 350H380Q400 350 400 330V90" style="fill:none;stroke:${INK};stroke-width:3"/><rect x="203" y="160" width="194" height="187" rx="6" style="fill:#cfe8ff;opacity:.6"/>`;
 for(let i=0;i<18;i++){const x=215+((i*53)%170),y=175+((i*31)%150);s+=T(x,y,i%2?'Ag⁺':'Cl⁻',{s:12,b:1,c:i%2?C2:C3})}if(pp&&p>.3)for(let i=0;i<14;i++)s+=`<circle cx="${225+((i*37)%150)}" cy="${330-((i*13)%14)}" r="6" style="fill:#eee;stroke:#999"/>`;
 s+=T(300,390,pp?'Q > K_{s} : un précipité de AgCl se forme':'Q < K_{s} : pas de précipité, solution limpide',{s:15,b:1,c:pp?C3:AI});return s}
const SL=[
 SF('Dissolution et solubilité','<p>La <b>solubilité</b> s d’une espèce est la quantité maximale (ou la masse) qu’on peut dissoudre par litre de solution. Au-delà, la solution est <b>saturée</b> : le solide reste en équilibre avec ses ions.</p>',['AgCl(s) ⇄ Ag⁺(aq) + Cl⁻(aq)','s en mol/L ou en g/L']),
 SF('Produit de solubilité','<p>À l’équilibre de dissolution, la constante d’équilibre est le <b>produit de solubilité</b> K<sub>s</sub> (on note pK<sub>s</sub> = −log K<sub>s</sub>).</p>',['K_{s} = [Ag⁺]_{éq} × [Cl⁻]_{éq}','AgCl : K_{s} = 1,8×10⁻¹⁰ (pK_{s} = 9,7)']),
 SF('Relier s et Ks','<p>Dans l’eau pure, pour un solide de type AB : [A⁺] = [B⁻] = s.</p>',['AB : K_{s} = s² ⇒ s = √K_{s}','AB₂ : K_{s} = s × (2s)² = 4s³','AgCl : s = 1,3×10⁻⁵ mol/L']),
 {title:'Précipitation : comparer Q et Ks',dur:13,html:'<p>On mélange deux solutions : on calcule le <b>quotient de réaction</b> initial Q = [A⁺] × [B⁻] (concentrations après mélange).</p><ul><li>Q < K<sub>s</sub> : pas de précipité ;</li><li>Q ≥ K<sub>s</sub> : un précipité se forme jusqu’à Q = K<sub>s</sub>.</li></ul>',frame:p=>bech(p,p>.5?1:0)},
 SF('Effet d’ion commun et pH','<p>La solubilité diminue si la solution contient déjà un des ions (effet d’<b>ion commun</b>). Elle dépend aussi du pH quand un ion a des propriétés acido-basiques (hydroxydes métalliques, carbonates).</p>',['AgCl dans NaCl à 0,10 mol/L : s = K_{s} ÷ 0,10 = 1,8×10⁻⁹ mol/L','Cu(OH)₂ : moins soluble en milieu basique']),
 SF('Application : titrage par précipitation','<p><b>Méthode de Mohr :</b> on titre les ions chlorure par les ions argent ; les ions chromate (indicateur) forment un précipité rouge Ag₂CrO₄ dès que tous les Cl⁻ ont précipité.</p>',['Ag⁺ + Cl⁻ → AgCl(s)','à l’équivalence : n(Ag⁺) versé = n(Cl⁻) initial'])];
const EXO={vars:()=>({c1:PICK([1e-3,1e-4,1e-5]),c2:PICK([1e-3,1e-4,1e-6]),Ks:1.8e-10,K2:PICK([[1.8e-10,'AgCl'],[5e-13,'AgBr'],[8.3e-17,'AgI']])}),stages:[
 {title:'Solubilité',kind:'num',html:v=>`<p>${v.K2[1]} : K<sub>s</sub> = ${sci(v.K2[0],2)}.</p>`,q:'s dans l’eau pure (mol/L) ?',u:'mol/L',a:v=>Math.sqrt(v.K2[0]),tol:.02,hints:['K_s = s².'],frame:SL[2].frame},
 {title:'Quotient de réaction',kind:'num',html:v=>`<p>Après mélange : [Ag⁺] = ${sci(v.c1,1)} mol/L ; [Cl⁻] = ${sci(v.c2,1)} mol/L.</p>`,q:'Q ?',a:v=>v.c1*v.c2,tol:.02,hints:['Q = [Ag⁺] × [Cl⁻].'],frame:p=>bech(1,0)},
 {title:'Précipité ?',kind:'choice',html:v=>`<p>Q = ${sci(v.c1*v.c2,1)} ; K<sub>s</sub>(AgCl) = 1,8×10⁻¹⁰.</p>`,q:'Observe-t-on un précipité ?',opts:v=>v.c1*v.c2>=1.8e-10?['Oui, car Q ≥ K_s.','Non, car Q < K_s.']:['Non, car Q < K_s.','Oui, car Q ≥ K_s.'],a:0,why:[,'Compare Q et K_s.'],hints:['Q ≥ K_s ⇒ précipitation.'],frame:p=>bech(1,1)},
 {title:'Bilan',kind:'end',html:'<p>C’est terminé.</p>',end:'<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Relier solubilité et produit de solubilité.</li><li>Prévoir une précipitation en comparant Q et K<sub>s</sub>.</li><li>Expliquer l’effet d’ion commun et le titrage de Mohr.</li></ul></div>',frame:p=>bech(1,1)}]};
/* paillasse : obtenir ou éviter un précipité */
const VS=[1,2,5,10,20,50];
const DEF={title:'Précipiter ou pas ?',kick:'Paillasse virtuelle : quotient de réaction',
mission(){return{ca:PICK([1e-4,1e-3]),cb:PICK([1e-6,1e-5,1e-4]),want:PICK([0,1])}},
objs(){return[]},init(){return{a:3,b:3,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> on mélange V₁ de nitrate d’argent à ${sci(M.ca,1)} mol/L et V₂ d’eau du robinet contenant des ions chlorure à ${sci(M.cb,1)} mol/L. On veut <b>${M.want?'obtenir':'éviter'}</b> un précipité de AgCl (K<sub>s</sub> = 1,8×10⁻¹⁰).</p><ol><li>Choisis les volumes.</li><li>Calcule Q après mélange et valide.</li></ol>`,
draw(S,M){const V1=VS[S.a],V2=VS[S.b],Q=(M.ca*V1/(V1+V2))*(M.cb*V2/(V1+V2));let s=bech(1,Q>=1.8e-10?1:0);return s+`<rect x="20" y="20" width="200" height="60" rx="10" style="fill:var(--soft)"/>`+T(120,46,'V₁ = '+V1+' mL ; V₂ = '+V2+' mL',{s:14,b:1})},
controls(){return[{label:'V₁ (nitrate d’argent)',items:VS.map((v,i)=>({t:v+' mL',a:'a'+i}))},{label:'V₂ (eau chlorée)',items:VS.map((v,i)=>({t:v+' mL',a:'b'+i}))},{label:'Calcul',items:[{inp:'q',ph:'Q =',w:120},{t:'Valider',a:'ok'}]}]},
act(a,S,M,E){if(a[0]==='a'){S.a=+a.slice(1);return true}if(a[0]==='b'){S.b=+a.slice(1);return true}const V1=VS[S.a],V2=VS[S.b],Q=(M.ca*V1/(V1+V2))*(M.cb*V2/(V1+V2));
 if(a==='ok'){const x=E.inp('q');if(!E.cmp(x,Q,Math.abs(x-Q)<=.03*Q))return E.err('Q = (c₁V₁/(V₁+V₂)) × (c₂V₂/(V₁+V₂)) : n’oublie pas la dilution.','q');const pp=Q>=1.8e-10;if(pp!==!!M.want)return E.err('Q '+(pp?'≥':'<')+' K_s : '+(pp?'il y a un précipité.':'pas de précipité.')+' Change les volumes.','vol');S.ans.ok=true;return E.ok('Q = '+sci(Q,2)+(pp?' ≥ K_s : précipité obtenu.':' < K_s : pas de précipité.'))}},
hint(S,M){return 'Le produit des concentrations après mélange est maximal quand V₁ = V₂.'},
bilan(S,M){return{items:[[!!S.ans.ok,'Objectif atteint','Q comparé à K_s']],html:'<p class="small">C’est le test des ions chlorure au nitrate d’argent : un précipité blanc qui noircit à la lumière.</p>'}},
demo:[['f',(S,M,B)=>{for(let i=0;i<VS.length;i++)for(let j=0;j<VS.length;j++){const Q=(M.ca*VS[i]/(VS[i]+VS[j]))*(M.cb*VS[j]/(VS[i]+VS[j]));if((Q>=1.8e-10)===!!M.want){B.act('a'+i);B.act('b'+j);B.input('q',Q.toExponential(4).replace('.',','));B.act('ok');return}}}]]};
window.CHAP=ST2({n:2,f:'spcl',th:'matiere',t:'Solubilité et précipitation',cours:SL,tabs:[{id:'exercice',label:'Exercice guidé',type:'exo',...EXO},{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]});
}
