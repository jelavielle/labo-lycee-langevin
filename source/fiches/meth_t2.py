# Fiches méthode Terminale spé — chapitres 6 à 11 (fiches ciblées)
F = {}

F[(6, 2)] = dict(chap='Chapitre 6 · Cinématique du point',
titre='Comment construire $\\V{v}$ et $\\V{a}$ sur une chronophotographie ?',
etapes=[
('Relever les données', 'Durée $\\tau$ entre deux positions, échelle du document (distance réelle pour 1 cm).'),
('Calculer une vitesse', '$v_i = \\dfrac{M_{i-1}M_{i+1}}{2\\,\\tau}$ (distance réelle, en m).'),
('Tracer $\\V{v_i}$', 'Origine en $M_i$, tangent à la trajectoire, dans le sens du mouvement, longueur selon l’échelle des vitesses.'),
('Construire la variation de vitesse', '$\\Delta\\V{v_i} = \\V{v_{i+1}} - \\V{v_{i-1}}$ : on trace $\\V{v_{i+1}}$ et $-\\V{v_{i-1}}$ depuis $M_i$ et on additionne.'),
('Calculer l’accélération', '$\\V{a_i} \\approx \\dfrac{\\Delta\\V{v_i}}{2\\,\\tau}$, même direction et même sens que $\\Delta\\V{v_i}$.'),
('CHOIX', 'Qualifier le mouvement', [
  ('points alignés et équidistants', 'rectiligne uniforme', '$\\V{a} = \\V{0}$'),
  ('points alignés, écarts croissants', 'rectiligne accéléré', '$\\V{a}$ dans le sens de $\\V{v}$')]),
],
exemple=('Un palet glisse sans frottement sur un plan incliné. Chronophotographie : $\\tau = 40$ ms. On mesure (distances réelles) $M_2M_4 = 6{,}0$ cm et $M_4M_6 = 9{,}2$ cm.\\\\[2pt]\\textbf{a.} Calculer $v_3$ et $v_5$. \\quad \\textbf{b.} En déduire l’accélération $a_4$.',
[('1', '$\\tau = 40$ ms $= 0{,}040$ s ; distances déjà réelles.'),
 ('2', '\\textbf{a.} $v_3 = \\dfrac{M_2M_4}{2\\tau} = \\dfrac{0{,}060}{0{,}080} = 0{,}75~\\mathrm{m.s^{-1}}$ \\; ; \\; $v_5 = \\dfrac{0{,}092}{0{,}080} = 1{,}15~\\mathrm{m.s^{-1}}$.'),
 ('4', 'Mouvement rectiligne : $\\Delta v_4 = v_5 - v_3 = 0{,}40~\\mathrm{m.s^{-1}}$, dans le sens du mouvement.'),
 ('5', '\\textbf{b.} $a_4 = \\dfrac{0{,}40}{2\\times0{,}040} = 5{,}0~\\mathrm{m.s^{-2}}$.'),
 ('5', 'Mouvement rectiligne accéléré ; $a = g\\sin\\alpha$ donnerait une pente d’environ $30^\\circ$.')],
'\\textbf{À retenir :} $\\V{v_i}$ se calcule avec les positions \\textbf{encadrant} $M_i$ ; $\\V{a_i}$ avec les vitesses encadrant $M_i$.'),
pieges=['Oublier l’échelle du document.',
 'Diviser par $\\tau$ au lieu de $2\\,\\tau$.',
 'Tracer $\\V{v_i}$ ailleurs qu’au point $M_i$.'])

F[(6, 3)] = dict(chap='Chapitre 6 · Cinématique du point',
titre='Comment étudier un mouvement circulaire dans le repère de Frenet ?',
etapes=[
('Placer le repère de Frenet', 'Origine sur le point $M$ ; $\\V{u_t}$ tangent, dans le sens du mouvement ; $\\V{u_n}$ vers le centre.'),
('SCHEMA', r'''\begin{tikzpicture}[scale=0.9,>=Stealth]
\draw[dashed] (0,0) circle (1.4); \fill (0,0) circle (1.5pt) node[below left]{\footnotesize $O$};
\fill (1.4,0) circle (2pt) node[right]{\footnotesize $M$};
\draw[->,line width=1.1pt] (1.4,0) -- (1.4,1.0) node[right]{\footnotesize $\V{u_t}$};
\draw[->,line width=1.1pt] (1.4,0) -- (0.5,0) node[above]{\footnotesize $\V{u_n}$};
\draw (0,0) -- node[below]{\footnotesize $R$} (0.5,0);
\end{tikzpicture}''', ''),
('Écrire l’accélération', '$\\V{a} = \\dfrac{\\mathrm{d}v}{\\mathrm{d}t}\\,\\V{u_t} + \\dfrac{v^2}{R}\\,\\V{u_n}$.'),
('CHOIX', 'La valeur de la vitesse change-t-elle ?', [
  ('non : mouvement uniforme', '$a_t = 0$', '$\\V{a}$ centripète, $a = \\dfrac{v^2}{R}$'),
  ('oui', '$a_t = \\dfrac{\\mathrm{d}v}{\\mathrm{d}t}$', '$a = \\sqrt{a_t^2 + a_n^2}$')]),
('Calculer', 'Vitesse en $\\mathrm{m.s^{-1}}$ ($\\div 3{,}6$ depuis les km/h), $R$ en m.'),
('Vérifier', 'Même uniforme, un mouvement circulaire a une accélération non nulle (la direction de $\\V{v}$ change).'),
],
exemple=('Une voiture aborde un virage circulaire de rayon $R = 50$ m.\\\\[2pt]\\textbf{a.} Elle roule à 54 km/h constants : calculer son accélération. \\quad \\textbf{b.} Elle accélère de 10 à $15~\\mathrm{m.s^{-1}}$ en 5,0 s : calculer $a$ quand $v = 15~\\mathrm{m.s^{-1}}$.',
[('1', 'Repère de Frenet lié à la voiture, $\\V{u_n}$ vers le centre du virage.'),
 ('3', '\\textbf{a.} $v = \\dfrac{54}{3{,}6} = 15~\\mathrm{m.s^{-1}}$, uniforme : $a = a_n = \\dfrac{15^2}{50} = 4{,}5~\\mathrm{m.s^{-2}}$, vers le centre.'),
 ('3', '\\textbf{b.} $a_t = \\dfrac{15 - 10}{5{,}0} = 1{,}0~\\mathrm{m.s^{-2}}$ ; $a_n = 4{,}5~\\mathrm{m.s^{-2}}$.'),
 ('3', '$a = \\sqrt{1{,}0^2 + 4{,}5^2} = 4{,}6~\\mathrm{m.s^{-2}}$.'),
 ('4', 'En b, $\\V{a}$ n’est plus dirigée exactement vers le centre.')],
'\\textbf{À retenir :} dans un virage, c’est $a_n = \\dfrac{v^2}{R}$ qui domine : doubler la vitesse multiplie l’accélération par 4.'),
pieges=['Orienter $\\V{u_n}$ vers l’extérieur.',
 'Dire que l’accélération est nulle pour un mouvement circulaire uniforme.',
 'Laisser la vitesse en km/h.'])

