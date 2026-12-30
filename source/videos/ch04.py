from tb import *

VIDEOS = [("C04V1", "Rappels de maths : la fonction exponentielle et le logarithme népérien"),
          ("C04V2", "Rappels de 2de : le noyau atomique et les isotopes"),
          ("C04V3", "Les désintégrations radioactives"),
          ("C04V4", "La loi de décroissance radioactive"),
          ("C04V5", "Demi-vie et datation au carbone 14")]


def nuc(A, Z, X, size=48, color=WHITE):
    return mt(r"{}^{%s}_{%s}\mathrm{%s}" % (A, Z, X), size=size, color=color)


class C04V1(Lecon):
    CHAP, KICK, TITRE = 4, "Rappels de maths", "Exponentielle et logarithme népérien"

    def construct(self):
        self.ouverture()
        self.titre_haut("La fonction exponentielle décroissante")
        ax, lx, ly = self.axes([0, 5, 1], [0, 1.2, 0.5], xl=8, yl=4.2, xlab="x", ylab="y")
        self.play(Create(ax), Write(lx), Write(ly))
        k = ValueTracker(1.0)
        c = always_redraw(lambda: ax.plot(lambda x: np.exp(-k.get_value() * x), x_range=[0, 5], color=BLEU, stroke_width=5))
        e = always_redraw(lambda: mt(r"y=e^{-%s\,x}" % nf(k.get_value(), 1), size=48, color=BLEU).to_corner(UR, buff=1.0).shift(DOWN * 0.8))
        self.play(Create(c), Write(e))
        self.legende(r"$e^{0}=1$ et $e^{-kx}$ tend vers 0 sans jamais l'atteindre.", wait=0)
        self.play(k.animate.set_value(2.5), run_time=2)
        self.play(k.animate.set_value(0.5), run_time=2)
        self.legende(r"Plus $k$ est grand, plus la décroissance est rapide.")
        self.efface()
        self.titre_haut("Ses propriétés")
        g = self.colonne([r"e^{a+b}=e^{a}\times e^{b}", r"\left(e^{kx}\right)'=k\,e^{kx}", r"\ln\left(e^{x}\right)=x\qquad e^{\ln x}=x"], size=48)
        self.legende(r"La dérivée de $e^{kx}$ est proportionnelle à la fonction elle-même.")
        self.legende(r"Le logarithme népérien $\ln$ « défait » l'exponentielle.")
        self.efface()
        self.titre_haut("Résoudre une équation avec ln")
        self.derivation([(r"e^{-\lambda t}=\frac{1}{2}", "On cherche $t$."),
                         (r"-\lambda t=\ln\left(\frac{1}{2}\right)=-\ln 2", r"On applique $\ln$ des deux côtés."),
                         (r"t=\frac{\ln 2}{\lambda}", r"On isole $t$.")])
        self.bilan([r"\left(e^{kx}\right)'=k\,e^{kx}", r"\ln(e^{x})=x\quad e^{\ln x}=x", r"\ln\left(\tfrac{1}{2}\right)=-\ln 2"])


class C04V2(Lecon):
    CHAP, KICK, TITRE = 4, "Rappels de 2de", "Le noyau atomique et les isotopes"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le noyau : protons et neutrons")
        rng = np.random.default_rng(1)
        ps = VGroup()
        for i in range(12):
            r, a = 0.55 * np.sqrt(rng.uniform()), rng.uniform(0, TAU)
            ps.add(Circle(radius=0.2, fill_opacity=1, color=ROUGE if i < 6 else GRIS).move_to(LEFT * 3 + r * np.array([np.cos(a), np.sin(a), 0])))
        self.play(LaggedStart(*[FadeIn(p, scale=0.3) for p in ps], lag_ratio=0.08))
        lp = tx("proton", 30, ROUGE).shift(LEFT * 0.5 + UP * 0.5); ln = tx("neutron", 30, GRIS).shift(LEFT * 0.5 + DOWN * 0.5)
        self.play(FadeIn(lp), FadeIn(ln))
        n = nuc("A", "Z", "X", 90).shift(RIGHT * 3)
        self.play(Write(n))
        la = tx(r"$A$ : nombre de nucléons", 32).next_to(n, UP, buff=0.6)
        lz = tx(r"$Z$ : nombre de protons", 32).next_to(n, DOWN, buff=0.6)
        self.play(FadeIn(la), FadeIn(lz))
        self.legende(r"Le noyau contient $Z$ protons et $N = A - Z$ neutrons.")
        self.efface()
        self.titre_haut("Les isotopes")
        g = VGroup(nuc(12, 6, "C", 70), nuc(13, 6, "C", 70), nuc(14, 6, "C", 70, JAUNE)).arrange(RIGHT, buff=1.5)
        self.play(LaggedStart(*[Write(x) for x in g], lag_ratio=0.4))
        self.legende(r"Même nombre de protons ($Z = 6$), nombres de neutrons différents : ce sont des \textbf{isotopes}.")
        l14 = tx("radioactif", 30, JAUNE).next_to(g[2], DOWN)
        self.play(FadeIn(l14))
        self.legende(r"Certains noyaux sont instables : ils se désintègrent spontanément.")
        self.bilan([mt(r"{}^{A}_{Z}\mathrm{X}\ :\ Z\ \text{protons},\ A-Z\ \text{neutrons}"), tx("Isotopes : même $Z$, $A$ différents")])


