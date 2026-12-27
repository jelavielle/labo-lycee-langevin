from tb import *

VIDEOS = [("S202V1", "Rappels de maths : proportionnalité et produit en croix"),
          ("S202V2", "Rappels du collège : dissolution et solubilité"),
          ("S202V3", "Solution, soluté, solvant et concentration en masse"),
          ("S202V4", "Préparer une solution par dissolution"),
          ("S202V5", "La dilution")]
C = 2


class S202V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Produit en croix"
    SPEC = [("d", [(r"\frac{a}{b}=\frac{c}{d}", "Deux rapports égaux…"), (r"a\times d=b\times c", "…les produits en croix sont égaux."), (r"a=\frac{b\times c}{d}", r"On isole l'inconnue $a$.")]),
            ("b", [r"\frac ab=\frac cd\iff ad=bc"])]


class S202V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels du collège", "Dissolution et solubilité"
    SPEC = [("c", [tx("Le sucre se dissout dans l'eau : il disparaît à l'œil mais reste présent."), tx("La masse se conserve lors d'une dissolution."), tx("Au-delà d'une certaine quantité, la solution est saturée.")], {"size": 40}),
            ("b", [tx("Dissolution : conservation de la masse"), tx("Saturation : plus rien ne se dissout")])]


class S202V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Solution et concentration en masse"
    SPEC = [("t", "Vocabulaire"), ("c", [tx("Soluté : espèce dissoute ; solvant : espèce majoritaire"), tx("Solution aqueuse : le solvant est l'eau")], {"size": 42}),
            ("e",), ("t", "La concentration en masse"),
            ("d", [(r"C_m=\frac{m_{\text{soluté}}}{V_{\text{solution}}}", r"En $\mathrm{g\cdot L^{-1}}$."), (r"C_m=\frac{5{,}0\ \mathrm{g}}{0{,}250\ \mathrm{L}}=20\ \mathrm{g\cdot L^{-1}}", "Exemple.")]),
            ("l", "Ne pas confondre avec la masse volumique : on divise par le volume de solution, et on ne compte que la masse du soluté."),
            ("b", [r"C_m=\frac{m}{V}", tx("Solubilité : concentration en masse maximale")])]


class S202V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Préparer une solution par dissolution"
    SPEC = [("t", "Le protocole"),
            ("c", [tx("1. Calculer et peser la masse $m = C_m \\times V$."), tx("2. L'introduire dans une fiole jaugée avec un entonnoir, rincer."), tx("3. Remplir aux trois quarts, agiter pour dissoudre."),
                   tx("4. Compléter jusqu'au trait de jauge, boucher, homogénéiser.")], {"size": 38}),
            ("l", "Le bas du ménisque doit être sur le trait de jauge, l'œil à sa hauteur."),
            ("b", [r"m=C_m\times V", tx("Fiole jaugée : volume précis")])]


class S202V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La dilution"
    SPEC = [("t", "Ajouter du solvant"),
            ("d", [(r"m_{\text{mère}}=m_{\text{fille}}", "La masse de soluté prélevée ne change pas."), (r"C_0\times V_0=C_1\times V_1", "Relation de la dilution."),
                   (r"F=\frac{C_0}{C_1}=\frac{V_1}{V_0}", "Facteur de dilution.")]),
            ("l", "Diluer 10 fois : prélever 10,0 mL à la pipette jaugée et compléter à 100,0 mL en fiole jaugée."),
            ("b", [r"C_0V_0=C_1V_1", r"F=\frac{C_0}{C_1}=\frac{V_1}{V_0}"])]
