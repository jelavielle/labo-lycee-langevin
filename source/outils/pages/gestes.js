{
const {diss,bur}=GESTES,{dil,phs}=ANIM;
const D={V0:'25,0 mL',V1:'100,0 mL',F:'4',C0:'0,100 mol/L',C1:'0,0250 mol/L'};
const SL_DISS=[
 {title:'Calculer la masse à peser',dur:6,html:`<p>On veut préparer <b>V = 100,0 mL</b> de solution de sulfate de cuivre à <b>C = 0,100 mol/L</b>.</p><p class="f">n = C × V = 0,100 × 0,1000 = 1,00×10⁻² mol</p><p class="f">m = n × M = 1,00×10⁻² × 249,7 ≈ 2,50 g</p><p class="small">M(CuSO₄, 5 H₂O) = 249,7 g/mol</p>`,frame:p=>diss(p)},
 {title:'Tarer la balance',dur:5,html:`<p>On pose une <b>coupelle</b> (ou un verre de montre) propre et sèche sur la balance, puis on appuie sur <b>TARE</b> : l’affichage revient à 0,00 g.</p><p class="small">Ainsi, la balance n’indiquera que la masse du solide.</p>`,frame:p=>diss(1+p)},
 {title:'Peser le solide',dur:6,html:`<p>À l’aide d’une <b>spatule</b> propre et sèche, on dépose le solide petit à petit jusqu’à lire <b>2,50 g</b>.</p><p class="small">On referme le flacon du produit aussitôt.</p>`,frame:p=>diss(2+p)},
 {title:'Introduire dans la fiole jaugée',dur:6,html:`<p>On place un <b>entonnoir</b> sur la fiole jaugée de 100,0 mL et on y verse le solide.</p>`,frame:p=>diss(3+p)},
 {title:'Rincer coupelle et entonnoir',dur:5,html:`<p>On rince la coupelle et l’entonnoir à l’<b>eau distillée</b>, au-dessus de la fiole, pour entraîner <b>tout</b> le solide.</p><p class="small">Sinon, une partie du soluté serait perdue : la concentration serait trop faible.</p>`,frame:p=>diss(4+p)},
 {title:'Remplir aux deux tiers',dur:5,html:`<p>On ajoute de l’eau distillée jusqu’aux <b>deux tiers</b> environ de la fiole, puis on retire l’entonnoir.</p><p class="small">Il faut assez d’eau pour dissoudre, mais de la place pour agiter.</p>`,frame:p=>diss(5+p)},
 {title:'Dissoudre, puis compléter au trait',dur:8,html:`<p>On bouche et on <b>agite jusqu’à dissolution complète</b> : plus aucun cristal visible.</p><p>On complète ensuite à l’eau distillée, <b>goutte à goutte</b> à la fin, jusqu’à ce que le bas du ménisque soit sur le trait de jauge.</p>`,frame:p=>diss(6+p)},
 {title:'Homogénéiser',dur:5,html:`<p>On bouche et on <b>retourne plusieurs fois</b> la fiole.</p><p>La solution est prête : C = 0,100 mol/L.</p><p class="small">Matériel : balance, coupelle, spatule, entonnoir, fiole jaugée 100,0 mL et son bouchon, pissette d’eau distillée.</p>`,frame:p=>diss(7+p)}];
const SL_DIL=[
 {title:'Calculer le volume à prélever',dur:6,html:`<p>On veut diluer <b>4 fois</b> une solution mère à 0,100 mol/L pour obtenir <b>100,0 mL</b> de solution fille.</p><p class="f">F = C₀ / C₁ = V₁ / V₀ = 4</p><p class="f">V₀ = V₁ / F = 100,0 / 4 = 25,0 mL</p><p>On choisit donc une <b>pipette jaugée de 25,0 mL</b> et une <b>fiole jaugée de 100,0 mL</b>.</p>`,frame:p=>dil(p,D)},
 {title:'Verser la solution mère dans un bécher',dur:5,html:`<p>On ne pipette <b>jamais</b> directement dans le flacon : on risquerait de le polluer.</p>`,frame:p=>dil(1+p,D)},
 {title:'Prélever à la pipette jaugée',dur:6,html:`<p>Pipette jaugée de <b>25,0 mL</b>, rincée avec la solution mère, munie d’une <b>propipette</b>. On aspire un peu au-dessus du trait.</p>`,frame:p=>dil(2+p,D)},
 {title:'Ajuster au trait de jauge',dur:6,html:`<p>On laisse s’écouler jusqu’à ce que le <b>bas du ménisque</b> soit sur le trait, l’œil à sa hauteur.</p>`,frame:p=>dil(3+p,D)},
 {title:'Verser dans la fiole jaugée',dur:6,html:`<p>On vide la pipette dans la fiole jaugée de 100,0 mL, pointe contre la paroi, <b>sans souffler</b> la dernière goutte.</p>`,frame:p=>dil(4+p,D)},
 {title:'Ajouter de l’eau aux trois quarts',dur:5,html:`<p>On ajoute de l’eau distillée jusqu’aux trois quarts environ.</p>`,frame:p=>dil(5+p,D)},
 {title:'Agiter, puis compléter au trait',dur:7,html:`<p>On bouche, on agite, puis on complète goutte à goutte jusqu’au trait de jauge.</p>`,frame:p=>dil(6+p,D)},
 {title:'Homogénéiser',dur:5,html:`<p>On bouche et on retourne plusieurs fois la fiole : C₁ = 0,0250 mol/L.</p>`,frame:p=>dil(7+p,D)}];
const SL_BUR=[
 {title:'Rincer à l’eau distillée',dur:5,html:`<p>La burette est fixée <b>verticalement</b> sur une potence. On la rince d’abord à l’eau distillée, robinet ouvert au-dessus d’un bécher « déchets ».</p>`,frame:p=>bur(p)},
 {title:'Rincer avec la solution titrante',dur:6,html:`<p>On rince ensuite <b>deux fois avec la solution titrante</b> : l’eau restante diluerait la solution et fausserait le titrage.</p>`,frame:p=>bur(1+p)},
 {title:'Remplir au-dessus du zéro',dur:5,html:`<p>Robinet fermé, on remplit avec un petit entonnoir <b>au-dessus de la graduation zéro</b>, puis on retire l’entonnoir.</p>`,frame:p=>bur(2+p)},
 {title:'Chasser la bulle d’air',dur:5,html:`<p>On ouvre franchement le robinet un court instant pour <b>chasser la bulle d’air</b> sous le robinet : elle fausserait les volumes versés.</p>`,frame:p=>bur(3+p)},
 {title:'Ajuster le zéro',dur:6,html:`<p>On laisse couler goutte à goutte jusqu’à ce que le <b>bas du ménisque</b> soit sur le zéro, <b>l’œil à hauteur</b> de la graduation.</p>`,frame:p=>bur(4+p)},
 {title:'La burette est prête',dur:3,html:`<p>On place le bécher à titrer sous la burette, sur l’agitateur magnétique. On lit les volumes au 0,05 mL près.</p>`,frame:p=>bur(5+p)}];
const SL_PH=[
 {title:'Étalonner : tampon pH 7',dur:6,html:`<p>Avant chaque séance, on <b>étalonne</b> le pH-mètre avec des solutions tampons. On rince l’électrode, on la plonge dans le tampon 7,00 et on valide.</p>`,frame:p=>phs(p)},
 {title:'Étalonner : tampon pH 4',dur:6,html:`<p>On rince, puis on plonge dans le tampon 4,00 (ou 10,00 pour des solutions basiques).</p>`,frame:p=>phs(1+p)},
 {title:'Rincer et essuyer',dur:4,html:`<p>Entre deux mesures : <b>rincer</b> à l’eau distillée et <b>essuyer</b> délicatement, sans frotter.</p>`,frame:p=>phs(2+p)},
 {title:'Mesurer',dur:6,html:`<p>On plonge l’électrode, on agite doucement et on attend que la valeur se <b>stabilise</b>.</p>`,frame:p=>phs(3+p)}];
window.CHAP={num:'G',chip:'⚗',theme:'ece',sub:'Boîte à outils · Vidéos',title:'Les gestes du laboratoire',tabs:[
 {id:'dissolution',label:'Dissolution',type:'slides',kick:'Vidéo',slides:SL_DISS},
 {id:'dilution',label:'Dilution',type:'slides',kick:'Vidéo',slides:SL_DIL},
 {id:'burette',label:'Burette',type:'slides',kick:'Vidéo',slides:SL_BUR},
 {id:'ph',label:'pH-mètre',type:'slides',kick:'Vidéo',slides:SL_PH},
 {id:'atelier',label:'À toi de jouer',type:'labs',kick:'Atelier',title:'Choisis exactement ta verrerie',html:'Des missions tirées au hasard : dilution ou dissolution, à toi de choisir la bonne pipette, la bonne fiole et de remettre les gestes dans l’ordre.',items:[{t:'Atelier verrerie',d:'Missions aléatoires, score et série.',href:'atelier.html'}]}]};
}
