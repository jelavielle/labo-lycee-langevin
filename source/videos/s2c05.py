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
    SPEC = [("c", [tx("Une molécule est un assemblage d'atomes."), tx(r"$\ce{H2O}$ : deux atomes d'hydrogène, un atome d'oxygène.")], {"size": 42}),
            ("b", [tx("Formule chimique : nature et nombre des atomes")])]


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
            ("d", [(r"m_{\text{atome}}\approx A\times m_{\text{nucléon}}", r"$m_{nucléon} \approx 1{,}67\times10^{-27}$ kg ; la masse des électrons est négligeable."),
                   (r"m(\mathrm{C})\approx12\times1{,}67\times10^{-27}\approx2{,}0\times10^{-26}\ \mathrm{kg}", "Exemple : le carbone 12.")]),
            ("l", "Structure lacunaire : si le noyau avait la taille d'une bille, l'atome ferait la taille d'un stade."),
            ("b", [r"m_{atome}\approx A\,m_n", tx("Atome $\\approx 10^{5}$ fois plus grand que le noyau")])]


class S205V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Éléments chimiques et isotopes"
    SPEC = [("c", [tx("Un élément chimique est caractérisé par son numéro atomique $Z$."), mt(r"{}^{12}_{6}\mathrm{C}\qquad{}^{13}_{6}\mathrm{C}\qquad{}^{14}_{6}\mathrm{C}", size=56)], {"align": ORIGIN}),
            ("l", "Même Z, nombres de neutrons différents : ce sont des isotopes du même élément."),
            ("l", "Lors d'une transformation chimique, les éléments se conservent."),
            ("b", [tx("Élément : caractérisé par $Z$"), tx("Isotopes : même $Z$, $A$ différents")])]