F[(7, 3)] = dict(chap='Chapitre 7 · Mouvement dans un champ uniforme',
titre='Comment étudier une particule chargée dans un condensateur plan ?',
etapes=[
('Calculer le champ électrique', '$E = \\dfrac{U}{d}$ (en $\\mathrm{V.m^{-1}}$), $\\V{E}$ orienté de la plaque $+$ vers la plaque $-$.'),
('Écrire la force électrique', '$\\V{F} = q\\,\\V{E}$ : même sens que $\\V{E}$ si $q > 0$, sens opposé si $q < 0$ (électron).'),
('Comparer au poids', '$P = m\\,g$ est négligeable devant $F$ pour une particule (rapport de l’ordre de $10^{-15}$).'),
('CHOIX', 'Comment entre la particule ?', [
  ('$\\V{v_0}$ parallèle à $\\V{E}$', 'accélération', 'TEC : $\\tfrac12 m v^2 - \\tfrac12 m v_0^2 = |q|\\,U$'),
  ('$\\V{v_0}$ perpendiculaire à $\\V{E}$', 'déviation', 'Newton : $\\V{a} = \\dfrac{q\\,\\V{E}}{m}$, trajectoire parabolique')]),
('Appliquer la méthode choisie', 'Pour la déviation, on reprend la méthode de la fiche 7.1 avec $\\V{a} = \\dfrac{q}{m}\\V{E}$ à la place de $\\V{g}$.'),
('Vérifier', 'Vitesse très inférieure à $c = 3{,}00\\times10^{8}~\\mathrm{m.s^{-1}}$ (sinon le modèle ne s’applique plus).'),
],
exemple=('Un électron ($m = 9{,}11\\times10^{-31}$ kg, $q = -e = -1{,}6\\times10^{-19}$ C), initialement au repos, est accéléré entre deux plaques distantes de $d = 5{,}0$ cm soumises à $U = 2{,}0\\times10^{3}$ V.\\\\[2pt]\\textbf{a.} Comparer force électrique et poids. \\quad \\textbf{b.} Calculer sa vitesse à la sortie.',
[('1', '$E = \\dfrac{2{,}0\\times10^{3}}{0{,}050} = 4{,}0\\times10^{4}~\\mathrm{V.m^{-1}}$.'),
 ('2', '$F = e\\,E = 1{,}6\\times10^{-19}\\times4{,}0\\times10^{4} = 6{,}4\\times10^{-15}$ N, vers la plaque $+$.'),
 ('3', '\\textbf{a.} $P = 9{,}11\\times10^{-31}\\times9{,}81 = 8{,}9\\times10^{-30}$ N : négligeable.'),
 ('4', '\\textbf{b.} Accélération depuis le repos : $\\tfrac12 m v^2 = e\\,U$ \\; donc \\; $v = \\sqrt{\\dfrac{2\\,e\\,U}{m}} = 2{,}7\\times10^{7}~\\mathrm{m.s^{-1}}$.'),
 ('5', '$v \\approx 0{,}09\\,c$ : le modèle classique reste acceptable.')],
'\\textbf{À retenir :} c’est le principe de l’accélérateur linéaire : la vitesse acquise ne dépend que de la tension $U$, pas de la distance $d$.'),
pieges=['Oublier que l’électron est attiré par la plaque $+$ (sens opposé à $\\V{E}$).',
 'Garder le poids alors qu’il est négligeable.',
 'Laisser $d$ en cm dans $E = \\dfrac{U}{d}$.'])

F[(7, 4)] = dict(chap='Chapitre 7 · Mouvement dans un champ uniforme',
titre='Comment exploiter la conservation de l’énergie mécanique ?',
etapes=[
('Définir le système, le référentiel et deux points', 'Système, référentiel terrestre ; points $A$ et $B$ ; origine des altitudes choisie.'),
('Écrire les énergies', '$E_c = \\tfrac12 m v^2$ \\; ; \\; $E_{pp} = m\\,g\\,z$ \\; ; \\; $E_m = E_c + E_{pp}$.'),
('CHOIX', 'Les forces non conservatives travaillent-elles ?', [
  ('non (frottements négligés)', '$E_m$ se conserve', '$E_m(A) = E_m(B)$'),
  ('oui', '$E_m$ varie', '$\\Delta E_m = W_{AB}(\\V{f})$')]),
('Isoler l’inconnue', 'Vitesse, altitude ou travail des frottements.'),
('Lire des graphes d’énergie', '$E_m(t)$ horizontale : conservation ; $E_m$ qui décroît : frottements ; $E_c$ et $E_{pp}$ varient en sens inverse.'),
('Vérifier', 'Énergies en J ; l’énergie perdue est transférée sous forme thermique.'),
],
exemple=('Un wagon de montagnes russes ($m = 500$ kg) part sans vitesse d’un sommet à $z_A = 30$ m et passe en $B$ à $z_B = 12$ m ($g = 9{,}81~\\mathrm{m.s^{-2}}$).\\\\[2pt]\\textbf{a.} Calculer $v_B$ sans frottement. \\quad \\textbf{b.} On mesure $v_B = 17{,}0~\\mathrm{m.s^{-1}}$ : quelle énergie a été perdue ?',
[('1', 'Système : le wagon ; référentiel terrestre ; origine des altitudes au sol.'),
 ('2', '$E_m(A) = m\\,g\\,z_A = 500\\times9{,}81\\times30 = 1{,}47\\times10^{5}$ J.'),
 ('3', '\\textbf{a.} $\\tfrac12 m v_B^2 + m\\,g\\,z_B = m\\,g\\,z_A$ \\; donc \\; $v_B = \\sqrt{2\\,g\\,(z_A - z_B)} = 18{,}8~\\mathrm{m.s^{-1}}$.'),
 ('3', '\\textbf{b.} $\\Delta E_m = \\tfrac12 m\\,(17{,}0^2 - 18{,}8^2) = -1{,}6\\times10^{4}$ J.'),
 ('5', 'Environ 11 % de l’énergie mécanique est dissipée : ordre de grandeur réaliste.')],
'\\textbf{À retenir :} la masse se simplifie quand $E_m$ se conserve : la vitesse ne dépend que du dénivelé.'),
pieges=['Oublier l’origine des altitudes.',
 'Conserver $E_m$ en présence de frottements.',
 'Confondre dénivelé et distance parcourue.'])

