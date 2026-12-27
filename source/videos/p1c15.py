from tb import *

VIDEOS = [("P115V1", "Rappels de maths : vecteur unitaire et inverse du carré"),
          ("P115V2", "Rappels de 2de : interaction gravitationnelle et poids"),
          ("P115V3", "La loi de Coulomb"),
          ("P115V4", "Champ électrique et champ de gravitation"),
          ("P115V5", "Lignes de champ")]
C = 15


class P115V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Inverse du carré de la distance"
    SPEC = [("g", {"xr": [0.5, 4, 1], "yr": [0, 4, 1], "xl": "d", "yl": "F", "f": [(lambda d: 1 / d ** 2, BLEU, r"F\propto\frac{1}{d^{2}}")], "dom": [0.5, 4], "labx": 0.3,
                   "leg": "Si la distance double, la force est divisée par 4 ; si elle triple, par 9."}),
            ("b", [r"F\propto\frac{1}{d^2}", tx("Vecteur unitaire : norme 1, indique une direction")])]


class P115V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Gravitation et poids"
    SPEC = [("t", "L'interaction gravitationnelle"), ("c", [r"F=G\,\frac{m_A\,m_B}{d^{2}}", tx(r"$G = 6{,}67\times10^{-11}\ \mathrm{N\cdot m^2\cdot kg^{-2}}$")], {"size": 52, "align": ORIGIN}),
            ("l", "Le poids d'un objet à la surface de la Terre est presque égal à la force d'attraction gravitationnelle de la Terre."),
            ("b", [r"F=G\frac{m_Am_B}{d^2}", r"P=mg"])]


class P115V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La loi de Coulomb"

    def charges(self):
        a = Circle(radius=0.45, color=ROUGE, fill_opacity=0.5).shift(LEFT * 2.5); b = Circle(radius=0.45, color=BLEU, fill_opacity=0.5).shift(RIGHT * 2.5)
        self.play(FadeIn(a), FadeIn(b), Write(mt("q_A>0", size=34).next_to(a, DOWN)), Write(mt("q_B<0", size=34).next_to(b, DOWN)))
        self.play(GrowArrow(Arrow(a.get_right(), a.get_right() + RIGHT * 1.5, buff=0, color=JAUNE)), GrowArrow(Arrow(b.get_left(), b.get_left() + LEFT * 1.5, buff=0, color=JAUNE)))
        self.legende("Deux charges de signes opposés s'attirent ; de même signe, elles se repoussent.")

    SPEC = [("t", "Interaction entre deux charges"), ("x", charges),
            ("c", [r"F=k\,\frac{|q_A|\,|q_B|}{d^{2}}\qquad k=9{,}0\times10^{9}\ \mathrm{N\cdot m^2\cdot C^{-2}}"], {"top": DOWN * 1.6, "size": 44, "align": ORIGIN}),
            ("b", [r"F=k\frac{|q_A||q_B|}{d^2}", tx("Signes opposés : attraction ; même signe : répulsion")])]


class P115V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Champ électrique et champ de gravitation"
    SPEC = [("t", "Une force par unité de charge ou de masse"),
            ("c", [r"\vec F=q\,\vec E\qquad(E\ \text{en}\ \mathrm{V\cdot m^{-1}})", r"\vec F=m\,\vec{\mathcal G}\qquad(\mathcal G\ \text{en}\ \mathrm{N\cdot kg^{-1}})"], {"size": 48, "align": ORIGIN}),
            ("l", "Le champ décrit l'effet qu'aurait une charge (ou une masse) placée en ce point."),
            ("e",), ("t", "Le condensateur plan"),
            ("c", [r"E=\frac{U}{d}", tx("Entre deux plaques chargées, le champ est uniforme, dirigé de la plaque $+$ vers la plaque $-$.")], {"size": 50, "align": ORIGIN}),
            ("b", [r"\vec F=q\vec E", r"\vec F=m\vec{\mathcal G}", r"E=\frac Ud"])]


class P115V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Lignes de champ"

    def lignes(self):
        q = Dot(LEFT * 3, color=ROUGE, radius=0.18)
        r = VGroup(*[Arrow(LEFT * 3 + 0.35 * np.array([np.cos(k * PI / 6), np.sin(k * PI / 6), 0]), LEFT * 3 + 2.0 * np.array([np.cos(k * PI / 6), np.sin(k * PI / 6), 0]), buff=0, color=JAUNE, stroke_width=3) for k in range(12)])
        self.play(FadeIn(q)); self.play(LaggedStart(*[GrowArrow(x) for x in r], lag_ratio=0.05))
        self.play(Write(tx("charge positive : champ radial, sortant", 28).next_to(q, DOWN, buff=2.2)))
        pa = Line(UP * 1.4, UP * 1.4 + RIGHT * 4, color=ROUGE, stroke_width=6).shift(RIGHT * 1); pb = pa.copy().shift(DOWN * 2.8).set_color(BLEU)
        u = VGroup(*[Arrow(pa.get_start() + RIGHT * x + DOWN * 0.1, pb.get_start() + RIGHT * x + UP * 0.1, buff=0, color=JAUNE, stroke_width=3) for x in np.linspace(0.4, 3.6, 5)])
        self.play(Create(pa), Create(pb), LaggedStart(*[GrowArrow(x) for x in u], lag_ratio=0.1))
        self.play(Write(tx("condensateur : champ uniforme", 28).next_to(pb, DOWN)))
        self.legende("Le vecteur champ est tangent aux lignes de champ ; des lignes parallèles et régulièrement espacées : champ uniforme.")

    SPEC = [("t", "Visualiser un champ"), ("x", lignes), ("b", [tx("Champ tangent aux lignes de champ"), tx("Uniforme : lignes parallèles, équidistantes")])]
