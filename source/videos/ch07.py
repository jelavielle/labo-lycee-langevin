from tb import *

VIDEOS = [("C07V1", "Rappels de maths : primitives et projections d’un vecteur"),
          ("C07V2", "Rappels de 1re : forces, champs et énergie mécanique"),
          ("C07V3", "La deuxième loi de Newton"),
          ("C07V4", "Mouvement dans le champ de pesanteur uniforme"),
          ("C07V5", "Particule chargée dans un champ électrique uniforme"),
          ("C07V6", "L’approche énergétique")]


class C07V1(Lecon):
    CHAP, KICK, TITRE = 7, "Rappels de maths", "Primitives et projections"

    def construct(self):
        self.ouverture()
        self.titre_haut("Remonter de l'accélération à la position")
        self.derivation([(r"a_x(t)=-g", r"On connaît l'accélération : il faut une fonction dont la dérivée vaut $-g$."),
                         (r"v_x(t)=-g\,t+C_1", r"Une primitive est définie à une constante près."),
                         (r"v_x(t)=-g\,t+v_{0x}", r"La constante est fixée par la condition initiale : $v_x(0) = v_{0x}$."),
                         (r"x(t)=-\tfrac12 g\,t^2+v_{0x}\,t+x_0", r"On recommence pour la position, avec $x(0) = x_0$.")])
        self.efface()
        self.titre_haut("Projeter un vecteur")
        O = LEFT * 3 + DOWN * 1.5
        v = Arrow(O, O + 4 * np.array([np.cos(0.7), np.sin(0.7), 0]), buff=0, color=JAUNE, stroke_width=6)
        hx = Arrow(O, O + RIGHT * 4 * np.cos(0.7), buff=0, color=BLEU, stroke_width=5)
        hy = Arrow(O, O + UP * 4 * np.sin(0.7), buff=0, color=ROUGE, stroke_width=5)
        arc = Arc(radius=0.9, start_angle=0, angle=0.7, arc_center=O, color=WHITE)
        la = mt(r"\alpha", size=36).move_to(O + 1.2 * np.array([np.cos(0.35), np.sin(0.35), 0]))
        self.play(GrowArrow(v), Write(mt(r"\overrightarrow{v}_0", size=40, color=JAUNE).next_to(v.get_end(), UR, buff=0.1)))
        self.play(Create(arc), Write(la))
        self.play(GrowArrow(hx), GrowArrow(hy))
        f = VGroup(mt(r"v_{0x}=v_0\cos\alpha", size=46, color=BLUE_B), mt(r"v_{0y}=v_0\sin\alpha", size=46, color=ROUGE)).arrange(DOWN, buff=0.4, aligned_edge=LEFT).shift(RIGHT * 3.3)
        self.play(Write(f))
        self.legende(r"Côté adjacent à l'angle : cosinus ; côté opposé : sinus.")
        self.bilan([tx("Primitive : on « remonte » la dérivée, puis on fixe la constante avec les conditions initiales"), r"v_{0x}=v_0\cos\alpha\qquad v_{0y}=v_0\sin\alpha"])


