# Fiches méthode Terminale spé — chapitres 1 à 5 (fiches ciblées)
F = {}

F[(1, 1)] = dict(chap='Chapitre 1 · Réactions acide-base',
titre='Comment écrire l’équation d’une réaction acide-base ?',
etapes=[
('Repérer l’acide et la base', 'Un acide \\textbf{cède} un ion $\\ce{H+}$, une base le \\textbf{capte}. Les réactifs sont l’acide d’un couple et la base de l’autre.'),
('Écrire les deux couples', 'Notation $\\text{acide}/\\text{base}$, l’acide à gauche : ils ne diffèrent que d’un $\\ce{H+}$.'),
('CHOIX', 'L’eau intervient-elle ?', [
  ('elle réagit avec un acide', 'l’eau est une base', 'couple $\\ce{H3O+}/\\ce{H2O}$'),
  ('elle réagit avec une base', 'l’eau est un acide', 'couple $\\ce{H2O}/\\ce{HO-}$')]),
('Écrire les deux demi-équations', '$\\text{Acide}_1 = \\text{Base}_1 + \\ce{H+}$ \\quad et \\quad $\\text{Base}_2 + \\ce{H+} = \\text{Acide}_2$.'),
('Additionner', 'Les $\\ce{H+}$ s’éliminent : $\\text{Acide}_1 + \\text{Base}_2 \\rightarrow \\text{Base}_1 + \\text{Acide}_2$.'),
('Vérifier', 'Conservation des éléments et des charges ; aucun $\\ce{H+}$ dans l’équation finale.'),
],
exemple=('\\textbf{a.} Écrire l’équation de la réaction entre l’acide méthanoïque $\\ce{HCOOH}$ et l’ammoniac $\\ce{NH3}$.\\\\[2pt]\\textbf{b.} Écrire l’équation de la réaction de l’ammoniac avec l’eau.',
[('1', '\\textbf{a.} $\\ce{HCOOH}$ est l’acide, $\\ce{NH3}$ la base.'),
 ('2', 'Couples : $\\ce{HCOOH}/\\ce{HCOO-}$ et $\\ce{NH4+}/\\ce{NH3}$.'),
 ('3', '$\\ce{HCOOH = HCOO- + H+}$ \\quad et \\quad $\\ce{NH3 + H+ = NH4+}$'),
 ('4', '$\\ce{HCOOH + NH3 -> HCOO- + NH4+}$'),
 ('3', '\\textbf{b.} L’eau réagit avec une base : elle joue le rôle d’acide (couple $\\ce{H2O}/\\ce{HO-}$).'),
 ('4', '$\\ce{NH3 + H2O -> NH4+ + HO-}$'),
 ('5', 'Éléments et charges conservés (0 de chaque côté en a ; 0 en b).')],
'\\textbf{À retenir :} l’eau est \\textbf{amphotère} : acide dans le couple $\\ce{H2O}/\\ce{HO-}$, base dans le couple $\\ce{H3O+}/\\ce{H2O}$.'),
pieges=['Faire réagir l’acide et la base d’un même couple.',
 'Écrire le couple à l’envers (base/acide).',
 'Laisser des $\\ce{H+}$ dans l’équation finale.'])

F[(1, 2)] = dict(chap='Chapitre 1 · Réactions acide-base',
titre='Comment calculer un pH ou une concentration en ions oxonium ?',
etapes=[
('Repérer ce que l’on connaît', 'La concentration $[\\ce{H3O+}]$ (en $\\mathrm{mol.L^{-1}}$), ou le pH mesuré au pH-mètre.'),
('Pour un acide fort', 'Il réagit totalement avec l’eau : $[\\ce{H3O+}] = C$, la concentration apportée.'),
('CHOIX', 'Que cherche-t-on ?', [
  ('le pH', 'logarithme décimal', '$\\text{pH} = -\\log\\left(\\dfrac{[\\ce{H3O+}]}{c^\\circ}\\right)$'),
  ('$[\\ce{H3O+}]$', 'puissance de 10', '$[\\ce{H3O+}] = c^\\circ\\times10^{-\\text{pH}}$')]),
('Calculer', 'Avec $c^\\circ = 1~\\mathrm{mol.L^{-1}}$ ; le pH n’a pas d’unité.'),
('Arrondir correctement', 'Autant de \\textbf{décimales} au pH que de \\textbf{chiffres significatifs} à $[\\ce{H3O+}]$.'),
('Vérifier', 'pH < 7 : acide ; pH = 7 : neutre ; pH > 7 : basique (à 25 °C).'),
],
exemple=('\\textbf{a.} Un jus de citron a $[\\ce{H3O+}] = 3{,}2\\times10^{-3}~\\mathrm{mol.L^{-1}}$ : calculer son pH.\\\\[2pt]\\textbf{b.} Une eau de mer a un pH de 8,3 : calculer $[\\ce{H3O+}]$.\\\\[2pt]\\textbf{c.} Calculer le pH d’une solution d’acide chlorhydrique (acide fort) à $C = 5{,}0\\times10^{-3}~\\mathrm{mol.L^{-1}}$.',
[('3', '\\textbf{a.} $\\text{pH} = -\\log(3{,}2\\times10^{-3}) = 2{,}49$.'),
 ('5', 'Deux chiffres significatifs : deux décimales, pH = 2,49.'),
 ('3', '\\textbf{b.} $[\\ce{H3O+}] = 10^{-8{,}3} = 5\\times10^{-9}~\\mathrm{mol.L^{-1}}$ (une décimale : un chiffre significatif).'),
 ('2', '\\textbf{c.} Acide fort : $[\\ce{H3O+}] = C = 5{,}0\\times10^{-3}~\\mathrm{mol.L^{-1}}$.'),
 ('4', '$\\text{pH} = -\\log(5{,}0\\times10^{-3}) = 2{,}30$.'),
 ('6', 'Citron et acide chlorhydrique : pH < 7, acides ; eau de mer : pH > 7, basique. Cohérent.')],
'\\textbf{À retenir :} quand $[\\ce{H3O+}]$ est multipliée par 10, le pH diminue de 1.'),
pieges=['Oublier le signe moins : $\\text{pH} = -\\log[\\ce{H3O+}]$.',
 'Confondre $\\log$ et $\\ln$ sur la calculatrice.',
 'Appliquer $[\\ce{H3O+}] = C$ à un acide faible.'])

