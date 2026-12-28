# Fiches méthode — Première spécialité (notations des cours de M. Lavielle : \vec, unités avec ·)
VEC = 'vec'
F = {}
U = lambda u: r'~\mathrm{%s}' % u

F[1] = dict(n=1, chap='Chapitre 1 · La mole',
titre='Comment calculer une quantité de matière ?',
etapes=[
('Repérer la donnée de l’énoncé', 'Une masse, un volume de liquide, un volume de solution, un nombre d’entités ? On note la grandeur avec son unité.'),
('CHOIX', 'Que connaît-on ?', [
  ('la masse $m$ d’un solide', '$n = \\dfrac{m}{M}$', '$M$ en $\\mathrm{g\\cdot mol^{-1}}$'),
  ('le volume $V$ d’un liquide pur', '$m = \\rho\\times V$', 'puis $n = \\dfrac{m}{M}$'),
  ('une solution de concentration $C$', '$n = C\\times V$', '$V$ en L')]),
('Calculer la masse molaire', '$M$ est la \\textbf{somme} des masses molaires atomiques : $M(\\ce{H2O}) = 2\\times1{,}0 + 16{,}0 = 18{,}0~\\mathrm{g\\cdot mol^{-1}}$.'),
('Appliquer la relation choisie', 'On écrit la formule littérale, puis l’application numérique avec les unités cohérentes.'),
('Passer au nombre d’entités si besoin', '$N = n\\times N_A$ avec $N_A = 6{,}02\\times10^{23}~\\mathrm{mol^{-1}}$.'),
('Vérifier', '$n$ en mol, autant de chiffres significatifs que la donnée la moins précise.'),
],
exemple=('Un morceau de sucre (saccharose $\\ce{C12H22O11}$) a une masse $m = 5{,}0$ g. On le dissout dans de l’eau pour obtenir $V = 250{,}0$ mL de solution.\\\\[2pt]\\textbf{a.} Quantité de saccharose. \\quad \\textbf{b.} Concentration $C$ de la solution. \\quad \\textbf{c.} Nombre de molécules.\\\\[2pt]{\\small $M(\\ce{C}) = 12{,}0$ ; $M(\\ce{H}) = 1{,}0$ ; $M(\\ce{O}) = 16{,}0~\\mathrm{g\\cdot mol^{-1}}$.}',
[('1', 'On connaît la masse d’un solide : $n = \\dfrac{m}{M}$.'),
 ('2', '$M = 12\\times12{,}0 + 22\\times1{,}0 + 11\\times16{,}0 = 342~\\mathrm{g\\cdot mol^{-1}}$.'),
 ('3', '\\textbf{a.} $n = \\dfrac{5{,}0}{342} = 1{,}5\\times10^{-2}$ mol.'),
 ('3', '\\textbf{b.} $C = \\dfrac{n}{V} = \\dfrac{1{,}46\\times10^{-2}}{0{,}2500} = 5{,}8\\times10^{-2}~\\mathrm{mol\\cdot L^{-1}}$.'),
 ('4', '\\textbf{c.} $N = n\\times N_A = 1{,}46\\times10^{-2}\\times6{,}02\\times10^{23} = 8{,}8\\times10^{21}$ molécules.')],
'\\textbf{À retenir :} on garde les valeurs intermédiaires non arrondies dans la calculatrice ; on arrondit seulement le résultat final.'),
pieges=['Laisser $V$ en mL dans $n = C\\times V$ : il faut des litres.',
 'Utiliser $n = \\dfrac{m}{M}$ avec le volume d’un liquide : il faut d’abord $m = \\rho\\times V$.',
 'Oublier un indice dans le calcul de $M$ ($\\ce{H22}$ compte 22 fois).'])

F[2] = dict(n=2, chap='Chapitre 2 · Tableau d’avancement et dosage par étalonnage',
titre='Comment trouver le réactif limitant et l’état final ?',
etapes=[
('Écrire l’équation ajustée', 'Conservation des éléments et des charges ; on note les coefficients stœchiométriques $a$, $b$, $c$, $d$.'),
('Remplir le tableau d’avancement', 'État initial : $n_0$ ; en cours : réactif $n_0 - a\\,x$, produit $0 + c\\,x$ ; état final avec $x_{max}$.'),
('CHOIX', 'Comment sont les réactifs ?', [
  ('$\\dfrac{n_0(A)}{a} = \\dfrac{n_0(B)}{b}$', 'mélange stœchiométrique', 'tous épuisés en même temps'),
  ('rapports différents', 'le plus petit rapport', 'donne le réactif limitant et $x_{max}$')]),
('Calculer $x_{max}$', 'On résout $n_0 - a\\,x = 0$ pour chaque réactif : $x_{max}$ est la \\textbf{plus petite} valeur.'),
('Compléter l’état final', 'On remplace $x$ par $x_{max}$ dans chaque case : le réactif limitant est à 0 mol.'),
('Vérifier', 'Aucune quantité négative ; les unités sont des mol.'),
],
exemple=('On brûle $n_0(\\ce{CH4}) = 0{,}30$ mol de méthane avec $n_0(\\ce{O2}) = 0{,}50$ mol de dioxygène :\\\\ $\\ce{CH4 + 2 O2 -> CO2 + 2 H2O}$.\\\\[2pt]Déterminer le réactif limitant et la composition de l’état final.',
[('1', 'Équation ajustée : C, H, O conservés.'),
 ('2', 'En cours : $0{,}30 - x$ ; $0{,}50 - 2x$ ; $x$ ; $2x$.'),
 ('3', '$0{,}30 - x = 0$ donne $x = 0{,}30$ mol ; $0{,}50 - 2x = 0$ donne $x = 0{,}25$ mol.'),
 ('3', '$x_{max} = 0{,}25$ mol : le dioxygène est le réactif limitant.'),
 ('4', 'État final : $n(\\ce{CH4}) = 0{,}05$ mol ; $n(\\ce{O2}) = 0$ ; $n(\\ce{CO2}) = 0{,}25$ mol ; $n(\\ce{H2O}) = 0{,}50$ mol.'),
 ('5', 'Toutes les quantités sont positives : cohérent.')],
'\\textbf{À retenir :} le réactif limitant n’est pas forcément celui qu’on a en plus petite quantité : on compare $\\dfrac{n_0}{\\text{coefficient}}$.'),
pieges=['Oublier le coefficient devant $x$ : pour $\\ce{2 O2}$, on écrit $0{,}50 - 2x$.',
 'Prendre la plus grande valeur de $x$ : on obtiendrait une quantité négative.',
 'Mettre des produits à l’état initial alors qu’il n’y en a pas.'])

