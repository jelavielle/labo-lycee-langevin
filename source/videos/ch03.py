from tb import *

VIDEOS = [("C03V1", "Rappels de maths : dérivée et pente d’une tangente"),
          ("C03V2", "Rappels de 1re : tableau d’avancement et réactif limitant"),
          ("C03V3", "Le titrage et l’équivalence"),
          ("C03V4", "Titrage pH-métrique"),
          ("C03V5", "Titrage conductimétrique")]


def _ph(v, Va=20.0, Ca=0.06, Cb=0.1, pKa=4.8):
    Ka, Kw = 10 ** -pKa, 1e-14
    na, nb = Ca * Va / (Va + v), Cb * v / (Va + v)
    lo, hi = -14.0, 0.0
    for _ in range(60):
        m = (lo + hi) / 2; h = 10 ** m
        f = h + nb - Kw / h - na * Ka / (Ka + h)
        lo, hi = (m, hi) if f < 0 else (lo, m)
    return -(lo + hi) / 2


_VV = np.linspace(0, 24, 961)
_PH = np.array([_ph(v) for v in _VV])


def courbe_ph(v):
    return float(np.interp(v, _VV, _PH))


class C03V1(Lecon):
    CHAP, KICK, TITRE = 3, "Rappels de maths", "Dérivée et pente d'une tangente"

    def construct(self):
        self.ouverture()
        self.titre_haut("La tangente en un point")
        ax, lx, ly = self.axes([0, 6, 1], [0, 6, 1], xl=7, yl=4.4, xlab="x", ylab="f(x)", pos=UP * 0.1 + LEFT * 1.5)
        f = lambda x: 0.15 * x ** 2 + 0.5
        df = lambda x: 0.3 * x
        c = ax.plot(f, x_range=[0, 5.8], color=BLEU, stroke_width=5)
        self.play(Create(ax), Write(lx), Write(ly), Create(c))
        a = ValueTracker(1.0)
        tg = always_redraw(lambda: ax.plot(lambda x: f(a.get_value()) + df(a.get_value()) * (x - a.get_value()), x_range=[max(0, a.get_value() - 1.8), min(6, a.get_value() + 1.8)], color=JAUNE, stroke_width=4))
        p = always_redraw(lambda: Dot(ax.c2p(a.get_value(), f(a.get_value())), color=JAUNE))
        val = always_redraw(lambda: mt(r"f'(a)=%s" % nf(df(a.get_value()), 2), size=44, color=JAUNE).to_corner(UR, buff=1.2).shift(DOWN * 0.6))
        self.play(Create(tg), FadeIn(p), Write(val))
        self.legende(r"Le nombre dérivé $f'(a)$ est le \textbf{coefficient directeur de la tangente} en $a$.", wait=0)
        self.play(a.animate.set_value(5.0), run_time=4)
        self.legende("Plus la courbe monte vite, plus la dérivée est grande.")
        self.efface()
        self.titre_haut("Le point d'inflexion")
        ax, lx, ly = self.axes([0, 24, 4], [0, 14, 2], xl=8, yl=4.4, xlab="x", ylab="y", pos=UP * 0.1)
        c = ax.plot(courbe_ph, x_range=[0, 24], color=BLEU, stroke_width=5)
        self.play(Create(ax), Write(lx), Write(ly), Create(c))
        a = ValueTracker(4)
        h = 1e-3
        d = lambda x: (courbe_ph(x + h) - courbe_ph(x - h)) / (2 * h)
        tg = always_redraw(lambda: ax.plot(lambda x: courbe_ph(a.get_value()) + d(a.get_value()) * (x - a.get_value()), x_range=[max(0, a.get_value() - 1.2), min(24, a.get_value() + 1.2)], color=JAUNE, stroke_width=4))
        self.add(tg)
        self.play(a.animate.set_value(12), run_time=3)
        self.legende(r"Là où la courbe change de concavité, la pente est \textbf{maximale} : c'est le point d'inflexion.")
        self.play(a.animate.set_value(20), run_time=2)
        self.play(a.animate.set_value(12), run_time=1.5)
        self.legende(r"La dérivée y est maximale : on s'en servira pour repérer l'équivalence d'un titrage.")
        self.bilan([tx(r"$f'(a)$ = coefficient directeur de la tangente en $a$"), tx("Point d'inflexion : la dérivée passe par un maximum (ou un minimum)")])