F[(1, 3)] = dict(chap='Chapitre 1 · Réactions acide-base',
titre='Comment prévoir le pH après une dilution ?',
etapes=[
('Calculer le facteur de dilution', '$F = \\dfrac{C_1}{C_2} = \\dfrac{V_2}{V_1}$ (solution mère 1, solution fille 2).'),
('Utiliser la conservation de la matière', '$C_1\\times V_1 = C_2\\times V_2$ : on isole la grandeur cherchée.'),
('Choisir la verrerie', 'Prélèvement à la \\textbf{pipette jaugée}, dilution dans une \\textbf{fiole jaugée}.'),
('Calculer la nouvelle concentration', 'Pour un acide fort : $[\\ce{H3O+}] = C_2$ ; pour une base forte : $[\\ce{HO-}] = C_2$.'),
('CHOIX', 'Quelle solution dilue-t-on ?', [
  ('une solution acide', 'le pH augmente', 'il se rapproche de 7 sans le dépasser'),
  ('une solution basique', 'le pH diminue', 'il se rapproche de 7 sans passer en dessous')]),
('Vérifier', 'Acide fort dilué 10 fois : le pH augmente de 1.'),
],
exemple=('On dispose d’acide chlorhydrique (acide fort) à $C_1 = 1{,}0\\times10^{-2}~\\mathrm{mol.L^{-1}}$. On prélève $V_1 = 10{,}0$ mL que l’on verse dans une fiole jaugée de $V_2 = 100{,}0$ mL, complétée avec de l’eau.\\\\[2pt]Calculer le pH avant et après dilution.',
[('1', '$F = \\dfrac{100{,}0}{10{,}0} = 10$.'),
 ('2', '$C_2 = \\dfrac{C_1\\times V_1}{V_2} = \\dfrac{1{,}0\\times10^{-2}\\times10{,}0}{100{,}0} = 1{,}0\\times10^{-3}~\\mathrm{mol.L^{-1}}$.'),
 ('3', 'Pipette jaugée de 10,0 mL et fiole jaugée de 100,0 mL.'),
 ('4', 'Avant : $\\text{pH}_1 = -\\log(1{,}0\\times10^{-2}) = 2{,}00$ ; après : $\\text{pH}_2 = -\\log(1{,}0\\times10^{-3}) = 3{,}00$.'),
 ('5', 'Dilution d’un facteur 10 : le pH augmente de 1. Cohérent.')],
'\\textbf{À retenir :} on ne rend jamais une solution acide basique en la diluant : à très forte dilution, son pH tend vers 7.'),
pieges=['Inverser $V_1$ et $V_2$ dans le facteur de dilution.',
 'Prélever avec une éprouvette graduée : pas assez précis.',
 'Trouver un pH supérieur à 7 en diluant beaucoup un acide.'])

F[(2, 2)] = dict(chap='Chapitre 2 · Méthodes physiques d’analyse',
titre='Comment utiliser la loi de Kohlrausch ?',
etapes=[
('Écrire l’équation de dissolution', 'Elle donne les ions présents et leurs concentrations : $\\ce{CaCl2 -> Ca^2+ + 2 Cl-}$, donc $[\\ce{Cl-}] = 2\\,C$.'),
('Écrire la loi de Kohlrausch', '$\\sigma = \\sum_i \\lambda_i\\,[X_i]$, somme sur \\textbf{tous} les ions de la solution.'),
('Convertir les unités', '$\\sigma$ en $\\mathrm{S.m^{-1}}$ ; $\\lambda_i$ en $\\mathrm{S.m^{2}.mol^{-1}}$ ; $[X_i]$ en $\\mathrm{mol.m^{-3}}$ : $1~\\mathrm{mmol.L^{-1}} = 1~\\mathrm{mol.m^{-3}}$.'),
('CHOIX', 'Que cherche-t-on ?', [
  ('la conductivité $\\sigma$', 'on additionne', '$\\sigma = \\lambda_1[X_1] + \\lambda_2[X_2]$'),
  ('la concentration $C$', 'on factorise par $C$', '$C = \\dfrac{\\sigma}{\\lambda_1 + 2\\lambda_2}$ (par exemple)')]),
('Calculer', 'Formule littérale, application numérique, unité.'),
('Vérifier', 'Revenir en $\\mathrm{mol.L^{-1}}$ si l’énoncé le demande ; la loi n’est valable que pour des solutions diluées.'),
],
exemple=('Une solution de chlorure de calcium $\\ce{CaCl2}$ a une conductivité $\\sigma = 5{,}43\\times10^{-2}~\\mathrm{S.m^{-1}}$.\\\\[2pt]Déterminer sa concentration $C$.\\\\[2pt]{\\small $\\lambda(\\ce{Ca^2+}) = 11{,}9\\times10^{-3}$ ; $\\lambda(\\ce{Cl-}) = 7{,}63\\times10^{-3}~\\mathrm{S.m^{2}.mol^{-1}}$.}',
[('1', '$\\ce{CaCl2 -> Ca^2+ + 2 Cl-}$ : $[\\ce{Ca^2+}] = C$ et $[\\ce{Cl-}] = 2\\,C$.'),
 ('2', '$\\sigma = \\lambda(\\ce{Ca^2+})\\times C + \\lambda(\\ce{Cl-})\\times 2\\,C$.'),
 ('4', '$C = \\dfrac{\\sigma}{\\lambda(\\ce{Ca^2+}) + 2\\,\\lambda(\\ce{Cl-})} = \\dfrac{5{,}43\\times10^{-2}}{11{,}9\\times10^{-3} + 2\\times7{,}63\\times10^{-3}}$'),
 ('4', '$C = 2{,}00~\\mathrm{mol.m^{-3}}$.'),
 ('5', '$C = 2{,}00\\times10^{-3}~\\mathrm{mol.L^{-1}}$ : solution diluée, la loi s’applique.')],
'\\textbf{À retenir :} avec les unités du système international, la concentration sort en $\\mathrm{mol.m^{-3}}$ : on divise par 1\\,000 pour l’avoir en $\\mathrm{mol.L^{-1}}$.'),
pieges=['Oublier un ion (le contre-ion compte aussi).',
 'Oublier le coefficient 2 de $\\ce{Cl-}$.',
 'Laisser $C$ en $\\mathrm{mol.L^{-1}}$ dans la formule.'])

