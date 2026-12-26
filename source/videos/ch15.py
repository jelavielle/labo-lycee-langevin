from tb import *

VIDEOS = [("C15V1", "Rappels de maths : tangente, petits angles et triangles semblables"),
          ("C15V2", "Rappels de 1re : la lentille mince convergente"),
          ("C15V3", "Le principe de la lunette afocale"),
          ("C15V4", "Le grossissement"),
          ("C15V5", "Le cercle oculaire")]


def lentille(x, h=2.6, col=BLEU):
    return VGroup(DoubleArrow([x, -h / 2, 0], [x, h / 2, 0], buff=0, color=col, stroke_width=4, tip_length=0.2))


class C15V1(Lecon):
    CHAP, KICK, TITRE = 15, "Rappels de maths", "Tangente et triangles semblables"

    def construct(self):
        self.ouverture()
        self.titre_haut("Tangente d'un angle")
        A, B, Cc = LEFT * 4 + DOWN * 1.5, RIGHT * 2 + DOWN * 1.5, RIGHT * 2 + UP * 1.0
        tri = Polygon(A, B, Cc, color=WHITE)
        self.play(Create(tri))
        arc = Arc(radius=1.0, start_angle=0, angle=np.arctan(2.5 / 6), arc_center=A, color=JAUNE)
        self.play(Create(arc), Write(mt(r"\theta", size=40, color=JAUNE).next_to(arc, RIGHT, buff=0.1)))
        self.play(Write(tx("adjacent", 30, BLEU).next_to(Line(A, B), DOWN)), Write(tx("opposé", 30, ROUGE).next_to(Line(B, Cc), RIGHT)))
        f = mt(r"\tan\theta=\frac{\text{opposé}}{\text{adjacent}}", size=48).to_corner(UR, buff=0.8).shift(DOWN * 0.5)
        self.play(Write(f))
        self.legende(r"Pour un petit angle exprimé en radians : $\tan\theta \approx \theta$.")
        self.efface()
        self.titre_haut("Triangles semblables (Thalès)")
        O = ORIGIN + DOWN * 1.5
        big = Polygon(O + LEFT * 5, O, O + LEFT * 5 + UP * 3, color=GRIS)
        sm = Polygon(O + LEFT * 2.5, O, O + LEFT * 2.5 + UP * 1.5, color=JAUNE)
        self.play(Create(big)); self.play(Create(sm))
        self.legende("Mêmes angles : les côtés sont proportionnels. C'est ce qui donne la relation de grandissement d'une lentille.")
        self.bilan([r"\tan\theta=\frac{\text{opp}}{\text{adj}}\approx\theta", tx("Triangles semblables : côtés proportionnels")])


class C15V2(Lecon):
    CHAP, KICK, TITRE = 15, "Rappels de 1re", "La lentille mince convergente"

    def construct(self):
        self.ouverture()
        self.titre_haut("Construire l'image d'un objet")
        axe = Line(LEFT * 6.5, RIGHT * 6.5, color=GRIS)
        L = lentille(0, 3.6)
        f = 1.8
        F, Fp = LEFT * f, RIGHT * f
        self.play(Create(axe), Create(L))
        self.play(FadeIn(Dot(F, color=JAUNE)), FadeIn(Dot(Fp, color=JAUNE)), Write(mt("F", size=32, color=JAUNE).next_to(F, DOWN)), Write(mt("F'", size=32, color=JAUNE).next_to(Fp, DOWN)))
        xa, ha = -4.2, 1.2
        AB = Arrow([xa, 0, 0], [xa, ha, 0], buff=0, color=ROUGE, stroke_width=6)
        self.play(GrowArrow(AB), Write(mt("AB", size=32, color=ROUGE).next_to(AB, LEFT)))
        xi = 1 / (1 / f + 1 / xa); hi = ha * xi / xa
        B = np.array([xa, ha, 0]); Bp = np.array([xi, hi, 0])
        r1 = VMobject(color=ORANGE).set_points_as_corners([B, [0, ha, 0], Bp + (Bp - np.array([0, ha, 0])) * 0.3])
        r2 = Line(B, Bp + (Bp - B) * 0.25, color=ORANGE)
        self.play(Create(r1)); self.legende("Un rayon parallèle à l'axe ressort en passant par le foyer image $F'$.", wait=0.8)
        self.play(Create(r2)); self.legende("Un rayon passant par le centre optique $O$ n'est pas dévié.", wait=0.8)
        ApBp = Arrow([xi, 0, 0], Bp, buff=0, color=ROUGE, stroke_width=6)
        self.play(GrowArrow(ApBp), Write(mt("A'B'", size=32, color=ROUGE).next_to(ApBp, RIGHT)))
        self.legende("L'image est renversée ; elle est réelle (on peut la recueillir sur un écran).")
        self.efface()
        self.titre_haut("Les relations")
        self.colonne([r"\frac{1}{\overline{OA'}}-\frac{1}{\overline{OA}}=\frac{1}{f'}", r"\gamma=\frac{\overline{A'B'}}{\overline{AB}}=\frac{\overline{OA'}}{\overline{OA}}", r"V=\frac{1}{f'}\ \ (\delta)"], size=46, align=ORIGIN)
        self.legende("Grandeurs algébriques : orientées dans le sens de la lumière. Un objet à l'infini donne une image dans le plan focal image.")
        self.bilan([r"\frac{1}{\overline{OA'}}-\frac{1}{\overline{OA}}=\frac{1}{f'}", r"\gamma=\frac{\overline{OA'}}{\overline{OA}}", tx("Objet à l'infini : image dans le plan focal image")])