F[3] = dict(n=3, chap='Chapitre 3 · Oxydoréduction et titrage',
titre='Comment exploiter un titrage colorimétrique ?',
etapes=[
('Repérer les couples Ox/Red', 'L’oxydant \\textbf{capte} des électrons, le réducteur en \\textbf{cède}.'),
('Écrire les demi-équations', '$\\mathrm{Ox} + n\\,e^- = \\mathrm{Red}$ : ajuster O avec $\\ce{H2O}$, H avec $\\ce{H+}$, puis les charges avec $e^-$.'),
('Écrire l’équation du titrage', 'On multiplie pour avoir le même nombre d’électrons, on additionne : plus aucun $e^-$.'),
('Repérer l’équivalence', 'Changement de couleur \\textbf{persistant} : on lit $V_E$ à la burette.'),
('Écrire la relation à l’équivalence', 'Pour $a\\,A + b\\,B \\rightarrow \\dots$ : \\quad $\\dfrac{C_A\\times V_A}{a} = \\dfrac{C_B\\times V_E}{b}$.'),
('Calculer et vérifier', 'On isole l’inconnue ; on vérifie l’ordre de grandeur et l’unité.'),
],
exemple=('On titre $V_A = 10{,}0$ mL d’une solution d’ions fer(II) $\\ce{Fe^2+}$ par une solution de permanganate de potassium à $C_B = 2{,}00\\times10^{-2}~\\mathrm{mol\\cdot L^{-1}}$. La solution reste violette à partir de $V_E = 12{,}5$ mL.\\\\[2pt]Déterminer la concentration $C_A$ en ions fer(II).',
[('1', 'Couples : $\\ce{MnO4-}/\\ce{Mn^2+}$ et $\\ce{Fe^3+}/\\ce{Fe^2+}$.'),
 ('2', '$\\ce{MnO4- + 8 H+ + 5 e- = Mn^2+ + 4 H2O}$ \\quad et \\quad $\\ce{Fe^2+ = Fe^3+ + e-}$ \\;($\\times 5$)'),
 ('3', '$\\ce{MnO4- + 5 Fe^2+ + 8 H+ -> Mn^2+ + 5 Fe^3+ + 4 H2O}$'),
 ('5', '$\\dfrac{C_A\\times V_A}{5} = \\dfrac{C_B\\times V_E}{1}$ \\; donc \\; $C_A = \\dfrac{5\\times C_B\\times V_E}{V_A}$.'),
 ('6', '$C_A = \\dfrac{5\\times2{,}00\\times10^{-2}\\times12{,}5}{10{,}0} = 0{,}125~\\mathrm{mol\\cdot L^{-1}}$.')],
'\\textbf{À retenir :} à l’équivalence, les réactifs ont été introduits dans les proportions stœchiométriques ; avant, le réactif titrant est limitant, après, il est en excès.'),
pieges=['Oublier les coefficients dans la relation à l’équivalence (ici le 5).',
 'Intervertir $V_A$ (prélevé à la pipette jaugée) et $V_E$ (lu à la burette).',
 'Garder des électrons dans l’équation du titrage.'])

F[4] = dict(n=4, chap='Chapitre 4 · Vision et couleurs',
titre='Comment prévoir la couleur perçue ?',
etapes=[
('Décomposer la lumière reçue', 'En rouge (R), vert (V) et bleu (B) : blanc = R + V + B ; jaune = R + V ; cyan = V + B ; magenta = R + B.'),
('SCHEMA', r'''\begin{tikzpicture}[scale=0.95]
\draw[line width=0.8pt] (0,0) circle (1.25);
\foreach \a/\t in {90/Rouge,30/Magenta,-30/Bleu,-90/Cyan,-150/Vert,150/Jaune} {\fill (\a:1.25) circle (2.2pt); \node[font=\small] at (\a:1.85) {\t};}
\draw[<->,dashed] (90:1.1) -- (-90:1.1); \draw[<->,dashed] (30:1.1) -- (-150:1.1); \draw[<->,dashed] (-30:1.1) -- (150:1.1);
\end{tikzpicture}''', 'Cercle chromatique : deux couleurs diamétralement opposées sont complémentaires.'),
('CHOIX', 'Que regarde-t-on ?', [
  ('des lumières qui se superposent', 'synthèse additive', 'on \\textbf{ajoute} les couleurs'),
  ('un objet ou un filtre éclairé', 'synthèse soustractive', 'on \\textbf{retire} les couleurs absorbées')]),
('Retirer ce qui est absorbé', 'Un objet absorbe la couleur complémentaire de la sienne et \\textbf{diffuse} le reste ; un filtre \\textbf{transmet} sa couleur.'),
('Conclure', 'Couleur perçue = ce qui reste. S’il ne reste rien : noir.'),
],
exemple=('Une banane paraît jaune en lumière blanche.\\\\[2pt]Quelle est sa couleur quand on l’éclaire en lumière \\textbf{a.} rouge ? \\quad \\textbf{b.} bleue ? \\quad \\textbf{c.} cyan ?',
[('1', 'Jaune = R + V : la banane diffuse R et V, elle absorbe le bleu (complémentaire du jaune).'),
 ('2', '\\textbf{a.} Lumière rouge : R est diffusé : la banane paraît \\textbf{rouge}.'),
 ('2', '\\textbf{b.} Lumière bleue : B est absorbé, il ne reste rien : elle paraît \\textbf{noire}.'),
 ('3', '\\textbf{c.} Cyan = V + B : B est absorbé, V est diffusé : elle paraît \\textbf{verte}.')],
'\\textbf{À retenir :} un objet ne peut diffuser que des couleurs \\textbf{présentes} dans la lumière qui l’éclaire.'),
pieges=['Mélanger additive (lumières) et soustractive (pigments, filtres).',
 'Penser qu’un objet « crée » sa couleur : il ne fait que diffuser une partie de la lumière reçue.',
 'Deux filtres en série : la lumière doit traverser les deux (jaune puis cyan : seul le vert passe).'])

