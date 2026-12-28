from tb import *

VIDEOS = [("S203V1", "Rappels de maths : vitesse moyenne et conversions"),
          ("S203V2", "Rappels du collège : mouvements et vitesse"),
          ("S203V3", "Système et référentiel"),
          ("S203V4", "Trajectoire et vecteur vitesse")]
C = 3


class S203V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Vitesse et conversions"
    SPEC = [("d", [(r"v=\frac{d}{\Delta t}", "Vitesse moyenne."), (r"1\ \mathrm{m\cdot s^{-1}}=3{,}6\ \mathrm{km\cdot h^{-1}}", "Pour passer des m/s aux km/h, on multiplie par 3,6."),
                   (r"90\ \mathrm{km\cdot h^{-1}}=\frac{90}{3{,}6}=25\ \mathrm{m\cdot s^{-1}}", "Exemple.")]),
            ("b", [r"v=\frac{d}{\Delta t}", tx("$\\times 3{,}6$ : m/s $\\to$ km/h")])]


class S203V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels du collège", "Mouvements"
    SPEC = [("c", [tx("Mouvement uniforme : vitesse constante"), tx("Accéléré : la vitesse augmente ; ralenti : elle diminue"), tx("Rectiligne : trajectoire droite ; circulaire : cercle")], {"size": 40}),
            ("b", [tx("Uniforme, accéléré, ralenti"), tx("Rectiligne, circulaire, curviligne")])]


class S203V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Système et référentiel"

    def train(self):
        tr = Rectangle(width=4, height=1.2, color=BLEU, fill_opacity=0.3).shift(LEFT * 3 + DOWN * 0.5)
        p = Dot(tr.get_center(), color=JAUNE, radius=0.15)
        self.play(Create(Line(LEFT * 7, RIGHT * 7, color=GRIS).shift(DOWN * 1.2)), FadeIn(tr), FadeIn(p))
        self.play(tr.animate.shift(RIGHT * 5), p.animate.shift(RIGHT * 5), run_time=3)
        self.legende("Le voyageur est immobile par rapport au train, en mouvement par rapport au quai.")

    SPEC = [("t", "Tout dépend du point de vue"), ("x", train),
            ("c", [tx("Système : l'objet étudié, souvent modélisé par un point."), tx("Référentiel : un objet de référence, un repère et une horloge.")], {"top": DOWN * 0.0, "size": 40}),
            ("b", [tx("Mouvement relatif : préciser le référentiel"), tx("Référentiel terrestre, géocentrique, héliocentrique")])]


class S203V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Trajectoire et vecteur vitesse"

    def chrono(self):
        P = [np.array([-5.5 + 1.5 * i, 2.0 - 0.08 * i * i, 0]) for i in range(8)]
        self.play(LaggedStart(*[FadeIn(Dot(p, color=WHITE)) for p in P], lag_ratio=0.1))
        v = Arrow(P[3], P[3] + 0.9 * (P[4] - P[3]), buff=0, color=JAUNE, stroke_width=6)
        self.play(GrowArrow(v), Write(mt(r"\overrightarrow{v}_3", size=38, color=JAUNE).next_to(v.get_end(), UP)))
        self.legende(r"$\overrightarrow{v}_3 = \dfrac{\overrightarrow{M_3M_4}}{\Delta t}$ : direction de $M_3M_4$, sens du mouvement, valeur $v = \dfrac{M_3M_4}{\Delta t}$.")

    SPEC = [("t", "Sur une chronophotographie"), ("x", chrono),
            ("b", [r"\overrightarrow{v}_i=\frac{\overrightarrow{M_iM_{i+1}}}{\Delta t}", tx("Trajectoire : ensemble des positions successives")])]
