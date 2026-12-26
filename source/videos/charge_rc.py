from manim import *
import numpy as np

# Style 3Blue1Brown : fond sombre, bleu / jaune / turquoise
config.background_color = "#0e1117"
BLEU = "#58C4DD"
JAUNE = "#FFFF00"
TURQ = "#5CD0B3"
ROUGE = "#FC6255"
GRIS = "#888888"

E_VAL = 1.0  # tension en unités du graphe


def fr(t, size=34, color=WHITE, **k):
    return Text(t, font="DejaVu Sans", font_size=size, color=color, **k)


class ChargeRC(Scene):
    def construct(self):
        # ---------- 1. La question ----------
        titre = fr("Charger un condensateur", 52)
        q = fr("Pourquoi la charge ralentit-elle ?", 34, BLEU).next_to(titre, DOWN, buff=0.5)
        self.play(Write(titre), run_time=1.5)
        self.play(FadeIn(q, shift=UP * 0.3))
        self.wait(1.5)
        self.play(FadeOut(titre), FadeOut(q))

        # ---------- 2. Le circuit ----------
        A, B, Cc, D = LEFT * 4.5 + UP * 1.8, RIGHT * 0.5 + UP * 1.8, RIGHT * 0.5 + DOWN * 1.8, LEFT * 4.5 + DOWN * 1.8
        # générateur (côté gauche)
        g1 = Line(D, LEFT * 4.5 + DOWN * 0.25)
        g2 = Line(LEFT * 4.5 + UP * 0.25, A)
        plaque_long = Line(LEFT * 5.0 + UP * 0.25, LEFT * 4.0 + UP * 0.25, stroke_width=5)
        plaque_court = Line(LEFT * 4.75 + DOWN * 0.25, LEFT * 4.25 + DOWN * 0.25, stroke_width=8)
        lab_E = MathTex("E", color=JAUNE).next_to(plaque_long, LEFT, buff=0.35)
        # résistance (haut)
        r_rect = Rectangle(width=1.4, height=0.45, color=WHITE).move_to(LEFT * 2.0 + UP * 1.8)
        h1 = Line(A, r_rect.get_left())
        h2 = Line(r_rect.get_right(), B)
        lab_R = MathTex("R").next_to(r_rect, UP, buff=0.2)
        # condensateur (droite)
        d1 = Line(B, RIGHT * 0.5 + UP * 0.18)
        d2 = Line(RIGHT * 0.5 + DOWN * 0.18, Cc)
        armA = Line(RIGHT * 0.0 + UP * 0.18, RIGHT * 1.0 + UP * 0.18, stroke_width=6, color=BLEU)
        armB = Line(RIGHT * 0.0 + DOWN * 0.18, RIGHT * 1.0 + DOWN * 0.18, stroke_width=6, color=BLEU)
        lab_C = MathTex("C", color=BLEU).next_to(armA, RIGHT, buff=0.35).shift(DOWN * 0.18)
        bas = Line(Cc, D)
        circuit = VGroup(g1, g2, plaque_long, plaque_court, h1, r_rect, h2, d1, d2, armA, armB, bas)
        self.play(Create(circuit), run_time=2.5)
        self.play(Write(lab_E), Write(lab_R), Write(lab_C))

        # chemin des charges : générateur -> R -> armature du haut ; armature du bas -> générateur
        trajet = VMobject().set_points_as_corners([LEFT * 4.5 + UP * 0.25, A, B, RIGHT * 0.5 + UP * 0.18])
        retour = VMobject().set_points_as_corners([RIGHT * 0.5 + DOWN * 0.18, Cc, D, LEFT * 4.5 + DOWN * 0.25])

        t = ValueTracker(0.0)  # temps en unités de tau
        uc = lambda: E_VAL * (1 - np.exp(-t.get_value()))

        # charges qui circulent : la vitesse est proportionnelle au courant i = (E - uC)/R
        phase = ValueTracker(0.0)
        N = 10
        points = VGroup(*[Dot(radius=0.07, color=JAUNE) for _ in range(N)])
        points_r = VGroup(*[Dot(radius=0.07, color=JAUNE) for _ in range(N)])

        def place(grp, chemin):
            def f(m):
                for k, d in enumerate(m):
                    a = (phase.get_value() + k / N) % 1
                    d.move_to(chemin.point_from_proportion(a))
                    d.set_opacity(0.25 + 0.75 * (1 - uc()))
            return f
        points.add_updater(place(points, trajet))
        points_r.add_updater(place(points_r, retour))

        # signes + et - qui s'accumulent sur les armatures
        plus = VGroup(*[MathTex("+", color=ROUGE, font_size=26).move_to(RIGHT * (0.12 + 0.19 * k) + UP * 0.48) for k in range(6)])
        moins = VGroup(*[MathTex("-", color=ROUGE, font_size=26).move_to(RIGHT * (0.12 + 0.19 * k) + DOWN * 0.5) for k in range(6)])
        def signes(m):
            n = int(round(6 * uc()))
            for k, s in enumerate(m):
                s.set_opacity(1 if k < n else 0)
        plus.add_updater(signes)
        moins.add_updater(signes)

        # jauges : uR + uC = E
        base = RIGHT * 3.0 + DOWN * 1.8
        H = 3.6
        cadre = Rectangle(width=0.7, height=H, color=GRIS).move_to(base + UP * H / 2)
        jC = always_redraw(lambda: Rectangle(width=0.7, height=max(1e-3, H * uc()), stroke_width=0,
                                              fill_color=BLEU, fill_opacity=0.85).move_to(base + UP * H * uc() / 2))
        jR = always_redraw(lambda: Rectangle(width=0.7, height=max(1e-3, H * (1 - uc())), stroke_width=0,
                                              fill_color=JAUNE, fill_opacity=0.85).move_to(base + UP * (H * uc() + H * (1 - uc()) / 2)))
        lab_uc = always_redraw(lambda: MathTex("u_C", color=BLEU, font_size=36).next_to(base + UP * H * uc() / 2, RIGHT, buff=0.55))
        lab_ur = always_redraw(lambda: MathTex("u_R", color=JAUNE, font_size=36).next_to(base + UP * (H * uc() + H * (1 - uc()) / 2), RIGHT, buff=0.55))
        lab_Eg = MathTex("E", color=JAUNE, font_size=36).next_to(cadre, UP, buff=0.15)
        loi = MathTex("u_R", "+", "u_C", "=", "E").set_color_by_tex("u_R", JAUNE).set_color_by_tex("u_C", BLEU).to_edge(UP, buff=0.35).shift(RIGHT * 3.2)

        self.add(points, points_r, plus, moins)
        self.play(FadeIn(cadre), FadeIn(lab_Eg), Write(loi))
        self.add(jC, jR, lab_uc, lab_ur)

        # interrupteur fermé : le temps avance, les charges ralentissent
        vitesse = lambda m, dt: phase.increment_value(dt * 0.9 * (1 - uc()))
        horloge = Mobject()
        horloge.add_updater(vitesse)
        self.add(horloge)
        msg = Tex(r"Au début, $u_C = 0$ : toute la tension est aux bornes de $R$.", font_size=34).to_edge(DOWN, buff=0.35)
        self.play(FadeIn(msg))
        self.play(t.animate.set_value(1.2), run_time=4, rate_func=linear)
        msg2 = Tex(r"Plus le condensateur se charge, plus $u_R$ diminue\ldots{} donc le courant aussi.", font_size=34).to_edge(DOWN, buff=0.35)
        self.play(ReplacementTransform(msg, msg2))
        self.play(t.animate.set_value(4.5), run_time=6, rate_func=linear)
        self.wait(0.5)

        # ---------- 3. L'équation ----------
        eq1 = MathTex(r"i = \frac{u_R}{R} = \frac{E - u_C}{R}").to_edge(UP, buff=0.35).shift(RIGHT * 3.2)
        eq1.set_color_by_tex("u_C", BLEU)
        self.play(ReplacementTransform(loi, eq1))
        self.wait(1.5)
        horloge.clear_updaters()
        points.clear_updaters(); points_r.clear_updaters(); plus.clear_updaters(); moins.clear_updaters()
        tout = VGroup(circuit, lab_E, lab_R, lab_C, points, points_r, plus, moins, cadre, lab_Eg, msg2)
        self.play(FadeOut(tout), FadeOut(jC), FadeOut(jR), FadeOut(lab_uc), FadeOut(lab_ur), eq1.animate.move_to(UP * 2.6))

        eq2 = MathTex(r"i = C\,\frac{\mathrm{d}u_C}{\mathrm{d}t}").next_to(eq1, DOWN, buff=0.45)
        self.play(Write(eq2))
        eq3 = MathTex(r"RC\,\frac{\mathrm{d}u_C}{\mathrm{d}t} + u_C = E").next_to(eq2, DOWN, buff=0.6)
        self.play(TransformFromCopy(VGroup(eq1, eq2), eq3), run_time=1.5)
        boite = SurroundingRectangle(eq3, color=JAUNE, buff=0.2)
        self.play(Create(boite))
        tau = MathTex(r"\tau = RC", color=TURQ).next_to(boite, DOWN, buff=0.5)
        self.play(Write(tau))
        sol = MathTex(r"u_C(t) = E\left(1 - e^{-t/\tau}\right)", color=BLEU).next_to(tau, DOWN, buff=0.5)
        self.play(Write(sol), run_time=1.5)
        self.wait(1.5)
        self.play(FadeOut(VGroup(eq1, eq2, eq3, boite, tau)), sol.animate.scale(0.8).to_corner(UR, buff=0.4))

        # ---------- 4. La courbe ----------
        ax = Axes(x_range=[0, 5.2, 1], y_range=[0, 1.15, 0.5], x_length=9, y_length=4.6,
                  axis_config={"color": GRIS, "include_ticks": False}).shift(DOWN * 0.6 + LEFT * 0.6)
        xl = MathTex("t", font_size=34).next_to(ax.x_axis, RIGHT)
        yl = MathTex("u_C", font_size=34, color=BLEU).next_to(ax.y_axis, UP)
        ligneE = DashedLine(ax.c2p(0, 1), ax.c2p(5.2, 1), color=JAUNE)
        lE = MathTex("E", color=JAUNE, font_size=34).next_to(ax.c2p(0, 1), LEFT)
        self.play(Create(ax), Write(xl), Write(yl), Create(ligneE), Write(lE))

        T = ValueTracker(0.0)
        courbe = always_redraw(lambda: ax.plot(lambda x: 1 - np.exp(-x), x_range=[0, max(T.get_value(), 1e-3)], color=BLEU, stroke_width=5))
        pt = always_redraw(lambda: Dot(ax.c2p(T.get_value(), 1 - np.exp(-T.get_value())), color=BLEU, radius=0.08))
        self.add(courbe, pt)
        self.play(T.animate.set_value(5.2), run_time=4, rate_func=linear)

        # tangente à l'origine
        tang = Line(ax.c2p(0, 0), ax.c2p(1.15, 1.15), color=TURQ, stroke_width=4)
        txt_t = fr("tangente à l'origine", 24, TURQ).next_to(ax.c2p(1.15, 1.15), RIGHT, buff=0.15)
        self.play(Create(tang), FadeIn(txt_t))
        v_tau = DashedLine(ax.c2p(1, 1), ax.c2p(1, 0), color=TURQ)
        l_tau = MathTex(r"\tau", color=TURQ, font_size=38).next_to(ax.c2p(1, 0), DOWN)
        self.play(Create(v_tau), Write(l_tau))
        self.wait(1)

        # 63 %
        h63 = DashedLine(ax.c2p(0, 0.632), ax.c2p(1, 0.632), color=JAUNE)
        l63 = MathTex(r"0{,}63\,E", color=JAUNE, font_size=32).next_to(ax.c2p(0, 0.632), LEFT)
        rond = Circle(radius=0.14, color=JAUNE).move_to(ax.c2p(1, 0.632))
        self.play(Create(h63), Write(l63), Create(rond))
        calc = MathTex(r"u_C(\tau) = E\,(1 - e^{-1}) \approx 0{,}63\,E", font_size=34).to_edge(DOWN, buff=0.3)
        self.play(Write(calc))
        self.wait(1.5)

        # 5 tau
        v5 = DashedLine(ax.c2p(5, 1), ax.c2p(5, 0), color=GRIS)
        l5 = MathTex(r"5\tau", font_size=34).next_to(ax.c2p(5, 0), DOWN)
        calc5 = Tex(r"À $t = 5\tau$, le condensateur est chargé à plus de 99~\%.", font_size=34).to_edge(DOWN, buff=0.35)
        self.play(Create(v5), Write(l5), ReplacementTransform(calc, calc5))
        self.wait(2)

        # ---------- 5. Conclusion ----------
        self.play(*[FadeOut(m) for m in self.mobjects])
        fin1 = MathTex(r"\tau = RC", color=TURQ, font_size=72)
        fin2 = fr("Plus R ou C est grand, plus la charge est lente.", 30).next_to(fin1, DOWN, buff=0.6)
        self.play(Write(fin1))
        self.play(FadeIn(fin2, shift=UP * 0.2))
        self.wait(2.5)
