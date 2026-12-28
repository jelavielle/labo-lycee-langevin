# Fiches méthode — Terminale spécialité (notations des cours de M. Lavielle)
F = {}

F[7] = dict(n='7.1', pt=10, chap='Chapitre 7 · Mouvement dans un champ uniforme',
titre='Comment étudier un mouvement avec la 2\\textsuperscript{e} loi de Newton ?',
etapes=[
('Faire un schéma', 'Repère $(O,x,z)$, position initiale, vecteur vitesse initiale $\\V{v_0}$ et les forces.'),
('SCHEMA', r'''\begin{tikzpicture}[scale=0.47,>=Stealth]
\draw[->] (0,0) -- (9.6,0) node[below]{$x$}; \draw[->] (0,0) -- (0,4.6) node[left]{$z$};
\draw[line width=0.9pt,dashed] (0,1.4) .. controls (2.8,5.2) and (6,3.8) .. (8.4,0);
\fill (0,1.4) circle (2.2pt) node[left=2pt]{$M_0$};
\draw[->,line width=1.1pt] (0,1.4) -- (1.4,2.8) node[above left]{$\V{v_0}$};
\draw (1.0,1.4) arc (0:45:1.0); \node at (1.45,1.75){\footnotesize$\alpha$};
\fill (3.55,3.62) circle (2pt) node[above]{\footnotesize $S$};
\draw[densely dotted] (3.55,3.62) -- (3.55,0) node[below]{\footnotesize $x_S$};
\draw[<->] (10.4,0) -- node[right]{\footnotesize flèche $z_S$} (10.4,3.62); \draw[densely dotted] (3.55,3.62) -- (10.4,3.62);
\fill (8.4,0) circle (2pt); \draw[<->] (0,-0.9) -- node[below]{\footnotesize portée $x_P$} (8.4,-0.9);
\draw[->,line width=1.1pt] (3.55,3.62) -- (3.55,2.3) node[below right=-1pt,font=\small]{$\V{P}=m\,\V{g}$};
\draw[<->] (-1.9,0) -- node[left]{$h$} (-1.9,1.4); \node[below left] at (0,0){$O$};
\end{tikzpicture}''', ''),
('Définir le système et le référentiel', '« Système : la balle, assimilée à un point $M$ de masse $m$ » ; référentiel terrestre, supposé galiléen.'),
('Faire le bilan des forces', 'Toutes les forces extérieures : poids $\\V{P}$, frottements… (en chute libre : le poids seul).'),
('Appliquer la 2\\textsuperscript{e} loi de Newton', '$\\sum\\V{F}_{\\text{ext}} = m\\times\\V{a}$, puis coordonnées de $\\V{a}$ dans le repère.'),
('Intégrer deux fois', 'Primitives pour $\\V{v}(t)$ puis $\\V{OM}(t)$, avec les conditions initiales $\\V{v}(0) = \\V{v_0}$ et $\\V{OM}(0)$.'),
('Établir la trajectoire, puis l’exploiter', 'On isole $t$ dans $x(t)$ et on remplace dans $z(t)$ : $z(x)$ est une parabole.'),
('CHOIX', 'Que cherche-t-on ?', [
  ('la flèche (hauteur maximale)', 'au sommet $S$', '$v_z(t_S) = 0$, puis $z_S = z(t_S)$'),
  ('la portée (distance au sol)', 'au point d’impact $P$', '$z(x_P) = 0$, solution positive')]),
('Vérifier', 'Homogénéité, signes, ordre de grandeur ; $x_S$ est avant $x_P$.'),
],
exemple=('Une balle est lancée depuis une hauteur $h = 2{,}0$ m avec une vitesse $v_0 = 8{,}0~\\mathrm{m.s^{-1}}$ faisant un angle $\\alpha = 45^\\circ$ avec l’horizontale. On néglige les frottements ; $g = 9{,}81~\\mathrm{m.s^{-2}}$.\\\\[2pt]\\textbf{a.} Établir les équations horaires et la trajectoire. \\quad \\textbf{b.} Calculer la flèche. \\quad \\textbf{c.} Calculer la portée.',
[('1', 'Schéma ci-contre : $O$ au sol, à la verticale du lancer : $\\V{OM}(0)\\,(0\\,;\\,h)$.'),
 ('2', 'Système : la balle ; référentiel terrestre galiléen.'),
 ('3', 'Une seule force : $\\V{P} = m\\,\\V{g}$ (chute libre).'),
 ('4', '$m\\,\\V{a} = m\\,\\V{g}$ donc $\\V{a} = \\V{g}$ : $a_x = 0$ et $a_z = -g$.'),
 ('5', '$v_x = v_0\\cos\\alpha$ ; $v_z = -g\\,t + v_0\\sin\\alpha$ ; \\; $x = v_0\\cos\\alpha\\;t$ ; $z = -\\tfrac12 g\\,t^2 + v_0\\sin\\alpha\\;t + h$.'),
 ('6', '$t = \\dfrac{x}{v_0\\cos\\alpha}$ \\; donc \\; $z(x) = -\\dfrac{g}{2\\,v_0^2\\cos^2\\alpha}\\,x^2 + \\tan\\alpha\\;x + h$, soit $z = -0{,}153\\,x^2 + x + 2{,}0$.'),
 ('6', '\\textbf{b.} $v_z = 0$ pour $t_S = \\dfrac{v_0\\sin\\alpha}{g} = 0{,}577$ s ; $z_S = -\\tfrac12\\times9{,}81\\times0{,}577^2 + 5{,}66\\times0{,}577 + 2{,}0 = 3{,}6$ m.'),
 ('6', '\\textbf{c.} $-0{,}153\\,x^2 + x + 2{,}0 = 0$ : $\\Delta = 1 + 4\\times0{,}153\\times2{,}0 = 2{,}23$ ; $x_P = \\dfrac{-1-\\sqrt{2{,}23}}{-0{,}306} = 8{,}1$ m.'),
 ('7', '$x_S = 3{,}3$ m $< x_P$ et $z_S > h$ : cohérent.')],
'\\textbf{À retenir :} la trajectoire $z(x)$ ne contient plus le temps ; pour la portée, on garde la seule racine \\textbf{positive}.'),
pieges=[
'Oublier une force dans le bilan, ou ajouter une « force du lancer » qui n’existe plus une fois la balle lâchée.',
'Oublier les conditions initiales en intégrant : les constantes valent $v_0\\cos\\alpha$, $v_0\\sin\\alpha$, $h$.',
'Chercher la flèche avec $z = 0$ ou la portée avec $v_z = 0$ : ce sont deux conditions différentes.',
])

