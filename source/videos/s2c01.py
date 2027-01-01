from tb import *

VIDEOS = [("S201V1", "Rappels de maths : calculer une masse volumique"),
          ("S201V2", "Rappels du collège : mélanges et changements d’état"),
          ("S201V3", "Corps purs et mélanges"),
          ("S201V4", "Identifier une espèce chimique"),
          ("S201V5", "Composition de l’air et proportions")]
C = 1


class S201V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Masse volumique"
    SPEC = [("d", [(r"\rho=\frac{m}{V}", r"Masse divisée par volume ($\mathrm{g\cdot mL^{-1}}$ ou $\mathrm{kg\cdot m^{-3}}$)."),
                   (r"m=\rho\times V", "On en déduit la masse…"), (r"V=\frac{m}{\rho}", "…ou le volume.")]),
            ("l", r"$1\ \mathrm{g\cdot mL^{-1}} = 1\,000\ \mathrm{kg\cdot m^{-3}}$ : c'est la masse volumique de l'eau."),
            ("b", [r"\rho=\frac mV", r"\rho_{eau}=1\ \mathrm{g\cdot mL^{-1}}"])]


class S201V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels du collège", "Mélanges et changements d'état"
    SPEC = [("t", "Le palier de température"),
            ("g", {"xr": [0, 10, 2], "yr": [-20, 40, 20], "xl": r"t", "yl": r"\theta\ (^\circ\mathrm{C})", "f": [(lambda t: -15 + 15 * t if t < 1 else (0 if t < 6 else 8 * (t - 6)), BLEU, None)], "dom": [0, 10],
                   "leg": r"Pendant la fusion de la glace pure, la température reste à $0\,^\circ$C : c'est un palier."}),
            ("b", [tx("Six changements d'état, la masse se conserve"), tx("Palier de température : signe d'un corps pur")])]


class S201V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Corps purs et mélanges"
    SPEC = [("t", "Définitions"),
            ("c", [tx("Corps pur : une seule espèce chimique."), tx("Mélange homogène : on ne distingue pas ses constituants (eau salée)."), tx("Mélange hétérogène : on les distingue (eau et huile).")], {"size": 40}),
            ("e",), ("t", "Le palier de changement d'état"),
            ("g", {"xr": [0, 10, 2], "yr": [-20, 40, 20], "xl": r"t", "yl": r"\theta\ (^\circ\mathrm{C})", "f": [(lambda t: -15 + 15 * t if t < 1 else (0 if t < 6 else 8 * (t - 6)), BLEU, None)], "dom": [0, 10],
                   "leg": r"Fusion de la glace pure : un palier à $0\,^\circ$C. Un mélange (eau salée) ne présente pas de palier net."}),
            ("b", [tx("Corps pur : une espèce ; mélange : plusieurs"), tx("Palier de changement d'état : signe d'un corps pur")])]


class S201V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Identifier une espèce chimique"
    SPEC = [("t", "Des tests et des mesures"),
            ("c", [tx("Températures de fusion et d'ébullition, masse volumique"), tx("Test au sulfate de cuivre anhydre : blanc $\\to$ bleu en présence d'eau"),
                   tx("Eau de chaux : se trouble en présence de dioxyde de carbone"), tx("Chromatographie sur couche mince")], {"size": 38}),
            ("b", [tx("Identifier : caractéristiques physiques et tests chimiques")])]


class S201V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La composition de l'air"

    def air(self):
        bar = VGroup(Rectangle(width=7.8, height=0.8, stroke_width=0, fill_color=BLEU, fill_opacity=0.8), Rectangle(width=2.1, height=0.8, stroke_width=0, fill_color=ROUGE, fill_opacity=0.8),
                     Rectangle(width=0.1, height=0.8, stroke_width=0, fill_color=JAUNE, fill_opacity=1)).arrange(RIGHT, buff=0)
        self.play(GrowFromEdge(bar[0], LEFT), GrowFromEdge(bar[1], LEFT), GrowFromEdge(bar[2], LEFT))
        self.play(Write(tx(r"diazote 78 \%", 30, BLEU).next_to(bar[0], DOWN)), Write(tx(r"dioxygène 21 \%", 30, ROUGE).next_to(bar[1], DOWN)), Write(tx(r"autres 1 \%", 26, JAUNE).next_to(bar[2], UP)))
        self.legende("Proportions en volume : dans 100 L d'air, environ 78 L de diazote et 21 L de dioxygène.")

    SPEC = [("t", "Un mélange de gaz"), ("x", air),
            ("e",), ("t", "Le pourcentage massique"),
            ("d", [(r"w=\frac{m_{\text{espèce}}}{m_{\text{mélange}}}", "Pourcentage massique d'une espèce dans un mélange.")]),
            ("b", [tx("Air : 78 \\% $\\ce{N2}$, 21 \\% $\\ce{O2}$"), r"w=\frac{m_{\text{espèce}}}{m_{\text{mélange}}}"])]