F[5] = dict(n=5, pt=11, chap='Chapitre 5 · Modèle ondulatoire et particulaire de la lumière',
titre='Comment exploiter un diagramme de niveaux d’énergie ?',
etapes=[
('Lire les niveaux', 'Les énergies $E_n$ sont négatives (en eV) ; l’état fondamental est le plus bas.'),
('SCHEMA', r'''\begin{tikzpicture}[x=1cm,y=1.05cm]
\foreach \y/\t in {0/{$E_1=-13{,}6$ eV},2.2/{$E_2=-3{,}40$ eV},2.9/{$E_3=-1{,}51$ eV},3.6/{$E_\infty=0$}} {\draw[line width=0.9pt] (0,\y) -- (3.4,\y); \node[right,font=\small] at (3.5,\y) {\t};}
\draw[->,line width=1.2pt] (1.2,2.9) -- (1.2,2.2); \draw[->,dashed,line width=0.9pt] (1.05,2.55) -- (-0.9,2.55) node[left,font=\footnotesize]{photon émis};
\draw[->,line width=1.2pt] (2.4,0) -- (2.4,2.2); \node[right,font=\footnotesize] at (2.4,1.1) {absorption};
\end{tikzpicture}''', 'Une transition entre deux niveaux échange un photon d’énergie $\\Delta E$.'),
('Calculer l’écart d’énergie', '$\\Delta E = |E_f - E_i|$, converti en joules : $1~\\mathrm{eV} = 1{,}60\\times10^{-19}$ J.'),
('CHOIX', 'Dans quel sens se fait la transition ?', [
  ('vers un niveau plus haut', 'absorption', 'un photon est absorbé'),
  ('vers un niveau plus bas', 'émission', 'un photon est émis')]),
('Relier à la lumière', '$\\Delta E = h\\,\\nu = \\dfrac{h\\,c}{\\lambda}$ \\; donc \\; $\\lambda = \\dfrac{h\\,c}{\\Delta E}$.'),
('Vérifier', 'Visible : de 400 nm à 800 nm environ ; plus $\\Delta E$ est grand, plus $\\lambda$ est petite.'),
],
exemple=('L’atome d’hydrogène passe du niveau $E_3 = -1{,}51$ eV au niveau $E_2 = -3{,}40$ eV.\\\\[2pt]\\textbf{a.} S’agit-il d’une absorption ou d’une émission ? \\quad \\textbf{b.} Calculer la longueur d’onde du photon. Est-il visible ?\\\\[2pt]{\\small $h = 6{,}63\\times10^{-34}$ J$\\cdot$s ; $c = 3{,}00\\times10^{8}~\\mathrm{m\\cdot s^{-1}}$.}',
[('1', 'Le niveau de départ est $E_3$, celui d’arrivée $E_2$, plus bas.'),
 ('2', '$\\Delta E = |{-3{,}40} - (-1{,}51)| = 1{,}89$ eV $= 1{,}89\\times1{,}60\\times10^{-19} = 3{,}02\\times10^{-19}$ J.'),
 ('2', '\\textbf{a.} L’atome descend : c’est une \\textbf{émission}.'),
 ('3', '\\textbf{b.} $\\lambda = \\dfrac{6{,}63\\times10^{-34}\\times3{,}00\\times10^{8}}{3{,}02\\times10^{-19}} = 6{,}58\\times10^{-7}$ m $= 658$ nm.'),
 ('4', 'Entre 400 et 800 nm : photon visible, de couleur rouge.')],
'\\textbf{À retenir :} un atome n’absorbe ou n’émet que des photons dont l’énergie correspond \\textbf{exactement} à un écart entre deux de ses niveaux.'),
pieges=['Garder $\\Delta E$ en eV dans $\\lambda = \\dfrac{h\\,c}{\\Delta E}$ : il faut des joules.',
 'Obtenir une énergie négative : on prend la valeur absolue de l’écart.',
 'Donner $\\lambda$ en m sans la convertir en nm pour juger si elle est visible.'])

F[6] = dict(n=6, chap='Chapitre 6 · Lentilles minces', pt=11,
titre='Comment trouver la position et la taille d’une image ?',
etapes=[
('Faire un schéma orienté', 'Axe optique orienté dans le sens de la lumière, lentille en $O$, foyers $F$ et $F’$ avec $\\overline{OF’} = f’$.'),
('SCHEMA', r'''\begin{tikzpicture}[x=0.15cm,y=0.42cm,>=Stealth]
\draw[->] (-34,0) -- (20,0);
\draw[<->,line width=1.1pt] (0,-2.6) -- (0,2.9); \node[above] at (0,2.9){\footnotesize $L$};
\foreach \x/\t in {-10/F,10/F'} {\draw (\x,-0.2) -- (\x,0.2); \node[below,font=\footnotesize] at (\x,-0.1){$\t$};}
\node[below left,font=\footnotesize] at (0,0){$O$};
\draw[->,line width=1.2pt] (-30,0) -- (-30,2) node[above]{\footnotesize $B$}; \node[below,font=\footnotesize] at (-30,0){$A$};
\draw[->,line width=1.2pt] (15,0) -- (15,-1) node[below]{\footnotesize $B'$}; \node[above,font=\footnotesize] at (15,0){$A'$};
\draw[line width=0.6pt] (-30,2) -- (0,2) -- (15,-1); \draw[line width=0.6pt] (-30,2) -- (15,-1);
\end{tikzpicture}''', 'Deux rayons issus de $B$ suffisent : celui qui passe par $O$ n’est pas dévié, celui parallèle à l’axe ressort par $F’$.'),
('Construire l’image', 'L’image $B’$ est à l’intersection des rayons émergents ; $A’$ est sur l’axe, à la verticale de $B’$.'),
('CHOIX', 'Que cherche-t-on ?', [
  ('la position de l’image', 'relation de conjugaison', '$\\dfrac{1}{\\overline{OA’}} - \\dfrac{1}{\\overline{OA}} = \\dfrac{1}{f’}$'),
  ('la taille ou le sens de l’image', 'grandissement', '$\\gamma = \\dfrac{\\overline{A’B’}}{\\overline{AB}} = \\dfrac{\\overline{OA’}}{\\overline{OA}}$')]),
('Appliquer avec les signes', 'Objet réel avant la lentille : $\\overline{OA} < 0$. Toutes les distances dans la même unité.'),
('Interpréter', '$\\overline{OA’} > 0$ : image réelle ; $\\gamma < 0$ : image renversée ; $|\\gamma| < 1$ : plus petite. On compare au schéma.'),
],
exemple=('Un objet $AB$ de 2,0 cm est placé à $\\overline{OA} = -30{,}0$ cm d’une lentille convergente de distance focale $f’ = 10{,}0$ cm.\\\\[2pt]Déterminer la position et la taille de l’image.',
[('1', 'Schéma ci-contre (échelle : 1 carreau pour 5 cm).'),
 ('3', '$\\dfrac{1}{\\overline{OA’}} = \\dfrac{1}{f’} + \\dfrac{1}{\\overline{OA}} = \\dfrac{1}{10{,}0} + \\dfrac{1}{-30{,}0} = \\dfrac{2}{30{,}0}$ \\; donc \\; $\\overline{OA’} = 15{,}0$ cm.'),
 ('3', '$\\gamma = \\dfrac{15{,}0}{-30{,}0} = -0{,}50$ \\; donc \\; $\\overline{A’B’} = \\gamma\\times\\overline{AB} = -1{,}0$ cm.'),
 ('4', 'Image réelle, à 15,0 cm après la lentille, renversée et deux fois plus petite : comme sur le schéma.')],
'\\textbf{À retenir :} la construction et le calcul doivent donner le même résultat ; c’est la meilleure vérification.'),
pieges=['Oublier le signe moins de $\\overline{OA}$ pour un objet placé avant la lentille.',
 'Inverser $F$ et $F’$ : $F’$ est \\textbf{après} la lentille pour une lentille convergente.',
 'Mélanger cm et m entre $f’$ et $\\overline{OA}$.'])

