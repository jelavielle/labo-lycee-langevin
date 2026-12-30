from tb import *

VIDEOS = [("C05V1", "Rappels de maths : dérivée, vitesse de variation et équation y′ = −k y"),
          ("C05V2", "Rappels de 1re : avancement et concentrations"),
          ("C05V3", "Vitesse volumique et temps de demi-réaction"),
          ("C05V4", "Facteurs cinétiques et catalyse"),
          ("C05V5", "Loi de vitesse d’ordre 1"),
          ("C05V6", "Le mécanisme réactionnel")]

K = 0.35
cA = lambda t: np.exp(-K * t)


class C05V1(Lecon):
    CHAP, KICK, TITRE = 5, "Rappels de maths", "Dérivée et équation y′ = −k y"

    def construct(self):
        self.ouverture()
        self.titre_haut("La dérivée mesure une vitesse de variation")
        self.derivation([(r"\frac{\Delta y}{\Delta t}", r"Taux de variation moyen entre deux instants."),
                         (r"\frac{\mathrm{d}y}{\mathrm{d}t}=\lim_{\Delta t\to 0}\frac{\Delta y}{\Delta t}", "Quand l'intervalle devient très petit : la dérivée, vitesse instantanée.")])
        self.efface()
        self.titre_haut("L'équation y′ = −k y")
        ax, lx, ly = self.axes([0, 8, 1], [0, 1.1, 0.5], xl=8, yl=4, xlab="t", ylab="y")
        c = ax.plot(cA, x_range=[0, 8], color=BLEU, stroke_width=5)
        self.play(Create(ax), Write(lx), Write(ly), Create(c))
        a = ValueTracker(0.5)
        tg = always_redraw(lambda: ax.plot(lambda t: cA(a.get_value()) - K * cA(a.get_value()) * (t - a.get_value()), x_range=[max(0, a.get_value() - 1.3), min(8, a.get_value() + 1.3)], color=JAUNE, stroke_width=4))
        self.add(tg)
        self.legende(r"La pente est proportionnelle à la valeur de $y$ : grande au début, puis de plus en plus faible.", wait=0)
        self.play(a.animate.set_value(6.5), run_time=4)
        self.efface()
        self.titre_haut("Sa solution")
        g = self.colonne([r"y'=-k\,y", r"y(t)=y_0\,e^{-k t}"], size=60, align=ORIGIN)
        self.boite(g[1])
        self.legende(r"Vérification : $(y_0 e^{-kt})' = -k\,y_0 e^{-kt} = -k\,y$.")
        self.bilan([r"\frac{\mathrm{d}y}{\mathrm{d}t}\ :\ \text{vitesse de variation}", r"y'=-k\,y\iff y=y_0\,e^{-kt}"])


class C05V2(Lecon):
    CHAP, KICK, TITRE = 5, "Rappels de 1re", "Avancement et concentrations"

    def construct(self):
        self.ouverture()
        self.titre_haut("Un réactif disparaît, un produit apparaît")
        eq = ce(r"A -> B", 56).shift(UP * 1.8)
        self.play(Write(eq))
        ax, lx, ly = self.axes([0, 10, 2], [0, 1.1, 0.5], xl=8, yl=3.8, xlab="t", ylab="c", pos=DOWN * 0.5)
        self.play(Create(ax), Write(lx), Write(ly))
        a = ax.plot(cA, x_range=[0, 10], color=ROUGE, stroke_width=5)
        b = ax.plot(lambda t: 1 - cA(t), x_range=[0, 10], color=BLEU, stroke_width=5)
        la = mt(r"[\mathrm{A}]", size=36, color=ROUGE).next_to(ax.c2p(10, cA(10)), RIGHT)
        lb = mt(r"[\mathrm{B}]", size=36, color=BLEU).next_to(ax.c2p(10, 1 - cA(10)), RIGHT)
        self.play(Create(a), Create(b), Write(la), Write(lb), run_time=2.5)
        self.legende(r"$[\mathrm{A}] = \dfrac{n_0 - x}{V}$ et $[\mathrm{B}] = \dfrac{x}{V}$ : l'avancement $x$ augmente avec le temps.")
        self.legende(r"Transformation totale : elle s'arrête quand le réactif limitant est épuisé ($x = x_{max}$).")
        self.bilan([r"[\mathrm{A}](t)=\frac{n_0-x(t)}{V}", r"[\mathrm{B}](t)=\frac{x(t)}{V}"])


