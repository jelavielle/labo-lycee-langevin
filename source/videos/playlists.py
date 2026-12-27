"""Listes de lecture par niveau : chaque chapitre du site reçoit ses vidéos (propres ou reprises d'un autre niveau)."""
import re, glob, json, os

HERE = os.path.dirname(os.path.abspath(__file__))


def titres():
    T = {}
    for f in glob.glob(os.path.join(HERE, "*.py")):
        s = open(f).read()
        if "VIDEOS = [" not in s:
            continue
        bloc = s.split("VIDEOS = [", 1)[1].split("]\n", 1)[0]
        for i, t in re.findall(r'\("([A-Z][A-Z0-9]*V\d+)",\s*"([^"]+)"\)', bloc):
            T[i] = t
    return T


def auto(prefix, n):
    return [i for i in sorted(TIT) if re.fullmatch(prefix + r"%02dV\d+" % n, i)]


TIT = titres()
TSPE = ['Réactions acide-base', 'Méthodes d’analyse physique', 'Méthodes d’analyse chimique', 'Radioactivité', 'Évolution temporelle d’une transformation', 'Cinématique du point', 'Forces et champ uniforme', 'Lois de Kepler', 'Évolution spontanée d’un système', 'Force des acides et des bases', 'Ondes mécaniques et lumineuses', 'Structure et optimisation en chimie organique', 'Thermodynamique', 'Dynamique d’un système électrique', 'Lunette astronomique', 'La lumière : un flux de photons', 'Mécanique des fluides']
P1 = ['La mole', 'Tableau d’avancement et dosage par étalonnage', 'Oxydoréduction et titrage', 'Vision et couleurs', 'Modèle ondulatoire et particulaire de la lumière', 'Lentilles minces', 'Structure et polarité des molécules', 'Composés organiques', 'Ondes mécaniques', 'Mouvement d’un système', 'Énergie mécanique', 'Combustion et énergie chimique', 'Cohésion et solubilité', 'Synthèse organique', 'Interactions et champs', 'Énergie électrique', 'Fluides au repos']
S2 = ['Corps purs et mélanges', 'Solutions aqueuses', 'Décrire un mouvement', 'Modéliser une action mécanique', 'Les atomes', 'Structure électronique et stabilité', 'Compter et transformer la matière', 'Le son', 'Optique', 'Signaux électriques']

