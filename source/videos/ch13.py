from tb import *

VIDEOS = [("C13V1", "Rappels de maths : l’équation différentielle y′ = a y + b"),
          ("C13V2", "Rappels de 2de-1re : pression, température et loi de Mariotte"),
          ("C13V3", "Le modèle du gaz parfait"),
          ("C13V4", "Énergie interne et premier principe"),
          ("C13V5", "Transferts thermiques et résistance thermique"),
          ("C13V6", "La loi de refroidissement de Newton")]


class C13V1(Lecon):
    CHAP, KICK, TITRE = 13, "Rappels de maths", "L'équation y′ = a y + b"

    def construct(self):
        self.ouverture()
        self.titre_haut("Résoudre y′ = a y + b")
        self.derivation([(r"y'=a\,y+b", r"$a$ et $b$ sont des constantes ($a \neq 0$)."),
                         (r"y_p=-\frac{b}{a}", r"Une solution constante : $y' = 0$ donne $a\,y + b = 0$."),
                         (r"y(t)=C\,e^{a t}-\frac{b}{a}", r"Solution générale : on ajoute $C\,e^{at}$."),
                         (r"C=y(0)+\frac{b}{a}", r"La constante est fixée par la condition initiale.")])
        self.efface()
        self.titre_haut("Allure quand a < 0")
        ax, lx, ly = self.axes([0, 8, 1], [0, 1.2, 0.5], xl=8, yl=4, xlab="t", ylab="y")
        self.play(Create(ax), Write(lx), Write(ly))
        lim = DashedLine(ax.c2p(0, 0.3), ax.c2p(8, 0.3), color=JAUNE)
        self.play(Create(lim), Write(mt(r"-\frac{b}{a}", size=36, color=JAUNE).next_to(ax.c2p(8, 0.3), RIGHT)))
        for y0, col in [(1.1, BLEU), (0.05, ROUGE)]:
            self.play(Create(ax.plot(lambda t: (y0 - 0.3) * np.exp(-0.6 * t) + 0.3, x_range=[0, 8], color=col, stroke_width=5)))
        self.legende(r"Si $a < 0$, la solution tend vers $-b/a$ quel que soit le point de départ.")
        self.bilan([r"y'=ay+b\ \Rightarrow\ y=C\,e^{at}-\frac{b}{a}", tx(r"$a < 0$ : $y \to -b/a$")])


class C13V2(Lecon):
    CHAP, KICK, TITRE = 13, "Rappels de 2de et 1re", "Pression, température et loi de Mariotte"

    def construct(self):
        self.ouverture()
        self.titre_haut("La pression")
        self.colonne([r"P=\frac{F}{S}\qquad(\mathrm{Pa}=\mathrm{N\cdot m^{-2}})", r"1\ \mathrm{bar}=10^{5}\ \mathrm{Pa}", r"T(\mathrm{K})=\theta(^\circ\mathrm{C})+273{,}15"], size=48, align=ORIGIN)
        self.legende("La pression d'un gaz vient des chocs des molécules sur les parois ; la température mesure leur agitation.")
        self.efface()
        self.titre_haut("La loi de Mariotte")
        ax, lx, ly = self.axes([0, 4, 1], [0, 4, 1], xl=6.5, yl=4, xlab="V", ylab="P", pos=LEFT * 2 + UP * 0.1)
        self.play(Create(ax), Write(lx), Write(ly))
        self.play(Create(ax.plot(lambda v: 2 / v, x_range=[0.55, 4], color=BLEU, stroke_width=5)))
        m = mt(r"P\times V=\text{constante}", size=48, color=JAUNE).shift(RIGHT * 4 + UP * 0.5)
        self.play(Write(m))
        self.legende("À température constante et pour une quantité de gaz fixée.")
        self.bilan([r"P=\frac{F}{S}", r"T=\theta+273{,}15", r"PV=\text{cste}\ (T\ \text{fixée})"])