F[(7, 2)] = dict(n='7.2', pt=10, chap='Chapitre 7 · Mouvement dans un champ uniforme',
titre='Comment utiliser le théorème de l’énergie cinétique ?',
etapes=[
('Faire un schéma', 'Le trajet de $A$ à $B$, l’angle de la pente, les forces appliquées au système.'),
('SCHEMA', r'''\begin{tikzpicture}[scale=0.62,>=Stealth]
\draw[line width=1pt] (0,0) -- (8,0) -- (0,2.9) -- cycle;
\draw (6.9,0) arc (180:160:1.1); \node at (6.45,0.22){\footnotesize $20^\circ$};
\fill (0.9,2.57) circle (2.2pt) node[above]{$A$}; \fill (6.6,0.51) circle (2.2pt) node[above right]{$B$};
\fill (3.6,1.6) circle (2pt);
\draw[->,line width=1.1pt] (3.6,1.6) -- (3.6,0.1) node[below]{$\V{P}$};
\draw[->,line width=1.1pt] (3.6,1.6) -- (4.08,2.92) node[above]{$\V{R}$};
\draw[->,line width=1.1pt] (3.6,1.6) -- (2.47,2.01) node[left]{$\V{f}$};
\draw[densely dotted] (0.9,2.57) -- (-0.7,2.57); \draw[densely dotted] (6.6,0.51) -- (-0.7,0.51); \draw[<->] (-0.5,0.51) -- node[left]{\footnotesize $h$} (-0.5,2.57);
\end{tikzpicture}''', ''),
('Définir le système et le référentiel', 'Système : le skieur (point $M$ de masse $m$) ; référentiel terrestre, supposé galiléen.'),
('Faire le bilan des forces', 'Poids $\\V{P}$, réaction normale $\\V{R}$, frottements $\\V{f}$…'),
('Calculer le travail de chaque force', '$W_{AB}(\\V{F}) = \\V{F}\\cdot\\V{AB} = F\\times AB\\times\\cos\\theta$ ; poids : $W_{AB}(\\V{P}) = m\\,g\\,(z_A - z_B)$.'),
('CHOIX', 'Quel est l’angle entre la force et le déplacement ?', [
  ('force perpendiculaire ($90^\\circ$)', 'travail nul', '$\\V{R}$ ne travaille pas'),
  ('force opposée ($180^\\circ$)', 'travail résistant', '$W_{AB}(\\V{f}) = -f\\times AB$')]),
('Écrire le théorème', '$\\Delta E_c = E_c(B) - E_c(A) = \\sum W_{AB}(\\V{F}_{\\text{ext}})$ avec $E_c = \\tfrac12 m v^2$.'),
('Isoler l’inconnue', 'On isole $v_B$ (ou la force, ou la distance cherchée).'),
('Vérifier', 'Énergies en J ; un travail résistant est négatif ; on compare au cas sans frottement.'),
],
exemple=('Un skieur de masse $m = 70$ kg descend une piste rectiligne $AB = 100$ m inclinée de $20^\\circ$. Il passe en $A$ à $v_A = 2{,}0~\\mathrm{m.s^{-1}}$. Les frottements sont modélisés par une force constante $f = 50$ N opposée au mouvement ; $g = 9{,}81~\\mathrm{m.s^{-2}}$.\\\\[2pt]Calculer sa vitesse en $B$.',
[('1', 'Dénivelé : $h = z_A - z_B = AB\\times\\sin20^\\circ = 34{,}2$ m.'),
 ('2', 'Système : le skieur ; référentiel terrestre galiléen.'),
 ('3', 'Forces : $\\V{P}$, $\\V{R}$, $\\V{f}$.'),
 ('4', '$W_{AB}(\\V{P}) = 70\\times9{,}81\\times34{,}2 = 2{,}35\\times10^{4}$ J ; $W_{AB}(\\V{R}) = 0$ ; $W_{AB}(\\V{f}) = -50\\times100 = -5{,}0\\times10^{3}$ J.'),
 ('5', '$\\tfrac12 m v_B^2 - \\tfrac12 m v_A^2 = W_{AB}(\\V{P}) + W_{AB}(\\V{f})$.'),
 ('6', '$v_B = \\sqrt{v_A^2 + \\dfrac{2}{m}\\left(W_{AB}(\\V{P}) + W_{AB}(\\V{f})\\right)} = \\sqrt{2{,}0^2 + \\dfrac{2\\times1{,}85\\times10^{4}}{70}} = 23~\\mathrm{m.s^{-1}}$.'),
 ('7', 'Sans frottement, on trouverait $26~\\mathrm{m.s^{-1}}$ : les frottements ralentissent, cohérent.')],
'\\textbf{À retenir :} le théorème de l’énergie cinétique donne une vitesse \\textbf{sans passer par le temps} ; pour la trajectoire, on utilise Newton.'),
pieges=[
'Utiliser la longueur de la piste $AB$ dans $W_{AB}(\\V{P})$ : c’est le dénivelé $z_A - z_B$ qui compte.',
'Oublier le signe moins du travail des frottements.',
'Oublier $E_c(A)$ quand le système ne part pas du repos.',
])

F[1] = dict(n=1, chap='Chapitre 1 · Réactions acide-base',
titre='Comment écrire une réaction acide-base et calculer un pH ?',
etapes=[
('Repérer les couples acide/base', 'Un acide \\textbf{cède} un ion $\\ce{H+}$, une base le \\textbf{capte}. On écrit chaque couple $\\text{acide}/\\text{base}$, l’acide à gauche.'),
('Écrire les deux demi-équations', 'Pour l’acide du couple 1 : $\\text{Acide}_1 = \\text{Base}_1 + \\ce{H+}$ ; pour la base du couple 2 : $\\text{Base}_2 + \\ce{H+} = \\text{Acide}_2$.'),
('Additionner', 'Les ions $\\ce{H+}$ s’éliminent : $\\text{Acide}_1 + \\text{Base}_2 \\rightarrow \\text{Base}_1 + \\text{Acide}_2$. Vérifier la conservation des éléments et des charges.'),
('CHOIX', 'Que connaît-on ?', [
  ('la concentration $[\\ce{H3O+}]$', 'on calcule le pH', '$\\text{pH} = -\\log_{10}\\left([\\ce{H3O+}]\\right)$'),
  ('le pH (mesuré au pH-mètre)', 'on calcule $[\\ce{H3O+}]$', '$[\\ce{H3O+}] = 10^{-\\text{pH}}$')]),
('Calculer avec les bonnes unités', '$[\\ce{H3O+}]$ en $\\mathrm{mol.L^{-1}}$ ; le pH n’a pas d’unité.'),
('Vérifier', '$\\text{pH} < 7$ : solution acide ; $\\text{pH} > 7$ : basique. Autant de décimales au pH que de chiffres significatifs à $[\\ce{H3O+}]$.'),
],
exemple=('On verse une solution d’hydroxyde de sodium dans du vinaigre (acide éthanoïque $\\ce{CH3COOH}$).\\\\[2pt]\\textbf{a.} Écrire l’équation de la réaction. \\quad \\textbf{b.} Le vinaigre dilué a $[\\ce{H3O+}] = 2{,}5\\times10^{-3}~\\mathrm{mol.L^{-1}}$ : calculer son pH. \\quad \\textbf{c.} Une solution a un pH de $11{,}2$ : calculer $[\\ce{H3O+}]$.',
[('1', '\\textbf{a.} Couples : $\\ce{CH3COOH}/\\ce{CH3COO-}$ et $\\ce{H2O}/\\ce{HO-}$.'),
 ('2', '$\\ce{CH3COOH} = \\ce{CH3COO-} + \\ce{H+}$ \\quad et \\quad $\\ce{HO-} + \\ce{H+} = \\ce{H2O}$'),
 ('3', '$\\ce{CH3COOH + HO- -> CH3COO- + H2O}$'),
 ('4', '\\textbf{b.} On connaît $[\\ce{H3O+}]$ : $\\text{pH} = -\\log_{10}(2{,}5\\times10^{-3}) = 2{,}60$.'),
 ('4', '\\textbf{c.} On connaît le pH : $[\\ce{H3O+}] = 10^{-11{,}2} = 6{,}3\\times10^{-12}~\\mathrm{mol.L^{-1}}$.'),
 ('6', '$2{,}60 < 7$ : vinaigre acide ; $11{,}2 > 7$ : solution basique. Cohérent.')],
'\\textbf{À retenir :} quand $[\\ce{H3O+}]$ est divisée par 10, le pH augmente de 1.'),
pieges=['Oublier l’eau : c’est à la fois un acide (couple $\\ce{H2O}/\\ce{HO-}$) et une base (couple $\\ce{H3O+}/\\ce{H2O}$) : elle est amphotère.',
 'Laisser des $\\ce{H+}$ dans l’équation finale : ils doivent s’éliminer.',
 'Écrire $\\text{pH} = \\log[\\ce{H3O+}]$ : il manque le signe moins.'])

F[2] = dict(n=2, chap='Chapitre 2 · Méthodes physiques d’analyse',
titre='Comment déterminer une concentration par étalonnage ?',
etapes=[
('CHOIX', 'Quelle grandeur mesurer ?', [
  ('l’espèce est \\textbf{colorée}', 'absorbance (spectrophotomètre)', '$A = \\varepsilon \\cdot l \\cdot C$, réglé à $\\lambda_{max}$'),
  ('l’espèce est \\textbf{ionique}', 'conductivité (conductimètre)', '$\\sigma = \\sum_i \\lambda_i [X_i]$, soit $\\sigma = k\\,C$')]),
('Préparer une gamme d’étalons', 'Solutions de concentrations connues, par dilution d’une solution mère : $C_{\\text{mère}} \\times V_{\\text{mère}} = C_{\\text{fille}} \\times V_{\\text{fille}}$.'),
('Mesurer et tracer la droite d’étalonnage', 'On trace $A = f(C)$ (ou $\\sigma = f(C)$) : droite passant par l’origine, de pente $k$.'),
('Mesurer la solution inconnue', 'On lit $C$ sur la droite, ou on calcule $C = \\dfrac{A}{k}$.'),
('Remonter à la solution de départ', 'Si la solution a été diluée avant la mesure, on multiplie par le facteur de dilution. Vérifier que $A$ est \\textbf{dans} la gamme.'),
],
exemple=('Un sirop contient un colorant bleu. On dilue le sirop 10 fois puis on mesure $A = 0{,}550$ à $\\lambda_{max}$. La droite d’étalonnage a pour équation $A = 2{,}50\\times10^{4} \\times C$ ($C$ en $\\mathrm{mol.L^{-1}}$).\\\\[2pt]Déterminer la concentration du colorant dans le sirop.',
[('1', 'Le colorant est coloré : on mesure l’absorbance, au maximum d’absorption.'),
 ('3', 'Droite passant par l’origine : $A = k\\,C$ avec $k = 2{,}50\\times10^{4}~\\mathrm{L.mol^{-1}}$ (loi de Beer-Lambert vérifiée).'),
 ('4', 'Solution diluée : $C = \\dfrac{A}{k} = \\dfrac{0{,}550}{2{,}50\\times10^{4}} = 2{,}20\\times10^{-5}~\\mathrm{mol.L^{-1}}$.'),
 ('5', 'Le sirop a été dilué 10 fois : $C_{\\text{sirop}} = 10 \\times 2{,}20\\times10^{-5} = 2{,}20\\times10^{-4}~\\mathrm{mol.L^{-1}}$.')],
'\\textbf{À retenir :} on dilue souvent la solution pour que son absorbance tombe \\textbf{dans la gamme} des étalons.'),
pieges=['Régler le spectrophotomètre à une autre longueur d’onde que $\\lambda_{max}$ : la mesure est moins précise.',
 'Oublier le facteur de dilution à la fin.',
 'Utiliser la loi en dehors de son domaine : aux fortes concentrations, les points ne sont plus alignés.'])

