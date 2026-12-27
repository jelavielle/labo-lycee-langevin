from tb import *

VIDEOS = [("S208V1", "Rappels de maths : lire une période sur un graphique"),
          ("S208V2", "Rappels du collège : le son et sa propagation"),
          ("S208V3", "Produire et propager un son"),
          ("S208V4", "Période, fréquence et hauteur"),
          ("S208V5", "Niveau d’intensité sonore et protection")]
C = 8


class S208V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Lire une période"
    SPEC = [("g", {"xr": [0, 12, 2], "yr": [-1.2, 1.2, 1], "xl": r"t\ (\mathrm{ms})", "yl": "u", "f": [(lambda t: np.sin(2 * np.pi * t / 4), BLEU, None)], "dom": [0, 12],
                   "leg": "On mesure plusieurs périodes d'un coup (ici 3 périodes en 12 ms) puis on divise : T = 4 ms."}),
            ("b", [tx("Mesurer $n$ périodes, puis diviser par $n$ : plus précis")])]


class S208V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels du collège", "Le son"
    SPEC = [("c", [tx("Le son a besoin d'un milieu matériel : il ne se propage pas dans le vide."), tx(r"Vitesse dans l'air : environ $340\ \mathrm{m\cdot s^{-1}}$.")], {"size": 42}), ("b", [tx("Pas de son dans le vide"), r"v_{air}\approx340\ \mathrm{m\cdot s^{-1}}"])]


class S208V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Produire et propager un son"

    def ondes(self):
        s = Dot(LEFT * 4, color=JAUNE, radius=0.15); self.play(FadeIn(s))
        t = ValueTracker(0)
        ring = always_redraw(lambda: VGroup(*[Arc(radius=max(0.01, 1.2 * (t.get_value() - k * 0.5)), start_angle=-0.6, angle=1.2, arc_center=LEFT * 4, color=BLEU) for k in range(8) if t.get_value() > k * 0.5]))
        self.add(ring); self.play(t.animate.set_value(6), run_time=5, rate_func=linear)
        self.legende("Un objet qui vibre comprime et dilate l'air de proche en proche : le son se propage.")

    SPEC = [("t", "Une vibration qui se propage"), ("x", ondes),
            ("d", [(r"v=\frac{d}{\Delta t}", "Vitesse de propagation."), (r"d=340\times3{,}0\approx1\ \mathrm{km}", "Un éclair : l'orage est à environ 1 km quand le tonnerre arrive 3 s après.")]),
            ("b", [tx("Son : vibration d'un milieu matériel"), r"v=\frac d{\Delta t}"])]


class S208V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Période, fréquence et hauteur"
    SPEC = [("c", [r"f=\frac{1}{T}", tx("Plus la fréquence est grande, plus le son est aigu."), tx("Audible : de 20 Hz à 20 000 Hz ; au-delà : ultrasons ; en dessous : infrasons.")], {"size": 44, "align": ORIGIN}),
            ("l", "Le timbre dépend de la forme du signal : un piano et une flûte jouant la même note n'ont pas le même timbre."),
            ("b", [r"f=\frac1T", tx("Hauteur : fréquence ; timbre : forme du signal")])]


class S208V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Niveau sonore"
    SPEC = [("c", [tx("Le niveau d'intensité sonore se mesure en décibels (dB) avec un sonomètre."), tx("Au-delà de 85 dB, l'exposition prolongée est dangereuse ; 120 dB : seuil de douleur.")], {"size": 40}),
            ("l", "Se protéger : s'éloigner de la source, réduire la durée d'exposition, porter des bouchons d'oreille."), ("b", [tx("dB, sonomètre"), tx("Danger : 85 dB ; douleur : 120 dB")])]
