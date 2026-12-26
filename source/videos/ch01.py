from tb import *

VIDEOS = [("C01V1", "Rappels de maths : puissances de 10 et logarithme décimal"),
          ("C01V2", "Rappels de 2de-1re : quantité de matière, concentration, dilution"),
          ("C01V3", "Acides et bases de Brønsted"),
          ("C01V4", "Le pH d’une solution")]


class C01V1(Lecon):
    CHAP, KICK, TITRE = 1, "Rappels de maths", "Puissances de 10 et logarithme"
    QUESTION = r"Comment passer de $10^{-3}$ à $3$ ?"

    def construct(self):
        self.ouverture()
        t = self.titre_haut("Les puissances de 10")
        g = self.colonne([r"10^{2}=100\qquad 10^{0}=1\qquad 10^{-3}=0{,}001",
                          r"10^{a}\times10^{b}=10^{a+b}", r"\frac{10^{a}}{10^{b}}=10^{a-b}"], size=46)
        self.legende(r"Multiplier des puissances de 10, c'est \textbf{additionner} les exposants.")
        self.efface()
        t = self.titre_haut("Le logarithme décimal : l'exposant")
        # axe gradué : puissances de 10 et leurs logarithmes
        nl = NumberLine(x_range=[-4, 2, 1], length=11, include_numbers=False, color=GRIS).shift(DOWN * 0.2)
        haut = VGroup(*[mt(f"10^{{{k}}}", size=36, color=BLEU).next_to(nl.n2p(k), UP, buff=0.35) for k in range(-4, 3)])
        bas = VGroup(*[mt(str(k), size=36, color=JAUNE).next_to(nl.n2p(k), DOWN, buff=0.35) for k in range(-4, 3)])
        self.play(Create(nl), LaggedStart(*[Write(h) for h in haut], lag_ratio=0.15))
        self.legende(r"$\log$ « rend » l'exposant : $\log(10^{n}) = n$.", wait=0.3)
        self.play(LaggedStart(*[TransformFromCopy(h, b) for h, b in zip(haut, bas)], lag_ratio=0.15), run_time=2.5)
        self.wait(1.5)
        self.efface()
        t = self.titre_haut("Trois propriétés utiles")
        g = self.colonne([r"\log(a\times b)=\log a+\log b", r"\log\left(\frac{a}{b}\right)=\log a-\log b",
                          r"y=\log x \iff x=10^{\,y}"], size=48)
        self.boite(g[2])
        self.legende(r"La dernière sert à « revenir en arrière » : touche $10^{x}$ de la calculatrice.")
        self.efface()
        t = self.titre_haut("Exemple")
        self.derivation([(r"\log(2{,}0\times10^{-3})", "On cherche le logarithme de ce nombre."),
                         (r"\log(2{,}0)+\log(10^{-3})", r"Le log d'un produit est la somme des logs."),
                         (r"0{,}30+(-3)", r"$\log 2 \approx 0{,}30$ et $\log(10^{-3}) = -3$."),
                         (r"-2{,}7", "Résultat.")])
        self.bilan([r"\log(10^{n})=n", r"\log(a\times b)=\log a+\log b", r"y=\log x\iff x=10^{\,y}"])