class C04V3(Lecon):
    CHAP, KICK, TITRE = 4, "Cours", "Les désintégrations radioactives"
    QUESTION = "Que devient un noyau instable ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Les lois de conservation (lois de Soddy)")
        g = self.colonne([tx(r"Conservation du nombre de nucléons $A$"), tx(r"Conservation du nombre de charge $Z$")], align=ORIGIN)
        self.legende("Lors d'une désintégration, la somme des $A$ et la somme des $Z$ se conservent.")
        self.efface()
        for nom, eq, part, col, txt in [
            ("Radioactivité α", r"{}^{238}_{92}\mathrm{U}\ \longrightarrow\ {}^{234}_{90}\mathrm{Th}+{}^{4}_{2}\mathrm{He}", r"{}^{4}_{2}\mathrm{He}", ROUGE, r"Le noyau émet un noyau d'hélium : $A$ diminue de 4, $Z$ de 2."),
            ("Radioactivité β⁻", r"{}^{14}_{6}\mathrm{C}\ \longrightarrow\ {}^{14}_{7}\mathrm{N}+{}^{\;0}_{-1}\mathrm{e}", r"{}^{\;0}_{-1}\mathrm{e}", BLEU, r"Un neutron se transforme en proton : émission d'un électron."),
            ("Radioactivité β⁺", r"{}^{30}_{15}\mathrm{P}\ \longrightarrow\ {}^{30}_{14}\mathrm{Si}+{}^{0}_{1}\mathrm{e}", r"{}^{0}_{1}\mathrm{e}", VERT, r"Un proton se transforme en neutron : émission d'un positon.")]:
            self.titre_haut(nom, col)
            noy = VGroup(*[Circle(radius=0.16, fill_opacity=1, color=ROUGE if i % 2 else GRIS).move_to(LEFT * 3 + 0.4 * np.array([np.cos(i * 2.4), np.sin(i * 2.4), 0]) * np.sqrt(i / 14)) for i in range(14)])
            self.play(FadeIn(noy))
            p = Circle(radius=0.22 if col == ROUGE else 0.1, color=col, fill_opacity=1).move_to(LEFT * 3)
            self.play(noy.animate.shift(LEFT * 0.3), p.animate.move_to(RIGHT * 3 + UP * 1.2), run_time=1.5)
            lp = mt(part, size=44, color=col).next_to(p, RIGHT)
            self.play(Write(lp))
            e = largeur(mt(eq, size=50)).shift(DOWN * 1.4)
            self.play(Write(e), run_time=1.5)
            self.legende(txt, wait=1.8)
            self.efface()
        self.titre_haut("L'émission γ", VIOLET)
        noy = VGroup(*[Circle(radius=0.16, fill_opacity=1, color=ROUGE if i % 2 else GRIS).move_to(LEFT * 3 + 0.4 * np.array([np.cos(i * 2.4), np.sin(i * 2.4), 0]) * np.sqrt(i / 14)) for i in range(14)])
        halo = Circle(radius=0.75, color=VIOLET, stroke_width=3).move_to(LEFT * 3)
        self.play(FadeIn(noy), Create(halo))
        onde = ParametricFunction(lambda u: np.array([-2.2 + u, 0.25 * np.sin(8 * u), 0]), t_range=[0, 4.5], color=VIOLET, stroke_width=4)
        self.play(Create(onde), FadeOut(halo), run_time=1.5)
        self.play(Write(mt(r"\gamma", size=60, color=VIOLET).next_to(onde, RIGHT)))
        self.legende(r"Le noyau fils, souvent dans un état excité, se désexcite en émettant un photon $\gamma$ très énergétique.")
        self.bilan([tx("Conservation de $A$ et de $Z$"), tx(r"$\alpha$ : ${}^{4}_{2}\mathrm{He}$ \quad $\beta^-$ : ${}^{\;0}_{-1}\mathrm{e}$ \quad $\beta^+$ : ${}^{0}_{1}\mathrm{e}$"), tx(r"$\gamma$ : désexcitation du noyau fils")])


