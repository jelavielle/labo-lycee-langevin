# Fiches méthode Première spécialité — fiches ciblées supplémentaires (notations : \vec, unités avec ·)
F = {}
M = lambda u: '~\\mathrm{%s}' % u

F[(1, 2)] = dict(chap='Chapitre 1 · La mole',
titre='Comment préparer une solution par dissolution ou par dilution ?',
etapes=[
('CHOIX', 'De quoi part-on ?', [
  ('d’un solide', 'dissolution', '$m = C\\times V\\times M$'),
  ('d’une solution plus concentrée', 'dilution', '$C_{\\text{mère}}\\times V_{\\text{mère}} = C_{\\text{fille}}\\times V_{\\text{fille}}$')]),
('Calculer la grandeur à prélever', 'Masse $m$ à peser, ou volume $V_{\\text{mère}}$ à prélever.'),
('Choisir la verrerie', 'Dissolution : balance, coupelle, entonnoir, fiole jaugée. Dilution : pipette jaugée et fiole jaugée.'),
('Rédiger le protocole', 'Peser (ou prélever), introduire dans la fiole, remplir aux trois quarts, agiter, compléter jusqu’au trait de jauge, homogénéiser.'),
('Vérifier', 'Unités cohérentes : $\\mathrm{mol\\cdot L^{-1}}\\times\\mathrm{L}\\times\\mathrm{g\\cdot mol^{-1}} = \\mathrm{g}$.'),
],
exemple=('\\textbf{a.} Préparer $V = 100{,}0$ mL de solution de sulfate de cuivre à $C = 0{,}100~\\mathrm{mol\\cdot L^{-1}}$ à partir du solide ($M = 249{,}7~\\mathrm{g\\cdot mol^{-1}}$).\\\\[2pt]\\textbf{b.} À partir de cette solution, préparer 50,0 mL à $0{,}020~\\mathrm{mol\\cdot L^{-1}}$.',
[('1', '\\textbf{a.} Dissolution : $m = 0{,}100\\times0{,}1000\\times249{,}7 = 2{,}50$ g.'),
 ('2', 'Balance, coupelle, entonnoir, fiole jaugée de 100,0 mL.'),
 ('1', '\\textbf{b.} Dilution : $V_{\\text{mère}} = \\dfrac{0{,}020\\times50{,}0}{0{,}100} = 10{,}0$ mL.'),
 ('2', 'Pipette jaugée de 10,0 mL et fiole jaugée de 50,0 mL.'),
 ('3', 'On complète avec de l’eau distillée jusqu’au trait de jauge, puis on homogénéise.')],
'\\textbf{À retenir :} lors d’une dilution, la quantité de soluté prélevée ne change pas : seul le volume augmente.'),
pieges=['Utiliser une éprouvette graduée : pas assez précis.',
 'Laisser $V$ en mL dans $m = C\\times V\\times M$.',
 'Verser directement le solide jusqu’au trait de jauge sans dissoudre d’abord.'])

F[(2, 2)] = dict(chap='Chapitre 2 · Tableau d’avancement et dosage par étalonnage',
titre='Comment doser une espèce colorée par étalonnage ?',
etapes=[
('Régler le spectrophotomètre', 'À la longueur d’onde du \\textbf{maximum d’absorption} de l’espèce ; on fait le « blanc » avec le solvant.'),
('Mesurer les étalons', 'Absorbance $A$ de solutions de concentrations connues.'),
('Tracer $A = f(C)$', 'Droite passant par l’origine : la loi de Beer-Lambert $A = k\\times C$ est vérifiée.'),
('Déterminer $k$', 'Pente de la droite, en $\\mathrm{L\\cdot mol^{-1}}$.'),
('Exploiter la mesure de l’inconnue', 'Lecture graphique, ou calcul : $C = \\dfrac{A}{k}$.'),
('Vérifier', '$A$ de l’inconnue dans la gamme des étalons ; sinon on dilue et on tient compte du facteur de dilution.'),
],
exemple=('Un étalon de permanganate de potassium à $C = 2{,}0\\times10^{-4}~\\mathrm{mol\\cdot L^{-1}}$ a une absorbance $A = 0{,}46$ (à 530 nm). Une solution inconnue donne $A = 0{,}32$.\\\\[2pt]Déterminer la concentration de la solution inconnue.',
[('1', 'Réglage à 530 nm, maximum d’absorption du permanganate (violet).'),
 ('4', '$k = \\dfrac{0{,}46}{2{,}0\\times10^{-4}} = 2{,}3\\times10^{3}~\\mathrm{L\\cdot mol^{-1}}$.'),
 ('5', '$C = \\dfrac{0{,}32}{2{,}3\\times10^{3}} = 1{,}4\\times10^{-4}~\\mathrm{mol\\cdot L^{-1}}$.'),
 ('6', '$0{,}32 < 0{,}46$ : la mesure est dans la gamme.')],
'\\textbf{À retenir :} avec plusieurs étalons, la pente est plus fiable qu’avec un seul point.'),
pieges=['Mesurer à une longueur d’onde quelconque.',
 'Oublier de faire le blanc.',
 'Extrapoler hors de la gamme des étalons.'])