F[3] = dict(n=3, chap='Chapitre 3 · Méthodes chimiques d’analyse',
titre='Comment exploiter un titrage ?',
etapes=[
('Écrire la réaction support', 'Elle doit être totale, rapide et unique. On note les nombres stœchiométriques $a$ et $b$ : $a\\,\\text{A} + b\\,\\text{B} \\rightarrow \\ldots$'),
('CHOIX', 'Comment repérer l’équivalence ?', [
  ('suivi pH-métrique', 'saut de pH', 'tangentes, ou maximum de $\\dfrac{\\mathrm{d}\\text{pH}}{\\mathrm{d}V}$'),
  ('suivi conductimétrique', 'rupture de pente', 'intersection des deux droites de $\\sigma = f(V)$'),
  ('indicateur coloré', 'changement de couleur', 'zone de virage contenant $\\text{pH}_E$')]),
('Écrire la relation à l’équivalence', 'Réactifs dans les proportions stœchiométriques : $\\dfrac{n_0(\\text{A})}{a} = \\dfrac{n_0(\\text{B})}{b}$, d’où $C_A = \\dfrac{a \\times C_B \\times V_E}{b \\times V_A}$.'),
('Remonter à la grandeur demandée', 'Facteur de dilution ; concentration en masse $C_m = C \\times M$ ; masse dans un volume, pourcentage, degré…'),
('Comparer à la référence', 'Écart relatif avec l’étiquette : $\\dfrac{|x - x_{\\text{réf}}|}{x_{\\text{réf}}}$.'),
],
exemple=('On dilue un vinaigre 10 fois. On titre $V_A = 10{,}0$ mL de solution diluée par la soude ($\\ce{Na+ + HO-}$) à $C_B = 0{,}100~\\mathrm{mol.L^{-1}}$ : le saut de pH donne $V_E = 13{,}4$ mL.\\\\[2pt]$M(\\ce{CH3COOH}) = 60{,}0~\\mathrm{g.mol^{-1}}$ ; $\\rho_{\\text{vinaigre}} = 1{,}01~\\mathrm{g.mL^{-1}}$. Calculer le degré d’acidité (masse d’acide dans 100 g de vinaigre).',
[('1', '$\\ce{CH3COOH + HO- -> CH3COO- + H2O}$ : $a = b = 1$.'),
 ('2', 'Suivi pH-métrique : $V_E = 13{,}4$ mL, lu au saut de pH.'),
 ('3', '$C_A = \\dfrac{C_B \\times V_E}{V_A} = \\dfrac{0{,}100 \\times 13{,}4}{10{,}0} = 0{,}134~\\mathrm{mol.L^{-1}}$.'),
 ('4', 'Vinaigre : $C_0 = 10 \\times C_A = 1{,}34~\\mathrm{mol.L^{-1}}$, soit $C_m = C_0 \\times M = 80{,}4~\\mathrm{g.L^{-1}}$.\\\\ 100 g de vinaigre occupent $\\dfrac{100}{1{,}01} = 99{,}0$ mL et contiennent $80{,}4 \\times 0{,}0990 = 7{,}96$ g d’acide.'),
 ('5', 'Degré $\\approx 8{,}0^\\circ$, en accord avec l’étiquette « 8° ».')],
''),
pieges=['Prendre $V_A$ du vinaigre pur au lieu du volume réellement titré.',
 'Oublier les nombres stœchiométriques quand ils ne valent pas 1.',
 'Lire $V_E$ au début du saut de pH au lieu de son milieu.'])

F[4] = dict(n=4, chap='Chapitre 4 · Transformations nucléaires',
titre='Comment exploiter une décroissance radioactive ?',
etapes=[
('Écrire l’équation de désintégration', 'Conservation du nombre de nucléons $A$ et du nombre de charge $Z$. Particule émise : $\\alpha$ (${}^{4}_{2}\\mathrm{He}$), $\\beta^-$ (${}^{0}_{-1}\\mathrm{e}$), $\\beta^+$ (${}^{0}_{1}\\mathrm{e}$).'),
('Écrire la loi de décroissance', '$\\dfrac{\\mathrm{d}N}{\\mathrm{d}t} = -\\lambda N(t)$, d’où $N(t) = N_0\\,\\mathrm{e}^{-\\lambda t}$ ; activité $A = \\lambda \\times N$, même loi.'),
('CHOIX', 'Que cherche-t-on ?', [
  ('$N$ ou $A$ à une date', 'on calcule', '$N(t) = N_0\\,\\mathrm{e}^{-\\lambda t}$'),
  ('une durée', 'on isole $t$', '$t = \\dfrac{1}{\\lambda}\\ln\\left(\\dfrac{N_0}{N}\\right)$'),
  ('après $n$ demi-vies', 'on divise', '$N = \\dfrac{N_0}{2^n}$')]),
('Relier $\\lambda$ et la demi-vie', '$t_{1/2} = \\dfrac{\\ln 2}{\\lambda}$ ; on peut aussi lire $t_{1/2}$ sur la courbe : $N = \\dfrac{N_0}{2}$.'),
('Vérifier les unités', '$\\lambda$ et $t$ dans des unités cohérentes ($\\mathrm{s^{-1}}$ et s, ou $\\mathrm{jour^{-1}}$ et jours).'),
],
exemple=('L’iode 131 (${}^{131}_{53}\\mathrm{I}$) est radioactif $\\beta^-$, de demi-vie $t_{1/2} = 8{,}02$ jours. Un échantillon a une activité $A_0 = 4{,}0\\times10^{6}$ Bq.\\\\[2pt]\\textbf{a.} Écrire l’équation. \\quad \\textbf{b.} Activité au bout de 24,06 jours ? \\quad \\textbf{c.} Au bout de combien de temps $A = 1{,}0\\times10^{5}$ Bq ?',
[('1', '\\textbf{a.} ${}^{131}_{53}\\mathrm{I} \\rightarrow {}^{131}_{54}\\mathrm{Xe} + {}^{0}_{-1}\\mathrm{e}$ \\quad ($131 = 131 + 0$ et $53 = 54 - 1$).'),
 ('3', '\\textbf{b.} $24{,}06 = 3 \\times 8{,}02$ : 3 demi-vies, donc $A = \\dfrac{A_0}{2^3} = 5{,}0\\times10^{5}$ Bq.'),
 ('4', '\\textbf{c.} $\\lambda = \\dfrac{\\ln 2}{t_{1/2}} = \\dfrac{\\ln 2}{8{,}02} = 8{,}64\\times10^{-2}~\\mathrm{jour^{-1}}$.'),
 ('3', '$t = \\dfrac{1}{\\lambda}\\ln\\left(\\dfrac{A_0}{A}\\right) = \\dfrac{\\ln 40}{8{,}64\\times10^{-2}} \\approx 43$ jours.'),
 ('5', 'Cohérent : entre 5 demi-vies (40 j, $A_0/32$) et 6 demi-vies.')],
'\\textbf{À retenir :} la demi-vie ne dépend pas du nombre de noyaux restant : il en faut toujours $t_{1/2}$ pour passer de $N$ à $N/2$.'),
pieges=['Croire qu’au bout de 2 demi-vies il ne reste rien : il en reste le quart.',
 'Mélanger jours et secondes dans $\\lambda t$.',
 'Oublier l’électron (ou le positon) dans l’équation : la charge ne se conserve plus.'])

