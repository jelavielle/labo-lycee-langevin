from tb import *

VIDEOS = [("C12V1", "Rappels de maths : pourcentages et rapports"),
          ("C12V2", "Rappels de 1re : formules des molécules organiques"),
          ("C12V3", "Groupes caractéristiques et nomenclature"),
          ("C12V4", "Modifier une molécule : catégories de réactions et polymères"),
          ("C12V5", "Optimiser une synthèse : vitesse et rendement")]


class C12V1(Lecon):
    CHAP, KICK, TITRE = 12, "Rappels de maths", "Pourcentages et rapports"

    def construct(self):
        self.ouverture()
        self.titre_haut("Calculer un pourcentage")
        self.derivation([(r"p=\frac{\text{partie}}{\text{total}}\times100", "Un pourcentage compare une partie au total."),
                         (r"\frac{3{,}6}{4{,}8}\times100=75\ \%", "Exemple : 3,6 g obtenus sur 4,8 g possibles.")])
        self.efface()
        self.titre_haut("Visualiser")
        full = Rectangle(width=8, height=0.8, color=WHITE)
        part = Rectangle(width=6, height=0.8, stroke_width=0, fill_color=TURQ, fill_opacity=0.8).align_to(full, LEFT)
        self.play(Create(full)); self.play(GrowFromEdge(part, LEFT), run_time=1.5)
        self.play(Write(mt(r"75\ \%", size=50, color=TURQ).next_to(full, DOWN, buff=0.4)))
        self.legende("Un rapport est toujours compris entre 0 et 1 (entre 0 et 100 %) quand la partie est incluse dans le total.")
        self.bilan([r"p=\frac{\text{partie}}{\text{total}}\times100"])


class C12V2(Lecon):
    CHAP, KICK, TITRE = 12, "Rappels de 1re", "Formules des molécules organiques"

    def construct(self):
        self.ouverture()
        self.titre_haut("Quatre façons d'écrire la même molécule")
        brute = mt(r"\mathrm{C_3H_8O}", size=54)
        semi = mt(r"\mathrm{CH_3-CH_2-CH_2-OH}", size=50)
        topo = VMobject(color=WHITE, stroke_width=5).set_points_as_corners([[-1.2, -0.3, 0], [-0.4, 0.3, 0], [0.4, -0.3, 0], [1.2, 0.3, 0]])
        oh = mt(r"\mathrm{OH}", size=40).next_to(topo.get_end(), RIGHT, buff=0.1)
        tg = VGroup(topo, oh)
        labs = ["brute", "semi-développée", "topologique"]
        g = VGroup(brute, semi, tg).arrange(DOWN, buff=0.9).shift(RIGHT * 1.5)
        for m, l in zip(g, labs):
            self.play(Write(m) if m is not tg else Create(topo), run_time=1.2)
            if m is tg: self.play(Write(oh))
            self.play(FadeIn(tx(l, 30, GRIS).next_to(m, LEFT, buff=1.0).align_to(LEFT * 5.5, LEFT)))
        self.legende("En topologique : chaque sommet ou extrémité est un carbone ; on n'écrit pas les H portés par les carbones.")
        self.bilan([tx("Formule brute : nature et nombre des atomes"), tx("Semi-développée : liaisons sauf celles avec H"), tx("Topologique : squelette en zigzag, groupes écrits")])


class C12V3(Lecon):
    CHAP, KICK, TITRE = 12, "Cours", "Groupes caractéristiques et nomenclature"

    def construct(self):
        self.ouverture()
        self.titre_haut("Les familles à connaître")
        rows = [("alcool", r"-\mathrm{OH}", "-ol"), ("aldéhyde", r"-\mathrm{CHO}", "-al"), ("cétone", r">\!\mathrm{C=O}", "-one"),
                ("acide carboxylique", r"-\mathrm{COOH}", "acide …-oïque"), ("ester", r"-\mathrm{COO}-", "…-oate de …-yle"),
                ("amine", r"-\mathrm{NH_2}", "-amine"), ("amide", r"-\mathrm{CO-NH_2}", "-amide"), ("halogénoalcane", r"-\mathrm{X}", "chloro-, bromo-…")]
        T = VGroup(*[VGroup(tx(a, 32), mt(b, size=38, color=JAUNE), tx(c, 32, TURQ)) for a, b, c in rows])
        for r in T:
            r[0].move_to(LEFT * 3.8, aligned_edge=LEFT) if False else None
        grid = VGroup()
        for i, r in enumerate(T):
            y = 2.3 - 0.62 * i
            r[0].move_to([-5.6, y, 0], aligned_edge=LEFT); r[1].move_to([-0.6, y, 0]); r[2].move_to([2.2, y, 0], aligned_edge=LEFT)
            grid.add(r)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in grid], lag_ratio=0.25), run_time=4)
        self.legende("Le groupe caractéristique donne la famille et le suffixe du nom.")
        self.efface()
        self.titre_haut("Nommer une molécule")
        self.derivation([(r"\mathrm{CH_3-CH(CH_3)-CH_2-OH}", "On repère le groupe et la chaîne carbonée la plus longue qui le porte."),
                         (r"\text{chaîne de 3 C : propan-}\ldots", "Trois carbones : préfixe « prop »."),
                         (r"\text{2-méthylpropan-1-ol}", r"On numérote pour donner au groupe $\mathrm{OH}$ le plus petit numéro.")], size=48)
        self.bilan([tx("Groupe caractéristique $\\Rightarrow$ famille et suffixe"), tx("Chaîne principale : la plus longue contenant le groupe"), tx("Numéroter pour donner le plus petit indice au groupe")])


