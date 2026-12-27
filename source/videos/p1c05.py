from tb import *

VIDEOS = [("P105V1", "Rappels de maths : grandeurs inverses et proportionnelles"),
          ("P105V2", "Rappels de 2de : spectres d’émission et d’absorption"),
          ("P105V3", "La lumière, une onde électromagnétique"),
          ("P105V4", "Le photon"),
          ("P105V5", "Niveaux d’énergie et spectres de raies")]
C = 5


class P105V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Grandeurs inversement proportionnelles"
    SPEC = [("g", {"xr": [0.3, 4, 1], "yr": [0, 4, 1], "xl": r"\lambda", "yl": r"\nu", "f": [(lambda x: 1.2 / x, BLEU, r"\nu=\frac{c}{\lambda}")], "dom": [0.32, 4],
                   "leg": r"$\nu$ et $\lambda$ sont inversement proportionnelles : si l'une double, l'autre est divisée par deux."}),
            ("e",), ("t", "Isoler une grandeur"),
            ("d", [(r"c=\lambda\,\nu", "Relation de départ."), (r"\lambda=\frac{c}{\nu}", r"On divise par $\nu$."), (r"\nu=\frac{c}{\lambda}", r"Ou par $\lambda$.")]),
            ("b", [r"y=\frac{k}{x}\ :\ \text{inversement proportionnelles}", r"c=\lambda\nu"])]


class P105V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Spectres d'émission et d'absorption"

    def raies(self):
        from p1c04 import spectre
        s = spectre().shift(UP * 1)
        noir = Rectangle(width=10, height=0.8, fill_color=BLACK, fill_opacity=1, stroke_width=0).shift(DOWN * 0.8)
        self.play(FadeIn(s)); self.legende("Spectre continu : la lumière d'un corps chaud.", wait=0.8)
        self.play(FadeIn(noir))
        xs = [(-3.4, "#5050ff"), (-1.0, "#00e0e0"), (3.2, "#ff2020")]
        L = VGroup(*[Rectangle(width=0.08, height=0.8, stroke_width=0, fill_color=c, fill_opacity=1).move_to([x, -0.8, 0]) for x, c in xs])
        self.play(LaggedStart(*[FadeIn(l) for l in L], lag_ratio=0.3))
        self.legende("Spectre de raies d'émission : un gaz chaud n'émet que certaines radiations, propres à l'élément.")
        A = VGroup(*[Rectangle(width=0.08, height=0.8, stroke_width=0, fill_color=BLACK, fill_opacity=1).move_to([x, 1, 0]) for x, _ in xs])
        self.play(FadeIn(A))
        self.legende("Spectre d'absorption : les mêmes radiations sont absorbées par le gaz froid.")

    SPEC = [("t", "Deux types de spectres"), ("x", raies),
            ("b", [tx("Spectre de raies : signature d'un élément chimique"), tx("Raies d'absorption = raies d'émission du même élément")])]


class P105V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La lumière, une onde électromagnétique"
    SPEC = [("t", "Les domaines du spectre électromagnétique"),
            ("c", [tx(r"$\gamma$ \quad X \quad UV \quad \textbf{visible} \quad IR \quad micro-ondes \quad radio", 40),
                   tx(r"$\longrightarrow$ longueur d'onde croissante, fréquence décroissante", 34, GRIS)], {"align": ORIGIN}),
            ("e",), ("t", "Une onde qui se propage dans le vide"),
            ("c", [r"c=\lambda\,\nu", r"c=3{,}00\times10^{8}\ \mathrm{m\cdot s^{-1}}"], {"size": 56, "align": ORIGIN}),
            ("l", r"Exemple : $\lambda = 600$ nm donne $\nu = \dfrac{3{,}00\times10^{8}}{600\times10^{-9}} = 5{,}0\times10^{14}$ Hz."),
            ("b", [r"c=\lambda\nu", tx(r"Visible : 400 – 800 nm"), tx("Ondes électromagnétiques : propagation possible dans le vide")])]


class P105V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Le photon"
    SPEC = [("t", "Un modèle particulaire"),
            ("l", "La lumière est aussi un flux de particules sans masse : les photons."),
            ("d", [(r"E=h\,\nu", r"Énergie d'un photon ; $h = 6{,}63\times10^{-34}\ \mathrm{J\cdot s}$."),
                   (r"E=\frac{h\,c}{\lambda}", r"Avec $\nu = c/\lambda$ : un photon UV porte plus d'énergie qu'un photon rouge."),
                   (r"1\ \mathrm{eV}=1{,}60\times10^{-19}\ \mathrm{J}", "Unité adaptée : l'électronvolt.")]),
            ("b", [r"E=h\nu=\frac{hc}{\lambda}", r"1\ \mathrm{eV}=1{,}60\times10^{-19}\ \mathrm{J}"])]


class P105V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Niveaux d'énergie et spectres de raies"

    def niveaux(self):
        ys = [-2.2, 0.0, 1.0, 1.6]
        L = VGroup(*[Line(LEFT * 2.5, RIGHT * 2.5, color=WHITE).move_to([-1.5, y, 0]) for y in ys])
        lab = VGroup(*[mt(f"E_{k+1}", size=32).next_to(l, LEFT) for k, l in enumerate(L)])
        self.play(Create(L), Write(lab))
        e = Dot(L[2].get_center(), color=JAUNE, radius=0.12); self.play(FadeIn(e))
        w = ParametricFunction(lambda u: np.array([1.2 + u, 0.2 * np.sin(9 * u) + 0.4, 0]), t_range=[0, 3.5], color=BLEU, stroke_width=4)
        self.play(e.animate.move_to(L[1].get_center()), Create(w), run_time=1.5)
        self.play(Write(mt(r"h\nu=E_3-E_2", size=44, color=BLEU).next_to(w, UP)))
        self.legende("L'énergie de l'atome est quantifiée : il ne peut occuper que certains niveaux.")
        self.legende("En descendant d'un niveau, il émet un photon d'énergie égale à l'écart entre les niveaux : d'où les raies.")

    SPEC = [("t", "Un diagramme d'énergie"), ("x", niveaux),
            ("b", [tx("Énergie de l'atome quantifiée"), r"|\Delta E|=h\nu=\frac{hc}{\lambda}", tx("Émission : niveau haut $\\to$ bas ; absorption : bas $\\to$ haut")])]
