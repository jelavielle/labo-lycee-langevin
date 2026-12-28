from tb import *

VIDEOS = [("C06V1", "Rappels de maths : vecteurs, coordonnées et dérivées usuelles"),
          ("C06V2", "Rappels de 2de-1re : référentiel, trajectoire et vecteur vitesse"),
          ("C06V3", "Position, vitesse et accélération"),
          ("C06V4", "Construire les vecteurs sur une chronophotographie"),
          ("C06V5", "Mouvements rectilignes et mouvement circulaire")]


def vec(s):
    return r"\overrightarrow{%s}" % s


class C06V1(Lecon):
    CHAP, KICK, TITRE = 6, "Rappels de maths", "Vecteurs et dérivées usuelles"

    def construct(self):
        self.ouverture()
        self.titre_haut("Coordonnées et norme d'un vecteur")
        pl = NumberPlane(x_range=[-1, 6], y_range=[-1, 4], x_length=7, y_length=5, background_line_style={"stroke_color": "#22303a"}).shift(LEFT * 2.5 + DOWN * 0.3)
        self.play(Create(pl), run_time=1)
        O = pl.c2p(0, 0); P = pl.c2p(4, 3)
        u = Arrow(O, P, buff=0, color=JAUNE, stroke_width=6)
        self.play(GrowArrow(u))
        hx = DashedLine(O, pl.c2p(4, 0), color=BLEU); hy = DashedLine(pl.c2p(4, 0), P, color=ROUGE)
        self.play(Create(hx), Create(hy))
        lx_ = mt("u_x=4", size=34, color=BLEU).next_to(hx, DOWN); ly_ = mt("u_y=3", size=34, color=ROUGE).next_to(hy, RIGHT)
        self.play(Write(lx_), Write(ly_))
        n = mt(r"\|\overrightarrow{u}\|=\sqrt{u_x^2+u_y^2}=\sqrt{16+9}=5", size=40).shift(RIGHT * 3.4 + UP * 1.5)
        self.play(Write(n))
        self.legende("Pythagore donne la norme à partir des coordonnées.")
        self.efface()
        self.titre_haut("Dériver les fonctions usuelles")
        T = VGroup(*[VGroup(mt(a, size=44), mt(r"\longrightarrow", size=40, color=GRIS), mt(b, size=44, color=JAUNE)).arrange(RIGHT, buff=0.5)
                     for a, b in [("k", "0"), ("a\\,t", "a"), ("t^{2}", "2\\,t"), ("t^{n}", "n\\,t^{n-1}"), ("\\cos(\\omega t)", "-\\omega\\sin(\\omega t)"), ("\\sin(\\omega t)", "\\omega\\cos(\\omega t)")]]).arrange(DOWN, buff=0.35, aligned_edge=LEFT).shift(DOWN * 0.2)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.3) for r in T], lag_ratio=0.3), run_time=3)
        self.legende(r"Exemple : $x(t) = 3t^2 + 2t + 1$ donne $x'(t) = 6t + 2$.")
        self.bilan([r"\|\overrightarrow{u}\|=\sqrt{u_x^2+u_y^2}", r"(t^{n})'=n\,t^{n-1}", r"(\cos\omega t)'=-\omega\sin\omega t"])