class C13V3(Lecon):
    CHAP, KICK, TITRE = 13, "Cours", "Le modèle du gaz parfait"

    def construct(self):
        self.ouverture()
        self.titre_haut("Un gaz dans un cylindre")
        cyl = Rectangle(width=5, height=3, color=WHITE).shift(LEFT * 2)
        h = ValueTracker(3.0)
        pis = always_redraw(lambda: Rectangle(width=0.3, height=3, color=GRIS, fill_opacity=0.9).move_to(cyl.get_left() + RIGHT * (h.get_value() + 0.15)))
        self.play(Create(cyl)); self.add(pis)
        rng = np.random.default_rng(5)
        P = [Dot(radius=0.08, color=BLEU).move_to(cyl.get_left() + [rng.uniform(0.2, 2.8), rng.uniform(-1.3, 1.3), 0]) for _ in range(28)]
        V = [rng.normal(size=2) * 1.8 for _ in P]
        for p, v in zip(P, V):
            def u(m, dt, v=v):
                m.shift([v[0] * dt, v[1] * dt, 0]); x = m.get_center()[0] - cyl.get_left()[0]; y = m.get_center()[1]
                if x > h.get_value() - 0.05: v[0] = -abs(v[0])
                if x < 0.1: v[0] = abs(v[0])
                if y > 1.4: v[1] = -abs(v[1])
                if y < -1.4: v[1] = abs(v[1])
            p.add_updater(u)
        self.add(*P)
        self.legende("Modèle : des molécules ponctuelles, sans interaction entre elles, qui ne subissent que des chocs.", wait=3)
        self.play(h.animate.set_value(1.6), run_time=2)
        self.legende("On divise le volume par deux : les chocs sur les parois sont deux fois plus fréquents, la pression double.", wait=3)
        for p in P: p.clear_updaters()
        self.efface()
        self.titre_haut("L'équation d'état")
        e = mt(r"P\,V=n\,R\,T", size=80)
        self.play(Write(e)); self.boite(e)
        l = VGroup(tx(r"$P$ en Pa, $V$ en $\mathrm{m^3}$, $T$ en K", 34), tx(r"$R = 8{,}314\ \mathrm{J\cdot mol^{-1}\cdot K^{-1}}$", 34)).arrange(DOWN).next_to(e, DOWN, buff=0.8)
        self.play(FadeIn(l))
        self.legende("Valable pour les gaz à faible pression (gaz réels peu denses).")
        self.bilan([r"PV=nRT", tx(r"Unités SI : Pa, $\mathrm{m^3}$, mol, K"), tx("Modèle valable à basse pression")])


class C13V4(Lecon):
    CHAP, KICK, TITRE = 13, "Cours", "Énergie interne et premier principe"

    def construct(self):
        self.ouverture()
        self.titre_haut("L'énergie interne")
        self.legende(r"L'énergie interne $U$ rassemble les énergies microscopiques : agitation des particules et interactions entre elles.")
        sysb = RoundedRectangle(width=3.4, height=2.4, corner_radius=0.2, color=BLEU).shift(DOWN * 0.2)
        ls = mt("U", size=60, color=BLEU).move_to(sysb)
        self.play(Create(sysb), Write(ls))
        W = Arrow(LEFT * 5 + DOWN * 0.2, sysb.get_left(), buff=0.1, color=JAUNE, stroke_width=6); lW = mt("W", size=46, color=JAUNE).next_to(W, UP)
        Q = Arrow(RIGHT * 5 + DOWN * 0.2, sysb.get_right(), buff=0.1, color=ROUGE, stroke_width=6); lQ = mt("Q", size=46, color=ROUGE).next_to(Q, UP)
        self.play(GrowArrow(W), Write(lW)); self.play(GrowArrow(Q), Write(lQ))
        self.legende(r"Le système échange de l'énergie par \textbf{travail} $W$ et par \textbf{transfert thermique} $Q$.")
        p1 = mt(r"\Delta U=W+Q", size=64).shift(UP * 2.2)
        self.play(Write(p1)); self.boite(p1)
        self.legende("Premier principe (système fermé, au repos) : comptés positifs quand le système les reçoit.")
        self.efface()
        self.titre_haut("Pour un solide ou un liquide")
        self.derivation([(r"\Delta U=C\,\Delta T", r"$C$ : capacité thermique ($\mathrm{J\cdot K^{-1}}$)."),
                         (r"\Delta U=m\,c\,\Delta T", r"$c$ : capacité thermique massique ($\mathrm{J\cdot kg^{-1}\cdot K^{-1}}$). Eau : $c = 4\,180$."),
                         (r"Q=m\,c\,\Delta T", r"Sans travail échangé : $\Delta U = Q$.")])
        self.bilan([r"\Delta U=W+Q", r"\Delta U=m\,c\,\Delta T", tx("Reçu par le système : positif ; cédé : négatif")])