class C07V2(Lecon):
    CHAP, KICK, TITRE = 7, "Rappels de 1re", "Forces, champs et énergie"

    def construct(self):
        self.ouverture()
        self.titre_haut("Deux champs uniformes")
        g = VGroup(*[Arrow(UP * 0.6, DOWN * 0.6, color=BLEU, buff=0).shift([x, 0.6, 0]) for x in np.linspace(-6, -1.5, 5)])
        lg = mt(r"\overrightarrow{P}=m\,\overrightarrow{g}", size=46, color=BLEU).next_to(g, DOWN, buff=0.5)
        pa = Line(UP * 1.5, UP * 1.5 + RIGHT * 4, color=ROUGE, stroke_width=6).shift(RIGHT * 1.2); pb = pa.copy().shift(DOWN * 2.4).set_color(BLEU)
        E = VGroup(*[Arrow(pa.get_start() + RIGHT * x + DOWN * 0.1, pb.get_start() + RIGHT * x + UP * 0.1, color=JAUNE, buff=0) for x in np.linspace(0.4, 3.6, 5)])
        lE = mt(r"\overrightarrow{F}=q\,\overrightarrow{E}", size=46, color=JAUNE).next_to(pb, DOWN, buff=0.5)
        self.play(LaggedStart(*[GrowArrow(a) for a in g], lag_ratio=0.1), Write(lg))
        self.legende(r"Au voisinage du sol, le champ de pesanteur $\overrightarrow{g}$ est uniforme ($g = 9{,}81\ \mathrm{N\cdot kg^{-1}}$).")
        self.play(Create(pa), Create(pb), LaggedStart(*[GrowArrow(a) for a in E], lag_ratio=0.1), Write(lE))
        self.legende(r"Entre les armatures d'un condensateur plan, le champ électrique $\overrightarrow{E}$ est uniforme.")
        self.efface()
        self.titre_haut("Énergies en mécanique")
        self.colonne([r"E_c=\tfrac12\,m\,v^2", r"E_{pp}=m\,g\,z", r"E_m=E_c+E_{pp}", r"W_{AB}(\overrightarrow{F})=\overrightarrow{F}\cdot\overrightarrow{AB}"], size=46)
        self.legende(r"Le travail d'une force est un produit scalaire ; il s'exprime en joules.")
        self.bilan([r"\overrightarrow{P}=m\overrightarrow{g}\qquad\overrightarrow{F}=q\overrightarrow{E}", r"E_c=\tfrac12 mv^2\qquad E_{pp}=mgz", r"W_{AB}(\overrightarrow{F})=\overrightarrow{F}\cdot\overrightarrow{AB}"])


class C07V3(Lecon):
    CHAP, KICK, TITRE = 7, "Cours", "La deuxième loi de Newton"
    QUESTION = "Que font les forces au mouvement ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Les forces modifient la vitesse")
        bloc = Square(side_length=1, color=BLEU, fill_opacity=0.4).shift(LEFT * 4)
        sol = Line(LEFT * 7, RIGHT * 7, color=GRIS).next_to(bloc, DOWN, buff=0)
        self.play(FadeIn(bloc), Create(sol))
        F = always_redraw(lambda: Arrow(bloc.get_right(), bloc.get_right() + RIGHT * 1.6, buff=0, color=JAUNE, stroke_width=6))
        self.add(F)
        t = ValueTracker(0)
        bloc.add_updater(lambda m: m.move_to([-4 + 0.35 * t.get_value() ** 2, sol.get_y() + 0.5, 0]))
        self.play(t.animate.set_value(3.5), run_time=3, rate_func=linear)
        bloc.clear_updaters()
        self.legende("Une force constante produit une accélération constante, dans sa direction.")
        self.efface()
        self.titre_haut("La deuxième loi de Newton")
        n = mt(r"\sum\overrightarrow{F}_{ext}", "=", "m", r"\,\overrightarrow{a}", size=72).shift(UP * 0.6)
        n[0].set_color(JAUNE); n[3].set_color(ROUGE)
        self.play(Write(n), run_time=2)
        self.boite(n)
        self.legende(r"Dans un \textbf{référentiel galiléen} : la somme des forces est égale à la masse fois l'accélération.")
        self.legende(r"Le référentiel terrestre est considéré galiléen pour des mouvements de courte durée.")
        self.legende(r"Si $\sum \overrightarrow{F} = \overrightarrow{0}$ alors $\overrightarrow{a} = \overrightarrow{0}$ : on retrouve le principe d'inertie.")
        self.efface()
        self.titre_haut("Méthode")
        self.colonne([tx("1. Définir le système et le référentiel (galiléen)."), tx("2. Faire le bilan des forces."),
                      tx(r"3. Appliquer $\sum \overrightarrow{F}_{ext} = m\,\overrightarrow{a}$ et projeter sur les axes."), tx(r"4. Intégrer : $\overrightarrow{a} \to \overrightarrow{v} \to \overrightarrow{OM}$ avec les conditions initiales.")], size=40, buff=0.45)
        self.wait(1.5)
        self.bilan([r"\sum\overrightarrow{F}_{ext}=m\,\overrightarrow{a}", tx("Valable dans un référentiel galiléen")])