class C06V2(Lecon):
    CHAP, KICK, TITRE = 6, "Rappels de 2de et 1re", "Référentiel et vecteur vitesse"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le mouvement dépend du référentiel")
        train = Rectangle(width=4, height=1.2, color=BLEU, fill_opacity=0.3).shift(LEFT * 3 + DOWN * 0.5)
        pass_ = Dot(train.get_center(), color=JAUNE, radius=0.15)
        sol = Line(LEFT * 7, RIGHT * 7, color=GRIS).shift(DOWN * 1.2)
        self.play(Create(sol), FadeIn(train), FadeIn(pass_))
        self.play(train.animate.shift(RIGHT * 5), pass_.animate.shift(RIGHT * 5), run_time=3)
        self.legende("Le voyageur est immobile dans le référentiel du train, en mouvement dans le référentiel terrestre.")
        self.legende("Un référentiel : un solide de référence, un repère d'espace et une horloge.")
        self.efface()
        self.titre_haut("Le vecteur vitesse moyenne")
        pts = [np.array([-5 + 1.6 * i, -1.5 + 0.9 * i - 0.12 * i * i, 0]) for i in range(7)]
        ds = VGroup(*[Dot(p, color=WHITE) for p in pts])
        labs = VGroup(*[mt(f"M_{i}", size=28).next_to(p, DOWN, buff=0.15) for i, p in enumerate(pts)])
        self.play(LaggedStart(*[FadeIn(d) for d in ds], lag_ratio=0.15), Write(labs))
        v = Arrow(pts[2], pts[2] + (pts[3] - pts[1]) * 0.9, buff=0, color=JAUNE, stroke_width=6)
        lv = mt(r"\overrightarrow{v}_2", size=40, color=JAUNE).next_to(v.get_end(), UP)
        self.play(GrowArrow(v), Write(lv))
        self.legende(r"$\overrightarrow{v}_2 \approx \dfrac{\overrightarrow{M_1M_3}}{2\,\Delta t}$ : tangent à la trajectoire, dans le sens du mouvement.")
        self.bilan([tx("Référentiel : solide de référence + repère + horloge"), r"\overrightarrow{v}_i\approx\frac{\overrightarrow{M_{i-1}M_{i+1}}}{2\,\Delta t}"])


class C06V3(Lecon):
    CHAP, KICK, TITRE = 6, "Cours", "Position, vitesse et accélération"
    QUESTION = "Comment décrire un mouvement avec des dérivées ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le vecteur position")
        pl = NumberPlane(x_range=[-1, 7], y_range=[-1, 4], x_length=8, y_length=5, background_line_style={"stroke_color": "#22303a"}).shift(LEFT * 1.5 + DOWN * 0.3)
        self.play(Create(pl), run_time=1)
        traj = pl.plot(lambda x: -0.2 * (x - 3) ** 2 + 3, x_range=[0, 6.5], color=GRIS)
        self.play(Create(traj))
        t = ValueTracker(0.5)
        M = lambda: pl.c2p(t.get_value(), -0.2 * (t.get_value() - 3) ** 2 + 3)
        om = always_redraw(lambda: Arrow(pl.c2p(0, 0), M(), buff=0, color=BLEU, stroke_width=5))
        dot = always_redraw(lambda: Dot(M(), color=WHITE))
        vv = always_redraw(lambda: Arrow(M(), M() + 1.1 * normalize(np.array([1, -0.4 * (t.get_value() - 3), 0])), buff=0, color=JAUNE, stroke_width=6))
        self.play(GrowArrow(om), FadeIn(dot))
        l = mt(r"\overrightarrow{OM}(t)=x(t)\,\overrightarrow{\imath}+y(t)\,\overrightarrow{\jmath}", size=40, color=BLEU).to_corner(UR).shift(DOWN * 0.8)
        self.play(Write(l))
        self.add(vv)
        self.play(t.animate.set_value(6), run_time=4)
        self.legende(r"Le vecteur vitesse (en jaune) est toujours \textbf{tangent} à la trajectoire.")
        self.efface()
        self.titre_haut("Dériver pour passer de l'un à l'autre")
        g = VGroup(mt(vec("OM"), size=56, color=BLEU), mt(r"\overrightarrow{v}=\frac{\mathrm{d}\overrightarrow{OM}}{\mathrm{d}t}", size=56, color=JAUNE),
                   mt(r"\overrightarrow{a}=\frac{\mathrm{d}\overrightarrow{v}}{\mathrm{d}t}", size=56, color=ROUGE)).arrange(RIGHT, buff=1.4)
        ars = VGroup(Arrow(g[0].get_right(), g[1].get_left(), color=GRIS), Arrow(g[1].get_right(), g[2].get_left(), color=GRIS))
        lab = VGroup(tx("dériver", 28, GRIS).next_to(ars[0], UP), tx("dériver", 28, GRIS).next_to(ars[1], UP))
        self.play(Write(g[0])); self.play(GrowArrow(ars[0]), FadeIn(lab[0]), Write(g[1])); self.play(GrowArrow(ars[1]), FadeIn(lab[1]), Write(g[2]))
        self.legende(r"Vitesse en $\mathrm{m\cdot s^{-1}}$, accélération en $\mathrm{m\cdot s^{-2}}$.")
        self.efface()
        self.titre_haut("Exemple")
        self.derivation([(r"x(t)=2t^2+3t\qquad y(t)=5", "Équations horaires du mouvement."),
                         (r"v_x(t)=4t+3\qquad v_y(t)=0", r"On dérive chaque coordonnée."),
                         (r"a_x=4\ \mathrm{m\cdot s^{-2}}\qquad a_y=0", "On dérive encore : accélération constante.")])
        self.bilan([r"\overrightarrow{v}=\frac{\mathrm{d}\overrightarrow{OM}}{\mathrm{d}t}\qquad v_x=\frac{\mathrm{d}x}{\mathrm{d}t}", r"\overrightarrow{a}=\frac{\mathrm{d}\overrightarrow{v}}{\mathrm{d}t}\qquad a_x=\frac{\mathrm{d}v_x}{\mathrm{d}t}"])