F[5] = dict(n=5, chap='Chapitre 5 · Évolution temporelle d’une transformation',
titre='Comment exploiter un suivi cinétique ?',
etapes=[
('Relier la mesure à une concentration', 'Absorbance ($A = k\\,[X]$), pression, volume de gaz, titrage… puis tableau d’avancement si besoin.'),
('Tracer la courbe $[\\mathrm{R}](t)$', 'Concentration du réactif (ou du produit) en fonction du temps.'),
('CHOIX', 'Que cherche-t-on ?', [
  ('une vitesse à une date $t$', 'pente de la tangente', '$v(t) = -\\dfrac{\\mathrm{d}[\\mathrm{R}]}{\\mathrm{d}t}$'),
  ('le temps de demi-réaction', 'lecture graphique', '$x(t_{1/2}) = \\dfrac{x_f}{2}$'),
  ('l’ordre 1', 'test', '$v_d = k \\times [\\mathrm{R}](t)$, $\\ln[\\mathrm{R}]$ affine')]),
('Exploiter la loi d’ordre 1', '$[\\mathrm{R}](t) = [\\mathrm{R}]_0\\,\\mathrm{e}^{-kt}$ et $t_{1/2} = \\dfrac{\\ln 2}{k}$ (indépendant de $[\\mathrm{R}]_0$).'),
('Interpréter', 'La vitesse diminue au cours du temps (les réactifs s’épuisent) ; facteurs cinétiques : température, concentration, catalyseur.'),
],
exemple=('La décomposition d’un réactif R suit une loi d’ordre 1 avec $k = 5{,}0\\times10^{-3}~\\mathrm{s^{-1}}$ et $[\\mathrm{R}]_0 = 2{,}0\\times10^{-2}~\\mathrm{mol.L^{-1}}$.\\\\[2pt]\\textbf{a.} Vitesse initiale ? \\quad \\textbf{b.} Temps de demi-réaction ? \\quad \\textbf{c.} $[\\mathrm{R}]$ à $t = 300$ s ?',
[('3', '\\textbf{a.} Ordre 1 : $v_d(0) = k \\times [\\mathrm{R}]_0 = 5{,}0\\times10^{-3} \\times 2{,}0\\times10^{-2} = 1{,}0\\times10^{-4}~\\mathrm{mol.L^{-1}.s^{-1}}$.'),
 ('4', '\\textbf{b.} $t_{1/2} = \\dfrac{\\ln 2}{k} = \\dfrac{\\ln 2}{5{,}0\\times10^{-3}} \\approx 1{,}4\\times10^{2}$ s.'),
 ('4', '\\textbf{c.} $[\\mathrm{R}](300) = 2{,}0\\times10^{-2} \\times \\mathrm{e}^{-5{,}0\\times10^{-3}\\times300} = 4{,}5\\times10^{-3}~\\mathrm{mol.L^{-1}}$.'),
 ('5', '300 s $\\approx$ 2 demi-vies : il reste un peu plus du quart de $[\\mathrm{R}]_0$. Cohérent.')],
'\\textbf{À retenir :} sur la courbe, la vitesse à la date $t$ est l’opposé du \\textbf{coefficient directeur de la tangente}.'),
pieges=['Prendre la pente de la corde entre deux points au lieu de la tangente.',
 'Lire $t_{1/2}$ quand l’avancement atteint la moitié de $x_{\\max}$ au lieu de $x_f$ (réaction non totale).',
 'Oublier le signe moins pour la vitesse de disparition d’un réactif.'])

F[6] = dict(n=6, chap='Chapitre 6 · Cinématique du point',
titre='Comment déterminer la vitesse et l’accélération d’un point ?',
etapes=[
('Choisir le référentiel et le repère', 'Repère $(O,x,y)$ ; on repère la position par $\\V{OM}(t)$.'),
('CHOIX', 'De quoi dispose-t-on ?', [
  ('d’une chronophotographie (positions toutes les $\\Delta t$)', 'approximation', '$v_i \\approx \\dfrac{M_{i-1}M_{i+1}}{2\\,\\Delta t}$'),
  ('des équations horaires $x(t)$, $y(t)$', 'dérivées', '$\\V{v}(t) = \\dfrac{\\mathrm{d}\\V{OM}(t)}{\\mathrm{d}t}$, $\\V{a}(t) = \\dfrac{\\mathrm{d}\\V{v}(t)}{\\mathrm{d}t}$')]),
('Tracer le vecteur vitesse', '$\\V{v}$ est tangent à la trajectoire, dans le sens du mouvement ; longueur selon une échelle choisie.'),
('Obtenir l’accélération', 'Chronophotographie : $\\V{a}_i \\approx \\dfrac{\\V{v}_{i+1} - \\V{v}_{i-1}}{2\\,\\Delta t}$ ; équations : on dérive les coordonnées de $\\V{v}$.'),
('Qualifier le mouvement', 'Rectiligne uniforme : $\\V{a} = \\V{0}$ ; uniformément accéléré : $\\V{a}$ constant ; circulaire uniforme : $\\V{a}(t) = \\dfrac{v^2}{R}\\,\\V{u_n}$.'),
],
exemple=('\\textbf{a.} Sur une chronophotographie ($\\Delta t = 40$ ms), on mesure $M_2M_4 = 12{,}0$ cm (échelle réelle). Calculer $v_3$.\\\\[2pt]\\textbf{b.} Un point a pour équations horaires $x(t) = 2{,}0\\,t$ et $y(t) = -4{,}9\\,t^2 + 3{,}0\\,t$ (unités SI). Déterminer $\\V{v}(t)$, $\\V{a}(t)$ et $v$ à $t = 0{,}50$ s.',
[('2', '\\textbf{a.} $v_3 \\approx \\dfrac{M_2M_4}{2\\,\\Delta t} = \\dfrac{0{,}120}{2 \\times 0{,}040} = 1{,}5~\\mathrm{m.s^{-1}}$.'),
 ('2', '\\textbf{b.} On dérive : $v_x(t) = 2{,}0$ et $v_y(t) = -9{,}8\\,t + 3{,}0$.'),
 ('4', '$a_x(t) = 0$ et $a_y(t) = -9{,}8~\\mathrm{m.s^{-2}}$ : $\\V{a}$ est constant, vertical, vers le bas.'),
 ('5', 'Mouvement uniformément accéléré (chute libre). À $t = 0{,}50$ s : $v_y = -1{,}9~\\mathrm{m.s^{-1}}$, \\\\ $v = \\sqrt{v_x^2 + v_y^2} = \\sqrt{2{,}0^2 + 1{,}9^2} \\approx 2{,}8~\\mathrm{m.s^{-1}}$.')],
'\\textbf{À retenir :} on \\textbf{dérive} pour passer de la position à la vitesse puis à l’accélération ; on \\textbf{intègre} (primitives) pour faire le chemin inverse.'),
pieges=['Oublier de convertir : cm en m, ms en s.',
 'Diviser $M_{i-1}M_{i+1}$ par $\\Delta t$ au lieu de $2\\,\\Delta t$.',
 'Croire que $\\V{a} = \\V{0}$ quand la valeur de la vitesse est constante : en mouvement circulaire uniforme, $\\V{a}$ est dirigé vers le centre.'])

