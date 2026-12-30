from tb import *

VIDEOS = [("C16V1", "Rappels de maths : puissances de 10 et conversions d’unités"),
          ("C16V2", "Rappels de 1re : le photon et les niveaux d’énergie"),
          ("C16V3", "L’effet photoélectrique"),
          ("C16V4", "Bilan d’énergie de l’effet photoélectrique"),
          ("C16V5", "Cellule photovoltaïque et diode électroluminescente")]


def wl_color(l):
    stops = [(380, "#8B00FF"), (450, "#0000FF"), (490, "#00FFFF"), (530, "#00FF00"), (580, "#FFFF00"), (620, "#FF7F00"), (700, "#FF0000")]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if a <= l <= b:
            return interpolate_color(ManimColor(ca), ManimColor(cb), (l - a) / (b - a))
    return ManimColor("#FF0000") if l > 700 else ManimColor("#8B00FF")


class C16V1(Lecon):
    CHAP, KICK, TITRE = 16, "Rappels de maths", "Puissances de 10 et conversions"

    def construct(self):
        self.ouverture()
        self.titre_haut("Les préfixes")
        self.colonne([r"1\ \mathrm{nm}=10^{-9}\ \mathrm{m}\qquad1\ \mu\mathrm{m}=10^{-6}\ \mathrm{m}", r"1\ \mathrm{THz}=10^{12}\ \mathrm{Hz}"], size=46, align=ORIGIN)
        self.efface()
        self.titre_haut("L'électronvolt")
        self.derivation([(r"1\ \mathrm{eV}=1{,}60\times10^{-19}\ \mathrm{J}", "Énergie d'un électron accéléré sous 1 volt : adaptée aux photons."),
                         (r"E=3{,}2\times10^{-19}\ \mathrm{J}=\frac{3{,}2\times10^{-19}}{1{,}60\times10^{-19}}\ \mathrm{eV}", "Pour passer des joules aux électronvolts, on divise."),
                         (r"E=2{,}0\ \mathrm{eV}", "Résultat.")], size=46)
        self.bilan([r"1\ \mathrm{nm}=10^{-9}\ \mathrm{m}", r"1\ \mathrm{eV}=1{,}60\times10^{-19}\ \mathrm{J}", tx("J $\\to$ eV : diviser ; eV $\\to$ J : multiplier")])


class C16V2(Lecon):
    CHAP, KICK, TITRE = 16, "Rappels de 1re", "Le photon et les niveaux d'énergie"

    def construct(self):
        self.ouverture()
        self.titre_haut("L'énergie d'un photon")
        e = mt(r"E=h\,\nu=\frac{h\,c}{\lambda}", size=66)
        self.play(Write(e)); self.boite(e)
        self.legende(r"$h = 6{,}63\times10^{-34}\ \mathrm{J\cdot s}$ : constante de Planck. Plus $\lambda$ est petite, plus le photon est énergétique.")
        self.efface()
        self.titre_haut("Les niveaux d'énergie d'un atome")
        lv = [-13.6, -3.4, -1.51, -0.85]
        y = lambda E: 2.4 + 4.5 * (E / 13.6)
        L = VGroup(*[Line(LEFT * 2.5, RIGHT * 2.5, color=WHITE).move_to([-1, y(E) * 0 + [ -2.2, 0.2, 1.2, 1.9][i], 0]) for i, E in enumerate(lv)])
        labs = VGroup(*[mt(r"%s\ \mathrm{eV}" % nf(E, 2), size=28).next_to(l, LEFT) for l, E in zip(L, lv)])
        self.play(Create(L), Write(labs))
        e1 = Dot(L[1].get_center(), color=JAUNE, radius=0.12)
        self.play(FadeIn(e1))
        ph = ParametricFunction(lambda u: np.array([-1 + u, L[1].get_y() - (L[1].get_y() - L[0].get_y()) * 0 + 0.25 * np.sin(10 * u) - 0.0, 0]), t_range=[0.3, 4.5], color=wl_color(122) if False else VIOLET, stroke_width=4)
        self.play(e1.animate.move_to(L[0].get_center()), Create(ph), run_time=1.5)
        self.legende(r"En passant d'un niveau à un niveau inférieur, l'atome émet un photon : $h\nu = E_{haut} - E_{bas}$.")
        self.legende("Les énergies sont quantifiées : seuls certains photons sont émis ou absorbés (spectre de raies).")
        self.bilan([r"E=h\nu=\frac{hc}{\lambda}", r"h\nu=E_{haut}-E_{bas}"])