class C01V2(Lecon):
    CHAP, KICK, TITRE = 1, "Rappels de 2de et 1re", "Quantité de matière et concentration"

    def construct(self):
        self.ouverture()
        self.titre_haut("Compter des entités : la mole")
        # paquets d'entités
        pts = VGroup(*[Dot(radius=0.06, color=BLEU) for _ in range(60)]).arrange_in_grid(6, 10, buff=0.18).shift(LEFT * 3)
        self.play(LaggedStart(*[FadeIn(p, scale=0.3) for p in pts], lag_ratio=0.02))
        acc = Brace(pts, RIGHT, color=JAUNE)
        lab = mt(r"1\ \text{mol}=6{,}02\times10^{23}\ \text{entités}", size=40, color=JAUNE).next_to(acc, RIGHT)
        self.play(GrowFromCenter(acc), Write(lab))
        self.legende(r"$N_A = 6{,}02\times10^{23}\ \mathrm{mol^{-1}}$ : la constante d'Avogadro.")
        self.efface()
        self.titre_haut("Les relations à connaître")
        g = self.colonne([r"n=\frac{N}{N_A}", r"n=\frac{m}{M}", r"c=\frac{n}{V}\quad (\mathrm{mol\cdot L^{-1}})",
                          r"c_m=\frac{m}{V}=c\times M\quad (\mathrm{g\cdot L^{-1}})"], size=44)
        self.legende(r"$M$ : masse molaire en $\mathrm{g\cdot mol^{-1}}$ ; $V$ en litres.")
        self.efface()
        self.titre_haut("La dilution")
        # deux béchers
        def becher(x, h, col, w=1.6):
            v = VGroup(Line([x - w / 2, 1, 0], [x - w / 2, -1.4, 0]), Line([x - w / 2, -1.4, 0], [x + w / 2, -1.4, 0]),
                       Line([x + w / 2, -1.4, 0], [x + w / 2, 1, 0])).set_color(WHITE)
            liq = Rectangle(width=w - 0.06, height=h, stroke_width=0, fill_color=col, fill_opacity=0.6).move_to([x, -1.4 + h / 2, 0])
            return VGroup(liq, v)
        b1 = becher(-3.5, 0.6, BLEU)
        b2 = becher(2.5, 2.2, BLEU)
        b2[0].set_fill(opacity=0.25)
        l1 = tx(r"mère : $c_0$, $V_0$", 30).next_to(b1, DOWN)
        l2 = tx(r"fille : $c_1$, $V_1$", 30).next_to(b2, DOWN)
        ar = Arrow(LEFT * 2.2, RIGHT * 1.2, color=JAUNE)
        ad = tx("+ eau", 30, JAUNE).next_to(ar, UP)
        self.play(FadeIn(b1), Write(l1))
        self.play(GrowArrow(ar), FadeIn(ad), FadeIn(b2), Write(l2))
        self.legende("La quantité de soluté ne change pas : on ajoute seulement du solvant.")
        eq = mt(r"c_0\,V_0=c_1\,V_1", size=56, color=JAUNE).to_edge(UP, buff=1.3)
        self.play(Write(eq))
        f = mt(r"F=\frac{c_0}{c_1}=\frac{V_1}{V_0}", size=48).next_to(eq, DOWN, buff=0.3)
        self.play(Write(f))
        self.legende(r"$F$ : le facteur de dilution.")
        self.bilan([r"n=\frac{m}{M}\qquad c=\frac{n}{V}", r"c_m=c\times M", r"c_0\,V_0=c_1\,V_1"])