F[(2, 3)] = dict(chap='Chapitre 2 · Méthodes physiques d’analyse',
titre='Comment identifier une espèce grâce à un spectre ?',
etapes=[
('CHOIX', 'Quel spectre ?', [
  ('infrarouge (en nombre d’onde, $\\mathrm{cm^{-1}}$)', 'liaisons et groupes', 'on lit les bandes caractéristiques'),
  ('UV-visible (en longueur d’onde, nm)', 'couleur', 'on lit $\\lambda_{max}$')]),
('IR : repérer les bandes', 'Bande \\textbf{large} vers $3\\,200$–$3\\,400$ : O–H d’un alcool ; \\textbf{très large} $2\\,500$–$3\\,200$ : O–H d’un acide ; \\textbf{fine et forte} vers $1\\,700$ : C=O ; vers $3\\,300$–$3\\,500$ : N–H.'),
('IR : conclure sur la famille', 'O–H seul : alcool ; C=O seul : aldéhyde ou cétone ; O–H très large et C=O : acide carboxylique.'),
('UV-visible : lire $\\lambda_{max}$', 'C’est la couleur la plus absorbée.'),
('UV-visible : en déduire la couleur', 'La solution a la couleur \\textbf{complémentaire} de la couleur absorbée (cercle chromatique).'),
('Vérifier', 'On confronte avec la formule de la molécule : le groupe trouvé doit y être.'),
],
exemple=('\\textbf{a.} Une espèce de formule $\\ce{C3H6O2}$ donne un spectre IR avec une bande fine vers $1\\,715~\\mathrm{cm^{-1}}$ et une bande très large de $2\\,500$ à $3\\,200~\\mathrm{cm^{-1}}$. Propanal, propan-1-ol ou acide propanoïque ?\\\\[2pt]\\textbf{b.} Une solution a un spectre UV-visible de maximum $\\lambda_{max} = 620$ nm (orange). Quelle est sa couleur ?',
[('2', '\\textbf{a.} Bande à $1\\,715~\\mathrm{cm^{-1}}$ : liaison C=O ; bande très large : O–H d’acide.'),
 ('3', 'C=O et O–H : acide carboxylique, c’est l’\\textbf{acide propanoïque} $\\ce{CH3-CH2-COOH}$.'),
 ('4', '\\textbf{b.} La solution absorbe surtout l’orange.'),
 ('5', 'Couleur complémentaire de l’orange : la solution est \\textbf{bleue}.'),
 ('6', '$\\ce{C3H6O2}$ contient bien 2 atomes O, comme le groupe carboxyle.')],
'\\textbf{À retenir :} en IR, on ne lit que la zone au-dessus de $1\\,500~\\mathrm{cm^{-1}}$ ; en dessous (empreinte digitale), c’est trop complexe.'),
pieges=['Dire que la solution a la couleur absorbée : c’est la complémentaire.',
 'Confondre la bande O–H d’un alcool et celle d’un acide.',
 'Lire l’axe IR à l’envers : les nombres d’onde décroissent vers la droite.'])

F[(3, 1)] = dict(chap='Chapitre 3 · Méthodes chimiques d’analyse',
titre='Comment exploiter une étiquette : titre massique et densité ?',
etapes=[
('Relever les données', 'Titre massique $t$ (en %), densité $d$, masse molaire $M$ du soluté.'),
('Calculer la masse volumique', '$\\rho = d\\times\\rho_{\\text{eau}}$ avec $\\rho_{\\text{eau}} = 1{,}00\\times10^{3}~\\mathrm{g.L^{-1}}$.'),
('Calculer la concentration en masse', '$C_m = \\dfrac{t}{100}\\times\\rho$ (en $\\mathrm{g.L^{-1}}$).'),
('Passer en concentration en quantité de matière', '$C = \\dfrac{C_m}{M}$ (en $\\mathrm{mol.L^{-1}}$).'),
('CHOIX', 'Que fait-on ensuite ?', [
  ('on dilue la solution commerciale', 'volume à prélever', '$V_1 = \\dfrac{C_2\\times V_2}{C_1}$'),
  ('on compare à l’étiquette après titrage', 'écart relatif', '$\\dfrac{|C_{exp} - C_{réf}|}{C_{réf}}$')]),
('Vérifier', 'Sécurité : gants, lunettes, sous la hotte ; on verse l’acide dans l’eau.'),
],
exemple=('Une solution commerciale d’acide chlorhydrique porte : titre massique 37 %, densité 1,18. $M(\\ce{HCl}) = 36{,}5~\\mathrm{g.mol^{-1}}$.\\\\[2pt]\\textbf{a.} Calculer sa concentration $C_1$. \\quad \\textbf{b.} Quel volume prélever pour préparer 500,0 mL à $C_2 = 0{,}10~\\mathrm{mol.L^{-1}}$ ?',
[('2', '$\\rho = 1{,}18\\times1{,}00\\times10^{3} = 1{,}18\\times10^{3}~\\mathrm{g.L^{-1}}$.'),
 ('3', '$C_m = \\dfrac{37}{100}\\times1{,}18\\times10^{3} = 4{,}4\\times10^{2}~\\mathrm{g.L^{-1}}$.'),
 ('4', '\\textbf{a.} $C_1 = \\dfrac{437}{36{,}5} = 12~\\mathrm{mol.L^{-1}}$.'),
 ('4', '\\textbf{b.} $V_1 = \\dfrac{0{,}10\\times500{,}0}{12{,}0} = 4{,}2$ mL, prélevés à la pipette graduée.'),
 ('5', 'Solution très concentrée et corrosive : on la verse dans l’eau, sous la hotte.')],
'\\textbf{À retenir :} le titre massique est une proportion en masse ; il faut la densité pour passer à un volume.'),
pieges=['Oublier de diviser le titre par 100.',
 'Confondre densité (sans unité) et masse volumique.',
 'Mélanger g et kg, ou mL et L, dans $\\rho$.'])