class C03V2(Lecon):
    CHAP, KICK, TITRE = 3, "Rappels de 1re", "Tableau d'avancement et réactif limitant"

    def construct(self):
        self.ouverture()
        self.titre_haut("Un tableau d'avancement")
        eq = ce(r"2\,H2 + O2 -> 2\,H2O", 48).shift(UP * 1.8)
        self.play(Write(eq))
        T = Table([["5", "2", "0"], ["5 - 2x", "2 - x", "2x"], ["1", "0", "4"]],
                  row_labels=[tx("initial", 30), tx(r"en cours ($x$)", 30), tx(r"final ($x_{max}=2$)", 30)],
                  include_outer_lines=True, line_config={"stroke_color": GRIS},
                  element_to_mobject=lambda s: mt(s, size=36)).scale(0.8).next_to(eq, DOWN, buff=0.5)
        self.play(Create(T.get_horizontal_lines()), Create(T.get_vertical_lines()), run_time=1.2)
        self.play(Write(T.get_row_labels()))
        for r in range(1, 4):
            self.play(*[Write(T.get_entries((r, k))) for k in range(1, 4)], run_time=1)
            self.wait(0.6)
        self.legende(r"Quantités en mol. Les coefficients stœchiométriques multiplient $x$.")
        self.legende(r"$\ce{O2}$ est épuisé en premier : c'est le \textbf{réactif limitant}.")
        self.efface()
        self.titre_haut("Trouver le réactif limitant")
        self.derivation([(r"5-2x_{max}=0\ \Rightarrow\ x_{max}=2{,}5\ \mathrm{mol}", r"Si $\ce{H2}$ était limitant…"),
                         (r"2-x_{max}=0\ \Rightarrow\ x_{max}=2\ \mathrm{mol}", r"Si $\ce{O2}$ était limitant…"),
                         (r"x_{max}=2\ \mathrm{mol}", "On garde la plus petite valeur.")])
        self.efface()
        self.titre_haut("Mélange stœchiométrique")
        g = self.colonne([ce(r"a\,A + b\,B -> c\,C + d\,D", 46), mt(r"\frac{n_A}{a}=\frac{n_B}{b}", size=56, color=JAUNE)], align=ORIGIN)
        self.legende(r"Si les réactifs sont introduits dans ces proportions, ils sont \textbf{tous deux} épuisés.")
        self.legende("C'est exactement ce qui se passe à l'équivalence d'un titrage.")
        self.bilan([tx(r"Réactif limitant : celui qui donne le plus petit $x_{max}$"), mt(r"\text{stœchiométrie : }\frac{n_A}{a}=\frac{n_B}{b}")])


