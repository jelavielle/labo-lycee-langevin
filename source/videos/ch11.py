from tb import *

VIDEOS = [("C11V1", "Rappels de maths : angles en radians et approximation des petits angles"),
          ("C11V2", "Rappels de 1re : onde progressive, période et longueur d’onde"),
          ("C11V3", "Intensité sonore et niveau sonore"),
          ("C11V4", "La diffraction"),
          ("C11V5", "Les interférences"),
          ("C11V6", "L’effet Doppler")]


class C11V1(Lecon):
    CHAP, KICK, TITRE = 11, "Rappels de maths", "Radians et petits angles"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le radian")
        C = Circle(radius=2.2, color=GRIS).shift(LEFT * 2.5 + DOWN * 0.2)
        O = C.get_center()
        self.play(Create(C))
        r1 = Line(O, O + RIGHT * 2.2, color=BLEU, stroke_width=5)
        arc = Arc(radius=2.2, start_angle=0, angle=1, arc_center=O, color=JAUNE, stroke_width=7)
        r2 = Line(O, O + 2.2 * np.array([np.cos(1), np.sin(1), 0]), color=BLEU, stroke_width=5)
        self.play(Create(r1), Write(mt("R", size=36, color=BLEU).next_to(r1, DOWN)))
        self.play(Create(arc), Create(r2))
        self.play(Write(mt("R", size=36, color=JAUNE).next_to(arc.point_from_proportion(0.5), UR, buff=0.1)))
        t = VGroup(tx("Un angle de 1 radian intercepte un arc de longueur égale au rayon.", 32), mt(r"180^\circ=\pi\ \mathrm{rad}", size=48, color=JAUNE)).arrange(DOWN, buff=0.5).shift(RIGHT * 3.4)
        largeur(t, 6)
        self.play(FadeIn(t))
        self.wait(2)
        self.efface()
        self.titre_haut("L'approximation des petits angles")
        ax, lx, ly = self.axes([0, 0.6, 0.1], [0, 0.7, 0.1], xl=7, yl=4, xlab=r"\theta\ (\mathrm{rad})", ylab="")
        a = ax.plot(lambda x: x, x_range=[0, 0.6], color=JAUNE, stroke_width=5); b = ax.plot(np.tan, x_range=[0, 0.6], color=BLEU, stroke_width=5)
        self.play(Create(ax), Write(lx), Create(a), Create(b))
        self.play(Write(mt(r"\tan\theta", size=36, color=BLEU).next_to(ax.c2p(0.6, np.tan(0.6)), LEFT)), Write(mt(r"\theta", size=36, color=JAUNE).next_to(ax.c2p(0.6, 0.6), DOWN)))
        self.legende(r"Pour $\theta$ petit et \textbf{en radians}, $\tan\theta \approx \sin\theta \approx \theta$.")
        self.bilan([r"\pi\ \mathrm{rad}=180^\circ", tx(r"Petits angles : $\tan\theta \approx \theta$ (en radians)")])


class C11V2(Lecon):
    CHAP, KICK, TITRE = 11, "Rappels de 1re", "Onde progressive périodique"

    def construct(self):
        self.ouverture()
        self.titre_haut("Une double périodicité")
        ax = Axes(x_range=[0, 12, 1], y_range=[-1.5, 1.5, 1], x_length=11, y_length=3, axis_config={"color": GRIS, "include_ticks": False}).shift(DOWN * 0.2)
        self.play(Create(ax))
        t = ValueTracker(0)
        w = always_redraw(lambda: ax.plot(lambda x: np.sin(2 * PI * (x / 4 - t.get_value())), x_range=[0, 12], color=BLEU, stroke_width=5))
        self.add(w)
        lam = DoubleArrow(ax.c2p(1, 1.3), ax.c2p(5, 1.3), buff=0, color=JAUNE)
        self.play(GrowFromCenter(lam), Write(mt(r"\lambda", size=40, color=JAUNE).next_to(lam, UP, buff=0.1)))
        self.legende(r"Dans l'espace : la longueur d'onde $\lambda$ (m). Dans le temps : la période $T$ (s).", wait=0)
        self.play(t.animate.set_value(2), run_time=5, rate_func=linear)
        self.efface()
        self.titre_haut("Les relations")
        self.colonne([r"v=\frac{\lambda}{T}=\lambda\,f", r"\tau=\frac{d}{v}"], size=60, align=ORIGIN)
        self.legende(r"$v$ : célérité ; $f = 1/T$ : fréquence ; $\tau$ : retard pour parcourir la distance $d$.")
        self.bilan([r"\lambda=v\,T=\frac{v}{f}", r"\tau=\frac{d}{v}"])