F[(3, 1)] = dict(chap='Chapitre 3 · Oxydoréduction et titrage',
titre='Comment écrire une demi-équation et une équation d’oxydoréduction ?',
etapes=[
('Repérer les couples', 'Oxydant/réducteur : l’oxydant capte des électrons, le réducteur en cède.'),
('Ajuster les éléments', 'D’abord les éléments autres que O et H.'),
('Ajuster O, puis H', 'O avec des molécules $\\ce{H2O}$, H avec des ions $\\ce{H+}$ (milieu acide).'),
('Ajuster les charges', 'Avec des électrons $e^-$ : $\\mathrm{Ox} + n\\,e^- = \\mathrm{Red}$.'),
('Combiner', 'Même nombre d’électrons dans les deux demi-équations, puis on additionne : plus aucun $e^-$.'),
('Vérifier', 'Éléments et charges conservés dans l’équation finale.'),
],
exemple=('Écrire l’équation de la réaction entre l’eau oxygénée $\\ce{H2O2}$ et les ions iodure $\\ce{I-}$ en milieu acide. Couples : $\\ce{H2O2}/\\ce{H2O}$ et $\\ce{I2}/\\ce{I-}$.',
[('1', '$\\ce{H2O2}$ est l’oxydant, $\\ce{I-}$ le réducteur.'),
 ('2', 'Iode : $\\ce{I2 = 2 I-}$ (2 à droite).'),
 ('3', 'Oxygène : $\\ce{H2O2 = 2 H2O}$ ; hydrogène : $\\ce{H2O2 + 2 H+ = 2 H2O}$.'),
 ('4', '$\\ce{H2O2 + 2 H+ + 2 e- = 2 H2O}$ \\quad et \\quad $\\ce{2 I- = I2 + 2 e-}$'),
 ('5', '$\\ce{H2O2 + 2 I- + 2 H+ -> I2 + 2 H2O}$'),
 ('6', 'Charges : $-2 + 2 = 0$ à gauche, 0 à droite.')],
'\\textbf{À retenir :} on ajuste toujours dans l’ordre : éléments, O, H, charges.'),
pieges=['Ajuster H avant O.',
 'Mettre les électrons du mauvais côté.',
 'Garder des électrons dans l’équation finale.'])

F[(5, 1)] = dict(chap='Chapitre 5 · Modèle ondulatoire et particulaire de la lumière',
titre='Comment calculer la fréquence et l’énergie d’un photon ?',
etapes=[
('Relever la donnée', 'Longueur d’onde $\\lambda$ (dans le vide), fréquence $\\nu$ ou énergie $E$.'),
('CHOIX', 'Que connaît-on ?', [
  ('la longueur d’onde $\\lambda$', 'on calcule $\\nu$ puis $E$', '$\\nu = \\dfrac{c}{\\lambda}$ ; $E = h\\times\\nu$'),
  ('l’énergie $E$', 'on calcule $\\lambda$', '$\\lambda = \\dfrac{h\\times c}{E}$')]),
('Convertir', '$\\lambda$ en m (1 nm $= 10^{-9}$ m) ; $1~\\mathrm{eV} = 1{,}60\\times10^{-19}$ J.'),
('Calculer', 'Avec $h = 6{,}63\\times10^{-34}~\\mathrm{J\\cdot s}$ et $c = 3{,}00\\times10^{8}~\\mathrm{m\\cdot s^{-1}}$.'),
('Situer dans le spectre', 'UV < 400 nm < visible < 800 nm < IR.'),
('Vérifier', 'Photon visible : énergie de l’ordre de 2 à 3 eV.'),
],
exemple=('Un pointeur laser vert émet une lumière de longueur d’onde $\\lambda = 532$ nm.\\\\[2pt]Calculer la fréquence et l’énergie d’un photon, en J puis en eV.',
[('1', '$\\lambda = 532$ nm $= 5{,}32\\times10^{-7}$ m.'),
 ('3', '$\\nu = \\dfrac{3{,}00\\times10^{8}}{5{,}32\\times10^{-7}} = 5{,}64\\times10^{14}$ Hz.'),
 ('3', '$E = 6{,}63\\times10^{-34}\\times5{,}64\\times10^{14} = 3{,}74\\times10^{-19}$ J.'),
 ('2', '$E = \\dfrac{3{,}74\\times10^{-19}}{1{,}60\\times10^{-19}} = 2{,}34$ eV.'),
 ('5', '532 nm : visible (vert), 2,3 eV : cohérent.')],
'\\textbf{À retenir :} plus la longueur d’onde est courte, plus le photon est énergétique (les UV sont plus dangereux que l’IR).'),
pieges=['Laisser $\\lambda$ en nm.',
 'Confondre la fréquence $\\nu$ et la longueur d’onde.',
 'Oublier de convertir les eV en joules.'])