F[8] = dict(n=8, chap='Chapitre 8 · Lois de Kepler',
titre='Comment étudier un satellite en orbite circulaire ?',
etapes=[
('Système et référentiel', 'Le satellite (masse $m$) ; référentiel géocentrique (satellite de la Terre) ou héliocentrique (planète), supposé galiléen.'),
('Écrire la force gravitationnelle', '$\\V{F_g} = \\dfrac{G\\,m\\,M}{R^2}\\,\\V{u_n}$, dirigée vers le centre de l’astre ; $R$ : rayon de l’orbite.'),
('SCHEMA', r'''\begin{tikzpicture}[scale=0.55,>=Stealth]
\draw[dashed] (0,0) circle (2.3);
\fill[black!25] (0,0) circle (0.75); \node[below] at (0,-0.75){\footnotesize astre};
\fill (1.63,1.63) circle (2.5pt) node[above right]{$S$};
\draw[->,line width=1.1pt] (1.63,1.63) -- (0.95,0.95) node[left=1pt]{\footnotesize$\V{u_n}$};
\draw[->,line width=1.1pt] (1.63,1.63) -- (0.6,2.66) node[above]{\footnotesize$\V{v}$};
\draw[<->] (0,0) -- node[below right=-2pt]{\footnotesize$R$} (2.3,0);
\end{tikzpicture}''', 'Repère de Frenet : $\\V{u_n}$ vers le centre, $\\V{u_t}$ dans le sens du mouvement'),
('Appliquer la 2\\textsuperscript{e} loi de Newton', '$m\\,\\V{a} = \\V{F_g}$, donc $\\V{a} = \\dfrac{G\\,M}{R^2}\\,\\V{u_n}$.'),
('Projeter dans le repère de Frenet', 'Selon $\\V{u_t}$ : $\\dfrac{\\mathrm{d}v}{\\mathrm{d}t} = 0$, le mouvement est uniforme. Selon $\\V{u_n}$ : $\\dfrac{v^2}{R} = \\dfrac{G\\,M}{R^2}$, d’où $v = \\sqrt{\\dfrac{G\\,M}{R}}$.'),
('Obtenir la période', '$T = \\dfrac{2\\pi R}{v}$, d’où la 3\\textsuperscript{e} loi de Kepler : $\\dfrac{T^2}{R^3} = \\dfrac{4\\pi^2}{G\\,M}$.'),
('Vérifier', '$R = R_T + h$, en mètres. La vitesse ne dépend pas de la masse du satellite.'),
],
exemple=('La Station spatiale internationale orbite à $h = 400$ km d’altitude. $R_T = 6\\,371$ km ; $M_T = 5{,}97\\times10^{24}$ kg ; $G = 6{,}67\\times10^{-11}~\\mathrm{N.m^2.kg^{-2}}$.\\\\[2pt]Calculer sa vitesse et sa période.',
[('1', 'Système : l’ISS ; référentiel géocentrique, supposé galiléen.'),
 ('2', 'Une seule force : $\\V{F_g} = \\dfrac{G\\,m\\,M_T}{R^2}\\,\\V{u_n}$, avec $R = R_T + h = 6{,}771\\times10^{6}$ m.'),
 ('5', '$v = \\sqrt{\\dfrac{G\\,M_T}{R}} = \\sqrt{\\dfrac{6{,}67\\times10^{-11} \\times 5{,}97\\times10^{24}}{6{,}771\\times10^{6}}} = 7{,}67\\times10^{3}~\\mathrm{m.s^{-1}}$.'),
 ('6', '$T = \\dfrac{2\\pi R}{v} = \\dfrac{2\\pi \\times 6{,}771\\times10^{6}}{7{,}67\\times10^{3}} = 5{,}55\\times10^{3}$ s, soit environ 92 min.'),
 ('7', 'Environ 16 tours par jour : c’est bien l’ordre de grandeur connu.')],
'\\textbf{À retenir :} plus l’orbite est haute, plus le satellite est \\textbf{lent} et plus sa période est \\textbf{longue}.'),
pieges=['Utiliser l’altitude $h$ au lieu du rayon $R = R_T + h$.',
 'Laisser $R$ en km dans la formule.',
 'Croire que le satellite n’a pas d’accélération : sa vitesse change de direction, $\\V{a}$ est centripète.'])

F[9] = dict(n=9, chap='Chapitre 9 · Évolution spontanée d’un système chimique',
titre='Comment prévoir le sens d’évolution et exploiter une pile ?',
etapes=[
('Écrire l’équation et le quotient de réaction', 'Pour $a\\,\\text{A} + b\\,\\text{B} \\rightleftharpoons c\\,\\text{C} + d\\,\\text{D}$ : $Q_r = \\dfrac{\\left(\\frac{[C]}{c^0}\\right)^{c}\\left(\\frac{[D]}{c^0}\\right)^{d}}{\\left(\\frac{[A]}{c^0}\\right)^{a}\\left(\\frac{[B]}{c^0}\\right)^{b}}$, sans les solides ni le solvant.'),
('Calculer $Q_{r,i}$', 'Avec les concentrations \\textbf{initiales}, juste après le mélange (attention aux dilutions).'),
('CHOIX', 'Comparer $Q_{r,i}$ à $K$', [
  ('$Q_{r,i} < K$', 'sens direct', '$\\rightarrow$'),
  ('$Q_{r,i} = K$', 'équilibre', 'pas d’évolution'),
  ('$Q_{r,i} > K$', 'sens inverse', '$\\leftarrow$')]),
('Pour une pile : identifier les électrodes', 'Anode : oxydation, borne $\\ominus$ ; cathode : réduction, borne $\\oplus$. Les électrons circulent de l’anode vers la cathode dans le circuit extérieur.'),
('Calculer la capacité', '$Q_{\\max} = n_e \\times F = I \\times \\Delta t$, avec $F = 96\\,500~\\mathrm{C.mol^{-1}}$ ; $n_e$ se déduit du réactif limitant.'),
],
exemple=('Pile zinc-cuivre : $\\ce{Cu^{2+}(aq) + Zn(s) <=> Cu(s) + Zn^{2+}(aq)}$, $K = 1{,}9\\times10^{37}$. Chaque bécher contient 50,0 mL de solution à $0{,}10~\\mathrm{mol.L^{-1}}$ ($\\ce{Cu^{2+}}$ et $\\ce{Zn^{2+}}$) ; le zinc est en excès.\\\\[2pt]\\textbf{a.} Sens d’évolution ? \\textbf{b.} Polarité ? \\textbf{c.} Durée de fonctionnement si $I = 20$ mA ?',
[('1', '$Q_r = \\dfrac{[\\ce{Zn^{2+}}]/c^0}{[\\ce{Cu^{2+}}]/c^0}$ (les solides n’y figurent pas).'),
 ('2', '$Q_{r,i} = \\dfrac{0{,}10}{0{,}10} = 1$.'),
 ('3', '\\textbf{a.} $Q_{r,i} = 1 < K$ : évolution dans le sens direct.'),
 ('4', '\\textbf{b.} Le zinc est oxydé ($\\ce{Zn -> Zn^{2+} + 2e-}$) : anode, borne $\\ominus$. Le cuivre est la borne $\\oplus$.'),
 ('5', '\\textbf{c.} $n(\\ce{Cu^{2+}}) = 0{,}10 \\times 0{,}0500 = 5{,}0\\times10^{-3}$ mol ; 2 électrons par ion : $n_e = 1{,}0\\times10^{-2}$ mol.\\\\ $\\Delta t = \\dfrac{n_e\\,F}{I} = \\dfrac{1{,}0\\times10^{-2} \\times 96\\,500}{0{,}020} = 4{,}8\\times10^{4}$ s $\\approx 13$ h.')],
'\\textbf{À retenir :} une pile « usée » est un système qui a atteint l’\\textbf{équilibre} : $Q_r = K$.'),
pieges=['Mettre les solides ou l’eau dans $Q_r$.',
 'Oublier le nombre d’électrons échangés dans $n_e$.',
 'Inverser anode et cathode : l’\\textbf{o}xydation a lieu à l’\\textbf{a}node (deux voyelles).'])

F[10] = dict(n=10, chap='Chapitre 10 · Force des acides et des bases',
titre='Comment exploiter $K_a$, p$K_a$ et le diagramme de prédominance ?',
etapes=[
('Écrire la réaction avec l’eau', '$\\ce{AH + H2O <=> A- + H3O+}$, de constante $K_a = \\dfrac{[\\ce{A-}][\\ce{H3O+}]}{[\\ce{AH}]\\,c^0}$ ; $\\text{p}K_a = -\\log K_a$.'),
('CHOIX', 'Que cherche-t-on ?', [
  ('l’espèce qui prédomine', 'comparer pH et p$K_a$', '$\\text{pH} < \\text{p}K_a$ : $\\ce{AH}$'),
  ('le rapport des concentrations', 'relation', '$\\text{pH} = \\text{p}K_a + \\log\\left(\\dfrac{[\\ce{A-}]_{\\text{eq}}}{[\\ce{AH}]_{\\text{eq}}}\\right)$'),
  ('si l’acide est fort', 'comparer', 'pH et $-\\log\\left(\\frac{C}{c^0}\\right)$ ; $\\tau = \\dfrac{[\\ce{H3O+}]}{C}$')]),
('Tracer le diagramme de prédominance', 'Axe du pH gradué ; $\\ce{AH}$ à gauche de p$K_a$, $\\ce{A-}$ à droite. Pour un indicateur coloré : zone de virage $\\approx \\text{p}K_a \\pm 1$.'),
('SCHEMA', r'''\begin{tikzpicture}[>=Stealth]
\draw[->,line width=0.9pt] (0,0) -- (7,0) node[right]{pH};
\draw (3.2,-0.15) -- (3.2,0.15) node[above]{p$K_a$};
\node at (1.5,0.35){$\ce{AH}$ prédomine}; \node at (5.1,0.35){$\ce{A-}$ prédomine};
\end{tikzpicture}''', ''),
('Conclure', 'Plus $K_a$ est grand (p$K_a$ petit), plus l’acide est fort. Un acide fort réagit totalement : $\\text{pH} = -\\log\\left(\\frac{C}{c^0}\\right)$.'),
],
exemple=('Acide éthanoïque ($\\text{p}K_a = 4{,}8$).\\\\[2pt]\\textbf{a.} Une solution a un pH de 5,8. Quelle espèce prédomine ? Que vaut $[\\ce{A-}]/[\\ce{AH}]$ ?\\\\ \\textbf{b.} Une solution à $C = 1{,}0\\times10^{-2}~\\mathrm{mol.L^{-1}}$ a un pH de 3,4. L’acide est-il fort ?',
[('2', '\\textbf{a.} $\\text{pH} = 5{,}8 > \\text{p}K_a = 4{,}8$ : la base $\\ce{CH3COO-}$ prédomine.'),
 ('2', '$\\log\\left(\\dfrac{[\\ce{A-}]}{[\\ce{AH}]}\\right) = \\text{pH} - \\text{p}K_a = 1{,}0$, donc $\\dfrac{[\\ce{A-}]}{[\\ce{AH}]} = 10^{1{,}0} = 10$.'),
 ('2', '\\textbf{b.} S’il était fort : $\\text{pH} = -\\log(1{,}0\\times10^{-2}) = 2{,}0$. On mesure 3,4 : il est \\textbf{faible}.'),
 ('5', '$\\tau = \\dfrac{[\\ce{H3O+}]}{C} = \\dfrac{10^{-3{,}4}}{1{,}0\\times10^{-2}} = 0{,}040$ : seulement 4 % des molécules ont réagi avec l’eau.')],
''),
pieges=['Oublier $c^0$ dans $K_a$ : $K_a$ n’a pas d’unité.',
 'Inverser le diagramme : l’acide prédomine aux pH \\textbf{inférieurs} au p$K_a$.',
 'Conclure qu’un acide est fort parce que son pH est bas : il faut comparer à $-\\log(C/c^0)$.'])