class C11V3(Lecon):
    CHAP, KICK, TITRE = 11, "Cours", "Intensité sonore et niveau sonore"
    QUESTION = "Pourquoi deux violons ne font-ils pas « deux fois plus de bruit » ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("L'intensité sonore")
        S = Dot(LEFT * 4, color=JAUNE, radius=0.15)
        self.play(FadeIn(S))
        rings = VGroup(*[Circle(radius=r, color=BLEU, stroke_width=3).move_to(S) for r in (1, 2, 3)])
        self.play(LaggedStart(*[Create(c) for c in rings], lag_ratio=0.3))
        I = mt(r"I=\frac{P}{S}=\frac{P}{4\pi d^{2}}", size=50).shift(RIGHT * 3 + UP * 0.8)
        self.play(Write(I))
        self.legende(r"La puissance se répartit sur une sphère de plus en plus grande : $I$ (en $\mathrm{W\cdot m^{-2}}$) diminue comme $1/d^2$.")
        self.efface()
        self.titre_haut("Le niveau d'intensité sonore")
        L = mt(r"L=10\,\log\left(\frac{I}{I_0}\right)", size=60).shift(UP * 1)
        self.play(Write(L)); self.boite(L)
        self.legende(r"$I_0 = 1{,}0\times10^{-12}\ \mathrm{W\cdot m^{-2}}$ : seuil d'audibilité. $L$ en décibels (dB).")
        bar = VGroup(*[VGroup(Rectangle(width=0.5, height=h / 30, stroke_width=0, fill_color=interpolate_color(ManimColor(VERT), ManimColor(ROUGE), h / 130), fill_opacity=0.9), tx(n, 22)) for h, n in [(20, "murmure"), (60, "conversation"), (85, "seuil de danger"), (120, "concert")]])
        for g in bar: g[1].next_to(g[0], DOWN)
        bar.arrange(RIGHT, buff=1.2, aligned_edge=DOWN).shift(DOWN * 1.6)
        self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in bar], lag_ratio=0.3))
        self.wait(1)
        self.efface()
        self.titre_haut("Deux sources identiques")
        self.derivation([(r"L_2=10\log\left(\frac{2I}{I_0}\right)", "Les intensités s'additionnent, pas les niveaux."),
                         (r"L_2=10\log 2+10\log\left(\frac{I}{I_0}\right)", r"Logarithme d'un produit."),
                         (r"L_2=L+3\ \mathrm{dB}", "Doubler l'intensité ajoute seulement 3 dB.")])
        self.efface()
        self.titre_haut("L'atténuation")
        self.colonne([r"A=L_{\text{émis}}-L_{\text{reçu}}\quad(\mathrm{dB})"], size=52, align=ORIGIN)
        self.legende("Atténuation géométrique (éloignement) et par absorption (paroi, bouchons d'oreille).")
        self.bilan([r"I=\frac{P}{4\pi d^2}", r"L=10\log\frac{I}{I_0}", tx("Doubler l'intensité : +3 dB"), r"A=L_1-L_2"])


