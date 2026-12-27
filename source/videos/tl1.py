from tb import *
# Terminale STL : vidéos propres à la filière (les autres chapitres réutilisent celles de Terminale spé)

VIDEOS = [("TLP01V1", "Stéréochimie : isomérie Z/E"),
          ("TLP01V2", "Stéréochimie : chiralité et énantiomères"),
          ("TLP08V1", "Énergies de liaison et énergie de réaction"),
          ("TLP08V2", "La loi de Hess"),
          ("TLS02V1", "Solubilité et produit de solubilité"),
          ("TLS02V2", "Prévoir une précipitation : comparer Q et Ks"),
          ("TLS03V1", "La spectroscopie de RMN du proton"),
          ("TLS04V1", "Mécanismes réactionnels : sites donneurs et accepteurs"),
          ("TLS05V1", "L’oscillateur masse-ressort"),
          ("TLS07V1", "La polarisation de la lumière et la loi de Malus"),
          ("TLS08V1", "Transmettre l’information : numérisation"),
          ("TLS09V1", "La boucle de régulation")]


class TLP01V1(Auto):
    CHAP, KICK, TITRE = "PCM 1", "Terminale STL", "Isomérie Z/E"
    SPEC = [("t", "Une double liaison bloque la rotation"),
            ("c", [mt(r"\mathrm{CH_3-CH=CH-CH_3}", size=52), tx("Les deux groupes méthyle du même côté : isomère Z ; de part et d'autre : isomère E.")], {"align": ORIGIN}),
            ("l", "Z/E : on compare, sur chaque carbone de la double liaison, le groupe prioritaire (numéro atomique le plus grand)."),
            ("b", [tx("Isomérie Z/E : double liaison C=C, deux groupes différents sur chaque carbone"), tx("Z : même côté ; E : opposés")])]


class TLP01V2(Auto):
    CHAP, KICK, TITRE = "PCM 1", "Terminale STL", "Chiralité et énantiomères"
    SPEC = [("t", "Non superposable à son image dans un miroir"),
            ("c", [tx("Un carbone lié à quatre groupes différents est asymétrique."), tx("Une molécule et son image non superposable sont des énantiomères."), tx("Deux énantiomères ont les mêmes propriétés physiques, sauf leur action sur la lumière polarisée.")], {"size": 38}),
            ("l", "En représentation de Cram : un trait plein dans le plan, un triangle plein vers l'avant, un triangle hachuré vers l'arrière."),
            ("b", [tx("Carbone asymétrique : 4 groupes différents"), tx("Énantiomères : images non superposables")])]


class TLP08V1(Auto):
    CHAP, KICK, TITRE = "PCM 8", "Terminale STL", "Énergies de liaison"
    SPEC = [("t", "Casser et former des liaisons"),
            ("d", [(r"\Delta_rH=\sum E_{\text{rompues}}-\sum E_{\text{formées}}", "Valable en phase gazeuse."),
                   (r"\ce{H2 + Cl2 -> 2\,HCl}", "Exemple."), (r"\Delta_rH=436+243-2\times432=-185\ \mathrm{kJ\cdot mol^{-1}}", "Négatif : réaction exothermique.")]),
            ("b", [r"\Delta_rH=\sum E_{\text{rompues}}-\sum E_{\text{formées}}", tx("$\\Delta_rH < 0$ : exothermique")])]


class TLP08V2(Auto):
    CHAP, KICK, TITRE = "PCM 8", "Terminale STL", "La loi de Hess"
    SPEC = [("t", "Additionner des réactions"),
            ("l", "Si une équation est la somme de plusieurs autres, son enthalpie de réaction est la somme de leurs enthalpies."),
            ("d", [(r"\Delta_rH=\sum\nu_i\,\Delta_fH^\circ(\text{produits})-\sum\nu_j\,\Delta_fH^\circ(\text{réactifs})", "Avec les enthalpies standard de formation.")], {"size": 40}),
            ("b", [tx("Loi de Hess : les enthalpies s'additionnent comme les équations"), tx("$\\Delta_fH^\\circ$ d'un corps simple : nulle")])]


