from tb import *

VIDEOS = [("C02V1", "Rappels de maths : proportionnalité et droite d’étalonnage"),
          ("C02V2", "Rappels de 1re : couleur, spectre visible et cercle chromatique"),
          ("C02V3", "Absorbance et loi de Beer-Lambert"),
          ("C02V4", "Conductimétrie et loi de Kohlrausch"),
          ("C02V5", "Spectroscopie infrarouge")]


class C02V1(Lecon):
    CHAP, KICK, TITRE = 2, "Rappels de maths", "Proportionnalité et droite d'étalonnage"

    def construct(self):
        self.ouverture()
        self.titre_haut("Deux grandeurs proportionnelles")
        ax, lx, ly = self.axes([0, 5, 1], [0, 5, 1], xl=6, yl=4.2, xlab="x", ylab="y", pos=LEFT * 2.6 + DOWN * 0.4)
        self.play(Create(ax), Write(lx), Write(ly))
        k = ValueTracker(0.8)
        dr = always_redraw(lambda: ax.plot(lambda x: k.get_value() * x, x_range=[0, min(5, 5 / k.get_value())], color=BLEU, stroke_width=5))
        pts = VGroup(*[Dot(ax.c2p(x, 0.8 * x), color=JAUNE) for x in [1, 2, 3, 4, 5]])
        self.play(LaggedStart(*[FadeIn(p, scale=0.4) for p in pts], lag_ratio=0.2))
        self.play(Create(dr))
        eq = mt(r"y=k\,x", size=60, color=BLEU).shift(RIGHT * 3.8 + UP * 1)
        self.play(Write(eq))
        self.legende(r"Proportionnalité : une \textbf{droite qui passe par l'origine}.")
        kk = always_redraw(lambda: mt(r"k=%s" % nf(k.get_value(), 1), size=44, color=JAUNE).next_to(eq, DOWN, buff=0.5))
        self.add(kk)
        self.play(FadeOut(pts))
        self.play(k.animate.set_value(1.6), run_time=2)
        self.play(k.animate.set_value(0.5), run_time=2)
        self.legende(r"$k$ est le \textbf{coefficient directeur} : plus il est grand, plus la droite est pentue.")
        self.efface()
        self.titre_haut("Calculer le coefficient directeur")
        self.derivation([(r"k=\frac{\Delta y}{\Delta x}=\frac{y_B-y_A}{x_B-x_A}", "On choisit deux points A et B bien éloignés sur la droite."),
                         (r"k=\frac{4{,}0-1{,}0}{5{,}0-1{,}25}=0{,}80", "On lit leurs coordonnées et on calcule.")])
        self.efface()
        self.titre_haut("Lire une valeur sur la droite")
        ax, lx, ly = self.axes([0, 5, 1], [0, 4, 1], xl=7, yl=4.2, xlab="x", ylab="y", pos=UP * 0.1)
        d = ax.plot(lambda x: 0.8 * x, x_range=[0, 5], color=BLEU, stroke_width=5)
        self.play(Create(ax), Write(lx), Write(ly), Create(d))
        y0 = 2.4
        h = DashedLine(ax.c2p(0, y0), ax.c2p(y0 / 0.8, y0), color=JAUNE)
        v = DashedLine(ax.c2p(y0 / 0.8, y0), ax.c2p(y0 / 0.8, 0), color=JAUNE)
        ly0 = mt("y_0", size=36, color=JAUNE).next_to(ax.c2p(0, y0), LEFT)
        lx0 = mt("x_0", size=36, color=JAUNE).next_to(ax.c2p(y0 / 0.8, 0), DOWN)
        self.play(Write(ly0), Create(h))
        self.play(Create(v), Write(lx0))
        self.legende(r"On part de $y_0$, on rejoint la droite, on descend : $x_0 = \dfrac{y_0}{k}$.")
        self.bilan([r"y=k\,x\ :\ \text{droite passant par l'origine}", r"k=\frac{\Delta y}{\Delta x}", r"x_0=\frac{y_0}{k}"])