F[11] = dict(n=11, chap='Chapitre 11 · Propagation des ondes',
titre='Comment résoudre un exercice sur les ondes ?',
etapes=[
('Identifier le phénomène', 'Lire l’énoncé : ouverture ou obstacle ? deux sources ? source en mouvement ? niveau sonore ?'),
('CHOIX', 'Quel phénomène ?', [
  ('une fente, un fil, un trou', 'diffraction', '$\\theta = \\dfrac{\\lambda}{a}$'),
  ('deux sources cohérentes', 'interférences', '$\\delta = k\\lambda$ (constructives) ; $i = \\dfrac{\\lambda D}{b}$'),
  ('une source en mouvement', 'effet Doppler', '$\\dfrac{\\Delta f}{f_{\\text{émetteur}}} = \\dfrac{v}{c - v}$')]),
('Faire un schéma', 'Placer $D$, la largeur de la tache centrale $L$ et l’angle $\\theta$ ; petits angles : $\\tan\\theta \\approx \\theta$, d’où $L = 2\\,D\\,\\theta$.'),
('Convertir les unités', 'nm, µm, mm en mètres ; $\\theta$ en radians.'),
('Pour un son : niveau d’intensité', '$L = 10\\log\\left(\\dfrac{I}{I_0}\\right)$ en dB, $I_0 = 10^{-12}~\\mathrm{W.m^{-2}}$ ; doubler $I$ ajoute 3 dB.'),
('Vérifier', 'Ordres de grandeur : $\\theta$ de l’ordre de $10^{-3}$ à $10^{-2}$ rad ; taches de quelques millimètres ou centimètres.'),
],
exemple=('Un laser ($\\lambda = 650$ nm) éclaire une fente de largeur $a = 0{,}10$ mm ; l’écran est à $D = 2{,}00$ m.\\\\[2pt]\\textbf{a.} Calculer l’écart angulaire et la largeur de la tache centrale.\\\\ \\textbf{b.} On remplace la fente par deux fentes distantes de $b = 0{,}20$ mm. Calculer l’interfrange.',
[('2', '\\textbf{a.} Une fente : diffraction. $\\theta = \\dfrac{\\lambda}{a} = \\dfrac{650\\times10^{-9}}{0{,}10\\times10^{-3}} = 6{,}5\\times10^{-3}$ rad.'),
 ('3', '$L = 2\\,D\\,\\theta = 2 \\times 2{,}00 \\times 6{,}5\\times10^{-3} = 2{,}6\\times10^{-2}$ m $= 2{,}6$ cm.'),
 ('2', '\\textbf{b.} Deux fentes : interférences. $i = \\dfrac{\\lambda D}{b} = \\dfrac{650\\times10^{-9} \\times 2{,}00}{0{,}20\\times10^{-3}} = 6{,}5\\times10^{-3}$ m.'),
 ('6', '$i = 6{,}5$ mm : franges bien visibles à l’œil, cohérent.')],
'\\textbf{À retenir :} la diffraction est d’autant plus marquée que l’ouverture $a$ est petite devant $\\lambda$.'),
pieges=['Confondre $a$ (largeur d’une fente) et $b$ (distance entre les deux fentes).',
 'Oublier le facteur 2 entre $\\theta$ et la \\textbf{largeur} de la tache centrale.',
 'Additionner des niveaux sonores en dB : ce sont les intensités qui s’ajoutent.'])

F[12] = dict(n=12, chap='Chapitre 12 · Structure et optimisation en chimie organique',
titre='Comment calculer et optimiser le rendement d’une synthèse ?',
etapes=[
('Écrire l’équation et les quantités initiales', '$n = \\dfrac{m}{M}$, ou $n = \\dfrac{\\rho \\times V}{M}$ pour un liquide.'),
('Trouver le réactif limitant', 'Plus petit rapport $\\dfrac{n_0}{\\text{nombre stœchiométrique}}$ : il donne $x_{\\max}$.'),
('Calculer la quantité théorique', '$n_{\\text{th}}$ de produit si la réaction était totale ; $m_{\\text{th}} = n_{\\text{th}} \\times M$.'),
('Calculer le rendement', '$\\eta = \\dfrac{n_{\\text{exp}}}{n_{\\text{th}}} = \\dfrac{m_{\\text{exp}}}{m_{\\text{th}}}$, entre 0 et 1.'),
('CHOIX', 'Que veut-on améliorer ?', [
  ('la \\textbf{vitesse}', 'facteurs cinétiques', 'chauffage (à reflux), catalyseur'),
  ('le \\textbf{rendement}', 'déplacer l’équilibre', 'réactif en excès ; éliminer un produit (eau)')]),
('Justifier', 'Un catalyseur ou le chauffage ne changent pas l’état final : ils font seulement gagner du temps.'),
],
exemple=('On fait réagir 0,20 mol d’acide éthanoïque avec 0,10 mol de 3-méthylbutan-1-ol (réaction 1 : 1). On obtient $m_{\\text{exp}} = 8{,}6$ g d’ester ($M = 130~\\mathrm{g.mol^{-1}}$).\\\\[2pt]\\textbf{a.} Calculer le rendement. \\quad \\textbf{b.} Proposer deux façons de l’augmenter.',
[('2', '\\textbf{a.} Rapports : $\\dfrac{0{,}20}{1}$ et $\\dfrac{0{,}10}{1}$ : l’alcool est limitant, $x_{\\max} = 0{,}10$ mol.'),
 ('3', '$n_{\\text{th}} = 0{,}10$ mol, donc $m_{\\text{th}} = 0{,}10 \\times 130 = 13{,}0$ g.'),
 ('4', '$\\eta = \\dfrac{8{,}6}{13{,}0} = 0{,}66$, soit 66 %.'),
 ('5', '\\textbf{b.} Mettre l’acide encore plus en excès ; éliminer l’eau formée au fur et à mesure (Dean-Stark).'),
 ('6', 'Ajouter de l’acide sulfurique (catalyseur) accélère la réaction, mais ne change pas le rendement final.')],
''),
pieges=['Calculer le rendement avec le réactif en excès.',
 'Confondre « plus vite » et « plus » : un catalyseur ne change pas le rendement.',
 'Oublier que $\\eta$ ne peut pas dépasser 100 % : sinon, le produit est impur ou humide.'])

