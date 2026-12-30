from tb import *
import sys
sys.path.insert(0, ".")
from charge_rc import ChargeRC  # la vidéo d'exemple déjà validée


class C14V4(ChargeRC):
    pass

VIDEOS = [("C14V1", "Rappels de maths : équation différentielle du premier ordre"),
          ("C14V2", "Rappels de 1re : intensité, tension, lois des mailles et d’Ohm"),
          ("C14V3", "Le condensateur : charge, capacité et intensité"),
          ("C14V4", "La charge d’un condensateur dans un circuit RC"),
          ("C14V5", "La décharge et le temps caractéristique"),
          ("C14V6", "Les capteurs capacitifs")]


class C14V1(Lecon):
    CHAP, KICK, TITRE = 14, "Rappels de maths", "Équation différentielle du premier ordre"

    def construct(self):
        self.ouverture()
        self.titre_haut("La forme à reconnaître")
        self.derivation([(r"\frac{\mathrm{d}y}{\mathrm{d}t}+\frac{1}{\tau}\,y=\frac{A}{\tau}", r"$\tau$ et $A$ sont des constantes positives."),
                         (r"y(t)=A+B\,e^{-t/\tau}", "Forme de la solution."),
                         (r"y(0)=0\ \Rightarrow\ B=-A", "Condition initiale."),
                         (r"y(t)=A\left(1-e^{-t/\tau}\right)", "Solution qui part de 0 et tend vers A.")])
        self.efface()
        self.titre_haut("Vérifier une solution")
        self.colonne([r"y'=\frac{A}{\tau}\,e^{-t/\tau}", r"y'+\frac{y}{\tau}=\frac{A}{\tau}e^{-t/\tau}+\frac{A}{\tau}-\frac{A}{\tau}e^{-t/\tau}=\frac{A}{\tau}\ \checkmark"], size=46, align=ORIGIN)
        self.legende("On dérive, on remplace dans l'équation : les deux membres doivent être égaux pour tout t.")
        self.bilan([r"y'+\frac{y}{\tau}=\frac{A}{\tau}\ \Rightarrow\ y=A+Be^{-t/\tau}", tx("$B$ se calcule avec la condition initiale")])


class C14V2(Lecon):
    CHAP, KICK, TITRE = 14, "Rappels de 1re", "Intensité, tension et lois du circuit"

    def construct(self):
        self.ouverture()
        self.titre_haut("Intensité et tension")
        self.colonne([r"I=\frac{Q}{\Delta t}\quad(\mathrm{A}=\mathrm{C\cdot s^{-1}})", tx("La tension se mesure en dérivation, l'intensité en série.")], size=48, align=ORIGIN)
        self.efface()
        self.titre_haut("Les lois du circuit")
        self.colonne([tx(r"Loi des mailles : $E = u_R + u_C$"), tx(r"Loi des nœuds : $I = I_1 + I_2$"), tx(r"Loi d'Ohm (convention récepteur) : $u_R = R\,i$")], size=40)
        self.legende("Ces trois lois suffisent à établir l'équation de la charge d'un condensateur.")
        self.bilan([r"I=\frac{Q}{\Delta t}", r"u_R=R\,i", tx("Mailles et nœuds")])


class C14V3(Lecon):
    CHAP, KICK, TITRE = 14, "Cours", "Le condensateur"
    QUESTION = "Comment stocker des charges électriques ?"

    def construct(self):
        self.ouverture()
        self.titre_haut("Deux armatures séparées par un isolant")
        a = Rectangle(width=0.25, height=3, color=ROUGE, fill_opacity=0.8).shift(LEFT * 0.8)
        b = Rectangle(width=0.25, height=3, color=BLEU, fill_opacity=0.8).shift(RIGHT * 0.8)
        iso = Rectangle(width=1.35, height=3, stroke_width=0, fill_color=GRIS, fill_opacity=0.2)
        self.play(FadeIn(a), FadeIn(b), FadeIn(iso))
        n = ValueTracker(0)
        pl = always_redraw(lambda: VGroup(*[mt("+", size=30, color=ROUGE).move_to(a.get_left() + LEFT * 0.3 + UP * (1.2 - 0.4 * k)) for k in range(int(n.get_value()))]))
        mo = always_redraw(lambda: VGroup(*[mt("-", size=34, color=BLEU).move_to(b.get_right() + RIGHT * 0.3 + UP * (1.2 - 0.4 * k)) for k in range(int(n.get_value()))]))
        self.add(pl, mo)
        self.play(n.animate.set_value(7), run_time=3)
        q = VGroup(mt(r"q_A=+q", size=40, color=ROUGE), mt(r"q_B=-q", size=40, color=BLEU)).arrange(DOWN).shift(LEFT * 4.2)
        self.play(Write(q))
        self.legende("Les armatures portent des charges opposées : le condensateur reste globalement neutre.")
        self.efface()
        self.titre_haut("Capacité et intensité")
        self.derivation([(r"q=C\,u_C", r"La charge est proportionnelle à la tension. $C$ : capacité en farads (F)."),
                         (r"i=\frac{\mathrm{d}q}{\mathrm{d}t}", "L'intensité est le débit de charge."),
                         (r"i=C\,\frac{\mathrm{d}u_C}{\mathrm{d}t}", r"La tension aux bornes d'un condensateur ne peut pas varier brutalement.")])
        self.bilan([r"q=C\,u_C", r"i=\frac{\mathrm{d}q}{\mathrm{d}t}=C\frac{\mathrm{d}u_C}{\mathrm{d}t}", tx("Capacités usuelles : du pF au mF")])


