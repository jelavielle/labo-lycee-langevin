from tb import *

VIDEOS = [("P108V1", "Rappels de maths : préfixes de comptage et inverses"),
          ("P108V2", "Rappels de 2de : formules brutes et isomères"),
          ("P108V3", "Chaînes carbonées et formules topologiques"),
          ("P108V4", "Groupes caractéristiques et nomenclature"),
          ("P108V5", "Identifier une molécule par spectroscopie infrarouge")]
C = 8


class P108V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Compter les carbones"
    SPEC = [("t", "Les préfixes"),
            ("c", [tx("1 : méth \\quad 2 : éth \\quad 3 : prop \\quad 4 : but"), tx("5 : pent \\quad 6 : hex \\quad 7 : hept \\quad 8 : oct")], {"size": 42, "align": ORIGIN}),
            ("e",), ("t", "Le nombre d'onde"), ("d", [(r"\sigma=\frac{1}{\lambda}", r"Inverse de la longueur d'onde, en $\mathrm{cm^{-1}}$ en spectroscopie IR.")]),
            ("b", [tx("méth, éth, prop, but, pent, hex"), r"\sigma=\frac1\lambda"])]


class P108V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "Formules et isomères"
    AVANT = [("t", "Formule brute et formule semi-développée"),
             ("c", [tx("La formule brute donne la nature et le nombre des atomes."), tx("La formule semi-développée montre comment ils sont liés."),
                    tx("Isomères : même formule brute, enchaînements d'atomes différents")], {"size": 40})]
    TITRE_ANIM = "Deux isomères de formule brute C₄H₁₀"
    SPEC = [("t", "Un autre exemple"),
            ("c", [r"\mathrm{C_2H_6O}", r"\mathrm{CH_3-CH_2-OH}\qquad\mathrm{CH_3-O-CH_3}"], {"size": 50, "align": ORIGIN}),
            ("l", "À gauche, l'éthanol ; à droite, le méthoxyméthane."),
            ("b", [tx("Isomères : même formule brute, formules développées différentes")])]


class P108V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Chaînes carbonées et formules topologiques"

    def topo(self):
        z = VMobject(color=WHITE, stroke_width=5).set_points_as_corners([[-2.4, -0.3, 0], [-1.2, 0.4, 0], [0, -0.3, 0], [1.2, 0.4, 0], [2.4, -0.3, 0]])
        self.play(Create(z))
        b = Line([0, -0.3, 0], [0, -1.5, 0], color=WHITE, stroke_width=5)
        self.play(Create(b))
        self.legende("Chaque extrémité et chaque sommet est un atome de carbone ; les H liés aux carbones ne sont pas écrits.")
        self.play(Write(tx("2-méthylpentane", 38, JAUNE).shift(UP * 1.6)))

    SPEC = [("t", "Lire une formule topologique"), ("x", topo),
            ("c", [tx("Chaîne linéaire, ramifiée ou cyclique"), tx("Saturée (liaisons simples) ou insaturée (C=C)")], {"top": DOWN * 2.0}),
            ("b", [tx("Topologique : zigzag, sommets = C, H implicites"), tx("Chaîne linéaire, ramifiée, cyclique")])]


class P108V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Groupes caractéristiques et nomenclature"
    SPEC = [("t", "Quatre familles"),
            ("c", [tx(r"alcool : $-\mathrm{OH}$ \quad suffixe -ol"), tx(r"aldéhyde : $-\mathrm{CHO}$ \quad suffixe -al"), tx(r"cétone : $\mathrm{C=O}$ dans la chaîne \quad suffixe -one"),
                   tx(r"acide carboxylique : $-\mathrm{COOH}$ \quad acide …-oïque")], {"size": 40}),
            ("e",), ("t", "Nommer"),
            ("d", [(r"\mathrm{CH_3-CH_2-CH_2-OH}", "Chaîne de 3 carbones, groupe hydroxyle en position 1…"), (r"\text{propan-1-ol}", "…propan-1-ol."),
                   (r"\mathrm{CH_3-CO-CH_3}", "Cétone à 3 carbones…"), (r"\text{propanone}", "…propanone (acétone).")]),
            ("b", [tx("Groupe $\\Rightarrow$ famille $\\Rightarrow$ suffixe"), tx("Numéroter pour donner le plus petit indice au groupe")])]


class P108V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Spectroscopie infrarouge"
    SPEC = [("t", "Repérer les bandes caractéristiques"),
            ("c", [tx(r"O–H (alcool) : bande large vers $3\,200$–$3\,400\ \mathrm{cm^{-1}}$"), tx(r"O–H (acide) : très large, $2\,500$–$3\,200\ \mathrm{cm^{-1}}$"),
                   tx(r"C=O : bande fine et intense vers $1\,650$–$1\,750\ \mathrm{cm^{-1}}$"), tx(r"C–H : vers $2\,900\ \mathrm{cm^{-1}}$")], {"size": 38}),
            ("l", "Un spectre avec une bande C=O et sans bande O–H : aldéhyde ou cétone. Avec les deux : acide carboxylique."),
            ("b", [tx("Spectre IR : liaisons présentes $\\Rightarrow$ famille"), tx("O–H large ; C=O fine et intense")])]
