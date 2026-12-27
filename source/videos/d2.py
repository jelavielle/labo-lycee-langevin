from tb import *
# STI2D (Première et Terminale) : vidéos propres à la filière (les autres chapitres réutilisent celles de spé)

VIDEOS = [("DT01V1", "Chaîne énergétique et rendement"),
          ("DT03V1", "Changements d’état et énergie de changement d’état"),
          ("DT05V1", "Énergie mécanique de rotation : couple et puissance"),
          ("DT12V1", "Transmettre une information : modulation"),
          ("DT13V1", "Signaux périodiques : valeur moyenne et valeur efficace"),
          ("DT15V1", "Énergie nucléaire : fission, fusion et défaut de masse"),
          ("DT16V1", "Le transport de l’électricité"),
          ("DP10V1", "Familles de matériaux et choix d’un matériau"),
          ("DP12V1", "Corrosion et protection des métaux")]


class DT01V1(Auto):
    CHAP, KICK, TITRE = "STI2D", "Énergie", "Chaîne énergétique et rendement"

    def chaine(self):
        boxes = VGroup(*[RoundedRectangle(width=2.6, height=1.1, corner_radius=0.15, color=c) for c in (BLEU, ORANGE, VERT)]).arrange(RIGHT, buff=1.4)
        labs = VGroup(*[tx(t, 28).move_to(b) for t, b in zip(["réseau", "moteur", "ventilateur"], boxes)])
        ar = VGroup(Arrow(boxes[0].get_right(), boxes[1].get_left(), color=JAUNE), Arrow(boxes[1].get_right(), boxes[2].get_left(), color=JAUNE))
        lo = Arrow(boxes[1].get_bottom(), boxes[1].get_bottom() + DOWN * 1.2, color=ROUGE)
        self.play(LaggedStart(*[FadeIn(b) for b in boxes], lag_ratio=0.3), Write(labs))
        self.play(GrowArrow(ar[0]), Write(tx("électrique", 24, JAUNE).next_to(ar[0], UP)))
        self.play(GrowArrow(ar[1]), Write(tx("mécanique", 24, JAUNE).next_to(ar[1], UP)))
        self.play(GrowArrow(lo), Write(tx("thermique (pertes)", 24, ROUGE).next_to(lo, DOWN)))

    SPEC = [("t", "Une chaîne de conversions"), ("x", chaine),
            ("c", [r"\eta=\frac{P_{\text{utile}}}{P_{\text{reçue}}}\qquad\eta_{\text{global}}=\eta_1\times\eta_2"], {"top": UP * 3.0, "size": 44, "align": ORIGIN}),
            ("b", [r"\eta=\frac{P_u}{P_r}", r"\eta_{global}=\eta_1\eta_2", r"E=P\,\Delta t"])]


class DT03V1(Auto):
    CHAP, KICK, TITRE = "STI2D", "Énergie", "Changements d'état"
    SPEC = [("g", {"xr": [0, 12, 2], "yr": [-20, 110, 20], "xl": "t", "yl": r"\theta", "f": [(lambda t: -20 + 20 * t if t < 1 else (0 if t < 4 else (min(100, 25 * (t - 4)) if t < 10 else 100)), BLEU, None)], "dom": [0, 12],
                   "leg": "Deux paliers : fusion à 0 °C et ébullition à 100 °C. L'énergie reçue sert à changer d'état, pas à chauffer."}),
            ("c", [r"Q=m\,L\qquad Q=m\,c\,\Delta\theta"], {"top": DOWN * 0.4, "size": 50, "align": ORIGIN}),
            ("b", [r"Q=mL", r"Q=mc\Delta\theta", tx("Eau : $L_{fus} = 334$ kJ/kg ; $L_{vap} = 2\\,260$ kJ/kg")])]


class DT05V1(Auto):
    CHAP, KICK, TITRE = "STI2D", "Mouvement", "Rotation : couple et puissance"
    SPEC = [("c", [r"M=F\times d", r"P=C\times\omega", r"\omega=2\pi n\quad(n\ \text{en tours par seconde})", r"E_c=\tfrac12 J\,\omega^{2}"], {"size": 46}),
            ("l", r"Le couple $C$ ($\mathrm{N\cdot m}$) fait tourner ; la vitesse angulaire $\omega$ s'exprime en $\mathrm{rad\cdot s^{-1}}$ ; $J$ est le moment d'inertie."),
            ("b", [r"P=C\,\omega", r"\omega=2\pi n", r"E_c=\tfrac12J\omega^2"])]


