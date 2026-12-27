from tb import *

VIDEOS = [("P113V1", "Rappels de maths : lire un tableau de données"),
          ("P113V2", "Rappels de 2de : ions et solides ioniques"),
          ("P113V3", "Cohésion des solides : interactions"),
          ("P113V4", "Dissolution et solubilité"),
          ("P113V5", "Extraction et miscibilité")]
C = 13


class P113V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Lire un tableau de données"
    SPEC = [("t", "Comparer des valeurs"),
            ("c", [tx("eau : très soluble ; cyclohexane : non miscible à l'eau"), tx("On compare les valeurs dans une même unité, ligne par ligne.")], {"size": 40}),
            ("b", [tx("Toujours vérifier l'unité d'une colonne")])]


class P113V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Ions et solides ioniques"

    def cristal(self):
        g = VGroup(*[Circle(radius=0.3 if (i + j) % 2 else 0.22, color=VERT if (i + j) % 2 else VIOLET, fill_opacity=0.7).move_to([i * 0.7 - 1.75, j * 0.7 - 1.4, 0]) for i in range(6) for j in range(5)])
        self.play(LaggedStart(*[FadeIn(x) for x in g], lag_ratio=0.02))
        self.legende("Dans le chlorure de sodium, chaque ion est entouré d'ions de signe opposé : le cristal est électriquement neutre.")

    SPEC = [("t", "Un empilement régulier d'ions"), ("x", cristal), ("b", [tx("Solide ionique : cations et anions alternés, neutre")])]


class P113V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Cohésion des solides"
    SPEC = [("t", "Trois types d'interactions"),
            ("c", [tx(r"\textbf{Électrostatiques} entre ions : solides ioniques"), tx(r"\textbf{Van der Waals} entre molécules : faibles"),
                   tx(r"\textbf{Liaisons hydrogène} : entre un H lié à O ou N et un atome O ou N voisin")], {"size": 40}),
            ("l", "Plus les interactions sont fortes, plus il faut d'énergie pour fondre le solide : la température de fusion est élevée."),
            ("b", [tx("Ionique $>$ liaison hydrogène $>$ van der Waals"), tx("Énergie de changement d'état : rompre les interactions")])]


class P113V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Dissolution et solubilité"
    SPEC = [("t", "Dissoudre un solide ionique dans l'eau"),
            ("c", [tx("1. Dissociation : les ions se séparent."), tx("2. Solvatation : les molécules d'eau (polaires) entourent les ions."), tx("3. Dispersion dans la solution.")], {"size": 40}),
            ("c", [ce(r"NaCl_{(s)} -> Na^+_{(aq)} + Cl^-_{(aq)}", 46)], {"top": DOWN * 0.9, "align": ORIGIN}),
            ("e",), ("t", "La solubilité"),
            ("l", r"Masse maximale de soluté que l'on peut dissoudre par litre de solvant, en $\mathrm{g\cdot L^{-1}}$. Au-delà, la solution est saturée."),
            ("l", "« Qui se ressemble s'assemble » : un soluté polaire se dissout bien dans un solvant polaire."),
            ("b", [tx("Dissociation, solvatation, dispersion"), tx("Solubilité en $\\mathrm{g\\cdot L^{-1}}$ ; au-delà : saturation")])]


class P113V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Extraction et miscibilité"
    SPEC = [("t", "L'extraction liquide-liquide"),
            ("c", [tx("Le solvant extracteur doit être non miscible au solvant initial,"), tx("et l'espèce doit y être plus soluble.")], {"size": 42}),
            ("l", "Dans l'ampoule à décanter, la phase la plus dense est en dessous."),
            ("e",), ("t", "Les savons"),
            ("l", "Un ion carboxylate à longue chaîne a une tête hydrophile et une queue hydrophobe : il entoure les graisses."),
            ("b", [tx("Solvant extracteur : non miscible, espèce plus soluble"), tx("Phase dense en bas"), tx("Savon : tête hydrophile, queue hydrophobe")])]
