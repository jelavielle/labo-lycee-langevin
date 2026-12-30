{
/* Terminale STL · SPCL · Chapitre 6 · Des ondes pour mesurer */
//@include stl2kit.js
//@use A chapters/ch11.js
//@use S chapters_seconde/ch09.js
function malus(p){const pts=Array.from({length:91},(_,i)=>[i*2,Math.cos(i*2*Math.PI/180)**2]);return plot(90,60,420,240,[0,180],[0,1.1],[{pts:pts.slice(0,Math.max(2,Math.round(91*ease(seg(p,0,.6))))),c:ACC}],'θ (°)','I ÷ I₀',{tx:[0,45,90,135,180],ty:[0,.5,1]})+(p>.7?T(300,360,'loi de Malus : I = I₀ cos² θ ; extinction pour θ = 90°',{s:15,b:1,c:AI}):'')}
const NEW=[
 SF('Réfraction : mesurer un indice','<p>À la traversée d’un dioptre, la lumière est déviée selon la loi de Snell-Descartes. On en déduit l’indice d’un milieu, qui sert à identifier une substance ou à mesurer une concentration (réfractomètre, taux de sucre).</p>',['n₁ sin i₁ = n₂ sin i₂','réflexion totale si n₁ > n₂ et sin i₁ > n₂ ÷ n₁']),
 {title:'La polarisation',dur:13,html:'<p>Une lumière <b>polarisée rectilignement</b> vibre dans une direction fixe. Après un analyseur faisant l’angle θ avec cette direction, l’intensité suit la loi de Malus :</p><p class="f">I = I₀ cos² θ</p><p>Applications : écrans LCD, lunettes de soleil, polarimètre, contraintes dans les matériaux.</p>',frame:malus}];
window.CHAP=ST2({n:6,f:'spcl',th:'ondes',t:'Des ondes pour mesurer',cours:[...NEW,...CRS(A)],tabs:[TB(S,'paillasse',{id:'indice',label:'Mesurer un indice 🖐'}),...A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo')]});

/* paillasses ajoutées dans les pages sources */
{const C=window.CHAP;{const t=STL.tab(S,'etoiles');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='etoiles'))C.tabs.splice(k+1,0,t)}}
}