class C14V5(Lecon):
    CHAP, KICK, TITRE = 14, "Cours", "La décharge et le temps caractéristique"

    def construct(self):
        self.ouverture()
        self.titre_haut("L'équation de la décharge")
        self.derivation([(r"u_R+u_C=0", "Le générateur est retiré : le condensateur se décharge dans la résistance."),
                         (r"RC\,\frac{\mathrm{d}u_C}{\mathrm{d}t}+u_C=0", r"Avec $u_R = R\,i$ et $i = C\,\dfrac{\mathrm{d}u_C}{\mathrm{d}t}$."),
                         (r"u_C(t)=E\,e^{-t/\tau},\qquad\tau=RC", r"Condition initiale : $u_C(0) = E$.")])
        self.efface()
        self.titre_haut("La courbe de décharge")
        ax, lx, ly = self.axes([0, 5.2, 1], [0, 1.15, 0.5], xl=8.5, yl=4.2, xlab="t", ylab="u_C")
        self.play(Create(ax), Write(lx), Write(ly))
        self.play(Create(ax.plot(lambda t: np.exp(-t), x_range=[0, 5.2], color=BLEU, stroke_width=5)), run_time=2)
        tg = Line(ax.c2p(0, 1), ax.c2p(1, 0), color=TURQ)
        self.play(Create(tg), Write(mt(r"\tau", size=40, color=TURQ).next_to(ax.c2p(1, 0), DOWN)))
        h = DashedLine(ax.c2p(0, 0.37), ax.c2p(1, 0.37), color=JAUNE); v = DashedLine(ax.c2p(1, 0.37), ax.c2p(1, 0), color=JAUNE)
        self.play(Create(h), Create(v), Write(mt(r"0{,}37\,E", size=32, color=JAUNE).next_to(ax.c2p(0, 0.37), LEFT)))
        self.legende(r"À $t = \tau$, il reste 37 \% de la tension initiale ($e^{-1} \approx 0{,}37$). À $5\tau$, le condensateur est déchargé.")
        self.efface()
        self.titre_haut("Faire varier R et C")
        ax, lx, ly = self.axes([0, 5, 1], [0, 1.1, 0.5], xl=8, yl=4, xlab="t", ylab="u_C")
        self.play(Create(ax), Write(lx), Write(ly))
        tau = ValueTracker(0.5)
        c = always_redraw(lambda: ax.plot(lambda t: np.exp(-t / tau.get_value()), x_range=[0, 5], color=BLEU, stroke_width=5))
        lt = always_redraw(lambda: mt(r"\tau=RC=%s\ \mathrm{s}" % nf(tau.get_value(), 1), size=44, color=TURQ).to_corner(UR, buff=1).shift(DOWN * 0.6))
        self.add(c, lt)
        self.play(tau.animate.set_value(2.0), run_time=3)
        self.legende(r"Plus $R$ ou $C$ est grand, plus la décharge est lente. $\tau$ s'exprime en secondes.")
        self.bilan([r"u_C(t)=E\,e^{-t/\tau}", r"\tau=RC", tx(r"$u_C(\tau) \approx 0{,}37\,E$ ; décharge quasi complète à $5\tau$")])


class C14V6(Lecon):
    CHAP, KICK, TITRE = 14, "Cours", "Les capteurs capacitifs"

    def construct(self):
        self.ouverture()
        self.titre_haut("La capacité dépend de la géométrie")
        d = ValueTracker(1.6)
        a = always_redraw(lambda: Rectangle(width=0.2, height=3, color=ROUGE, fill_opacity=0.8).move_to(LEFT * d.get_value() / 2 + LEFT * 2))
        b = always_redraw(lambda: Rectangle(width=0.2, height=3, color=BLEU, fill_opacity=0.8).move_to(RIGHT * d.get_value() / 2 + LEFT * 2))
        C = always_redraw(lambda: mt(r"C\propto\frac{S}{d}\qquad d=%s\ \mathrm{mm}" % nf(d.get_value(), 1), size=46, color=JAUNE).shift(RIGHT * 3))
        self.add(a, b, C)
        self.play(d.animate.set_value(0.5), run_time=2.5)
        self.legende("Plus les armatures sont proches ou grandes, plus la capacité est grande.")
        self.legende("Un doigt sur un écran tactile, une touche de clavier ou un capteur d'humidité modifient une capacité : on mesure ce changement.")
        self.legende(r"Mesure pratique : on mesure $\tau = RC$ et on en déduit $C$.")
        self.bilan([tx("Capteur capacitif : une grandeur physique modifie $C$"), tx(r"On mesure $C$ grâce à $\tau = RC$")])