F[(3, 2)] = dict(chap='Chapitre 3 · Méthodes chimiques d’analyse',
titre='Comment établir la relation à l’équivalence ?',
etapes=[
('Écrire l’équation de la réaction support', 'Elle doit être \\textbf{totale}, \\textbf{rapide} et \\textbf{unique} : $a\\,A + b\\,B \\rightarrow \\dots$ ($A$ titré, $B$ titrant).'),
('Définir l’équivalence', 'Les réactifs ont été introduits dans les proportions stœchiométriques : on change de réactif limitant.'),
('Faire le tableau d’avancement à l’équivalence', '$n_A - a\\,x_E = 0$ \\quad et \\quad $n_{B,\\text{versé}} - b\\,x_E = 0$.'),
('Éliminer $x_E$', '$\\dfrac{n_A}{a} = \\dfrac{n_{B,\\text{versé}}}{b}$, soit $\\dfrac{C_A\\times V_A}{a} = \\dfrac{C_B\\times V_E}{b}$.'),
('CHOIX', 'Que cherche-t-on ?', [
  ('une concentration', 'on isole $C_A$', '$C_A = \\dfrac{a}{b}\\times\\dfrac{C_B\\times V_E}{V_A}$'),
  ('une masse', 'on passe par $n_A$', '$m = n_A\\times M$')]),
('Vérifier', 'Les coefficients sont au bon endroit : celui de $A$ sous $n_A$.'),
],
exemple=('On titre $V_A = 10{,}0$ mL d’une solution d’acide oxalique $\\ce{H2C2O4}$ par une solution d’hydroxyde de sodium à $C_B = 0{,}100~\\mathrm{mol.L^{-1}}$. Équivalence : $V_E = 12{,}6$ mL.\\\\ Réaction support : $\\ce{H2C2O4 + 2 HO- -> C2O4^2- + 2 H2O}$.\\\\[2pt]Établir la relation à l’équivalence, puis calculer $C_A$.',
[('1', '$a = 1$ (acide oxalique, titré) ; $b = 2$ ($\\ce{HO-}$, titrant).'),
 ('3', '$n_A - x_E = 0$ \\quad et \\quad $C_B\\,V_E - 2\\,x_E = 0$.'),
 ('4', '$x_E = n_A = \\dfrac{C_B\\,V_E}{2}$ \\; donc \\; $C_A\\times V_A = \\dfrac{C_B\\times V_E}{2}$.'),
 ('5', '$C_A = \\dfrac{0{,}100\\times12{,}6}{2\\times10{,}0} = 6{,}30\\times10^{-2}~\\mathrm{mol.L^{-1}}$.'),
 ('6', 'Il faut deux $\\ce{HO-}$ par acide : $C_A$ est bien la moitié de $\\dfrac{C_B\\,V_E}{V_A}$.')],
'\\textbf{À retenir :} on ne retient pas une formule toute faite : on la retrouve avec le tableau d’avancement.'),
pieges=['Mettre les coefficients du mauvais côté.',
 'Oublier les coefficients quand ils valent 2 ou plus.',
 'Laisser $V_A$ et $V_E$ dans des unités différentes.'])

F[(3, 3)] = dict(chap='Chapitre 3 · Méthodes chimiques d’analyse', pt=11,
titre='Comment exploiter la courbe d’un titrage pH-métrique ?',
etapes=[
('Repérer le saut de pH', 'La courbe $\\text{pH} = f(V_B)$ présente une brusque variation : l’équivalence est au milieu du saut.'),
('CHOIX', 'Comment trouver le point d’équivalence $E$ ?', [
  ('à la main, sur papier', 'méthode des tangentes', 'deux tangentes parallèles, puis la parallèle équidistante'),
  ('avec un logiciel', 'courbe dérivée', '$V_E$ : maximum de $\\dfrac{\\mathrm{dpH}}{\\mathrm{d}V}$')]),
('SCHEMA', r'''\begin{tikzpicture}[x=0.27cm,y=0.24cm,>=Stealth]
\draw[->] (0,0) -- (25,0) node[below left]{\footnotesize $V_B$ (mL)}; \draw[->] (0,0) -- (0,14) node[left]{\footnotesize pH};
\draw[line width=1pt,domain=0.3:24,samples=90,smooth] plot (\x,{8+3.5*tanh(max(-4,min(4,(\x-12)/1.2)))+0.12*(\x-12)});
\draw[dashed] (6.30,2.99) -- (13.30,5.83); \draw[dashed] (10.70,10.17) -- (17.70,13.01);
\draw (8.60,6.62) -- (15.40,9.38);
\fill (12,8) circle (3pt) node[above left]{\footnotesize $E$};
\draw[densely dotted] (12,8) -- (12,0) node[below]{\footnotesize $V_E$}; \draw[densely dotted] (12,8) -- (0,8) node[left]{\footnotesize $\mathrm{pH}_E$};
\end{tikzpicture}''', 'Méthode des tangentes : la droite équidistante des deux tangentes coupe la courbe en $E$.'),
('Lire $V_E$ et $\\text{pH}_E$', 'On projette $E$ sur les deux axes.'),
('Appliquer la relation à l’équivalence', '$\\dfrac{C_A\\times V_A}{a} = \\dfrac{C_B\\times V_E}{b}$.'),
('Exploiter la demi-équivalence', 'Pour un acide faible titré par une base forte : à $V = \\dfrac{V_E}{2}$, $\\text{pH} = \\text{p}K_A$.'),
],
exemple=('On titre $V_A = 20{,}0$ mL d’acide éthanoïque par la soude à $C_B = 0{,}100~\\mathrm{mol.L^{-1}}$. La méthode des tangentes donne $V_E = 14{,}2$ mL et $\\text{pH}_E = 8{,}7$ ; à $V = 7{,}1$ mL, on lit $\\text{pH} = 4{,}8$.\\\\[2pt]\\textbf{a.} Calculer $C_A$. \\quad \\textbf{b.} En déduire le p$K_A$ du couple.',
[('1', 'Saut de pH entre environ 6 et 11 : l’équivalence est bien au milieu.'),
 ('2', 'On lit $V_E = 14{,}2$ mL et $\\text{pH}_E = 8{,}7$ (supérieur à 7 : on titre un acide faible).'),
 ('3', '\\textbf{a.} Réaction 1 pour 1 : $C_A = \\dfrac{C_B\\times V_E}{V_A} = \\dfrac{0{,}100\\times14{,}2}{20{,}0} = 7{,}10\\times10^{-2}~\\mathrm{mol.L^{-1}}$.'),
 ('4', '\\textbf{b.} $\\dfrac{V_E}{2} = 7{,}1$ mL : $\\text{p}K_A = 4{,}8$ (valeur tabulée : 4,76).')],
'\\textbf{À retenir :} l’indicateur coloré adapté a sa zone de virage \\textbf{dans le saut de pH}, autour de $\\text{pH}_E$.'),
pieges=['Prendre le haut ou le bas du saut au lieu de son milieu.',
 'Tracer des tangentes non parallèles.',
 'Utiliser $\\text{pH} = \\text{p}K_A$ ailleurs qu’à la demi-équivalence.'])