class TLS02V1(Auto):
    CHAP, KICK, TITRE = "SPCL 2", "Terminale STL", "Produit de solubilité"
    SPEC = [("t", "Un équilibre de dissolution"),
            ("c", [ce(r"AgCl_{(s)} <=> Ag^+_{(aq)} + Cl^-_{(aq)}", 48), mt(r"K_s=[\mathrm{Ag^+}]_{eq}\,[\mathrm{Cl^-}]_{eq}", size=50)], {"align": ORIGIN}),
            ("d", [(r"K_s=s^{2}\ \Rightarrow\ s=\sqrt{K_s}", r"Solubilité $s$ dans l'eau pure (en $\mathrm{mol\cdot L^{-1}}$).")]),
            ("b", [r"K_s=[\mathrm{Ag^+}][\mathrm{Cl^-}]", r"s=\sqrt{K_s}\ \text{(type AB)}", r"\mathrm{p}K_s=-\log K_s"])]


class TLS02V2(Auto):
    CHAP, KICK, TITRE = "SPCL 2", "Terminale STL", "Prévoir une précipitation"
    SPEC = [("t", "Comparer Q et Ks"),
            ("c", [tx(r"$Q < K_s$ : pas de précipité"), tx(r"$Q = K_s$ : solution saturée"), tx(r"$Q > K_s$ : un précipité se forme")], {"size": 44}),
            ("l", "Effet d'ion commun : ajouter un ion déjà présent diminue la solubilité."),
            ("b", [tx("Précipité si $Q > K_s$"), tx("Ion commun : solubilité plus faible")])]


class TLS03V1(Auto):
    CHAP, KICK, TITRE = "SPCL 3", "Terminale STL", "La RMN du proton"
    SPEC = [("t", "Ce que dit un spectre de RMN"),
            ("c", [tx("Déplacement chimique $\\delta$ (ppm) : l'environnement du proton."), tx("Courbe d'intégration : le nombre de protons équivalents."),
                   tx("Multiplicité : $n$ protons voisins donnent $n+1$ pics (règle des $n+1$).")], {"size": 38}),
            ("l", r"Éthanol $\ce{CH3-CH2-OH}$ : un triplet (3 H), un quadruplet (2 H) et un singulet (1 H)."),
            ("b", [tx("$\\delta$ : environnement ; intégration : nombre de H"), tx("$n$ voisins $\\Rightarrow$ $n+1$ pics")])]


class TLS04V1(Auto):
    CHAP, KICK, TITRE = "SPCL 4", "Terminale STL", "Mécanismes réactionnels"
    SPEC = [("t", "Des flèches courbes"),
            ("c", [tx("Site donneur : riche en électrons (doublet non liant, liaison double)."), tx("Site accepteur : pauvre en électrons (atome $\\delta+$)."),
                   tx("La flèche courbe va du site donneur vers le site accepteur.")], {"size": 40}),
            ("l", "Substitution nucléophile, addition, élimination : chaque étape se lit avec les mêmes flèches."),
            ("b", [tx("Flèche : du donneur vers l'accepteur"), tx("Nucléophile : donneur ; électrophile : accepteur")])]


