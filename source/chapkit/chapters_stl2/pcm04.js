{
/* Terminale STL · PCM · Chapitre 4 · Cinétique chimique */
//@include stl2kit.js
//@use A chapters/ch05.js
function ordre(p){const k=.15;const t=Array.from({length:41},(_,i)=>i);const c=t.map(x=>Math.exp(-k*x));let s=plot(60,60,240,220,[0,40],[0,1.1],[{pts:t.map((x,i)=>[x,c[i]]),c:ACC}],'t (min)','[A] ÷ [A]₀',{tx:[0,20,40],ty:[0,.5,1]});
 if(p>.4)s+=plot(340,60,240,220,[0,40],[-6.5,0.5],[{pts:t.map((x,i)=>[x,Math.log(c[i])]),c:C2}],'t (min)','ln([A] ÷ [A]₀)',{tx:[0,20,40],ty:[-6,-4,-2,0]});if(p>.7)s+=T(300,350,'ordre 1 : ln[A] est une fonction affine du temps, de pente −k',{s:15,b:1,c:AI});return s}
const NEW=[
 SF('Loi de vitesse','<p>Pour une réaction A → produits, la vitesse volumique de disparition de A s’écrit souvent :</p>',[{p:['v = −',{f:['d[A]','dt']},' = k [A]ⁿ']},{p:['n : ordre de la réaction ; k : constante de vitesse'],n:'k dépend de la température'}]),
 {title:'Réaction d’ordre 1',dur:14,html:'<p>Pour n = 1 : d[A]/dt = −k[A], d’où [A] = [A]₀ e<sup>−kt</sup>. <b>Méthode :</b> tracer ln[A] en fonction de t ; on obtient une droite de pente −k. Le temps de demi-réaction t<sub>1/2</sub> = ln 2 ÷ k ne dépend pas de [A]₀.</p>',frame:ordre},
 SF('Ordres 0 et 2','<p>On identifie l’ordre en cherchant la représentation qui donne une droite :</p>',['ordre 0 : [A] = [A]₀ − k t','ordre 1 : ln[A] = ln[A]₀ − k t',{p:['ordre 2 : ',{f:['1','[A]']},' = ',{f:['1','[A]₀']},' + k t']}])];
window.CHAP=ST2({n:4,f:'pcm',th:'matiere',t:'Cinétique chimique',cours:[...CRS(A),...NEW],tabs:A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo')});
}