class C02V2(Lecon):
    CHAP, KICK, TITRE = 2, "Rappels de 1re", "Couleur et cercle chromatique"
    QUESTION = "Pourquoi une solution de sulfate de cuivre est-elle bleue ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le spectre de la lumière blanche")
        cols = [interpolate_color(ManimColor(c1), ManimColor(c2), a) for c1, c2 in
                [("#8B00FF", "#0000FF"), ("#0000FF", "#00FFFF"), ("#00FFFF", "#00FF00"), ("#00FF00", "#FFFF00"), ("#FFFF00", "#FF7F00"), ("#FF7F00", "#FF0000")]
                for a in np.linspace(0, 1, 8, endpoint=False)]
        sp = VGroup(*[Rectangle(width=10 / len(cols), height=1, stroke_width=0, fill_color=c, fill_opacity=1) for c in cols]).arrange(RIGHT, buff=0)
        self.play(FadeIn(sp, lag_ratio=0.05), run_time=2)
        a = mt(r"400\ \mathrm{nm}", size=36).next_to(sp, DOWN).align_to(sp, LEFT)
        b = mt(r"800\ \mathrm{nm}", size=36).next_to(sp, DOWN).align_to(sp, RIGHT)
        self.play(Write(a), Write(b))
        self.legende(r"La lumière visible : longueurs d'onde $\lambda$ de 400 nm (violet) à 800 nm (rouge).")
        self.efface()
        self.titre_haut("Une solution absorbe une partie de la lumière")
        sol = Rectangle(width=1.6, height=2.4, color=WHITE, fill_color=BLEU, fill_opacity=0.5)
        r_in = VGroup(*[Arrow(LEFT * 6 + UP * (0.5 - 0.25 * i), LEFT * 0.85 + UP * (0.5 - 0.25 * i), buff=0, color=c, stroke_width=4) for i, c in enumerate(["#0000FF", "#00FF00", "#FFFF00", "#FF7F00", "#FF0000"])])
        r_out = VGroup(*[Arrow(RIGHT * 0.85 + UP * (0.5 - 0.25 * i), RIGHT * 6 + UP * (0.5 - 0.25 * i), buff=0, color=c, stroke_width=4) for i, c in enumerate(["#0000FF", "#00FF00"])])
        self.play(FadeIn(sol))
        self.play(LaggedStart(*[GrowArrow(r) for r in r_in], lag_ratio=0.1))
        self.play(LaggedStart(*[GrowArrow(r) for r in r_out], lag_ratio=0.1))
        self.legende("Le jaune, l'orange et le rouge sont absorbés ; le bleu et le vert sont transmis.")
        self.legende(r"La couleur perçue est la \textbf{couleur complémentaire} de la couleur absorbée.")
        self.efface()
        self.titre_haut("Le cercle chromatique")
        noms = [("rouge", "#FF0000"), ("jaune", "#FFFF00"), ("vert", "#00FF00"), ("cyan", "#00FFFF"), ("bleu", "#0000FF"), ("magenta", "#FF00FF")]
        sect = VGroup()
        for i, (n, c) in enumerate(noms):
            s = AnnularSector(inner_radius=1.0, outer_radius=2.2, angle=TAU / 6, start_angle=PI / 2 - (i + 0.5) * TAU / 6 + TAU / 6 * 0, color=c, fill_opacity=0.9)
            s.rotate(0, about_point=ORIGIN)
            l = fr(n, 24, WHITE).move_to(2.75 * np.array([np.cos(PI / 2 - i * TAU / 6), np.sin(PI / 2 - i * TAU / 6), 0]))
            sect.add(VGroup(s, l))
        sect.shift(DOWN * 0.3)
        self.play(LaggedStart(*[FadeIn(s) for s in sect], lag_ratio=0.15))
        d = DoubleArrow(sect[0][1].get_center() * 0.62 + DOWN * 0.1, sect[3][1].get_center() * 0.62 + DOWN * 0.15, color=WHITE, buff=0)
        self.play(GrowFromCenter(d))
        self.legende("Deux couleurs diamétralement opposées sont complémentaires.")
        self.legende(r"Le sulfate de cuivre absorbe le rouge-orangé : il paraît \textbf{bleu-cyan}.")
        self.bilan([tx(r"Visible : $400\ \mathrm{nm} < \lambda < 800\ \mathrm{nm}$"),
                    tx("Couleur perçue = complémentaire de la couleur absorbée"),
                    tx("Cercle chromatique : complémentaires diamétralement opposées")])


