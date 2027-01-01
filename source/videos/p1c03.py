from tb import *

VIDEOS = [("P103V1", "Rappels de maths : égalité de deux rapports"),
          ("P103V2", "Rappels de 2de : ions et conservation de la charge"),
          ("P103V3", "Oxydants, réducteurs et demi-équations"),
          ("P103V4", "Le titrage colorimétrique"),
          ("P103V5", "Exploiter l’équivalence")]
C = 3


class P103V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Égalité de deux rapports"
    SPEC = [("t", "Isoler une inconnue"),
            ("d", [(r"\frac{c_1\,V_1}{a}=\frac{c_2\,V_2}{b}", r"On cherche $c_1$."),
                   (r"c_1\,V_1=\frac{a}{b}\,c_2\,V_2", r"On multiplie les deux membres par $a$."),
                   (r"c_1=\frac{a\,c_2\,V_2}{b\,V_1}", r"On divise par $V_1$.")]),
            ("l", "Vérifie toujours l'homogénéité : les volumes doivent être dans la même unité."),
            ("b", [r"\frac{x}{a}=\frac{y}{b}\iff x=\frac{a\,y}{b}"])]


class P103V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Ions et charge électrique"
    AVANT = [("t", "Des atomes aux ions"),
             ("c", [ce(r"Na -> Na+ + e-", 48), ce(r"Cl + e- -> Cl-", 48), ce(r"Cu -> Cu^{2+} + 2e-", 48)], {"align": ORIGIN}),
             ("l", "Un cation a perdu des électrons, un anion en a gagné.")]
    TITRE_ANIM = "Des électrons passent d'une espèce à l'autre"
    SPEC = [("b", [tx("Cation : électrons perdus ; anion : électrons gagnés"), tx("Une équation conserve les éléments et la charge")])]


class P103V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Oxydants, réducteurs, demi-équations"

    def echange(self):
        Z = Circle(radius=0.6, color=GRIS, fill_opacity=0.4).shift(LEFT * 3); Cu = Circle(radius=0.6, color=BLEU, fill_opacity=0.4).shift(RIGHT * 3)
        lz = mt(r"\mathrm{Zn}", size=40).move_to(Z); lc = mt(r"\mathrm{Cu^{2+}}", size=36).move_to(Cu)
        self.play(FadeIn(Z), FadeIn(Cu), Write(lz), Write(lc))
        es = VGroup(*[Dot(Z.get_right() + UP * (0.15 - 0.3 * k), color=JAUNE, radius=0.08) for k in range(2)])
        self.play(FadeIn(es)); self.play(es.animate.shift(RIGHT * 4.8), run_time=1.6)
        self.play(Transform(lz, mt(r"\mathrm{Zn^{2+}}", size=36).move_to(Z)), Transform(lc, mt(r"\mathrm{Cu}", size=40).move_to(Cu)), FadeOut(es))
        self.legende(r"Le zinc (réducteur) cède deux électrons ; l'ion cuivre(II) (oxydant) les capte.")
        self.efface()

    SPEC = [("t", "Un transfert d'électrons"), ("x", echange),
            ("t", "Ajuster une demi-équation en milieu acide"),
            ("d", [(r"\ce{MnO4- = Mn^{2+}}", "Couple permanganate / manganèse."),
                   (r"\ce{MnO4- = Mn^{2+} + 4\,H2O}", r"On équilibre O avec $\ce{H2O}$."),
                   (r"\ce{MnO4- + 8\,H+ = Mn^{2+} + 4\,H2O}", r"On équilibre H avec $\ce{H+}$."),
                   (r"\ce{MnO4- + 8\,H+ + 5\,e- = Mn^{2+} + 4\,H2O}", "On équilibre les charges avec des électrons.")], {"size": 46}),
            ("b", [r"\text{Ox}+n\,e^-=\text{Red}", tx(r"Ordre : élément, O ($\ce{H2O}$), H ($\ce{H+}$), charges ($e^-$)")])]


class P103V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Le titrage colorimétrique"
    AVANT = [("t", "Principe"),
             ("c", [tx("On fait réagir l'espèce à doser (titrée) avec une espèce de concentration connue (titrante)."),
                    tx("La réaction support doit être rapide, totale et unique.")], {"size": 38})]
    TITRE_ANIM = "Repérer l'équivalence"
    SPEC = [("t", "Un exemple : les ions permanganate"),
            ("c", [ce(r"MnO4- + 5\,Fe^{2+} + 8\,H+ -> Mn^{2+} + 5\,Fe^{3+} + 4\,H2O", 44)], {"align": ORIGIN, "top": UP * 0.6}),
            ("l", r"Les ions permanganate sont violets : la première teinte violette qui persiste donne le volume $V_E$."),
            ("b", [tx("Titrage : réaction rapide, totale, unique"), tx("Équivalence : changement de réactif limitant, repéré par une couleur")])]


class P103V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Exploiter l'équivalence"
    SPEC = [("t", "La relation à l'équivalence"),
            ("d", [(r"\ce{a\,A + b\,B -> \dots}", r"A titré, B titrant."),
                   (r"\frac{n_0(\mathrm{A})}{a}=\frac{n_E(\mathrm{B})}{b}", "Proportions stœchiométriques."),
                   (r"c_A=\frac{a}{b}\times\frac{c_B\,V_E}{V_A}", "Concentration cherchée.")]),
            ("e",), ("t", "Exemple"),
            ("d", [(r"\ce{MnO4- + 5\,Fe^{2+} + 8\,H+ -> Mn^{2+} + 5\,Fe^{3+} + 4\,H2O}", "Dosage des ions fer(II)."),
                   (r"n(\mathrm{Fe^{2+}})=5\,c_B\,V_E", "Les coefficients comptent : 5 pour 1."),
                   (r"c=\frac{5\times0{,}020\times12{,}0}{20{,}0}=0{,}060\ \mathrm{mol\cdot L^{-1}}", r"$c_B = 0{,}020$ ; $V_E = 12{,}0$ mL ; $V_A = 20{,}0$ mL.")], {"size": 44}),
            ("b", [r"\frac{n_0(A)}{a}=\frac{n_E(B)}{b}", r"c_A=\frac{a}{b}\frac{c_BV_E}{V_A}"])]
