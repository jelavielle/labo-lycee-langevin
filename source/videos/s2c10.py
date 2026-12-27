from tb import *

VIDEOS = [("S210V1", "Rappels de maths : proportionnalité et coefficient directeur"),
          ("S210V2", "Rappels du collège : circuits série et dérivation"),
          ("S210V3", "Intensité et loi des nœuds"),
          ("S210V4", "Tension et loi des mailles"),
          ("S210V5", "La loi d’Ohm et les capteurs")]
C = 10


class S210V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Coefficient directeur"
    SPEC = [("g", {"xr": [0, 0.1, 0.02], "yr": [0, 10, 2], "xl": r"I\ (\mathrm{A})", "yl": r"U\ (\mathrm{V})", "f": [(lambda i: 100 * i, BLEU, r"U=R\,I")], "dom": [0, 0.1], "labx": 0.6,
                   "leg": r"Le coefficient directeur de la droite $U = f(I)$ est la résistance $R$."}),
            ("b", [r"k=\frac{\Delta y}{\Delta x}"])]


class S210V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels du collège", "Série et dérivation"
    SPEC = [("c", [tx("Série : une seule boucle ; si une lampe grille, tout s'éteint."), tx("Dérivation : plusieurs boucles ; les branches sont indépendantes.")], {"size": 42}), ("b", [tx("Série : une boucle ; dérivation : plusieurs")])]


class S210V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Intensité et loi des nœuds"
    SPEC = [("c", [tx("L'intensité se mesure en ampères avec un ampèremètre branché en série."), r"I=I_1+I_2"], {"size": 44, "align": ORIGIN}),
            ("l", "En un nœud, la somme des intensités qui arrivent est égale à la somme des intensités qui repartent."),
            ("l", "Dans un circuit série, l'intensité est la même partout."), ("b", [r"I=I_1+I_2", tx("Ampèremètre : en série")])]


class S210V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Tension et loi des mailles"
    SPEC = [("c", [tx("La tension se mesure en volts avec un voltmètre branché en dérivation."), r"U_G=U_1+U_2"], {"size": 44, "align": ORIGIN}),
            ("l", "Dans une maille, la tension du générateur est égale à la somme des tensions des récepteurs."),
            ("l", "Des dipôles en dérivation ont la même tension à leurs bornes."), ("b", [r"U_G=U_1+U_2", tx("Voltmètre : en dérivation")])]


class S210V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La loi d'Ohm et les capteurs"
    SPEC = [("c", [r"U=R\times I"], {"size": 64, "align": ORIGIN}),
            ("l", r"$U$ en volts, $I$ en ampères, $R$ en ohms ($\Omega$). La caractéristique d'un conducteur ohmique est une droite."),
            ("e",), ("t", "Les capteurs"),
            ("c", [tx("Thermistance : sa résistance dépend de la température."), tx("Photorésistance : elle dépend de l'éclairement."), tx("Une courbe d'étalonnage relie la grandeur mesurée à la résistance.")], {"size": 40}),
            ("b", [r"U=RI", tx("Capteur : courbe d'étalonnage")])]