F[(3, 4)] = dict(chap='Chapitre 3 · Méthodes chimiques d’analyse',
titre='Comment exploiter un titrage conductimétrique ?',
etapes=[
('Écrire la réaction support', 'Et la liste des ions présents dans le bécher, ions spectateurs compris.'),
('Diluer le milieu', 'On ajoute beaucoup d’eau : le volume varie peu, la courbe est formée de \\textbf{segments de droite}.'),
('Interpréter chaque pente', 'Avant $E$ : un ion titré est \\textbf{remplacé} par un autre ; après $E$ : on \\textbf{ajoute} des ions en excès.'),
('CHOIX', 'Que fait la conductivité avant l’équivalence ?', [
  ('elle diminue', 'l’ion qui disparaît conduit mieux', 'ex. : $\\ce{H3O+}$ remplacé par $\\ce{Na+}$'),
  ('elle augmente', 'l’ion qui apparaît conduit mieux', 'on compare les $\\lambda$')]),
('Trouver $V_E$', 'À l’\\textbf{intersection} des deux droites (changement de pente).'),
('Appliquer la relation à l’équivalence', 'Puis calculer la grandeur demandée.'),
],
exemple=('On titre $V_A = 20{,}0$ mL d’acide chlorhydrique ($\\ce{H3O+}$, $\\ce{Cl-}$) par la soude ($\\ce{Na+}$, $\\ce{HO-}$) à $C_B = 0{,}100~\\mathrm{mol.L^{-1}}$. La conductivité diminue puis augmente ; les deux droites se coupent à $V = 10{,}4$ mL.\\\\[2pt]Justifier l’allure de la courbe et calculer $C_A$.\\\\[2pt]{\\small $\\lambda$ ($\\mathrm{mS.m^{2}.mol^{-1}}$) : $\\ce{H3O+}$ 35,0 ; $\\ce{HO-}$ 19,9 ; $\\ce{Na+}$ 5,01 ; $\\ce{Cl-}$ 7,63.}',
[('1', '$\\ce{H3O+ + HO- -> 2 H2O}$ ; $\\ce{Na+}$ et $\\ce{Cl-}$ sont spectateurs.'),
 ('3', 'Avant $E$ : chaque $\\ce{H3O+}$ consommé est remplacé par un $\\ce{Na+}$.'),
 ('4', '$\\lambda(\\ce{Na+}) < \\lambda(\\ce{H3O+})$ : $\\sigma$ diminue.'),
 ('3', 'Après $E$ : on ajoute $\\ce{Na+}$ et $\\ce{HO-}$ qui ne réagissent plus : $\\sigma$ augmente.'),
 ('5', '$V_E = 10{,}4$ mL ; \\; $C_A = \\dfrac{C_B\\times V_E}{V_A} = \\dfrac{0{,}100\\times10{,}4}{20{,}0} = 5{,}20\\times10^{-2}~\\mathrm{mol.L^{-1}}$.')],
'\\textbf{À retenir :} on ne lit pas $V_E$ à un minimum « arrondi » de la courbe mais à l’intersection des droites tracées avec les points.'),
pieges=['Oublier les ions spectateurs dans le raisonnement.',
 'Ne pas diluer : les portions ne sont plus droites.',
 'Comparer les ions qui « se rencontrent » au lieu de ceux qui se \\textbf{remplacent}.'])