class C16V3(Lecon):
    CHAP, KICK, TITRE = 16, "Cours", "L'effet photoélectrique"
    QUESTION = "Pourquoi la lumière rouge n'arrache-t-elle aucun électron, même très intense ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Éclairer une plaque de zinc")
        pl = Rectangle(width=0.4, height=3.6, color=GRIS, fill_opacity=0.8).shift(RIGHT * 2)
        self.play(FadeIn(pl))
        lam = ValueTracker(650)
        lab = always_redraw(lambda: mt(r"\lambda=%d\ \mathrm{nm}" % lam.get_value(), size=42, color=wl_color(max(380, lam.get_value()))).to_corner(UL, buff=1).shift(DOWN * 0.5))
        self.add(lab)
        rng = np.random.default_rng(4)
        def salve(n=6):
            col = wl_color(max(380, lam.get_value()))
            anims, els = [], []
            for k in range(n):
                yy = rng.uniform(-1.4, 1.4)
                p = Dot([-5.5, yy, 0], color=col, radius=0.09)
                self.add(p)
                anims.append(p.animate.move_to([pl.get_left()[0], yy, 0]))
                els.append((p, yy))
            self.play(*anims, run_time=1.2, rate_func=linear)
            if lam.get_value() < 300:
                es = [Dot([pl.get_left()[0], yy, 0], color=BLEU, radius=0.07) for _, yy in els]
                self.play(*[FadeOut(p) for p, _ in els], *[e.animate.move_to([pl.get_left()[0] - 3.5, yy + rng.uniform(-0.8, 0.8), 0]) for e, (_, yy) in zip(es, els)], run_time=1.2)
                self.play(*[FadeOut(e) for e in es], run_time=0.3)
            else:
                self.play(*[FadeOut(p) for p, _ in els], run_time=0.4)
        salve(); salve(12)
        self.legende("Lumière rouge, même intense : aucun électron n'est arraché.", wait=0.5)
        self.play(lam.animate.set_value(250), run_time=1.5)
        self.legende("Lumière ultraviolette : des électrons sont éjectés, même si elle est faible.", wait=0)
        salve(); salve()
        self.efface()
        self.titre_haut("L'explication d'Einstein (1905)")
        e = mt(r"h\,\nu\ \geq\ W", size=80, color=VIOLET)
        self.play(Write(e))
        self.legende(r"La lumière est un flux de \textbf{photons}. Chaque photon cède toute son énergie $h\nu$ à un seul électron.")
        self.legende(r"Il faut $h\nu \geq W$, le \textbf{travail d'extraction} du métal : sinon, rien ne se passe, quel que soit le nombre de photons.")
        self.bilan([tx("Lumière : flux de photons d'énergie $h\\nu$"), tx(r"Effet photoélectrique si $h\nu \geq W$ (seuil)"), tx("L'intensité change le nombre d'électrons, pas leur énergie")])


