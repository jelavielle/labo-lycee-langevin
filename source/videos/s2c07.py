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
    SPEC = [("t", "Compter par paquets"), ("d", [(r"n=\frac{N}{N_A}", r"$N_A = 6{,}02\times10^{23}\ \mathrm{mol^{-1}}$ : nombre d'entités dans une mole."),
                                                  (r"n=\frac{m}{m_{\text{entité}}\times N_A}", r"À partir de la masse d'un échantillon.")]),
            ("b", [r"n=\frac N{N_A}", r"N_A=6{,}02\times10^{23}\ \mathrm{mol^{-1}}"])]


class S207V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Transformation chimique et équation"
    SPEC = [("t", "Ajuster une équation"), ("d", [(r"\ce{C + O2 -> CO2}", "Déjà équilibrée."), (r"\ce{H2 + O2 -> H2O}", "Il manque un oxygène à droite…"), (r"\ce{2\,H2 + O2 -> 2\,H2O}", "…on ajuste les coefficients.")]),
            ("l", "Une transformation chimique peut être exothermique (elle libère de l'énergie) ou endothermique."), ("b", [tx("Conservation des éléments et des charges"), tx("Exo- ou endothermique")])]


class S207V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Réactif limitant"
    SPEC = [("t", "Qui s'épuise en premier ?"),
            ("c", [tx("Le réactif limitant est entièrement consommé ; il arrête la transformation."), tx("On compare les quantités introduites, en tenant compte des coefficients.")], {"size": 40}),
            ("d", [(r"\ce{2\,H2 + O2 -> 2\,H2O}", "Exemple : 3 mol de dihydrogène et 2 mol de dioxygène."), (r"\frac{3}{2}=1{,}5\ <\ \frac{2}{1}=2", "Le plus petit rapport désigne le limitant : ici le dihydrogène.")]),
            ("b", [tx("Limitant : plus petit rapport $n/\\text{coefficient}$")])]


class S207V6(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Transformations physiques et nucléaires"
    SPEC = [("c", [tx("Physique : changement d'état, l'espèce ne change pas."), tx("Chimique : les espèces changent, les éléments se conservent."), tx("Nucléaire : les noyaux changent, les éléments ne se conservent pas.")], {"size": 40}),
            ("c", [r"{}^{2}_{1}\mathrm{H}+{}^{3}_{1}\mathrm{H}\ \to\ {}^{4}_{2}\mathrm{He}+{}^{1}_{0}\mathrm{n}"], {"top": DOWN * 0.8, "size": 46, "align": ORIGIN}),
            ("l", "Une équation nucléaire conserve le nombre de nucléons A et le nombre de charge Z."), ("b", [tx("Physique, chimique, nucléaire"), tx("Nucléaire : conservation de $A$ et $Z$")])]
