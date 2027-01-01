from tb import *

VIDEOS = [("P112V1", "Rappels de maths : proportionnalité et unités composées"),
          ("P112V2", "Rappels de 2de : la transformation chimique"),
          ("P112V3", "La combustion"),
          ("P112V4", "Énergie libérée et pouvoir calorifique"),
          ("P112V5", "Combustions et enjeux environnementaux")]
C = 12


class P112V1(Auto):
    CHAP, KICK, TITRE = C, "Rappels de maths", "Unités composées"
    SPEC = [("t", "Lire une unité composée"),
            ("c", [tx(r"$\mathrm{kJ\cdot kg^{-1}}$ : kilojoules par kilogramme"), tx(r"$\mathrm{kJ\cdot mol^{-1}}$ : kilojoules par mole")], {"size": 42}),
            ("d", [(r"Q=m\times PC", "Une grandeur « par kilogramme » se multiplie par une masse."), (r"Q=2{,}0\ \mathrm{kg}\times50\ \mathrm{MJ\cdot kg^{-1}}=100\ \mathrm{MJ}", "Exemple.")]),
            ("b", [tx("« par kg » $\\times$ kg ; « par mol » $\\times$ mol")])]


class P112V2(Auto):
    CHAP, KICK, TITRE = C, "Rappels de 2de", "La transformation chimique"
    SPEC = [("t", "Modéliser par une équation"), ("c", [ce(r"C3H8 + 5\,O2 -> 3\,CO2 + 4\,H2O", 50)], {"align": ORIGIN}),
            ("l", "Conservation des éléments : 3 C, 8 H et 10 O de chaque côté."), ("b", [tx("Équation ajustée : éléments et charges conservés")])]


class P112V3(Auto):
    CHAP, KICK, TITRE = C, "Cours", "La combustion"
    SPEC = [("t", "Le triangle du feu"),
            ("c", [tx("Un combustible (bois, gaz, alcool…)"), tx(r"Un comburant (le dioxygène de l'air)"), tx("Une énergie d'activation (étincelle, flamme)")], {"size": 42}),
            ("l", "Supprimer un des trois côtés éteint le feu : c'est le principe des extincteurs."),
            ("e",), ("t", "Combustion complète"),
            ("c", [ce(r"CH4 + 2\,O2 -> CO2 + 2\,H2O", 50), ce(r"C2H6O + 3\,O2 -> 2\,CO2 + 3\,H2O", 50)], {"align": ORIGIN}),
            ("l", r"Une combustion complète d'un composé organique donne du dioxyde de carbone et de l'eau."),
            ("b", [tx("Triangle du feu : combustible, comburant, énergie"), tx(r"Combustion complète : $\ce{CO2}$ et $\ce{H2O}$")])]


class P112V4(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Énergie libérée et pouvoir calorifique"
    SPEC = [("t", "Énergie molaire de combustion"),
            ("d", [(r"E=n\times E_{comb}", r"$E_{comb}$ en $\mathrm{kJ\cdot mol^{-1}}$ : énergie libérée par la combustion d'une mole."),
                   (r"PC=\frac{E_{comb}}{M}", r"On retrouve le pouvoir calorifique $PC$ avec la masse molaire $M$ en $\mathrm{kg\cdot mol^{-1}}$.")]),
            ("e",), ("t", "Les énergies de liaison"),
            ("l", "Casser des liaisons coûte de l'énergie, en former en libère. Le bilan donne l'énergie de réaction."),
            ("c", [r"E_r=\sum E_{\text{liaisons rompues}}-\sum E_{\text{liaisons formées}}"], {"size": 44, "align": ORIGIN}),
            ("l", r"$E_r < 0$ : réaction exothermique, elle libère de l'énergie."),
            ("b", [r"E=n\,E_{comb}", r"PC=\frac{E_{comb}}{M}", r"E_r=\sum E_{\text{rompues}}-\sum E_{\text{formées}}"])]


class P112V5(Auto):
    CHAP, KICK, TITRE = C, "Cours", "Combustions et environnement"
    SPEC = [("t", "Des enjeux"),
            ("c", [tx(r"Le $\ce{CO2}$ produit renforce l'effet de serre."), tx(r"Une combustion incomplète produit du monoxyde de carbone, toxique."),
                   tx("Les combustibles fossiles ne sont pas renouvelables à l'échelle humaine.")], {"size": 40}),
            ("l", "Les biocarburants recyclent du carbone déjà présent dans l'atmosphère, mais posent d'autres problèmes (surfaces cultivées)."),
            ("b", [tx(r"$\ce{CO2}$ : effet de serre ; $\ce{CO}$ : toxique"), tx("Fossiles : non renouvelables")])]
