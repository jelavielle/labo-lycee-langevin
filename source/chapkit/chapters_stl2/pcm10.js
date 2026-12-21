{
/* Terminale STL · PCM · Chapitre 10 · Énergie et ondes */
//@include stl2kit.js
//@use A chapters_premiere/ch05.js
function eclair(p,P=1,d=1){let s=`<circle cx="100" cy="200" r="18" style="fill:${C1}"/>`;for(let r=1;r<=4;r++){const rr=r*90*ease(seg(p,0,.6));s+=`<path d="M${100+rr*Math.cos(-.5)} ${200+rr*Math.sin(-.5)}A${rr} ${rr} 0 0 1 ${100+rr*Math.cos(.5)} ${200+rr*Math.sin(.5)}" style="fill:none;stroke:${C1};stroke-width:2;opacity:${1-r*.18}"/>`}
 if(p>.5)s+=T(420,120,'même flux Φ réparti sur',{s:15,b:1})+T(420,145,'une surface de plus en plus grande',{s:15,b:1})+T(420,210,'E = Φ ÷ S',{s:20,b:1,c:AI})+T(420,250,'source ponctuelle : E ∝ 1 ÷ d²',{s:15});return s}
const NEW=[
 SF('Puissance et flux lumineux','<p>Un rayonnement transporte de l’énergie. La <b>puissance rayonnée</b> (en W) s’appelle aussi flux énergétique Φ. Le nombre de photons émis par seconde vaut N = Φ ÷ (h ν).</p>',['Φ = N × h ν',{p:['E_{photon} = h ν = ',{f:['hc','λ']}]}]),
 {title:'Éclairement',dur:12,html:'<p>L’<b>éclairement</b> E (en W/m²) est la puissance reçue par unité de surface :</p><p class="f">E = \\frac{Φ}{S}</p><p>Il diminue comme 1 ÷ d² quand on s’éloigne d’une source ponctuelle.</p>',frame:eclair},
 SF('Le laser','<p>Un <b>laser</b> produit une lumière par <b>émission stimulée</b> : très monochromatique, très directive, cohérente, et très concentrée. Un laser de 5 mW peut abîmer la rétine : classes de danger et lunettes adaptées.</p>',['émission stimulée : un photon en déclenche un autre identique','puissance surfacique très élevée : P ÷ S',{p:['laser 1 mW, faisceau de 1 mm² : 1 000 W/m²'],n:'le Soleil au sol : environ 1 000 W/m² sur tout le corps'}])];
window.CHAP=ST2({n:10,f:'pcm',th:'ondes',t:'Énergie et ondes',cours:[...CRS(A),...NEW],tabs:A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo')});

/* paillasses ajoutées dans les pages sources */
{const C=window.CHAP;{const t=STL.tab(A,'led');let k=-1;C.tabs.forEach((x,j)=>{if(x.type==='manip'||x.type==='bench')k=j});if(!C.tabs.some(x=>x.id==='led'))C.tabs.splice(k+1,0,t)}}
}