class C15V3(Lecon):
    CHAP, KICK, TITRE = 15, "Cours", "Le principe de la lunette afocale"
    QUESTION = "Comment voir plus grand un astre très lointain ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Deux lentilles convergentes")
        f1, f2 = 4.6, 1.5
        x1 = -4.0; x2 = x1 + f1 + f2
        axe = Line(LEFT * 7, RIGHT * 7, color=GRIS)
        L1 = lentille(x1, 3.4, BLEU); L2 = lentille(x2, 2.2, VERT)
        self.play(Create(axe), Create(L1), Create(L2))
        self.play(Write(tx(r"objectif $L_1$", 28, BLEU).next_to(L1, DOWN)), Write(tx(r"oculaire $L_2$", 28, VERT).next_to(L2, DOWN)))
        F = np.array([x1 + f1, 0, 0])
        self.play(FadeIn(Dot(F, color=JAUNE)), Write(mt(r"F_1'=F_2", size=30, color=JAUNE).next_to(F, DOWN, buff=0.25)))
        self.legende(r"Lunette \textbf{afocale} : le foyer image de l'objectif est confondu avec le foyer objet de l'oculaire.")
        th = 0.12
        hi = -f1 * np.tan(th)
        Bp = np.array([x1 + f1, hi, 0])
        rays = VGroup()
        for y in (1.2, 0.0, -1.0):
            p0 = np.array([x1 - 3, y + 3 * np.tan(th), 0]); p1 = np.array([x1, y, 0])
            # après L1 : vers B'
            d = Bp - p1; p2 = p1 + d / d[0] * (x2 - x1) if d[0] != 0 else p1
            # après L2 : rayons parallèles, direction donnée par le rayon passant par O2
            dirn = normalize(np.array([x2, 0, 0]) - Bp)
            p3 = p2 + dirn * 2.5
            rays.add(VMobject(color=ORANGE, stroke_width=3).set_points_as_corners([p0, p1, p2, p3]))
        self.play(Create(rays), run_time=3)
        ApBp = Arrow([x1 + f1, 0, 0], Bp, buff=0, color=ROUGE, stroke_width=5)
        self.play(GrowArrow(ApBp), Write(mt(r"A_1B_1", size=30, color=ROUGE).next_to(ApBp, LEFT, buff=0.1)))
        self.legende(r"L'objectif forme une image intermédiaire $A_1B_1$ dans son plan focal image…")
        self.legende(r"…que l'oculaire renvoie à l'infini : l'œil observe \textbf{sans accommoder}, avec un angle plus grand.")
        self.bilan([tx("Objectif : grande focale ; oculaire : petite focale"), tx(r"Afocale : $F_1' = F_2$"), tx("Objet à l'infini $\\to$ image à l'infini")])


class C15V4(Lecon):
    CHAP, KICK, TITRE = 15, "Cours", "Le grossissement"

    def construct(self):
        self.ouverture()
        self.titre_haut("Définition")
        G = mt(r"G=\frac{\theta'}{\theta}", size=72)
        self.play(Write(G)); self.boite(G)
        self.legende(r"$\theta$ : angle sous lequel on voit l'astre à l'œil nu ; $\theta'$ : angle sous lequel on le voit dans la lunette.")
        self.efface()
        self.titre_haut("Le calcul")
        self.derivation([(r"\tan\theta=\frac{A_1B_1}{f_1'}\approx\theta", r"Dans le triangle formé avec l'objectif."),
                         (r"\tan\theta'=\frac{A_1B_1}{f_2'}\approx\theta'", r"Dans le triangle formé avec l'oculaire."),
                         (r"G=\frac{\theta'}{\theta}=\frac{f_1'}{f_2'}", r"$A_1B_1$ se simplifie.")])
        self.legende(r"Exemple : $f_1' = 900$ mm et $f_2' = 20$ mm donnent $G = 45$.")
        self.bilan([r"G=\frac{\theta'}{\theta}", r"G=\frac{f_1'}{f_2'}", tx("Grand grossissement : objectif de grande focale, oculaire de petite focale")])


class C15V5(Lecon):
    CHAP, KICK, TITRE = 15, "Cours", "Le cercle oculaire"

    def construct(self):
        self.ouverture()
        self.titre_haut("Où placer l'œil ?")
        f1, f2 = 4.6, 1.5
        x1 = -4.5; x2 = x1 + f1 + f2
        axe = Line(LEFT * 7, RIGHT * 7, color=GRIS)
        L1 = lentille(x1, 3.4, BLEU); L2 = lentille(x2, 2.2, VERT)
        self.play(Create(axe), Create(L1), Create(L2))
        xc = x2 + f2 * (f1 + f2) / f1          # image de l'objectif par l'oculaire
        hc = 1.6 * f2 / f1
        rays = VGroup(*[Line([x1, y, 0], [xc, -y * f2 / f1, 0], color=ORANGE, stroke_width=3) for y in (1.6, -1.6)])
        self.play(Create(rays))
        self.legende("Les rayons issus du bord de l'objectif et passant par le centre de l'oculaire ne sont pas déviés.")
        c = Line([xc, -hc, 0], [xc, hc, 0], color=JAUNE, stroke_width=8)
        self.play(Create(c), Write(tx("cercle oculaire", 30, JAUNE).next_to(c, UP)))
        self.legende("Le cercle oculaire est l'image de l'objectif par l'oculaire : toute la lumière entrée dans la lunette y passe.")
        self.legende("On y place la pupille de l'œil pour recevoir le maximum de lumière.")
        self.bilan([tx("Cercle oculaire : image de l'objectif par l'oculaire"), tx("Position de l'œil pour une luminosité maximale")])