F[(8, 2)] = dict(chap='Chapitre 8 · Lois de Kepler',
titre='Comment établir la troisième loi de Kepler ?',
etapes=[
('Poser le modèle', 'Satellite de masse $m$ en orbite circulaire de rayon $R$ autour d’un astre de masse $M$ ; référentiel centré sur l’astre, galiléen.'),
('Appliquer la 2\\textsuperscript{e} loi de Newton', '$m\\,\\V{a} = G\\,\\dfrac{m\\,M}{R^2}\\,\\V{u_n}$, donc $\\V{a} = \\dfrac{G\\,M}{R^2}\\,\\V{u_n}$.'),
('Projeter dans le repère de Frenet', 'Selon $\\V{u_t}$ : $\\dfrac{\\mathrm{d}v}{\\mathrm{d}t} = 0$, mouvement uniforme. Selon $\\V{u_n}$ : $\\dfrac{v^2}{R} = \\dfrac{G\\,M}{R^2}$, d’où $v = \\sqrt{\\dfrac{G\\,M}{R}}$.'),
('Écrire la période', 'Un tour de longueur $2\\pi R$ à vitesse constante : $T = \\dfrac{2\\pi R}{v}$.'),
('Élever au carré et regrouper', '$T^2 = \\dfrac{4\\pi^2 R^2}{v^2} = \\dfrac{4\\pi^2 R^3}{G\\,M}$ \\; donc \\; $\\dfrac{T^2}{R^3} = \\dfrac{4\\pi^2}{G\\,M}$.'),
('Interpréter', 'Le rapport ne dépend que de l’astre attracteur, pas du satellite : c’est la 3\\textsuperscript{e} loi de Kepler.'),
],
exemple=('Vérifier la 3\\textsuperscript{e} loi pour la Terre autour du Soleil : $T = 365{,}25$ j, $R = 1{,}496\\times10^{11}$ m.\\\\[2pt]{\\small $G = 6{,}67\\times10^{-11}~\\mathrm{N.m^{2}.kg^{-2}}$ ; $M_S = 1{,}989\\times10^{30}$ kg.}',
[('4', '$T = 365{,}25\\times86\\,400 = 3{,}156\\times10^{7}$ s.'),
 ('5', '$\\dfrac{T^2}{R^3} = \\dfrac{(3{,}156\\times10^{7})^2}{(1{,}496\\times10^{11})^3} = 2{,}974\\times10^{-19}~\\mathrm{s^{2}.m^{-3}}$.'),
 ('5', '$\\dfrac{4\\pi^2}{G\\,M_S} = \\dfrac{4\\pi^2}{6{,}67\\times10^{-11}\\times1{,}989\\times10^{30}} = 2{,}976\\times10^{-19}~\\mathrm{s^{2}.m^{-3}}$.'),
 ('6', 'Les deux valeurs sont égales à 0,1 % près : la loi est vérifiée.')],
'\\textbf{À retenir :} on ne retient pas la formule, on sait la \\textbf{redémontrer} en quatre lignes à partir de Newton.'),
pieges=['Utiliser l’altitude $h$ au lieu du rayon $R = R_T + h$.',
 'Oublier de mettre $T$ en secondes.',
 'Croire que le rapport dépend de la masse du satellite.'])

F[(8, 3)] = dict(chap='Chapitre 8 · Lois de Kepler',
titre='Comment utiliser la troisième loi de Kepler ?',
etapes=[
('Écrire la loi', '$\\dfrac{T^2}{R^3} = \\dfrac{4\\pi^2}{G\\,M}$ ($T$ en s, $R$ en m, $M$ en kg).'),
('CHOIX', 'Que cherche-t-on ?', [
  ('le rayon ou l’altitude d’une orbite', 'on isole $R$', '$R = \\left(\\dfrac{G\\,M\\,T^2}{4\\pi^2}\\right)^{1/3}$, puis $h = R - R_{\\text{astre}}$'),
  ('la masse de l’astre attracteur', 'on isole $M$', '$M = \\dfrac{4\\pi^2 R^3}{G\\,T^2}$')]),
('Convertir', 'Jours ou heures en secondes ; km en m.'),
('Calculer', 'Utiliser la touche racine cubique ou la puissance $1/3$.'),
('Revenir à l’altitude si besoin', '$h = R - R_{\\text{astre}}$, souvent donnée en km.'),
('Vérifier', 'Ordre de grandeur : un satellite géostationnaire est à environ 36\\,000 km d’altitude.'),
],
exemple=('\\textbf{a.} Un satellite géostationnaire a une période $T = 86\\,164$ s. Calculer son altitude.\\\\[2pt]\\textbf{b.} Io tourne autour de Jupiter en 1,769 j sur une orbite de rayon $4{,}22\\times10^{5}$ km. Calculer la masse de Jupiter.\\\\[2pt]{\\small $G = 6{,}67\\times10^{-11}$ SI ; $M_T = 5{,}97\\times10^{24}$ kg ; $R_T = 6\\,371$ km.}',
[('1', '\\textbf{a.} On cherche une altitude : on isole $R$.'),
 ('3', '$R = \\left(\\dfrac{6{,}67\\times10^{-11}\\times5{,}97\\times10^{24}\\times86\\,164^2}{4\\pi^2}\\right)^{1/3} = 4{,}215\\times10^{7}$ m.'),
 ('4', '$h = 42\\,150 - 6\\,371 = 3{,}58\\times10^{4}$ km.'),
 ('2', '\\textbf{b.} $T = 1{,}769\\times86\\,400 = 1{,}528\\times10^{5}$ s ; $R = 4{,}22\\times10^{8}$ m.'),
 ('3', '$M_J = \\dfrac{4\\pi^2\\times(4{,}22\\times10^{8})^3}{6{,}67\\times10^{-11}\\times(1{,}528\\times10^{5})^2} = 1{,}90\\times10^{27}$ kg.'),
 ('5', 'Environ 300 fois la masse de la Terre : c’est bien la planète géante.')],
'\\textbf{À retenir :} observer un satellite (période et rayon) suffit pour « peser » l’astre autour duquel il tourne.'),
pieges=['Oublier de retirer le rayon de l’astre pour obtenir l’altitude.',
 'Laisser $T$ en jours ou $R$ en km.',
 'Prendre la racine carrée au lieu de la racine cubique.'])

