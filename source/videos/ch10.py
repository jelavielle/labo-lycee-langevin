from tb import *

VIDEOS = [("C10V1", "Rappels de maths : logarithme d’un produit et d’un quotient"),
          ("C10V2", "Rappels du chapitre 1 : couples acide/base et pH"),
          ("C10V3", "Constante d’acidité, acides forts et faibles"),
          ("C10V4", "Diagrammes de prédominance et de distribution"),
          ("C10V5", "Indicateurs colorés, acides α-aminés et solutions tampons")]


class C10V1(Lecon):
    CHAP, KICK, TITRE = 10, "Rappels de maths", "Logarithme d'un produit et d'un quotient"

    def construct(self):
        self.ouverture()
        self.titre_haut("Transformer un produit en somme")
        self.derivation([(r"K=\frac{x\,y}{z}", "On part d'un quotient…"),
                         (r"\log K=\log x+\log y-\log z", r"…le logarithme le transforme en somme et différence."),
                         (r"-\log K=-\log x-\log y+\log z", "On multiplie par $-1$ (comme pour passer de $K_A$ à $\\mathrm{p}K_A$).")])
        self.efface()
        self.titre_haut("Le signe d'un logarithme")
        ax, lx, ly = self.axes([0, 10, 1], [-2, 1.2, 1], xl=8, yl=4, xlab="x", ylab=r"\log x")
        c = ax.plot(lambda x: np.log10(x), x_range=[0.01, 10], color=BLEU, stroke_width=5)
        self.play(Create(ax), Write(lx), Write(ly), Create(c))
        p = Dot(ax.c2p(1, 0), color=JAUNE); self.play(FadeIn(p), Write(mt("1", size=34, color=JAUNE).next_to(p, DOWN)))
        self.legende(r"$\log x < 0$ si $x < 1$ ; $\log x = 0$ si $x = 1$ ; $\log x > 0$ si $x > 1$.")
        self.bilan([r"\log\frac{xy}{z}=\log x+\log y-\log z", tx(r"$\log x > 0 \iff x > 1$")])


class C10V2(Lecon):
    CHAP, KICK, TITRE = 10, "Rappels du chapitre 1", "Couples acide/base et pH"

    def construct(self):
        self.ouverture()
        self.titre_haut("Ce qu'il faut avoir en tête")
        self.colonne([mt(r"\mathrm{AH}=\mathrm{A^-}+\mathrm{H^+}", size=48), mt(r"\mathrm{pH}=-\log\frac{[\mathrm{H_3O^+}]}{c^\circ}", size=48),
                      ce(r"AH + H2O <=> A- + H3O+", 48)], align=ORIGIN)
        self.legende(r"Un acide réagit avec l'eau : la réaction n'est pas toujours totale.")
        self.bilan([tx("Acide : cède $\\mathrm{H^+}$ ; base : capte $\\mathrm{H^+}$"), r"[\mathrm{H_3O^+}]=c^\circ\,10^{-\mathrm{pH}}"])


class C10V3(Lecon):
    CHAP, KICK, TITRE = 10, "Cours", "Constante d'acidité, acides forts et faibles"
    QUESTION = "Tous les acides réagissent-ils de la même façon avec l'eau ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("La constante d'acidité")
        e = ce(r"AH_{(aq)} + H2O_{(l)} <=> A^-_{(aq)} + H3O^+_{(aq)}", 44).shift(UP * 1.8)
        self.play(Write(e))
        Ka = mt(r"K_A=\frac{[\mathrm{A^-}]_{eq}\,[\mathrm{H_3O^+}]_{eq}}{[\mathrm{AH}]_{eq}\,c^\circ}", size=56)
        self.play(Write(Ka), run_time=2)
        pK = mt(r"\mathrm{p}K_A=-\log K_A", size=52, color=JAUNE).next_to(Ka, DOWN, buff=0.7)
        self.play(Write(pK))
        self.legende(r"Plus $K_A$ est grand (plus $\mathrm{p}K_A$ est petit), plus l'acide est \textbf{fort}.")
        self.efface()
        self.titre_haut("Acide fort, acide faible")
        def barres(x, fr_, lab):
            tot = 2.6
            a = Rectangle(width=1.0, height=tot * (1 - fr_) + 1e-3, stroke_width=0, fill_color=ROUGE, fill_opacity=0.8)
            b = Rectangle(width=1.0, height=tot * fr_ + 1e-3, stroke_width=0, fill_color=BLEU, fill_opacity=0.8)
            g = VGroup(a, b).arrange(UP, buff=0).move_to([x, -0.3, 0]).align_to(DOWN * 1.6, DOWN)
            return VGroup(g, tx(lab, 30).next_to(g, DOWN))
        f = barres(-3, 1.0, "acide fort"); w = barres(3, 0.08, "acide faible")
        lg = VGroup(tx(r"$\mathrm{AH}$ restant", 28, ROUGE), tx(r"$\mathrm{A^-}$ formé", 28, BLEU)).arrange(DOWN, aligned_edge=LEFT).to_edge(RIGHT).shift(UP * 1.5)
        self.play(FadeIn(f), FadeIn(w), FadeIn(lg))
        self.legende(r"Un acide fort réagit \textbf{totalement} avec l'eau : $\mathrm{pH} = -\log(c/c^\circ)$.")
        self.legende(r"Un acide faible réagit \textbf{partiellement} : taux d'avancement final $\tau = \dfrac{x_f}{x_{max}} < 1$.")
        self.efface()
        self.titre_haut("L'autoprotolyse de l'eau")
        self.colonne([ce(r"2\,H2O <=> H3O+ + HO-", 48), mt(r"K_e=[\mathrm{H_3O^+}][\mathrm{HO^-}]=10^{-14}\ \text{à }25\,^\circ\mathrm{C}", size=46),
                      mt(r"\mathrm{p}K_e=14", size=46, color=JAUNE)], align=ORIGIN)
        self.legende(r"Pour une base forte de concentration $c$ : $[\mathrm{HO^-}] = c$, donc $\mathrm{pH} = 14 + \log(c/c^\circ)$.")
        self.bilan([r"K_A=\frac{[\mathrm{A^-}][\mathrm{H_3O^+}]}{[\mathrm{AH}]\,c^\circ}\qquad\mathrm{p}K_A=-\log K_A", tx(r"Acide fort : réaction totale ; acide faible : $\tau < 1$"), r"K_e=10^{-14}\ (25\,^\circ\mathrm{C})"])


