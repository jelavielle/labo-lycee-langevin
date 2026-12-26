from tb import *

VIDEOS = [("C09V1", "Rappels de maths : écrire et comparer des quotients"),
          ("C09V2", "Rappels de 1re : oxydoréduction et demi-équations"),
          ("C09V3", "Quotient de réaction et critère d’évolution"),
          ("C09V4", "Le fonctionnement d’une pile"),
          ("C09V5", "La capacité d’une pile"),
          ("C09V6", "Transformations forcées : l’électrolyse")]


class C09V1(Lecon):
    CHAP, KICK, TITRE = 9, "Rappels de maths", "Écrire et comparer des quotients"

    def construct(self):
        self.ouverture()
        self.titre_haut("Puissances dans un quotient")
        self.derivation([(r"\frac{x^{2}}{y\,z^{3}}", "Les exposants s'appliquent à chaque facteur."),
                         (r"x=2\,,\ y=0{,}5\,,\ z=2\ \Rightarrow\ \frac{4}{0{,}5\times 8}=1", "On remplace et on calcule pas à pas.")])
        self.efface()
        self.titre_haut("Comparer des nombres très différents")
        nl = NumberLine(x_range=[-6, 6, 1], length=11, color=GRIS).shift(DOWN * 0.2)
        labs = VGroup(*[mt(r"10^{%d}" % k, size=30).next_to(nl.n2p(k), DOWN) for k in range(-6, 7, 2)])
        self.play(Create(nl), Write(labs))
        a = Dot(nl.n2p(-4), color=BLEU); b = Dot(nl.n2p(3), color=JAUNE)
        self.play(FadeIn(a), FadeIn(b), Write(mt(r"Q=10^{-4}", size=36, color=BLEU).next_to(a, UP)), Write(mt(r"K=10^{3}", size=36, color=JAUNE).next_to(b, UP)))
        self.legende(r"Sur une échelle logarithmique, on compare facilement : ici $Q < K$, d'un facteur $10^{7}$.")
        self.bilan([tx("Un exposant s'applique à son facteur seulement"), tx("Échelle logarithmique : comparer des ordres de grandeur")])


class C09V2(Lecon):
    CHAP, KICK, TITRE = 9, "Rappels de 1re", "Oxydoréduction et demi-équations"

    def construct(self):
        self.ouverture()
        self.titre_haut("Oxydant et réducteur")
        g = self.colonne([mt(r"\text{oxydant}+n\,e^-=\text{réducteur}", size=48), ce(r"Cu^{2+} + 2e- = Cu", 48), ce(r"Zn^{2+} + 2e- = Zn", 48)], align=ORIGIN)
        self.legende(r"Un oxydant \textbf{capte} des électrons, un réducteur en \textbf{cède}.")
        self.efface()
        self.titre_haut("L'équation d'oxydoréduction")
        d1 = ce(r"Cu^{2+} + 2e- = Cu", 46); d2 = ce(r"Zn = Zn^{2+} + 2e-", 46)
        g = VGroup(d1, d2).arrange(DOWN, buff=0.4).shift(UP * 0.8)
        self.play(Write(d1), Write(d2))
        ln = Line(LEFT * 3.5, RIGHT * 3.5, color=GRIS).next_to(g, DOWN, buff=0.3)
        tot = ce(r"Cu^{2+} + Zn -> Cu + Zn^{2+}", 48, JAUNE).next_to(ln, DOWN, buff=0.4)
        self.play(Create(ln)); self.play(TransformFromCopy(g, tot), run_time=1.6)
        self.legende("Les électrons cédés par le réducteur sont captés par l'oxydant : ils n'apparaissent pas dans le bilan.")
        self.bilan([mt(r"\text{Ox}+n\,e^-=\text{Red}"), tx("On combine les demi-équations pour que les électrons s'éliminent")])


