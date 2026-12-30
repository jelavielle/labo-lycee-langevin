from tb import *

VIDEOS = [("C08V1", "Rappels de maths : l’ellipse"),
          ("C08V2", "Rappels de 1re : l’interaction gravitationnelle"),
          ("C08V3", "Les trois lois de Kepler"),
          ("C08V4", "Satellite en orbite circulaire : vitesse et période"),
          ("C08V5", "Troisième loi de Kepler et satellite géostationnaire")]


def ellipse_pt(a, b, th, c=ORIGIN):
    return c + np.array([a * np.cos(th), b * np.sin(th), 0])


class C08V1(Lecon):
    CHAP, KICK, TITRE = 8, "Rappels de maths", "L'ellipse"

    def construct(self):
        self.ouverture()
        self.titre_haut("Une ellipse et ses deux foyers")
        a, b = 4.0, 2.6
        c = np.sqrt(a * a - b * b)
        F1, F2 = LEFT * c + DOWN * 0.3, RIGHT * c + DOWN * 0.3
        el = Ellipse(width=2 * a, height=2 * b, color=BLEU).shift(DOWN * 0.3)
        self.play(Create(el))
        d1, d2 = Dot(F1, color=JAUNE), Dot(F2, color=JAUNE)
        self.play(FadeIn(d1), FadeIn(d2), Write(mt("F_1", size=34, color=JAUNE).next_to(F1, DOWN)), Write(mt("F_2", size=34, color=JAUNE).next_to(F2, DOWN)))
        th = ValueTracker(0.6)
        M = lambda: ellipse_pt(a, b, th.get_value(), DOWN * 0.3)
        l1 = always_redraw(lambda: Line(F1, M(), color=ROUGE)); l2 = always_redraw(lambda: Line(F2, M(), color=ROUGE))
        m = always_redraw(lambda: Dot(M(), color=WHITE))
        # barre de longueur fixe 2a partagée en MF1 (rouge) et MF2 (orange) : la somme reste constante
        L0, X0 = 2.7, np.array([3.8, 2.2, 0])
        d1 = lambda: np.linalg.norm(M() - F1) / (2 * a) * L0
        b1 = always_redraw(lambda: Rectangle(width=max(d1(), 0.01), height=0.28, stroke_width=0, fill_color=ROUGE, fill_opacity=0.9).move_to(X0 + RIGHT * d1() / 2))
        b2 = always_redraw(lambda: Rectangle(width=max(L0 - d1(), 0.01), height=0.28, stroke_width=0, fill_color=ORANGE, fill_opacity=0.9).move_to(X0 + RIGHT * (d1() + L0) / 2))
        e1 = always_redraw(lambda: mt("MF_1", size=32, color=ROUGE).next_to(X0 + RIGHT * d1() / 2, UP, buff=0.22))
        e2 = always_redraw(lambda: mt("MF_2", size=32, color=ORANGE).next_to(X0 + RIGHT * (d1() + L0) / 2, UP, buff=0.22))
        s = mt(r"MF_1+MF_2=2a", size=36, color=ROUGE).next_to(X0 + RIGHT * L0 / 2, DOWN, buff=0.3)
        self.add(l1, l2, m, b1, b2, e1, e2, s)
        self.play(th.animate.set_value(0.6 + TAU), run_time=5, rate_func=linear)
        self.legende(r"Pour tout point $M$ de l'ellipse, $MF_1 + MF_2$ est constante, égale à $2a$.")
        self.play(*[FadeOut(x) for x in (l1, l2, m, b1, b2, e1, e2, s)])
        ga = Line(ellipse_pt(a, b, PI, DOWN * 0.3), ellipse_pt(a, b, 0, DOWN * 0.3), color=VERT)
        la = mt("2a", size=40, color=VERT).next_to(ga, UP, buff=0.1).shift(RIGHT * 2)
        self.play(Create(ga), Write(la))
        self.legende(r"$a$ est le \textbf{demi-grand axe}. Un cercle est une ellipse dont les deux foyers sont confondus.")
        self.bilan([r"MF_1+MF_2=2a", tx(r"$a$ : demi-grand axe"), tx("Cercle : foyers confondus, $a = R$")])