F[(6, 1)] = dict(chap='Chapitre 6 · Lentilles minces', pt=11,
titre='Comment construire graphiquement l’image d’un objet ?',
etapes=[
('Placer les éléments', 'Axe optique orienté, lentille en $O$, foyers $F$ et $F’$ symétriques, objet $AB$ perpendiculaire à l’axe.'),
('Tracer deux rayons issus de $B$', 'Par $O$ : non dévié. Parallèle à l’axe : ressort en passant par $F’$. (Par $F$ : ressort parallèle à l’axe.)'),
('CHOIX', 'Où est l’objet ?', [
  ('avant $F$', 'image réelle', 'renversée, après la lentille'),
  ('entre $F$ et $O$', 'image virtuelle', 'droite, agrandie : effet loupe')]),
('SCHEMA', r'''\begin{tikzpicture}[x=0.42cm,y=0.55cm,>=Stealth]
\draw[->] (-7,0) -- (7,0);
\draw[<->,line width=1.1pt] (0,-1.9) -- (0,2.6);
\foreach \x/\t in {-4/F,4/F'} {\draw (\x,-0.15) -- (\x,0.15); \node[below,font=\footnotesize] at (\x,-0.1){$\t$};}
\node[below left,font=\footnotesize] at (0,0){$O$};
\draw[->,line width=1.2pt] (-2,0) -- (-2,1) node[below left]{\footnotesize $B$};
\draw[->,line width=1.2pt,dashed] (-4,0) -- (-4,2) node[above]{\footnotesize $B'$};
\draw[line width=0.6pt] (-2,1) -- (0,1) -- (5,-0.25); \draw[line width=0.6pt] (-2,1) -- (3,-1.5);
\draw[dashed] (0,1) -- (-4,2); \draw[dashed] (-2,1) -- (-4,2);
\end{tikzpicture}''', 'Objet entre $F$ et $O$ : les rayons émergents divergent ; leurs prolongements (pointillés) se coupent en $B’$.'),
('Placer l’image', 'Intersection des rayons émergents (ou de leurs prolongements) ; $A’$ sur l’axe.'),
('Vérifier', 'On contrôle par le calcul (relation de conjugaison, fiche 6.2).'),
],
exemple=('Une loupe de distance focale $f’ = 4{,}0$ cm observe un objet de 1,0 cm placé à $\\overline{OA} = -2{,}0$ cm.\\\\[2pt]Construire l’image et la caractériser.',
[('1', 'Échelle : 1 carreau pour 1 cm ; $F$ à $-4$ cm, $F’$ à $+4$ cm.'),
 ('2', 'Rayon parallèle à l’axe, ressort par $F’$ ; rayon par $O$, non dévié : ils divergent.'),
 ('3', 'Les prolongements se coupent à 4,0 cm \\textbf{avant} la lentille, à 2,0 cm au-dessus de l’axe.'),
 ('4', 'Calcul : $\\dfrac{1}{\\overline{OA’}} = \\dfrac{1}{4{,}0} - \\dfrac{1}{2{,}0}$, donc $\\overline{OA’} = -4{,}0$ cm ; $\\gamma = \\dfrac{-4{,}0}{-2{,}0} = 2{,}0$.'),
 ('4', 'Image virtuelle, droite, deux fois plus grande : effet loupe.')],
'\\textbf{À retenir :} une image virtuelle ne peut pas être recueillie sur un écran ; on la voit à travers la lentille.'),
pieges=['Faire passer le rayon parallèle par $F$ au lieu de $F’$.',
 'Chercher une intersection réelle alors que les rayons divergent.',
 'Tracer les prolongements en traits pleins.'])