F[(8, 4)] = dict(chap='Chapitre 8 · Lois de Kepler',
titre='Comment exploiter les deux premières lois de Kepler ?',
etapes=[
('1\\textsuperscript{re} loi : la trajectoire', 'Ellipse dont l’astre attracteur occupe un \\textbf{foyer} ; périhélie (point le plus proche) et aphélie (le plus loin).'),
('SCHEMA', r'''\begin{tikzpicture}[scale=0.8,>=Stealth]
\draw[line width=0.9pt] (0,0) ellipse (2.6 and 1.4);
\fill (-2.2,0) circle (3pt) node[below right]{\footnotesize Soleil};
\fill (-2.6,0) circle (1.8pt) node[left]{\footnotesize $P$}; \fill (2.6,0) circle (1.8pt) node[right]{\footnotesize $A$};
\fill[black!25] (-2.2,0) -- (-2.6,0) arc (180:150:2.6 and 1.4) -- cycle;
\fill[black!25] (-2.2,0) -- (2.6,0) arc (0:12:2.6 and 1.4) -- cycle;
\draw[<->] (-2.6,-1.7) -- node[below]{\footnotesize $2a$} (2.6,-1.7);
\end{tikzpicture}''', 'Aires égales balayées en des durées égales : l’astre va plus vite au périhélie $P$ qu’à l’aphélie $A$.'),
('2\\textsuperscript{e} loi : la loi des aires', 'Le segment astre-planète balaie des aires égales pendant des durées égales.'),
('Conclure sur la vitesse', 'Plus proche de l’astre, plus rapide : $v_P > v_A$ ; aux extrémités, $v_P\\times r_P = v_A\\times r_A$.'),
('3\\textsuperscript{e} loi pour une ellipse', 'On remplace $R$ par le demi-grand axe $a = \\dfrac{r_P + r_A}{2}$.'),
('Vérifier', 'Orbite circulaire : cas particulier où les deux foyers sont confondus et la vitesse est constante.'),
],
exemple=('La comète de Halley passe à 0,59 UA du Soleil au périhélie, à la vitesse de $54~\\mathrm{km.s^{-1}}$, et à 35 UA à l’aphélie.\\\\[2pt]\\textbf{a.} Calculer sa vitesse à l’aphélie. \\quad \\textbf{b.} Calculer sa période (pour la Terre : $a = 1$ UA, $T = 1$ an).',
[('1', 'Orbite très allongée, Soleil au foyer, proche du périhélie.'),
 ('3', '\\textbf{a.} $v_A = v_P\\times\\dfrac{r_P}{r_A} = 54\\times\\dfrac{0{,}59}{35} = 0{,}91~\\mathrm{km.s^{-1}}$.'),
 ('4', '\\textbf{b.} $a = \\dfrac{0{,}59 + 35}{2} = 17{,}8$ UA.'),
 ('4', 'Même attracteur que la Terre : $\\dfrac{T^2}{a^3} = 1~\\mathrm{an^{2}.UA^{-3}}$ \\; donc \\; $T = 17{,}8^{3/2} = 75$ ans.'),
 ('5', 'Retour de la comète environ tous les 75 ans : valeur observée.')],
'\\textbf{À retenir :} avec les unités astronomiques et les années, la 3\\textsuperscript{e} loi s’écrit simplement $T^2 = a^3$ autour du Soleil.'),
pieges=['Placer l’astre au centre de l’ellipse.',
 'Dire que la vitesse est constante sur une ellipse.',
 'Utiliser $r_A$ ou $r_P$ au lieu du demi-grand axe dans la 3\\textsuperscript{e} loi.'])

F[(9, 1)] = dict(chap='Chapitre 9 · Évolution spontanée d’un système',
titre='Comment établir l’équation d’une réaction d’oxydoréduction ?',
etapes=[
('Repérer les couples', 'Oxydant/réducteur ; l’oxydant capte des électrons, le réducteur en cède.'),
('Ajuster chaque demi-équation', 'Dans l’ordre : éléments autres que O et H ; O avec $\\ce{H2O}$ ; H avec $\\ce{H+}$ ; charges avec $e^-$.'),
('Multiplier', 'On multiplie les demi-équations pour que le \\textbf{même nombre} d’électrons soit échangé.'),
('Additionner', 'Le réducteur d’un couple réagit avec l’oxydant de l’autre ; les électrons disparaissent.'),
('Simplifier', '$\\ce{H2O}$ et $\\ce{H+}$ présents des deux côtés : on ne garde que la différence.'),
('CHOIX', 'Où se fait chaque demi-réaction dans une pile ?', [
  ('oxydation (perte d’électrons)', 'à l’anode', 'pôle $-$ de la pile'),
  ('réduction (gain d’électrons)', 'à la cathode', 'pôle $+$ de la pile')]),
],
exemple=('Une pile à combustible au méthanol fonctionne en milieu acide avec les couples $\\ce{CO2}/\\ce{CH3OH}$ et $\\ce{O2}/\\ce{H2O}$.\\\\[2pt]Écrire les demi-équations, puis l’équation de fonctionnement de la pile.',
[('1', '$\\ce{CH3OH}$ est le réducteur (combustible), $\\ce{O2}$ l’oxydant.'),
 ('2', 'C : déjà ajusté ; O : $\\ce{CH3OH + H2O = CO2}$ ; H : 6 à gauche, on ajoute $\\ce{6 H+}$ ; charges : $\\ce{6 e-}$.'),
 ('2', '$\\ce{CH3OH + H2O = CO2 + 6 H+ + 6 e-}$ \\quad et \\quad $\\ce{O2 + 4 H+ + 4 e- = 2 H2O}$'),
 ('3', 'On multiplie par 2 et par 3 : 12 électrons échangés.'),
 ('4', '$\\ce{2 CH3OH + 2 H2O + 3 O2 + 12 H+ -> 2 CO2 + 12 H+ + 6 H2O}$'),
 ('5', '$\\ce{2 CH3OH + 3 O2 -> 2 CO2 + 4 H2O}$ : même bilan qu’une combustion, mais l’énergie est récupérée sous forme électrique.')],
'\\textbf{À retenir :} on vérifie toujours la conservation des éléments \\textbf{et} des charges dans chaque demi-équation.'),
pieges=['Ajuster H avant O.',
 'Laisser des électrons dans l’équation finale.',
 'Oublier de simplifier les $\\ce{H2O}$ et les $\\ce{H+}$.'])