class C13V5(Lecon):
    CHAP, KICK, TITRE = 13, "Cours", "Transferts thermiques et résistance thermique"

    def construct(self):
        self.ouverture()
        self.titre_haut("Trois modes de transfert")
        for nom, leg in [("conduction", "De proche en proche dans la matière, sans déplacement de matière."),
                         ("convection", "Par déplacement de matière dans un fluide."),
                         ("rayonnement", "Par ondes électromagnétiques, même dans le vide.")]:
            t = fr(nom, 44, ORANGE)
            self.play(FadeIn(t, scale=0.8)); self.legende(leg, wait=1.2); self.play(FadeOut(t))
        self.titre_haut("Le flux thermique à travers une paroi")
        mur = Rectangle(width=1.2, height=3.4, color=GRIS, fill_color=GRIS, fill_opacity=0.4)
        ch = Rectangle(width=4, height=3.4, stroke_width=0, fill_color=ROUGE, fill_opacity=0.25).next_to(mur, LEFT, buff=0)
        fr_ = Rectangle(width=4, height=3.4, stroke_width=0, fill_color=BLEU, fill_opacity=0.25).next_to(mur, RIGHT, buff=0)
        self.play(FadeIn(ch), FadeIn(fr_), FadeIn(mur))
        self.play(Write(mt("T_1", size=48, color=ROUGE).move_to(ch)), Write(mt("T_2", size=48, color=BLEU).move_to(fr_)))
        fl = Arrow(LEFT * 1.6, RIGHT * 1.6, color=JAUNE, stroke_width=8).shift(UP * 1.2)
        self.play(GrowArrow(fl), Write(mt(r"\Phi", size=46, color=JAUNE).next_to(fl, UP)))
        self.legende(r"Le transfert se fait toujours du corps chaud vers le corps froid. Flux $\Phi = \dfrac{Q}{\Delta t}$ en watts.")
        self.efface()
        self.titre_haut("La résistance thermique")
        e = mt(r"\Phi=\frac{T_1-T_2}{R_{th}}", size=64)
        self.play(Write(e)); self.boite(e)
        r2 = mt(r"R_{th}=\frac{e}{\lambda\,S}", size=50, color=TURQ).next_to(e, DOWN, buff=0.8)
        self.play(Write(r2))
        self.legende(r"$e$ : épaisseur ; $\lambda$ : conductivité thermique ; $S$ : surface. Parois en série : les résistances s'additionnent.")
        self.bilan([r"\Phi=\frac{Q}{\Delta t}", r"\Phi=\frac{T_1-T_2}{R_{th}}", r"R_{th}=\frac{e}{\lambda S}"])


class C13V6(Lecon):
    CHAP, KICK, TITRE = 13, "Cours", "La loi de refroidissement de Newton"
    QUESTION = "Comment refroidit une tasse de café ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le bilan d'énergie")
        self.derivation([(r"\Phi=h\,S\,(T-T_{ext})", "Loi phénoménologique de Newton : le flux cédé est proportionnel à l'écart de température."),
                         (r"m\,c\,\frac{\mathrm{d}T}{\mathrm{d}t}=-h\,S\,(T-T_{ext})", "Premier principe pendant une durée très courte."),
                         (r"\frac{\mathrm{d}T}{\mathrm{d}t}=-\frac{1}{\tau}(T-T_{ext})", r"On pose $\tau = \dfrac{m\,c}{h\,S}$."),
                         (r"T(t)=T_{ext}+(T_0-T_{ext})\,e^{-t/\tau}", r"Solution, du type $y' = a\,y + b$.")], size=46)
        self.efface()
        self.titre_haut("La courbe")
        ax, lx, ly = self.axes([0, 60, 10], [0, 90, 20], xl=8.5, yl=4.2, xlab=r"t\ (\mathrm{min})", ylab=r"T\ (^\circ\mathrm{C})", nums=True)
        self.play(Create(ax), Write(lx), Write(ly))
        Te, T0, tau = 20, 80, 15
        c = ax.plot(lambda t: Te + (T0 - Te) * np.exp(-t / tau), x_range=[0, 60], color=ORANGE, stroke_width=5)
        lim = DashedLine(ax.c2p(0, Te), ax.c2p(60, Te), color=BLEU)
        self.play(Create(c), run_time=3); self.play(Create(lim))
        tg = Line(ax.c2p(0, T0), ax.c2p(tau, Te), color=JAUNE)
        self.play(Create(tg), Write(mt(r"\tau", size=40, color=JAUNE).next_to(ax.c2p(tau, Te), DOWN, buff=0.45)))
        self.legende(r"La température tend vers celle de l'air. La tangente à l'origine coupe l'asymptote en $t = \tau$.")
        self.bilan([r"\Phi=hS(T-T_{ext})", r"T(t)=T_{ext}+(T_0-T_{ext})\,e^{-t/\tau}", r"\tau=\frac{mc}{hS}"])