F[(7, 1)] = dict(chap='Chapitre 7 · Structure et polarité des molécules',
titre='Comment établir le schéma de Lewis d’une molécule ?',
etapes=[
('Compter les électrons de valence', 'Numéro de colonne pour les blocs s et p : H : 1 ; C : 4 ; N : 5 ; O : 6 ; Cl : 7.'),
('Calculer le nombre de doublets', 'Total des électrons de valence divisé par 2.'),
('Placer les liaisons', 'Chaque atome cherche à respecter la règle du \\textbf{duet} (H) ou de l’\\textbf{octet} (C, N, O, Cl) ; une liaison est un doublet liant (un tiret).'),
('Placer les doublets non liants', 'Les doublets restants, sous forme de tirets autour des atomes.'),
('SCHEMA', r'''\begin{tikzpicture}[font=\normalsize]
\node (N) at (0,0) {N}; \draw[line width=0.9pt] (-0.16,0.3) -- (0.16,0.3);
\node (H1) at (-1.4,-0.75) {H}; \node (H2) at (1.4,-0.75) {H}; \node (H3) at (0,-1.6) {H};
\draw[line width=0.9pt] (N) -- (H1); \draw[line width=0.9pt] (N) -- (H2); \draw[line width=0.9pt] (N) -- (H3);
\node[font=\footnotesize] at (0,-2.2) {ammoniac $\ce{NH3}$};
\end{tikzpicture}''', 'Doublet non liant représenté par un tiret (convention française).'),
('Vérifier', 'Chaque H a 2 électrons, chaque autre atome 8 ; le nombre total de doublets est respecté.'),
],
exemple=('Établir le schéma de Lewis de l’ammoniac $\\ce{NH3}$ et du dioxyde de carbone $\\ce{CO2}$.',
[('1', '$\\ce{NH3}$ : $5 + 3\\times1 = 8$ électrons. $\\ce{CO2}$ : $4 + 2\\times6 = 16$ électrons.'),
 ('2', '$\\ce{NH3}$ : 4 doublets. $\\ce{CO2}$ : 8 doublets.'),
 ('3', '$\\ce{NH3}$ : 3 liaisons N–H. $\\ce{CO2}$ : deux doubles liaisons O=C=O (4 doublets liants).'),
 ('4', '$\\ce{NH3}$ : 1 doublet non liant sur N. $\\ce{CO2}$ : 2 doublets non liants sur chaque O.'),
 ('5', 'N et C ont 8 électrons, les O aussi, chaque H en a 2 : règles respectées.')],
'\\textbf{À retenir :} les doublets non liants comptent pour la géométrie (fiche 7.2) : $\\ce{NH3}$ est pyramidale, pas plane.'),
pieges=['Oublier les doublets non liants.',
 'Mettre plus de 2 électrons autour d’un hydrogène.',
 'Se tromper dans le nombre d’électrons de valence (ligne au lieu de colonne).'])

F[(8, 2)] = dict(chap='Chapitre 8 · Composés organiques',
titre='Comment exploiter un spectre infrarouge ?',
etapes=[
('Lire l’axe', 'Nombre d’onde $\\sigma$ en $\\mathrm{cm^{-1}}$, décroissant de gauche à droite ; les bandes pointent vers le bas.'),
('Regarder seulement au-dessus de 1\\,500', 'En dessous, la zone d’empreinte digitale est trop complexe.'),
('Repérer les bandes caractéristiques', 'O–H alcool : large, 3\\,200–3\\,400 ; O–H acide : très large, 2\\,500–3\\,200 ; C=O : fine et intense, 1\\,650–1\\,750 ; C–H : 2\\,800–3\\,000.'),
('CHOIX', 'Y a-t-il une bande C=O ?', [
  ('non', 'pas de carbonyle', 'alcool si O–H est présente'),
  ('oui', 'aldéhyde, cétone ou acide', 'on regarde O–H et la position du groupe')]),
('Conclure', 'On associe la famille à une molécule proposée.'),
('Vérifier', 'La formule brute doit contenir les atomes du groupe trouvé.'),
],
exemple=('Un flacon contient soit du butan-1-ol, soit du butanal. Son spectre IR présente une bande fine et intense à $1\\,730~\\mathrm{cm^{-1}}$, et aucune bande large vers $3\\,300~\\mathrm{cm^{-1}}$.\\\\[2pt]Identifier l’espèce.',
[('2', 'On lit la zone au-dessus de $1\\,500~\\mathrm{cm^{-1}}$.'),
 ('3', 'Bande à $1\\,730~\\mathrm{cm^{-1}}$ : liaison C=O ; pas de bande O–H.'),
 ('3', 'Il y a un carbonyle et pas de groupe hydroxyle.'),
 ('4', 'C’est le \\textbf{butanal} ($\\ce{CH3-CH2-CH2-CHO}$).'),
 ('5', 'Le butan-1-ol aurait une large bande O–H et pas de C=O.')],
'\\textbf{À retenir :} on identifie une molécule par la \\textbf{présence} et l’\\textbf{absence} de bandes.'),
pieges=['Lire l’axe des nombres d’onde dans le mauvais sens.',
 'Interpréter la zone d’empreinte digitale.',
 'Confondre la bande C–H (vers 2\\,900) et la bande O–H.'])