class C10V4(Lecon):
    CHAP, KICK, TITRE = 10, "Cours", "Diagrammes de prédominance et de distribution"

    def construct(self):
        self.ouverture()
        self.titre_haut("La relation de Henderson")
        self.derivation([(r"K_A=\frac{[\mathrm{A^-}][\mathrm{H_3O^+}]}{[\mathrm{AH}]}", r"Définition de $K_A$ (concentrations divisées par $c^\circ$)."),
                         (r"\log K_A=\log[\mathrm{H_3O^+}]+\log\frac{[\mathrm{A^-}]}{[\mathrm{AH}]}", "On prend le logarithme."),
                         (r"\mathrm{pH}=\mathrm{p}K_A+\log\frac{[\mathrm{A^-}]}{[\mathrm{AH}]}", r"On réarrange avec $\mathrm{pH} = -\log[\mathrm{H_3O^+}]$.")], size=50)
        self.efface()
        self.titre_haut("Le diagramme de prédominance")
        nl = NumberLine(x_range=[0, 14, 1], length=11, color=GRIS).shift(UP * 0.3)
        pk = 4.8
        z1 = Rectangle(width=nl.n2p(pk)[0] - nl.n2p(0)[0], height=0.6, stroke_width=0, fill_color=ROUGE, fill_opacity=0.5).next_to(nl.n2p(0), RIGHT, buff=0).shift(UP * 0.0)
        z2 = Rectangle(width=nl.n2p(14)[0] - nl.n2p(pk)[0], height=0.6, stroke_width=0, fill_color=BLEU, fill_opacity=0.5).next_to(nl.n2p(pk), RIGHT, buff=0)
        self.play(Create(nl)); self.play(FadeIn(z1), FadeIn(z2))
        l1 = mt(r"\mathrm{AH}\ \text{prédomine}", size=36, color=ROUGE).move_to(z1).shift(UP * 0.8)
        l2 = mt(r"\mathrm{A^-}\ \text{prédomine}", size=36, color=BLEU).move_to(z2).shift(UP * 0.8)
        lp = mt(r"\mathrm{p}K_A", size=36, color=JAUNE).next_to(nl.n2p(pk), DOWN, buff=0.4)
        self.play(Write(l1), Write(l2), Write(lp))
        self.legende(r"Si $\mathrm{pH} < \mathrm{p}K_A$, $\log\frac{[\mathrm{A^-}]}{[\mathrm{AH}]} < 0$ : la forme acide prédomine.")
        self.efface()
        self.titre_haut("Le diagramme de distribution")
        ax, lx, ly = self.axes([0, 14, 2], [0, 100, 25], xl=8.5, yl=4, xlab=r"\mathrm{pH}", ylab=r"\%", nums=True)
        self.play(Create(ax), Write(lx), Write(ly))
        fa = lambda p: 100 / (1 + 10 ** (p - pk))
        a = ax.plot(fa, x_range=[0, 14], color=ROUGE, stroke_width=5); b = ax.plot(lambda p: 100 - fa(p), x_range=[0, 14], color=BLEU, stroke_width=5)
        self.play(Create(a), Create(b), run_time=2)
        self.play(Write(mt(r"\mathrm{AH}", size=34, color=ROUGE).next_to(ax.c2p(1.5, 100), DOWN)), Write(mt(r"\mathrm{A^-}", size=34, color=BLEU).next_to(ax.c2p(12, 100), DOWN)))
        v = DashedLine(ax.c2p(pk, 0), ax.c2p(pk, 50), color=JAUNE); self.play(Create(v))
        self.legende(r"Les courbes se croisent à 50 \% : à $\mathrm{pH} = \mathrm{p}K_A$, $[\mathrm{AH}] = [\mathrm{A^-}]$.")
        self.bilan([r"\mathrm{pH}=\mathrm{p}K_A+\log\frac{[\mathrm{A^-}]}{[\mathrm{AH}]}", tx(r"$\mathrm{pH} < \mathrm{p}K_A$ : AH prédomine ; $\mathrm{pH} > \mathrm{p}K_A$ : $\mathrm{A^-}$ prédomine")])