F[(4, 1)] = dict(chap='Chapitre 4 · Radioactivité',
titre='Comment écrire l’équation d’une réaction nucléaire ?',
etapes=[
('Écrire le noyau père', '${}^{A}_{Z}\\mathrm{X}$ : $A$ nombre de nucléons, $Z$ nombre de protons (tableau périodique).'),
('CHOIX', 'Quel type de radioactivité ?', [
  ('$\\alpha$', 'émission d’un noyau d’hélium', '${}^{4}_{2}\\mathrm{He}$'),
  ('$\\beta^-$', 'émission d’un électron', '${}^{0}_{-1}\\mathrm{e}$'),
  ('$\\beta^+$', 'émission d’un positon', '${}^{0}_{1}\\mathrm{e}$')]),
('Appliquer les lois de conservation', 'Conservation du nombre de nucléons $A$ et du nombre de charges $Z$ (lois de Soddy).'),
('Identifier le noyau fils', 'Son $Z$ donne l’élément dans le tableau périodique ; souvent obtenu dans un état excité $\\mathrm{Y}^*$.'),
('Désexcitation', '${}^{A}_{Z}\\mathrm{Y}^* \\rightarrow {}^{A}_{Z}\\mathrm{Y} + \\gamma$.'),
('Vérifier', 'Somme des $A$ et somme des $Z$ égales de chaque côté.'),
],
exemple=('\\textbf{a.} Le cobalt 60 (${}^{60}_{27}\\mathrm{Co}$) est radioactif $\\beta^-$.\\\\[2pt]\\textbf{b.} Le polonium 210 (${}^{210}_{84}\\mathrm{Po}$) est radioactif $\\alpha$.\\\\[2pt]Écrire les équations. {\\small Données : Ni ($Z = 28$) ; Pb ($Z = 82$).}',
[('1', '\\textbf{a.} ${}^{60}_{27}\\mathrm{Co} \\rightarrow {}^{A}_{Z}\\mathrm{Y} + {}^{0}_{-1}\\mathrm{e}$.'),
 ('2', '$60 = A + 0$ et $27 = Z - 1$ : $A = 60$, $Z = 28$.'),
 ('3', '$Z = 28$ : nickel. \\; ${}^{60}_{27}\\mathrm{Co} \\rightarrow {}^{60}_{28}\\mathrm{Ni} + {}^{0}_{-1}\\mathrm{e}$.'),
 ('2', '\\textbf{b.} $210 = A + 4$ et $84 = Z + 2$ : $A = 206$, $Z = 82$ : plomb.'),
 ('3', '${}^{210}_{84}\\mathrm{Po} \\rightarrow {}^{206}_{82}\\mathrm{Pb} + {}^{4}_{2}\\mathrm{He}$.'),
 ('5', 'a : $60 = 60 + 0$ et $27 = 28 - 1$ ; b : $210 = 206 + 4$ et $84 = 82 + 2$.')],
'\\textbf{À retenir :} sur un diagramme $(N,Z)$, un noyau trop riche en neutrons est $\\beta^-$, trop riche en protons $\\beta^+$, très lourd $\\alpha$.'),
pieges=['Écrire l’électron ${}^{0}_{1}\\mathrm{e}$ au lieu de ${}^{0}_{-1}\\mathrm{e}$.',
 'Choisir l’élément fils avec $A$ au lieu de $Z$.',
 'Oublier que le rayonnement $\\gamma$ ne change ni $A$ ni $Z$.'])

F[(4, 2)] = dict(chap='Chapitre 4 · Radioactivité',
titre='Comment établir la loi de décroissance radioactive ?',
etapes=[
('Écrire le modèle', 'Pendant $\\mathrm{d}t$, le nombre de désintégrations est proportionnel à $N(t)$ : $\\mathrm{d}N = -\\lambda\\,N(t)\\,\\mathrm{d}t$.'),
('Écrire l’équation différentielle', '$\\dfrac{\\mathrm{d}N}{\\mathrm{d}t} = -\\lambda\\,N(t)$ ; $\\lambda$ (en $\\mathrm{s^{-1}}$) est la constante radioactive.'),
('Séparer les variables et intégrer', '$\\displaystyle\\int_{N_0}^{N(t)} \\frac{\\mathrm{d}N}{N} = -\\lambda\\int_0^t \\mathrm{d}t$ \\; donc \\; $\\ln\\left(\\dfrac{N(t)}{N_0}\\right) = -\\lambda\\,t$.'),
('Écrire la solution', '$N(t) = N_0\\,e^{-\\lambda t}$, avec la condition initiale $N(0) = N_0$.'),
('Relier à la demi-vie', '$N(t_{1/2}) = \\dfrac{N_0}{2}$ donne $e^{-\\lambda t_{1/2}} = \\dfrac12$, soit $t_{1/2} = \\dfrac{\\ln 2}{\\lambda}$.'),
('Vérifier', 'On dérive la solution : $\\dfrac{\\mathrm{d}N}{\\mathrm{d}t} = -\\lambda N_0 e^{-\\lambda t} = -\\lambda N(t)$. L’activité vaut $A = \\lambda\\,N$.'),
],
exemple=('Le technétium 99m, utilisé en imagerie médicale, a une demi-vie $t_{1/2} = 6{,}0$ h.\\\\[2pt]\\textbf{a.} Calculer $\\lambda$. \\quad \\textbf{b.} Quelle fraction des noyaux reste-t-il 24 h après l’injection ?',
[('2', 'Le modèle donne $\\dfrac{\\mathrm{d}N}{\\mathrm{d}t} = -\\lambda N$, dont la solution est $N(t) = N_0\\,e^{-\\lambda t}$.'),
 ('5', '\\textbf{a.} $\\lambda = \\dfrac{\\ln 2}{t_{1/2}} = \\dfrac{\\ln 2}{6{,}0} = 0{,}12~\\mathrm{h^{-1}}$.'),
 ('4', '\\textbf{b.} $\\dfrac{N(24)}{N_0} = e^{-\\lambda\\times24} = e^{-4\\ln 2} = \\dfrac{1}{2^4} = 6{,}3\\times10^{-2}$, soit 6,3 %.'),
 ('6', '24 h = 4 demi-vies : on divise 4 fois par 2. Cohérent.')],
'\\textbf{À retenir :} au bout de $n$ demi-vies, il reste $\\dfrac{N_0}{2^n}$ noyaux.'),
pieges=['Oublier le signe moins : $N$ diminue.',
 'Mélanger les unités de $\\lambda$ et de $t$ (heures et secondes).',
 'Croire qu’au bout de deux demi-vies, il ne reste plus rien.'])

