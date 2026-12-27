from tb import *

VIDEOS = [("P114V1", "Rappels de maths : calculer un rendement en pourcentage"),
          ("P114V2", "Rappels de 2de : espèces chimiques et chromatographie"),
          ("P114V3", "Les étapes d’une synthèse"),
          ("P114V4", "Purifier et identifier le produit"),
          ("P114V5", "Le rendement d’une synthèse")]
C = 14


class P114V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Un pourcentage"
    SPEC = [("d", [(r"\frac{\text{obtenu}}{\text{attendu}}\times100", "Comparer ce qu'on a obtenu à ce qu'on pouvait obtenir."),
                   (r"\frac{3{,}2}{4{,}0}\times100=80\ \%", "Exemple.")]), ("b", [r"p=\frac{\text{partie}}{\text{total}}\times100"])]


class P114V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Chromatographie sur couche mince"

    def ccm(self):
        pl = Rectangle(width=4, height=5, color=WHITE, fill_color="#f4f1e6", fill_opacity=0.15).shift(DOWN * 0.2)
        dep = Line(pl.get_left() + UP * -1.8 + RIGHT * 0.2, pl.get_right() + UP * -1.8 + LEFT * 0.2, color=GRIS)
        self.play(FadeIn(pl), Create(dep))
        xs = [-1.2, 0, 1.2]
        t = ValueTracker(0)
        hs = [1.8, 3.0, 1.8]
        tache = always_redraw(lambda: VGroup(*[Dot([x, -2.0 + h * t.get_value(), 0], color=c, radius=0.13) for x, h, c in zip(xs, hs, [ROUGE, BLEU, ORANGE])]))
        self.add(tache)
        self.play(t.animate.set_value(1), run_time=3)
        self.play(Write(tx("A \\quad B \\quad mélange", 30).next_to(pl, DOWN)))
        self.legende("Deux taches à la même hauteur : même espèce. Le mélange contient l'espèce A (rouge).")

    SPEC = [("t", "Identifier une espèce"), ("x", ccm),
            ("b", [tx("Même hauteur de migration $\\Rightarrow$ même espèce"), r"R_f=\frac{h}{H}"])]


class P114V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Les étapes d'une synthèse"
    SPEC = [("t", "Quatre étapes"),
            ("c", [tx(r"\textbf{1. Transformation} : chauffage à reflux (plus rapide, sans perte de matière)"), tx(r"\textbf{2. Séparation} : filtration, extraction, décantation"),
                   tx(r"\textbf{3. Purification} : recristallisation, distillation"), tx(r"\textbf{4. Identification} : CCM, température de fusion, spectres")], {"size": 38}),
            ("l", "Le chauffage à reflux accélère la réaction ; le réfrigérant condense les vapeurs, qui retombent dans le ballon."),
            ("b", [tx("Transformation, séparation, purification, identification")])]


class P114V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Purifier et identifier"
    SPEC = [("t", "Contrôler la pureté"),
            ("c", [tx("Une espèce pure a une température de fusion précise (banc Kofler)."), tx("En CCM, un produit pur donne une seule tache."),
                   tx("Son spectre IR présente les bandes attendues.")], {"size": 40}),
            ("b", [tx("Pur : une seule tache, $T_{fus}$ conforme aux tables")])]


class P114V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Le rendement"
    SPEC = [("t", "Définition"),
            ("d", [(r"\eta=\frac{n_{\text{obtenu}}}{n_{\text{max}}}=\frac{m_{\text{obtenu}}}{m_{\text{max}}}", r"$n_{max}$ : quantité si la transformation était totale."),
                   (r"n_{\text{max}}=x_{max}\ \text{(réactif limitant)}", "On le calcule avec le réactif limitant et le tableau d'avancement."),
                   (r"\eta=\frac{6{,}0\ \mathrm{g}}{8{,}0\ \mathrm{g}}=75\ \%", "Exemple.")]),
            ("l", "Des pertes ont lieu à chaque étape : transvasements, filtration, purification."),
            ("b", [r"\eta=\frac{n_{obt}}{n_{max}}", tx("Rendement $< 100$ \\% : réaction non totale et pertes")])]