F[(9, 2)] = dict(chap='Chapitre 9 · Évolution spontanée d’un système',
titre='Comment prévoir le sens d’évolution spontanée d’un système ?',
etapes=[
('Écrire l’équation', '$a\\,\\ce{A} + b\\,\\ce{B} \\rightleftharpoons c\\,\\ce{C} + d\\,\\ce{D}$, avec les états physiques.'),
('Écrire le quotient de réaction', '$Q_r = \\dfrac{[\\ce{C}]^c\\,[\\ce{D}]^d}{[\\ce{A}]^a\\,[\\ce{B}]^b}$ (concentrations divisées par $c^\\circ$) ; solides et solvant n’apparaissent pas.'),
('Calculer $Q_{r,i}$', 'Avec les concentrations \\textbf{initiales} du mélange (attention aux dilutions dues au mélange).'),
('Trouver $K$', 'Donnée, ou calculée (acide-base : $K = 10^{\\text{p}K_{A2} - \\text{p}K_{A1}}$).'),
('CHOIX', 'Comparer $Q_{r,i}$ à $K$', [
  ('$Q_{r,i} < K$', 'sens direct', '$Q_r$ augmente jusqu’à $K$'),
  ('$Q_{r,i} > K$', 'sens indirect', '$Q_r$ diminue jusqu’à $K$'),
  ('$Q_{r,i} = K$', 'équilibre', 'pas d’évolution')]),
('Conclure', 'On écrit le sens et ce qui est consommé ou formé.'),
],
exemple=('On mélange de l’acide éthanoïque, de l’ammoniac, des ions éthanoate et ammonium de sorte que, juste après le mélange : $[\\ce{CH3COOH}] = [\\ce{NH3}] = 0{,}010$ et $[\\ce{CH3COO-}] = [\\ce{NH4+}] = 0{,}050~\\mathrm{mol.L^{-1}}$.\\\\[2pt]$\\ce{CH3COOH + NH3 <=> CH3COO- + NH4+}$, avec p$K_A$ = 4,8 et 9,2. Prévoir le sens d’évolution.',
[('2', '$Q_r = \\dfrac{[\\ce{CH3COO-}]\\,[\\ce{NH4+}]}{[\\ce{CH3COOH}]\\,[\\ce{NH3}]}$.'),
 ('3', '$Q_{r,i} = \\dfrac{0{,}050\\times0{,}050}{0{,}010\\times0{,}010} = 25$.'),
 ('4', '$K = 10^{9{,}2 - 4{,}8} = 10^{4{,}4} = 2{,}5\\times10^{4}$.'),
 ('5', '$Q_{r,i} < K$ : évolution dans le \\textbf{sens direct}.'),
 ('5', 'L’acide éthanoïque et l’ammoniac sont consommés ; il se forme des ions éthanoate et ammonium.')],
'\\textbf{À retenir :} un système évolue toujours de façon que $Q_r$ se rapproche de $K$.'),
pieges=['Inverser produits et réactifs dans $Q_r$.',
 'Faire figurer l’eau ou un solide dans $Q_r$.',
 'Oublier les coefficients en exposant.'])

F[(9, 3)] = dict(chap='Chapitre 9 · Évolution spontanée d’un système',
titre='Comment calculer un taux d’avancement final ?',
etapes=[
('Écrire l’équation et le tableau d’avancement', 'État initial, intermédiaire, final.'),
('Calculer $x_{max}$', 'Avancement si la transformation était totale (réactif limitant épuisé).'),
('Calculer $x_f$', 'À partir d’une mesure à l’état final : pH, conductivité, absorbance… Par exemple $x_f = [\\ce{H3O+}]_f\\times V$.'),
('Calculer le taux', '$\\tau = \\dfrac{x_f}{x_{max}}$, sans unité, entre 0 et 1.'),
('CHOIX', 'Que vaut $\\tau$ ?', [
  ('$\\tau = 1$', 'transformation totale', 'le réactif limitant a disparu'),
  ('$\\tau < 1$', 'transformation non totale', 'tous les réactifs et produits coexistent : équilibre')]),
('Vérifier', '$0 < \\tau \\leq 1$ ; on peut l’exprimer en %.'),
],
exemple=('On dissout de l’acide éthanoïque dans l’eau : $C = 1{,}0\\times10^{-2}~\\mathrm{mol.L^{-1}}$, $V = 100$ mL. Le pH mesuré vaut 3,4.\\\\[2pt]$\\ce{CH3COOH + H2O <=> CH3COO- + H3O+}$. Calculer le taux d’avancement final.',
[('1', 'Tableau : $\\ce{CH3COOH}$ : $C\\,V - x$ ; $\\ce{H3O+}$ : $x$ (eau en excès).'),
 ('2', '$x_{max} = C\\times V = 1{,}0\\times10^{-2}\\times0{,}100 = 1{,}0\\times10^{-3}$ mol.'),
 ('3', '$x_f = 10^{-3{,}4}\\times0{,}100 = 4{,}0\\times10^{-5}$ mol.'),
 ('4', '$\\tau = \\dfrac{4{,}0\\times10^{-5}}{1{,}0\\times10^{-3}} = 0{,}040$, soit 4,0 %.'),
 ('4', '$\\tau < 1$ : transformation non totale ; l’acide éthanoïque est un acide faible.')],
'\\textbf{À retenir :} un acide fort a $\\tau = 1$ avec l’eau ; un acide faible a $\\tau < 1$.'),
pieges=['Oublier de multiplier $[\\ce{H3O+}]$ par le volume.',
 'Calculer $x_{max}$ avec l’eau (solvant en excès, jamais limitant).',
 'Trouver $\\tau > 1$ sans chercher l’erreur.'])