class C11V4(Lecon):
    CHAP, KICK, TITRE = 11, "Cours", "La diffraction"
    QUESTION = "Pourquoi entend-on derrière un mur, mais ne voit-on pas ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Une onde passe par une ouverture")
        a = ValueTracker(2.0)
        mur = always_redraw(lambda: VGroup(Line(UP * 3, UP * a.get_value() / 2, color=WHITE, stroke_width=8), Line(DOWN * a.get_value() / 2, DOWN * 3, color=WHITE, stroke_width=8)).shift(LEFT * 1.5))
        self.add(mur)
        inc = VGroup(*[Line(UP * 2.8, DOWN * 2.8, color=BLEU, stroke_width=3).shift(LEFT * (5.5 - 0.8 * k)) for k in range(5)])
        self.play(LaggedStart(*[Create(l) for l in inc], lag_ratio=0.1))
        def apres():
            aa = a.get_value()
            g = VGroup()
            for k in range(1, 6):
                r = 0.8 * k
                if aa > 1.6:
                    g.add(Line([-1.5 + r, aa / 2, 0], [-1.5 + r, -aa / 2, 0], color=BLEU, stroke_width=3))
                else:
                    g.add(Arc(radius=r, start_angle=-1.4, angle=2.8, arc_center=[-1.5, 0, 0], color=BLEU, stroke_width=3))
            return g
        ap = always_redraw(apres)
        self.add(ap)
        la = always_redraw(lambda: mt(r"a=%s\,\lambda" % nf(a.get_value() / 0.8, 1), size=38, color=JAUNE).to_corner(UR, buff=0.8).shift(DOWN * 0.5))
        self.add(la)
        self.legende(r"Quand l'ouverture est grande devant $\lambda$, l'onde continue tout droit.", wait=1.5)
        self.play(a.animate.set_value(0.6), run_time=2)
        self.legende(r"Quand $a$ est de l'ordre de $\lambda$ ou plus petit, l'onde s'étale : c'est la \textbf{diffraction}.")
        self.efface()
        self.titre_haut("L'écart angulaire")
        fe = Line(UP * 0.4, DOWN * 0.4, color=WHITE, stroke_width=8).shift(LEFT * 5)
        S = LEFT * 5
        ecr = Line(UP * 2.5, DOWN * 2.5, color=GRIS, stroke_width=4).shift(RIGHT * 4.5)
        r1 = Line(S, RIGHT * 4.5 + UP * 1.3, color=ROUGE); r0 = DashedLine(S, RIGHT * 4.5, color=GRIS)
        self.play(Create(ecr), Create(r0), Create(r1))
        th = Arc(radius=2.2, start_angle=0, angle=np.arctan(1.3 / 9.5), arc_center=S, color=JAUNE); lth = mt(r"\theta", size=40, color=JAUNE).next_to(th, RIGHT, buff=0.1)
        self.play(Create(th), Write(lth))
        tache = Rectangle(width=0.25, height=2.6, stroke_width=0, fill_color=ROUGE, fill_opacity=0.7).move_to(RIGHT * 4.75)
        self.play(FadeIn(tache))
        bL = Brace(tache, RIGHT); lL = mt("L", size=40).next_to(bL, RIGHT)
        bD = BraceBetweenPoints(S, RIGHT * 4.5, DOWN).shift(DOWN * 0.6); lD = mt("D", size=40).next_to(bD, DOWN)
        self.play(GrowFromCenter(bL), Write(lL), GrowFromCenter(bD), Write(lD))
        f = mt(r"\theta=\frac{\lambda}{a}", size=60, color=JAUNE).shift(UP * 2.2 + LEFT * 1)
        self.play(Write(f))
        self.legende(r"$\theta$ en radians : demi-largeur angulaire de la tache centrale.")
        self.derivation([(r"\tan\theta=\frac{L/2}{D}\approx\theta", "Petits angles."),
                         (r"L=\frac{2\,\lambda\,D}{a}", r"La tache est d'autant plus large que la fente est fine.")], pos=DOWN * 2.2, size=44)
        self.bilan([tx(r"Diffraction marquée si $a \lesssim \lambda$"), r"\theta=\frac{\lambda}{a}", r"L=\frac{2\lambda D}{a}"])


