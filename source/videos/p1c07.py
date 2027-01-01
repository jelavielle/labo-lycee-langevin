from tb import *

VIDEOS = [("P107V1", "Rappels de maths : géométrie dans l’espace et angles"),
          ("P107V2", "Rappels de 2de : électrons de valence et règle de l’octet"),
          ("P107V3", "Le schéma de Lewis"),
          ("P107V4", "La géométrie des molécules"),
          ("P107V5", "Électronégativité et polarité")]
C = 7


class P107V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Géométrie et angles"
    SPEC = [("t", "Formes à connaître"),
            ("c", [tx(r"Linéaire : angle de $180^\circ$"), tx(r"Plane triangulaire : $120^\circ$"), tx(r"Tétraédrique : $109{,}5^\circ$")], {"size": 42}),
            ("l", "Dans un tétraèdre, les quatre sommets sont à égale distance du centre et le plus loin possible les uns des autres."),
            ("b", [tx(r"$180^\circ$, $120^\circ$, $109{,}5^\circ$")])]


class P107V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Électrons de valence et octet"
    AVANT = [("t", "La couche de valence"),
             ("c", [r"\mathrm{H}:1s^1\qquad\mathrm{C}:1s^22s^22p^2\qquad\mathrm{O}:1s^22s^22p^4", tx("Électrons de valence : ceux de la dernière couche")], {"size": 42, "align": ORIGIN})]
    TITRE_ANIM = "La règle de l'octet"
    SPEC = [("t", "Dans une molécule"),
            ("c", [tx("Les atomes mettent des électrons en commun : ce sont les liaisons."), tx("L'hydrogène cherche 2 électrons externes : c'est la règle du duet.")]),
            ("b", [tx("H : 1 liaison ; C : 4 ; N : 3 ; O : 2"), tx("Règles du duet et de l'octet")])]


class P107V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Le schéma de Lewis"

    def eau(self):
        O = mt(r"\mathrm{O}", size=80); H1 = mt(r"\mathrm{H}", size=70).shift(LEFT * 2 + DOWN * 1.2); H2 = mt(r"\mathrm{H}", size=70).shift(RIGHT * 2 + DOWN * 1.2)
        l1 = Line(O.get_corner(DL) + RIGHT * 0.1, H1.get_corner(UR), color=WHITE, stroke_width=5); l2 = Line(O.get_corner(DR) + LEFT * 0.1, H2.get_corner(UL), color=WHITE, stroke_width=5)
        d1 = Line(LEFT * 0.35, RIGHT * 0.35, color=JAUNE, stroke_width=5).next_to(O, UP, buff=0.15)
        d2 = Line(DOWN * 0.3, UP * 0.3, color=JAUNE, stroke_width=5).next_to(O, LEFT, buff=0.15).shift(UP * 0.2)
        self.play(Write(O), Write(H1), Write(H2)); self.play(Create(l1), Create(l2))
        self.legende("Doublets liants : les liaisons O–H.")
        self.play(Create(d1), Create(d2)); self.legende("Doublets non liants (en jaune) : l'oxygène en porte deux. Il est entouré de 4 doublets : octet respecté.")

    SPEC = [("t", "La molécule d'eau"), ("x", eau), ("e",), ("t", "Méthode"),
            ("c", [tx("1. Compter les électrons de valence de tous les atomes."), tx("2. En déduire le nombre de doublets (diviser par 2)."),
                   tx("3. Placer les liaisons, puis les doublets non liants pour respecter duet et octet.")], {"size": 38}),
            ("b", [tx("Doublet liant : liaison ; doublet non liant : sur un seul atome"), tx("Lacune électronique : case vide (ex. $\\ce{BH3}$)")])]


class P107V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La géométrie des molécules"
    SPEC = [("t", "Compter les liaisons et les doublets"),
            ("c", [tx(r"$\ce{CH4}$ : 4 liaisons $\to$ tétraédrique"), tx(r"$\ce{NH3}$ : 3 liaisons + 1 doublet $\to$ pyramidale"),
                   tx(r"$\ce{H2O}$ : 2 liaisons + 2 doublets $\to$ coudée"), tx(r"$\ce{CO2}$ : 2 liaisons doubles $\to$ linéaire")], {"size": 40}),
            ("b", [tx("Géométrie : répulsion des doublets autour de l'atome central"), tx("Tétraédrique, pyramidale, coudée, linéaire")])]


class P107V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Électronégativité et polarité"

    def dip(self):
        H = Circle(radius=0.4, color=WHITE, fill_opacity=0.3).shift(LEFT * 1.2); Cl = Circle(radius=0.6, color=VERT, fill_opacity=0.4).shift(RIGHT * 1.2)
        self.play(FadeIn(H), FadeIn(Cl), Write(mt(r"\mathrm{H}", size=40).move_to(H)), Write(mt(r"\mathrm{Cl}", size=40).move_to(Cl)))
        self.play(Write(mt(r"\delta^+", size=40, color=ROUGE).next_to(H, UP)), Write(mt(r"\delta^-", size=40, color=BLEU).next_to(Cl, UP)))
        self.legende("Le chlore est plus électronégatif : il attire les électrons de la liaison. La liaison est polarisée.")

    SPEC = [("t", "Une liaison polarisée"), ("x", dip),
            ("l", "Une molécule est polaire si les charges partielles ne se compensent pas (barycentres des + et des − distincts)."),
            ("c", [tx(r"$\ce{H2O}$ (coudée) : polaire"), tx(r"$\ce{CO2}$ (linéaire) : apolaire, les polarités se compensent")], {"top": DOWN * 1.0}),
            ("b", [tx("Électronégativité : capacité à attirer les électrons d'une liaison"), tx("Polaire : charges partielles non compensées")])]
