from tb import *

VIDEOS = [("P102V1", "Rappels de maths : droite passant par l’origine"),
          ("P102V2", "Rappels de 2de : transformation chimique et équation"),
          ("P102V3", "Le tableau d’avancement"),
          ("P102V4", "Réactif limitant et mélange stœchiométrique"),
          ("P102V5", "Dosage par étalonnage : loi de Beer-Lambert")]
C = 2


class P102V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Droite passant par l'origine"
    SPEC = [("g", {"xr": [0, 5, 1], "yr": [0, 4, 1], "xl": "x", "yl": "y", "f": [(lambda x: 0.8 * x, BLEU, r"y=k\,x")],
                   "leg": r"Proportionnalité : droite passant par l'origine, de coefficient directeur $k = \dfrac{\Delta y}{\Delta x}$."}),
            ("e",), ("t", "Lire une valeur"),
            ("d", [(r"y_0=k\,x_0\ \Rightarrow\ x_0=\frac{y_0}{k}", "Par le calcul…"), (r"y_0=2{,}4,\ k=0{,}80\ \Rightarrow\ x_0=3{,}0", "…ou par lecture graphique.")]),
            ("b", [r"y=kx", r"k=\frac{\Delta y}{\Delta x}", r"x_0=\frac{y_0}{k}"])]


class P102V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Transformation chimique et équation"
    SPEC = [("t", "Ajuster une équation"),
            ("d", [(r"\ce{CH4 + O2 -> CO2 + H2O}", "Les éléments doivent se conserver…"),
                   (r"\ce{CH4 + 2\,O2 -> CO2 + 2\,H2O}", "…on ajuste avec des coefficients stœchiométriques.")]),
            ("l", "Il y a autant d'atomes de chaque élément, et autant de charges, de chaque côté."),
            ("e",), ("t", "Réactifs et produits"),
            ("c", [tx("Réactifs : espèces consommées (à gauche)"), tx("Produits : espèces formées (à droite)"), tx("Espèce spectatrice : présente mais non transformée")]),
            ("b", [tx("Conservation des éléments et des charges"), tx("Coefficients stœchiométriques : les plus petits entiers possibles")])]


class P102V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Le tableau d'avancement"

    def tableau(self):
        eq = ce(r"2\,Al + 3\,S -> Al2S3", 48).shift(UP * 1.8)
        self.play(Write(eq))
        T = Table([["0{,}40", "0{,}45", "0"], ["0{,}40-2x", "0{,}45-3x", "x"], ["0{,}10", "0", "0{,}15"]],
                  row_labels=[tx("initial", 30), tx(r"en cours", 30), tx(r"final", 30)], include_outer_lines=True,
                  line_config={"stroke_color": GRIS}, element_to_mobject=lambda s: mt(s, size=36)).scale(0.78).next_to(eq, DOWN, buff=0.5)
        self.play(Create(T.get_horizontal_lines()), Create(T.get_vertical_lines()), Write(T.get_row_labels()))
        for r in range(1, 4):
            self.play(*[Write(T.get_entries((r, k))) for k in range(1, 4)])
            self.wait(0.6)
        self.legende(r"L'avancement $x$ (en mol) mesure la progression. Chaque quantité varie de coefficient $\times\,x$.")
        self.legende(r"$0{,}45 - 3x = 0$ donne $x = 0{,}15$ mol ; $0{,}40 - 2x = 0$ donne $0{,}20$ mol : on garde $x_{max} = 0{,}15$ mol.")

    SPEC = [("t", "Suivre les quantités"), ("x", tableau),
            ("b", [tx("Ligne « en cours » : $n_0 - a\\,x$ pour un réactif, $+c\\,x$ pour un produit"), tx("$x_{max}$ : la plus petite valeur qui annule un réactif")])]


class P102V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Réactif limitant et stœchiométrie"
    SPEC = [("t", "Le réactif limitant"),
            ("c", [tx("C'est le réactif entièrement consommé à l'état final."), tx("Il fixe l'avancement maximal et les quantités de produits."),
                   tx("L'autre réactif est en excès.")]),
            ("e",), ("t", "Le mélange stœchiométrique"),
            ("d", [(r"\ce{a\,A + b\,B -> produits}", "Pour une réaction quelconque…"),
                   (r"\frac{n_0(\mathrm{A})}{a}=\frac{n_0(\mathrm{B})}{b}", r"…si les réactifs sont dans ces proportions, ils sont \textbf{tous} épuisés.")]),
            ("l", "C'est la condition réalisée à l'équivalence d'un titrage."),
            ("b", [tx("Limitant : épuisé en premier"), r"\frac{n_0(A)}{a}=\frac{n_0(B)}{b}\ :\ \text{stœchiométrique}"])]


class P102V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Dosage par étalonnage"
    QUESTION = "Quelle est la concentration d'un sirop de menthe ?"
    SPEC = [("t", "Absorbance et loi de Beer-Lambert"),
            ("c", [r"A=k\times c", tx(r"$A$ : absorbance (sans unité), mesurée au spectrophotomètre"), tx(r"à la longueur d'onde du maximum d'absorption")], {"align": ORIGIN}),
            ("e",), ("t", "Une gamme d'étalonnage"),
            ("g", {"xr": [0, 10, 2], "yr": [0, 1.2, 0.2], "xl": r"c\ (\mathrm{\mu mol\cdot L^{-1}})", "yl": "A", "f": [(lambda c: 0.1 * c, BLEU, None)], "dom": [0, 10],
                   "leg": r"Les solutions étalons donnent une droite : on y lit la concentration de la solution inconnue."}),
            ("b", [r"A=k\,c", tx("Gamme d'étalonnage $\\to$ droite $A = f(c)$ $\\to$ lecture de $c$")])]
