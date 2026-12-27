from tb import *

VIDEOS = [("P111V1", "Rappels de maths : le produit scalaire"),
          ("P111V2", "Rappels de 2de : forces et poids"),
          ("P111V3", "Énergie cinétique et théorème de l’énergie cinétique"),
          ("P111V4", "Travail d’une force"),
          ("P111V5", "Énergie potentielle et énergie mécanique")]
C = 11


class P111V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Le produit scalaire"

    def ps(self):
        O = LEFT * 3 + DOWN * 1
        F = Arrow(O, O + 3 * np.array([np.cos(0.6), np.sin(0.6), 0]), buff=0, color=JAUNE, stroke_width=6)
        AB = Arrow(O, O + RIGHT * 4.5, buff=0, color=BLEU, stroke_width=6)
        self.play(GrowArrow(AB), GrowArrow(F))
        self.play(Create(Arc(radius=0.9, start_angle=0, angle=0.6, arc_center=O, color=WHITE)), Write(mt(r"\alpha", size=36).move_to(O + 1.25 * np.array([np.cos(0.3), np.sin(0.3), 0]))))
        self.play(Write(mt(r"\vec F\cdot\overrightarrow{AB}=F\times AB\times\cos\alpha", size=46).shift(UP * 2.2)))
        self.legende(r"Positif si $\alpha < 90^\circ$, nul si les vecteurs sont perpendiculaires, négatif si $\alpha > 90^\circ$.")

    SPEC = [("t", "Définition"), ("x", ps), ("b", [r"\vec u\cdot\vec v=u\,v\cos\alpha", tx(r"Nul si $\vec u \perp \vec v$")])]


class P111V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Forces et poids"
    SPEC = [("t", "Le poids"), ("c", [r"P=m\,g", tx(r"$g = 9{,}81\ \mathrm{N\cdot kg^{-1}}$ sur Terre ; vertical, vers le bas")], {"size": 52, "align": ORIGIN}),
            ("b", [r"P=mg"])]


class P111V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Énergie cinétique"
    SPEC = [("t", "L'énergie liée au mouvement"),
            ("c", [r"E_c=\tfrac12\,m\,v^{2}"], {"size": 64, "align": ORIGIN}),
            ("l", r"En joules, avec $m$ en kg et $v$ en $\mathrm{m\cdot s^{-1}}$. Doubler la vitesse multiplie l'énergie cinétique par 4."),
            ("e",), ("t", "Le théorème de l'énergie cinétique"),
            ("c", [r"\Delta E_c=E_c(B)-E_c(A)=\sum W_{AB}(\vec F)"], {"size": 50, "align": ORIGIN}),
            ("l", "La variation d'énergie cinétique est égale à la somme des travaux des forces appliquées."),
            ("b", [r"E_c=\tfrac12mv^2", r"\Delta E_c=\sum W_{AB}(\vec F)"])]


class P111V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Travail d'une force"
    SPEC = [("t", "Une force constante"),
            ("c", [r"W_{AB}(\vec F)=\vec F\cdot\overrightarrow{AB}=F\,AB\cos\alpha"], {"size": 50, "align": ORIGIN}),
            ("c", [tx("Moteur ($W > 0$), résistant ($W < 0$) ou nul")], {"top": DOWN * 0.2, "align": ORIGIN}),
            ("e",), ("t", "Le travail du poids"),
            ("d", [(r"W_{AB}(\vec P)=m\,g\,(z_A-z_B)", "Il ne dépend que de la différence d'altitude, pas du chemin suivi."),
                   (r"W=0{,}50\times9{,}81\times2{,}0\approx9{,}8\ \mathrm{J}", "Une masse de 500 g qui descend de 2,0 m.")]),
            ("b", [r"W_{AB}(\vec F)=F\,AB\cos\alpha", r"W_{AB}(\vec P)=mg(z_A-z_B)"])]


class P111V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Énergie potentielle et énergie mécanique"
    SPEC = [("t", "Énergie potentielle de pesanteur"), ("c", [r"E_{pp}=m\,g\,z"], {"size": 60, "align": ORIGIN}),
            ("e",), ("t", "Énergie mécanique"),
            ("g", {"xr": [0, 3, 1], "yr": [0, 10, 2], "xl": "t", "yl": "E", "f": [(lambda s: 9 * (1 - (s / 3) ** 2), BLEU, r"E_{pp}"), (lambda s: 9 * (s / 3) ** 2, ROUGE, r"E_c"), (lambda s: 9, JAUNE, r"E_m")], "dom": [0, 3],
                   "leg": r"Sans frottement, $E_m = E_c + E_{pp}$ se conserve ; avec frottements, elle diminue."}),
            ("b", [r"E_{pp}=mgz", r"E_m=E_c+E_{pp}", tx(r"Frottements : $\Delta E_m = W(\vec f) < 0$")])]