F[(9, 4)] = dict(chap='Chapitre 9 · Évolution spontanée d’un système',
titre='Comment exploiter le fonctionnement d’une pile ?',
etapes=[
('Prévoir le sens de fonctionnement', 'Avec $Q_{r,i}$ et $K$ (fiche 9.2) : on obtient la réaction qui se produit.'),
('Écrire les réactions aux électrodes', 'Oxydation à l’\\textbf{anode} (pôle $-$), réduction à la \\textbf{cathode} (pôle $+$).'),
('Indiquer les sens de circulation', 'Électrons : de la borne $-$ vers la borne $+$ dans le circuit extérieur ; courant en sens inverse ; ions dans le pont salin.'),
('Calculer la quantité d’électrons', 'À partir du réactif limitant et de la demi-équation : $n(e^-) = 2\\,n(\\ce{Zn})$ par exemple.'),
('Calculer la capacité', '$Q_{max} = n(e^-)\\times F = I\\times\\Delta t$, avec $F = 9{,}65\\times10^{4}~\\mathrm{C.mol^{-1}}$ ; $1~\\mathrm{A.h} = 3\\,600$ C.'),
('Calculer la durée de fonctionnement', '$\\Delta t = \\dfrac{Q_{max}}{I}$.'),
],
exemple=('Une pile Daniell (Zn/$\\ce{Zn^2+}$ et Cu/$\\ce{Cu^2+}$) contient 6,5 g de zinc, réactif limitant ; elle débite $I = 0{,}10$ A. $M(\\ce{Zn}) = 65{,}4~\\mathrm{g.mol^{-1}}$.\\\\[2pt]\\textbf{a.} Écrire les réactions aux électrodes. \\quad \\textbf{b.} Calculer la capacité et la durée de fonctionnement.',
[('2', '\\textbf{a.} Anode (pôle $-$) : $\\ce{Zn = Zn^2+ + 2 e-}$ ; cathode (pôle $+$) : $\\ce{Cu^2+ + 2 e- = Cu}$.'),
 ('3', 'Les électrons vont du zinc vers le cuivre dans le circuit extérieur.'),
 ('4', '\\textbf{b.} $n(\\ce{Zn}) = \\dfrac{6{,}5}{65{,}4} = 9{,}9\\times10^{-2}$ mol ; $n(e^-) = 2\\times9{,}9\\times10^{-2} = 0{,}199$ mol.'),
 ('5', '$Q_{max} = 0{,}199\\times9{,}65\\times10^{4} = 1{,}9\\times10^{4}$ C.'),
 ('6', '$\\Delta t = \\dfrac{1{,}92\\times10^{4}}{0{,}10} = 1{,}9\\times10^{5}$ s, soit environ 53 h.')],
'\\textbf{À retenir :} une pile usée est un système qui a atteint l’équilibre : $Q_r = K$, plus de courant.'),
pieges=['Inverser anode et cathode.',
 'Oublier le nombre d’électrons de la demi-équation.',
 'Mélanger secondes et heures dans $\\Delta t$.'])

F[(10, 1)] = dict(chap='Chapitre 10 · Force des acides et des bases',
titre='Comment utiliser $K_A$, p$K_A$ et $K_e$ ?',
etapes=[
('Écrire la réaction de l’acide avec l’eau', '$\\ce{AH + H2O <=> A- + H3O+}$.'),
('Écrire la constante d’acidité', '$K_A = \\dfrac{[\\ce{A-}]_{éq}\\,[\\ce{H3O+}]_{éq}}{[\\ce{AH}]_{éq}\\,c^\\circ}$ \\; et \\; $\\text{p}K_A = -\\log K_A$.'),
('Écrire le produit ionique de l’eau', '$K_e = \\dfrac{[\\ce{H3O+}]\\,[\\ce{HO-}]}{(c^\\circ)^2} = 1{,}0\\times10^{-14}$ à 25 °C ; $\\text{p}K_e = 14$.'),
('CHOIX', 'Que cherche-t-on ?', [
  ('comparer deux acides', 'plus fort si', '$K_A$ plus grand, p$K_A$ plus petit'),
  ('$[\\ce{HO-}]$ connaissant le pH', 'avec $K_e$', '$[\\ce{HO-}] = 10^{\\text{pH} - 14}$')]),
('Relier pH et p$K_A$', '$\\text{pH} = \\text{p}K_A + \\log\\dfrac{[\\ce{A-}]}{[\\ce{AH}]}$.'),
('Vérifier', '$K_A$ et $K_e$ sont sans unité ; ils dépendent de la température.'),
],
exemple=('\\textbf{a.} Acide méthanoïque : p$K_A$ = 3,75 ; acide éthanoïque : p$K_A$ = 4,76. Calculer les $K_A$ et désigner l’acide le plus fort.\\\\[2pt]\\textbf{b.} Une solution a un pH de 9,0 : calculer $[\\ce{HO-}]$.',
[('2', '\\textbf{a.} $K_A = 10^{-3{,}75} = 1{,}8\\times10^{-4}$ et $K_A = 10^{-4{,}76} = 1{,}7\\times10^{-5}$.'),
 ('3', 'L’acide méthanoïque a le plus grand $K_A$ : c’est le plus fort des deux.'),
 ('3', '\\textbf{b.} $[\\ce{HO-}] = 10^{9{,}0 - 14} = 1\\times10^{-5}~\\mathrm{mol.L^{-1}}$.'),
 ('5', 'pH > 7 : $[\\ce{HO-}] > [\\ce{H3O+}] = 10^{-9}$. Cohérent.')],
'\\textbf{À retenir :} plus un acide est fort, plus sa base conjuguée est faible.'),
pieges=['Dire que le plus fort a le plus grand p$K_A$.',
 'Oublier que l’eau n’apparaît pas dans $K_A$.',
 'Appliquer $K_e = 10^{-14}$ à une autre température que 25 °C.'])

F[(10, 2)] = dict(chap='Chapitre 10 · Force des acides et des bases',
titre='Comment prévoir l’état final d’une solution d’acide ?',
etapes=[
('Écrire la réaction avec l’eau', 'Et le tableau d’avancement : $[\\ce{H3O+}]_f = [\\ce{A-}]_f = x$ ; $[\\ce{AH}]_f = C - x$.'),
('CHOIX', 'L’acide est-il fort ou faible ?', [
  ('fort (réaction totale)', '$[\\ce{H3O+}] = C$', '$\\text{pH} = -\\log C$'),
  ('faible (réaction limitée)', 'on utilise $K_A$', '$K_A = \\dfrac{x^2}{C - x}$')]),
('Pour un acide faible : résoudre', '$x^2 + K_A\\,x - K_A\\,C = 0$, on garde la racine positive.'),
('Calculer le pH et le taux', '$\\text{pH} = -\\log x$ \\; ; \\; $\\tau = \\dfrac{x}{C}$.'),
('Comparer', 'À même concentration, l’acide faible a un pH plus élevé que l’acide fort.'),
('Vérifier', '$0 < x < C$ ; on peut contrôler en recalculant $\\dfrac{x^2}{C - x}$.'),
],
exemple=('Comparer les pH de deux solutions à $C = 0{,}10~\\mathrm{mol.L^{-1}}$ : acide chlorhydrique (fort) et acide éthanoïque ($K_A = 1{,}74\\times10^{-5}$).',
[('1', 'Acide chlorhydrique, fort : $\\text{pH} = -\\log 0{,}10 = 1{,}00$.'),
 ('2', 'Acide éthanoïque, faible : $x^2 + 1{,}74\\times10^{-5}\\,x - 1{,}74\\times10^{-6} = 0$.'),
 ('2', '$x = \\dfrac{-K_A + \\sqrt{K_A^2 + 4\\,K_A\\,C}}{2} = 1{,}3\\times10^{-3}~\\mathrm{mol.L^{-1}}$.'),
 ('3', '$\\text{pH} = -\\log(1{,}3\\times10^{-3}) = 2{,}88$ ; \\; $\\tau = \\dfrac{1{,}3\\times10^{-3}}{0{,}10} = 1{,}3$ %.'),
 ('4', 'L’acide faible a un pH plus élevé : seuls 1,3 % des molécules ont réagi.')],
'\\textbf{À retenir :} on ne peut pas savoir si un acide est fort ou faible avec son seul pH : il faut connaître aussi sa concentration.'),
pieges=['Écrire $[\\ce{H3O+}] = C$ pour un acide faible.',
 'Garder la racine négative de l’équation du second degré.',
 'Oublier de vérifier que $x < C$.'])