F[(9, 1)] = dict(chap='Chapitre 9 · Ondes mécaniques',
titre='Comment utiliser le retard d’une onde ?',
etapes=[
('Repérer les deux points', 'L’onde atteint $\\mathrm{M_1}$, puis $\\mathrm{M_2}$ avec un retard $\\tau$.'),
('Écrire la célérité', '$v = \\dfrac{\\mathrm{M_1M_2}}{\\tau} = \\dfrac{d}{\\tau}$.'),
('CHOIX', 'Que cherche-t-on ?', [
  ('la célérité', '', '$v = \\dfrac{d}{\\tau}$'),
  ('la distance ou le retard', '', '$d = v\\times\\tau$ \\; ou \\; $\\tau = \\dfrac{d}{v}$')]),
('Lire le retard sur un graphe', 'Décalage entre les débuts des deux signaux (ou entre deux points homologues).'),
('Calculer', 'Distances en m, durées en s.'),
('Vérifier', 'Ordre de grandeur : son dans l’air $340~\\mathrm{m\\cdot s^{-1}}$ ; dans l’eau $1\\,500~\\mathrm{m\\cdot s^{-1}}$.'),
],
exemple=('Lors d’un séisme, les ondes P ($6{,}0~\\mathrm{km\\cdot s^{-1}}$) et S ($3{,}5~\\mathrm{km\\cdot s^{-1}}$) partent en même temps du foyer. Une station enregistre les ondes S 25 s après les ondes P.\\\\[2pt]À quelle distance du foyer est la station ?',
[('2', '$\\tau_P = \\dfrac{d}{v_P}$ et $\\tau_S = \\dfrac{d}{v_S}$.'),
 ('4', 'Écart lu : $\\tau_S - \\tau_P = 25$ s.'),
 ('5', '$d\\left(\\dfrac{1}{v_S} - \\dfrac{1}{v_P}\\right) = 25$ \\; donc \\; $d = \\dfrac{25}{\\frac{1}{3{,}5} - \\frac{1}{6{,}0}} = 2{,}1\\times10^{2}$ km.'),
 ('6', 'Vérification : $\\tau_P = 35$ s, $\\tau_S = 60$ s, écart 25 s.')],
'\\textbf{À retenir :} avec trois stations, on localise l’épicentre (trois cercles qui se coupent).'),
pieges=['Mélanger km et m, ou km/s et m/s.',
 'Confondre retard et période.',
 'Lire le retard entre deux points non homologues.'])

F[(10, 1)] = dict(chap='Chapitre 10 · Mouvement d’un système',
titre='Comment tracer un vecteur vitesse sur une chronophotographie ?',
etapes=[
('Relever $\\Delta t$ et l’échelle', 'Durée entre deux positions et correspondance entre le document et la réalité.'),
('Mesurer $\\mathrm{M}_{i-1}\\mathrm{M}_{i+1}$', 'Sur le document, puis conversion en distance réelle (en m).'),
('Calculer la vitesse', '$v_i = \\dfrac{\\mathrm{M}_{i-1}\\mathrm{M}_{i+1}}{2\\,\\Delta t}$.'),
('Tracer $\\vec{v}_i$', 'Origine en $\\mathrm{M}_i$ ; direction : celle de $\\mathrm{M}_{i-1}\\mathrm{M}_{i+1}$ ; sens du mouvement ; longueur selon l’échelle des vitesses.'),
('CHOIX', 'Comment est le mouvement ?', [
  ('points alignés et équidistants', 'rectiligne uniforme', '$\\vec{v}$ constant'),
  ('écarts variables ou trajectoire courbe', 'non uniforme', '$\\vec{v}$ varie')]),
('Vérifier', 'Le vecteur est tangent à la trajectoire.'),
],
exemple=('Chronophotographie d’un ballon : $\\Delta t = 40$ ms, échelle 1 cm sur le document pour 10 cm en réalité. On mesure $\\mathrm{M_2M_4} = 3{,}0$ cm sur le document.\\\\[2pt]Calculer $v_3$ et donner la longueur du vecteur avec l’échelle 1 cm pour $1~\\mathrm{m\\cdot s^{-1}}$.',
[('1', '$\\Delta t = 0{,}040$ s.'),
 ('2', '$\\mathrm{M_2M_4} = 3{,}0\\times10 = 30$ cm $= 0{,}30$ m en réalité.'),
 ('3', '$v_3 = \\dfrac{0{,}30}{2\\times0{,}040} = 3{,}8~\\mathrm{m\\cdot s^{-1}}$.'),
 ('4', 'Vecteur de 3,8 cm, tracé depuis $\\mathrm{M_3}$, parallèle à $\\mathrm{M_2M_4}$.'),
 ('5', 'Il est bien tangent à la trajectoire.')],
'\\textbf{À retenir :} deux échelles différentes : celle des distances (document) et celle des vitesses (vecteurs).'),
pieges=['Diviser par $\\Delta t$ au lieu de $2\\,\\Delta t$.',
 'Oublier de convertir la distance du document.',
 'Tracer le vecteur en partant de $\\mathrm{M}_{i-1}$.'])

