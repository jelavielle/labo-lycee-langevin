{
/* Première STI2D · Chapitre 9 · Énergie transportée par la lumière */
//@include sti1kit.js
//@use A chapters_stl2/pcm10.js
//@use B chapters/ch16.js
const EXO={id:'exercice',label:'Exercice guidé',type:'exo',kick:'Exercice',vars:()=>({E:PICK([600,800,900,1000]),S:PICK([1.6,1.7,2.0]),P:PICK([250,300,340]),h:PICK([4,5,6])}),stages:[
 {title:'Puissance lumineuse reçue',kind:'num',html:v=>`<p>Un panneau photovoltaïque de surface S = ${fr(v.S,1)} m² reçoit un éclairement E = ${v.E} W/m².</p>`,q:'Puissance lumineuse reçue par le panneau ?',u:'W',a:v=>v.E*v.S,tol:.01,hints:['P = E × S.'],frame:(p,c,v)=>D([{p:['P = E × S']}],{fs:24})(1)},
 {title:'Rendement du panneau',kind:'num',html:v=>`<p>Dans ces conditions, le panneau fournit une puissance électrique de ${v.P} W.</p>`,q:'Rendement du panneau (en %) ?',u:'%',a:v=>100*v.P/(v.E*v.S),tol:.02,hints:['η = P<sub>électrique</sub> / P<sub>lumineuse</sub>.','Multiplie par 100 pour l’avoir en %.'],frame:(p,c,v)=>D([{p:['η = ',{f:['P_{électrique}','E × S']}]}],{fs:24})(1)},
 {title:'Énergie produite',kind:'num',html:v=>`<p>On suppose que le panneau fournit ${v.P} W pendant ${v.h} h.</p>`,q:'Énergie électrique produite (en kWh) ?',u:'kWh',a:v=>v.P*v.h/1000,tol:.01,hints:['E = P × Δt avec P en kW et Δt en h.'],frame:(p,c,v)=>D([{p:['E = P × Δt']},{p:['1 kWh = 1 000 W × 1 h']}],{fs:22})(1)},
 {title:'Énergie dissipée',kind:'choice',html:`<p>Le panneau ne convertit qu’une partie de l’énergie lumineuse reçue.</p>`,q:'Que devient le reste ?',opts:['Il est surtout dissipé en énergie thermique : le panneau chauffe','Il est stocké dans le panneau','Il disparaît'],a:0,frame:(p,c,v)=>D([{p:['E_{reçue} = E_{électrique} + E_{dissipée}']}],{fs:22})(1)},
 {title:'Sécurité laser',kind:'choice',html:`<p>En TP, on utilise un laser de classe 2.</p>`,q:'Quelle précaution est indispensable ?',opts:['Ne jamais diriger le faisceau ni ses réflexions vers les yeux','Le regarder seulement à travers une loupe','Aucune, la lumière laser est sans danger'],a:0},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer la puissance reçue avec P = E × S.</li><li>Calculer le rendement d’un panneau photovoltaïque.</li><li>Calculer une énergie en kWh.</li></ul></div>`}]};
const NEW=[
 SF('Éclairement énergétique','<p>L’<b>éclairement énergétique</b> E est la puissance lumineuse reçue par unité de surface. On le mesure avec un pyranomètre ou un solarimètre.</p>',['P = E × S','E en W/m² ; soleil au zénith par ciel clair : E ≈ 1 000 W/m²']),
 SF('La lumière laser','<p>La lumière d’un laser est <b>monochromatique</b>, <b>directive</b> et concentre une grande puissance sur une très petite surface. Ne jamais regarder le faisceau ni ses réflexions ; porter des lunettes adaptées pour les lasers puissants.</p>',['classes de lasers : de 1 (sans danger) à 4 (très dangereux)']),
 SF('Panneau photovoltaïque','<p>Un panneau photovoltaïque convertit une partie de l’énergie lumineuse reçue en énergie électrique ; le reste est dissipé en énergie thermique.</p>',[{p:['η = ',{f:['P_{électrique}','E × S']},' = ',{f:['U × I','E × S']}]},'rendement usuel : 15 à 22 %'])];
window.CHAP=S1D({n:9,th:'energie',t:'Énergie transportée par la lumière',cours:[...NEW,...CRS(A).filter(s=>!/photon|quantifi|Spectres de raies/i.test(s.title||''))],tabs:[EXO,...B.tabs.filter(t=>t.id==='pv')]});
}