class C04V4(Lecon):
    CHAP, KICK, TITRE = 4, "Cours", "La loi de décroissance radioactive"
    QUESTION = "Peut-on prévoir quand un noyau va se désintégrer ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Un phénomène aléatoire")
        rng = np.random.default_rng(7)
        N0 = 100
        g = VGroup(*[Dot(radius=0.09, color=JAUNE) for _ in range(N0)]).arrange_in_grid(10, 10, buff=0.22).shift(LEFT * 3.5)
        self.play(FadeIn(g, lag_ratio=0.01))
        ax, lx, ly = self.axes([0, 6, 1], [0, 100, 20], xl=5.5, yl=3.8, xlab="t", ylab="N", pos=RIGHT * 3)
        self.play(Create(ax), Write(lx), Write(ly))
        self.legende("Chaque noyau a, à chaque instant, la même probabilité de se désintégrer.", wait=0)
        vivants = list(range(N0)); pts = [ax.c2p(0, 100)]
        lam = 0.55
        for step in range(1, 13):
            t = step * 0.5
            morts = [i for i in vivants if rng.uniform() < 1 - np.exp(-lam * 0.5)]
            vivants = [i for i in vivants if i not in morts]
            pts.append(ax.c2p(t, len(vivants)))
            self.play(*[g[i].animate.set_color(GRIS).set_opacity(0.25) for i in morts], FadeIn(Dot(pts[-1], color=JAUNE, radius=0.06)), run_time=0.45)
        th = ax.plot(lambda t: 100 * np.exp(-lam * t), x_range=[0, 6], color=BLEU, stroke_width=4)
        self.play(Create(th))
        self.legende(r"On ne sait pas \textbf{quand} un noyau se désintègre, mais on sait comment une grande population évolue.")
        self.efface()
        self.titre_haut("L'équation différentielle")
        self.derivation([(r"\frac{\mathrm{d}N}{\mathrm{d}t}=-\lambda\,N", r"Le nombre de désintégrations par seconde est proportionnel à $N$."),
                         (r"N(t)=N_0\,e^{-\lambda t}", r"Solution : décroissance exponentielle ($\lambda$ en $\mathrm{s^{-1}}$).")])
        self.efface()
        self.titre_haut("L'activité")
        g = self.colonne([r"A(t)=-\frac{\mathrm{d}N}{\mathrm{d}t}=\lambda\,N(t)", r"A(t)=A_0\,e^{-\lambda t}"], size=52, align=ORIGIN)
        self.legende(r"L'activité est le nombre de désintégrations par seconde, en becquerels (Bq).")
        self.bilan([r"\frac{\mathrm{d}N}{\mathrm{d}t}=-\lambda N", r"N(t)=N_0\,e^{-\lambda t}", r"A=\lambda N\ \ (\mathrm{Bq})"])


class C04V5(Lecon):
    CHAP, KICK, TITRE = 4, "Cours", "Demi-vie et datation au carbone 14"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le temps de demi-vie")
        ax, lx, ly = self.axes([0, 4.5, 1], [0, 1.1, 0.25], xl=8, yl=4.2, xlab="t", ylab="N")
        c = ax.plot(lambda t: np.exp(-np.log(2) * t), x_range=[0, 4.5], color=BLEU, stroke_width=5)
        self.play(Create(ax), Write(lx), Write(ly), Create(c))
        l0 = mt("N_0", size=34).next_to(ax.c2p(0, 1), LEFT)
        self.play(Write(l0))
        for k, lab in [(1, r"\frac{N_0}{2}"), (2, r"\frac{N_0}{4}"), (3, r"\frac{N_0}{8}")]:
            y = 0.5 ** k
            h = DashedLine(ax.c2p(0, y), ax.c2p(k, y), color=JAUNE); v = DashedLine(ax.c2p(k, y), ax.c2p(k, 0), color=JAUNE)
            ly_ = mt(lab, size=30, color=JAUNE).next_to(ax.c2p(0, y), LEFT)
            lx_ = mt(r"%s\,t_{1/2}" % ("" if k == 1 else str(k)), size=32, color=JAUNE).next_to(ax.c2p(k, 0), DOWN)
            self.play(Create(h), Create(v), Write(ly_), Write(lx_), run_time=1)
        self.legende(r"Au bout de chaque demi-vie $t_{1/2}$, la moitié des noyaux restants s'est désintégrée.")
        self.efface()
        self.titre_haut("Demi-vie et constante radioactive")
        self.derivation([(r"N_0\,e^{-\lambda t_{1/2}}=\frac{N_0}{2}", "Par définition de la demi-vie."),
                         (r"-\lambda\,t_{1/2}=-\ln 2", r"On simplifie par $N_0$ et on prend le logarithme."),
                         (r"t_{1/2}=\frac{\ln 2}{\lambda}", "Relation à connaître.")])
        self.efface()
        self.titre_haut("Dater avec le carbone 14")
        self.legende(r"Un être vivant garde une proportion constante de ${}^{14}\mathrm{C}$. À sa mort, ce carbone 14 n'est plus renouvelé.")
        self.derivation([(r"A=A_0\,e^{-\lambda t}", r"$A_0$ : activité d'un échantillon vivant ; $A$ : activité mesurée."),
                         (r"t=\frac{1}{\lambda}\ln\left(\frac{A_0}{A}\right)=\frac{t_{1/2}}{\ln 2}\ln\left(\frac{A_0}{A}\right)", "On isole $t$."),
                         (r"\frac{A_0}{A}=4\ \Rightarrow\ t=2\,t_{1/2}\approx 11\,460\ \text{ans}", r"Exemple avec $t_{1/2} = 5\,730$ ans.")], size=48)
        self.bilan([r"t_{1/2}=\frac{\ln 2}{\lambda}", r"t=\frac{t_{1/2}}{\ln 2}\,\ln\left(\frac{A_0}{A}\right)", tx(r"Carbone 14 : $t_{1/2} = 5\,730$ ans")])