F[13] = dict(n=13, chap='Chapitre 13 · Énergie et transferts thermiques',
titre='Comment faire un bilan énergétique ?',
etapes=[
('Définir le système et ses deux états', 'Système fermé (l’eau, la paroi, le gaz…) ; état initial et état final (températures).'),
('Écrire le premier principe', '$\\Delta E = \\Delta U + \\Delta E_\\text{mécanique} = Q + W$ ; système au repos : $\\Delta U = Q + W$. $Q$ et $W$ sont \\textbf{positifs s’ils sont reçus}.'),
('CHOIX', 'Quelle situation ?', [
  ('un corps qui change de température', 'énergie interne', '$\\Delta U = m \\times c \\times \\Delta T$'),
  ('un transfert à travers une paroi', 'flux thermique', '$\\Phi = \\dfrac{Q}{\\Delta t} = \\dfrac{\\Delta T}{R_\\text{th}}$, $R_\\text{th} = \\dfrac{e}{\\lambda S}$'),
  ('un refroidissement au cours du temps', 'loi de Newton', '$\\Phi = h\\,S\\,(T - T_\\text{amb})$, $\\tau = \\dfrac{C}{hS}$')]),
('Calculer', '$\\Delta T = T_f - T_i$ (un écart de 1 °C vaut 1 K) ; énergie, puissance et durée : $Q = \\Phi \\times \\Delta t$.'),
('Pour un gaz', '$pV = nRT$ avec $T$ en kelvins : $T(\\mathrm{K}) = \\theta(^\\circ\\mathrm{C}) + 273{,}15$.'),
('Vérifier le signe', 'Le transfert thermique spontané va du corps chaud vers le corps froid.'),
],
exemple=('\\textbf{a.} On chauffe 1,5 kg d’eau de 20 °C à 80 °C ($c_\\text{eau} = 4\\,180~\\mathrm{J.kg^{-1}.K^{-1}}$) avec une bouilloire de 2 000 W. Énergie nécessaire et durée minimale ?\\\\[2pt]\\textbf{b.} Un mur de béton ($\\lambda = 0{,}80~\\mathrm{W.m^{-1}.K^{-1}}$, $e = 20$ cm, $S = 10~\\mathrm{m^2}$) sépare 19 °C et 4 °C. Flux thermique ?',
[('1', '\\textbf{a.} Système : l’eau, de 20 °C à 80 °C.'),
 ('3', '$\\Delta U = m\\,c\\,\\Delta T = 1{,}5 \\times 4\\,180 \\times 60 = 3{,}8\\times10^{5}$ J (énergie reçue : $Q > 0$).'),
 ('4', '$\\Delta t = \\dfrac{Q}{P} = \\dfrac{3{,}76\\times10^{5}}{2\\,000} \\approx 1{,}9\\times10^{2}$ s, un peu plus de 3 min (sans pertes).'),
 ('3', '\\textbf{b.} $R_\\text{th} = \\dfrac{e}{\\lambda S} = \\dfrac{0{,}20}{0{,}80 \\times 10} = 0{,}025~\\mathrm{K.W^{-1}}$.'),
 ('4', '$\\Phi = \\dfrac{\\Delta T}{R_\\text{th}} = \\dfrac{15}{0{,}025} = 6{,}0\\times10^{2}$ W, de l’intérieur vers l’extérieur.')],
'\\textbf{À retenir :} plus $R_\\text{th}$ est grande, plus la paroi est \\textbf{isolante} ; des parois en série ajoutent leurs résistances thermiques.'),
pieges=['Laisser $e$ en cm dans $R_\\text{th}$.',
 'Utiliser des °C dans $pV = nRT$.',
 'Se tromper de signe : une énergie \\textbf{cédée} par le système est négative.'])

F[14] = dict(n=14, chap='Chapitre 14 · Dynamique d’un système électrique',
titre='Comment étudier la charge ou la décharge d’un condensateur ?',
etapes=[
('Faire le schéma et orienter', 'Convention récepteur ; $q = C \\times u_C$ et $i(t) = \\dfrac{\\mathrm{d}q}{\\mathrm{d}t} = C\\,\\dfrac{\\mathrm{d}u_C}{\\mathrm{d}t}$.'),
('Loi des mailles', 'Charge : $E = u_R + u_C = R\\,i + u_C$ ; décharge : $0 = R\\,i + u_C$.'),
('Établir l’équation différentielle', '$\\dfrac{\\mathrm{d}u_C}{\\mathrm{d}t}(t) = -\\dfrac{1}{\\tau}\\,u_C(t) + \\dfrac{E}{\\tau}$ (charge), avec $\\tau = R \\times C$.'),
('CHOIX', 'Charge ou décharge ?', [
  ('charge (condensateur vide au départ)', 'solution', '$u_C(t) = E\\left(1 - \\mathrm{e}^{-t/\\tau}\\right)$'),
  ('décharge (chargé sous $E$ au départ)', 'solution', '$u_C(t) = E\\,\\mathrm{e}^{-t/\\tau}$')]),
('Déterminer $\\tau$ sur la courbe', 'Charge : $u_C(\\tau) = 0{,}63\\,E$ ; décharge : $u_C(\\tau) = 0{,}37\\,E$ ; ou tangente à l’origine.'),
('Exploiter', 'Régime permanent au bout de $5\\tau$ environ ; énergie stockée $E = \\tfrac12\\,C\\,u_C^2$.'),
],
exemple=('Un condensateur de capacité $C = 470~\\mu\\mathrm{F}$, initialement déchargé, se charge à travers $R = 10~\\mathrm{k}\\Omega$ sous $E = 5{,}0$ V.\\\\[2pt]\\textbf{a.} Calculer $\\tau$. \\quad \\textbf{b.} $u_C$ à $t = 10$ s ? \\quad \\textbf{c.} Durée de la charge et énergie stockée à la fin ?',
[('3', '\\textbf{a.} $\\tau = R \\times C = 10\\times10^{3} \\times 470\\times10^{-6} = 4{,}7$ s.'),
 ('4', '\\textbf{b.} Charge : $u_C(10) = 5{,}0 \\times \\left(1 - \\mathrm{e}^{-10/4{,}7}\\right) = 4{,}4$ V.'),
 ('6', '\\textbf{c.} $5\\tau \\approx 24$ s. À la fin, $u_C = E$ : énergie $= \\tfrac12 \\times 470\\times10^{-6} \\times 5{,}0^2 = 5{,}9\\times10^{-3}$ J.')],
'\\textbf{À retenir :} $\\tau = RC$ fixe la « vitesse » de la charge : plus $R$ ou $C$ est grand, plus la charge est lente.'),
pieges=['Oublier les préfixes : $\\mu\\mathrm{F} = 10^{-6}$ F, $\\mathrm{k}\\Omega = 10^{3}~\\Omega$.',
 'Lire $\\tau$ à 63 % pendant une décharge : c’est 37 %.',
 'Croire que le condensateur est chargé à $t = \\tau$ : il ne l’est qu’à 63 %.'])

F[15] = dict(n=15, chap='Chapitre 15 · Lunette astronomique',
titre='Comment construire l’image et calculer le grossissement d’une lunette ?',
etapes=[
('Placer la lunette afocale', 'Objectif $L_1$ (grande focale $f\'_1$) et oculaire $L_2$ (petite focale $f\'_2$) avec $F\'_1 = F_2$ ; longueur $f\'_1 + f\'_2$.'),
('SCHEMA', r'''\begin{tikzpicture}[scale=0.42,>=Stealth]
\draw[->] (-1.5,0) -- (15.5,0);
\draw[<->,line width=1pt] (0,-2.4) -- (0,2.4) node[above]{\footnotesize$L_1$};
\draw[<->,line width=1pt] (12,-3) -- (12,3) node[above]{\footnotesize$L_2$};
\fill (10,0) circle (2pt) node[above right=-1pt]{\footnotesize$F'_1=F_2$};
\draw[line width=0.8pt] (-1.5,0.3) -- (10,-2) -- (12,-2.4) -- (14.6,0.2);
\draw[line width=0.8pt] (-1.5,1.3) -- (0,1) -- (10,-2) -- (12,-2.6) -- (14.6,0);
\draw[dashed] (10,-2) -- (12,0);
\draw[line width=1.1pt,->] (10,0) -- (10,-2);
\node[left] at (10,-2.1){\footnotesize$B_1$}; \node[above left] at (10,0){\footnotesize$A_1$};
\draw (-1.2,0) arc (180:168.7:1); \node at (-1.9,0.45){\footnotesize$\alpha$};
\node[above] at (14.4,0.3){\footnotesize$\alpha'$};
\end{tikzpicture}''', 'Image intermédiaire $A_1B_1$ dans le plan focal image de l’objectif ; image finale à l’infini'),
('Construire l’image intermédiaire', 'Le rayon issu de $B$ qui passe par $O_1$ n’est pas dévié : il coupe le plan focal image en $B_1$. $A_1B_1 = f\'_1 \\times \\alpha$.'),
('Construire l’image finale', '$A_1B_1$ est dans le plan focal objet de l’oculaire : les rayons ressortent parallèles à la droite $(B_1O_2)$, sous l’angle $\\alpha\'$.'),
('Calculer le grossissement', '$G = \\dfrac{\\alpha\'}{\\alpha} = \\dfrac{f\'_1}{f\'_2}$ (petits angles : $\\tan\\alpha \\approx \\alpha$, en radians).'),
('Vérifier', '$G > 1$ ; l’image est renversée ; l’œil n’accommode pas (image à l’infini).'),
],
exemple=('Une lunette a un objectif de focale $f\'_1 = 900$ mm et un oculaire de focale $f\'_2 = 25$ mm. On observe la Lune, vue sous l’angle $\\alpha = 9{,}0\\times10^{-3}$ rad.\\\\[2pt]Calculer la longueur de la lunette, la taille de l’image intermédiaire, le grossissement et l’angle $\\alpha\'$.',
[('1', 'Lunette afocale : longueur $f\'_1 + f\'_2 = 925$ mm.'),
 ('3', '$A_1B_1 = f\'_1 \\times \\alpha = 900 \\times 9{,}0\\times10^{-3} = 8{,}1$ mm.'),
 ('5', '$G = \\dfrac{f\'_1}{f\'_2} = \\dfrac{900}{25} = 36$.'),
 ('5', '$\\alpha\' = G \\times \\alpha = 36 \\times 9{,}0\\times10^{-3} = 0{,}32$ rad.'),
 ('6', 'La Lune paraît 36 fois plus grande et renversée.')],
''),
pieges=['Mettre les angles en degrés dans $G = \\alpha\'/\\alpha$ avec l’approximation des petits angles.',
 'Placer l’image intermédiaire au foyer objet de l’objectif : elle est dans son plan focal \\textbf{image}.',
 'Inverser objectif et oculaire : l’objectif a la \\textbf{plus grande} focale.'])

