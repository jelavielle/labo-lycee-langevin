from tb import *

VIDEOS = [("P109V1", "Rappels de maths : fonctions sinusoïdales"),
          ("P109V2", "Rappels de 2de : le son, signal périodique"),
          ("P109V3", "Onde mécanique progressive et célérité"),
          ("P109V4", "Le retard"),
          ("P109V5", "Ondes périodiques : période et longueur d’onde")]
C = 9


class P109V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Fonctions sinusoïdales"
    SPEC = [("g", {"xr": [0, 4 * np.pi, 1], "yr": [-1.2, 1.2, 1], "xl": "t", "yl": "y", "f": [(np.sin, BLEU, r"y=A\sin(\omega t)")], "dom": [0, 4 * np.pi],
                   "leg": r"Une sinusoïde se répète avec la période $T = \dfrac{2\pi}{\omega}$ ; $A$ est l'amplitude."}),
            ("b", [r"y=A\sin(\omega t)", r"T=\frac{2\pi}{\omega}\qquad f=\frac1T"])]


class P109V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Le son, signal périodique"
    SPEC = [("t", "Période et fréquence"),
            ("c", [r"f=\frac{1}{T}", tx("Son audible : de 20 Hz à 20 kHz"), tx(r"Vitesse du son dans l'air : environ $340\ \mathrm{m\cdot s^{-1}}$")], {"size": 46, "align": ORIGIN}),
            ("b", [r"f=\frac1T", tx("20 Hz – 20 kHz")])]


class P109V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Onde mécanique progressive"

    def corde(self):
        ax = Axes(x_range=[0, 12, 1], y_range=[-1.5, 1.5, 1], x_length=11, y_length=2.5, axis_config={"color": GRIS, "include_ticks": False})
        self.play(Create(ax))
        t = ValueTracker(0)
        w = always_redraw(lambda: ax.plot(lambda x: 1.2 * np.exp(-((x - 1 - 2 * t.get_value()) / 0.6) ** 2), x_range=[0, 12], color=BLEU, stroke_width=5))
        p = always_redraw(lambda: Dot(ax.c2p(7, 1.2 * np.exp(-((7 - 1 - 2 * t.get_value()) / 0.6) ** 2)), color=JAUNE, radius=0.12))
        self.add(w, p)
        self.play(t.animate.set_value(5), run_time=5, rate_func=linear)
        self.legende("Le point jaune monte puis redescend : il ne se déplace pas avec l'onde. L'onde transporte de l'énergie, pas de matière.")

    SPEC = [("t", "Une perturbation qui se propage"), ("x", corde),
            ("c", [r"v=\frac{d}{\Delta t}", tx("La célérité dépend du milieu de propagation.")], {"top": DOWN * 1.8, "align": ORIGIN}),
            ("b", [tx("Onde mécanique : perturbation d'un milieu matériel"), tx("Transport d'énergie sans transport de matière"), r"v=\frac{d}{\Delta t}"])]


class P109V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Le retard"
    SPEC = [("t", "Deux points, un décalage"),
            ("d", [(r"\tau=\frac{d}{v}", r"Le point B reproduit le mouvement du point A avec un retard $\tau$."),
                   (r"d=1{,}7\ \mathrm{m},\ v=340\ \mathrm{m\cdot s^{-1}}\ \Rightarrow\ \tau=5{,}0\ \mathrm{ms}", "Exemple : deux micros écartés de 1,7 m.")]),
            ("l", "On mesure souvent le retard entre deux capteurs pour calculer une célérité."),
            ("b", [r"\tau=\frac{d}{v}"])]


class P109V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Ondes périodiques"

    def onde(self):
        ax = Axes(x_range=[0, 12, 1], y_range=[-1.5, 1.5, 1], x_length=11, y_length=2.6, axis_config={"color": GRIS, "include_ticks": False}).shift(UP * 0.3)
        self.play(Create(ax))
        t = ValueTracker(0)
        w = always_redraw(lambda: ax.plot(lambda x: np.sin(2 * np.pi * (x / 4 - t.get_value())), x_range=[0, 12], color=BLEU, stroke_width=5))
        self.add(w)
        lam = DoubleArrow(ax.c2p(1, 1.3), ax.c2p(5, 1.3), buff=0, color=JAUNE)
        self.play(GrowFromCenter(lam), Write(mt(r"\lambda", size=40, color=JAUNE).next_to(lam, UP, buff=0.1)))
        self.play(t.animate.set_value(2), run_time=5, rate_func=linear)
        self.legende(r"Double périodicité : dans le temps (période $T$) et dans l'espace (longueur d'onde $\lambda$).")

    SPEC = [("t", "Une onde sinusoïdale"), ("x", onde),
            ("c", [r"\lambda=v\,T=\frac{v}{f}"], {"top": DOWN * 1.6, "size": 56, "align": ORIGIN}),
            ("b", [r"\lambda=vT=\frac vf", tx(r"$\lambda$ : distance parcourue par l'onde pendant une période")])]