class C06V4(Lecon):
    CHAP, KICK, TITRE = 6, "Cours", "Construire les vecteurs sur une chronophotographie"

    def construct(self):
        self.ouverture()
        self.titre_haut("Une chronophotographie")
        P = [np.array([-5.5 + 1.5 * i, 2.0 - 0.12 * i * i * 1.6 + 0.0 * i, 0]) for i in range(8)]
        P = [np.array([-5.5 + 1.5 * i, 2.2 - 0.08 * i * i, 0]) for i in range(8)]
        ds = VGroup(*[Dot(p, color=WHITE) for p in P]); ls = VGroup(*[mt(f"M_{i}", size=26).next_to(p, UR, buff=0.08) for i, p in enumerate(P)])
        self.play(LaggedStart(*[FadeIn(d) for d in ds], lag_ratio=0.15), Write(ls))
        self.legende(r"Positions du centre d'une balle à intervalles réguliers $\Delta t$.")
        s = 0.55
        v3 = Arrow(P[3], P[3] + s * (P[4] - P[2]), buff=0, color=JAUNE, stroke_width=6)
        v5 = Arrow(P[5], P[5] + s * (P[6] - P[4]), buff=0, color=JAUNE, stroke_width=6)
        l3 = mt(r"\overrightarrow{v}_3", size=34, color=JAUNE).next_to(v3.get_end(), UP, buff=0.1); l5 = mt(r"\overrightarrow{v}_5", size=34, color=JAUNE).next_to(v5.get_end(), RIGHT, buff=0.1)
        self.play(Create(DashedLine(P[2], P[4], color=GRIS)))
        self.play(GrowArrow(v3), Write(l3))
        self.legende(r"$\overrightarrow{v}_3 = \dfrac{\overrightarrow{M_2M_4}}{2\Delta t}$ : on trace une flèche parallèle à $M_2M_4$, avec une échelle.")
        self.play(Create(DashedLine(P[4], P[6], color=GRIS)), GrowArrow(v5), Write(l5))
        self.efface(ds, ls, v3, v5, l3, l5)
        self.titre_haut("Le vecteur accélération")
        dv = v5.copy().shift(P[3] - P[5])
        self.play(TransformFromCopy(v5, dv))
        d = Arrow(v3.get_end(), dv.get_end(), buff=0, color=ROUGE, stroke_width=6)
        self.play(GrowArrow(d))
        ld = mt(r"\Delta\overrightarrow{v}", size=34, color=ROUGE).next_to(d, RIGHT, buff=0.1)
        self.play(Write(ld))
        a4 = Arrow(P[4], P[4] + 1.3 * normalize(d.get_end() - d.get_start()), buff=0, color=ROUGE, stroke_width=6)
        la = mt(r"\overrightarrow{a}_4", size=34, color=ROUGE).next_to(a4.get_end(), LEFT, buff=0.1)
        self.play(GrowArrow(a4), Write(la))
        self.legende(r"$\overrightarrow{a}_4 = \dfrac{\overrightarrow{v}_5 - \overrightarrow{v}_3}{2\,\Delta t}$ : ici il est vertical, vers le bas.")
        self.bilan([r"\overrightarrow{v}_i=\frac{\overrightarrow{M_{i-1}M_{i+1}}}{2\Delta t}", r"\overrightarrow{a}_i=\frac{\overrightarrow{v}_{i+1}-\overrightarrow{v}_{i-1}}{2\Delta t}"])