L = lambda s: s.split()
LEVELS = [
    ("tspe", "Terminale spé", "chapitres/ch{:02d}.html", [(f"{n:02d}", n, t, [i for i in sorted(TIT) if re.fullmatch(r"C%02dV\d+" % n, i)]) for n, t in enumerate(TSPE, 1)]),
    ("p1spe", "Première spé", "premiere/ch{:02d}.html", [(f"{n:02d}", n, t, auto("P1", n)) for n, t in enumerate(P1, 1)]),
    ("seconde", "Seconde", "seconde/ch{:02d}.html", [(f"{n:02d}", n, t, auto("S2", n)) for n, t in enumerate(S2, 1)]),
    ("tstl", "Terminale STL", "terminale-stl/{}.html", [
        ("pcm01", "PCM 1", "Stéréochimie", L("TLP01V1 TLP01V2 P108V3")), ("pcm02", "PCM 2", "Acides et bases en solution aqueuse", L("C01V3 C01V4 C10V3 C10V4 C10V5")),
        ("pcm03", "PCM 3", "Oxydoréduction et piles", L("C09V2 C09V4 C09V5 C09V6")), ("pcm04", "PCM 4", "Cinétique chimique", L("C05V3 C05V4 C05V5 C05V6")),
        ("pcm05", "PCM 5", "Radioactivité", L("C04V2 C04V3 C04V4 C04V5")), ("pcm06", "PCM 6", "Mouvements et interactions", L("C06V3 C07V3 C07V4 C07V5 C08V4")),
        ("pcm07", "PCM 7", "Énergie mécanique", L("C07V6 P111V3 P111V5")), ("pcm08", "PCM 8", "Énergie chimique", L("TLP08V1 TLP08V2 P112V4")),
        ("pcm09", "PCM 9", "Énergie électrique", L("C14V3 C14V4 C14V5 P116V5")), ("pcm10", "PCM 10", "Énergie et ondes", L("C16V2 C16V3 C16V4 C16V5")),
        ("spcl01", "SPCL 1", "Dosages : pH-métrie, conductimétrie, potentiométrie", L("C03V3 C03V4 C03V5 C02V4")), ("spcl02", "SPCL 2", "Solubilité et précipitation", L("TLS02V1 TLS02V2")),
        ("spcl03", "SPCL 3", "Synthèses et spectroscopies", L("C12V5 C02V5 TLS03V1")), ("spcl04", "SPCL 4", "Mécanismes et stéréochimie", L("TLS04V1 C05V6 TLP01V2")),
        ("spcl05", "SPCL 5", "Oscillateurs et ondes", L("TLS05V1 C11V2")), ("spcl06", "SPCL 6", "Des ondes pour mesurer", L("C11V6 C11V3")),
        ("spcl07", "SPCL 7", "Des ondes pour observer", L("TLS07V1 C11V4 C11V5 C15V3")), ("spcl08", "SPCL 8", "Transmettre et stocker l’information", L("TLS08V1 DT12V1")),
        ("spcl09", "SPCL 9", "Régulation", L("TLS09V1 PLS11V1")), ("spcl10", "SPCL 10", "Transferts thermiques", L("C13V4 C13V5 C13V6")),
        ("spcl11", "SPCL 11", "Fluides et distillation", L("C17V2 C17V4 C17V5"))]),
    ("pstl", "Première STL", "premiere-stl/{}.html", [
        ("pcm01", "PCM 1", "Mesure et incertitudes", L("PLP01V1 PLP01V2")), ("pcm02", "PCM 2", "Structure des molécules et interactions", L("P107V3 P107V4 P107V5 P113V3")),
        ("pcm03", "PCM 3", "Molécules organiques et chiralité", L("P108V3 P108V4 TLP01V2")), ("pcm04", "PCM 4", "Solvants, solutés et solutions", L("P113V4 P113V5 S202V3 S202V5")),
        ("pcm05", "PCM 5", "Acides et bases", L("C01V3 C01V4 C10V5")), ("pcm06", "PCM 6", "Cinétique d’une transformation", L("C05V3 C05V4")),
        ("pcm07", "PCM 7", "Décrire un mouvement", L("C06V2 C06V3 C06V5")), ("pcm08", "PCM 8", "Lois de Newton, frottements et viscosité", L("C07V3 PLP08V1")),
        ("pcm09", "PCM 9", "Énergie cinétique, travail et puissance", L("P111V3 P111V4")), ("pcm10", "PCM 10", "Ondes mécaniques et sonores", L("P109V3 P109V5 C11V3")),
        ("pcm11", "PCM 11", "Ondes électromagnétiques et photons", L("P105V3 P105V4 P105V5")), ("spcl01", "SPCL 1", "Sécurité au laboratoire et chimie verte", L("PLS01V1")),
        ("spcl02", "SPCL 2", "Synthèse d’un composé organique", L("P114V3 P114V4 P114V5")), ("spcl03", "SPCL 3", "Réactions de synthèse", L("C12V4 C12V5")),
        ("spcl04", "SPCL 4", "Analyses physico-chimiques", L("PLS04V1 P114V2 P108V5")), ("spcl05", "SPCL 5", "Dosages par étalonnage", L("P102V5 C02V3 C02V4")),
        ("spcl06", "SPCL 6", "Dosages par titrage", L("P103V4 P103V5 C03V3")), ("spcl07", "SPCL 7", "Image, couleur et vision", L("P104V3 P104V4 P104V5")),
        ("spcl08", "SPCL 8", "Lentilles minces et focométrie", L("P106V3 P106V4 P106V5")), ("spcl09", "SPCL 9", "L’appareil photographique numérique", L("PLS09V1")),
        ("spcl10", "SPCL 10", "Instruments et chaîne de mesure", L("PLS10V1")), ("spcl11", "SPCL 11", "Régulation tout ou rien", L("PLS11V1"))]),
    ("tsti", "Terminale STI2D", "terminale-sti2d/c{:02d}.html", [(f"{n:02d}", n, t, L(v)) for n, (t, v) in enumerate([
        ("Puissance et énergie", "DT01V1 P116V5"), ("Conduction et résistance thermique", "C13V5"), ("Changements d’état et transferts thermiques", "DT03V1 C13V4"),
        ("Énergie transportée par la lumière", "C16V5 C16V2"), ("Énergie mécanique et rotation", "DT05V1 P111V5"), ("Principe fondamental de la dynamique et forces de frottement", "C07V3 PLP08V1"),
        ("Transformation chimique et générateurs électriques", "C09V4 C09V5 C09V6"), ("Réactions acido-basiques", "C01V3 C01V4"), ("Combustion et énergie thermique", "P112V3 P112V4"),
        ("Notions d’onde", "P109V3 P109V5"), ("Ondes sonores", "S208V3 C11V3"), ("Ondes électromagnétiques et transmission d’informations", "P105V3 DT12V1"),
        ("Signaux et énergie électrique", "DT13V1 P116V5"), ("Radioactivité et décroissance radioactive", "C04V3 C04V4 C04V5"), ("Énergie nucléaire", "DT15V1"),
        ("Transport d’électricité", "DT16V1"), ("Statique des fluides", "P117V5 C17V3")], 1)]),
    ("psti", "Première STI2D", "premiere-sti2d/c{:02d}.html", [(f"{n:02d}", n, t, L(v)) for n, (t, v) in enumerate([
        ("Mesure et incertitudes", "PLP01V1 PLP01V2"), ("L’énergie et ses enjeux", "DT01V1"), ("Énergie chimique et combustions", "P112V3 P112V4 P112V5"),
        ("Circuits électriques en courant continu", "S210V3 S210V4 S210V5 P116V5"), ("Signaux électriques périodiques", "DT13V1"), ("Énergie interne et transferts thermiques", "DT03V1 C13V5"),
        ("Mouvements et forces", "S203V4 S204V3 P110V4"), ("Énergie mécanique", "P111V3 P111V4 P111V5"), ("Énergie transportée par la lumière", "C16V5"),
        ("Matériaux et organisation de la matière", "DP10V1 P107V3"), ("Solutions et sécurité au laboratoire", "S202V3 S202V4 S202V5 P101V4"),
        ("Oxydoréduction, corrosion et piles", "P103V3 DP12V1 C09V4"), ("Notion d’onde", "P109V3 P109V5"), ("Ondes sonores", "S208V3 S208V4 C11V3"), ("Ondes électromagnétiques", "P105V3 P105V4")], 1)]),
]