class C02V3(Lecon):
    CHAP, KICK, TITRE = 2, "Cours", "Absorbance et loi de Beer-Lambert"
    QUESTION = "Comment mesurer une concentration avec de la lumière ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le spectrophotomètre")
        lampe = Circle(radius=0.35, color=JAUNE, fill_opacity=0.8).shift(LEFT * 5)
        cuve = Rectangle(width=0.9, height=1.8, color=WHITE, fill_color=BLEU, fill_opacity=0.5)
        capt = Rectangle(width=0.5, height=1.2, color=GRIS, fill_opacity=0.6).shift(RIGHT * 5)
        c = ValueTracker(0.3)
        fin = always_redraw(lambda: Line(RIGHT * 0.45, RIGHT * 4.75, color=JAUNE, stroke_width=12 * np.exp(-1.5 * c.get_value()) + 0.5))
        deb = Line(LEFT * 4.65, LEFT * 0.45, color=JAUNE, stroke_width=12)
        self.play(FadeIn(lampe), FadeIn(cuve), FadeIn(capt), Create(deb))
        self.add(fin)
        lI0 = mt("I_0", size=40, color=JAUNE).next_to(deb, UP)
        lI = mt("I", size=40, color=JAUNE).next_to(RIGHT * 2.6, UP, buff=0.3)
        lL = Brace(cuve, DOWN, color=WHITE)
        lLt = mt(r"\ell", size=40).next_to(lL, DOWN)
        self.play(Write(lI0), Write(lI), GrowFromCenter(lL), Write(lLt))
        self.legende("La solution absorbe une partie de la lumière qui la traverse.", wait=0.3)
        self.play(c.animate.set_value(1.5), cuve.animate.set_fill(opacity=0.9), run_time=2.5)
        self.legende("Plus la solution est concentrée, moins il sort de lumière.")
        self.play(c.animate.set_value(0.3), cuve.animate.set_fill(opacity=0.5), run_time=1.5)
        A = mt(r"A=\log\left(\frac{I_0}{I}\right)", size=50).to_edge(UP, buff=1.2)
        self.play(Write(A))
        self.legende(r"L'\textbf{absorbance} $A$ mesure cette atténuation. Elle n'a pas d'unité.")
        self.efface()
        self.titre_haut("La loi de Beer-Lambert")
        bl = mt(r"A", "=", r"\varepsilon", r"\,\ell\,", "c", size=72).shift(UP * 0.8)
        bl[2].set_color(TURQ); bl[3].set_color(JAUNE); bl[4].set_color(BLEU)
        self.play(Write(bl), run_time=2)
        leg = VGroup(tx(r"$\varepsilon$ : coefficient d'absorption molaire ($\mathrm{L\cdot mol^{-1}\cdot cm^{-1}}$)", 32, TURQ),
                     tx(r"$\ell$ : épaisseur de solution traversée (cm)", 32, JAUNE),
                     tx(r"$c$ : concentration ($\mathrm{mol\cdot L^{-1}}$)", 32, BLEU)).arrange(DOWN, aligned_edge=LEFT, buff=0.3).next_to(bl, DOWN, buff=0.7)
        self.play(LaggedStart(*[FadeIn(l, shift=UP * 0.2) for l in leg], lag_ratio=0.4))
        self.legende(r"À longueur d'onde fixée, l'absorbance est \textbf{proportionnelle} à la concentration.")
        self.efface()
        self.titre_haut("Le dosage par étalonnage")
        ax, lx, ly = self.axes([0, 10, 2], [0, 1.2, 0.2], xl=7.5, yl=4.2, xlab=r"c\ (\mathrm{mmol\cdot L^{-1}})", ylab="A", pos=UP * 0.1 + LEFT * 0.5)
        self.play(Create(ax), Write(lx), Write(ly))
        data = [(2, 0.21), (4, 0.39), (6, 0.61), (8, 0.80), (10, 1.01)]
        pts = VGroup(*[Dot(ax.c2p(x, y), color=JAUNE) for x, y in data])
        self.legende("On mesure l'absorbance de solutions étalons de concentrations connues.", wait=0.3)
        self.play(LaggedStart(*[FadeIn(p, scale=0.3) for p in pts], lag_ratio=0.3))
        d = ax.plot(lambda x: 0.1 * x, x_range=[0, 11.5], color=BLEU, stroke_width=5)
        self.play(Create(d))
        self.legende("Les points sont alignés sur une droite passant par l'origine : la loi est vérifiée.")
        y0 = 0.53
        h = DashedLine(ax.c2p(0, y0), ax.c2p(5.3, y0), color=ROUGE)
        v = DashedLine(ax.c2p(5.3, y0), ax.c2p(5.3, 0), color=ROUGE)
        la = mt(r"A_s", size=34, color=ROUGE).next_to(ax.c2p(0, y0), LEFT)
        lc = mt(r"c_s", size=34, color=ROUGE).next_to(ax.c2p(5.3, 0), DOWN)
        self.play(Write(la), Create(h))
        self.play(Create(v), Write(lc))
        self.legende(r"On mesure $A_s$ pour la solution inconnue et on lit $c_s$ sur la droite.")
        self.bilan([r"A=\log\left(\frac{I_0}{I}\right)", r"A=\varepsilon\,\ell\,c=k\,c", tx("Dosage par étalonnage : droite $A = f(c)$, lecture graphique")])


