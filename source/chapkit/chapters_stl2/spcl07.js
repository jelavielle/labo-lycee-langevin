{
/* Terminale STL · SPCL · Chapitre 7 · Des ondes pour observer */
//@include stl2kit.js
//@use A chapters/ch15.js
//@use B chapters_stl1/spcl08.js
function echo(p){let s=`<rect x="60" y="150" width="60" height="80" rx="10" style="fill:${INK}"/>`+T(90,250,'sonde',{s:12,b:1})+`<path d="M120 190 Q300 120 500 190 Q300 260 120 190" style="fill:var(--soft);stroke:${MUT}"/>`+`<line x1="380" y1="130" x2="380" y2="250" style="stroke:${C3};stroke-width:3"/>`+T(380,120,'interface',{s:12,b:1,c:C3});
 const t=p*2,x=t<1?120+260*t:380-260*(t-1);s+=`<circle cx="${x}" cy="190" r="8" style="fill:${t<1?ACC:C2}"/>`;if(p>.6)s+=T(300,320,'d = v × Δt ÷ 2 (aller-retour)',{s:20,b:1,c:AI})+T(300,355,'dans les tissus mous : v ≈ 1 540 m/s',{s:14,c:MUT});return s}
const NEW=[
 {title:'L’échographie',dur:13,html:'<p>Une sonde émet des ultrasons qui se réfléchissent partiellement à chaque interface entre deux tissus. La durée Δt de l’aller-retour donne la profondeur :</p><p class="f">d = \\frac{v × Δt}{2}</p><p>La fraction réfléchie dépend de la différence d’<b>impédance acoustique</b> Z = ρ v des deux milieux (d’où le gel).</p>',frame:echo},
 SF('La loupe','<p>Une lentille convergente utilisée avec l’objet entre le foyer et la lentille donne une image virtuelle agrandie. Son <b>grossissement commercial</b> :</p>',[{p:['G_{c} = ',{f:['d_{m}','f′']}],n:'d_{m} = 25 cm, distance minimale de vision nette'},'f′ = 5,0 cm ⇒ G_{c} = 5']),
 SF('Le microscope','<p>Un <b>objectif</b> de très courte focale donne une image réelle agrandie, observée à travers un <b>oculaire</b> qui joue le rôle de loupe.</p>',['G = |γ_{objectif}| × G_{c,oculaire}','objectif × 40, oculaire × 10 : G = 400']),
 SF('Lunette et télescope','<p>Pour un objet à l’infini, la lunette afocale donne un grossissement G = f′₁ ÷ f′₂. Le <b>télescope</b> remplace l’objectif par un miroir concave : plus grand diamètre, plus de lumière collectée, pas d’aberrations chromatiques.</p>',[{p:['G = ',{f:['f′₁','f′₂']}]}])];
window.CHAP=ST2({n:7,f:'spcl',th:'ondes',t:'Des ondes pour observer',cours:[...NEW,...CRS(A)],tabs:[...A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo'),TB(B,'paillasse',{id:'bessel',label:'Méthode de Bessel 🖐'})]});
}
