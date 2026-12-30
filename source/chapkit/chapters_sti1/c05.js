{
/* Première STI2D · Chapitre 5 · Signaux électriques périodiques */
//@include sti1kit.js
//@use A chapters_bts_src/elec04.js
//@use B chapters_bts/c03.js
const EXO={id:'exercice',label:'Exercice guidé',type:'exo',kick:'Exercice',vars:()=>({Um:PICK([10,12,15,20]),T:PICK([2,4,5,10]),R:PICK([10,47,100])}),stages:[
 {title:'Fréquence',kind:'num',html:v=>`<p>À l’oscilloscope, une tension sinusoïdale a pour période T = ${v.T} ms.</p>`,q:'Fréquence (en Hz) ?',u:'Hz',a:v=>1000/v.T,tol:.01,hints:['f = 1 / T, avec T en secondes.']},
 {title:'Valeur efficace',kind:'num',html:v=>`<p>Son amplitude (valeur maximale) vaut U<sub>max</sub> = ${v.Um} V.</p>`,q:'Valeur efficace (en V) ?',u:'V',a:v=>v.Um/Math.SQRT2,tol:.02,hints:['Pour une sinusoïde : U<sub>eff</sub> = U<sub>max</sub> / √2.'],frame:(p,c,v)=>D([{p:['U_{eff} = ',{f:['U_{max}','√2']}]}],{fs:24})(1)},
 {title:'Valeur moyenne',kind:'choice',html:`<p>La tension est sinusoïdale et centrée sur 0 V.</p>`,q:'Sa valeur moyenne vaut :',opts:['0 V','U<sub>max</sub> / √2','U<sub>max</sub>'],a:0},
 {title:'Puissance dans une résistance',kind:'num',html:v=>`<p>Cette tension alimente une résistance R = ${v.R} Ω.</p>`,q:'Puissance moyenne reçue (en W) ?',u:'W',a:v=>(v.Um/Math.SQRT2)**2/v.R,tol:.03,hints:['P = U<sub>eff</sub>² / R.']},
 {title:'Le réseau domestique',kind:'num',html:`<p>La tension du réseau a une valeur efficace de 230 V.</p>`,q:'Valeur maximale (en V) ?',u:'V',a:()=>230*Math.SQRT2,tol:.02,hints:['U<sub>max</sub> = U<sub>eff</sub> × √2.']},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer une fréquence à partir d’une période.</li><li>Relier valeur maximale et valeur efficace.</li><li>Calculer une puissance moyenne.</li></ul></div>`}]};
const NEW=[
 SF('Signal périodique','<p>Un signal est <b>périodique</b> s’il se répète identique à lui-même au bout d’une durée T, la <b>période</b>.</p>',['f = 1 / T (f en Hz, T en s)','courant du réseau : f = 50 Hz, T = 20 ms']),
 SF('Valeur moyenne et composantes','<p>La <b>valeur moyenne</b> d’un signal est sa <b>composante continue</b> ; ce qui reste est la <b>composante alternative</b>, de valeur moyenne nulle.</p>',['u(t) = U_{moy} + u_{alt}(t)','signal alternatif : U_{moy} = 0']),
 SF('Valeur efficace','<p>La <b>valeur efficace</b> d’une tension variable est la tension continue qui dissiperait la même puissance dans une résistance. On la mesure avec un multimètre en position AC (TRMS).</p>',[{p:['sinusoïde : U_{eff} = ',{f:['U_{max}','√2']}]},'réseau : U_{eff} = 230 V ; U_{max} ≈ 325 V']),
 SF('Grandeur sinusoïdale','<p>Une tension sinusoïdale s’écrit avec son amplitude, sa pulsation et sa phase à l’origine.</p>',['u(t) = U_{max} × cos(ω t + φ)','ω = 2π f (en rad/s)'])];
window.CHAP=S1D({n:5,th:'energie',t:'Signaux électriques périodiques',cours:[...NEW,...CRS(A),...CRS(B)].filter(s=>!/complexe|Impédance|circuit RC|Fresnel/i.test(s.title||'')),tabs:[EXO,...RN(A).filter(t=>!['fresnel','exercice','paillasse'].includes(t.id)),...RN(B,"b")]});
}
