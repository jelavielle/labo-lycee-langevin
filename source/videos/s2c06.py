from tb import *

VIDEOS = [("S206V1", "Rappels de maths : lire un tableau à double entrée"),
          ("S206V2", "Rappels du collège : ions et tableau périodique"),
          ("S206V3", "La configuration électronique"),
          ("S206V4", "Électrons de valence et familles"),
          ("S206V5", "Ions monoatomiques et molécules stables")]
C = 6


class S206V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Tableau à double entrée"
    SPEC = [("c", [tx("Une ligne et une colonne repèrent une case unique."), tx("Dans le tableau périodique : ligne = période, colonne = famille.")], {"size": 42}), ("b", [tx("Ligne $\\times$ colonne $\\Rightarrow$ une case")])]


class S206V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels du collège", "Ions et tableau périodique"
    SPEC = [("b", [tx("Ion : atome qui a gagné ou perdu des électrons"), tx("Cation : électrons perdus ; anion : électrons gagnés")])]


class S206V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La configuration électronique"
    SPEC = [("t", "Deux exemples"),
            ("c", [r"\mathrm{O}\ (Z=8)\ :\ 1s^{2}\,2s^{2}\,2p^{4}", r"\mathrm{Cl}\ (Z=17)\ :\ 1s^{2}\,2s^{2}\,2p^{6}\,3s^{2}\,3p^{5}"], {"size": 50, "align": ORIGIN, "top": UP * 1.4}),
            ("b", [tx("Ordre : $1s, 2s, 2p, 3s, 3p$"), tx("$s$ : 2 électrons max ; $p$ : 6")])]


class S206V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Électrons de valence et familles"
    AVANT = [("t", "La couche de valence"),
             ("c", [tx("Les électrons de valence sont ceux de la dernière couche occupée."), r"\mathrm{Na}\ :\ 1s^{2}\,2s^{2}\,2p^{6}\,3s^{1}"], {"size": 46, "align": ORIGIN}),
             ("l", "Le sodium a un seul électron de valence.")]
    TITRE_ANIM = "Les familles du tableau périodique"
    SPEC = [("b", [tx("Famille : même colonne, même nombre d'électrons de valence"), tx("Colonne 1 : alcalins ; 17 : halogènes ; 18 : gaz nobles")])]


class S206V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Vers la stabilité"
    AVANT = [("t", "Les gaz nobles"),
             ("c", [tx("Les gaz nobles ont une couche de valence pleine : ils sont très stables."), r"\mathrm{Ne}\ :\ 1s^{2}\,2s^{2}\,2p^{6}"], {"size": 46, "align": ORIGIN})]
    TITRE_ANIM = "Former des ions"
    SPEC = [("t", "Former des molécules"),
            ("c", [tx("Une liaison covalente est un doublet d'électrons mis en commun."), tx("Chaque atome gagne ainsi les électrons qui lui manquent.")], {"size": 40}),
            ("b", [tx("Stabilité : configuration du gaz noble le plus proche"), tx("Ions monoatomiques, liaisons covalentes")])]
