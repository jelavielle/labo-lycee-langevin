from tb import *

VIDEOS = [("P116V1", "Rappels de maths : équation d’une droite affine"),
          ("P116V2", "Rappels de 2de : lois des circuits et loi d’Ohm"),
          ("P116V3", "Porteurs de charge et intensité"),
          ("P116V4", "Le modèle du générateur réel"),
          ("P116V5", "Puissance, effet Joule et rendement")]
C = 16


class P116V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Droite affine"
    SPEC = [("g", {"xr": [0, 5, 1], "yr": [0, 5, 1], "xl": "I", "yl": "U", "f": [(lambda i: 4.5 - 0.6 * i, BLEU, r"U=E-r\,I")], "dom": [0, 5], "labx": 0.5,
                   "leg": r"$y = a\,x + b$ : $b$ est l'ordonnée à l'origine, $a$ le coefficient directeur (ici négatif)."}),
            ("b", [r"y=ax+b", tx("$b$ : valeur en $x = 0$ ; $a$ : pente")])]


class P116V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Lois des circuits"
    SPEC = [("t", "Ce qu'il faut savoir"), ("c", [tx("Loi des nœuds : somme des intensités entrantes = sortantes"), tx("Loi des mailles : somme algébrique des tensions nulle"), tx(r"Loi d'Ohm : $U = R\,I$")], {"size": 40}),
            ("b", [r"U=RI", tx("Nœuds et mailles")])]


class P116V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Porteurs de charge et intensité"
    SPEC = [("t", "Dans une solution et dans un circuit"),
            ("c", [tx("Dans une solution, ce sont les ions qui portent le courant."), tx("Sens conventionnel : de la borne $+$ vers la borne $-$ à l'extérieur du générateur.")], {"size": 40}),
            ("e",), ("t", "L'intensité, un débit de charges"),
            ("d", [(r"Q=N\,e", r"$Q$ : charge transportée par $N$ électrons, en coulombs."), (r"I=\frac{N\,e}{\Delta t}", r"$e = 1{,}60\times10^{-19}$ C : charge élémentaire.")]),
            ("b", [r"I=\frac{Q}{\Delta t}", r"e=1{,}60\times10^{-19}\ \mathrm{C}"])]


class P116V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Le générateur réel"
    SPEC = [("t", "La caractéristique d'une pile"),
            ("g", {"xr": [0, 5, 1], "yr": [0, 5, 1], "xl": "I", "yl": "U", "f": [(lambda i: 4.5 - 0.6 * i, BLEU, None)], "dom": [0, 5],
                   "leg": "La tension aux bornes d'une pile diminue quand elle débite plus de courant."}),
            ("e",), ("t", "Le modèle"),
            ("c", [r"U=E-r\,I"], {"size": 64, "align": ORIGIN}),
            ("l", r"$E$ : force électromotrice (tension à vide) ; $r$ : résistance interne (en ohms)."),
            ("b", [r"U=E-rI", tx("$E$ : tension à vide ; $r$ : résistance interne")])]


class P116V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Puissance, effet Joule et rendement"
    SPEC = [("t", "Puissance et énergie électriques"), ("c", [r"P=U\times I", r"E=P\times\Delta t"], {"size": 56, "align": ORIGIN}),
            ("e",), ("t", "L'effet Joule"), ("c", [r"P_J=R\,I^{2}"], {"size": 60, "align": ORIGIN}),
            ("l", "Un conducteur ohmique convertit toute l'énergie électrique reçue en énergie thermique."),
            ("e",), ("t", "Bilan d'un générateur"),
            ("d", [(r"E\,I=U\,I+r\,I^{2}", "Puissance fournie = puissance utile + pertes par effet Joule interne."),
                   (r"\eta=\frac{P_{\text{utile}}}{P_{\text{reçue}}}=\frac{U}{E}", "Rendement du générateur.")]),
            ("b", [r"P=UI", r"P_J=RI^2", r"\eta=\frac{P_u}{P_r}"])]
