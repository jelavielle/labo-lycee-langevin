from tb import *

VIDEOS = [("P117V1", "Rappels de maths : aires et conversions"),
          ("P117V2", "Rappels de 2de : masse volumique"),
          ("P117V3", "Un fluide à deux échelles : pression et température"),
          ("P117V4", "La loi de Mariotte"),
          ("P117V5", "La loi fondamentale de la statique des fluides")]
C = 17


class P117V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Aires et conversions"
    SPEC = [("c", [r"1\ \mathrm{cm^{2}}=10^{-4}\ \mathrm{m^{2}}", r"1\ \mathrm{L}=10^{-3}\ \mathrm{m^{3}}", r"1\ \mathrm{bar}=10^{5}\ \mathrm{Pa}"], {"size": 50, "align": ORIGIN}),
            ("l", "Pour une aire, le facteur de conversion est élevé au carré."), ("b", [r"1\ \mathrm{cm^2}=10^{-4}\ \mathrm{m^2}", r"1\ \mathrm{bar}=10^5\ \mathrm{Pa}"])]


class P117V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Masse volumique"
    SPEC = [("c", [r"\rho=\frac{m}{V}", tx(r"eau : $1\,000\ \mathrm{kg\cdot m^{-3}}$ ; air : $1{,}2\ \mathrm{kg\cdot m^{-3}}$")], {"size": 52, "align": ORIGIN}),
            ("b", [r"\rho=\frac mV"])]


class P117V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Pression et température"

    def gaz(self):
        box = Rectangle(width=5, height=3.2, color=WHITE).shift(LEFT * 2)
        self.play(Create(box))
        rng = np.random.default_rng(8)
        P = [Dot(radius=0.07, color=BLEU).move_to(box.get_center() + [rng.uniform(-2.3, 2.3), rng.uniform(-1.4, 1.4), 0]) for _ in range(30)]
        V = [rng.normal(size=2) * 1.8 for _ in P]
        for p, v in zip(P, V):
            def u(m, dt, v=v):
                m.shift([v[0] * dt, v[1] * dt, 0]); c = m.get_center() - box.get_center()
                if c[0] > 2.4: v[0] = -abs(v[0])
                if c[0] < -2.4: v[0] = abs(v[0])
                if c[1] > 1.5: v[1] = -abs(v[1])
                if c[1] < -1.5: v[1] = abs(v[1])
            p.add_updater(u)
        self.add(*P)
        t = VGroup(tx("Échelle microscopique : des molécules en mouvement désordonné", 30), tx("Échelle macroscopique : pression, température, volume", 30)).arrange(DOWN, buff=0.4, aligned_edge=LEFT).shift(RIGHT * 3.3)
        largeur(t, 6)
        self.play(FadeIn(t)); self.wait(3)
        self.legende("Les chocs des molécules sur les parois créent la pression ; leur agitation traduit la température.", wait=3)
        for p in P: p.clear_updaters()

    SPEC = [("t", "Deux échelles"), ("x", gaz),
            ("e",), ("t", "Force pressante"), ("c", [r"F=P\times S", tx("perpendiculaire à la paroi, du fluide vers la paroi")], {"size": 52, "align": ORIGIN}),
            ("b", [r"F=PS", tx("Pression : chocs des molécules ; température : agitation")])]


class P117V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La loi de Mariotte"
    SPEC = [("g", {"xr": [0, 4, 1], "yr": [0, 4, 1], "xl": "V", "yl": "P", "f": [(lambda v: 2 / v, BLEU, r"P\,V=\text{cste}")], "dom": [0.55, 4], "labx": 0.6,
                   "leg": "À température constante, pour une quantité de gaz fixée, le produit $P \\times V$ reste constant."}),
            ("e",), ("t", "Exemple"),
            ("d", [(r"P_1\,V_1=P_2\,V_2", "On comprime un gaz…"), (r"P_2=\frac{1{,}0\ \mathrm{bar}\times60\ \mathrm{mL}}{20\ \mathrm{mL}}=3{,}0\ \mathrm{bar}", "…volume divisé par 3, pression multipliée par 3.")]),
            ("b", [r"P_1V_1=P_2V_2", tx("Valable à température constante, quantité de gaz fixée")])]


class P117V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Statique des fluides"
    SPEC = [("t", "La pression augmente avec la profondeur"),
            ("c", [r"P_B-P_A=\rho\,g\,(z_A-z_B)"], {"size": 56, "align": ORIGIN}),
            ("l", "Fluide incompressible au repos, axe z orienté vers le haut."),
            ("d", [(r"\Delta P=1\,000\times9{,}81\times10\approx1{,}0\times10^{5}\ \mathrm{Pa}", "Dans l'eau, 10 m de profondeur ajoutent environ 1 bar.")]),
            ("b", [r"P_B-P_A=\rho g(z_A-z_B)", tx("Eau : +1 bar tous les 10 m")])]