class TLS05V1(Auto):
    CHAP, KICK, TITRE = "SPCL 5", "Terminale STL", "L'oscillateur masse-ressort"

    def osc(self):
        t = ValueTracker(0)
        wall = Line(UP * 1, DOWN * 1, color=WHITE, stroke_width=6).shift(LEFT * 5)
        x = lambda: 1.5 * np.cos(2 * t.get_value())
        m = always_redraw(lambda: Square(side_length=1, color=ORANGE, fill_opacity=0.7).move_to([0.5 + x(), 0, 0]))
        sp = always_redraw(lambda: ParametricFunction(lambda u: np.array([-5 + u * (5 + x()), 0.25 * np.sin(14 * PI * u), 0]), t_range=[0, 1], color=GRIS))
        self.add(wall, sp, m)
        self.play(t.animate.set_value(2 * PI), run_time=6, rate_func=linear)
        self.legende("Sans frottement, l'oscillation est sinusoïdale ; sa période ne dépend pas de l'amplitude.")

    SPEC = [("t", "Une masse accrochée à un ressort"), ("x", osc),
            ("c", [r"T_0=2\pi\sqrt{\frac{m}{k}}"], {"top": DOWN * 1.4, "size": 56, "align": ORIGIN}),
            ("b", [r"T_0=2\pi\sqrt{\frac mk}", tx("Échange $E_c \\leftrightarrow E_{pe}$ ; frottements : amortissement")])]


class TLS07V1(Auto):
    CHAP, KICK, TITRE = "SPCL 7", "Terminale STL", "Polarisation de la lumière"
    SPEC = [("t", "Un polariseur et un analyseur"),
            ("c", [tx("La lumière naturelle n'est pas polarisée ; un polariseur ne laisse passer qu'une direction de vibration.")], {"size": 40}),
            ("g", {"xr": [0, 180, 30], "yr": [0, 1.1, 0.5], "xl": r"\theta\ (^\circ)", "yl": r"I/I_0", "f": [(lambda a: np.cos(np.radians(a)) ** 2, BLEU, r"I=I_0\cos^2\theta")], "dom": [0, 180], "labx": 0.25,
                   "leg": "Loi de Malus : l'intensité transmise s'annule quand polariseur et analyseur sont croisés."}),
            ("b", [r"I=I_0\cos^2\theta", tx("Croisés ($90^\\circ$) : extinction")])]


class TLS08V1(Auto):
    CHAP, KICK, TITRE = "SPCL 8", "Terminale STL", "Numériser un signal"
    SPEC = [("t", "Échantillonner et quantifier"),
            ("g", {"xr": [0, 10, 1], "yr": [-1.2, 1.2, 1], "xl": "t", "yl": "u", "f": [(lambda t: np.sin(1.2 * t), BLEU, None), (lambda t: np.round(4 * np.sin(1.2 * np.floor(t * 2) / 2)) / 4, JAUNE, None)], "dom": [0, 10],
                   "leg": "On prélève la tension à intervalles réguliers (échantillonnage) et on arrondit chaque valeur à un niveau (quantification)."}),
            ("c", [r"q=\frac{U_{plage}}{2^{n}}", tx("Shannon : $f_e > 2\\,f_{max}$")], {"top": DOWN * 0.5, "size": 46, "align": ORIGIN}),
            ("b", [r"q=\frac{U}{2^n}", tx("$f_e > 2 f_{max}$"), tx("Débit binaire : $n \\times f_e$ par voie")])]


class TLS09V1(Auto):
    CHAP, KICK, TITRE = "SPCL 9", "Terminale STL", "La boucle de régulation"
    SPEC = [("t", "Maintenir une grandeur à une consigne"),
            ("c", [tx("Capteur : mesure la grandeur réglée (ex. température)."), tx("Comparateur : calcule l'écart entre consigne et mesure."),
                   tx("Correcteur : commande l'actionneur (ex. résistance chauffante).")], {"size": 40}),
            ("g", {"xr": [0, 10, 2], "yr": [0, 1.3, 0.5], "xl": "t", "yl": r"\theta", "f": [(lambda t: 1 - np.exp(-0.6 * t) * np.cos(1.5 * t), BLEU, None), (lambda t: 1, JAUNE, None)], "dom": [0, 10],
                   "leg": "La grandeur réglée rejoint la consigne (en jaune), parfois après un dépassement."}),
            ("b", [tx("Capteur, comparateur, correcteur, actionneur"), tx("Qualités : précision, rapidité, stabilité")])]