F[7] = dict(n=7, chap='Chapitre 7 · Structure et polarité des molécules',
titre='Comment savoir si une molécule est polaire ?',
etapes=[
('Établir le schéma de Lewis', 'Électrons de valence, règles du duet et de l’octet ; chaque doublet (liant ou non liant) est noté par un tiret.'),
('Prévoir la géométrie', 'Les doublets autour de l’atome central se repoussent : 4 doublets dont 0, 1 ou 2 non liants donnent une géométrie tétraédrique, pyramidale ou coudée ; 2 groupes sans doublet non liant : linéaire.'),
('Repérer les liaisons polarisées', '$\\Delta\\chi \\geq 0{,}4$ : liaison polarisée ; l’atome le plus électronégatif porte $\\delta^-$, l’autre $\\delta^+$.'),
('Placer les centres des charges partielles', 'On cherche le centre géométrique des charges $\\delta^+$ et celui des charges $\\delta^-$.'),
('CHOIX', 'Les deux centres sont-ils confondus ?', [
  ('oui (molécule symétrique)', 'molécule apolaire', 'ex. : $\\ce{CO2}$, $\\ce{CH4}$'),
  ('non', 'molécule polaire', 'ex. : $\\ce{H2O}$, $\\ce{NH3}$')]),
('Exploiter', 'Une espèce polaire se dissout bien dans un solvant polaire (l’eau) ; une espèce apolaire dans un solvant apolaire.'),
],
exemple=('Comparer la polarité des molécules d’eau $\\ce{H2O}$ et de dioxyde de carbone $\\ce{CO2}$.\\\\[2pt]{\\small $\\chi(\\ce{H}) = 2{,}20$ ; $\\chi(\\ce{C}) = 2{,}55$ ; $\\chi(\\ce{O}) = 3{,}44$.}',
[('1', '$\\ce{H2O}$ : O lié à deux H, avec deux doublets non liants. $\\ce{CO2}$ : C lié à deux O par des doubles liaisons, aucun doublet non liant sur C.'),
 ('2', '$\\ce{H2O}$ : 4 doublets dont 2 non liants : molécule \\textbf{coudée}. $\\ce{CO2}$ : molécule \\textbf{linéaire}.'),
 ('3', 'O–H : $\\Delta\\chi = 1{,}24$ ; C=O : $\\Delta\\chi = 0{,}89$ : toutes les liaisons sont polarisées, $\\delta^-$ sur O.'),
 ('4', '$\\ce{H2O}$ : $\\delta^+$ entre les deux H, $\\delta^-$ sur O : centres distincts. $\\ce{CO2}$ : les deux centres sont sur C.'),
 ('4', '$\\ce{H2O}$ est \\textbf{polaire} ; $\\ce{CO2}$ est \\textbf{apolaire}.')],
'\\textbf{À retenir :} une molécule peut avoir des liaisons polarisées et être apolaire : c’est la \\textbf{géométrie} qui décide.'),
pieges=['Conclure à partir des liaisons seules, sans regarder la géométrie.',
 'Oublier les doublets non liants, qui changent la géométrie (l’eau n’est pas linéaire).',
 'Placer $\\delta^+$ sur l’atome le plus électronégatif.'])

F[8] = dict(n=8, chap='Chapitre 8 · Composés organiques',
titre='Comment nommer une molécule et identifier ses groupes ?',
etapes=[
('Repérer le groupe caractéristique', 'Hydroxyle –OH : alcool (-ol) ; carbonyle C=O en bout de chaîne : aldéhyde (-al), dans la chaîne : cétone (-one) ; carboxyle –COOH : acide (-oïque).'),
('Trouver la chaîne principale', 'La plus longue chaîne carbonée \\textbf{contenant} le groupe : 1 C méth-, 2 éth-, 3 prop-, 4 but-, 5 pent-, 6 hex-.'),
('Numéroter', 'On numérote pour que le carbone du groupe caractéristique ait le \\textbf{plus petit indice}.'),
('Nommer les ramifications', 'Méthyl, éthyl… précédés de leur numéro, avant le nom de la chaîne.'),
('CHOIX', 'Comment confirmer le groupe ?', [
  ('bande large vers $3\\,300~\\mathrm{cm^{-1}}$', 'liaison O–H', 'alcool (acide : bande très large, 2\\,500 à 3\\,200)'),
  ('bande fine et forte vers $1\\,700~\\mathrm{cm^{-1}}$', 'liaison C=O', 'aldéhyde, cétone ou acide')]),
('Vérifier', 'On relit le nom : il doit permettre de redessiner une seule molécule.'),
],
exemple=('On donne la molécule $\\ce{CH3-CH(OH)-CH2-CH3}$ et son spectre IR : une bande large vers $3\\,350~\\mathrm{cm^{-1}}$, aucune bande vers $1\\,700~\\mathrm{cm^{-1}}$.\\\\[2pt]\\textbf{a.} Nommer la molécule. \\quad \\textbf{b.} Le spectre est-il cohérent ?',
[('1', 'Groupe –OH sur un carbone de la chaîne : famille des \\textbf{alcools}, suffixe -ol.'),
 ('2', 'Chaîne principale de 4 C : but-.'),
 ('3', 'De gauche à droite, –OH est sur le C2 (de droite à gauche, sur le C3) : on garde 2.'),
 ('4', 'Aucune ramification : \\textbf{butan-2-ol}.'),
 ('5', '\\textbf{b.} Bande large vers $3\\,350~\\mathrm{cm^{-1}}$ : O–H ; pas de C=O : cohérent avec un alcool.')],
'\\textbf{À retenir :} le nom se lit dans l’ordre : ramifications, chaîne, position et suffixe du groupe.'),
pieges=['Choisir une chaîne plus longue qui ne contient pas le groupe caractéristique.',
 'Numéroter dans le mauvais sens (indice trop grand).',
 'Confondre la bande O–H d’un alcool (large) et celle d’un acide (très large, avec C=O).'])