class C01V3(Lecon):
    CHAP, KICK, TITRE = 1, "Cours", "Acides et bases de Brønsted"
    QUESTION = r"Que se passe-t-il quand un acide rencontre une base ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Un acide cède un ion H⁺, une base le capte")
        # acide AH -> A- + H+ ; base B + H+ -> BH+
        A = Circle(radius=0.7, color=ROUGE, fill_opacity=0.25).shift(LEFT * 3.5)
        la = mt(r"\mathrm{AH}", size=40).move_to(A)
        Bm = Circle(radius=0.7, color=BLEU, fill_opacity=0.25).shift(RIGHT * 3.5)
        lb = mt(r"\mathrm{B}", size=40).move_to(Bm)
        H = Circle(radius=0.28, color=JAUNE, fill_opacity=0.9).next_to(A, RIGHT, buff=-0.15)
        lh = mt(r"\mathrm{H^+}", size=26, color=BLACK).move_to(H)
        Hg = VGroup(H, lh)
        self.play(FadeIn(A), Write(la), FadeIn(Bm), Write(lb), FadeIn(Hg))
        self.legende(r"L'acide $\mathrm{AH}$ porte un ion $\mathrm{H^+}$ qu'il peut céder.")
        self.play(Hg.animate.next_to(Bm, LEFT, buff=-0.15), run_time=2)
        la2 = mt(r"\mathrm{A^-}", size=40).move_to(A)
        lb2 = mt(r"\mathrm{BH^+}", size=36).move_to(Bm).shift(RIGHT * 0.1)
        self.play(Transform(la, la2), Transform(lb, lb2))
        self.legende(r"La base $\mathrm{B}$ capte l'ion $\mathrm{H^+}$ : c'est une \textbf{réaction acide-base}.")
        self.efface()
        self.titre_haut("Couple acide/base et demi-équation")
        g = self.colonne([r"\mathrm{AH} \;=\; \mathrm{A^-} + \mathrm{H^+}", r"\text{acide}\ \ =\ \ \text{base conjuguée} + \mathrm{H^+}"], size=48, align=ORIGIN)
        self.legende(r"Un acide et sa base conjuguée forment un \textbf{couple} noté $\mathrm{AH/A^-}$.")
        ex = VGroup(ce(r"CH3COOH = CH3COO- + H+", 44), ce(r"NH4+ = NH3 + H+", 44)).arrange(DOWN, buff=0.4).next_to(g, DOWN, buff=0.8)
        self.play(Write(ex[0]))
        self.legende(r"Acide carboxylique / ion carboxylate : $\ce{CH3COOH/CH3COO-}$.")
        self.play(Write(ex[1]))
        self.legende(r"Ion ammonium / amine : $\ce{NH4+/NH3}$.")
        self.efface()
        self.titre_haut("L'équation de la réaction")
        d1 = ce(r"CH3COOH = CH3COO- + H+", 44)
        d2 = ce(r"NH3 + H+ = NH4+", 44)
        g = VGroup(d1, d2).arrange(DOWN, buff=0.4).shift(UP * 0.8)
        self.play(Write(d1))
        self.play(Write(d2))
        ligne = Line(LEFT * 4, RIGHT * 4, color=GRIS).next_to(g, DOWN, buff=0.3)
        tot = ce(r"CH3COOH + NH3 -> CH3COO- + NH4+", 46, JAUNE).next_to(ligne, DOWN, buff=0.4)
        self.play(Create(ligne))
        self.play(TransformFromCopy(g, tot), run_time=1.8)
        self.legende(r"On additionne les demi-équations : les $\mathrm{H^+}$ s'éliminent.")
        self.efface()
        self.titre_haut("L'eau, une espèce amphotère")
        g = self.colonne([ce(r"H3O+ = H2O + H+", 46), ce(r"H2O = HO- + H+", 46)], align=ORIGIN, size=46)
        self.legende(r"L'eau est la base du couple $\ce{H3O+/H2O}$ et l'acide du couple $\ce{H2O/HO-}$.")
        self.legende(r"Une espèce à la fois acide et base est dite \textbf{amphotère}.")
        self.bilan([tx(r"Acide : espèce capable de \textbf{céder} un ion $\mathrm{H^+}$."),
                    tx(r"Base : espèce capable de \textbf{capter} un ion $\mathrm{H^+}$."),
                    mt(r"\mathrm{AH}=\mathrm{A^-}+\mathrm{H^+}"),
                    tx(r"Réaction acide-base : transfert de $\mathrm{H^+}$ entre deux couples.")])


