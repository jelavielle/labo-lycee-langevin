from tb import *

VIDEOS = [("P106V1", "Rappels de maths : grandeurs algébriques et inverses"),
          ("P106V2", "Rappels de 2de : propagation rectiligne et réfraction"),
          ("P106V3", "Construire l’image d’un objet par une lentille convergente"),
          ("P106V4", "La relation de conjugaison"),
          ("P106V5", "Le grandissement")]
C = 6


def lentille(x, h=3.4, col=BLEU):
    return DoubleArrow([x, -h / 2, 0], [x, h / 2, 0], buff=0, color=col, stroke_width=4, tip_length=0.2)


class P106V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Grandeurs algébriques et inverses"
    SPEC = [("t", "Une grandeur algébrique a un signe"),
            ("c", [tx(r"On oriente l'axe dans le sens de la lumière (de gauche à droite)."), r"\overline{OA}=-30\ \mathrm{cm}\quad(A\ \text{à gauche de}\ O)",
                   r"\overline{OA'}=+60\ \mathrm{cm}\quad(A'\ \text{à droite})"], {"size": 42}),
            ("e",), ("t", "Calculer avec des inverses"),
            ("d", [(r"\frac{1}{x}=\frac{1}{a}+\frac{1}{b}", r"On cherche $x$."), (r"\frac{1}{x}=\frac{a+b}{a\,b}", "On met au même dénominateur."),
                   (r"x=\frac{a\,b}{a+b}", "On inverse.")]),
            ("b", [tx("Grandeur algébrique : signe donné par l'orientation"), r"\frac1x=\frac1a+\frac1b\iff x=\frac{ab}{a+b}"])]


class P106V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Propagation et réfraction"
    SPEC = [("t", "La réfraction"),
            ("c", [r"n_1\sin i_1=n_2\sin i_2", tx("La lumière change de direction en changeant de milieu.")], {"size": 50, "align": ORIGIN}),
            ("l", "C'est la réfraction qui permet aux lentilles de dévier la lumière."),
            ("b", [tx("Milieu homogène : propagation rectiligne"), r"n_1\sin i_1=n_2\sin i_2"])]


class P106V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Construire une image"

    def constr(self):
        axe = Line(LEFT * 6.5, RIGHT * 6.5, color=GRIS)
        f = 1.8
        self.play(Create(axe), Create(lentille(0)))
        self.play(FadeIn(Dot(LEFT * f, color=JAUNE)), FadeIn(Dot(RIGHT * f, color=JAUNE)), Write(mt("F", size=32, color=JAUNE).next_to(LEFT * f, DOWN)), Write(mt("F'", size=32, color=JAUNE).next_to(RIGHT * f, DOWN)))
        xa, ha = -4.2, 1.2
        AB = Arrow([xa, 0, 0], [xa, ha, 0], buff=0, color=ROUGE, stroke_width=6)
        self.play(GrowArrow(AB), Write(mt("AB", size=32, color=ROUGE).next_to(AB, LEFT)))
        xi = 1 / (1 / f + 1 / xa); hi = ha * xi / xa
        B = np.array([xa, ha, 0]); Bp = np.array([xi, hi, 0])
        r1 = VMobject(color=ORANGE).set_points_as_corners([B, [0, ha, 0], Bp])
        r2 = Line(B, Bp, color=ORANGE)
        r3 = VMobject(color=ORANGE).set_points_as_corners([B, [0, hi, 0], Bp])
        for r, l in [(r1, "Rayon parallèle à l'axe : il ressort en passant par F'."), (r2, "Rayon passant par O : il n'est pas dévié."), (r3, "Rayon passant par F : il ressort parallèle à l'axe.")]:
            self.play(Create(r)); self.legende(l, wait=0.8)
        self.play(GrowArrow(Arrow([xi, 0, 0], Bp, buff=0, color=ROUGE, stroke_width=6)), Write(mt("A'B'", size=32, color=ROUGE).next_to(Bp, DOWN)))
        self.legende("Les trois rayons se croisent en B' : l'image est réelle et renversée.")

    SPEC = [("t", "Trois rayons particuliers"), ("x", constr),
            ("b", [tx("Parallèle à l'axe $\\to$ passe par $F'$"), tx("Par $O$ : non dévié"), tx("Par $F$ $\\to$ ressort parallèle à l'axe")])]


class P106V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La relation de conjugaison"
    SPEC = [("t", "Relier position de l'objet et de l'image"),
            ("c", [r"\frac{1}{\overline{OA'}}-\frac{1}{\overline{OA}}=\frac{1}{f'}", tx(r"Vergence : $V = \dfrac{1}{f'}$ en dioptries ($\delta$), $f'$ en mètres", 36)], {"size": 54, "align": ORIGIN}),
            ("e",), ("t", "Exemple"),
            ("d", [(r"\frac{1}{\overline{OA'}}=\frac{1}{f'}+\frac{1}{\overline{OA}}", r"On isole $\dfrac{1}{\overline{OA'}}$."),
                   (r"\frac{1}{\overline{OA'}}=\frac{1}{0{,}20}+\frac{1}{-0{,}30}\approx1{,}67\ \mathrm{m^{-1}}", r"$f' = 20$ cm, objet à 30 cm devant."),
                   (r"\overline{OA'}\approx+0{,}60\ \mathrm{m}", "L'image est à 60 cm derrière la lentille.")]),
            ("b", [r"\frac{1}{\overline{OA'}}-\frac{1}{\overline{OA}}=\frac{1}{f'}", r"V=\frac{1}{f'}\ (\delta)"])]


class P106V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Le grandissement"
    SPEC = [("t", "Taille et sens de l'image"),
            ("c", [r"\gamma=\frac{\overline{A'B'}}{\overline{AB}}=\frac{\overline{OA'}}{\overline{OA}}"], {"size": 58, "align": ORIGIN}),
            ("c", [tx(r"$|\gamma| > 1$ : image agrandie ; $|\gamma| < 1$ : image réduite"), tx(r"$\gamma < 0$ : image renversée ; $\gamma > 0$ : image droite")], {"top": DOWN * 0.3}),
            ("l", r"Avec l'exemple précédent : $\gamma = \dfrac{0{,}60}{-0{,}30} = -2$ : image deux fois plus grande, renversée."),
            ("b", [r"\gamma=\frac{\overline{OA'}}{\overline{OA}}", tx("Signe : sens ; valeur absolue : taille")])]