F[(10, 4)] = dict(chap='Chapitre 10 · Force des acides et des bases',
titre='Comment choisir un indicateur coloré pour un titrage ?',
etapes=[
('Prévoir le pH à l’équivalence', 'Par la courbe de titrage, ou par la nature des espèces présentes à l’équivalence.'),
('CHOIX', 'Que titre-t-on ?', [
  ('acide fort par base forte', '$\\text{pH}_E = 7$', 'BBT'),
  ('acide faible par base forte', '$\\text{pH}_E > 7$', 'phénolphtaléine'),
  ('base faible par acide fort', '$\\text{pH}_E < 7$', 'rouge de méthyle')]),
('Comparer aux zones de virage', 'L’indicateur convient si sa zone de virage (autour de son p$K_{A}$) est \\textbf{dans le saut de pH} et contient $\\text{pH}_E$.'),
('Choisir', 'On garde l’indicateur dont la zone est la plus proche de $\\text{pH}_E$.'),
('Repérer l’équivalence', 'Changement de teinte à la goutte près : on note $V_E$.'),
('Vérifier', 'On met quelques gouttes seulement : l’indicateur est lui-même un couple acide-base.'),
],
exemple=('On titre de l’acide éthanoïque par la soude ; la courbe donne $\\text{pH}_E = 8{,}7$ et un saut de 6,5 à 11.\\\\[2pt]Choisir parmi : hélianthine (3,1–4,4), BBT (6,0–7,6), phénolphtaléine (8,2–10).',
[('1', '$\\text{pH}_E = 8{,}7$, saut entre 6,5 et 11.'),
 ('1', 'Acide faible titré par une base forte : $\\text{pH}_E > 7$, cohérent.'),
 ('2', 'Hélianthine : hors du saut. BBT : virage avant l’équivalence.'),
 ('3', 'Phénolphtaléine : zone 8,2–10 dans le saut, elle contient 8,7 : on la choisit.'),
 ('4', 'La solution passe d’incolore à rose à l’équivalence.')],
'\\textbf{À retenir :} c’est la zone de virage qui compte, pas la couleur de l’indicateur.'),
pieges=['Choisir le BBT par habitude, même quand $\\text{pH}_E \\neq 7$.',
 'Choisir une zone de virage hors du saut de pH.',
 'Verser trop d’indicateur.'])

F[(11, 1)] = dict(chap='Chapitre 11 · Ondes mécaniques et lumineuses',
titre='Comment calculer un niveau d’intensité sonore ?',
etapes=[
('Calculer l’intensité sonore', '$I = \\dfrac{P}{S}$ ; pour une source qui émet dans toutes les directions : $I = \\dfrac{P}{4\\pi R^2}$ (en $\\mathrm{W.m^{-2}}$).'),
('CHOIX', 'Que cherche-t-on ?', [
  ('le niveau $L$', 'logarithme', '$L = 10\\log\\left(\\dfrac{I}{I_0}\\right)$'),
  ('l’intensité $I$', 'puissance de 10', '$I = I_0\\times10^{L/10}$')]),
('Plusieurs sources', 'On additionne les \\textbf{intensités}, jamais les niveaux : $I_{total} = N\\times I_1$, donc $L_{total} = L_1 + 10\\log N$.'),
('Atténuation', '$A = L_i - L_f$ (en dB).'),
('Calculer', 'Avec $I_0 = 1{,}0\\times10^{-12}~\\mathrm{W.m^{-2}}$ (seuil d’audibilité).'),
('Vérifier', '2 sources identiques : $+3$ dB ; 10 sources : $+10$ dB ; seuil de danger : 85 dB.'),
],
exemple=('Une machine produit un niveau $L_1 = 80$ dB à un poste de travail.\\\\[2pt]\\textbf{a.} Calculer l’intensité sonore. \\quad \\textbf{b.} Quel niveau avec deux machines ? avec dix ?',
[('1', '\\textbf{a.} On connaît $L$ : $I_1 = 1{,}0\\times10^{-12}\\times10^{80/10} = 1{,}0\\times10^{-4}~\\mathrm{W.m^{-2}}$.'),
 ('2', '\\textbf{b.} Deux machines : $I = 2{,}0\\times10^{-4}~\\mathrm{W.m^{-2}}$ ; $L = 10\\log\\left(\\dfrac{2{,}0\\times10^{-4}}{10^{-12}}\\right) = 83$ dB.'),
 ('2', 'Dix machines : $L = 80 + 10\\log 10 = 90$ dB.'),
 ('5', 'Au-delà de 85 dB, il faut une protection auditive : obligatoire avec dix machines.')],
'\\textbf{À retenir :} deux machines ne font pas 160 dB ! L’échelle des décibels est logarithmique.'),
pieges=['Additionner les niveaux en dB.',
 'Confondre $\\log$ et $\\ln$.',
 'Oublier le facteur 10 devant le logarithme.'])