class C01V4(Lecon):
    CHAP, KICK, TITRE = 1, "Cours", "Le pH d'une solution"
    QUESTION = r"Pourquoi une échelle de 0 à 14 ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("La définition")
        d = mt(r"\mathrm{pH}=-\log\left(\frac{[\mathrm{H_3O^+}]}{c^\circ}\right)", size=60).shift(UP * 0.6)
        self.play(Write(d), run_time=2)
        self.boite(d)
        self.legende(r"$c^\circ = 1\ \mathrm{mol\cdot L^{-1}}$ : la concentration standard. Le pH n'a pas d'unité.")
        r = mt(r"[\mathrm{H_3O^+}]=c^\circ\times10^{-\mathrm{pH}}", size=52, color=JAUNE).next_to(d, DOWN, buff=1.0)
        self.play(Write(r))
        self.legende(r"Pour revenir à la concentration, on utilise $x = 10^{\,y}$.")
        self.efface()
        self.titre_haut("L'échelle de pH à 25 °C")
        bar = VGroup(*[Rectangle(width=11 / 14, height=0.7, stroke_width=0, fill_opacity=1,
                                 fill_color=interpolate_color(ManimColor(ROUGE), ManimColor(BLEU), k / 13)) for k in range(14)]).arrange(RIGHT, buff=0).shift(UP * 0.4)
        nums = VGroup(*[mt(str(k), size=30).next_to(bar[0].get_corner(DL) + RIGHT * k * 11 / 14, DOWN, buff=0.2) for k in range(15)])
        self.play(LaggedStart(*[FadeIn(b) for b in bar], lag_ratio=0.05), Write(nums))
        acide = tx("acide", 34, ROUGE).next_to(bar, UP, buff=0.3).align_to(bar, LEFT)
        basique = tx("basique", 34, BLEU).next_to(bar, UP, buff=0.3).align_to(bar, RIGHT)
        neutre = tx("neutre", 34, GRIS).next_to(nums[7], DOWN, buff=0.3)
        self.play(FadeIn(acide), FadeIn(basique), FadeIn(neutre))
        self.legende(r"Solution neutre à 25 °C : $[\mathrm{H_3O^+}] = 1{,}0\times10^{-7}\ \mathrm{mol\cdot L^{-1}}$, donc pH = 7.")
        # curseur
        tr = ValueTracker(2)
        cur = always_redraw(lambda: Triangle(color=JAUNE, fill_opacity=1).scale(0.15).rotate(PI).next_to(bar[0].get_corner(UL) + RIGHT * tr.get_value() * 11 / 14, UP, buff=0.05))
        val = always_redraw(lambda: mt(r"[\mathrm{H_3O^+}]=10^{-%.0f}\ \mathrm{mol\cdot L^{-1}}" % tr.get_value(), size=38, color=JAUNE).move_to(DOWN * 1.7))
        self.play(FadeOut(acide), FadeOut(basique), FadeIn(cur), FadeIn(val))
        self.legende(r"Quand $[\mathrm{H_3O^+}]$ est divisée par 10, le pH augmente de 1.", wait=0)
        for v in [3, 4, 5, 6, 7]:
            self.play(tr.animate.set_value(v), run_time=0.7)
            self.wait(0.3)
        self.wait(1)
        self.efface()
        self.titre_haut("Exemple de calcul")
        self.derivation([(r"[\mathrm{H_3O^+}]=2{,}5\times10^{-4}\ \mathrm{mol\cdot L^{-1}}", "On connaît la concentration en ions oxonium."),
                         (r"\mathrm{pH}=-\log(2{,}5\times10^{-4})", "On applique la définition."),
                         (r"\mathrm{pH}\approx3{,}6", r"Solution acide : pH < 7.")])
        self.efface()
        self.titre_haut("Dilution d'un acide fort")
        self.derivation([(r"c\ \to\ \frac{c}{10}", "On dilue 10 fois une solution d'acide fort."),
                         (r"\mathrm{pH}\ \to\ \mathrm{pH}+1", r"$[\mathrm{H_3O^+}]$ est divisée par 10 : le pH augmente d'une unité.")])
        self.bilan([r"\mathrm{pH}=-\log\left(\frac{[\mathrm{H_3O^+}]}{c^\circ}\right)", r"[\mathrm{H_3O^+}]=c^\circ\times10^{-\mathrm{pH}}",
                    tx(r"pH < 7 : acide ; pH = 7 : neutre ; pH > 7 : basique (à 25 °C)")])
