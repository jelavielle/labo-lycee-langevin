from tb import *

VIDEOS = [("C17V1", "Rappels de maths : aires, volumes et conversions"),
          ("C17V2", "Rappels de 1re : pression et loi de la statique des fluides"),
          ("C17V3", "La poussée d’Archimède"),
          ("C17V4", "Débit volumique et conservation du débit"),
          ("C17V5", "La relation de Bernoulli et l’effet Venturi")]


class C17V1(Lecon):
    CHAP, KICK, TITRE = 17, "Rappels de maths", "Aires, volumes et conversions"

    def construct(self):
        self.ouverture()
        self.titre_haut("Formules utiles")
        self.colonne([r"\text{disque : }S=\pi r^{2}", r"\text{cylindre : }V=S\times h=\pi r^{2}h", r"\text{sphère : }V=\tfrac43\pi r^{3}"], size=48)
        self.efface()
        self.titre_haut("Conversions")
        self.colonne([r"1\ \mathrm{L}=1\ \mathrm{dm^3}=10^{-3}\ \mathrm{m^3}", r"1\ \mathrm{cm^2}=10^{-4}\ \mathrm{m^2}", r"1\ \mathrm{cm^3}=10^{-6}\ \mathrm{m^3}"], size=48, align=ORIGIN)
        self.legende(r"Pour une aire, le facteur de conversion est élevé au carré ; pour un volume, au cube.")
        self.bilan([r"S=\pi r^2\qquad V=\pi r^2 h", r"1\ \mathrm{L}=10^{-3}\ \mathrm{m^3}", r"1\ \mathrm{cm^2}=10^{-4}\ \mathrm{m^2}"])


class C17V2(Lecon):
    CHAP, KICK, TITRE = 17, "Rappels de 1re", "Pression et statique des fluides"

    def construct(self):
        self.ouverture()
        self.titre_haut("Force pressante et pression")
        self.colonne([r"F=P\times S", r"\rho=\frac{m}{V}\quad(\mathrm{kg\cdot m^{-3}})"], size=56, align=ORIGIN)
        self.legende("La force pressante est perpendiculaire à la paroi, dirigée du fluide vers la paroi.")
        self.efface()
        self.titre_haut("La pression augmente avec la profondeur")
        eau = Rectangle(width=5, height=4, stroke_width=0, fill_color=BLEU, fill_opacity=0.35).shift(LEFT * 2.5 + DOWN * 0.4)
        self.play(FadeIn(eau))
        A = Dot(eau.get_top() + DOWN * 1, color=JAUNE); B = Dot(eau.get_top() + DOWN * 3, color=JAUNE)
        self.play(FadeIn(A), FadeIn(B), Write(mt("A", size=34).next_to(A, RIGHT)), Write(mt("B", size=34).next_to(B, RIGHT)))
        for d, k in [(A, 1), (B, 3)]:
            ar = VGroup(*[Arrow(d.get_center(), d.get_center() + 0.35 * (1 + k * 0.4) * v, buff=0.08, color=JAUNE, stroke_width=4) for v in (UP, DOWN, LEFT, RIGHT)])
            self.play(GrowFromCenter(ar))
        l = mt(r"P_B-P_A=\rho\,g\,(z_A-z_B)", size=48).shift(RIGHT * 3.4 + UP * 0.5)
        self.play(Write(l))
        self.legende("Loi fondamentale de la statique des fluides incompressibles (axe z vers le haut).")
        self.legende(r"Dans l'eau, la pression augmente d'environ 1 bar tous les 10 m.")
        self.bilan([r"F=P\,S", r"P_B-P_A=\rho g(z_A-z_B)"])


class C17V3(Lecon):
    CHAP, KICK, TITRE = 17, "Cours", "La poussée d'Archimède"
    QUESTION = "Pourquoi un bateau en acier flotte-t-il ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Un solide immergé")
        eau = Rectangle(width=8, height=4, stroke_width=0, fill_color=BLEU, fill_opacity=0.3).shift(DOWN * 0.6)
        self.play(FadeIn(eau))
        cube = Square(side_length=1.6, color=ORANGE, fill_opacity=0.6).move_to(eau.get_center())
        self.play(FadeIn(cube))
        top = VGroup(*[Arrow(cube.get_top() + UP * 0.7 + RIGHT * x, cube.get_top() + RIGHT * x, buff=0, color=JAUNE, stroke_width=4) for x in (-0.5, 0, 0.5)])
        bot = VGroup(*[Arrow(cube.get_bottom() + DOWN * 1.1 + RIGHT * x, cube.get_bottom() + RIGHT * x, buff=0, color=JAUNE, stroke_width=4) for x in (-0.5, 0, 0.5)])
        self.play(GrowFromCenter(top), GrowFromCenter(bot))
        self.legende("La pression est plus forte sur la face du bas que sur celle du haut : la résultante est dirigée vers le haut.")
        self.play(FadeOut(top), FadeOut(bot))
        Pa = Arrow(cube.get_center(), cube.get_center() + UP * 2.2, buff=0, color=TURQ, stroke_width=7)
        P = Arrow(cube.get_center(), cube.get_center() + DOWN * 1.6, buff=0, color=ROUGE, stroke_width=7)
        self.play(GrowArrow(Pa), Write(mt(r"\overrightarrow{\Pi}", size=44, color=TURQ).next_to(Pa.get_end(), RIGHT)))
        self.play(GrowArrow(P), Write(mt(r"\overrightarrow{P}", size=44, color=ROUGE).next_to(P.get_end(), RIGHT)))
        self.efface()
        self.titre_haut("Le théorème d'Archimède")
        e = mt(r"\Pi=\rho_{\text{fluide}}\times g\times V_{\text{immergé}}", size=58)
        self.play(Write(e)); self.boite(e)
        self.legende("Tout corps immergé subit une force verticale, vers le haut, égale au poids du fluide déplacé.")
        self.efface()
        self.titre_haut("Flotter ou couler ?")
        self.derivation([(r"\Pi=P\iff\rho_{eau}\,V_{imm}\,g=\rho_{objet}\,V\,g", "À l'équilibre d'un objet qui flotte."),
                         (r"\frac{V_{imm}}{V}=\frac{\rho_{objet}}{\rho_{eau}}", "La fraction immergée vaut le rapport des masses volumiques."),
                         (r"\text{glace : }\frac{917}{1\,025}\approx 0{,}89", "Un iceberg est immergé à 89 % dans l'eau de mer.")])
        self.legende("Un bateau en acier flotte car sa coque, pleine d'air, déplace un grand volume d'eau : sa masse volumique moyenne est faible.")
        self.bilan([r"\Pi=\rho_f\,g\,V_{imm}", tx("Verticale, vers le haut, appliquée au centre de la partie immergée"), r"\frac{V_{imm}}{V}=\frac{\rho_{objet}}{\rho_f}"])