F[(11, 1)] = dict(chap='Chapitre 11 · Énergie mécanique',
titre='Comment utiliser le travail d’une force et le théorème de l’énergie cinétique ?',
etapes=[
('Faire le bilan des forces', 'Système, référentiel terrestre, toutes les forces extérieures.'),
('Calculer le travail de chaque force', '$W_{AB}(\\vec{F}) = \\vec{F}\\cdot\\overrightarrow{AB} = F\\times AB\\times\\cos\\alpha$ ; poids : $W_{AB}(\\vec{P}) = m\\,g\\,(z_A - z_B)$.'),
('CHOIX', 'Quel est le signe du travail ?', [
  ('$\\alpha < 90^\\circ$', 'moteur', '$W > 0$'),
  ('$\\alpha = 90^\\circ$', 'nul', '$W = 0$'),
  ('$\\alpha > 90^\\circ$', 'résistant', '$W < 0$')]),
('Appliquer le théorème', '$\\Delta E_c = E_c(B) - E_c(A) = \\sum W_{AB}(\\vec{F})$.'),
('Isoler l’inconnue', 'Souvent une vitesse : $v_B = \\sqrt{v_A^2 + \\dfrac{2}{m}\\sum W}$.'),
('Vérifier', 'Énergies en J ; si les forces résistantes l’emportent, le système ralentit.'),
],
exemple=('Une caisse de 20 kg, au repos, est tirée sur 10 m par une force de 50 N inclinée de $30^\\circ$ au-dessus de l’horizontale ; les frottements valent 20 N.\\\\[2pt]Calculer sa vitesse finale.',
[('1', 'Forces : $\\vec{P}$, $\\vec{R}$ (réaction normale), $\\vec{F}$, $\\vec{f}$.'),
 ('2', '$W(\\vec{F}) = 50\\times10\\times\\cos30^\\circ = 433$ J ; $W(\\vec{f}) = -20\\times10 = -200$ J.'),
 ('2', '$\\vec{P}$ et $\\vec{R}$ sont perpendiculaires au déplacement : travail nul.'),
 ('3', '$\\tfrac12 m v_B^2 - 0 = 433 - 200 = 233$ J.'),
 ('4', '$v_B = \\sqrt{\\dfrac{2\\times233}{20}} = 4{,}8~\\mathrm{m\\cdot s^{-1}}$.')],
'\\textbf{À retenir :} seule la composante de la force \\textbf{dans le sens du déplacement} travaille.'),
pieges=['Oublier le $\\cos\\alpha$.',
 'Donner un travail positif aux frottements.',
 'Utiliser la distance parcourue au lieu du dénivelé pour le poids.'])

F[(12, 2)] = dict(chap='Chapitre 12 · Combustion et énergie chimique',
titre='Comment estimer une énergie de réaction avec les énergies de liaison ?',
etapes=[
('Écrire l’équation ajustée', 'Toutes les espèces à l’état gazeux.'),
('Dessiner les molécules', 'Formules développées : on compte chaque liaison (simple, double…).'),
('Liaisons rompues', 'Dans les réactifs : $\\sum E(\\text{liaisons rompues})$ (énergie reçue).'),
('Liaisons formées', 'Dans les produits : $\\sum E(\\text{liaisons formées})$ (énergie libérée).'),
('Calculer', '$E_r = \\sum E(\\text{rompues}) - \\sum E(\\text{formées})$, en $\\mathrm{kJ\\cdot mol^{-1}}$.'),
('CHOIX', 'Quel est le signe de $E_r$ ?', [
  ('$E_r < 0$', 'réaction exothermique', 'énergie libérée (combustion)'),
  ('$E_r > 0$', 'réaction endothermique', 'énergie reçue')]),
],
exemple=('Estimer l’énergie molaire de combustion du méthane : $\\ce{CH4 + 2 O2 -> CO2 + 2 H2O}$.\\\\[2pt]{\\small $E$ ($\\mathrm{kJ\\cdot mol^{-1}}$) : C–H 415 ; O=O 498 ; C=O 804 ; O–H 463.}',
[('2', '$\\ce{CH4}$ : 4 C–H ; $\\ce{O2}$ : 1 O=O ; $\\ce{CO2}$ : 2 C=O ; $\\ce{H2O}$ : 2 O–H.'),
 ('3', 'Rompues : $4\\times415 + 2\\times498 = 2\\,656~\\mathrm{kJ\\cdot mol^{-1}}$.'),
 ('4', 'Formées : $2\\times804 + 2\\times2\\times463 = 3\\,460~\\mathrm{kJ\\cdot mol^{-1}}$.'),
 ('5', '$E_r = 2\\,656 - 3\\,460 = -804~\\mathrm{kJ\\cdot mol^{-1}}$.'),
 ('5', '$E_r < 0$ : la combustion est exothermique (valeur tabulée : environ $-802~\\mathrm{kJ\\cdot mol^{-1}}$).')],
'\\textbf{À retenir :} c’est une estimation : les énergies de liaison sont des valeurs moyennes.'),
pieges=['Oublier les coefficients stœchiométriques ($2\\,\\ce{O2}$, $2\\,\\ce{H2O}$).',
 'Inverser rompues et formées.',
 'Compter une double liaison comme une simple.'])