F[9] = dict(n=9, chap='Chapitre 9 · Ondes mécaniques',
titre='Comment exploiter le retard et la longueur d’onde ?',
etapes=[
('Identifier l’onde', 'Onde mécanique : perturbation d’un milieu matériel, sans transport de matière ; on note sa célérité $v$.'),
('CHOIX', 'Que connaît-on ?', [
  ('deux points $\\mathrm{M_1}$ et $\\mathrm{M_2}$ et le retard $\\tau$', 'célérité', '$v = \\dfrac{\\mathrm{M_1M_2}}{\\tau} = \\dfrac{d}{\\tau}$'),
  ('une onde périodique (période $T$, fréquence $f$)', 'longueur d’onde', '$\\lambda = v\\times T = \\dfrac{v}{f}$')]),
('Mesurer avec précision', 'Sur un graphe, on mesure plusieurs périodes (ou plusieurs $\\lambda$) puis on divise.'),
('Convertir', 'Distances en m, durées en s, fréquences en Hz ($1~\\mathrm{kHz} = 10^3$ Hz).'),
('Calculer', 'Formule littérale, puis application numérique.'),
('Vérifier', 'Son dans l’air : environ $340~\\mathrm{m\\cdot s^{-1}}$ ; la fréquence ne change pas d’un milieu à l’autre.'),
],
exemple=('Un émetteur d’ultrasons de fréquence $f = 40{,}0$ kHz est placé devant deux récepteurs. En éloignant l’un d’eux, on compte 5 retours en phase sur une distance de 4,25 cm.\\\\[2pt]\\textbf{a.} Calculer $\\lambda$ puis $v$. \\quad \\textbf{b.} Quel est le retard entre deux récepteurs distants de 1,70 m ?',
[('1', 'Onde ultrasonore : onde mécanique périodique dans l’air.'),
 ('2', '5 longueurs d’onde sur 4,25 cm : $\\lambda = \\dfrac{4{,}25}{5} = 0{,}850$ cm $= 8{,}50\\times10^{-3}$ m.'),
 ('4', '\\textbf{a.} $v = \\lambda\\times f = 8{,}50\\times10^{-3}\\times40{,}0\\times10^{3} = 340~\\mathrm{m\\cdot s^{-1}}$.'),
 ('4', '\\textbf{b.} $\\tau = \\dfrac{d}{v} = \\dfrac{1{,}70}{340} = 5{,}00\\times10^{-3}$ s $= 5{,}00$ ms.'),
 ('5', '$340~\\mathrm{m\\cdot s^{-1}}$ : valeur attendue pour le son dans l’air.')],
'\\textbf{À retenir :} $\\lambda$ est une période \\textbf{spatiale} (en m), $T$ une période \\textbf{temporelle} (en s) ; l’onde parcourt $\\lambda$ pendant $T$.'),
pieges=['Mesurer une seule longueur d’onde : l’incertitude est plus grande.',
 'Laisser $f$ en kHz dans $\\lambda = \\dfrac{v}{f}$.',
 'Croire que la matière avance avec l’onde.'])

F[10] = dict(n=10, chap='Chapitre 10 · Mouvement d’un système',
titre='Comment relier la variation de vitesse aux forces ?',
etapes=[
('Définir le système et le référentiel', 'Système modélisé par un point ; référentiel terrestre en général.'),
('Calculer les vitesses', 'Sur la chronophotographie (durée $\\Delta t$ entre deux positions) : $\\vec{v}_i = \\dfrac{\\overrightarrow{\\mathrm{M}_{i-1}\\mathrm{M}_{i+1}}}{2\\,\\Delta t}$, en tenant compte de l’échelle.'),
('Construire $\\Delta\\vec{v}_i$', '$\\Delta\\vec{v}_i = \\vec{v}_{i+1} - \\vec{v}_{i-1}$, tracé à partir de $\\mathrm{M}_i$.'),
('Faire le bilan des forces', 'Poids $\\vec{P} = m\\,\\vec{g}$, réaction du support, frottements, tension d’un fil…'),
('CHOIX', 'Que vaut $\\sum\\vec{F}$ ?', [
  ('$\\sum\\vec{F} = \\vec{0}$ (forces qui se compensent)', 'principe d’inertie', 'repos ou mouvement rectiligne uniforme'),
  ('$\\sum\\vec{F} \\neq \\vec{0}$', 'relation approchée', '$\\sum\\vec{F} = m\\,\\dfrac{\\Delta\\vec{v}}{\\Delta t}$')]),
('Vérifier', '$\\sum\\vec{F}$ et $\\Delta\\vec{v}$ ont même direction et même sens.'),
],
exemple=('Une balle de masse $m = 0{,}20$ kg tombe verticalement. La chronophotographie ($\\Delta t = 40$ ms) donne $v_3 = 1{,}2~\\mathrm{m\\cdot s^{-1}}$ et $v_5 = 2{,}0~\\mathrm{m\\cdot s^{-1}}$, vers le bas.\\\\[2pt]Estimer la somme des forces en $\\mathrm{M_4}$ et la comparer au poids ($g = 9{,}81~\\mathrm{N\\cdot kg^{-1}}$).',
[('1', 'Système : la balle ; référentiel terrestre.'),
 ('3', '$\\Delta v_4 = v_5 - v_3 = 2{,}0 - 1{,}2 = 0{,}8~\\mathrm{m\\cdot s^{-1}}$, vers le bas, pendant $2\\,\\Delta t = 0{,}080$ s.'),
 ('4', 'Mouvement accéléré : $\\sum\\vec{F} \\neq \\vec{0}$.'),
 ('4', '$\\sum F = m\\,\\dfrac{\\Delta v}{\\Delta t} = 0{,}20\\times\\dfrac{0{,}8}{0{,}080} = 2{,}0$ N, vertical, vers le bas.'),
 ('5', '$P = m\\,g = 0{,}20\\times9{,}81 = 1{,}96$ N : $\\sum F \\approx P$, les frottements sont négligeables.')],
'\\textbf{À retenir :} pour une même force, plus la masse est grande, plus la variation de vitesse est petite : c’est l’inertie.'),
pieges=['Oublier l’échelle du document pour calculer les distances réelles.',
 'Prendre $\\Delta t$ au lieu de $2\\,\\Delta t$ quand on utilise $v_{i-1}$ et $v_{i+1}$.',
 'Penser qu’un mouvement circulaire uniforme a $\\Delta\\vec{v} = \\vec{0}$ : la direction change.'])

