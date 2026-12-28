from tb import *

VIDEOS = [("S204V1", "Rappels de maths : représenter un vecteur"),
          ("S204V2", "Rappels du collège : actions mécaniques et poids"),
          ("S204V3", "D’une action mécanique à une force"),
          ("S204V4", "Le principe d’inertie")]
C = 4


class S204V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Représenter un vecteur"

    def v(self):
        a = Arrow(LEFT * 2, RIGHT * 2 + UP * 1, buff=0, color=JAUNE, stroke_width=7)
        self.play(GrowArrow(a))
        self.legende("Un vecteur a une direction (la droite), un sens (la flèche) et une norme (la longueur, avec une échelle).")

    SPEC = [("t", "Direction, sens, norme"), ("x", v), ("b", [tx("Vecteur : direction, sens, norme")])]


class S204V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels du collège", "Actions et poids"
    SPEC = [("c", [tx("Action de contact (main qui pousse) ou à distance (aimant, Terre)"), r"P=m\times g\qquad g=9{,}81\ \mathrm{N\cdot kg^{-1}}"], {"size": 44, "align": ORIGIN}),
            ("b", [tx("Contact ou à distance"), r"P=mg"])]


class S204V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "D'une action mécanique à une force"

    def livre(self):
        tab = Line(LEFT * 3, RIGHT * 3, color=GRIS).shift(DOWN * 1)
        b = Rectangle(width=1.6, height=0.8, color=ORANGE, fill_opacity=0.6).next_to(tab, UP, buff=0)
        self.play(Create(tab), FadeIn(b))
        P = Arrow(b.get_center(), b.get_center() + DOWN * 1.6, buff=0, color=ROUGE, stroke_width=6); R = Arrow(b.get_center(), b.get_center() + UP * 1.6, buff=0, color=BLEU, stroke_width=6)
        self.play(GrowArrow(P), Write(mt(r"\overrightarrow{P}", size=40, color=ROUGE).next_to(P.get_end(), RIGHT)))
        self.play(GrowArrow(R), Write(mt(r"\overrightarrow{R}", size=40, color=BLEU).next_to(R.get_end(), RIGHT)))
        self.legende("Un livre posé sur une table : le poids et la réaction du support se compensent.")

    SPEC = [("t", "Modéliser par un vecteur force"), ("x", livre),
            ("e",), ("t", "Le principe des actions réciproques"), ("c", [r"\overrightarrow{F}_{A/B}=-\overrightarrow{F}_{B/A}"], {"size": 60, "align": ORIGIN}),
            ("l", "Si A agit sur B, B agit sur A avec une force de même valeur, de même direction et de sens opposé."),
            ("b", [tx("Force : point d'application, direction, sens, valeur (N)"), r"\overrightarrow{F}_{A/B}=-\overrightarrow{F}_{B/A}"])]


class S204V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Le principe d'inertie"
    SPEC = [("t", "Forces et mouvement"),
            ("c", [tx("Si les forces se compensent, le système est immobile ou en mouvement rectiligne uniforme."), tx("Réciproquement, un tel mouvement signifie que les forces se compensent.")], {"size": 40}),
            ("l", "Dans un bus qui freine, le passager continue tout droit : c'est l'inertie."),
            ("b", [r"\sum\overrightarrow{F}=\overrightarrow{0}\iff\text{immobile ou MRU}"])]