class C02V4(Lecon):
    CHAP, KICK, TITRE = 2, "Cours", "Conductimétrie et loi de Kohlrausch"
    QUESTION = "Pourquoi l'eau salée conduit-elle le courant ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Des ions qui se déplacent")
        pl = Rectangle(width=0.2, height=3, color=GRIS, fill_opacity=1).shift(LEFT * 4)
        pr = Rectangle(width=0.2, height=3, color=GRIS, fill_opacity=1).shift(RIGHT * 4)
        lp = mt("+", size=50, color=ROUGE).next_to(pl, UP); lm = mt("-", size=50, color=BLEU).next_to(pr, UP)
        self.play(FadeIn(pl), FadeIn(pr), Write(lp), Write(lm))
        rng = np.random.default_rng(3)
        cat = VGroup(*[VGroup(Circle(radius=0.22, color=ROUGE, fill_opacity=0.5), mt("+", size=28)).move_to([rng.uniform(-3.4, 3.4), rng.uniform(-1.3, 1.3), 0]) for _ in range(9)])
        an = VGroup(*[VGroup(Circle(radius=0.22, color=BLEU, fill_opacity=0.5), mt("-", size=28)).move_to([rng.uniform(-3.4, 3.4), rng.uniform(-1.3, 1.3), 0]) for _ in range(9)])
        self.play(FadeIn(cat), FadeIn(an))
        self.legende("Les cations migrent vers l'électrode négative, les anions vers l'électrode positive.", wait=0)
        self.play(*[c.animate.shift(RIGHT * 1.2) for c in cat], *[a.animate.shift(LEFT * 1.2) for a in an], run_time=3, rate_func=linear)
        self.legende(r"La solution conduit le courant : on mesure sa \textbf{conductivité} $\sigma$ en $\mathrm{S\cdot m^{-1}}$.")
        self.efface()
        self.titre_haut("La loi de Kohlrausch")
        k = mt(r"\sigma=\sum_i \lambda_i\,[X_i]", size=64).shift(UP * 1)
        self.play(Write(k))
        self.legende(r"$\lambda_i$ : conductivité molaire ionique de l'ion $X_i$ ($\mathrm{S\cdot m^2\cdot mol^{-1}}$).")
        ex = mt(r"\sigma=\lambda_{\mathrm{Na^+}}[\mathrm{Na^+}]+\lambda_{\mathrm{Cl^-}}[\mathrm{Cl^-}]=(\lambda_{\mathrm{Na^+}}+\lambda_{\mathrm{Cl^-}})\,c", size=42, color=JAUNE).next_to(k, DOWN, buff=0.8)
        self.play(Write(ex), run_time=2)
        self.legende(r"Pour une solution de chlorure de sodium de concentration $c$ : $\sigma = k\,c$.")
        self.legende(r"Attention aux unités : les concentrations s'expriment ici en $\mathrm{mol\cdot m^{-3}}$.")
        self.efface()
        self.titre_haut("Dosage par étalonnage conductimétrique")
        ax, lx, ly = self.axes([0, 10, 2], [0, 1.2, 0.2], xl=7.5, yl=4.2, xlab=r"c", ylab=r"\sigma", pos=UP * 0.1)
        self.play(Create(ax), Write(lx), Write(ly))
        pts = VGroup(*[Dot(ax.c2p(x, 0.1 * x + d), color=JAUNE) for x, d in [(2, .01), (4, -.01), (6, .02), (8, -.02), (10, .01)]])
        self.play(LaggedStart(*[FadeIn(p) for p in pts], lag_ratio=0.3))
        self.play(Create(ax.plot(lambda x: 0.1 * x, x_range=[0, 11], color=BLEU, stroke_width=5)))
        self.legende(r"Même méthode qu'en spectrophotométrie : $\sigma$ est proportionnelle à $c$ (solutions diluées).")
        self.bilan([r"\sigma=\sum_i\lambda_i\,[X_i]", tx(r"$\sigma$ en $\mathrm{S\cdot m^{-1}}$, $[X_i]$ en $\mathrm{mol\cdot m^{-3}}$"), tx(r"Solution diluée : $\sigma = k\,c$")])


