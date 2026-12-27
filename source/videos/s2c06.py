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
    SPEC = [("c", [tx("Un ion est un atome qui a gagné ou perdu des électrons."), tx(r"$\ce{Na+}$ : un électron perdu ; $\ce{Cl-}$ : un électron gagné.")], {"size": 42}), ("b", [tx("Cation : électrons perdus ; anion : gagnés")])]


class S206V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La configuration électronique"
    SPEC = [("t", "Remplir les sous-couches"),
            ("c", [r"1s\ \to\ 2s\ \to\ 2p\ \to\ 3s\ \to\ 3p", r"\mathrm{O}\ (Z=8)\ :\ 1s^{2}\,2s^{2}\,2p^{4}", r"\mathrm{Na}\ (Z=11)\ :\ 1s^{2}\,2s^{2}\,2p^{6}\,3s^{1}"], {"size": 46, "align": ORIGIN}),
            ("l", r"Une sous-couche $s$ contient au plus 2 électrons, une sous-couche $p$ au plus 6."),
            ("b", [tx("Ordre : $1s, 2s, 2p, 3s, 3p$"), tx("$s$ : 2 électrons max ; $p$ : 6")])]


class S206V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Électrons de valence et familles"
    SPEC = [("t", "La couche de valence"),
            ("c", [tx("Électrons de valence : ceux de la dernière couche occupée."), tx("Même colonne $\\Rightarrow$ même nombre d'électrons de valence $\\Rightarrow$ propriétés voisines."),
                   tx("Colonne 1 : alcalins ; 17 : halogènes ; 18 : gaz nobles.")], {"size": 40}),
            ("b", [tx("Famille : même colonne, même nombre d'électrons de valence")])]


class S206V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Vers la stabilité"
    SPEC = [("t", "La configuration des gaz nobles"),
            ("c", [tx("Les gaz nobles ont une couche de valence pleine : ils sont très stables."), tx(r"Les atomes forment des ions ou des liaisons pour acquérir cette configuration.")], {"size": 40}),
            ("c", [r"\mathrm{Na}\ (3s^1)\ \to\ \mathrm{Na^+}\qquad\mathrm{Cl}\ (3p^5)\ \to\ \mathrm{Cl^-}"], {"top": DOWN * 0.6, "size": 46, "align": ORIGIN}),
            ("l", "Dans une molécule, une liaison covalente est un doublet d'électrons mis en commun."),
            ("b", [tx("Stabilité : configuration du gaz noble le plus proche"), tx("Ions monoatomiques, liaisons covalentes")])]