F[11] = dict(n=11, chap='Chapitre 11 · Énergie mécanique',
titre='Comment utiliser l’énergie mécanique ?',
etapes=[
('Définir le système et deux positions', 'Système, référentiel terrestre, position de départ $A$ et d’arrivée $B$ ; on choisit l’origine des altitudes.'),
('Écrire les énergies', '$E_c = \\dfrac12\\,m\\,v^2$ \\quad $E_{pp} = m\\,g\\,z$ \\quad $E_m = E_c + E_{pp}$.'),
('Faire le bilan des forces', 'Le poids est conservatif ; les frottements ne le sont pas.'),
('CHOIX', 'Les frottements travaillent-ils ?', [
  ('non (chute libre, pendule sans frottement)', '$E_m$ se conserve', '$E_m(A) = E_m(B)$'),
  ('oui', '$E_m$ diminue', '$\\Delta E_m = \\sum W_{AB}(\\vec{F}_{\\text{non conservatives}})$')]),
('Isoler l’inconnue', 'On remplace chaque énergie par son expression, puis on isole $v$, $z$ ou le travail cherché.'),
('Vérifier', 'Énergies en J, $m$ en kg, $v$ en $\\mathrm{m\\cdot s^{-1}}$, $z$ en m ; une énergie perdue est négative.'),
],
exemple=('Une balle de masse $m = 0{,}50$ kg est lâchée sans vitesse d’une hauteur de 5,0 m ($g = 9{,}81~\\mathrm{N\\cdot kg^{-1}}$).\\\\[2pt]\\textbf{a.} Calculer sa vitesse au sol sans frottement. \\quad \\textbf{b.} On mesure en fait $9{,}0~\\mathrm{m\\cdot s^{-1}}$ : calculer le travail des frottements.',
[('1', '$A$ : point de lâcher ($z_A = 5{,}0$ m, $v_A = 0$) ; $B$ : sol ($z_B = 0$).'),
 ('2', '$E_m(A) = m\\,g\\,z_A = 0{,}50\\times9{,}81\\times5{,}0 = 24{,}5$ J.'),
 ('4', '\\textbf{a.} Sans frottement : $\\dfrac12\\,m\\,v_B^2 = m\\,g\\,z_A$ \\; donc \\; $v_B = \\sqrt{2\\,g\\,z_A} = 9{,}9~\\mathrm{m\\cdot s^{-1}}$.'),
 ('4', '\\textbf{b.} $E_m(B) = \\dfrac12\\times0{,}50\\times9{,}0^2 = 20{,}3$ J.'),
 ('5', '$W(\\vec{f}) = \\Delta E_m = 20{,}3 - 24{,}5 = -4{,}2$ J : négatif, les frottements sont résistants.')],
'\\textbf{À retenir :} l’énergie « perdue » par le système n’a pas disparu : elle est transférée au milieu extérieur sous forme thermique.'),
pieges=['Oublier de préciser l’origine des altitudes.',
 'Écrire $E_c = m\\,v^2$ : il manque le $\\dfrac12$.',
 'Conserver $E_m$ alors que l’énoncé parle de frottements.'])

F[12] = dict(n=12, chap='Chapitre 12 · Combustion et énergie chimique',
titre='Comment calculer l’énergie libérée par une combustion ?',
etapes=[
('Écrire l’équation de combustion', 'Combustible $+ \\ce{O2} \\rightarrow \\ce{CO2} + \\ce{H2O}$ (combustion complète) ; on ajuste C, puis H, puis O.'),
('Calculer la quantité de combustible', '$n = \\dfrac{m}{M}$.'),
('CHOIX', 'Quelle donnée énergétique a-t-on ?', [
  ('l’énergie molaire de réaction $E_r$ (en $\\mathrm{J\\cdot mol^{-1}}$)', 'par mole', '$E = n\\times E_r$'),
  ('le pouvoir calorifique $PC$ (en $\\mathrm{J\\cdot kg^{-1}}$)', 'par kilogramme', '$E = -m\\times PC$')]),
('Calculer l’énergie', 'On fait l’application numérique avec les unités cohérentes (kJ, MJ…).'),
('Calculer les produits si besoin', 'Avec les coefficients : ici $n(\\ce{CO2}) = 3\\,n$, puis $m = n\\times M$.'),
('Vérifier le signe', 'La combustion libère de l’énergie : $E < 0$ pour le système.'),
],
exemple=('On brûle $m = 440$ g de propane $\\ce{C3H8}$ ($M = 44{,}0~\\mathrm{g\\cdot mol^{-1}}$). Énergie molaire de combustion : $E_r = -2{,}22\\times10^{3}~\\mathrm{kJ\\cdot mol^{-1}}$.\\\\[2pt]\\textbf{a.} Écrire l’équation de combustion. \\quad \\textbf{b.} Calculer l’énergie libérée. \\quad \\textbf{c.} Masse de $\\ce{CO2}$ produite ($M = 44{,}0~\\mathrm{g\\cdot mol^{-1}}$).',
[('1', '\\textbf{a.} $\\ce{C3H8 + 5 O2 -> 3 CO2 + 4 H2O}$'),
 ('2', '$n = \\dfrac{440}{44{,}0} = 10{,}0$ mol.'),
 ('3', '\\textbf{b.} $E = n\\times E_r = 10{,}0\\times(-2{,}22\\times10^{3}) = -2{,}22\\times10^{4}$ kJ $= -22{,}2$ MJ.'),
 ('4', '\\textbf{c.} $n(\\ce{CO2}) = 3\\times10{,}0 = 30{,}0$ mol ; $m = 30{,}0\\times44{,}0 = 1{,}32\\times10^{3}$ g $= 1{,}32$ kg.'),
 ('5', '$E < 0$ : énergie libérée, cohérent.')],
'\\textbf{À retenir :} brûler 440 g de propane produit 1,32 kg de $\\ce{CO2}$ : l’oxygène de l’air entre dans la masse des produits.'),
pieges=['Ajuster O en premier : on finit toujours par l’oxygène.',
 'Mélanger kJ et J, ou g et kg avec le pouvoir calorifique.',
 'Donner une énergie positive pour une combustion.'])

F[13] = dict(n=13, chap='Chapitre 13 · Cohésion et solubilité',
titre='Comment dissoudre et extraire une espèce chimique ?',
etapes=[
('Écrire l’équation de dissolution', 'Solide ionique $\\rightarrow$ ions dispersés : $\\ce{Na2SO4 (s) -> 2 Na+ (aq) + SO4^2- (aq)}$ ; la neutralité donne les coefficients.'),
('Calculer les concentrations des ions', '$c = \\dfrac{n}{V}$, puis on multiplie par le coefficient de chaque ion.'),
('Comparer les polarités', 'Une espèce polaire ou ionique se dissout dans un solvant polaire ; une espèce apolaire dans un solvant apolaire.'),
('CHOIX', 'Le solvant d’extraction est-il miscible à l’eau ?', [
  ('oui (éthanol, acétone…)', 'inutilisable', 'une seule phase : rien à séparer'),
  ('non (cyclohexane…)', 'utilisable', 'si l’espèce y est \\textbf{plus soluble} que dans l’eau')]),
('Repérer les phases', 'Dans l’ampoule à décanter, la phase la \\textbf{moins dense} est au-dessus.'),
('Vérifier la sécurité', 'Pictogrammes du solvant : on choisit le moins dangereux possible.'),
],
exemple=('\\textbf{a.} On dissout $n = 0{,}015$ mol de sulfate de sodium $\\ce{Na2SO4}$ dans $V = 250$ mL d’eau : concentrations des ions ?\\\\[2pt]\\textbf{b.} On veut extraire le diiode $\\ce{I2}$ (apolaire) d’une solution aqueuse. Éthanol (miscible à l’eau) ou cyclohexane (non miscible, densité 0,78) ?',
[('1', '\\textbf{a.} $\\ce{Na2SO4 (s) -> 2 Na+ (aq) + SO4^2- (aq)}$'),
 ('2', '$c = \\dfrac{0{,}015}{0{,}250} = 0{,}060~\\mathrm{mol\\cdot L^{-1}}$ ; $[\\ce{Na+}] = 0{,}12$ et $[\\ce{SO4^2-}] = 0{,}060~\\mathrm{mol\\cdot L^{-1}}$.'),
 ('3', '\\textbf{b.} $\\ce{I2}$ apolaire : plus soluble dans le cyclohexane (apolaire) que dans l’eau.'),
 ('3', 'L’éthanol est miscible à l’eau : éliminé. On choisit le \\textbf{cyclohexane}.'),
 ('4', 'Densité 0,78 < 1 : la phase organique (violette, avec le diiode) est \\textbf{au-dessus}.')],
'\\textbf{À retenir :} « qui se ressemble s’assemble » : polaire avec polaire, apolaire avec apolaire.'),
pieges=['Oublier le coefficient 2 : $[\\ce{Na+}] = 2\\,c$, pas $c$.',
 'Choisir un solvant miscible à l’eau pour une extraction.',
 'Placer la phase organique en bas sans regarder la densité.'])