class C02V5(Lecon):
    CHAP, KICK, TITRE = 2, "Cours", "Spectroscopie infrarouge"
    QUESTION = "Comment reconnaître une fonction chimique dans une molécule ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Les liaisons vibrent")
        a = Circle(radius=0.45, color=GRIS, fill_opacity=0.8).shift(LEFT * 1.3)
        b = Circle(radius=0.3, color=WHITE, fill_opacity=0.9).shift(RIGHT * 1.3)
        la = mt("O", size=40, color=BLACK).move_to(a); lb = mt("H", size=36, color=BLACK).move_to(b)
        t = ValueTracker(0)
        ressort = always_redraw(lambda: Line(a.get_right(), b.get_left(), color=JAUNE, stroke_width=6))
        self.add(ressort); self.play(FadeIn(a), FadeIn(b), Write(la), Write(lb))
        b.add_updater(lambda m: m.move_to(RIGHT * (1.3 + 0.35 * np.sin(6 * t.get_value()))))
        lb.add_updater(lambda m: m.move_to(b))
        self.legende("Chaque liaison vibre à une fréquence qui lui est propre.", wait=0)
        self.play(t.animate.set_value(6), run_time=4, rate_func=linear)
        b.clear_updaters(); lb.clear_updaters()
        self.legende("Elle absorbe le rayonnement infrarouge de même fréquence.")
        self.efface()
        self.titre_haut("Le nombre d'onde")
        self.derivation([(r"\sigma=\frac{1}{\lambda}", r"Les spectres IR sont tracés en fonction du \textbf{nombre d'onde} $\sigma$, en $\mathrm{cm^{-1}}$."),
                         (r"\lambda=4\ \mu\mathrm{m}\ \Rightarrow\ \sigma=2\,500\ \mathrm{cm^{-1}}", "Exemple.")])
        self.efface()
        self.titre_haut("Lire un spectre IR")
        # axe des nombres d'onde décroissants : u = 4000 - sigma
        ax = Axes(x_range=[0, 3500, 500], y_range=[0, 100, 20], x_length=10, y_length=4, axis_config={"color": GRIS, "include_ticks": False}).shift(DOWN * 0.2)
        P = lambda sg, y: ax.c2p(4000 - sg, y)
        ticks = VGroup(*[mt(str(v).replace("000", "\\,000") if v >= 1000 else str(v), size=26).next_to(P(v, 0), DOWN, buff=0.15) for v in (4000, 3000, 2000, 1000)])
        lx = mt(r"\sigma\ (\mathrm{cm^{-1}})", size=30).next_to(ax.x_axis, RIGHT, buff=0.2)
        ly = tx("transmittance", 26).next_to(ax.y_axis, UP)
        def T(sg):
            v = 95 - 55 * np.exp(-((sg - 2950) / 320) ** 2) - 25 * np.exp(-((sg - 2950) / 40) ** 2) - 75 * np.exp(-((sg - 1715) / 25) ** 2) - 30 * np.exp(-((sg - 1250) / 50) ** 2)
            return max(v, 2)
        cur = ax.plot(lambda u: T(4000 - u), x_range=[0, 3500, 4], color=BLEU, stroke_width=4)
        self.play(Create(ax), Write(lx), Write(ly), Write(ticks))
        self.play(Create(cur), run_time=3)
        self.legende("Une bande = une liaison qui absorbe. On repère les bandes caractéristiques.")
        b1 = tx(r"O–H d'acide : très large", 28, ROUGE).next_to(P(2600, 50), RIGHT, buff=0.1)
        b3 = tx(r"C–H vers $2\,900$", 28, VERT).next_to(P(2950, 15), DOWN, buff=0.1)
        b2 = tx(r"C=O : fine, intense, vers $1\,700$", 28, JAUNE).next_to(P(1715, 20), RIGHT, buff=0.15)
        for b in (b1, b3, b2):
            self.play(FadeIn(b))
            self.wait(1)
        self.legende("Ici : un groupe O–H et un groupe C=O… c'est un acide carboxylique.")
        self.bilan([r"\sigma=\frac{1}{\lambda}\ \ (\mathrm{cm^{-1}})", tx(r"O–H : large vers $3\,200$–$3\,400$ (alcool), très large $2\,500$–$3\,200$ (acide)"),
                    tx(r"C=O : bande fine et intense vers $1\,700\ \mathrm{cm^{-1}}$"), tx(r"C–H : vers $2\,900\ \mathrm{cm^{-1}}$")])
