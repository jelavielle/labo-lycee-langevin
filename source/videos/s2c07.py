from tb import *

VIDEOS = [("S207V1", "Rappels de maths : écriture scientifique et calculatrice"),
          ("S207V2", "Rappels du collège : réactifs et produits"),
          ("S207V3", "La mole"),
          ("S207V4", "Transformation chimique et équation"),
          ("S207V5", "Réactif limitant"),
          ("S207V6", "Transformations physiques et nucléaires")]
C = 7


class S207V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Calculer avec de grands nombres"
    SPEC = [("d", [(r"\frac{3{,}0\times10^{24}}{6{,}02\times10^{23}}", "On sépare les nombres et les puissances de 10…"), (r"\frac{3{,}0}{6{,}02}\times10^{24-23}\approx0{,}50\times10", "…on calcule chaque partie…"), (r"5{,}0", "…et on regroupe.")]),
            ("b", [tx("Séparer mantisses et puissances de 10")])]


class S207V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels du collège", "Réactifs et produits"
    SPEC = [("c", [tx("Les réactifs disparaissent, les produits apparaissent."), tx("La masse totale se conserve.")], {"size": 42}), ("b", [tx("Conservation de la masse")])]


class S207V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La mole"
    SPEC = [("t", "À partir de la masse d'un échantillon"), ("d", [(r"n=\frac{m}{m_{\text{entité}}\times N_A}", "La masse de l'échantillon divisée par celle d'une entité donne $N$."),
                                                  (r"n=\frac{18\ \mathrm{g}}{2{,}99\times10^{-23}\ \mathrm{g}\times6{,}02\times10^{23}\ \mathrm{mol^{-1}}}=1{,}0\ \mathrm{mol}", "Exemple : 18 g d'eau.")]),
            ("b", [r"n=\frac N{N_A}", r"N_A=6{,}02\times10^{23}\ \mathrm{mol^{-1}}"])]


class S207V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Transformation chimique et équation"
    SPEC = [("t", "Ajuster une équation"), ("d", [(r"\ce{C + O2 -> CO2}", "Déjà équilibrée."), (r"\ce{H2 + O2 -> H2O}", "Il manque un oxygène à droite…"), (r"\ce{2\,H2 + O2 -> 2\,H2O}", "…on ajuste les coefficients.")]),
            ("l", "Une transformation chimique peut être exothermique (elle libère de l'énergie) ou endothermique."), ("b", [tx("Conservation des éléments et des charges"), tx("Exo- ou endothermique")])]


class S207V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Réactif limitant"
    SPEC = [("t", "Le trouver par le calcul"),
            ("d", [(r"\ce{2\,H2 + O2 -> 2\,H2O}", "Avec 3 mol de dihydrogène et 2 mol de dioxygène, on divise par les coefficients."), (r"\frac{3}{2}=1{,}5\ <\ \frac{2}{1}=2", "Le plus petit rapport désigne le limitant : ici le dihydrogène.")]),
            ("b", [tx("Limitant : plus petit rapport $n/\\text{coefficient}$")])]


class S207V6(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Transformations physiques et nucléaires"
    SPEC = [("t", "Une transformation nucléaire : la fusion"),
            ("c", [r"{}^{2}_{1}\mathrm{H}+{}^{3}_{1}\mathrm{H}\ \to\ {}^{4}_{2}\mathrm{He}+{}^{1}_{0}\mathrm{n}"], {"top": UP * 0.6, "size": 54, "align": ORIGIN}),
            ("l", "Une équation nucléaire conserve le nombre de nucléons A et le nombre de charge Z."),
            ("b", [tx("Physique : mêmes espèces ; chimique : mêmes éléments"), tx("Nucléaire : les éléments changent, $A$ et $Z$ se conservent")])]