F[14] = dict(n=14, chap='Chapitre 14 · Synthèse organique',
titre='Comment calculer le rendement d’une synthèse ?',
etapes=[
('Écrire l’équation de la synthèse', 'Réactifs, produit et coefficients stœchiométriques.'),
('Calculer les quantités initiales', '$n = \\dfrac{m}{M}$, ou $n = \\dfrac{\\rho\\times V}{M}$ pour un liquide.'),
('Trouver le réactif limitant', 'Avec un tableau d’avancement, ou en comparant $\\dfrac{n_0}{\\text{coefficient}}$ ; on en déduit $n_{max}$ du produit.'),
('Calculer la masse maximale', '$m_{max} = n_{max}\\times M(\\text{produit})$.'),
('Calculer le rendement', '$\\eta = \\dfrac{m_{exp}}{m_{max}} = \\dfrac{n_{exp}}{n_{max}}$, sans unité, souvent en %.'),
('CHOIX', 'Comment identifier le produit ?', [
  ('chromatographie sur couche mince', 'comparer les taches', '$R_f = \\dfrac{h}{H}$'),
  ('produit solide', 'température de fusion', 'banc Kofler')]),
],
exemple=('On synthétise de l’aspirine $\\ce{C9H8O4}$ ($M = 180~\\mathrm{g\\cdot mol^{-1}}$) à partir de 5,0 g d’acide salicylique $\\ce{C7H6O3}$ ($M = 138~\\mathrm{g\\cdot mol^{-1}}$), l’anhydride acétique étant en excès. On obtient 4,8 g d’aspirine.\\\\[2pt]Calculer le rendement.',
[('1', '1 mol d’acide salicylique donne 1 mol d’aspirine.'),
 ('2', '$n_0 = \\dfrac{5{,}0}{138} = 3{,}6\\times10^{-2}$ mol.'),
 ('3', 'L’anhydride est en excès : l’acide salicylique est limitant, $n_{max} = 3{,}6\\times10^{-2}$ mol.'),
 ('4', '$m_{max} = 3{,}62\\times10^{-2}\\times180 = 6{,}5$ g.'),
 ('5', '$\\eta = \\dfrac{4{,}8}{6{,}52} = 0{,}74$, soit 74 %. Inférieur à 100 % : cohérent (pertes, transformation non totale).')],
'\\textbf{À retenir :} le rendement se calcule toujours à partir du réactif \\textbf{limitant}.'),
pieges=['Calculer $m_{max}$ avec la masse molaire du réactif au lieu de celle du produit.',
 'Utiliser le réactif en excès pour $n_{max}$.',
 'Trouver $\\eta > 100$ % sans s’alarmer : produit encore humide ou impur.'])

F[15] = dict(n=15, chap='Chapitre 15 · Interactions et champs',
titre='Comment calculer une force d’interaction et un champ ?',
etapes=[
('Identifier les objets et la distance', 'Charges $q$ (en C) ou masses $m$ (en kg), distance $d$ entre les centres (en m).'),
('CHOIX', 'Quelle interaction ?', [
  ('entre deux charges', 'loi de Coulomb', '$F = k\\,\\dfrac{|q_A\\times q_B|}{d^2}$'),
  ('entre deux masses', 'interaction gravitationnelle', '$F = G\\,\\dfrac{m_A\\times m_B}{d^2}$')]),
('Représenter les forces', '$\\vec{F}_{A/B} = -\\vec{F}_{B/A}$ : même droite, sens opposés, même valeur. Charges de même signe : répulsion.'),
('Calculer la valeur', 'Puissances de 10 avec soin ; $k = 9{,}0\\times10^{9}~\\mathrm{N\\cdot m^{2}\\cdot C^{-2}}$, $G = 6{,}67\\times10^{-11}~\\mathrm{N\\cdot m^{2}\\cdot kg^{-2}}$.'),
('Passer au champ', '$\\vec{F} = q\\,\\vec{E}$ \\; (E en $\\mathrm{N\\cdot C^{-1}}$) \\quad ou \\quad $\\vec{F} = m\\,\\vec{g}$ \\; (g en $\\mathrm{N\\cdot kg^{-1}}$).'),
('Vérifier', 'Ordre de grandeur et unité ; l’interaction gravitationnelle est toujours attractive.'),
],
exemple=('Dans l’atome d’hydrogène, l’électron et le proton sont distants de $d = 5{,}3\\times10^{-11}$ m.\\\\[2pt]Comparer les forces électrique et gravitationnelle entre eux.\\\\[2pt]{\\small $e = 1{,}6\\times10^{-19}$ C ; $m_e = 9{,}11\\times10^{-31}$ kg ; $m_p = 1{,}67\\times10^{-27}$ kg.}',
[('1', 'Charges $\\pm e$, masses $m_e$ et $m_p$, distance $d$.'),
 ('3', '$F_e = 9{,}0\\times10^{9}\\times\\dfrac{(1{,}6\\times10^{-19})^2}{(5{,}3\\times10^{-11})^2} = 8{,}2\\times10^{-8}$ N (attractive).'),
 ('3', '$F_g = 6{,}67\\times10^{-11}\\times\\dfrac{9{,}11\\times10^{-31}\\times1{,}67\\times10^{-27}}{(5{,}3\\times10^{-11})^2} = 3{,}6\\times10^{-47}$ N.'),
 ('5', '$\\dfrac{F_e}{F_g} \\approx 2\\times10^{39}$ : à l’échelle de l’atome, l’interaction électrique domine totalement.')],
'\\textbf{À retenir :} si la distance double, la force est divisée par 4 (elle varie en $\\dfrac{1}{d^2}$).'),
pieges=['Oublier le carré de la distance.',
 'Prendre $d$ en cm ou en km au lieu de m.',
 'Confondre le champ $\\vec{E}$ (en $\\mathrm{N\\cdot C^{-1}}$) et la force $\\vec{F}$ (en N).'])