class C07V4(Lecon):
    CHAP, KICK, TITRE = 7, "Cours", "Mouvement dans le champ de pesanteur"
    QUESTION = "Pourquoi un ballon lancé décrit-il une parabole ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le tir parabolique")
        ax = Axes(x_range=[0, 22, 5], y_range=[0, 7, 2], x_length=10, y_length=4.4, axis_config={"color": GRIS, "include_ticks": False}).shift(DOWN * 0.3)
        lx = mt("x", size=34).next_to(ax.x_axis, RIGHT); ly = mt("y", size=34).next_to(ax.y_axis, UP)
        self.play(Create(ax), Write(lx), Write(ly))
        v0, al, g = 14.0, np.radians(40), 9.81
        X = lambda t: v0 * np.cos(al) * t; Y = lambda t: -0.5 * g * t ** 2 + v0 * np.sin(al) * t
        T = 2 * v0 * np.sin(al) / g
        t = ValueTracker(0)
        traj = always_redraw(lambda: ax.plot_parametric_curve(lambda s: [X(s), Y(s)], t_range=[0, max(t.get_value(), 1e-3)], color=BLEU, stroke_width=4))
        b = always_redraw(lambda: Dot(ax.c2p(X(t.get_value()), Y(t.get_value())), color=WHITE, radius=0.12))
        sc = 0.13
        vv = always_redraw(lambda: Arrow(ax.c2p(X(t.get_value()), Y(t.get_value())), ax.c2p(X(t.get_value()) + sc * 8 * v0 * np.cos(al) / 8, Y(t.get_value()) + sc * 8 * (v0 * np.sin(al) - g * t.get_value()) / 8), buff=0, color=JAUNE, stroke_width=5))
        vx = always_redraw(lambda: Arrow(ax.c2p(X(t.get_value()), Y(t.get_value())), ax.c2p(X(t.get_value()) + sc * v0 * np.cos(al), Y(t.get_value())), buff=0, color=BLEU, stroke_width=4))
        self.add(traj, b, vv, vx)
        self.legende(r"La composante horizontale de la vitesse (bleu) ne change pas ; la verticale diminue puis s'inverse.", wait=0)
        self.play(t.animate.set_value(T), run_time=5, rate_func=linear)
        self.wait(1)
        self.efface()
        self.titre_haut("Les équations horaires")
        g1 = self.colonne([r"\overrightarrow{a}=\overrightarrow{g}\quad\Rightarrow\quad a_x=0,\ \ a_y=-g", r"v_x=v_0\cos\alpha,\qquad v_y=-g\,t+v_0\sin\alpha",
                           r"x(t)=v_0\cos\alpha\ t,\qquad y(t)=-\tfrac12 g\,t^2+v_0\sin\alpha\ t"], size=42, align=ORIGIN)
        self.legende(r"Système : la balle. Seule force : son poids. Donc $m\,\overrightarrow{a} = m\,\overrightarrow{g}$.")
        self.efface()
        self.titre_haut("L'équation de la trajectoire")
        self.derivation([(r"t=\frac{x}{v_0\cos\alpha}", r"On isole $t$ dans $x(t)$…"),
                         (r"y(x)=-\frac{g}{2\,v_0^2\cos^2\alpha}\,x^2+\tan\alpha\ x", r"…et on remplace dans $y(t)$ : c'est une \textbf{parabole}.")], size=50)
        self.bilan([r"\overrightarrow{a}=\overrightarrow{g}", r"x=v_0\cos\alpha\,t\qquad y=-\tfrac12gt^2+v_0\sin\alpha\,t", r"y(x)=-\frac{g}{2v_0^2\cos^2\alpha}x^2+x\tan\alpha"])


