from tb import *
# Première STL : vidéos propres à la filière (les autres chapitres réutilisent celles de spé)

VIDEOS = [("PLP01V1", "Mesure et incertitudes : variabilité et incertitude-type"),
          ("PLP01V2", "Écrire un résultat et le comparer à une référence"),
          ("PLP08V1", "La force de frottement fluide et la viscosité"),
          ("PLS01V1", "Sécurité au laboratoire et chimie verte"),
          ("PLS04V1", "Analyses physico-chimiques : tests d’ions"),
          ("PLS09V1", "Le modèle de l’appareil photographique"),
          ("PLS10V1", "La chaîne de mesure"),
          ("PLS11V1", "La régulation tout ou rien")]


class PLP01V1(Auto):
    CHAP, KICK, TITRE = "PCM 1", "Première STL", "Variabilité et incertitude-type"

    def histo(self):
        rng = np.random.default_rng(3)
        vals = rng.normal(9.81, 0.05, 40)
        ax, lx, ly = self.axes([9.65, 9.97, 0.05], [0, 14, 2], xl=8, yl=3.6, xlab=r"g\ (\mathrm{m\cdot s^{-2}})", ylab=r"\text{effectif}")
        self.play(Create(ax), Write(lx), Write(ly))
        h, e = np.histogram(vals, bins=8, range=(9.65, 9.97))
        bars = VGroup(*[Rectangle(width=ax.c2p(e[1], 0)[0] - ax.c2p(e[0], 0)[0], height=max(0.01, ax.c2p(0, n)[1] - ax.c2p(0, 0)[1]), stroke_width=1, fill_color=BLEU, fill_opacity=0.7).move_to(ax.c2p((a + b) / 2, n / 2)) for a, b, n in zip(e, e[1:], h)])
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1))
        self.legende("Des mesures répétées se dispersent : c'est la variabilité de la mesure.")

    SPEC = [("t", "Une série de mesures"), ("x", histo), ("e",), ("t", "Incertitude-type de type A"),
            ("c", [r"\bar x=\frac{1}{n}\sum x_i", r"u(\bar x)=\frac{\sigma}{\sqrt n}"], {"size": 54, "align": ORIGIN}),
            ("l", "Type B : pour une mesure unique, à partir de la notice ou de la graduation (par exemple demi-graduation divisée par racine de 3)."),
            ("b", [r"u(\bar x)=\frac{\sigma}{\sqrt n}", tx("Type A : statistique ; type B : notice, graduation")])]


class PLP01V2(Auto):
    CHAP, KICK, TITRE = "PCM 1", "Première STL", "Écrire et comparer un résultat"
    SPEC = [("d", [(r"g=9{,}81\ \mathrm{m\cdot s^{-2}}\ ;\ u(g)=0{,}02\ \mathrm{m\cdot s^{-2}}", "On garde un ou deux chiffres significatifs pour l'incertitude, et la valeur arrondie au même rang."),
                   (r"z=\frac{|g-g_{ref}|}{u(g)}", "Écart normalisé avec la valeur de référence."), (r"z\leq2\ \Rightarrow\ \text{compatible}", "Critère usuel.")]),
            ("b", [tx("Valeur et incertitude au même rang décimal"), r"z=\frac{|x-x_{ref}|}{u(x)}\leq2"])]


class PLP08V1(Auto):
    CHAP, KICK, TITRE = "PCM 8", "Première STL", "Frottement fluide et viscosité"
    SPEC = [("t", "Une bille qui tombe dans un liquide"),
            ("g", {"xr": [0, 5, 1], "yr": [0, 1.2, 0.5], "xl": "t", "yl": "v", "f": [(lambda t: 1 - np.exp(-1.2 * t), BLEU, None), (lambda t: 1, JAUNE, r"v_{lim}")], "dom": [0, 5], "labx": 0.9,
                   "leg": "La force de frottement augmente avec la vitesse : la bille atteint une vitesse limite."}),
            ("c", [r"f=6\pi\,\eta\,r\,v\quad\text{(loi de Stokes)}"], {"top": DOWN * 0.6, "size": 48, "align": ORIGIN}),
            ("b", [r"f=6\pi\eta rv", tx("$\\eta$ : viscosité en $\\mathrm{Pa\\cdot s}$"), tx("Vitesse limite : forces qui se compensent")])]