class DT12V1(Auto):
    CHAP, KICK, TITRE = "STI2D", "Ondes", "Modulation"
    SPEC = [("g", {"xr": [0, 10, 2], "yr": [-1.6, 1.6, 1], "xl": "t", "yl": "s", "f": [(lambda t: (1 + 0.5 * np.sin(0.8 * t)) * np.sin(8 * t), BLEU, None)], "dom": [0, 10],
                   "leg": "Modulation d'amplitude : l'information (lente) fait varier l'amplitude d'une porteuse de haute fréquence."}),
            ("l", "Modulation de fréquence (FM) : c'est la fréquence de la porteuse qui varie. Le signal numérique code l'information en bits."),
            ("b", [tx("Porteuse haute fréquence + information"), tx("AM : amplitude ; FM : fréquence"), tx("Débit binaire en bit/s")])]


class DT13V1(Auto):
    CHAP, KICK, TITRE = "STI2D", "Énergie", "Valeur moyenne et valeur efficace"
    SPEC = [("g", {"xr": [0, 40, 10], "yr": [-1.6, 1.6, 1], "xl": r"t\ (\mathrm{ms})", "yl": "u", "f": [(lambda t: 1.414 * np.sin(2 * np.pi * t / 20), BLEU, None), (lambda t: 1.0, JAUNE, r"U_{eff}")], "dom": [0, 40], "labx": 0.9,
                   "leg": "Réseau : 50 Hz, période 20 ms. Valeur moyenne nulle ; valeur efficace = valeur maximale / racine de 2."}),
            ("c", [r"U_{eff}=\frac{U_{max}}{\sqrt2}\qquad P=U_{eff}\,I_{eff}\ \text{(résistance)}"], {"top": DOWN * 0.6, "size": 46, "align": ORIGIN}),
            ("b", [r"U_{eff}=\frac{U_{max}}{\sqrt2}", tx("Réseau : 230 V efficaces, 50 Hz")])]


class DT15V1(Auto):
    CHAP, KICK, TITRE = "STI2D", "Énergie", "Énergie nucléaire"
    SPEC = [("c", [r"{}^{1}_{0}\mathrm{n}+{}^{235}_{92}\mathrm{U}\to{}^{94}_{38}\mathrm{Sr}+{}^{140}_{54}\mathrm{Xe}+2\,{}^{1}_{0}\mathrm{n}", tx("Fission : un noyau lourd se casse ; les neutrons émis entretiennent une réaction en chaîne.")], {"size": 42, "align": ORIGIN}),
            ("d", [(r"E=|\Delta m|\,c^{2}", "La masse des produits est un peu plus faible : la différence est convertie en énergie."), (r"\Delta m=10^{-3}\ \mathrm{kg}\ \Rightarrow\ E=9\times10^{13}\ \mathrm{J}", "Un gramme de masse convertie suffit à alimenter une ville pendant des heures.")]),
            ("l", "Fusion : deux noyaux légers s'assemblent (Soleil, ITER)."),
            ("b", [r"E=|\Delta m|c^2", tx("Fission : noyau lourd ; fusion : noyaux légers")])]


class DT16V1(Auto):
    CHAP, KICK, TITRE = "STI2D", "Énergie", "Transport de l'électricité"
    SPEC = [("d", [(r"P_J=R\,I^{2}", "Les lignes perdent de l'énergie par effet Joule."), (r"I=\frac{P}{U}", "À puissance transportée égale, une tension plus élevée réduit l'intensité…"),
                   (r"P_J=R\,\frac{P^{2}}{U^{2}}", "…donc les pertes : on transporte sous haute tension (400 kV).")]),
            ("l", "Des transformateurs élèvent la tension à la sortie des centrales et l'abaissent près des consommateurs (230 V)."),
            ("b", [r"P_J=RI^2", tx("Haute tension : moins de pertes"), tx("Transformateur : change la tension alternative")])]


class DP10V1(Auto):
    CHAP, KICK, TITRE = "STI2D", "Matière", "Familles de matériaux"
    SPEC = [("c", [tx("Métalliques : conducteurs, ductiles (acier, aluminium, cuivre)."), tx("Organiques : légers, isolants (bois, plastiques)."), tx("Minéraux : durs, fragiles (verre, céramique, béton)."), tx("Composites : association de matériaux (fibre de carbone).")], {"size": 38}),
            ("l", "On choisit un matériau d'après un cahier des charges : propriétés mécaniques, thermiques, électriques, coût et recyclage."),
            ("b", [tx("Métalliques, organiques, minéraux, composites"), tx("Choix : cahier des charges et cycle de vie")])]


class DP12V1(Auto):
    CHAP, KICK, TITRE = "STI2D", "Matière", "Corrosion et protection"
    SPEC = [("c", [ce(r"Fe -> Fe^{2+} + 2e-", 48), ce(r"O2 + 2\,H2O + 4e- -> 4\,HO-", 48)], {"align": ORIGIN}),
            ("l", "La corrosion est une oxydation du métal par le dioxygène et l'eau."),
            ("l", "Protections : peinture, galvanisation (zinc), anode sacrificielle (un métal plus réducteur s'oxyde à la place du fer)."),
            ("b", [tx("Corrosion : oxydation du métal"), tx("Anode sacrificielle : métal plus réducteur")])]