F[(4, 4)] = dict(chap='Chapitre 4 · Radioactivité',
titre='Comment dater un événement grâce à la radioactivité ?',
etapes=[
('CHOIX', 'Quel noyau choisir ?', [
  ('restes d’êtres vivants (jusqu’à 50\\,000 ans)', 'carbone 14', '$t_{1/2} = 5\\,730$ ans'),
  ('roches très anciennes', 'uranium 238, potassium 40', '$t_{1/2}$ de l’ordre du milliard d’années')]),
('Identifier l’origine des temps', 'Pour le carbone 14 : la mort de l’organisme (il cesse d’échanger du carbone).'),
('Écrire la loi de décroissance', '$A(t) = A_0\\,e^{-\\lambda t}$ avec $\\lambda = \\dfrac{\\ln 2}{t_{1/2}}$ ; $A_0$ : activité d’un échantillon vivant.'),
('Isoler $t$', '$t = \\dfrac{1}{\\lambda}\\,\\ln\\left(\\dfrac{A_0}{A}\\right) = \\dfrac{t_{1/2}}{\\ln 2}\\,\\ln\\left(\\dfrac{A_0}{A}\\right)$.'),
('Calculer', 'L’âge sort dans l’unité de $t_{1/2}$.'),
('Vérifier', 'Si $A$ vaut à peu près $\\dfrac{A_0}{2}$, l’âge est proche de $t_{1/2}$.'),
],
exemple=('Un morceau de bois retrouvé dans une tombe a une activité de 9,0 désintégrations par minute et par gramme de carbone ; un bois vivant en a 13,6.\\\\[2pt]Dater la tombe. {\\small $t_{1/2}(\\ce{^{14}C}) = 5\\,730$ ans.}',
[('1', 'Reste d’être vivant, quelques milliers d’années : carbone 14.'),
 ('2', '$t = 0$ : abattage de l’arbre.'),
 ('4', '$t = \\dfrac{5\\,730}{\\ln 2}\\times\\ln\\left(\\dfrac{13{,}6}{9{,}0}\\right)$'),
 ('5', '$t = 3{,}4\\times10^{3}$ ans.'),
 ('6', '$\\dfrac{A}{A_0} = 0{,}66 > 0{,}5$ : âge inférieur à une demi-vie. Cohérent.')],
'\\textbf{À retenir :} une datation n’est fiable que si l’âge est compris entre quelques centièmes et une dizaine de demi-vies du noyau utilisé.'),
pieges=['Inverser $A$ et $A_0$ : on obtiendrait un âge négatif.',
 'Utiliser le carbone 14 pour dater des roches de millions d’années.',
 'Utiliser $\\log$ au lieu de $\\ln$.'])

F[(5, 1)] = dict(chap='Chapitre 5 · Évolution temporelle d’une transformation chimique',
titre='Comment déterminer une vitesse volumique ?',
etapes=[
('Tracer la courbe', '$[R] = f(t)$ pour un réactif ou $[P] = f(t)$ pour un produit.'),
('Tracer la tangente', 'Au point d’abscisse $t$ demandée, la tangente « colle » à la courbe.'),
('SCHEMA', r'''\begin{tikzpicture}[x=0.17cm,y=2.6cm,>=Stealth]
\draw[->] (0,0) -- (36,0) node[below left]{\footnotesize $t$ (min)}; \draw[->] (0,0) -- (0,1.0) node[left]{\footnotesize $[R]$};
\draw[line width=1pt,domain=0:34,samples=60,smooth] plot (\x,{0.8*exp(-0.0578*\x)});
\draw[dashed] (0,0.709) -- (25,0.060); \fill (10,0.449) circle (2.2pt);
\draw[densely dotted] (10,0.449) -- (10,0) node[below]{\footnotesize $t$};
\node[right,font=\footnotesize] at (14,0.55) {tangente en $t$};
\end{tikzpicture}''', 'La pente de la tangente donne la vitesse à l’instant $t$.'),
('Calculer la pente', 'Deux points éloignés de la tangente : $\\dfrac{\\Delta[R]}{\\Delta t}$.'),
('CHOIX', 'On suit…', [
  ('un réactif', 'vitesse de disparition', '$v_d = -\\dfrac{\\mathrm{d}[R]}{\\mathrm{d}t}$'),
  ('un produit', 'vitesse d’apparition', '$v_a = \\dfrac{\\mathrm{d}[P]}{\\mathrm{d}t}$')]),
('Vérifier', 'Vitesse positive, en $\\mathrm{mol.L^{-1}.s^{-1}}$ (ou $\\mathrm{.min^{-1}}$) ; elle diminue au cours du temps.'),
],
exemple=('On suit la décomposition de l’eau oxygénée. À $t = 10$ min, la tangente à la courbe $[\\ce{H2O2}] = f(t)$ passe par les points $(0~;~0{,}71~\\mathrm{mol.L^{-1}})$ et $(25~\\mathrm{min}~;~0{,}06~\\mathrm{mol.L^{-1}})$.\\\\[2pt]Calculer la vitesse volumique de disparition de $\\ce{H2O2}$ à cet instant.',
[('2', 'Tangente tracée en $t = 10$ min (schéma ci-contre).'),
 ('3', 'Pente : $\\dfrac{0{,}06 - 0{,}71}{25 - 0} = -2{,}6\\times10^{-2}~\\mathrm{mol.L^{-1}.min^{-1}}$.'),
 ('3', '$\\ce{H2O2}$ est un réactif : $v_d = +2{,}6\\times10^{-2}~\\mathrm{mol.L^{-1}.min^{-1}}$.'),
 ('4', 'Soit $v_d = \\dfrac{2{,}6\\times10^{-2}}{60} = 4{,}3\\times10^{-4}~\\mathrm{mol.L^{-1}.s^{-1}}$.')],
'\\textbf{À retenir :} la vitesse diminue au cours du temps car la concentration des réactifs diminue (facteur cinétique).'),
pieges=['Donner une vitesse de disparition négative.',
 'Prendre deux points de la \\textbf{courbe} au lieu de la tangente.',
 'Oublier de convertir les minutes en secondes si l’énoncé le demande.'])

