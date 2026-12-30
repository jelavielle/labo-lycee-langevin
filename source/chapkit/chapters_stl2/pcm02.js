{
/* Terminale STL · PCM · Chapitre 2 · Acides et bases en solution aqueuse */
//@include stl2kit.js
//@use A chapters_stl1/pcm05.js
//@use B chapters/ch01.js
function alpha(p){const pts=[];for(let i=0;i<=60;i++){const lc=-5+i/60*5,c=10**lc,Ka=1.8e-5,h=(-Ka+Math.sqrt(Ka*Ka+4*Ka*c))/2;pts.push([lc,h/c])}return plot(90,60,420,240,[-5,0],[0,1],[{pts:pts.slice(0,Math.max(2,Math.round(61*ease(seg(p,0,.6))))),c:ACC}],'log c','α',{tx:[-5,-4,-3,-2,-1,0],ty:[0,.5,1]})+(p>.7?T(300,360,'acide éthanoïque : plus la solution est diluée, plus l’acide est dissocié',{s:15,b:1,c:AI}):'')}
const NEW=[
 {title:'Le coefficient de dissociation',dur:13,html:'<p>Pour un acide faible HA de concentration apportée c, le <b>coefficient de dissociation</b> est la fraction d’acide qui a réagi avec l’eau :</p><p class="f">α = \\frac{[A⁻]_{éq}}{c}</p><p>α = 1 pour un acide fort. Pour un acide faible, α augmente quand on dilue (loi de dilution d’Ostwald).</p>',frame:alpha},
 SF('Ka et coefficient de dissociation','<p>Avec [A⁻] = [H₃O⁺] = α c et [HA] = (1 − α) c :</p>',[{p:['K_{a} = ',{f:['α² c','1 − α']}]},{p:['α ≪ 1 : α ≈ √(K_{a} ÷ c)'],n:'acide peu dissocié'},'c = 0,10 mol/L ; K_{a} = 1,8×10⁻⁵ ⇒ α ≈ 1,3 %']),
 SF('Le dioxyde de carbone dans l’eau','<p>Le CO₂ dissous forme le couple CO₂,H₂O / HCO₃⁻ (pK<sub>a1</sub> = 6,4), lui-même relié au couple HCO₃⁻ / CO₃²⁻ (pK<sub>a2</sub> = 10,3). L’augmentation du CO₂ atmosphérique fait baisser le pH des océans : c’est l’<b>acidification des océans</b>, qui menace les organismes à coquille calcaire.</p>',['pH < 6,4 : CO₂,H₂O prédomine','6,4 < pH < 10,3 : HCO₃⁻ prédomine','pH > 10,3 : CO₃²⁻ prédomine',{p:['océan : pH ≈ 8,1, en baisse'],n:'les ions carbonate se raréfient'}])];
window.CHAP=ST2({n:2,f:'pcm',th:'matiere',t:'Acides et bases en solution aqueuse',cours:[...CRS(A),...NEW],tabs:[TB(A,'exercice2'),TB(B,'paillasse',{label:'Mesurer un pH 🖐'}),TB(A,'pki')]});
}
