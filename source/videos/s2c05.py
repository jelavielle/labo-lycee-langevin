from tb import *

VIDEOS = [("S205V1", "Rappels de maths : ordres de grandeur et écriture scientifique"),
          ("S205V2", "Rappels du collège : atomes et molécules"),
          ("S205V3", "La constitution de l’atome"),
          ("S205V4", "Masse et taille de l’atome"),
          ("S205V5", "Les éléments chimiques et les isotopes")]
C = 5


class S205V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Ordres de grandeur"
    SPEC = [("d", [(r"2{,}5\times10^{-10}\ \mathrm{m}", r"Rayon d'un atome : ordre de grandeur $10^{-10}$ m."), (r"\frac{10^{-10}}{10^{-15}}=10^{5}", "L'atome est cent mille fois plus grand que son noyau.")]),
            ("b", [tx("Ordre de grandeur : la puissance de 10 la plus proche")])]


class S205V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels du collège", "Atomes et molécules"
    SPEC = [("b", [tx("Molécule : assemblage d'atomes"), tx("Formule chimique : nature et nombre des atomes")])]


class S205V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La constitution de l'atome"

    def atome(self):
        rng = np.random.default_rng(1)
        noy = VGroup(*[Circle(radius=0.16, fill_opacity=1, color=ROUGE if i < 6 else GRIS).move_to(0.4 * np.sqrt(rng.uniform()) * np.array([np.cos(a), np.sin(a), 0])) for i, a in enumerate(rng.uniform(0, TAU, 12))])
        orb = Circle(radius=2.4, color=BLEU, stroke_width=2)
        th = ValueTracker(0)
        els = always_redraw(lambda: VGroup(*[Dot(2.4 * np.array([np.cos(th.get_value() + k * TAU / 6), np.sin(th.get_value() + k * TAU / 6), 0]), color=BLEU, radius=0.08) for k in range(6)]))
        self.play(FadeIn(noy), Create(orb)); self.add(els)
        self.play(th.animate.set_value(TAU), run_time=3, rate_func=linear)
        self.play(Write(mt(r"{}^{12}_{\ 6}\mathrm{C}", size=60).shift(RIGHT * 4.5)))
        self.legende(r"Noyau : $Z$ protons et $A - Z$ neutrons. Autour : $Z$ électrons. L'atome est neutre.")

    SPEC = [("t", "Un noyau et des électrons"), ("x", atome),
            ("b", [r"{}^{A}_{Z}\mathrm{X}", tx("$Z$ protons, $A - Z$ neutrons, $Z$ électrons")])]


class S205V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Masse et taille de l'atome"
    SPEC = [("t", "La masse est dans le noyau"),
            ("d", [(r"m_{\text{atome}}\approx A\times m_{\text{nucléon}}", r"$m_{\text{nucléon}} \approx 1{,}67\times10^{-27}$ kg ; la masse des électrons est négligeable."),
                   (r"m(\mathrm{C})\approx12\times1{,}67\times10^{-27}\approx2{,}0\times10^{-26}\ \mathrm{kg}", "Exemple : le carbone 12.")]),
            ("b", [r"m_{atome}\approx A\,m_n", tx("Atome $\\approx 10^{5}$ fois plus grand que le noyau")])]


class S205V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Éléments chimiques et isotopes"
    AVANT = [("t", "Le numéro atomique"),
             ("c", [tx("$Z$ est le nombre de protons du noyau."), tx("Un élément chimique est caractérisé par son numéro atomique $Z$.")], {"size": 40})]
    TITRE_ANIM = "Deux isotopes du carbone"
    SPEC = [("t", "Les éléments se conservent"),
            ("c", [ce(r"C + O2 -> CO2", 56)], {"align": ORIGIN, "top": UP * 0.6}),
            ("l", "Lors d'une transformation chimique, on retrouve les mêmes éléments avant et après."),
            ("b", [tx("Élément : caractérisé par $Z$"), tx("Isotopes : même $Z$, $A$ différents")])]