class C09V3(Lecon):
    CHAP, KICK, TITRE = 9, "Cours", "Quotient de réaction et critère d'évolution"
    QUESTION = "Dans quel sens un système chimique va-t-il évoluer ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le quotient de réaction")
        eq = ce(r"a\,A_{(aq)} + b\,B_{(aq)} <=> c\,C_{(aq)} + d\,D_{(aq)}", 44).shift(UP * 1.8)
        self.play(Write(eq))
        Q = mt(r"Q_r=\frac{[C]^{c}\,[D]^{d}}{[A]^{a}\,[B]^{b}}", size=60).shift(DOWN * 0.2)
        self.play(Write(Q), run_time=1.8)
        self.legende(r"Concentrations divisées par $c^\circ = 1\ \mathrm{mol\cdot L^{-1}}$ : $Q_r$ n'a pas d'unité.")
        self.legende(r"Le solvant et les solides n'apparaissent pas dans $Q_r$.")
        self.efface()
        self.titre_haut("La constante d'équilibre")
        self.legende(r"À l'équilibre, $Q_r$ prend une valeur $K$ qui ne dépend que de la température : $Q_{r,eq} = K$.")
        nl = NumberLine(x_range=[-6, 6, 1], length=11, color=GRIS, include_ticks=False).shift(DOWN * 0.2)
        Kd = Dot(nl.n2p(2), color=JAUNE, radius=0.12); lK = mt("K", size=44, color=JAUNE).next_to(Kd, UP)
        self.play(Create(nl), FadeIn(Kd), Write(lK))
        q = ValueTracker(-4.5)
        qd = always_redraw(lambda: Dot(nl.n2p(q.get_value()), color=BLEU, radius=0.12))
        lq = always_redraw(lambda: mt("Q_r", size=40, color=BLEU).next_to(qd, DOWN))
        self.add(qd, lq)
        s1 = tx(r"$Q_r < K$ : évolution dans le sens direct $\rightarrow$", 34, BLEU).shift(DOWN * 1.7)
        self.play(FadeIn(s1)); self.play(q.animate.set_value(2), run_time=3)
        self.play(FadeOut(s1)); q.set_value(5.5)
        s2 = tx(r"$Q_r > K$ : évolution dans le sens inverse $\leftarrow$", 34, ROUGE).shift(DOWN * 1.7)
        self.play(FadeIn(s2)); self.play(q.animate.set_value(2), run_time=3)
        self.play(FadeOut(s2))
        self.play(FadeIn(tx(r"$Q_r = K$ : équilibre, pas d'évolution macroscopique", 34, JAUNE).shift(DOWN * 1.7)))
        self.legende(r"Le système évolue toujours de façon que $Q_r$ \textbf{tende vers} $K$.")
        self.bilan([r"Q_r=\frac{[C]^c[D]^d}{[A]^a[B]^b}", tx(r"$Q_r < K$ : sens direct \quad $Q_r > K$ : sens inverse"), tx(r"$K$ ne dépend que de la température")])


class C09V4(Lecon):
    CHAP, KICK, TITRE = 9, "Cours", "Le fonctionnement d'une pile"
    QUESTION = "Comment récupérer l'énergie d'une réaction chimique ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("La pile Daniell")
        def bech(x, col):
            return VGroup(Rectangle(width=2.4, height=1.6, stroke_width=0, fill_color=col, fill_opacity=0.35).move_to([x, -1.6, 0]),
                          VGroup(Line([x - 1.2, -0.4, 0], [x - 1.2, -2.4, 0]), Line([x - 1.2, -2.4, 0], [x + 1.2, -2.4, 0]), Line([x + 1.2, -2.4, 0], [x + 1.2, -0.4, 0])).set_color(WHITE))
        b1, b2 = bech(-3, GRIS), bech(3, BLEU)
        zn = Rectangle(width=0.35, height=2.4, color=GRIS, fill_opacity=0.9).move_to([-3, -0.9, 0])
        cu = Rectangle(width=0.35, height=2.4, color=ORANGE, fill_opacity=0.9).move_to([3, -0.9, 0])
        pont = VMobject(color=VERT, stroke_width=14).set_points_as_corners([[-1.9, -1.1, 0], [-1.9, 0.0, 0], [1.9, 0.0, 0], [1.9, -1.1, 0]])
        fil = VMobject(color=WHITE).set_points_as_corners([[-3, 0.3, 0], [-3, 2.2, 0], [3, 2.2, 0], [3, 0.3, 0]])
        amp = Circle(radius=0.35, color=WHITE, fill_color="#0e1117", fill_opacity=1).move_to([0, 2.2, 0]); la = mt("A", size=34).move_to(amp)
        self.play(FadeIn(b1), FadeIn(b2), FadeIn(zn), FadeIn(cu))
        self.play(Create(fil), FadeIn(amp), Write(la), Create(pont))
        l1 = tx(r"Zn \quad borne $-$", 28).next_to(b1, DOWN); l2 = tx(r"Cu \quad borne $+$", 28).next_to(b2, DOWN)
        lp = tx("pont salin", 26, VERT).move_to([0, -0.35, 0])
        self.play(FadeIn(l1), FadeIn(l2), FadeIn(lp))
        ph = ValueTracker(0)
        chem = VMobject().set_points_as_corners([[-3, 0.3, 0], [-3, 2.2, 0], [3, 2.2, 0], [3, 0.3, 0]])
        els = VGroup(*[Dot(radius=0.07, color=JAUNE) for _ in range(8)])
        els.add_updater(lambda m: [d.move_to(chem.point_from_proportion((ph.get_value() + k / 8) % 1)) for k, d in enumerate(m)])
        self.add(els)
        self.play(ph.animate.set_value(1.5), run_time=4, rate_func=linear)
        self.legende(r"Les électrons circulent dans les fils de la lame de zinc vers la lame de cuivre.", wait=0)
        self.play(ph.animate.set_value(3), run_time=4, rate_func=linear)
        els.clear_updaters()
        self.efface()
        self.titre_haut("Ce qui se passe aux électrodes")
        self.colonne([tx(r"\textbf{Anode} (borne $-$) : oxydation \quad $\ce{Zn -> Zn^{2+} + 2e-}$", 38),
                      tx(r"\textbf{Cathode} (borne $+$) : réduction \quad $\ce{Cu^{2+} + 2e- -> Cu}$", 38),
                      tx(r"Pont salin : les ions assurent la neutralité électrique des solutions", 38)], size=38)
        self.legende(r"Le courant électrique circule dans le sens inverse des électrons : de la borne $+$ vers la borne $-$ à l'extérieur.")
        self.bilan([tx("Anode : oxydation (borne $-$)"), tx("Cathode : réduction (borne $+$)"), tx("La pile s'use : $Q_r$ tend vers $K$. À l'équilibre, la pile est usée.")])


