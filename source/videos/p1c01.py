from tb import *

VIDEOS = [("P101V1", "Rappels de maths : puissances de 10 et écriture scientifique"),
          ("P101V2", "Rappels de 2de : la mole et la masse molaire"),
          ("P101V3", "Quantité de matière d’un solide, d’un liquide, d’un gaz"),
          ("P101V4", "Concentration et dissolution")]
C = 1


class P101V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Puissances de 10 et écriture scientifique"
    SPEC = [("t", "L'écriture scientifique"),
            ("d", [(r"0{,}000\,45", "Un nombre très petit…"), (r"4{,}5\times10^{-4}", r"…s'écrit $a \times 10^{n}$ avec $1 \leq a < 10$.")]),
            ("e",), ("t", "Calculer avec des puissances de 10"),
            ("c", [r"10^{a}\times10^{b}=10^{a+b}", r"\frac{10^{a}}{10^{b}}=10^{a-b}", r"(10^{a})^{b}=10^{ab}"], {"size": 50}),
            ("l", r"Exemple : $\dfrac{6{,}0\times10^{23}}{2{,}0\times10^{20}} = 3{,}0\times10^{3}$."),
            ("b", [r"a\times10^{n},\ 1\leq a<10", r"10^{a}\times10^{b}=10^{a+b}", r"\frac{10^a}{10^b}=10^{a-b}"])]


class P101V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "La mole et la masse molaire"

    def paquets(self):
        g = VGroup(*[VGroup(*[Dot(radius=0.05, color=BLEU) for _ in range(12)]).arrange_in_grid(3, 4, buff=0.08) for _ in range(6)]).arrange(RIGHT, buff=0.5)
        self.play(LaggedStart(*[FadeIn(x) for x in g], lag_ratio=0.2))
        self.legende(r"Comme une douzaine, la mole est un \textbf{paquet} : $N_A = 6{,}02\times10^{23}$ entités.")
        self.play(FadeOut(g))

    SPEC = [("t", "Compter par paquets"), ("x", paquets),
            ("c", [r"n=\frac{N}{N_A}", r"M(\mathrm{H_2O})=2\times1{,}0+16{,}0=18{,}0\ \mathrm{g\cdot mol^{-1}}"], {"size": 48, "align": ORIGIN}),
            ("l", "La masse molaire d'une molécule est la somme des masses molaires atomiques."),
            ("b", [r"N_A=6{,}02\times10^{23}\ \mathrm{mol^{-1}}", r"n=\frac{N}{N_A}", tx("$M$ : somme des masses molaires atomiques")])]


class P101V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Quantité de matière"
    QUESTION = "Combien de molécules dans un verre d'eau ?"
    SPEC = [("t", "Un solide ou un liquide pur"),
            ("d", [(r"n=\frac{m}{M}", r"Masse en grammes, masse molaire en $\mathrm{g\cdot mol^{-1}}$."),
                   (r"m=\rho\times V", r"Pour un liquide : on passe par la masse volumique $\rho$."),
                   (r"n=\frac{\rho\,V}{M}", "On combine les deux relations.")]),
            ("e",), ("t", "Exemple : un verre d'eau"),
            ("d", [(r"n=\frac{1{,}0\ \mathrm{g\cdot mL^{-1}}\times200\ \mathrm{mL}}{18{,}0\ \mathrm{g\cdot mol^{-1}}}", "200 mL d'eau."),
                   (r"n\approx11\ \mathrm{mol}", "Environ 11 mol…"),
                   (r"N=n\,N_A\approx6{,}7\times10^{24}", "…soit près de sept millions de milliards de milliards de molécules.")]),
            ("e",), ("t", "Un gaz"),
            ("d", [(r"n=\frac{V}{V_m}", r"$V_m$ : volume molaire, le même pour tous les gaz à $T$ et $P$ données."),
                   (r"V_m\approx24{,}0\ \mathrm{L\cdot mol^{-1}}\ \text{à }20\,^\circ\mathrm{C},\ 1\ \mathrm{bar}", "Valeur usuelle.")]),
            ("b", [r"n=\frac{m}{M}", r"n=\frac{\rho V}{M}", r"n=\frac{V}{V_m}"])]


class P101V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Concentration et dissolution"
    SPEC = [("t", "Concentration en quantité de matière"),
            ("c", [r"c=\frac{n}{V}\quad(\mathrm{mol\cdot L^{-1}})", r"c_m=\frac{m}{V}=c\times M"], {"size": 52, "align": ORIGIN}),
            ("e",), ("t", "Dissoudre un solide ionique"),
            ("c", [ce(r"NaCl_{(s)} -> Na^+_{(aq)} + Cl^-_{(aq)}", 48), ce(r"CuCl2_{(s)} -> Cu^{2+}_{(aq)} + 2\,Cl^-_{(aq)}", 48)], {"align": ORIGIN}),
            ("l", r"Pour $\ce{CuCl2}$ apporté à la concentration $c$ : $[\mathrm{Cu^{2+}}] = c$ et $[\mathrm{Cl^-}] = 2c$."),
            ("e",), ("t", "Préparer une solution par dissolution"),
            ("d", [(r"m=c\times V\times M", "Masse de soluté à peser."),
                   (r"m=0{,}10\times0{,}100\times58{,}5\approx0{,}59\ \mathrm{g}", r"100 mL de solution de NaCl à $0{,}10\ \mathrm{mol\cdot L^{-1}}$.")]),
            ("l", "On pèse, on dissout dans une fiole jaugée à moitié remplie, on complète jusqu'au trait de jauge, on agite."),
            ("b", [r"c=\frac{n}{V}", r"[\text{ion}]=\text{coefficient}\times c", r"m=c\,V\,M"])]