class C07V5(Lecon):
    CHAP, KICK, TITRE = 7, "Cours", "Particule chargée dans un champ électrique"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le condensateur plan")
        pa = Line(LEFT * 3.5, RIGHT * 3.5, color=ROUGE, stroke_width=8).shift(UP * 1.4)
        pb = Line(LEFT * 3.5, RIGHT * 3.5, color=BLEU, stroke_width=8).shift(DOWN * 1.4)
        E = VGroup(*[Arrow(UP * 1.3 + RIGHT * x, DOWN * 1.3 + RIGHT * x, buff=0, color=GRIS, stroke_width=3) for x in np.linspace(-3, 3, 7)])
        self.play(Create(pa), Create(pb), FadeIn(E))
        lE = mt(r"E=\frac{U}{d}", size=50, color=JAUNE).shift(RIGHT * 5)
        br = Brace(VGroup(pa, pb), LEFT); ld = mt("d", size=40).next_to(br, LEFT)
        self.play(Write(lE), GrowFromCenter(br), Write(ld))
        self.legende(r"Le champ est dirigé de l'armature $+$ vers l'armature $-$ ; $E$ en $\mathrm{V\cdot m^{-1}}$.")
        t = ValueTracker(0)
        pos = lambda: np.array([-3.5 + 1.6 * t.get_value(), 0.0 + 0.28 * t.get_value() ** 2, 0])
        el = always_redraw(lambda: Dot(pos(), color=JAUNE, radius=0.11))
        tr = always_redraw(lambda: ParametricFunction(lambda s: np.array([-3.5 + 1.6 * s, 0.28 * s * s, 0]), t_range=[0, max(t.get_value(), 0.01)], color=JAUNE))
        self.add(tr, el)
        self.play(t.animate.set_value(2.15), run_time=3, rate_func=linear)
        self.legende(r"Un électron ($q = -e$) entre horizontalement : la force $\overrightarrow{F} = q\overrightarrow{E}$ le dévie vers l'armature $+$.")
        self.efface()
        self.titre_haut("Comme un tir parabolique")
        self.colonne([r"m\,\overrightarrow{a}=q\,\overrightarrow{E}\quad\Rightarrow\quad\overrightarrow{a}=\frac{q\,\overrightarrow{E}}{m}", r"x(t)=v_0\,t,\qquad y(t)=\frac{e\,E}{2\,m}\,t^2"], size=46, align=ORIGIN)
        self.legende(r"Le poids est négligeable devant la force électrique : la trajectoire est une parabole.")
        self.bilan([r"\overrightarrow{F}=q\,\overrightarrow{E}\qquad E=\frac{U}{d}", r"\overrightarrow{a}=\frac{q\overrightarrow{E}}{m}", tx("Applications : accélérateur de particules, déviation d'un faisceau")])


class C07V6(Lecon):
    CHAP, KICK, TITRE = 7, "Cours", "L'approche énergétique"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le théorème de l'énergie cinétique")
        t = mt(r"\Delta E_c=E_c(B)-E_c(A)=\sum W_{AB}(\overrightarrow{F}_{ext})", size=52).shift(UP * 0.6)
        self.play(Write(t), run_time=2); self.boite(t)
        self.legende("La variation d'énergie cinétique est égale à la somme des travaux des forces.")
        self.efface()
        self.titre_haut("Conservation de l'énergie mécanique")
        ax, lx, ly = self.axes([0, 4, 1], [0, 10, 2], xl=7, yl=4, xlab="t", ylab="E", pos=LEFT * 1.8 + UP * 0.1)
        self.play(Create(ax), Write(lx), Write(ly))
        Ep = lambda s: 9 * (1 - (s / 3) ** 2) if s <= 3 else 0
        a = ax.plot(Ep, x_range=[0, 3], color=BLEU, stroke_width=5); b = ax.plot(lambda s: 9 - Ep(s), x_range=[0, 3], color=ROUGE, stroke_width=5)
        c = ax.plot(lambda s: 9, x_range=[0, 3], color=JAUNE, stroke_width=5)
        lab = VGroup(mt("E_{pp}", size=36, color=BLEU), mt("E_c", size=36, color=ROUGE), mt("E_m", size=36, color=JAUNE)).arrange(DOWN, buff=0.4).shift(RIGHT * 4.5)
        self.play(Create(a), Create(b), Write(lab[0]), Write(lab[1]), run_time=2)
        self.play(Create(c), Write(lab[2]))
        self.legende(r"Chute libre sans frottement : l'énergie potentielle se convertit en énergie cinétique, $E_m$ reste constante.")
        self.efface()
        self.titre_haut("Application : vitesse après une chute")
        self.derivation([(r"m\,g\,h=\tfrac12\,m\,v^2", r"Lâché sans vitesse d'une hauteur $h$, sans frottement."),
                         (r"v=\sqrt{2\,g\,h}", r"La masse se simplifie."),
                         (r"h=5{,}0\ \mathrm{m}\ \Rightarrow\ v\approx 9{,}9\ \mathrm{m\cdot s^{-1}}", "Application numérique.")])
        self.bilan([r"\Delta E_c=\sum W(\overrightarrow{F}_{ext})", tx(r"Sans frottement : $E_m$ se conserve"), tx(r"Avec frottements : $\Delta E_m = W(\overrightarrow{f}) < 0$")])