class C03V3(Lecon):
    CHAP, KICK, TITRE = 3, "Cours", "Le titrage et l'équivalence"
    QUESTION = "Comment connaître la concentration d'une espèce en la faisant réagir ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le montage")
        # burette
        bur = VGroup(Rectangle(width=0.35, height=3.6, color=WHITE), Line([0, -1.8, 0], [0, -2.2, 0], color=WHITE)).shift(UP * 1.0 + LEFT * 2)
        niv = ValueTracker(1.0)
        liq = always_redraw(lambda: Rectangle(width=0.31, height=3.5 * niv.get_value(), stroke_width=0, fill_color=TURQ, fill_opacity=0.7).move_to(bur[0].get_bottom() + UP * 3.5 * niv.get_value() / 2 + UP * 0.03))
        bech = VGroup(Line([-3, -1.6, 0], [-3, -3.2, 0]), Line([-3, -3.2, 0], [-1, -3.2, 0]), Line([-1, -3.2, 0], [-1, -1.6, 0])).set_color(WHITE)
        col = ValueTracker(0)
        sol = always_redraw(lambda: Rectangle(width=1.94, height=1.0, stroke_width=0, fill_opacity=0.6, fill_color=interpolate_color(ManimColor("#ffffff"), ManimColor(ROSE), col.get_value())).move_to([-2, -2.68, 0]))
        lt = tx(r"réactif titrant $c_B$ (connue)", 30, TURQ).next_to(bur, RIGHT, buff=0.4).shift(UP * 1)
        la = tx(r"réactif titré $c_A$ (inconnue), $V_A$", 30).next_to(bech, RIGHT, buff=0.4)
        for m in (bur, bech):
            m.shift(UP * 0.7)
        sol.clear_updaters(); liq.clear_updaters()
        sol = always_redraw(lambda: Rectangle(width=1.94, height=1.0, stroke_width=0, fill_opacity=0.6, fill_color=interpolate_color(ManimColor("#ffffff"), ManimColor(ROSE), col.get_value())).move_to([-2, -1.98, 0]))
        liq = always_redraw(lambda: Rectangle(width=0.31, height=3.5 * niv.get_value(), stroke_width=0, fill_color=TURQ, fill_opacity=0.7).move_to(bur[0].get_bottom() + UP * 3.5 * niv.get_value() / 2 + UP * 0.03))
        lt.next_to(bur, RIGHT, buff=0.4).shift(UP * 1); la.next_to(bech, RIGHT, buff=0.4)
        self.play(Create(bur), FadeIn(liq), Create(bech), FadeIn(sol))
        self.play(FadeIn(lt), FadeIn(la))
        self.legende("La réaction support du titrage doit être rapide, totale et unique.")
        self.legende("On verse le réactif titrant goutte à goutte…", wait=0)
        self.play(niv.animate.set_value(0.6), run_time=3)
        self.play(niv.animate.set_value(0.5), col.animate.set_value(1), run_time=1)
        self.legende(r"…jusqu'à l'\textbf{équivalence} : les réactifs ont été introduits dans les proportions stœchiométriques.")
        self.efface()
        self.titre_haut("La relation à l'équivalence")
        eq = ce(r"a\,A + b\,B -> c\,C + d\,D", 48).shift(UP * 1.6)
        self.play(Write(eq))
        self.derivation([(r"\frac{n_A}{a}=\frac{n_{B,E}}{b}", r"À l'équivalence, les deux réactifs sont épuisés."),
                         (r"\frac{c_A\,V_A}{a}=\frac{c_B\,V_E}{b}", r"$V_E$ : volume versé à l'équivalence."),
                         (r"c_A=\frac{a}{b}\,\frac{c_B\,V_E}{V_A}", r"On en déduit la concentration cherchée.")], pos=DOWN * 0.3)
        self.efface()
        self.titre_haut("Repérer l'équivalence par un changement de couleur")
        e2 = ce(r"I2 + 2\,S2O3^{2-} -> 2\,I- + S4O6^{2-}", 44).shift(UP * 1.6)
        self.play(Write(e2))
        avant = Rectangle(width=2.2, height=1.6, color=WHITE, fill_color="#8B4513", fill_opacity=0.8).shift(LEFT * 2.5 + DOWN * 0.6)
        apres = Rectangle(width=2.2, height=1.6, color=WHITE, fill_color="#ffffff", fill_opacity=0.08).shift(RIGHT * 2.5 + DOWN * 0.6)
        la1 = tx("avant l'équivalence", 30).next_to(avant, DOWN); la2 = tx("après l'équivalence", 30).next_to(apres, DOWN)
        self.play(FadeIn(avant), FadeIn(la1))
        self.play(TransformFromCopy(avant, apres), FadeIn(la2), run_time=1.5)
        self.legende(r"Le diiode (brun) est le réactif titré : la solution se décolore à l'équivalence.")
        self.legende(r"Si une espèce colorée disparaît ou apparaît, le changement de teinte signale l'équivalence.")
        self.legende(r"Sinon, on utilise un \textbf{indicateur coloré}, ou on suit le pH ou la conductivité.")
        self.bilan([tx("Équivalence : réactifs introduits dans les proportions stœchiométriques"), mt(r"\frac{c_A\,V_A}{a}=\frac{c_B\,V_E}{b}")])