class C06V5(Lecon):
    CHAP, KICK, TITRE = 6, "Cours", "Mouvements rectilignes et circulaire"

    def construct(self):
        self.ouverture()
        self.titre_haut("Mouvements rectilignes")
        rail = Line(LEFT * 6, RIGHT * 6, color=GRIS).shift(UP * 1)
        rail2 = rail.copy().shift(DOWN * 2)
        self.play(Create(rail), Create(rail2))
        a = Dot(rail.get_start() + RIGHT * 0.5, color=BLEU, radius=0.15); b = Dot(rail2.get_start() + RIGHT * 0.5, color=ROUGE, radius=0.15)
        la = tx(r"uniforme : $\overrightarrow{v}$ constant, $\overrightarrow{a} = \overrightarrow{0}$", 32, BLEU).next_to(rail, UP)
        lb = tx(r"uniformément accéléré : $\overrightarrow{a}$ constant", 32, ROUGE).next_to(rail2, UP)
        self.play(FadeIn(a), FadeIn(b), FadeIn(la), FadeIn(lb))
        t = ValueTracker(0)
        a.add_updater(lambda m: m.move_to(rail.get_start() + RIGHT * (0.5 + 2.2 * t.get_value())))
        b.add_updater(lambda m: m.move_to(rail2.get_start() + RIGHT * (0.5 + 0.43 * t.get_value() ** 2)))
        self.play(t.animate.set_value(5), run_time=4, rate_func=linear)
        a.clear_updaters(); b.clear_updaters()
        self.legende(r"Accéléré : $v_x(t) = a\,t + v_0$ et $x(t) = \tfrac12 a t^2 + v_0 t + x_0$.")
        self.efface()
        self.titre_haut("Mouvement circulaire uniforme")
        C = Circle(radius=2.2, color=GRIS).shift(LEFT * 2.5)
        O = Dot(C.get_center(), color=WHITE)
        self.play(Create(C), FadeIn(O))
        th = ValueTracker(0)
        Mp = lambda: C.get_center() + 2.2 * np.array([np.cos(th.get_value()), np.sin(th.get_value()), 0])
        dot = always_redraw(lambda: Dot(Mp(), color=WHITE))
        v = always_redraw(lambda: Arrow(Mp(), Mp() + 1.5 * np.array([-np.sin(th.get_value()), np.cos(th.get_value()), 0]), buff=0, color=JAUNE, stroke_width=6))
        a = always_redraw(lambda: Arrow(Mp(), Mp() + 1.2 * normalize(C.get_center() - Mp()), buff=0, color=ROUGE, stroke_width=6))
        self.add(dot, v, a)
        f = VGroup(tx(r"$\overrightarrow{v}$ : tangent, $v$ constante", 32, JAUNE), tx(r"$\overrightarrow{a}$ : vers le centre", 32, ROUGE),
                   mt(r"a=\frac{v^{2}}{R}", size=52, color=ROUGE)).arrange(DOWN, buff=0.4, aligned_edge=LEFT).shift(RIGHT * 3.6)
        self.play(th.animate.set_value(TAU), FadeIn(f[0]), run_time=4, rate_func=linear)
        self.play(FadeIn(f[1]), Write(f[2]))
        self.legende(r"La vitesse garde la même valeur mais change de direction : l'accélération est \textbf{centripète}.")
        self.legende(r"Dans le repère de Frenet : $\overrightarrow{a} = \dfrac{\mathrm{d}v}{\mathrm{d}t}\,\overrightarrow{u_t} + \dfrac{v^2}{R}\,\overrightarrow{u_n}$.")
        self.bilan([tx(r"Rectiligne uniforme : $\overrightarrow{a} = \overrightarrow{0}$"), tx(r"Uniformément accéléré : $\overrightarrow{a}$ constant"),
                    r"\text{Circulaire uniforme : }a=\frac{v^{2}}{R}\ \text{vers le centre}", r"\overrightarrow{a}=\frac{\mathrm{d}v}{\mathrm{d}t}\overrightarrow{u_t}+\frac{v^2}{R}\overrightarrow{u_n}"])