class C09V5(Lecon):
    CHAP, KICK, TITRE = 9, "Cours", "La capacité d'une pile"

    def construct(self):
        self.ouverture()
        self.titre_haut("Charge électrique et électrons")
        self.derivation([(r"Q=I\times\Delta t", r"Charge débitée pendant $\Delta t$ par un courant constant $I$ (en coulombs)."),
                         (r"Q=n(e^-)\times N_A\times e", "C'est aussi le nombre d'électrons échangés multiplié par la charge de chacun."),
                         (r"Q=n(e^-)\times\mathcal{F}", r"Constante de Faraday : $\mathcal{F} = N_A\,e \approx 96\,500\ \mathrm{C\cdot mol^{-1}}$.")])
        self.efface()
        self.titre_haut("La capacité")
        self.legende(r"La \textbf{capacité} est la charge maximale que la pile peut débiter, jusqu'à épuisement du réactif limitant.")
        self.derivation([(r"\ce{Zn -> Zn^{2+} + 2e-}\quad\Rightarrow\quad n(e^-)=2\,x_{max}", "Pour chaque atome de zinc consommé, deux électrons sont libérés."),
                         (r"Q_{max}=2\,x_{max}\,\mathcal{F}", "Capacité de la pile."),
                         (r"\Delta t_{max}=\frac{Q_{max}}{I}", "Durée de fonctionnement à intensité constante.")], size=48)
        self.bilan([r"Q=I\,\Delta t=n(e^-)\,\mathcal{F}", r"\mathcal{F}\approx 96\,500\ \mathrm{C\cdot mol^{-1}}", tx(r"Capacité : charge maximale, souvent donnée en $\mathrm{A\cdot h}$ ($1\ \mathrm{A\cdot h} = 3\,600$ C)")])


class C09V6(Lecon):
    CHAP, KICK, TITRE = 9, "Cours", "Transformations forcées : l'électrolyse"

    def construct(self):
        self.ouverture()
        self.titre_haut("Forcer une réaction")
        nl = NumberLine(x_range=[-6, 6, 1], length=11, color=GRIS, include_ticks=False).shift(UP * 0.3)
        Kd = Dot(nl.n2p(-3), color=JAUNE, radius=0.12); lK = mt("K", size=44, color=JAUNE).next_to(Kd, UP)
        q = ValueTracker(-3)
        qd = always_redraw(lambda: Dot(nl.n2p(q.get_value()), color=ROUGE, radius=0.12)); lq = always_redraw(lambda: mt("Q_r", size=40, color=ROUGE).next_to(qd, DOWN))
        self.play(Create(nl), FadeIn(Kd), Write(lK)); self.add(qd, lq)
        self.play(q.animate.set_value(4), run_time=3)
        self.legende(r"Un générateur impose un courant : le système évolue dans le sens \textbf{inverse} du sens spontané, $Q_r$ s'éloigne de $K$.")
        self.efface()
        self.titre_haut("L'électrolyse")
        self.colonne([tx(r"À l'anode (reliée à la borne $+$ du générateur) : oxydation"), tx(r"À la cathode (reliée à la borne $-$) : réduction"),
                      tx(r"Exemples : cuivrage d'une pièce, production de dichlore, recharge d'un accumulateur")], size=38)
        self.legende("Un accumulateur fonctionne en pile quand il se décharge, en électrolyseur quand on le recharge.")
        self.bilan([tx("Électrolyse : transformation forcée par un générateur"), tx("Anode : oxydation ; cathode : réduction (toujours)"), tx("Même relation de charge : $Q = I\\,\\Delta t = n(e^-)\\,\\mathcal{F}$")])