class C08V2(Lecon):
    CHAP, KICK, TITRE = 8, "Rappels de 1re", "L'interaction gravitationnelle"

    def construct(self):
        self.ouverture()
        self.titre_haut("La loi de la gravitation universelle")
        A = Circle(radius=0.9, color=BLEU, fill_opacity=0.5).shift(LEFT * 3.5 + DOWN * 0.3)
        B = Circle(radius=0.4, color=GRIS, fill_opacity=0.6).shift(RIGHT * 3.5 + DOWN * 0.3)
        self.play(FadeIn(A), FadeIn(B), Write(mt("M", size=40).move_to(A)), Write(mt("m", size=36).move_to(B)))
        f1 = Arrow(B.get_left(), B.get_left() + LEFT * 1.6, buff=0, color=JAUNE, stroke_width=6)
        f2 = Arrow(A.get_right(), A.get_right() + RIGHT * 1.6, buff=0, color=JAUNE, stroke_width=6)
        self.play(GrowArrow(f1), GrowArrow(f2))
        br = BraceBetweenPoints(A.get_center(), B.get_center(), DOWN).shift(DOWN * 0.7); ld = mt("d", size=40).next_to(br, DOWN)
        self.play(GrowFromCenter(br), Write(ld))
        F = mt(r"F=G\,\frac{m\,M}{d^{2}}", size=60).to_edge(UP, buff=1.2)
        self.play(Write(F))
        self.legende(r"Attractive, portée par la droite qui joint les centres. $G = 6{,}67\times10^{-11}\ \mathrm{N\cdot m^2\cdot kg^{-2}}$.")
        self.legende("Les deux forces sont opposées : même valeur, sens contraires.")
        self.efface()
        self.titre_haut("Le champ de gravitation")
        T = Circle(radius=1.0, color=BLEU, fill_opacity=0.5)
        ar = VGroup(*[Arrow(2.8 * np.array([np.cos(k * PI / 6), np.sin(k * PI / 6), 0]), 1.3 * np.array([np.cos(k * PI / 6), np.sin(k * PI / 6), 0]), buff=0, color=JAUNE) for k in range(12)])
        self.play(FadeIn(T), LaggedStart(*[GrowArrow(x) for x in ar], lag_ratio=0.05))
        g = mt(r"\mathcal{G}=G\,\frac{M}{d^{2}}", size=52).shift(RIGHT * 4.5)
        self.play(Write(g))
        self.legende("Le champ est dirigé vers le centre de l'astre et diminue avec la distance.")
        self.bilan([r"F=G\frac{mM}{d^2}", tx(r"Vecteur : $\overrightarrow{F} = -G\dfrac{mM}{d^2}\,\overrightarrow{u}$ (attractive)")])