F[(11, 2)] = dict(chap='Chapitre 11 · Ondes mécaniques et lumineuses',
titre='Comment exploiter une figure de diffraction ?',
etapes=[
('Vérifier la condition de diffraction', 'Elle est marquée quand la taille $a$ de l’ouverture (ou de l’obstacle) est proche de $\\lambda$ ou inférieure.'),
('Écrire l’écart angulaire', '$\\theta = \\dfrac{\\lambda}{a}$ ($\\theta$ en radian, $\\lambda$ et $a$ en m).'),
('Relier à la tache centrale', 'Pour de petits angles : $\\tan\\theta \\approx \\theta = \\dfrac{L}{2D}$ ($L$ : largeur de la tache centrale, $D$ : distance à l’écran).'),
('CHOIX', 'Que cherche-t-on ?', [
  ('la largeur $L$ de la tache', '', '$L = \\dfrac{2\\,\\lambda\\,D}{a}$'),
  ('la taille $a$ (fil, cheveu)', '', '$a = \\dfrac{2\\,\\lambda\\,D}{L}$')]),
('Calculer', 'Tout en mètres ; on convertit à la fin (µm, mm).'),
('Vérifier', 'Plus $a$ est petit, plus la tache est large.'),
],
exemple=('On éclaire un cheveu avec un laser ($\\lambda = 632{,}8$ nm). Sur un écran à $D = 2{,}00$ m, la tache centrale mesure $L = 3{,}1$ cm.\\\\[2pt]Calculer le diamètre du cheveu.',
[('1', 'Un cheveu fait quelques dizaines de µm : diffraction visible.'),
 ('3', '$\\theta = \\dfrac{L}{2D} = \\dfrac{3{,}1\\times10^{-2}}{2\\times2{,}00} = 7{,}8\\times10^{-3}$ rad.'),
 ('2', '$a = \\dfrac{\\lambda}{\\theta} = \\dfrac{632{,}8\\times10^{-9}}{7{,}75\\times10^{-3}} = 8{,}2\\times10^{-5}$ m.'),
 ('4', 'Soit 82 µm : ordre de grandeur d’un cheveu.')],
'\\textbf{À retenir :} la diffraction permet de mesurer des objets trop petits pour une règle : un fil et une fente de même taille donnent la même figure.'),
pieges=['Utiliser $L$ au lieu de $\\dfrac{L}{2}$.',
 'Laisser $\\lambda$ en nm.',
 'Exprimer $\\theta$ en degrés.'])

F[(11, 3)] = dict(chap='Chapitre 11 · Ondes mécaniques et lumineuses',
titre='Comment exploiter des interférences ?',
etapes=[
('Vérifier la cohérence', 'Deux sources de même fréquence, en phase (par exemple issues d’un même laser).'),
('Calculer la différence de marche', '$\\delta = d_2 - d_1$ : différence des distances parcourues jusqu’au point $M$.'),
('CHOIX', 'Quelle interférence en $M$ ?', [
  ('$\\delta = k\\,\\lambda$ ($k$ entier)', 'constructive', 'frange brillante'),
  ('$\\delta = \\left(k + \\tfrac12\\right)\\lambda$', 'destructive', 'frange sombre')]),
('Fentes d’Young : interfrange', '$i = \\dfrac{\\lambda\\,D}{b}$ ($b$ : distance entre les fentes, $D$ : distance à l’écran).'),
('Mesurer avec précision', 'On mesure plusieurs interfranges et on divise : $i = \\dfrac{\\text{longueur}}{\\text{nombre d’interfranges}}$.'),
('Vérifier', 'Plus les fentes sont rapprochées, plus les franges sont espacées.'),
],
exemple=('Des fentes d’Young distantes de $b = 0{,}50$ mm sont éclairées par un laser. Sur un écran à $D = 1{,}50$ m, on mesure 10 interfranges sur 19 mm.\\\\[2pt]Calculer la longueur d’onde du laser.',
[('1', 'Les deux fentes sont éclairées par le même laser : sources cohérentes.'),
 ('5', '$i = \\dfrac{19}{10} = 1{,}9$ mm.'),
 ('4', '$\\lambda = \\dfrac{i\\times b}{D} = \\dfrac{1{,}9\\times10^{-3}\\times0{,}50\\times10^{-3}}{1{,}50} = 6{,}3\\times10^{-7}$ m.'),
 ('6', '633 nm : laser rouge hélium-néon. Cohérent.')],
'\\textbf{À retenir :} au centre de la figure, $\\delta = 0$ : la frange centrale est toujours brillante.'),
pieges=['Confondre $b$ (distance entre fentes) et $a$ (largeur d’une fente).',
 'Mesurer une seule interfrange.',
 'Écrire la condition destructive avec $k\\,\\lambda$.'])

F[(11, 4)] = dict(chap='Chapitre 11 · Ondes mécaniques et lumineuses',
titre='Comment exploiter l’effet Doppler ?',
etapes=[
('Repérer le mouvement', 'Émetteur mobile à la vitesse $v$, récepteur fixe, onde de célérité $c$.'),
('CHOIX', 'L’émetteur…', [
  ('se rapproche', 'fréquence perçue plus aiguë', '$f_{\\text{réception}} = f_{\\text{émetteur}}\\times\\dfrac{c}{c - v}$'),
  ('s’éloigne', 'fréquence perçue plus grave', '$f_{\\text{réception}} = f_{\\text{émetteur}}\\times\\dfrac{c}{c + v}$')]),
('Établir la relation si demandé', 'Deux bips successifs : le second part d’un point plus proche de $v\\,T_{\\text{émetteur}}$, d’où $T_{\\text{réception}} = T_{\\text{émetteur}}\\left(1 - \\dfrac{v}{c}\\right)$.'),
('Calculer le décalage', '$\\Delta f = f_{\\text{réception}} - f_{\\text{émetteur}}$.'),
('Isoler la vitesse', 'Pour un émetteur qui se rapproche : $v = c\\left(1 - \\dfrac{f_{\\text{émetteur}}}{f_{\\text{réception}}}\\right)$.'),
('Vérifier', '$v$ très inférieure à $c$ ; conversion en km/h ($\\times 3{,}6$).'),
],
exemple=('La sirène d’une ambulance émet un son de fréquence 440 Hz. Un piéton immobile entend 470 Hz pendant qu’elle s’approche. $c = 340~\\mathrm{m.s^{-1}}$.\\\\[2pt]Calculer la vitesse de l’ambulance.',
[('1', 'Émetteur mobile (ambulance), récepteur fixe (piéton).'),
 ('1', 'Elle s’approche : $f_{\\text{réception}} > f_{\\text{émetteur}}$, cohérent avec 470 Hz.'),
 ('3', '$\\Delta f = 470 - 440 = 30$ Hz.'),
 ('4', '$v = 340\\times\\left(1 - \\dfrac{440}{470}\\right) = 21{,}7~\\mathrm{m.s^{-1}}$.'),
 ('5', 'Soit 78 km/h : vitesse réaliste en ville pour un véhicule prioritaire.')],
'\\textbf{À retenir :} l’effet Doppler sert à mesurer des vitesses : radars routiers, échographie Doppler, vitesse des étoiles.'),
pieges=['Se tromper de signe entre rapprochement et éloignement.',
 'Croire que la fréquence émise change : c’est la fréquence \\textbf{perçue}.',
 'Confondre $c$ (célérité de l’onde) et $v$ (vitesse de l’émetteur).'])

_R = {(11, 3): '1435'}
for _k, _r in _R.items():
    _e = F[_k]['exemple']
    assert len(_r) == len(_e[1]), _k
    F[_k]['exemple'] = (_e[0], [(a, t) for a, (_, t) in zip(_r, _e[1])], _e[2])