class C16V4(Lecon):
    CHAP, KICK, TITRE = 16, "Cours", "Bilan d'énergie de l'effet photoélectrique"

    def construct(self):
        self.ouverture()
        self.titre_haut("La conservation de l'énergie")
        g = VGroup(Rectangle(width=1.4, height=4, stroke_width=0, fill_color=VIOLET, fill_opacity=0.8),
                   VGroup(Rectangle(width=1.4, height=2.6, stroke_width=0, fill_color=GRIS, fill_opacity=0.8), Rectangle(width=1.4, height=1.4, stroke_width=0, fill_color=BLEU, fill_opacity=0.8)).arrange(UP, buff=0)).arrange(RIGHT, buff=2, aligned_edge=DOWN).shift(DOWN * 0.3)
        self.play(GrowFromEdge(g[0], DOWN)); self.play(Write(mt(r"h\nu", size=44, color=VIOLET).next_to(g[0], UP)))
        self.play(GrowFromEdge(g[1][0], DOWN), GrowFromEdge(g[1][1], DOWN))
        self.play(Write(mt("W", size=40).move_to(g[1][0])), Write(mt(r"E_{c,max}", size=36).move_to(g[1][1])))
        e = mt(r"h\,\nu=W+E_{c,max}", size=56).to_edge(UP, buff=1.0)
        self.play(Write(e))
        self.legende("L'énergie du photon sert à arracher l'électron (W), le reste devient de l'énergie cinétique.")
        self.efface()
        self.titre_haut("La fréquence seuil")
        ax, lx, ly = self.axes([0, 3, 1], [0, 2, 1], xl=7.5, yl=4, xlab=r"\nu", ylab=r"E_{c,max}")
        self.play(Create(ax), Write(lx), Write(ly))
        d = ax.plot(lambda n: n - 1, x_range=[1, 3], color=BLEU, stroke_width=5)
        self.play(Create(d))
        s = Dot(ax.c2p(1, 0), color=JAUNE); self.play(FadeIn(s), Write(mt(r"\nu_s=\frac{W}{h}", size=40, color=JAUNE).next_to(s, DOWN)))
        self.legende(r"Droite de pente $h$ : en dessous de $\nu_s$, aucun électron n'est émis. Seuil en longueur d'onde : $\lambda_s = \dfrac{hc}{W}$.")
        self.bilan([r"h\nu=W+E_{c,max}", r"\nu_s=\frac{W}{h}\qquad\lambda_s=\frac{hc}{W}"])


class C16V5(Lecon):
    CHAP, KICK, TITRE = 16, "Cours", "Cellule photovoltaïque et DEL"

    def construct(self):
        self.ouverture()
        self.titre_haut("La cellule photovoltaïque")
        self.legende("Un photon absorbé par le semi-conducteur libère un électron : il apparaît un courant. Il faut $h\\nu$ supérieur à l'énergie de gap.")
        R = mt(r"\eta=\frac{P_{\text{électrique}}}{P_{\text{lumineuse}}}=\frac{U\times I}{E\times S}", size=54)
        self.play(Write(R)); self.boite(R)
        self.legende(r"$E$ : éclairement en $\mathrm{W\cdot m^{-2}}$ ; $S$ : surface. Rendement typique : 15 à 20 \%.")
        self.efface()
        self.titre_haut("La diode électroluminescente")
        self.legende("Processus inverse : un électron perd de l'énergie en émettant un photon, d'énergie proche du gap.")
        cols = [(470, "bleue"), (530, "verte"), (625, "rouge")]
        g = VGroup(*[VGroup(Circle(radius=0.5, color=wl_color(l), fill_opacity=0.9), tx(n, 28).shift(DOWN * 0.9), mt(r"%s\ \mathrm{eV}" % nf(1240 / l, 2), size=30).shift(DOWN * 1.5)) for l, n in cols]).arrange(RIGHT, buff=1.6)
        self.play(LaggedStart(*[FadeIn(x) for x in g], lag_ratio=0.3))
        self.legende(r"$E = \dfrac{hc}{\lambda}$ : une DEL bleue demande plus d'énergie qu'une DEL rouge.")
        self.bilan([r"\eta=\frac{P_{elec}}{P_{lum}}", tx("Photovoltaïque : photon absorbé $\\to$ électron libéré"), tx("DEL : électron $\\to$ photon émis")])