class C08V3(Lecon):
    CHAP, KICK, TITRE = 8, "Cours", "Les trois lois de Kepler"
    QUESTION = "Comment tournent les planètes ?"

    def construct(self):
        self.ouverture()
        a, b = 4.2, 2.6
        c = np.sqrt(a * a - b * b)
        C0 = DOWN * 0.3
        S = C0 + RIGHT * c
        self.titre_haut("1re loi : des orbites elliptiques")
        el = Ellipse(width=2 * a, height=2 * b, color=GRIS).move_to(C0)
        sol = Dot(S, color=JAUNE, radius=0.22)
        self.play(Create(el), FadeIn(sol))
        # mouvement képlérien : on résout l'équation de Kepler
        e = c / a
        def pos(M):
            E = M
            for _ in range(12):
                E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
            return C0 + np.array([a * np.cos(E), b * np.sin(E), 0])
        Mt = ValueTracker(0)
        p = always_redraw(lambda: Dot(pos(Mt.get_value()), color=BLEU, radius=0.14))
        self.add(p)
        self.legende("Chaque planète décrit une ellipse dont le Soleil occupe un des foyers.", wait=0)
        self.play(Mt.animate.set_value(TAU), run_time=4, rate_func=linear)
        # éléments de l'ellipse : grand axe, petit axe, foyers
        ga = Line(C0 + LEFT * a, C0 + RIGHT * a, color=BLEU, stroke_width=3)
        pa = Line(C0 + DOWN * b, C0 + UP * b, color=VERT, stroke_width=4)
        l2b = mt("2b", size=36, color=VERT).next_to(C0 + UP * b * 0.55, RIGHT, buff=0.15)
        F2 = Dot(C0 + LEFT * c, color=WHITE, radius=0.09)
        lF = mt("F", size=36).next_to(S, UP, buff=0.28)
        lF2 = mt("F'", size=36).next_to(F2, UP, buff=0.2)
        ba = BraceBetweenPoints(C0 + LEFT * a, C0 + RIGHT * a, DOWN, buff=0.35, color=BLEU)
        l2a = mt("2a", size=36, color=BLEU).next_to(ba, DOWN, buff=0.1)
        self.play(Create(ga), run_time=1.0)
        self.legende("Le grand axe, de longueur $2a$ : $a$ est le demi-grand axe.", wait=0)
        self.play(GrowFromCenter(ba), Write(l2a))
        self.wait(1.2)
        self.play(Create(pa), Write(l2b), run_time=1.0)
        self.legende("Le petit axe, de longueur $2b$, perpendiculaire au grand axe.", wait=1.2)
        self.play(FadeIn(F2, scale=0.5), Write(lF), Write(lF2))
        self.legende("Les deux foyers $F$ et $F'$ sont sur le grand axe. Le Soleil occupe le foyer $F$.", wait=2.0)
        self.play(FadeOut(VGroup(ga, pa, l2b, F2, lF, lF2, ba, l2a)), FadeOut(self._leg), run_time=0.8)
        self._leg = None
        self.wait(0.4)
        self.titre_haut("2e loi : la loi des aires", JAUNE)
        self.wait(0.4)
        def aire(m0, m1, col):
            pts = [S] + [pos(m) for m in np.linspace(m0, m1, 30)]
            return Polygon(*pts, stroke_width=0, fill_color=col, fill_opacity=0.5)
        A1 = aire(-0.35, 0.35, ROUGE); A2 = aire(PI - 0.35, PI + 0.35, VERT)
        self.play(Mt.animate.set_value(TAU - 0.35), run_time=0.3)
        self.play(Mt.animate.set_value(TAU + 0.35), FadeIn(A1), run_time=2, rate_func=linear)
        self.play(Mt.animate.set_value(TAU + PI - 0.35), run_time=1.5, rate_func=linear)
        self.play(Mt.animate.set_value(TAU + PI + 0.35), FadeIn(A2), run_time=2, rate_func=linear)
        self.legende("Pendant des durées égales, le segment Soleil-planète balaie des aires égales.")
        self.legende("La planète va donc plus vite quand elle est proche du Soleil.")
        self.efface()
        self.titre_haut("3e loi : la loi des périodes")
        k = mt(r"\frac{T^{2}}{a^{3}}=k", size=72).shift(UP * 0.5)
        self.play(Write(k)); self.boite(k)
        self.legende(r"$T$ : période de révolution ; $a$ : demi-grand axe. Le rapport est le même pour toutes les planètes du Soleil.")
        self.bilan([tx("1. Orbite elliptique, Soleil à un foyer"), tx("2. Aires égales balayées en des durées égales"), r"3.\ \frac{T^2}{a^3}=\text{constante}"])