class C05V3(Lecon):
    CHAP, KICK, TITRE = 5, "Cours", "Vitesse volumique et temps de demi-réaction"
    QUESTION = "Comment mesurer la rapidité d'une transformation ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Vitesse volumique de disparition")
        d = mt(r"v_{d}(t)=-\frac{\mathrm{d}[\mathrm{A}]}{\mathrm{d}t}", size=56).shift(UP * 1.9)
        self.play(Write(d))
        ax, lx, ly = self.axes([0, 10, 2], [0, 1.1, 0.5], xl=8, yl=3.6, xlab="t", ylab=r"[\mathrm{A}]", pos=DOWN * 0.7)
        c = ax.plot(cA, x_range=[0, 10], color=ROUGE, stroke_width=5)
        self.play(Create(ax), Write(lx), Write(ly), Create(c))
        a = ValueTracker(0.3)
        tg = always_redraw(lambda: ax.plot(lambda t: cA(a.get_value()) - K * cA(a.get_value()) * (t - a.get_value()), x_range=[max(0, a.get_value() - 1.5), min(10, a.get_value() + 1.5)], color=JAUNE, stroke_width=4))
        self.add(tg)
        self.legende(r"$v_d$ est l'opposé du coefficient directeur de la tangente ($\mathrm{mol\cdot L^{-1}\cdot s^{-1}}$).", wait=0)
        self.play(a.animate.set_value(8), run_time=4)
        self.legende("La vitesse diminue au cours du temps : les réactifs se raréfient.")
        self.play(FadeOut(tg))
        t12 = np.log(2) / K
        h = DashedLine(ax.c2p(0, 0.5), ax.c2p(t12, 0.5), color=TURQ); v = DashedLine(ax.c2p(t12, 0.5), ax.c2p(t12, 0), color=TURQ)
        l1 = mt(r"\frac{[\mathrm{A}]_0}{2}", size=32, color=TURQ).next_to(ax.c2p(0, 0.5), LEFT)
        l2 = mt(r"t_{1/2}", size=36, color=TURQ).next_to(ax.c2p(t12, 0), DOWN)
        self.play(Create(h), Write(l1)); self.play(Create(v), Write(l2))
        self.legende(r"Temps de demi-réaction $t_{1/2}$ : durée pour que l'avancement atteigne la moitié de sa valeur finale.")
        self.bilan([r"v_d=-\frac{\mathrm{d}[\mathrm{A}]}{\mathrm{d}t}\qquad v_a=\frac{\mathrm{d}[\mathrm{B}]}{\mathrm{d}t}", tx(r"$t_{1/2}$ : $x(t_{1/2}) = \dfrac{x_f}{2}$")])


class C05V4(Lecon):
    CHAP, KICK, TITRE = 5, "Cours", "Facteurs cinétiques et catalyse"
    QUESTION = "Pourquoi conserve-t-on les aliments au réfrigérateur ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Des chocs efficaces")
        boite = Rectangle(width=6, height=3.6, color=GRIS).shift(DOWN * 0.2)
        self.play(Create(boite))
        rng = np.random.default_rng(2)
        P = [Dot(radius=0.11, color=ROUGE if i % 2 else BLEU).move_to(boite.get_center() + [rng.uniform(-2.7, 2.7), rng.uniform(-1.5, 1.5), 0]) for i in range(24)]
        V = [rng.normal(size=2) for _ in P]
        T = ValueTracker(1.0)
        for p, v in zip(P, V):
            def upd(m, dt, v=v):
                m.shift(np.array([v[0], v[1], 0]) * dt * 1.2 * T.get_value())
                c = m.get_center() - boite.get_center()
                if c[0] > 2.8: v[0] = -abs(v[0])
                if c[0] < -2.8: v[0] = abs(v[0])
                if c[1] > 1.6: v[1] = -abs(v[1])
                if c[1] < -1.6: v[1] = abs(v[1])
            p.add_updater(upd)
        self.add(*P)
        self.legende("Les réactifs réagissent quand ils se rencontrent avec assez d'énergie.", wait=3)
        th = always_redraw(lambda: tx(r"agitation des particules $\times\,%s$" % nf(T.get_value(), 1), 32, ORANGE).next_to(boite, UP))
        self.add(th)
        self.play(T.animate.set_value(3.0), run_time=2)
        self.legende(r"Plus la \textbf{température} est élevée, plus les chocs sont fréquents et efficaces.", wait=3)
        self.play(T.animate.set_value(1.0), run_time=1)
        self.legende(r"Plus la \textbf{concentration} des réactifs est grande, plus les rencontres sont fréquentes.", wait=2.5)
        for p in P: p.clear_updaters()
        self.efface()
        self.titre_haut("Le catalyseur")
        ax, lx, ly = self.axes([0, 10, 2], [0, 1.1, 0.5], xl=8, yl=4, xlab="t", ylab=r"[\mathrm{B}]")
        self.play(Create(ax), Write(lx), Write(ly))
        s = ax.plot(lambda t: 1 - np.exp(-0.25 * t), x_range=[0, 10], color=BLEU, stroke_width=5)
        c = ax.plot(lambda t: 1 - np.exp(-1.0 * t), x_range=[0, 10], color=JAUNE, stroke_width=5)
        ls = tx("sans catalyseur", 30, BLEU).next_to(ax.c2p(7, 0.8), DOWN)
        lc = tx("avec catalyseur", 30, JAUNE).next_to(ax.c2p(2.2, 0.95), UP)
        self.play(Create(s), FadeIn(ls)); self.play(Create(c), FadeIn(lc))
        self.legende(r"Un catalyseur \textbf{accélère} la réaction sans modifier l'état final ; il est régénéré.")
        self.legende("Catalyse homogène (même phase), hétérogène (solide), enzymatique (enzyme).")
        self.bilan([tx("Facteurs cinétiques : température, concentration des réactifs"), tx("Catalyseur : accélère, ne change pas l'état final, est régénéré")])