class C10V5(Lecon):
    CHAP, KICK, TITRE = 10, "Cours", "Indicateurs, acides α-aminés et tampons"

    def construct(self):
        self.ouverture()
        self.titre_haut("Les indicateurs colorés")
        nl = NumberLine(x_range=[0, 14, 1], length=11, color=GRIS).shift(UP * 0.3)
        self.play(Create(nl))
        pk = 7.1
        z1 = Rectangle(width=nl.n2p(6.0)[0] - nl.n2p(0)[0], height=0.6, stroke_width=0, fill_color="#e6d200", fill_opacity=0.8).next_to(nl.n2p(0), RIGHT, buff=0)
        zv = Rectangle(width=nl.n2p(7.6)[0] - nl.n2p(6.0)[0], height=0.6, stroke_width=0, fill_color="#5aa05a", fill_opacity=0.8).next_to(nl.n2p(6.0), RIGHT, buff=0)
        z2 = Rectangle(width=nl.n2p(14)[0] - nl.n2p(7.6)[0], height=0.6, stroke_width=0, fill_color="#2a5bd7", fill_opacity=0.8).next_to(nl.n2p(7.6), RIGHT, buff=0)
        self.play(FadeIn(z1), FadeIn(zv), FadeIn(z2))
        self.play(Write(tx("bleu de bromothymol : zone de virage 6,0 – 7,6", 32).next_to(nl, DOWN, buff=0.6)))
        self.legende(r"Un indicateur est un couple acide/base dont les deux formes ont des couleurs différentes. Zone de virage : $\mathrm{p}K_i \pm 1$ environ.")
        self.efface()
        self.titre_haut("Les acides α-aminés")
        self.colonne([mt(r"\mathrm{H_3N^+\!-\!CHR\!-\!COOH}\ \ \longrightarrow\ \ \mathrm{H_3N^+\!-\!CHR\!-\!COO^-}\ \ \longrightarrow\ \ \mathrm{H_2N\!-\!CHR\!-\!COO^-}", size=38),
                      tx(r"\qquad pH faible \qquad\qquad\qquad zwitterion \qquad\qquad\qquad pH élevé", 30)], align=ORIGIN)
        self.legende(r"Ils portent deux groupes acido-basiques : deux $\mathrm{p}K_A$. La forme centrale (amphion) prédomine entre les deux.")
        self.efface()
        self.titre_haut("Les solutions tampons")
        ax, lx, ly = self.axes([0, 10, 2], [0, 14, 2], xl=8, yl=4, xlab=r"V_{\text{ajouté}}", ylab=r"\mathrm{pH}")
        self.play(Create(ax), Write(lx), Write(ly))
        eau = ax.plot(lambda v: 7 + 5.5 * np.tanh(0.8 * v), x_range=[0, 10], color=GRIS, stroke_width=4)
        tam = ax.plot(lambda v: 4.8 + 0.08 * v, x_range=[0, 10], color=TURQ, stroke_width=5)
        self.play(Create(eau), Write(tx("eau pure", 28, GRIS).next_to(ax.c2p(6, 12.4), UP)))
        self.play(Create(tam), Write(tx("solution tampon", 28, TURQ).next_to(ax.c2p(6, 5.3), UP)))
        self.legende(r"Mélange d'un acide faible et de sa base conjuguée en quantités proches : le pH varie très peu (pH $\approx$ p$K_A$).")
        self.legende("Le sang est une solution tampon : son pH reste proche de 7,4.")
        self.bilan([tx(r"Indicateur coloré : zone de virage autour de $\mathrm{p}K_i$"), tx(r"Acide $\alpha$-aminé : deux $\mathrm{p}K_A$, forme amphion au milieu"), tx("Tampon : le pH varie peu par ajout modéré d'acide, de base ou d'eau")])
