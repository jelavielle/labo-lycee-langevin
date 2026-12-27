from tb import *

VIDEOS = [("P110V1", "Rappels de maths : vecteurs, somme et différence"),
          ("P110V2", "Rappels de 2de : référentiel, vitesse et principe d’inertie"),
          ("P110V3", "Le vecteur variation de vitesse"),
          ("P110V4", "Variation de vitesse et somme des forces")]
C = 10


class P110V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Somme et différence de vecteurs"

    def vecs(self):
        O = LEFT * 3 + DOWN * 1
        a = Arrow(O, O + RIGHT * 3 + UP * 1, buff=0, color=BLEU, stroke_width=6); b = Arrow(a.get_end(), a.get_end() + RIGHT * 0.5 + UP * 2, buff=0, color=ROUGE, stroke_width=6)
        s = Arrow(O, b.get_end(), buff=0, color=JAUNE, stroke_width=6)
        self.play(GrowArrow(a), Write(mt(r"\vec u", size=40, color=BLEU).next_to(a, DOWN)))
        self.play(GrowArrow(b), Write(mt(r"\vec v", size=40, color=ROUGE).next_to(b, RIGHT)))
        self.play(GrowArrow(s), Write(mt(r"\vec u+\vec v", size=40, color=JAUNE).next_to(s.get_center(), LEFT)))
        self.legende("Relation de Chasles : on place les vecteurs bout à bout.")
        self.legende(r"$\vec v - \vec u = \vec v + (-\vec u)$ : soustraire, c'est ajouter l'opposé.")

    SPEC = [("t", "Ajouter des vecteurs"), ("x", vecs), ("b", [tx("Somme : bout à bout (Chasles)"), r"\vec v-\vec u=\vec v+(-\vec u)"])]


class P110V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Référentiel, vitesse et inertie"
    SPEC = [("t", "Le principe d'inertie"),
            ("c", [tx("Si les forces se compensent, le système est immobile ou en mouvement rectiligne uniforme."), tx("Et réciproquement.")], {"size": 40}),
            ("l", "Le vecteur vitesse est tangent à la trajectoire, dans le sens du mouvement."),
            ("b", [r"\sum\vec F=\vec 0\iff\vec v\ \text{constant}", tx("Vecteur vitesse : tangent à la trajectoire")])]


class P110V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Le vecteur variation de vitesse"

    def chrono(self):
        P = [np.array([-5.5 + 1.5 * i, 2.0 - 0.08 * i * i, 0]) for i in range(8)]
        self.play(LaggedStart(*[FadeIn(Dot(p, color=WHITE)) for p in P], lag_ratio=0.1))
        v3 = Arrow(P[3], P[3] + 0.55 * (P[4] - P[2]), buff=0, color=JAUNE, stroke_width=6)
        v4 = Arrow(P[4], P[4] + 0.55 * (P[5] - P[3]), buff=0, color=JAUNE, stroke_width=6)
        self.play(GrowArrow(v3), GrowArrow(v4))
        c = v4.copy().shift(P[3] - P[4]); self.play(TransformFromCopy(v4, c))
        d = Arrow(v3.get_end(), c.get_end(), buff=0, color=ROUGE, stroke_width=6)
        self.play(GrowArrow(d), Write(mt(r"\Delta\vec v", size=38, color=ROUGE).next_to(d, RIGHT, buff=0.1)))
        self.legende(r"$\Delta\vec v_3 = \vec v_4 - \vec v_3$ : ici vertical, vers le bas.")

    SPEC = [("t", "Sur une chronophotographie"), ("x", chrono), ("b", [r"\Delta\vec v=\vec v_{i+1}-\vec v_i"])]


class P110V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Variation de vitesse et somme des forces"
    SPEC = [("t", "Une relation approchée de la deuxième loi de Newton"),
            ("c", [r"m\,\frac{\Delta\vec v}{\Delta t}\approx\sum\vec F"], {"size": 64, "align": ORIGIN}),
            ("l", r"$\Delta\vec v$ a la direction et le sens de la somme des forces. À force égale, plus la masse est grande, plus $\Delta\vec v$ est petit."),
            ("l", r"Exemple : pour une balle lancée, seule force (sans frottement) : le poids. $\Delta\vec v$ est donc vertical, vers le bas."),
            ("b", [r"m\frac{\Delta\vec v}{\Delta t}\approx\sum\vec F", tx(r"$\Delta\vec v$ et $\sum\vec F$ ont même direction et même sens")])]