F[16] = dict(n=16, chap='Chapitre 16 · La lumière : un flux de photons',
titre='Comment exploiter l’énergie des photons et l’effet photoélectrique ?',
etapes=[
('Calculer l’énergie d’un photon', '$\\mathcal{E} = h\\nu = \\dfrac{hc}{\\lambda}$, $h = 6{,}63\\times10^{-34}$ J.s ; en eV : diviser par $1{,}60\\times10^{-19}$.'),
('CHOIX', 'Y a-t-il effet photoélectrique ?', [
  ('$\\mathcal{E} \\geq W_S$ (soit $\\nu \\geq \\nu_S$)', 'des électrons sont émis', '$\\mathcal{E}_{c,\\max} = h\\nu - W_S$'),
  ('$\\mathcal{E} < W_S$', 'aucune émission', 'même avec une lumière très intense')]),
('Compter les photons', 'Nombre de photons par seconde : $N = \\dfrac{P}{\\mathcal{E}}$ ($P$ : puissance lumineuse en W).'),
('Rendement d’une cellule', '$\\eta = \\dfrac{P_\\text{élec}}{P_\\text{lum}}$, avec $P_\\text{lum} = E \\times S$ ($E$ : éclairement en $\\mathrm{W.m^{-2}}$).'),
('Vérifier', 'Photon visible : environ 2 à 3 eV ; UV : plus énergétique ; IR : moins.'),
],
exemple=('Le travail d’extraction du zinc vaut $W_S = 4{,}3$ eV.\\\\[2pt]\\textbf{a.} Une lumière UV à $\\lambda = 250$ nm provoque-t-elle l’effet photoélectrique ? Énergie cinétique maximale des électrons ? \\quad \\textbf{b.} Et une lumière verte à 500 nm ?\\\\ \\textbf{c.} Un panneau de 1,6 m² reçoit 800 W.m$^{-2}$ et fournit 250 W. Rendement ?',
[('1', '\\textbf{a.} $\\mathcal{E} = \\dfrac{hc}{\\lambda} = \\dfrac{6{,}63\\times10^{-34} \\times 3{,}00\\times10^{8}}{250\\times10^{-9}} = 7{,}96\\times10^{-19}$ J $= 4{,}97$ eV.'),
 ('2', '$4{,}97$ eV $> 4{,}3$ eV : effet photoélectrique ; $\\mathcal{E}_{c,\\max} = 4{,}97 - 4{,}3 \\approx 0{,}7$ eV $= 1{,}1\\times10^{-19}$ J.'),
 ('2', '\\textbf{b.} À 500 nm : $\\mathcal{E} = 2{,}49$ eV $< 4{,}3$ eV : aucun électron émis.'),
 ('4', '\\textbf{c.} $P_\\text{lum} = 800 \\times 1{,}6 = 1\\,280$ W, donc $\\eta = \\dfrac{250}{1\\,280} = 0{,}20$, soit 20 %.')],
'\\textbf{À retenir :} c’est la \\textbf{fréquence} de la lumière, pas son intensité, qui décide de l’émission : preuve du modèle particulaire.'),
pieges=['Oublier de convertir $\\lambda$ en mètres.',
 'Mélanger joules et électronvolts dans une même soustraction.',
 'Penser qu’augmenter l’intensité permet de dépasser le seuil.'])

F[17] = dict(n=17, chap='Chapitre 17 · Mécanique des fluides',
titre='Comment résoudre un exercice de mécanique des fluides ?',
etapes=[
('Identifier la situation', 'Le fluide est-il au repos ou en mouvement ? Y a-t-il un objet immergé ? Placer les points 1 et 2.'),
('CHOIX', 'Quelle situation ?', [
  ('fluide au repos, pression en profondeur', 'statique des fluides', '$P_2 - P_1 = -\\rho g (z_2 - z_1)$'),
  ('objet immergé', 'poussée d’Archimède', '$\\V{\\Pi} = -\\rho_\\text{fluide} V_\\text{immergé} \\V{g}$'),
  ('fluide en écoulement', 'continuité et Bernoulli', '$Q_v = S_1 v_1 = S_2 v_2$ ; $P + \\tfrac12\\rho v^2 + \\rho g z = \\text{cste}$')]),
('Écrire la relation entre les deux points', 'Bernoulli : fluide parfait, incompressible, écoulement stationnaire, le long d’un \\textbf{même tube de courant}.'),
('Simplifier', 'Conduite horizontale : $z_1 = z_2$ ; grand réservoir : $v_1 \\approx 0$ ; air libre : $P = P_0$. Archimède en valeur : $\\Pi = \\rho_\\text{fluide} \\times g \\times V_\\text{immergé}$.'),
('Convertir', '$\\mathrm{cm^2} = 10^{-4}~\\mathrm{m^2}$ ; $1~\\mathrm{bar} = 10^{5}$ Pa ; $1~\\mathrm{L} = 10^{-3}~\\mathrm{m^3}$.'),
('Vérifier', 'La pression augmente avec la profondeur ; là où la section diminue, la vitesse augmente et la pression diminue.'),
],
exemple=('\\textbf{a.} Pression subie par un plongeur à 20 m de profondeur ? ($\\rho = 1\\,025~\\mathrm{kg.m^{-3}}$, $P_0 = 1{,}013\\times10^{5}$ Pa)\\\\[2pt]\\textbf{b.} Un grand réservoir se vide par un orifice de section $S = 5{,}0~\\mathrm{cm^2}$ situé $h = 1{,}8$ m sous la surface libre. Vitesse d’éjection et débit ?',
[('2', '\\textbf{a.} Fluide au repos : $P = P_0 + \\rho\\,g\\,h = 1{,}013\\times10^{5} + 1\\,025 \\times 9{,}81 \\times 20 = 3{,}0\\times10^{5}$ Pa.'),
 ('3', '\\textbf{b.} Écoulement : Bernoulli entre la surface libre (1) et l’orifice (2), sur un même tube de courant.'),
 ('4', '$P_1 = P_2 = P_0$ et $v_1 \\approx 0$ : $\\rho\\,g\\,h = \\tfrac12\\rho\\,v_2^2$, d’où $v_2 = \\sqrt{2\\,g\\,h} = \\sqrt{2 \\times 9{,}81 \\times 1{,}8} = 5{,}9~\\mathrm{m.s^{-1}}$.'),
 ('5', '$Q_v = S \\times v_2 = 5{,}0\\times10^{-4} \\times 5{,}9 = 3{,}0\\times10^{-3}~\\mathrm{m^3.s^{-1}}$, soit 3,0 L par seconde.'),
 ('6', 'À 20 m, la pression vaut environ 3 fois la pression atmosphérique : ordre de grandeur connu des plongeurs.')],
''),
pieges=['Confondre la pression $P$ (scalaire) et la force pressante $\\V{F}$ (vecteur) : $F = P \\times S$.',
 'Appliquer Bernoulli entre deux points qui ne sont pas sur le même tube de courant.',
 'Oublier que la poussée d’Archimède dépend du volume \\textbf{immergé} et de la masse volumique du \\textbf{fluide}, pas de l’objet.'])


# ---- Découpage en fiches ciblées (n° chapitre.n) ----
_OLD = dict(F); F.clear()
for _k, _nk in {2: (2, 1), 4: (4, 3), 6: (6, 1), 7: (7, 1), (7, 2): (7, 2), 8: (8, 1), 10: (10, 3), 12: (12, 2), 14: (14, 2), 15: (15, 1), 16: (16, 1)}.items():
    F[_nk] = _OLD[_k]
import importlib as _il
for _m in ('meth_t1', 'meth_t2', 'meth_t3'):
    try: F.update(_il.import_module(_m).F)
    except ModuleNotFoundError: pass