F[(14, 2)] = dict(chap='Chapitre 14 · Synthèse organique',
titre='Comment identifier un produit par chromatographie sur couche mince ?',
etapes=[
('Préparer la plaque', 'Ligne de dépôt au crayon à 1 cm du bas ; dépôts du produit et des références.'),
('Éluer', 'Plaque dans la cuve, éluant sous la ligne de dépôt, cuve fermée ; on sort la plaque avant que l’éluant atteigne le haut et on marque le front.'),
('Révéler', 'Sous lampe UV ou au diiode ; on entoure les taches.'),
('Calculer les rapports frontaux', '$R_f = \\dfrac{h}{H}$ ($h$ : distance parcourue par l’espèce, $H$ : par l’éluant).'),
('CHOIX', 'Combien de taches pour le produit ?', [
  ('une seule', 'produit pur', 'on l’identifie à la référence de même $R_f$'),
  ('plusieurs', 'produit impur', 'chaque tache est une espèce')]),
('Vérifier', 'Même éluant et même plaque pour comparer des $R_f$.'),
],
exemple=('On fait une CCM de l’aspirine synthétisée, d’aspirine pure et d’acide salicylique (réactif). L’éluant a parcouru 8,0 cm. Le produit donne deux taches, à 4,4 cm et 2,0 cm ; l’aspirine pure monte à 4,4 cm et l’acide salicylique à 2,0 cm.\\\\[2pt]Conclure.',
[('4', 'Aspirine : $R_f = \\dfrac{4{,}4}{8{,}0} = 0{,}55$ ; acide salicylique : $R_f = \\dfrac{2{,}0}{8{,}0} = 0{,}25$.'),
 ('4', 'Les taches du produit ont les mêmes $R_f$ que les deux références.'),
 ('4', 'Le produit contient de l’aspirine et de l’acide salicylique : il est \\textbf{impur}.'),
 ('5', 'Il faut le purifier (recristallisation).')],
'\\textbf{À retenir :} une CCM permet à la fois d’\\textbf{identifier} et de vérifier la \\textbf{pureté}.'),
pieges=['Tracer la ligne de dépôt au stylo (l’encre migre).',
 'Mettre l’éluant au-dessus de la ligne de dépôt.',
 'Mesurer $h$ depuis le bas de la plaque au lieu de la ligne de dépôt.'])