F[16] = dict(n=16, chap='Chapitre 16 · Énergie électrique',
titre='Comment faire le bilan de puissance d’un convertisseur ?',
etapes=[
('Dessiner la chaîne énergétique', 'Énergie reçue, convertisseur, énergie utile et énergie perdue.'),
('SCHEMA', r'''\begin{tikzpicture}[>=Stealth,font=\small]
\node[draw,line width=0.9pt,rounded corners=3pt,minimum width=2cm,minimum height=0.8cm] (m) at (0,0) {Moteur};
\draw[->,line width=1pt] (-3.6,0) -- node[above]{électrique} (m.west);
\draw[->,line width=1pt] (m.east) -- node[above]{mécanique} (3.6,0);
\draw[->,line width=1pt] (m.south) -- (0,-1.1) node[below]{thermique (effet Joule)};
\end{tikzpicture}''', 'Chaîne énergétique d’un moteur électrique.'),
('Calculer la puissance reçue', '$P = U\\times I$ (W, V, A).'),
('Calculer la puissance perdue', 'Effet Joule : $P_J = R\\times I^2$.'),
('Utiliser la conservation', '$P_{\\text{reçue}} = P_{\\text{utile}} + P_{\\text{perdue}}$.'),
('Calculer le rendement et l’énergie', '$\\eta = \\dfrac{P_{\\text{utile}}}{P_{\\text{reçue}}}$ \\; ; \\; $E = P\\times\\Delta t$ (J, W, s).'),
('Vérifier', '$0 < \\eta < 1$ ; énergie en J ou en kWh ($1~\\mathrm{kWh} = 3{,}6\\times10^{6}$ J).'),
],
exemple=('Un moteur de résistance interne $R = 0{,}50~\\Omega$ fonctionne sous $U = 12$ V et est traversé par $I = 2{,}0$ A pendant 10 min.\\\\[2pt]Calculer la puissance utile, le rendement et l’énergie reçue.',
[('1', 'Chaîne énergétique ci-contre.'),
 ('2', '$P_{\\text{reçue}} = 12\\times2{,}0 = 24$ W.'),
 ('3', '$P_J = 0{,}50\\times2{,}0^2 = 2{,}0$ W.'),
 ('4', '$P_{\\text{utile}} = 24 - 2{,}0 = 22$ W.'),
 ('5', '$\\eta = \\dfrac{22}{24} = 0{,}92$ ; $E = 24\\times600 = 1{,}4\\times10^{4}$ J.'),
 ('6', '$\\eta < 1$ : cohérent.')],
'\\textbf{À retenir :} la puissance est un débit d’énergie : $E = P\\times\\Delta t$.'),
pieges=['Laisser $\\Delta t$ en minutes dans $E = P\\times\\Delta t$.',
 'Écrire $P_J = R\\times I$ : il manque le carré.',
 'Trouver un rendement supérieur à 1.'])

F[17] = dict(n=17, chap='Chapitre 17 · Fluides au repos',
titre='Comment calculer une pression dans un fluide ?',
etapes=[
('Identifier le fluide', 'Liquide : incompressible ($\\rho$ constante). Gaz : compressible.'),
('CHOIX', 'Quel fluide ?', [
  ('un liquide au repos', 'loi fondamentale de la statique des fluides', '$P_B - P_A = \\rho\\,g\\,(z_A - z_B)$'),
  ('un gaz à température constante', 'loi de Mariotte', '$P_1\\times V_1 = P_2\\times V_2$')]),
('Orienter l’axe et repérer les points', 'Axe $z$ vers le haut ; la pression augmente quand on descend.'),
('Convertir', 'Pressions en Pa ($1~\\mathrm{bar} = 10^5$ Pa ; $1~\\mathrm{hPa} = 100$ Pa), $\\rho$ en $\\mathrm{kg\\cdot m^{-3}}$.'),
('Calculer', 'Formule littérale, puis application numérique ; force pressante : $F = P\\times S$.'),
('Vérifier', 'Dans l’eau, la pression augmente d’environ 1 bar tous les 10 m.'),
],
exemple=('Un plongeur descend à 10,0 m de profondeur dans l’eau ($\\rho = 1{,}00\\times10^{3}~\\mathrm{kg\\cdot m^{-3}}$). En surface, $P_0 = 1{,}013\\times10^{5}$ Pa.\\\\[2pt]\\textbf{a.} Calculer la pression à 10,0 m. \\quad \\textbf{b.} Un ballon contient 6,0 L d’air en surface : quel est son volume à cette profondeur (température constante) ?',
[('1', '\\textbf{a.} L’eau est un liquide : loi fondamentale. \\textbf{b.} L’air est un gaz : loi de Mariotte.'),
 ('2', '$A$ en surface, $B$ à 10,0 m : $z_A - z_B = 10{,}0$ m.'),
 ('4', '\\textbf{a.} $P_B = P_0 + \\rho\\,g\\,(z_A - z_B) = 1{,}013\\times10^{5} + 1{,}00\\times10^{3}\\times9{,}81\\times10{,}0 = 1{,}99\\times10^{5}$ Pa.'),
 ('4', '\\textbf{b.} $V_2 = \\dfrac{P_1\\times V_1}{P_2} = \\dfrac{1{,}013\\times10^{5}\\times6{,}0}{1{,}99\\times10^{5}} = 3{,}0$ L.'),
 ('5', 'La pression a presque doublé, le volume a presque été divisé par 2 : cohérent.')],
'\\textbf{À retenir :} dans un liquide, seule la différence d’altitude compte, pas la forme du récipient.'),
pieges=['Oublier la pression atmosphérique en surface.',
 'Se tromper de signe : la pression est plus grande au point le plus bas.',
 'Appliquer la loi de Mariotte si la température varie.'])

# ---- Découpage en fiches ciblées (n° chapitre.n) ----
_OLD = dict(F); F.clear()
for _k, _s in {1: 1, 2: 1, 3: 2, 4: 1, 5: 2, 6: 2, 7: 2, 8: 1, 9: 2, 10: 2, 11: 2, 12: 1, 13: 1, 14: 1, 15: 1, 16: 2, 17: 1}.items():
    F[(_k, _s)] = _OLD[_k]
import meth_p2 as _p2
F.update(_p2.F)