class C12V4(Lecon):
    CHAP, KICK, TITRE = 12, "Cours", "Modifier une molécule"

    def construct(self):
        self.ouverture()
        for titre, eq, leg in [
            ("Substitution", r"CH3-CH2-Br + HO- -> CH3-CH2-OH + Br-", "Un atome ou groupe d'atomes est remplacé par un autre."),
            ("Addition", r"CH2=CH2 + H2O -> CH3-CH2-OH", "Des atomes s'ajoutent sur une liaison multiple, qui devient simple."),
            ("Élimination", r"CH3-CH2-OH -> CH2=CH2 + H2O", "Des atomes sont retirés : une liaison multiple se forme.")]:
            self.titre_haut(titre)
            e = largeur(ce(eq, 50))
            self.play(Write(e), run_time=1.6)
            self.legende(leg, wait=1.6)
            self.play(FadeOut(e))
        self.titre_haut("Les polymères")
        mono = mt(r"n\ \mathrm{CH_2=CH_2}", size=50).shift(LEFT * 3.5)
        ar = Arrow(LEFT * 1.4, RIGHT * 0.4, color=GRIS)
        poly = mt(r"\left[\,\mathrm{CH_2-CH_2}\,\right]_n", size=50).shift(RIGHT * 3)
        self.play(Write(mono)); self.play(GrowArrow(ar)); self.play(Write(poly))
        self.legende(r"Polyaddition : des milliers de monomères s'enchaînent ; le motif se répète $n$ fois (polyéthylène).")
        self.bilan([tx("Substitution, addition, élimination"), tx("Modification de chaîne : allonger, raccourcir, ramifier"), tx("Polymère : répétition d'un motif issu du monomère")])


class C12V5(Lecon):
    CHAP, KICK, TITRE = 12, "Cours", "Optimiser une synthèse"
    QUESTION = "Comment obtenir plus de produit, plus vite ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Le rendement")
        R = mt(r"\eta=\frac{n_{\text{obtenu}}}{n_{\text{max}}}", size=60)
        self.play(Write(R)); self.boite(R)
        self.legende(r"$n_{max}$ : quantité attendue si la transformation était totale (calculée avec le réactif limitant).")
        self.efface()
        self.titre_haut("Une transformation limitée : l'estérification")
        e = ce(r"acide + alcool <=> ester + eau", 50).shift(UP * 1.6)
        self.play(Write(e))
        ax, lx, ly = self.axes([0, 10, 2], [0, 1, 0.25], xl=7.5, yl=3.4, xlab="t", ylab=r"\eta", pos=DOWN * 0.9)
        self.play(Create(ax), Write(lx), Write(ly))
        a = ax.plot(lambda t: 0.67 * (1 - np.exp(-0.35 * t)), x_range=[0, 10], color=BLEU, stroke_width=5)
        b = ax.plot(lambda t: 0.67 * (1 - np.exp(-1.2 * t)), x_range=[0, 10], color=JAUNE, stroke_width=5)
        c = ax.plot(lambda t: 0.9 * (1 - np.exp(-1.2 * t)), x_range=[0, 10], color=TURQ, stroke_width=5)
        self.play(Create(a)); self.legende("Sans rien faire : lente et limitée à environ 67 % (proportions stœchiométriques).")
        self.play(Create(b)); self.legende(r"Chauffer et ajouter un catalyseur (acide sulfurique) : on atteint l'équilibre \textbf{plus vite}, pas plus haut.")
        self.play(Create(c)); self.legende(r"Mettre un réactif \textbf{en excès} ou \textbf{éliminer} un produit : l'équilibre est déplacé, le rendement augmente.")
        self.efface()
        self.titre_haut("Protéger un groupe caractéristique")
        self.legende("Pour qu'une réaction touche un seul groupe, on protège temporairement l'autre, puis on le déprotège.")
        self.bilan([r"\eta=\frac{n_{obtenu}}{n_{max}}", tx("Vitesse : température, catalyseur"), tx("Rendement : excès d'un réactif, élimination d'un produit"), tx("Sélectivité : protection / déprotection")])