F[(15, 2)] = dict(chap='Chapitre 15 · Interactions et champs',
titre='Comment caractériser un champ électrique ou de gravitation ?',
etapes=[
('CHOIX', 'Quel champ ?', [
  ('électrique, créé par des charges', 'force sur une charge $q$', '$\\vec{F} = q\\,\\vec{E}$'),
  ('de gravitation, créé par une masse', 'force sur une masse $m$', '$\\vec{F} = m\\,\\vec{g}$')]),
('Représenter le champ', 'Lignes de champ : tangentes au vecteur champ en chaque point. Entre deux plaques chargées, champ \\textbf{uniforme}, de la plaque $+$ vers la plaque $-$.'),
('Calculer la valeur', 'Condensateur plan : $E = \\dfrac{U}{d}$ (en $\\mathrm{V\\cdot m^{-1}}$). Astre : $g = G\\,\\dfrac{M}{d^2}$ (en $\\mathrm{N\\cdot kg^{-1}}$), $d$ mesurée depuis le centre.'),
('Orienter la force', '$q > 0$ : $\\vec{F}$ dans le sens de $\\vec{E}$ ; $q < 0$ : sens opposé. La gravitation attire toujours vers l’astre.'),
('Calculer la force', 'Avec la valeur du champ et la charge ou la masse.'),
('Vérifier', 'À la surface de la Terre, $g \\approx 9{,}8~\\mathrm{N\\cdot kg^{-1}}$.'),
],
exemple=('\\textbf{a.} Calculer $g$ à la surface de la Terre et à 400 km d’altitude.\\\\[2pt]\\textbf{b.} Deux plaques distantes de 4,0 cm sont soumises à 2\\,000 V : calculer $E$.\\\\[2pt]{\\small $G = 6{,}67\\times10^{-11}$ SI ; $M_T = 5{,}97\\times10^{24}$ kg ; $R_T = 6\\,371$ km.}',
[('3', '\\textbf{a.} $g_0 = 6{,}67\\times10^{-11}\\times\\dfrac{5{,}97\\times10^{24}}{(6{,}371\\times10^{6})^2} = 9{,}81~\\mathrm{N\\cdot kg^{-1}}$.'),
 ('3', 'À 400 km : $d = 6{,}771\\times10^{6}$ m, $g = 8{,}69~\\mathrm{N\\cdot kg^{-1}}$.'),
 ('3', '\\textbf{b.} $E = \\dfrac{2\\,000}{0{,}040} = 5{,}0\\times10^{4}~\\mathrm{V\\cdot m^{-1}}$.'),
 ('6', 'Dans la Station spatiale, $g$ n’est pas nul : les astronautes « flottent » car ils sont en chute libre permanente.')],
'\\textbf{À retenir :} le champ est une propriété de l’espace ; la force n’existe que si on y place une charge ou une masse.'),
pieges=['Prendre l’altitude au lieu de la distance au centre.',
 'Laisser $d$ en cm dans $E = \\dfrac{U}{d}$.',
 'Oublier que la force sur un électron est opposée au champ.'])

F[(16, 1)] = dict(chap='Chapitre 16 · Énergie électrique',
titre='Comment exploiter la charge électrique et un générateur réel ?',
etapes=[
('Relier intensité et charge', '$I = \\dfrac{Q}{\\Delta t}$ ; $Q = N\\times e$ avec $e = 1{,}6\\times10^{-19}$ C.'),
('Modéliser le générateur', 'Générateur réel : $U_{PN} = E - r\\times I$ ($E$ : tension à vide, $r$ : résistance interne).'),
('CHOIX', 'Que cherche-t-on ?', [
  ('une quantité d’électrons', 'charge', '$N = \\dfrac{I\\times\\Delta t}{e}$'),
  ('la tension aux bornes', 'caractéristique', '$U_{PN} = E - r\\,I$')]),
('Faire le bilan de puissance', 'Puissance fournie au circuit $U_{PN}\\times I$ ; puissance perdue dans le générateur $r\\times I^2$.'),
('Calculer', 'Unités : A, s, C, V, $\\Omega$, W.'),
('Vérifier', '$U_{PN} < E$ dès qu’un courant circule.'),
],
exemple=('Une batterie ($E = 12{,}0$ V, $r = 0{,}20~\\Omega$) débite $I = 5{,}0$ A pendant 1 min.\\\\[2pt]Calculer la tension à ses bornes, la charge débitée, le nombre d’électrons et les puissances.',
[('2', '$U_{PN} = 12{,}0 - 0{,}20\\times5{,}0 = 11{,}0$ V.'),
 ('1', '$Q = 5{,}0\\times60 = 3{,}0\\times10^{2}$ C ; $N = \\dfrac{300}{1{,}6\\times10^{-19}} = 1{,}9\\times10^{21}$ électrons.'),
 ('4', 'Puissance fournie au circuit : $11{,}0\\times5{,}0 = 55$ W ; perdue dans la batterie : $0{,}20\\times5{,}0^2 = 5{,}0$ W.'),
 ('6', '$55 + 5{,}0 = 60~\\mathrm{W} = E\\times I$ : bilan cohérent.')],
'\\textbf{À retenir :} plus le courant est grand, plus la tension d’un générateur réel chute.'),
pieges=['Laisser $\\Delta t$ en minutes.',
 'Confondre $E$ (tension à vide) et $U_{PN}$.',
 'Oublier le carré dans $r\\times I^2$.'])

_R = {(5, 1): '23324', (9, 1): '2345', (15, 2): '2225', (16, 1): '2135'}
for _k, _r in _R.items():
    _e = F[_k]['exemple']
    assert len(_r) == len(_e[1]), _k
    F[_k]['exemple'] = (_e[0], [(a, t) for a, (_, t) in zip(_r, _e[1])], _e[2])