class C17V4(Lecon):
    CHAP, KICK, TITRE = 17, "Cours", "Débit volumique et conservation du débit"

    def construct(self):
        self.ouverture()
        self.titre_haut("Un écoulement dans une conduite")
        up = VMobject(color=WHITE).set_points_smoothly([[-6, 1.2, 0], [-2, 1.2, 0], [0, 0.5, 0], [6, 0.5, 0]])
        dn = VMobject(color=WHITE).set_points_smoothly([[-6, -1.2, 0], [-2, -1.2, 0], [0, -0.5, 0], [6, -0.5, 0]])
        self.play(Create(up), Create(dn))
        t = ValueTracker(0)
        rng = np.random.default_rng(1)
        ys = rng.uniform(-0.9, 0.9, 30); xs = rng.uniform(-6, 6, 30)
        def width(x):
            return 1.2 if x < -2 else (0.5 if x > 0 else 1.2 - 0.7 * (x + 2) / 2)
        def pos(i):
            x = xs[i]; s = t.get_value()
            for _ in range(int(s * 20)):
                x += 0.05 * 1.2 / width(x)
                if x > 6: x -= 12
            return np.array([x, ys[i] * width(x) / 1.2, 0])
        dots = always_redraw(lambda: VGroup(*[Dot(pos(i), color=BLEU, radius=0.06) for i in range(30)]))
        self.add(dots)
        self.play(t.animate.set_value(5), run_time=5, rate_func=linear)
        self.legende("Dans la partie étroite, le fluide va plus vite.")
        self.efface()
        self.titre_haut("Le débit volumique")
        self.colonne([r"Q_v=\frac{V}{\Delta t}=S\times v\quad(\mathrm{m^3\cdot s^{-1}})", r"S_1\,v_1=S_2\,v_2"], size=52, align=ORIGIN)
        self.legende("Fluide incompressible, écoulement permanent : le débit se conserve le long de la conduite.")
        self.legende(r"Si la section est divisée par 2, la vitesse est multipliée par 2.")
        self.bilan([r"Q_v=S\,v", r"S_1v_1=S_2v_2"])


class C17V5(Lecon):
    CHAP, KICK, TITRE = 17, "Cours", "La relation de Bernoulli et l'effet Venturi"

    def construct(self):
        self.ouverture()
        self.titre_haut("La relation de Bernoulli")
        b = mt(r"P+\tfrac12\,\rho\,v^{2}+\rho\,g\,z=\text{constante}", size=56)
        self.play(Write(b)); self.boite(b)
        self.legende("Le long d'un tube de courant : fluide parfait, incompressible, écoulement permanent.")
        self.efface()
        self.titre_haut("L'effet Venturi")
        up = VMobject(color=WHITE).set_points_smoothly([[-6, 1.2, 0], [-1.5, 1.2, 0], [0, 0.5, 0], [1.5, 1.2, 0], [6, 1.2, 0]])
        dn = VMobject(color=WHITE).set_points_smoothly([[-6, -1.2, 0], [-1.5, -1.2, 0], [0, -0.5, 0], [1.5, -1.2, 0], [6, -1.2, 0]])
        self.play(Create(up), Create(dn))
        t1 = Rectangle(width=0.3, height=2.2, color=WHITE).move_to([-3.5, 2.3, 0]); t2 = Rectangle(width=0.3, height=2.2, color=WHITE).move_to([0, 1.6, 0])
        w1 = Rectangle(width=0.26, height=1.8, stroke_width=0, fill_color=BLEU, fill_opacity=0.8).move_to(t1).align_to(t1, DOWN)
        w2 = Rectangle(width=0.26, height=0.6, stroke_width=0, fill_color=BLEU, fill_opacity=0.8).move_to(t2).align_to(t2, DOWN)
        self.play(Create(t1), Create(t2)); self.play(GrowFromEdge(w1, DOWN), GrowFromEdge(w2, DOWN))
        self.legende("Dans le rétrécissement, la vitesse augmente donc la pression diminue : le liquide monte moins dans le tube.")
        self.efface()
        self.titre_haut("Application : vidange d'un réservoir")
        self.derivation([(r"P_{atm}+\rho g h=P_{atm}+\tfrac12\rho v^{2}", r"Entre la surface libre (vitesse négligeable) et l'orifice, à une profondeur $h$."),
                         (r"v=\sqrt{2\,g\,h}", "Formule de Torricelli : comme une chute libre de hauteur h.")])
        self.bilan([r"P+\tfrac12\rho v^2+\rho gz=\text{cste}", tx("Venturi : vitesse plus grande $\\Rightarrow$ pression plus faible"), r"v=\sqrt{2gh}"])