class C03V4(Lecon):
    CHAP, KICK, TITRE = 3, "Cours", "Titrage pH-métrique"

    def construct(self):
        self.ouverture()
        self.titre_haut("La courbe pH = f(V)")
        ax, lx, ly = self.axes([0, 24, 4], [0, 14, 2], xl=8.5, yl=4.6, xlab=r"V\ (\mathrm{mL})", ylab=r"\mathrm{pH}", pos=UP * 0.1, nums=True)
        self.play(Create(ax), Write(lx), Write(ly))
        V = ValueTracker(0)
        c = always_redraw(lambda: ax.plot(courbe_ph, x_range=[0, max(V.get_value(), 0.01)], color=BLEU, stroke_width=5))
        self.add(c)
        self.legende("On relève le pH après chaque ajout de réactif titrant.", wait=0)
        self.play(V.animate.set_value(24), run_time=5, rate_func=linear)
        self.legende(r"Près de l'équivalence, le pH varie brusquement : c'est le \textbf{saut de pH}.")
        # méthode de la dérivée
        h = 1e-3
        d = lambda x: (courbe_ph(x + h) - courbe_ph(x - h)) / (2 * h)
        dc = ax.plot(lambda x: min(13.5, 2.0 * d(x)), x_range=[0.5, 24], color=JAUNE, stroke_width=4)
        ld = mt(r"\frac{\mathrm{d\,pH}}{\mathrm{d}V}", size=36, color=JAUNE).next_to(ax.c2p(14, 12), RIGHT)
        self.play(Create(dc), Write(ld), run_time=2)
        ve = DashedLine(ax.c2p(12, 0), ax.c2p(12, 13.5), color=ROUGE)
        lve = mt("V_E", size=40, color=ROUGE).next_to(ax.c2p(12, 0), DOWN, buff=0.55)
        self.play(Create(ve), Write(lve))
        self.legende(r"$V_E$ correspond au \textbf{maximum de la dérivée} : le point d'inflexion de la courbe.")
        self.play(FadeOut(dc), FadeOut(ld))
        pe = Dot(ax.c2p(12, courbe_ph(12)), color=ROUGE)
        lpe = mt(r"\mathrm{pH}_E", size=36, color=ROUGE).next_to(pe, RIGHT)
        self.play(FadeIn(pe), Write(lpe))
        self.legende("On peut aussi utiliser la méthode des tangentes parallèles.")
        self.efface()
        self.titre_haut("Choisir un indicateur coloré")
        ax, lx, ly = self.axes([0, 24, 4], [0, 14, 2], xl=7.5, yl=4.4, xlab=r"V", ylab=r"\mathrm{pH}", pos=UP * 0.1 + LEFT * 1.6)
        c = ax.plot(courbe_ph, x_range=[0, 24], color=BLEU, stroke_width=5)
        zone = Rectangle(width=ax.c2p(24, 0)[0] - ax.c2p(0, 0)[0], height=ax.c2p(0, 10)[1] - ax.c2p(0, 8.2)[1], stroke_width=0, fill_color=ROSE, fill_opacity=0.3).move_to(ax.c2p(12, 9.1))
        self.play(Create(ax), Write(lx), Write(ly), Create(c))
        self.play(FadeIn(zone))
        lz = tx(r"phénolphtaléine\\zone de virage 8,2 – 10", 30, ROSE).next_to(zone, RIGHT, buff=0.3)
        self.play(FadeIn(lz))
        self.legende(r"La zone de virage doit contenir le $\mathrm{pH}$ à l'équivalence.")
        self.bilan([tx("Équivalence : saut de pH"), tx(r"$V_E$ : maximum de $\dfrac{\mathrm{d\,pH}}{\mathrm{d}V}$ (point d'inflexion)"),
                    tx(r"Indicateur : zone de virage contenant $\mathrm{pH}_E$")])


class C03V5(Lecon):
    CHAP, KICK, TITRE = 3, "Cours", "Titrage conductimétrique"

    def construct(self):
        self.ouverture()
        self.titre_haut("Suivre la conductivité")
        eq = ce(r"H3O+ + Cl- + (Na+ + HO-) -> 2\,H2O + Na+ + Cl-", 40).shift(UP * 1.8)
        self.play(Write(eq))
        self.legende("Titrage de l'acide chlorhydrique par la soude.")
        ax, lx, ly = self.axes([0, 20, 4], [0, 10, 2], xl=8, yl=3.8, xlab="V", ylab=r"\sigma", pos=DOWN * 1.0)
        self.play(Create(ax), Write(lx), Write(ly))
        s = lambda v: 8 - 0.5 * v if v < 10 else 3 + 0.25 * (v - 10)
        V = ValueTracker(0)
        c = always_redraw(lambda: ax.plot(s, x_range=[0, max(V.get_value(), 0.01)], color=BLEU, stroke_width=5))
        self.add(c)
        self.play(V.animate.set_value(10), run_time=3, rate_func=linear)
        self.legende(r"Avant l'équivalence : les ions $\ce{H3O+}$, très conducteurs, sont remplacés par des ions $\ce{Na+}$ : $\sigma$ diminue.")
        self.wait(1)
        self.play(V.animate.set_value(20), run_time=3, rate_func=linear)
        self.legende(r"Après l'équivalence : on ajoute des ions $\ce{Na+}$ et $\ce{HO-}$ en excès : $\sigma$ augmente.")
        ve = DashedLine(ax.c2p(10, 0), ax.c2p(10, 3), color=ROUGE)
        lve = mt("V_E", size=40, color=ROUGE).next_to(ax.c2p(10, 0), DOWN)
        self.play(Create(ve), Write(lve))
        self.legende(r"L'équivalence est à l'\textbf{intersection des deux droites}.")
        self.bilan([tx("Conductimétrie : deux portions de droites"), tx(r"$V_E$ : abscisse du point d'intersection"),
                    tx(r"La pente dépend des conductivités molaires ioniques $\lambda_i$")])
