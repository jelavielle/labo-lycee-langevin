from tb import *

VIDEOS = [("P104V1", "Rappels de maths : lire un graphique et un spectre"),
          ("P104V2", "Rappels de 2de : la lumière blanche et le spectre"),
          ("P104V3", "L’œil et la vision des couleurs"),
          ("P104V4", "Synthèse additive et soustractive"),
          ("P104V5", "Couleur des objets")]
C = 4


def spectre(w=10, h=0.8):
    st = ["#8B00FF", "#0000FF", "#00FFFF", "#00FF00", "#FFFF00", "#FF7F00", "#FF0000"]
    cols = [interpolate_color(ManimColor(a), ManimColor(b), t) for a, b in zip(st, st[1:]) for t in np.linspace(0, 1, 8, endpoint=False)]
    return VGroup(*[Rectangle(width=w / len(cols), height=h, stroke_width=0, fill_color=c, fill_opacity=1) for c in cols]).arrange(RIGHT, buff=0)


class P104V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Lire un graphique"
    SPEC = [("g", {"xr": [400, 800, 100], "yr": [0, 1, 0.5], "xl": r"\lambda\ (\mathrm{nm})", "yl": "A", "nums": True,
                   "f": [(lambda l: 0.9 * np.exp(-((l - 620) / 45) ** 2) + 0.05, BLEU, None)], "dom": [400, 800],
                   "leg": r"On repère le maximum : ici vers 620 nm. On lit l'abscisse en descendant à la verticale."}),
            ("b", [tx("Lire un maximum : on descend verticalement sur l'axe"), tx("Toujours vérifier les unités des axes")])]


class P104V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Lumière blanche et spectre"

    def sp(self):
        s = spectre().shift(UP * 0.2)
        self.play(FadeIn(s, lag_ratio=0.05), run_time=2)
        self.play(Write(mt(r"400\ \mathrm{nm}", size=34).next_to(s, DOWN).align_to(s, LEFT)), Write(mt(r"800\ \mathrm{nm}", size=34).next_to(s, DOWN).align_to(s, RIGHT)))
        self.legende("Un prisme décompose la lumière blanche : elle contient toutes les radiations visibles.")

    SPEC = [("t", "Le spectre de la lumière blanche"), ("x", sp),
            ("b", [tx(r"Visible : de 400 nm (violet) à 800 nm (rouge)"), tx("Lumière blanche : spectre continu")])]


class P104V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "L'œil et la vision des couleurs"
    SPEC = [("t", "Trois types de cônes"),
            ("g", {"xr": [400, 700, 100], "yr": [0, 1.1, 0.5], "xl": r"\lambda\ (\mathrm{nm})", "yl": r"\text{sensibilité}",
                   "f": [(lambda l: np.exp(-((l - 440) / 30) ** 2), "#4060ff", None), (lambda l: np.exp(-((l - 540) / 40) ** 2), "#40c040", None), (lambda l: np.exp(-((l - 570) / 45) ** 2), "#ff4040", None)],
                   "dom": [400, 700], "leg": "La rétine contient des cônes sensibles au bleu, au vert et au rouge : la vision des couleurs est trichrome."}),
            ("e",), ("t", "Le modèle de l'œil réduit"),
            ("c", [tx("Cristallin : lentille convergente"), tx("Rétine : écran où se forme l'image"), tx("Accommodation : le cristallin se bombe pour voir de près")]),
            ("b", [tx("Cônes : couleurs (rouge, vert, bleu) ; bâtonnets : vision de nuit"), tx("Œil réduit : lentille + écran")])]


class P104V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Synthèse additive et soustractive"

    def venn(self, cols, inter, tri, x, lab):
        c = [Circle(radius=1.25, stroke_width=0, fill_color=k, fill_opacity=1) for k in cols]
        c[0].shift(UP * 0.45 + LEFT * 0.65); c[1].shift(UP * 0.45 + RIGHT * 0.65); c[2].shift(DOWN * 0.65)
        parts = [c[0], c[1], c[2]]
        for (a, b), k in zip([(0, 1), (0, 2), (1, 2)], inter):
            parts.append(Intersection(c[a], c[b], stroke_width=0, fill_color=k, fill_opacity=1))
        parts.append(Intersection(Intersection(c[0], c[1]), c[2], stroke_width=0, fill_color=tri, fill_opacity=1))
        g = VGroup(*parts).shift(RIGHT * x + DOWN * 0.3)
        self.play(LaggedStart(*[FadeIn(p) for p in parts[:3]], lag_ratio=0.3))
        self.play(LaggedStart(*[FadeIn(p) for p in parts[3:]], lag_ratio=0.3))
        self.play(Write(tx(lab, 30).next_to(g, DOWN)))

    def synth(self):
        self.venn(["#ff0000", "#00ff00", "#0000ff"], ["#ffff00", "#ff00ff", "#00ffff"], "#ffffff", -3.2, "synthèse additive : écrans")
        self.legende("Rouge + vert = jaune ; rouge + bleu = magenta ; vert + bleu = cyan ; les trois = blanc.")
        self.venn(["#00ffff", "#ff00ff", "#ffff00"], ["#0000ff", "#00ff00", "#ff0000"], "#111111", 3.2, "synthèse soustractive : filtres, encres")
        self.legende("Un filtre ou une encre absorbe une partie de la lumière : cyan + magenta + jaune = noir.")

    SPEC = [("t", "Mélanger des lumières ou des filtres"), ("x", synth),
            ("b", [tx("Additive : rouge, vert, bleu (écrans)"), tx("Soustractive : cyan, magenta, jaune (impression)"), tx("Couleurs complémentaires : leur mélange additif donne du blanc")])]


class P104V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La couleur d'un objet"
    SPEC = [("t", "Absorption et diffusion"),
            ("c", [tx("Un objet éclairé absorbe certaines radiations et diffuse les autres."), tx("Sa couleur perçue est celle de la lumière diffusée."),
                   tx("Elle dépend donc aussi de la lumière qui l'éclaire.")]),
            ("l", "Une tomate (rouge) éclairée en lumière verte paraît noire : elle absorbe le vert et ne diffuse rien."),
            ("b", [tx("Couleur perçue = lumière diffusée"), tx("Elle dépend de l'objet et de l'éclairage")])]