class C11V5(Lecon):
    CHAP, KICK, TITRE = 11, "Cours", "Les interférences"

    def construct(self):
        self.ouverture()
        self.titre_haut("Deux ondes qui se superposent")
        ax1 = Axes(x_range=[0, 4 * PI, 1], y_range=[-2.2, 2.2, 1], x_length=10, y_length=2.4, axis_config={"color": GRIS, "include_ticks": False}).shift(UP * 0.9)
        self.play(Create(ax1))
        ph = ValueTracker(0)
        w1 = ax1.plot(np.sin, x_range=[0, 4 * PI], color=BLEU, stroke_width=3)
        w2 = always_redraw(lambda: ax1.plot(lambda x: np.sin(x + ph.get_value()), x_range=[0, 4 * PI], color=ROUGE, stroke_width=3))
        s = always_redraw(lambda: ax1.plot(lambda x: np.sin(x) + np.sin(x + ph.get_value()), x_range=[0, 4 * PI], color=JAUNE, stroke_width=5).shift(DOWN * 2.4))
        self.play(Create(w1)); self.add(w2, s)
        self.legende(r"En phase : les amplitudes s'ajoutent, \textbf{interférences constructives}.")
        self.play(ph.animate.set_value(PI), run_time=3)
        self.legende(r"En opposition de phase : elles s'annulent, \textbf{interférences destructives}.")
        self.efface()
        self.titre_haut("La différence de marche")
        self.colonne([r"\delta=d_2-d_1", tx(r"constructives : $\delta = k\,\lambda$", 40, JAUNE), tx(r"destructives : $\delta = \left(k+\tfrac12\right)\lambda$", 40, BLEU)], size=52, align=ORIGIN)
        self.legende(r"$k$ entier relatif. Il faut deux sources \textbf{cohérentes} : même fréquence, déphasage constant.")
        self.efface()
        self.titre_haut("Les fentes d'Young")
        fr_ = VGroup(*[Rectangle(width=0.26, height=0.5, stroke_width=0, fill_color=ROUGE, fill_opacity=0.25 + 0.75 * np.cos(PI * k / 2) ** 2) for k in range(-8, 9)]).arrange(RIGHT, buff=0).shift(UP * 0.4)
        self.play(FadeIn(fr_, lag_ratio=0.05))
        bi = BraceBetweenPoints(fr_[8].get_center(), fr_[10].get_center(), DOWN).shift(DOWN * 0.3); li = mt("i", size=40).next_to(bi, DOWN)
        self.play(GrowFromCenter(bi), Write(li))
        f = mt(r"i=\frac{\lambda\,D}{b}", size=60, color=JAUNE).shift(DOWN * 1.6)
        self.play(Write(f))
        self.legende(r"Franges brillantes et sombres régulièrement espacées de l'\textbf{interfrange} $i$ ; $b$ : distance entre les fentes.")
        self.bilan([r"\delta=k\lambda\ :\ \text{constructives}", r"\delta=(k+\tfrac12)\lambda\ :\ \text{destructives}", r"i=\frac{\lambda D}{b}"])


class C11V6(Lecon):
    CHAP, KICK, TITRE = 11, "Cours", "L'effet Doppler"
    QUESTION = "Pourquoi la sirène change-t-elle de son quand l'ambulance passe ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Une source qui se déplace")
        t = ValueTracker(0)
        vs, c = 0.5, 1.5
        def fronts():
            T = t.get_value(); g = VGroup()
            for k in range(int(T / 0.6) + 1):
                te = k * 0.6
                if te > T: break
                r = c * (T - te)
                g.add(Circle(radius=max(r, 0.01), color=BLEU, stroke_width=3).move_to([-4 + vs * te, 0, 0]))
            return g
        F = always_redraw(fronts)
        src = always_redraw(lambda: Dot([-4 + vs * t.get_value(), 0, 0], color=JAUNE, radius=0.14))
        self.add(F, src)
        self.play(t.animate.set_value(6), run_time=6, rate_func=linear)
        self.legende("Devant la source, les fronts d'onde sont resserrés : la fréquence perçue est plus grande (son plus aigu).")
        self.legende("Derrière, ils sont espacés : la fréquence perçue est plus faible (son plus grave).")
        F.clear_updaters(); src.clear_updaters()
        self.efface()
        self.titre_haut("La formule (source qui s'approche)")
        self.derivation([(r"\lambda_R=\lambda_E-v_E\,T_E", "Pendant une période, la source avance vers le récepteur."),
                         (r"f_R=\frac{c}{c-v_E}\,f_E", r"Fréquence reçue (récepteur immobile)."),
                         (r"\Delta f=f_R-f_E\approx\frac{v_E}{c}\,f_E", r"Si $v_E \ll c$ : le décalage Doppler.")])
        self.legende("Applications : radar de vitesse, échographie Doppler, vitesse des étoiles (décalage vers le rouge).")
        self.bilan([tx("Source qui s'approche : $f_R > f_E$ ; qui s'éloigne : $f_R < f_E$"), r"\Delta f\approx\frac{v}{c}\,f_E"])