class C08V4(Lecon):
    CHAP, KICK, TITRE = 8, "Cours", "Satellite en orbite circulaire"

    def construct(self):
        self.ouverture()
        self.titre_haut("Dans le repère de Frenet")
        T = Circle(radius=0.9, color=BLEU, fill_opacity=0.5).shift(LEFT * 3)
        orb = Circle(radius=2.6, color=GRIS).move_to(T)
        self.play(FadeIn(T), Create(orb))
        th = ValueTracker(0.5)
        P = lambda: T.get_center() + 2.6 * np.array([np.cos(th.get_value()), np.sin(th.get_value()), 0])
        s = always_redraw(lambda: Dot(P(), color=WHITE, radius=0.12))
        un = always_redraw(lambda: Arrow(P(), P() + 1.0 * normalize(T.get_center() - P()), buff=0, color=ROUGE, stroke_width=5))
        ut = always_redraw(lambda: Arrow(P(), P() + 1.0 * np.array([-np.sin(th.get_value()), np.cos(th.get_value()), 0]), buff=0, color=JAUNE, stroke_width=5))
        self.add(s, un, ut)
        lg = VGroup(tx(r"$\overrightarrow{u_n}$ : vers le centre", 30, ROUGE), tx(r"$\overrightarrow{u_t}$ : sens du mouvement", 30, JAUNE)).arrange(DOWN, aligned_edge=LEFT).shift(RIGHT * 3.6 + UP * 1.5)
        self.play(FadeIn(lg), th.animate.set_value(2.5), run_time=3)
        self.legende(r"La seule force, l'attraction de la Terre, est dirigée selon $\overrightarrow{u_n}$.")
        self.efface()
        self.titre_haut("Appliquer la deuxième loi de Newton")
        self.derivation([(r"G\frac{m\,M_T}{R^{2}}\,\overrightarrow{u_n}=m\,\overrightarrow{a}", r"Système : le satellite ; référentiel géocentrique, supposé galiléen."),
                         (r"\overrightarrow{a}=G\frac{M_T}{R^{2}}\,\overrightarrow{u_n}", r"L'accélération est radiale : $\dfrac{\mathrm{d}v}{\mathrm{d}t} = 0$, le mouvement est \textbf{uniforme}."),
                         (r"\frac{v^{2}}{R}=G\frac{M_T}{R^{2}}", r"Selon $\overrightarrow{u_n}$ : $a_n = \dfrac{v^2}{R}$."),
                         (r"v=\sqrt{\frac{G\,M_T}{R}}", r"$R = R_T + h$ : la vitesse ne dépend pas de la masse du satellite.")], size=52)
        self.efface()
        self.titre_haut("La période de révolution")
        self.derivation([(r"T=\frac{2\pi R}{v}", "Un tour : la circonférence parcourue à vitesse constante."),
                         (r"T=2\pi\sqrt{\frac{R^{3}}{G\,M_T}}", r"On remplace $v$.")])
        self.bilan([tx("Orbite circulaire : mouvement uniforme"), r"v=\sqrt{\frac{GM}{R}}", r"T=2\pi\sqrt{\frac{R^3}{GM}}"])


class C08V5(Lecon):
    CHAP, KICK, TITRE = 8, "Cours", "Troisième loi et satellite géostationnaire"

    def construct(self):
        self.ouverture()
        self.titre_haut("Démontrer la troisième loi")
        self.derivation([(r"T=2\pi\sqrt{\frac{R^{3}}{G\,M}}", "Résultat de l'orbite circulaire."),
                         (r"T^{2}=\frac{4\pi^{2}\,R^{3}}{G\,M}", "On élève au carré."),
                         (r"\frac{T^{2}}{R^{3}}=\frac{4\pi^{2}}{G\,M}", r"Le rapport ne dépend que de la masse de l'astre attracteur.")])
        self.efface()
        self.titre_haut("Le satellite géostationnaire")
        T = Circle(radius=1.0, color=BLEU, fill_opacity=0.5)
        pt = Dot(T.get_center() + UP * 1.0, color=ROUGE)
        orb = Circle(radius=2.8, color=GRIS)
        sat = Dot(UP * 2.8, color=WHITE, radius=0.12)
        g = VGroup(T, pt)
        self.play(FadeIn(T), FadeIn(pt), Create(orb), FadeIn(sat))
        ln = always_redraw(lambda: DashedLine(pt.get_center(), sat.get_center(), color=JAUNE))
        self.add(ln)
        self.play(Rotate(g, TAU, about_point=ORIGIN), Rotate(sat, TAU, about_point=ORIGIN), run_time=5, rate_func=linear)
        self.legende("Il tourne dans le plan de l'équateur, dans le même sens que la Terre, avec la même période.")
        self.efface()
        self.titre_haut("Son altitude")
        self.derivation([(r"R=\left(\frac{G\,M_T\,T^{2}}{4\pi^{2}}\right)^{1/3}", r"On isole $R$, avec $T = 86\,164$ s (un jour sidéral)."),
                         (r"R\approx 4{,}22\times10^{7}\ \mathrm{m}", "Application numérique."),
                         (r"h=R-R_T\approx 36\,000\ \mathrm{km}", "Il paraît immobile au-dessus d'un point de l'équateur.")])
        self.bilan([r"\frac{T^2}{R^3}=\frac{4\pi^2}{GM}", tx("Géostationnaire : plan équatorial, période d'un jour sidéral"), tx(r"Altitude $\approx 36\,000$ km")])