class PLS01V1(Auto):
    CHAP, KICK, TITRE = "SPCL 1", "Première STL", "Sécurité et chimie verte"
    SPEC = [("c", [tx("Pictogrammes de danger, mentions H (danger) et P (prudence)."), tx("Fiche de données de sécurité : propriétés, risques, élimination."), tx("Équipement : blouse, lunettes, gants, hotte.")], {"size": 40}),
            ("l", "Chimie verte : moins de déchets, solvants moins toxiques, économie d'atomes, énergie économisée."),
            ("b", [tx("Lire étiquette et FDS avant de manipuler"), tx("Chimie verte : réduire déchets, toxicité et énergie")])]


class PLS04V1(Auto):
    CHAP, KICK, TITRE = "SPCL 4", "Première STL", "Tests d'ions"
    SPEC = [("c", [tx("Chlorure : précipité blanc avec le nitrate d'argent, qui noircit à la lumière."), tx("Cuivre(II) : précipité bleu avec la soude."),
                   tx("Fer(II) : précipité vert ; fer(III) : précipité rouille.")], {"size": 40}),
            ("b", [tx("$\\ce{Cl-}$ + $\\ce{Ag+}$ : blanc"), tx("$\\ce{Cu^{2+}}$, $\\ce{Fe^{2+}}$, $\\ce{Fe^{3+}}$ + $\\ce{HO-}$ : bleu, vert, rouille")])]


class PLS09V1(Auto):
    CHAP, KICK, TITRE = "SPCL 9", "Première STL", "L'appareil photographique"
    SPEC = [("c", [tx("Objectif : lentille convergente ; capteur : écran où se forme l'image réelle."), tx("Mise au point : on déplace l'objectif pour que l'image soit sur le capteur."),
                   tx("Diaphragme : règle la quantité de lumière et la profondeur de champ.")], {"size": 40}),
            ("c", [r"\frac{1}{\overline{OA'}}-\frac{1}{\overline{OA}}=\frac{1}{f'}"], {"top": DOWN * 1.0, "size": 48, "align": ORIGIN}),
            ("b", [tx("Objectif + capteur : modèle de la lentille et de l'écran"), tx("Mise au point : relation de conjugaison")])]


class PLS10V1(Auto):
    CHAP, KICK, TITRE = "SPCL 10", "Première STL", "La chaîne de mesure"
    SPEC = [("c", [tx("Grandeur à mesurer $\\to$ capteur $\\to$ conditionneur $\\to$ conversion numérique $\\to$ affichage"), tx("Caractéristiques d'un instrument : étendue, résolution, sensibilité, justesse.")], {"size": 38}),
            ("l", "Une courbe d'étalonnage relie la grandeur mesurée au signal du capteur."), ("b", [tx("Capteur, conditionneur, CAN, affichage"), tx("Étendue, résolution, sensibilité")])]


class PLS11V1(Auto):
    CHAP, KICK, TITRE = "SPCL 11", "Première STL", "Régulation tout ou rien"
    SPEC = [("g", {"xr": [0, 10, 2], "yr": [17, 23, 1], "xl": "t", "yl": r"\theta", "f": [(lambda t: 20 + 1.0 * np.sin(1.6 * t), BLEU, None), (lambda t: 21, ROUGE, None), (lambda t: 19, VERT, None)], "dom": [0, 10],
                   "leg": "Le chauffage s'allume sous le seuil bas et s'éteint au-dessus du seuil haut : la température oscille autour de la consigne."}),
            ("b", [tx("Tout ou rien : marche/arrêt entre deux seuils (hystérésis)"), tx("Simple, mais la grandeur oscille")])]