F[(5, 2)] = dict(chap='Chapitre 5 · Évolution temporelle d’une transformation chimique',
titre='Comment déterminer un temps de demi-réaction ?',
etapes=[
('Rappeler la définition', '$t_{1/2}$ : durée au bout de laquelle l’avancement atteint la moitié de sa valeur finale : $x(t_{1/2}) = \\dfrac{x_f}{2}$.'),
('Trouver la valeur finale', 'On lit l’asymptote de la courbe (ou on la calcule avec le réactif limitant).'),
('CHOIX', 'Que représente la courbe ?', [
  ('un réactif limitant (transformation totale)', 'on cherche la moitié', '$[R] = \\dfrac{[R]_0}{2}$'),
  ('un produit', 'on cherche la moitié de la valeur finale', '$[P] = \\dfrac{[P]_f}{2}$')]),
('Lire $t_{1/2}$', 'On reporte la valeur moitié sur la courbe, puis on lit l’abscisse.'),
('Exploiter', 'Pour une loi d’ordre 1 : $k = \\dfrac{\\ln 2}{t_{1/2}}$.'),
('Vérifier', 'La transformation est quasiment terminée au bout de quelques $t_{1/2}$ (environ $5\\,t_{1/2}$).'),
],
exemple=('La concentration d’un réactif limitant passe de $[R]_0 = 0{,}80~\\mathrm{mol.L^{-1}}$ à 0 (transformation totale). Sur la courbe, $[R] = 0{,}40~\\mathrm{mol.L^{-1}}$ pour $t = 12$ min.\\\\[2pt]\\textbf{a.} Donner $t_{1/2}$. \\quad \\textbf{b.} La loi est d’ordre 1 : calculer $k$.',
[('2', 'Valeur finale : $[R]_f = 0$.'),
 ('3', 'Valeur moitié : $\\dfrac{0{,}80}{2} = 0{,}40~\\mathrm{mol.L^{-1}}$.'),
 ('4', '\\textbf{a.} $t_{1/2} = 12$ min.'),
 ('5', '\\textbf{b.} $k = \\dfrac{\\ln 2}{12} = 5{,}8\\times10^{-2}~\\mathrm{min^{-1}}$.'),
 ('6', 'La transformation est pratiquement finie au bout d’environ 1 h.')],
'\\textbf{À retenir :} $t_{1/2}$ permet de comparer des transformations et de choisir la durée d’une expérience.'),
pieges=['Prendre la moitié de $t_{max}$ au lieu de la moitié de la concentration.',
 'Prendre la moitié de $[R]_0$ alors que la transformation n’est pas totale.',
 'Confondre temps de demi-réaction et demi-vie radioactive (même idée, contexte différent).'])

F[(5, 3)] = dict(chap='Chapitre 5 · Évolution temporelle d’une transformation chimique',
titre='Comment vérifier qu’une loi de vitesse est d’ordre 1 ?',
etapes=[
('Écrire la loi', 'Ordre 1 : $v_d = k\\times[R](t)$, soit $\\dfrac{\\mathrm{d}[R]}{\\mathrm{d}t} = -k\\,[R]$, de solution $[R](t) = [R]_0\\,e^{-k t}$.'),
('CHOIX', 'Quelle méthode utiliser ?', [
  ('on connaît $v_d$ et $[R]$', 'tracer $v_d = f([R])$', 'droite passant par l’origine, de pente $k$'),
  ('on connaît $[R](t)$', 'tracer $\\ln[R] = f(t)$', 'droite de pente $-k$')]),
('Tracer et modéliser', 'Au tableur ou en Python : régression linéaire.'),
('Conclure', 'Si les points sont alignés (et passent par l’origine pour $v_d = f([R])$), la loi est d’ordre 1.'),
('Calculer $k$ et $t_{1/2}$', '$k$ = pente (au signe près) ; $t_{1/2} = \\dfrac{\\ln 2}{k}$, indépendant de $[R]_0$.'),
('Vérifier', 'Unité de $k$ : $\\mathrm{s^{-1}}$ ou $\\mathrm{min^{-1}}$.'),
],
exemple=('On mesure : $t$ (min) : 0 ; 10 ; 20 ; 30 et $[R]$ ($\\mathrm{mol.L^{-1}}$) : 0,80 ; 0,45 ; 0,25 ; 0,14.\\\\[2pt]La loi est-elle d’ordre 1 ? Calculer $k$ et $t_{1/2}$.',
[('2', 'On connaît $[R](t)$ : on calcule $\\ln[R]$ : $-0{,}22$ ; $-0{,}80$ ; $-1{,}39$ ; $-1{,}97$.'),
 ('3', 'Pentes successives : $-0{,}058$ ; $-0{,}059$ ; $-0{,}058~\\mathrm{min^{-1}}$ : constantes.'),
 ('4', 'Les points sont alignés : loi d’ordre 1.'),
 ('5', '$k = 5{,}8\\times10^{-2}~\\mathrm{min^{-1}}$ ; \\; $t_{1/2} = \\dfrac{\\ln 2}{5{,}8\\times10^{-2}} = 12$ min.'),
 ('6', 'Vérification : $[R]$ passe de 0,80 à environ 0,40 en 12 min.')],
'\\textbf{À retenir :} pour une loi d’ordre 1, le temps de demi-réaction ne dépend pas de la concentration initiale.'),
pieges=['Conclure sur une courbe qui « descend » : il faut une droite.',
 'Oublier que $v_d = f([R])$ doit passer par l’origine.',
 'Prendre $\\log$ au lieu de $\\ln$ (la pente ne vaut plus $-k$).'])

# numéros d'étapes des exemples (les aiguillages ne sont pas numérotés)
_R = {(1, 1): '1234245', (1, 2): '343235', (2, 3): '12345', (3, 2): '13445', (3, 4): '13334',
      (4, 4): '11345', (5, 2): '22345', (5, 3): '12345'}
for _k, _r in _R.items():
    _e = F[_k]['exemple']
    assert len(_r) == len(_e[1]), _k
    F[_k]['exemple'] = (_e[0], [(a, t) for a, (_, t) in zip(_r, _e[1])], _e[2])