if __name__ == "__main__":
    miss = sorted({i for _, _, _, ch in LEVELS for _, _, _, v in ch for i in v if i not in TIT})
    print("titres :", len(TIT), "| manquants :", miss)
    for k, n, _, ch in LEVELS:
        print(k, len(ch), "chapitres,", sum(len(v) for *_, v in ch), "vidéos")


def _col(prefix, titres):
    return [(f"{n:02d}", n, t, [i for i in sorted(TIT) if re.fullmatch(prefix + r"%02dV\d+" % n, i)]) for n, t in enumerate(titres, 1)]


COLLEGE = [
    ("c6", "6e", "", _col("K6", ['La matière qui nous entoure : états, masse et volume', 'Mélanges et solutions', 'Décrire un mouvement', 'L’énergie autour de nous', 'Lumière et son : des signaux'])),
    ("c5", "5e", "", _col("K5", ['États de la matière et changements d’état', 'Corps purs et mélanges', 'Dissolution et solubilité', 'Séparer les constituants d’un mélange', 'Décrire un mouvement : trajectoire et vitesse', 'Sources et formes d’énergie', 'Le circuit électrique : série et dérivation', 'La lumière : sources et propagation'])),
    ("c4", "4e", "", _col("K4", ['Molécules et atomes', 'Les transformations chimiques', 'La masse volumique', 'Acides, bases et pH', 'Vitesse et relativité du mouvement', 'Forces et actions mécaniques', 'Intensité et tension : les lois des circuits', 'Le son : émission, propagation, vitesse'])),
    ("c3", "3e", "", _col("K3", ['Structure de l’atome et ions', 'Identifier des ions, acides et métaux', 'L’Univers et ses éléments chimiques', 'Poids, masse et gravitation', 'Énergie cinétique et énergie de position', 'Résistance et loi d’Ohm', 'Puissance et énergie électriques', 'Signaux lumineux et sonores pour communiquer'])),
    ("maths", "Panneau maths", "", [("01", "Maths 1", "Proportionnalité et produit en croix", ["KM01V1", "KM01V2"]), ("02", "Maths 2", "Conversions", ["KM02V1"]), ("03", "Maths 3", "Isoler une grandeur", ["KM03V1"])]),
    ("dnb", "Brevet", "", [("01", "Méthode", "Rédiger une réponse au brevet", ["KB01V1"])]),
]
