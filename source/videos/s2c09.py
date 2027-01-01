from tb import *

VIDEOS = [("S209V1", "Rappels de maths : sinus d’un angle"),
          ("S209V2", "Rappels du collège : la lumière se propage en ligne droite"),
          ("S209V3", "La réfraction et la loi de Snell-Descartes"),
          ("S209V4", "La dispersion de la lumière blanche"),
          ("S209V5", "Les lentilles minces convergentes")]
C = 9


class S209V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Le sinus"
    SPEC = [("c", [r"\sin\alpha=\frac{\text{opposé}}{\text{hypoténuse}}", tx("Calculatrice en degrés ; $\\sin^{-1}$ (arcsin) pour retrouver l'angle.")], {"size": 48, "align": ORIGIN}),
            ("d", [(r"\sin r=0{,}50\ \Rightarrow\ r=\sin^{-1}(0{,}50)=30^\circ", "Exemple.")]), ("b", [r"\sin\alpha=\frac{opp}{hyp}", tx("$\\sin^{-1}$ : retrouver l'angle")])]


class S209V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels du collège", "Propagation rectiligne"
    SPEC = [("t", "La vitesse de la lumière"), ("c", [r"c=3{,}00\times10^{8}\ \mathrm{m\cdot s^{-1}}", tx("C'est la vitesse de la lumière dans le vide.")], {"size": 50, "align": ORIGIN}),
            ("b", [tx("Milieu homogène et transparent : propagation en ligne droite"), r"c=3{,}00\times10^8\ \mathrm{m\cdot s^{-1}}"])]


class S209V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La réfraction"

    def refr(self):
        top = Rectangle(width=9, height=3, stroke_width=0, fill_color="#0e1117", fill_opacity=0).shift(UP * 1.5)
        eau = Rectangle(width=9, height=3, stroke_width=0, fill_color=BLEU, fill_opacity=0.25).shift(DOWN * 1.5)
        n = DashedLine(UP * 3, DOWN * 3, color=GRIS)
        self.play(FadeIn(eau), Create(Line(LEFT * 4.5, RIGHT * 4.5, color=WHITE)), Create(n))
        i1, i2 = np.radians(50), np.arcsin(np.sin(np.radians(50)) / 1.33)
        r1 = Line(2.8 * np.array([-np.sin(i1), np.cos(i1), 0]), ORIGIN, color=JAUNE, stroke_width=5)
        r2 = Line(ORIGIN, 2.8 * np.array([np.sin(i2), -np.cos(i2), 0]), color=JAUNE, stroke_width=5)
        self.play(Create(r1)); self.play(Create(r2))
        self.play(Write(mt("i_1", size=36).move_to(1.0 * np.array([-0.25, 0.9, 0]))), Write(mt("i_2", size=36).move_to(1.1 * np.array([0.22, -0.95, 0]))))
        self.legende("En passant de l'air dans l'eau, le rayon se rapproche de la normale.")

    SPEC = [("t", "Changer de milieu"), ("x", refr), ("e",), ("t", "La loi de Snell-Descartes"),
            ("c", [r"n_1\,\sin i_1=n_2\,\sin i_2", tx(r"$n$ : indice de réfraction ($n_{air} = 1{,}00$ ; $n_{eau} = 1{,}33$)")], {"size": 50, "align": ORIGIN}),
            ("b", [r"n_1\sin i_1=n_2\sin i_2", tx("Angles mesurés par rapport à la normale")])]


class S209V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La dispersion"

    def prisme(self):
        pr = Polygon(LEFT * 1.5 + DOWN * 1.3, RIGHT * 1.5 + DOWN * 1.3, UP * 1.3, color=WHITE, fill_opacity=0.1)
        self.play(Create(pr)); self.play(Create(Line(LEFT * 6 + DOWN * 0.2, LEFT * 0.75 + UP * 0.0, color=WHITE, stroke_width=5)))
        cols = ["#ff0000", "#ff7f00", "#ffff00", "#00ff00", "#0000ff", "#8b00ff"]
        self.play(LaggedStart(*[Create(Line(RIGHT * 0.8 + UP * 0.0, RIGHT * 6 + DOWN * (0.3 + 0.35 * k), color=c, stroke_width=4)) for k, c in enumerate(cols)], lag_ratio=0.15))
        self.legende("L'indice dépend de la couleur : chaque radiation est déviée différemment. La lumière blanche est décomposée.")

    SPEC = [("t", "Le prisme"), ("x", prisme), ("b", [tx("Dispersion : l'indice dépend de la longueur d'onde"), tx("Lumière blanche : polychromatique")])]


class S209V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Les lentilles minces convergentes"
    SPEC = [("t", "Le grandissement"), ("c", [r"\gamma=\frac{A'B'}{AB}", tx("Il compare la taille de l'image à celle de l'objet.")], {"size": 52, "align": ORIGIN}),
            ("l", "Dans l'œil, le cristallin joue le rôle de la lentille et la rétine celui de l'écran."),
            ("b", [tx("Foyer image $F'$, distance focale $f'$"), r"\gamma=\frac{A'B'}{AB}"])]