class C05V5(Lecon):
    CHAP, KICK, TITRE = 5, "Cours", "Loi de vitesse d'ordre 1"

    def construct(self):
        self.ouverture()
        self.titre_haut("La loi de vitesse d'ordre 1")
        self.derivation([(r"v_d=k\,[\mathrm{A}]", r"La vitesse est proportionnelle à la concentration du réactif ($k$ en $\mathrm{s^{-1}}$)."),
                         (r"-\frac{\mathrm{d}[\mathrm{A}]}{\mathrm{d}t}=k\,[\mathrm{A}]", r"On remplace $v_d$ par sa définition."),
                         (r"[\mathrm{A}](t)=[\mathrm{A}]_0\,e^{-k t}", "Solution : la même forme que la décroissance radioactive.")])
        self.efface()
        self.titre_haut("Comment vérifier l'ordre 1 ?")
        ax, lx, ly = self.axes([0, 10, 2], [-3.5, 0.3, 1], xl=8, yl=4, xlab="t", ylab=r"\ln[\mathrm{A}]")
        self.play(Create(ax), Write(lx), Write(ly))
        pts = VGroup(*[Dot(ax.c2p(t, -K * t + d), color=JAUNE) for t, d in zip(range(0, 10), [0, .05, -.04, .03, -.05, .02, .04, -.03, .02, 0])])
        self.play(LaggedStart(*[FadeIn(p) for p in pts], lag_ratio=0.2))
        self.play(Create(ax.plot(lambda t: -K * t, x_range=[0, 9.5], color=BLEU, stroke_width=4)))
        self.legende(r"$\ln[\mathrm{A}] = \ln[\mathrm{A}]_0 - k\,t$ : on obtient une \textbf{droite} de coefficient directeur $-k$.")
        self.efface()
        self.titre_haut("Temps de demi-réaction")
        self.derivation([(r"[\mathrm{A}]_0\,e^{-k t_{1/2}}=\frac{[\mathrm{A}]_0}{2}", "Pour une réaction d'ordre 1…"),
                         (r"t_{1/2}=\frac{\ln 2}{k}", r"…$t_{1/2}$ ne dépend pas de la concentration initiale.")])
        self.bilan([r"v_d=k\,[\mathrm{A}]", r"[\mathrm{A}](t)=[\mathrm{A}]_0\,e^{-kt}", r"t_{1/2}=\frac{\ln 2}{k}"])


class C05V6(Lecon):
    CHAP, KICK, TITRE = 5, "Cours", "Le mécanisme réactionnel"

    def construct(self):
        self.ouverture()
        self.titre_haut("Des actes élémentaires")
        g = self.colonne([ce(r"A + B -> I", 46), ce(r"I + C -> D", 46), ce(r"A + B + C -> D", 46, JAUNE)], align=ORIGIN)
        self.legende(r"Une réaction se fait souvent en plusieurs \textbf{actes élémentaires}.")
        self.legende(r"$\mathrm{I}$ est un \textbf{intermédiaire réactionnel} : formé puis consommé, il n'apparaît pas dans le bilan.")
        self.efface()
        self.titre_haut("Les flèches courbes")
        nu = mt(r"\mathrm{HO^-}", size=60).shift(LEFT * 3)
        el = mt(r"\mathrm{C}^{\delta+}", size=60).shift(RIGHT * 1.5)
        self.play(Write(nu), Write(el))
        ar = CurvedArrow(nu.get_right() + UP * 0.3, el.get_left() + UP * 0.3, angle=-PI / 3, color=JAUNE)
        self.play(Create(ar))
        self.legende(r"Une flèche courbe part d'un \textbf{site donneur} de doublet (riche en électrons)…")
        self.legende(r"…et pointe vers un \textbf{site accepteur} (pauvre en électrons, $\delta+$).")
        self.bilan([tx("Mécanisme : suite d'actes élémentaires"), tx("Intermédiaire : formé puis consommé"),
                    tx("Catalyseur : consommé puis régénéré"), tx("Flèche courbe : du site donneur vers le site accepteur")])
