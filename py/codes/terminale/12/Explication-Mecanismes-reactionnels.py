# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Mécanismes réactionnels et flèches courbes
# Niveau : Terminale spécialité (chapitre 12 : structure et optimisation)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Un mécanisme réactionnel est une suite d'actes élémentaires. Dans chaque
# acte, des liaisons se rompent et d'autres se forment : on le modélise par
# des FLÈCHES COURBES qui partent d'un SITE DONNEUR d'électrons (doublet non
# liant, liaison polarisée, double liaison) et vont vers un SITE ACCEPTEUR
# (atome portant une charge positive, partielle δ+ ou entière ⊕).
#
# Chaque acte est joué en 4 temps :
#   1. repérage des sites donneurs (rouge) et accepteurs (bleu), δ+ et δ− ;
#   2. tracé des flèches courbes ;
#   3. déplacement des doublets d'électrons le long des flèches : les
#      liaisons se forment et se rompent, les charges apparaissent ;
#   4. bilan de l'acte.
#
# Mécanismes : substitution (exemple du cours), réaction acide-base,
# saponification d'un ester, estérification catalysée par H⁺.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, RadioButtons
from matplotlib.transforms import Bbox
from matplotlib.textpath import TextPath

# ============================================================
# OUTILS DE DESCRIPTION DES MOLÉCULES
# ============================================================

def etat_(pos, liaisons, dnl, charges=None, delta=None):
    """Un état du système : positions des atomes, liaisons (a, b, ordre),
    doublets non liants {atome: [angles en degrés]}, charges et charges partielles."""
    return dict(pos={k: np.array(v, float) for k, v in pos.items()}, liaisons=liaisons,
                dnl=dnl, charges=charges or {}, delta=delta or {})

def dep(etat0, **chg):
    """Copie d'un état avec des modifications."""
    e = dict(pos=dict(etat0['pos']), liaisons=list(etat0['liaisons']), dnl=dict(etat0['dnl']),
             charges=dict(etat0['charges']), delta={})
    for k, v in chg.items():
        if k == 'pos':
            e['pos'].update({a: np.array(p, float) for a, p in v.items()})
        else:
            e[k] = v
    return e

# ------------------------------------------------------------
# 1. Substitution (exemple du cours) : 2-chloro-2-méthylpropane + HO⁻
# ------------------------------------------------------------
A_SUB = {'C': 'C', 'M1': 'H_3C', 'M2': 'CH_3', 'M3': 'CH_3', 'Cl': 'Cl', 'O': 'O', 'H': 'H'}
s0 = etat_({'C': (5, 5), 'M1': (3.3, 5), 'M2': (5, 6.6), 'M3': (5, 3.4), 'Cl': (6.6, 5),
            'O': (12.2, 5), 'H': (13.5, 5)},
           [('C', 'M1', 1), ('C', 'M2', 1), ('C', 'M3', 1), ('C', 'Cl', 1), ('O', 'H', 1)],
           {'Cl': [0, 90, 270], 'O': [90, 180, 270]}, {'O': '-'}, {'C': '+', 'Cl': '-'})
s1 = dep(s0, pos={'Cl': (9.0, 7.2)},
         liaisons=[('C', 'M1', 1), ('C', 'M2', 1), ('C', 'M3', 1), ('O', 'H', 1)],
         dnl={'Cl': [0, 90, 180, 270], 'O': [90, 180, 270]}, charges={'C': '+', 'Cl': '-', 'O': '-'})
s2 = dep(s1, pos={'O': (6.6, 5), 'H': (7.9, 5)},
         liaisons=[('C', 'M1', 1), ('C', 'M2', 1), ('C', 'M3', 1), ('C', 'O', 1), ('O', 'H', 1)],
         dnl={'Cl': [0, 90, 180, 270], 'O': [90, 270]}, charges={'Cl': '-'})
SUBSTITUTION = dict(
    atomes=A_SUB, etats=[s0, s1, s2],
    bilan=r"$\mathrm{(CH_3)_3C{-}Cl + HO^- \longrightarrow (CH_3)_3C{-}OH + Cl^-}$",
    actes=[
        dict(titre="Rupture de la liaison C–Cl", type="rupture de liaison",
             fleches=[(('liaison', 'C', 'Cl'), ('atome', 'Cl'), -0.6)],
             donneur=('liaison', 'C', 'Cl'), accepteur='Cl',
             texte=["Cl est plus électronégatif que C : la liaison C–Cl est polarisée,",
                    "Cl porte δ− et C porte δ+.",
                    "Le doublet de la liaison C–Cl part entièrement sur l'atome de chlore :",
                    "il se forme un carbocation (C⊕, lacune électronique) et un ion chlorure Cl⊖."]),
        dict(titre="Formation de la liaison C–O", type="formation de liaison",
             fleches=[(('dnl', 'O', 180), ('atome', 'C'), 0.45)],
             donneur=('dnl', 'O', 180), accepteur='C',
             texte=["Site donneur : un doublet non liant de l'ion hydroxyde HO⊖.",
                    "Site accepteur : le carbone du carbocation (charge ⊕).",
                    "Le doublet devient la nouvelle liaison C–O : on obtient l'alcool.",
                    "Le carbocation est un INTERMÉDIAIRE RÉACTIONNEL : formé à l'acte 1,",
                    "consommé à l'acte 2."]),
    ])

# ------------------------------------------------------------
# 2. Réaction acide-base : acide éthanoïque + ion hydroxyde
# ------------------------------------------------------------
A_AB = {'R': 'H_3C', 'C': 'C', 'O1': 'O', 'O2': 'O', 'H': 'H', 'O3': 'O', 'H3': 'H'}
a0 = etat_({'R': (2.6, 5), 'C': (4.2, 5), 'O1': (5.0, 6.3), 'O2': (5.0, 3.7), 'H': (6.3, 3.7),
            'O3': (9.2, 3.7), 'H3': (10.5, 3.7)},
           [('R', 'C', 1), ('C', 'O1', 2), ('C', 'O2', 1), ('O2', 'H', 1), ('O3', 'H3', 1)],
           {'O1': [30, 150], 'O2': [230, 300], 'O3': [90, 180, 270]}, {'O3': '-'},
           {'H': '+', 'O2': '-'})
a1 = dep(a0, pos={'H': (7.9, 3.7)},
         liaisons=[('R', 'C', 1), ('C', 'O1', 2), ('C', 'O2', 1), ('O3', 'H', 1), ('O3', 'H3', 1)],
         dnl={'O1': [30, 150], 'O2': [230, 300, 0], 'O3': [90, 270]}, charges={'O2': '-'})
ACIDE_BASE = dict(
    atomes=A_AB, etats=[a0, a1],
    bilan=r"$\mathrm{CH_3COOH + HO^- \longrightarrow CH_3COO^- + H_2O}$",
    actes=[
        dict(titre="Transfert d'un proton H⁺ (réaction acide-base)", type="acide-base",
             fleches=[(('dnl', 'O3', 180), ('atome', 'H'), 0.5),
                      (('liaison', 'O2', 'H'), ('atome', 'O2'), 0.6)],
             donneur=('dnl', 'O3', 180), accepteur='H',
             texte=["Une réaction acide-base est un transfert de proton H⁺.",
                    "La liaison O–H de l'acide est polarisée : H porte δ+.",
                    "1re flèche : un doublet non liant de HO⊖ attaque l'atome H (δ+) ;",
                    "2e flèche : le doublet de la liaison O–H part sur l'oxygène.",
                    "On obtient l'ion éthanoate (charge ⊖ sur O) et une molécule d'eau."]),
    ])

# ------------------------------------------------------------
# 3. Saponification d'un ester (mécanisme du cours)
# ------------------------------------------------------------
A_SAP = {'R': 'R', 'C': 'C', 'O1': 'O', 'O2': 'O', 'R2': "R'", 'O3': 'O', 'H3': 'H'}
p0 = etat_({'R': (2.6, 5), 'C': (4.2, 5), 'O1': (5.0, 6.3), 'O2': (5.0, 3.7), 'R2': (6.3, 3.7),
            'O3': (9.6, 5.6), 'H3': (10.9, 5.6)},
           [('R', 'C', 1), ('C', 'O1', 2), ('C', 'O2', 1), ('O2', 'R2', 1), ('O3', 'H3', 1)],
           {'O1': [30, 150], 'O2': [230, 300], 'O3': [90, 180, 270]}, {'O3': '-'},
           {'C': '+', 'O1': '-'})
p1 = dep(p0, pos={'O1': (4.2, 6.6), 'O2': (4.2, 3.4), 'R2': (5.5, 2.7), 'O3': (5.8, 5), 'H3': (7.1, 5)},
         liaisons=[('R', 'C', 1), ('C', 'O1', 1), ('C', 'O2', 1), ('O2', 'R2', 1), ('C', 'O3', 1),
                   ('O3', 'H3', 1)],
         dnl={'O1': [0, 90, 180], 'O2': [180, 250], 'O3': [90, 270]}, charges={'O1': '-'})
p2 = dep(p1, pos={'O1': (5.0, 6.3), 'O3': (5.0, 3.7), 'H3': (6.3, 3.7), 'O2': (8.9, 2.4),
                  'R2': (10.2, 2.4)},
         liaisons=[('R', 'C', 1), ('C', 'O1', 2), ('C', 'O3', 1), ('O3', 'H3', 1), ('O2', 'R2', 1)],
         dnl={'O1': [30, 150], 'O3': [230, 300], 'O2': [90, 150, 270]}, charges={'O2': '-'})
p3 = dep(p2, pos={'H3': (7.6, 2.4)},
         liaisons=[('R', 'C', 1), ('C', 'O1', 2), ('C', 'O3', 1), ('O2', 'H3', 1), ('O2', 'R2', 1)],
         dnl={'O1': [30, 150], 'O3': [230, 300, 0], 'O2': [90, 270]}, charges={'O3': '-'})
SAPONIFICATION = dict(
    atomes=A_SAP, etats=[p0, p1, p2, p3],
    bilan=r"$\mathrm{R{-}COO{-}R' + HO^- \longrightarrow R{-}COO^- + R'{-}OH}$",
    actes=[
        dict(titre="Addition de l'ion hydroxyde sur le carbone", type="addition",
             fleches=[(('dnl', 'O3', 180), ('atome', 'C'), 0.35),
                      (('liaison', 'C', 'O1'), ('atome', 'O1'), -0.7)],
             donneur=('dnl', 'O3', 180), accepteur='C',
             texte=["La double liaison C=O est polarisée : C porte δ+, O porte δ−.",
                    "1re flèche : un doublet non liant de HO⊖ attaque le carbone (δ+) ;",
                    "2e flèche : un doublet de la double liaison C=O part sur l'oxygène.",
                    "Il se forme un intermédiaire tétraédrique chargé (O⊖)."]),
        dict(titre="Élimination de l'ion alcoolate R'O⁻", type="élimination",
             fleches=[(('dnl', 'O1', 0), ('liaison', 'C', 'O1'), -0.8),
                      (('liaison', 'C', 'O2'), ('atome', 'O2'), 0.7)],
             donneur=('dnl', 'O1', 0), accepteur='C',
             texte=["Un doublet non liant de O⊖ reforme la double liaison C=O ;",
                    "en même temps, le doublet de la liaison C–O(R') part sur l'oxygène.",
                    "On obtient un acide carboxylique et un ion alcoolate R'O⊖."]),
        dict(titre="Transfert de proton (acide-base)", type="acide-base",
             fleches=[(('dnl', 'O2', 150), ('atome', 'H3'), -0.4),
                      (('liaison', 'O3', 'H3'), ('atome', 'O3'), 0.6)],
             donneur=('dnl', 'O2', 150), accepteur='H3',
             texte=["L'ion alcoolate (base forte) arrache le proton H⁺ de l'acide carboxylique :",
                    "on obtient l'ion carboxylate et l'alcool.",
                    "Cet acte est quasi total : la saponification est une réaction totale."]),
    ])

# ------------------------------------------------------------
# 4. Estérification catalysée par H⁺
# ------------------------------------------------------------
A_EST = {'R': 'R', 'C': 'C', 'O1': 'O', 'O2': 'O', 'Ha': 'H', 'Hc': 'H', 'O3': 'O', 'Hb': 'H',
         'R2': "R'"}
e0 = etat_({'R': (2.4, 5), 'C': (4.0, 5), 'O1': (4.0, 6.6), 'O2': (4.0, 3.4), 'Ha': (5.3, 2.7),
            'Hc': (1.4, 8.4), 'O3': (9.0, 5.4), 'Hb': (9.7, 6.6), 'R2': (10.4, 4.7)},
           [('R', 'C', 1), ('C', 'O1', 2), ('C', 'O2', 1), ('O2', 'Ha', 1), ('O3', 'Hb', 1),
            ('O3', 'R2', 1)],
           {'O1': [20, 160], 'O2': [180, 250], 'O3': [180, 260]}, {'Hc': '+'},
           {'C': '+', 'O1': '-'})
e1 = dep(e0, pos={'Hc': (2.8, 7.4)},
         liaisons=[('R', 'C', 1), ('C', 'O1', 1), ('O1', 'Hc', 1), ('C', 'O2', 1), ('O2', 'Ha', 1),
                   ('O3', 'Hb', 1), ('O3', 'R2', 1)],
         dnl={'O1': [20, 90], 'O2': [180, 250], 'O3': [180, 260]}, charges={'C': '+'})
e2 = dep(e1, pos={'O3': (5.6, 5.0), 'Hb': (6.2, 6.3), 'R2': (7.1, 5.0)},
         liaisons=[('R', 'C', 1), ('C', 'O1', 1), ('O1', 'Hc', 1), ('C', 'O2', 1), ('O2', 'Ha', 1),
                   ('C', 'O3', 1), ('O3', 'Hb', 1), ('O3', 'R2', 1)],
         dnl={'O1': [20, 90], 'O2': [180, 250], 'O3': [270]}, charges={'O3': '+'})
e3 = dep(e2, pos={'Hb': (2.8, 2.7)},
         liaisons=[('R', 'C', 1), ('C', 'O1', 1), ('O1', 'Hc', 1), ('C', 'O2', 1), ('O2', 'Ha', 1),
                   ('O2', 'Hb', 1), ('C', 'O3', 1), ('O3', 'R2', 1)],
         dnl={'O1': [20, 90], 'O2': [270], 'O3': [90, 270]}, charges={'O2': '+'})
e4 = dep(e3, pos={'O2': (9.0, 2.2), 'Ha': (10.2, 1.6), 'Hb': (7.8, 1.6)},
         liaisons=[('R', 'C', 1), ('C', 'O1', 1), ('O1', 'Hc', 1), ('O2', 'Ha', 1), ('O2', 'Hb', 1),
                   ('C', 'O3', 1), ('O3', 'R2', 1)],
         dnl={'O1': [20, 90], 'O2': [70, 110], 'O3': [90, 270]}, charges={'C': '+'})
e5 = dep(e4, pos={'Hc': (1.4, 8.4)},
         liaisons=[('R', 'C', 1), ('C', 'O1', 2), ('O2', 'Ha', 1), ('O2', 'Hb', 1),
                   ('C', 'O3', 1), ('O3', 'R2', 1)],
         dnl={'O1': [20, 160], 'O2': [70, 110], 'O3': [90, 270]}, charges={'Hc': '+'})
ESTERIFICATION = dict(
    atomes=A_EST, etats=[e0, e1, e2, e3, e4, e5],
    bilan=r"$\mathrm{R{-}COOH + R'{-}OH \rightleftharpoons R{-}COO{-}R' + H_2O}$   (catalyseur H⁺)",
    actes=[
        dict(titre="Protonation du groupe carbonyle (acide-base)", type="acide-base",
             fleches=[(('dnl', 'O1', 160), ('atome', 'Hc'), 0.4),
                      (('liaison', 'C', 'O1'), ('atome', 'O1'), -0.7)],
             donneur=('dnl', 'O1', 160), accepteur='Hc',
             texte=["Le catalyseur H⁺ (apporté par l'acide sulfurique) se fixe sur l'oxygène",
                    "du groupe C=O : c'est un transfert de proton, une réaction acide-base.",
                    "Un doublet de la double liaison part sur O : le carbone devient C⊕,",
                    "beaucoup plus accepteur que le simple C δ+ de l'acide."]),
        dict(titre="Addition de l'alcool sur le carbone", type="addition",
             fleches=[(('dnl', 'O3', 180), ('atome', 'C'), 0.35)],
             donneur=('dnl', 'O3', 180), accepteur='C',
             texte=["Site donneur : un doublet non liant de l'oxygène de l'alcool.",
                    "Site accepteur : le carbone C⊕.",
                    "La liaison C–O qui se forme sera la liaison de l'ester : l'oxygène",
                    "central de l'ester provient de l'alcool. L'oxygène porte maintenant ⊕."]),
        dict(titre="Transfert de proton d'un oxygène à l'autre (acide-base)", type="acide-base",
             fleches=[(('liaison', 'O3', 'Hb'), ('atome', 'O3'), 0.6),
                      (('dnl', 'O2', 180), ('atome', 'Hb'), -0.5)],
             donneur=('dnl', 'O2', 180), accepteur='Hb',
             texte=["Un proton H⁺ passe de l'oxygène venu de l'alcool à un groupe OH :",
                    "encore un transfert de proton (en réalité via les molécules du milieu).",
                    "Le groupe –OH₂⊕ formé est un très bon groupe partant : de l'eau."]),
        dict(titre="Élimination d'une molécule d'eau", type="élimination",
             fleches=[(('liaison', 'C', 'O2'), ('atome', 'O2'), 0.6)],
             donneur=('liaison', 'C', 'O2'), accepteur='O2',
             texte=["Le doublet de la liaison C–O part sur l'oxygène : une molécule d'eau",
                    "se détache. Le carbone redevient C⊕."]),
        dict(titre="Déprotonation : le catalyseur est régénéré (acide-base)", type="acide-base",
             fleches=[(('liaison', 'O1', 'Hc'), ('atome', 'O1'), 0.6),
                      (('dnl', 'O1', 20), ('liaison', 'C', 'O1'), -0.9)],
             donneur=('dnl', 'O1', 20), accepteur='C',
             texte=["Le doublet de la liaison O–H part sur l'oxygène, qui reforme la double",
                    "liaison C=O avec un de ses doublets : l'ester est formé et H⁺ est libéré.",
                    "H⁺ est consommé à l'acte 1 et régénéré à l'acte 5 : c'est un CATALYSEUR.",
                    "Les espèces formées puis consommées sont des intermédiaires réactionnels."]),
    ])

MECANISMES = {
    'Substitution (exemple du cours)': SUBSTITUTION,
    'Réaction acide-base': ACIDE_BASE,
    "Saponification d'un ester": SAPONIFICATION,
    'Estérification (catalyse acide)': ESTERIFICATION,
}
COUL_ATOME = {'O': '#a93226', 'Cl': '#1e8449'}
C_DONNEUR, C_ACCEPTEUR, C_FLECHE = '#e74c3c', '#3498db', '#ff4757'
C_TYPE = {'acide-base': '#f1c40f', 'addition': '#2ecc71', 'élimination': '#e67e22',
          'rupture de liaison': '#e67e22', 'formation de liaison': '#2ecc71'}
T1, T2, T3, DUREE = 1.6, 3.4, 6.0, 9.0      # fin du repérage, des flèches, du mouvement ; durée d'un acte

# Taille des étiquettes (marqueurs en mathtext : ils bougent sans à-coups)
_h_ref = TextPath((0, 0), r'$\mathrm{O}$').get_extents().height
def marqueur(label):
    tex = r'$\mathrm{%s}$' % label.replace("'", r"^{\prime}")
    ext = TextPath((0, 0), tex).get_extents()
    return tex, max(ext.width, ext.height) / _h_ref

def lisse(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)

# ============================================================
# MOTEUR D'ANIMATION FLUIDE (blitting)
# Redessiner toute la fenêtre à chaque image est très lent (~200 ms : 5 i/s).
# Ici le décor fixe est dessiné UNE fois et gardé en mémoire ; à chaque image
# on ne redessine que les éléments "mobiles" qui ont changé (et ceux qu'ils
# chevauchent), puis on ne recopie à l'écran que ces petits rectangles.
# Les éléments "lents" (textes qui changent rarement) font partie du décor
# mémorisé : ils ne sont redessinés que lorsqu'ils ont changé.
# Le temps est mesuré en temps réel : la vitesse ne dépend pas de l'ordinateur.
# ============================================================


class Animateur:
    def __init__(self, fig, intervalle=5):
        self.fig, self.canvas = fig, fig.canvas
        self.intervalle = intervalle
        self.mobiles, self.lents = [], []
        self.pret = False      # décor mémorisé à jour ?
        self.ext = {}          # dernière place (en pixels) de chaque élément mobile
        self.signature = None
        self.maj = None
        self.timer = None
        self.n_images = 0
        self._txt = {}         # texte affiché, date, texte demandé
        self._images = {}      # images de textes déjà rendus
        self._brouillon = None
        self.canvas.mpl_connect('draw_event', self._sur_dessin)
        self.canvas.mpl_connect('close_event', self._sur_fermeture)

    def _sur_fermeture(self, event):
        if self.timer is not None:
            self.timer.stop()

    def ajouter(self, *artistes, lent=False):
        liste = self.lents if lent else self.mobiles
        for a in artistes:
            a.set_animated(True)
            liste.append(a)

    def retirer(self, *artistes):
        for a in artistes:
            for liste in (self.mobiles, self.lents):
                if a in liste:
                    liste.remove(a)

    def remplacer(self, anciens, nouveaux, lent=False):
        """Après avoir recréé des éléments : oublie les anciens, suit les nouveaux."""
        self.retirer(*anciens)
        self.ajouter(*nouveaux, lent=lent)
        self.tout_redessiner()

    def curseur(self, s):
        """Slider redessiné par l'animateur (sans redessiner toute la figure)."""
        s.drawon = False
        self.ajouter(s.poly)
        if hasattr(s, '_handle'):
            self.ajouter(s._handle)
        self.ajouter(s.valtext, lent=True)

    def tout_redessiner(self):
        """À appeler quand un élément du décor fixe a changé."""
        self.pret = False
        self.canvas.draw_idle()

    def _limiter_textes(self, t, periode=0.1):
        """Les textes changent au plus 10 fois par seconde (valeurs numériques
        lisibles, et beaucoup moins de rendus de texte, qui sont lents)."""
        for a in self.mobiles + self.lents:
            if type(a) is not mpl.text.Text:
                continue
            voulu = a.get_text()
            demande = getattr(a, '_demande', False)   # texte redemandé par un Calque
            a._demande = False
            suivi = self._txt.get(id(a))
            if suivi is None:
                self._txt[id(a)] = [voulu, t, voulu]
                continue
            if voulu != suivi[0] or demande:   # (retour à la valeur affichée :
                suivi[2] = voulu               #  la valeur en attente est oubliée)
            if suivi[2] != suivi[0] and t - suivi[1] >= periode:
                suivi[0], suivi[1] = suivi[2], t      # on affiche la nouvelle valeur
            if a.get_text() != suivi[0]:
                a.set_text(suivi[0])                  # sinon on garde l'ancienne

    def _dessiner(self, liste):
        r = self.canvas.get_renderer()
        for a in sorted(liste, key=lambda x: x.get_zorder()):
            alpha = a.get_alpha()
            if a.get_visible() and (alpha is None or alpha > 0.01):
                if type(a) is mpl.text.Text:
                    try:
                        self._texte(a, r)
                    except Exception:            # par prudence : rendu normal
                        self.fig.draw_artist(a)
                else:
                    self.fig.draw_artist(a)
            a.stale = False

    def _texte(self, a, r):
        """Dessine un texte en réutilisant son image s'il a déjà été rendu
        (le rendu d'un texte par matplotlib est lent : ~1 ms par ligne)."""
        b = self._boite(a, r)
        if b is None:
            return
        x0, y0 = int(np.floor(b.x0)) - 2, int(np.floor(b.y0)) - 2
        fx = int((b.x0 - np.floor(b.x0)) * 4)     # position au quart de pixel près
        fy = int((b.y0 - np.floor(b.y0)) * 4)
        p = a.get_bbox_patch()
        cle = (a.get_text(), hash(a.get_fontproperties()), str(a.get_color()),
               a.get_alpha(), a.get_rotation(), a.get_ha(), a.get_va(),
               getattr(a, '_multialignment', None), getattr(a, '_linespacing', None),
               fx, fy, r.dpi,
               None if p is None else (str(p.get_facecolor()), str(p.get_edgecolor()),
                                       p.get_linewidth(), str(p.get_boxstyle()),
                                       round(p.get_width(), 2), round(p.get_height(), 2)))
        img = self._images.get(cle)
        if img is None:                 # première fois : rendu dans un tampon à part
            W, H = (int(v) for v in r.get_canvas_width_height())
            if self._brouillon is None or self._brouillon.get_canvas_width_height() != (W, H):
                self._brouillon = type(r)(W, H, r.dpi)
                self._vide = self._brouillon.copy_from_bbox(self.fig.bbox)
            br = self._brouillon
            x1, y1 = int(np.ceil(b.x1)) + 2, int(np.ceil(b.y1)) + 2
            xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
            if xb <= xa or yb <= ya:
                return
            br.restore_region(self._vide, bbox=(xa, H - yb, xb, H - ya), xy=(0, 0))
            a.draw(br)
            tampon = np.asarray(br.buffer_rgba())
            # (draw_image attend les lignes de bas en haut : on retourne l'image)
            img = (xa - x0, ya - y0, tampon[H - yb:H - ya, xa:xb][::-1].copy())
            if len(self._images) > 1500:              # on oublie les plus anciennes
                for k in list(self._images)[:500]:
                    del self._images[k]
            self._images[cle] = img
        dx, dy, im = img
        gc = r.new_gc()
        r.draw_image(gc, x0 + dx, y0 + dy, im)
        gc.restore()

    @staticmethod
    def _boite_patch(p, r):
        """Encadrement rapide d'un patch par ses points de contrôle."""
        v = p.get_transform().transform(p.get_path().vertices)
        v = v[np.all(np.isfinite(v), axis=1)]
        if len(v) == 0:
            return Bbox.null()
        e = (p.get_linewidth() or 0) * r.dpi / 72
        return Bbox.from_extents(v[:, 0].min() - e, v[:, 1].min() - e,
                                 v[:, 0].max() + e, v[:, 1].max() + e)

    def _boite(self, a, r):
        """Rectangle (en pixels) d'un élément, cadre et flèche compris."""
        if isinstance(a, mpl.collections.Collection):
            return a.axes.bbox               # nuage de points : tout l'axe
        if isinstance(a, mpl.text.Text):
            if not a.get_text():
                return None
            a.update_bbox_position_size(r)   # cadre placé à la position actuelle
        if isinstance(a, mpl.patches.Patch):
            boites = [self._boite_patch(a, r)]
        else:
            boites = [a.get_window_extent(r)]
        if isinstance(a, mpl.text.Text):
            if a.get_bbox_patch() is not None:
                boites.append(self._boite_patch(a.get_bbox_patch(), r))
            fleche = getattr(a, 'arrow_patch', None)
            if fleche is not None:
                boites.append(self._boite_patch(fleche, r))
        boites = [b for b in boites if np.all(np.isfinite(b.get_points()))]
        return Bbox.union(boites) if boites else None

    def _etendue(self, a, r):
        try:
            b = self._boite(a, r)
        except Exception:
            return None
        if b is None:
            return None
        x0, y0, x1, y1 = b.extents        # rectangle (x0, y0, x1, y1) en pixels
        return (int(np.floor(x0)) - 3, int(np.floor(y0)) - 3,
                int(np.ceil(x1)) + 3, int(np.ceil(y1)) + 3)

    @staticmethod
    def _chevauche(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    def _fusion(self, boites):
        """Regroupe les rectangles qui se chevauchent."""
        res = []
        for b in boites:
            encore = True
            while encore:
                encore = False
                for c in res:
                    if self._chevauche(b, c):
                        res.remove(c)
                        b = (min(b[0], c[0]), min(b[1], c[1]),
                             max(b[2], c[2]), max(b[3], c[3]))
                        encore = True
                        break
            res.append(b)
        return res

    def _signature(self):
        s = []
        for a in self.lents:
            if isinstance(a, mpl.text.Text):
                s.append((a.get_text(), a.get_alpha(), str(a.get_color()),
                          a.get_fontweight(), a.get_position(), a.get_visible()))
            else:
                s.append((a.get_alpha(), a.get_visible()))
        return str(s)

    def _sur_dessin(self, event):
        r = event.renderer
        if getattr(self.canvas, '_is_saving', False):    # image enregistrée
            for a in self.lents + self.mobiles:
                alpha = a.get_alpha()
                if a.get_visible() and (alpha is None or alpha > 0.01):
                    a.draw(r)
            self.pret = False          # l'écran sera entièrement redessiné
            return
        self.taille = r.get_canvas_width_height()
        self.fond_decor = self.canvas.copy_from_bbox(self.fig.bbox)
        self._dessiner(self.lents)
        self.fond = self.canvas.copy_from_bbox(self.fig.bbox)
        self.signature = self._signature()
        self._dessiner(self.mobiles)
        self.ext = {id(a): self._etendue(a, r) for a in self.mobiles}
        self.pret = True
        if self.timer is None:
            self.t_prec = time.perf_counter()
            self.timer = self.canvas.new_timer(interval=self.intervalle)
            self.timer.add_callback(self._image)
            self.timer.start()

    def _image(self):
        if self.fig.canvas is not self.canvas:      # fenêtre fermée
            self.timer.stop()
            return
        t = time.perf_counter()
        dt, self.t_prec = min(max(t - self.t_prec, 0.0), 0.1), t
        self.maj(dt)
        self._limiter_textes(t)
        self.n_images += 1
        if not self.pret:
            if not getattr(self.canvas, '_is_saving', False):
                self.canvas.draw_idle()
            return
        r = self.canvas.get_renderer()
        if r.get_canvas_width_height() != self.taille:
            self.tout_redessiner()     # fenêtre redimensionnée ou image enregistrée
            return
        sig = self._signature()
        if sig != self.signature:      # un élément "lent" a changé : nouveau décor
            self.canvas.restore_region(self.fond_decor)
            self._dessiner(self.lents)
            self.fond = self.canvas.copy_from_bbox(self.fig.bbox)
            self.signature = sig
            self._dessiner(self.mobiles)
            self.ext = {id(a): self._etendue(a, r) for a in self.mobiles}
            self.canvas.blit(self.fig.bbox)
            return
        sales = [a for a in self.mobiles if a.stale]
        if not sales:
            return
        # Rectangles à refaire : ancienne et nouvelle place des éléments modifiés
        boites = []
        for a in sales:
            e = self._etendue(a, r)
            boites += [x for x in (e, self.ext.get(id(a))) if x is not None]
            self.ext[id(a)] = e
        boites = self._fusion(boites)
        # + les éléments immobiles qui chevauchent ces rectangles
        a_dessiner = {id(a) for a in sales}
        restants = [(a, self.ext.get(id(a))) for a in self.mobiles
                    if id(a) not in a_dessiner and self.ext.get(id(a)) is not None]
        encore = True
        while encore and restants:
            encore = False
            for a, e in restants:
                if any(self._chevauche(e, b) for b in boites):
                    a_dessiner.add(id(a))
                    boites = self._fusion(boites + [e])
                    encore = True
            restants = [(a, e) for a, e in restants if id(a) not in a_dessiner]
        W, H = (int(v) for v in self.taille)
        finales = []
        for x0, y0, x1, y1 in boites:   # on reste dans la fenêtre
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
            if x1 > x0 and y1 > y0:
                finales.append((x0, y0, x1, y1))
        for x0, y0, x1, y1 in finales:  # restauration partielle (y compté depuis le haut)
            self.canvas.restore_region(self.fond, bbox=(x0, H - y1, x1, H - y0), xy=(0, 0))
        self._dessiner([a for a in self.mobiles if id(a) in a_dessiner])
        for b in finales:
            self.canvas.blit(Bbox.from_extents(*b))

    def lancer(self, maj):
        self.maj = maj
        plt.show()


class Calque:
    """Dessins qui changent avec les réglages, SANS effacer l'axe (pas de cla()) :
    à chaque mise à jour on réutilise les mêmes traits, flèches et textes,
    et l'animateur ne redessine que ce qui a changé.
    Utilisation :  c.debut() ; c.ligne(...) ; c.fleche(...) ; c.texte(...) ; c.fin()"""
    ALIAS = {'lw': 'linewidth', 'ls': 'linestyle', 'ms': 'markersize',
             'mew': 'markeredgewidth', 'mec': 'markeredgecolor', 'c': 'color'}

    def __init__(self, anim, ax):
        self.anim, self.ax = anim, ax
        self.res = {'ligne': [], 'fleche': [], 'texte': [], 'polygone': []}
        self.i = {k: 0 for k in self.res}

    def debut(self):
        self.i = {k: 0 for k in self.res}

    def fin(self):
        """Cache les éléments de la réserve qui n'ont pas servi cette fois."""
        for genre, liste in self.res.items():
            for a in liste[self.i[genre]:]:
                if a.get_visible():
                    a.set_visible(False)

    def _prendre(self, genre, creer):
        liste, k = self.res[genre], self.i[genre]
        self.i[genre] += 1
        if k == len(liste):
            a = creer()
            liste.append(a)
            self.anim.ajouter(a)
        a = liste[k]
        if not a.get_visible():
            a.set_visible(True)
        return a

    @staticmethod
    def _inchange(a, *args, **kw):
        """Vrai si l'élément a déjà exactement ces réglages (rien à refaire)."""
        sig = repr([np.asarray(v).tobytes() if isinstance(v, (list, tuple, np.ndarray))
                    else v for v in args] +
                   sorted((k, id(v) if k == 'transform' else repr(v)) for k, v in kw.items()))
        if getattr(a, '_sig_calque', None) == sig:
            return True
        a._sig_calque = sig
        return False

    def _kw(self, kw):
        return {self.ALIAS.get(k, k): v for k, v in kw.items()}

    def ligne(self, x, y, fmt=None, **kw):
        """Équivalent de ax.plot(x, y, fmt, **kw) (fmt : 'o', 'x', '--', 'o-'...)."""
        a = self._prendre('ligne', lambda: self.ax.plot([], [])[0])
        if self._inchange(a, x, y, fmt, **kw):
            return a
        p = dict(color='white', linewidth=1.5, linestyle='-', alpha=None, marker='None',
                 markersize=6, markeredgewidth=1.0, zorder=2, transform=self.ax.transData,
                 markerfacecolor='auto', markeredgecolor='auto')
        if fmt:
            for m in 'ox^vDs+*.|d':
                if m in fmt:
                    p['marker'] = m
            p['linestyle'] = ('--' if '--' in fmt else ':' if ':' in fmt else
                              '-' if '-' in fmt else 'None')
        p.update(self._kw(kw))
        if 'color' in p and 'markerfacecolor' not in self._kw(kw):
            p['markerfacecolor'] = p['color']
        if 'color' in p and 'markeredgecolor' not in self._kw(kw):
            p['markeredgecolor'] = p['color']
        a.set_data(np.atleast_1d(x), np.atleast_1d(y))
        a.update(p)
        return a

    def hligne(self, y, **kw):
        """Équivalent de ax.axhline(y)."""
        return self.ligne([0, 1], [y, y], transform=self.ax.get_yaxis_transform(), **kw)

    def vligne(self, x, **kw):
        """Équivalent de ax.axvline(x)."""
        return self.ligne([x, x], [0, 1], transform=self.ax.get_xaxis_transform(), **kw)

    def fleche(self, x0, y0, x1, y1, style='->', color='white', lw=1.5, taille=12,
               ls='-', alpha=None, zorder=4):
        """Flèche de (x0, y0) vers (x1, y1) (remplace ax.annotate("", ...))."""
        def creer():
            f = mpl.patches.FancyArrowPatch((0, 0), (1, 1), shrinkA=0, shrinkB=0)
            self.ax.add_patch(f)
            return f
        a = self._prendre('fleche', creer)
        if self._inchange(a, x0, y0, x1, y1, style, color, lw, taille, ls, alpha, zorder):
            return a
        a.set_positions((x0, y0), (x1, y1))
        a.set_arrowstyle(style)
        a.set_mutation_scale(taille)
        a.set_color(color); a.set_linewidth(lw); a.set_linestyle(ls)
        a.set_alpha(alpha); a.set_zorder(zorder)
        return a

    def polygone(self, xy, facecolor='white', edgecolor='none', lw=0.0, alpha=None,
                 zorder=2):
        """Polygone plein (remplace fill_between, Rectangle, Polygon...)."""
        def creer():
            p = mpl.patches.Polygon([[0, 0]], closed=True)
            self.ax.add_patch(p)
            return p
        a = self._prendre('polygone', creer)
        if self._inchange(a, np.asarray(xy, dtype=float), facecolor, edgecolor, lw, alpha,
                          zorder):
            return a
        a.set_xy(np.asarray(xy, dtype=float))
        a.set_facecolor(facecolor); a.set_edgecolor(edgecolor)
        a.set_linewidth(lw); a.set_alpha(alpha); a.set_zorder(zorder)
        return a

    def rectangle(self, x, y, l, h, **kw):
        return self.polygone([[x, y], [x + l, y], [x + l, y + h], [x, y + h]], **kw)

    def texte(self, x, y, s, **kw):
        """Équivalent de ax.text(x, y, s, **kw)."""
        a = self._prendre('texte', lambda: self.ax.text(0, 0, ""))
        if self._inchange(a, x, y, s, **kw):
            return a
        p = dict(color='white', fontsize=mpl.rcParams['font.size'], fontweight='normal',
                 ha='left', va='baseline', rotation=0, alpha=None, zorder=3,
                 transform=self.ax.transData, fontstyle='normal',
                 fontfamily=mpl.rcParams['font.family'])
        kw = dict(kw)
        if 'style' in kw: kw['fontstyle'] = kw.pop('style')
        if 'family' in kw: kw['fontfamily'] = kw.pop('family')
        bbox = kw.pop('bbox', None)
        p.update(self._kw(kw))
        a.set_position((x, y))
        a.set_text(s)
        a._demande = True
        a.update(p)
        a.set_bbox(bbox)
        return a


def sans_blit(widget, *args, **kwargs):
    """Crée un bouton / bouton radio qui redessine toute la figure quand on
    clique (le décor mémorisé reste ainsi à jour)."""
    try:
        return widget(*args, useblit=False, **kwargs)
    except TypeError:                       # anciennes versions de matplotlib
        return widget(*args, **kwargs)

# ============================================================
# VISITE GUIDÉE (version expliquée)
# Un bandeau en bas de la fenêtre présente les étapes de l'explication :
# un titre, un texte, l'équation correspondante. Chaque étape règle
# elle-même l'animation (curseurs, boutons) pour montrer ce qu'elle explique,
# et peut entourer l'endroit à regarder.
#   Boutons : ◀ étape précédente   ▶ étape suivante   lecture automatique
#   Clavier : flèches gauche / droite, barre d'espace (lecture automatique)
# ============================================================

import textwrap


class Guide:
    def __init__(self, anim, etapes, bande=2.0, largeur_texte=112):
        """etapes : liste de dictionnaires
             titre, texte, eq (équation entre $...$, facultative),
             action (fonction appelée en arrivant sur l'étape, facultative),
             cible (fonction renvoyant (axe, x, y) : endroit à entourer, facultative),
             duree (secondes en lecture automatique, 12 par défaut)"""
        self.anim, self.fig, self.etapes = anim, anim.fig, etapes
        self.largeur_texte = largeur_texte
        self.k, self.auto, self.chrono, self.phase = 0, False, 0.0, 0.0
        fig = self.fig
        # 1) On agrandit la fenêtre vers le bas et on remonte tout le contenu
        W, H = fig.get_size_inches()
        H2 = H + bande
        b, f = bande / H2, H / H2
        for ax in fig.axes:
            p = ax.get_position(original=True)
            ax.set_position([p.x0, b + p.y0 * f, p.width, p.height * f])
        for t in fig.texts:
            x, y = t.get_position()
            t.set_position((x, b + y * f))
        fig.set_size_inches(W, H2)
        self._adapter_a_l_ecran(W, H2)
        # 2) Le bandeau d'explication
        ax = fig.add_axes([0.008, 0.01, 0.984, b - 0.02])
        ax.set_facecolor('#11112a'); ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor('#f1c40f'); sp.set_linewidth(1.5)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        self.ax = ax
        self.t_num = ax.text(0.008, 0.93, '', color='#aaa', fontsize=9, va='top')
        self.t_titre = ax.text(0.008, 0.80, '', color='#f1c40f', fontsize=13.5,
                               fontweight='bold', va='top')
        self.t_texte = ax.text(0.008, 0.60, '', color='white', fontsize=10.5, va='top',
                               linespacing=1.3)
        self.t_eq = ax.text(0.775, 0.52, '', color='#f9e79f', fontsize=21, ha='center',
                            va='center')
        ax.plot([0.585, 0.585], [0.08, 0.92], color='#333355', lw=1)
        self.points, = ax.plot([], [], 'o', ms=6, ls='none')
        self.point_actif, = ax.plot([], [], 'o', color='#f1c40f', ms=8, ls='none')
        anim.ajouter(self.t_num, self.t_titre, self.t_texte, self.t_eq, lent=True)
        anim.ajouter(self.points, self.point_actif)
        # 3) Boutons
        from matplotlib.widgets import Button
        hb = (b - 0.04) / 3.3
        def bouton(i, txt, rappel):
            axb = fig.add_axes([0.932, 0.018 + i * (hb + 0.006), 0.055, hb])
            bt = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
            bt.label.set_color('white'); bt.label.set_fontsize(10)
            bt.on_clicked(rappel)
            return bt
        self.b_auto = bouton(0, 'lecture auto', lambda e: self.basculer_auto())
        self.b_suiv = bouton(1, 'suivant ▶', lambda e: self.aller(self.k + 1))
        self.b_prec = bouton(2, '◀ précédent', lambda e: self.aller(self.k - 1))
        anim.ajouter(self.b_auto.label, lent=True)
        fig.canvas.mpl_connect('key_press_event', self._clavier)
        # 4) Cercles qui montrent l'endroit à regarder (un par axe, créés à la demande)
        self.cercles = {}
        self.aller(0)

    def _adapter_a_l_ecran(self, W, H):
        """Réduit la résolution si la fenêtre ne tient pas dans l'écran (tout est
        réduit dans les mêmes proportions : rien ne se chevauche)."""
        try:
            fen = self.fig.canvas.manager.window
            hs, ws = fen.winfo_screenheight(), fen.winfo_screenwidth()
            dpi = min(self.fig.dpi, 0.86 * hs / H, 0.98 * ws / W)
            self.fig.set_dpi(dpi)
            self.fig.set_size_inches(W, H, forward=True)
        except Exception:
            pass

    def _clavier(self, event):
        if event.key == 'right':
            self.aller(self.k + 1)
        elif event.key == 'left':
            self.aller(self.k - 1)
        elif event.key == ' ':
            self.basculer_auto()

    def basculer_auto(self):
        self.auto = not self.auto
        self.chrono = 0.0
        self.b_auto.label.set_text('pause' if self.auto else 'lecture auto')

    def aller(self, k):
        k = max(0, min(k, len(self.etapes) - 1))
        self.k, self.chrono = k, 0.0
        e = self.etapes[k]
        n = len(self.etapes)
        self.t_num.set_text(f'Étape {k + 1} / {n}')
        self.t_titre.set_text(e.get('titre', ''))
        texte = '\n'.join(textwrap.fill(par, self.largeur_texte)
                          for par in e.get('texte', '').split('\n'))
        self.t_texte.set_text(texte)
        eq = e.get('eq', '')
        self.t_eq.set_text(eq)
        self.t_eq.set_fontsize(max(14, 21 - max(0, len(eq) - 55) / 10))   # longue : plus petite
        xs = 0.008 + np.arange(n) * 0.016
        self.points.set_data(xs + 0.004, [0.06] * n)
        self.points.set_color('#555577')
        self.point_actif.set_data([xs[k] + 0.004], [0.06])
        if e.get('action'):
            e['action']()

    def _cercle(self, ax):
        ancien = self.cercles.get(ax)
        if ancien is not None and ancien not in ax.get_lines():   # l'axe a été effacé (cla)
            self.anim.retirer(ancien)
            del self.cercles[ax]
            self.anim.tout_redessiner()          # efface la trace de l'ancien cercle
        if ax not in self.cercles:
            c, = ax.plot([], [], 'o', mfc='none', mec='#f1c40f', mew=3, ms=40, zorder=50,
                         scalex=False, scaley=False)
            self.anim.ajouter(c)
            self.cercles[ax] = c
        return self.cercles[ax]

    def envelopper(self, maj):
        """Fonction d'animation complète : animation + lecture auto + cercle de repère."""
        def maj_guidee(dt):
            maj(dt)
            if self.auto:
                self.chrono += dt
                if self.chrono > self.etapes[self.k].get('duree', 12):
                    if self.k < len(self.etapes) - 1:
                        self.aller(self.k + 1)
                    else:
                        self.basculer_auto()
            self.phase = (self.phase + dt) % 1.2
            cible = self.etapes[self.k].get('cible')
            vise = cible() if cible else None
            for ax, c in list(self.cercles.items()):
                if c not in ax.get_lines():          # axe effacé (cla) : on oublie ce cercle
                    self.anim.retirer(c)
                    del self.cercles[ax]
                    self.anim.tout_redessiner()
                elif vise is None or vise[0] is not ax:
                    if len(c.get_xdata()):
                        c.set_data([], [])
            if vise is not None:
                ax, x, y = vise[:3]
                if len(vise) > 3 and vise[3] == 'axes':      # position en fraction de l'axe
                    x, y = ax.transData.inverted().transform(ax.transAxes.transform((x, y)))
                c = self._cercle(ax)
                c.set_data([x], [y])
                c.set_markersize(34 + 10 * abs(np.sin(np.pi * self.phase / 1.2)))
        return maj_guidee

    def lancer(self, maj):
        self.anim.lancer(self.envelopper(maj))


# ============================================================
# FIGURE ET AXES
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("Mécanismes réactionnels : les flèches courbes", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_m = fig.add_axes([0.01, 0.22, 0.60, 0.70])
ax_i = fig.add_axes([0.63, 0.22, 0.36, 0.70])
ax_t = fig.add_axes([0.25, 0.09, 0.74, 0.10])

ax_m.set_facecolor('#fbfaf5'); ax_m.set_xticks([]); ax_m.set_yticks([])
for sp in ax_m.spines.values(): sp.set_edgecolor('#333')
ax_m.set_xlim(0, 14); ax_m.set_ylim(0.6, 9.4); ax_m.set_aspect('equal', adjustable='box')
c_m = Calque(anim, ax_m)
for ax in (ax_i, ax_t):
    ax.set_facecolor('#0d0d20'); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
c_i = Calque(anim, ax_i)
c_t = Calque(anim, ax_t)

# Atomes : un marqueur par atome (créés à chaque choix de mécanisme)
marq = {}

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.01, 0.03, 0.22, 0.15])
ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(MECANISMES), active=3, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
boutons = {}
for k, (cle, txt) in enumerate([('prec', '◀ acte'), ('rejouer', "Rejouer l'acte"),
                                ('suiv', 'acte ▶'), ('auto', 'Enchaîner : oui')]):
    axb = fig.add_axes([0.25 + 0.1 * k, 0.02, 0.09, 0.05])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(9)
    boutons[cle] = b
anim.ajouter(boutons['auto'].label, lent=True)

etat = {'meca': list(MECANISMES)[3], 'acte': 0, 't': 0.0, 'auto': True, 'pause': False}

def choisir(nom):
    etat['meca'] = nom
    etat['acte'], etat['t'] = 0, 0.0
    for m in marq.values():
        anim.retirer(m)
        m.remove()
    marq.clear()
    M = MECANISMES[nom]
    for a, lab in M['atomes'].items():
        tex, larg = marqueur(lab)
        m, = ax_m.plot([], [], ls='none', marker=tex, ms=15 * larg,
                       color=COUL_ATOME.get(lab, '#1a1a2e'), zorder=6)
        m._larg = larg
        marq[a] = m
        anim.ajouter(m)
    anim.tout_redessiner()

# ============================================================
# GÉOMÉTRIE
# ============================================================

def rayon(m, a):
    """Rayon « visuel » de l'étiquette d'un atome (unités du graphique)."""
    return 0.22 + 0.16 * (marq[a]._larg - 1) if marq[a]._larg > 1.2 else 0.25

def pos_doublet(P, a, ang):
    d = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
    return P[a] + 0.36 * d, d

def point(P, M, ref, cible_de=None):
    """Point de départ (doublet, liaison) ou d'arrivée (atome, liaison) d'une flèche."""
    if ref[0] == 'dnl':
        return pos_doublet(P, ref[1], ref[2])[0] + 0.12 * np.array(
            [np.cos(np.radians(ref[2])), np.sin(np.radians(ref[2]))])
    if ref[0] == 'liaison':
        return (P[ref[1]] + P[ref[2]]) / 2
    A = P[ref[1]]                                   # atome : on s'arrête juste avant
    if cible_de is None:
        return A
    u = cible_de - A
    return A + 0.42 * u / np.linalg.norm(u)

def courbe(P0, P2, bend, n=40):
    d = P2 - P0
    perp = np.array([-d[1], d[0]])
    P1 = (P0 + P2) / 2 + bend * perp
    s = np.linspace(0, 1, n)[:, None]
    return (1 - s)**2 * P0 + 2 * (1 - s) * s * P1 + s**2 * P2

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    M = MECANISMES[etat['meca']]
    nA = len(M['actes'])
    if not etat['pause']:
        etat['t'] += dt
    if etat['t'] > DUREE:
        if etat['auto'] and etat['acte'] < nA - 1:
            etat['acte'] += 1
            etat['t'] = 0.0
        else:
            etat['t'] = DUREE
    k, t = etat['acte'], etat['t']
    acte = M['actes'][k]
    E0, E1 = M['etats'][k], M['etats'][k + 1]
    u = lisse((t - T2) / (T3 - T2))                 # avancement du mouvement des électrons
    P = {a: (1 - u) * E0['pos'][a] + u * E1['pos'][a] for a in M['atomes']}

    for a, m in marq.items():
        m.set_data([P[a][0]], [P[a][1]])

    c = c_m
    c.debut()
    # --- Liaisons : celles qui restent, qui se rompent (s'effacent), qui se forment
    L0 = {(min(a, b), max(a, b)): o for a, b, o in E0['liaisons']}
    L1 = {(min(a, b), max(a, b)): o for a, b, o in E1['liaisons']}
    for cle in sorted(set(L0) | set(L1)):
        a, b = cle
        o0, o1 = L0.get(cle, 0), L1.get(cle, 0)
        A, B = P[a], P[b]
        d = (B - A) / np.linalg.norm(B - A)
        A2, B2 = A + rayon(None, a) * d, B - rayon(None, b) * d
        nrm = np.array([-d[1], d[0]])
        for n_trait in (1, 2):
            pres0, pres1 = o0 >= n_trait, o1 >= n_trait
            if not (pres0 or pres1):
                continue
            al = 1.0 if pres0 and pres1 else (1 - u) if pres0 else u
            if al < 0.02:
                continue
            dec = 0.0 if max(o0, o1) == 1 else (0.07 if n_trait == 1 else -0.07)
            if max(o0, o1) == 2 and min(o0, o1) == 1:      # double ↔ simple : on décale doucement
                f = u if o1 == 2 else 1 - u
                dec = (0.07 * f) * (1 if n_trait == 1 else -1)
            col = '#1a1a2e' if pres0 and pres1 else ('#c0392b' if pres0 else '#27ae60')
            c.ligne([A2[0] + dec * nrm[0], B2[0] + dec * nrm[0]],
                    [A2[1] + dec * nrm[1], B2[1] + dec * nrm[1]], color=col, lw=2.2, alpha=al,
                    zorder=3)
    # --- Doublets non liants (petits traits, comme au tableau)
    for E, al_f in ((E0, lambda x: 1 - x), (E1, lambda x: x)):
        autre = E1 if E is E0 else E0
        for a, angs in E['dnl'].items():
            for ang in angs:
                commun = ang in autre['dnl'].get(a, [])
                if commun and E is E1:
                    continue
                al = 1.0 if commun else al_f(u)
                if al < 0.02:
                    continue
                Q, d = pos_doublet(P, a, ang)
                tg = np.array([-d[1], d[0]]) * 0.15
                c.ligne([Q[0] - tg[0], Q[0] + tg[0]], [Q[1] - tg[1], Q[1] + tg[1]], color='#1a1a2e',
                        lw=2.2, alpha=al, zorder=4)
    # --- Charges entières et partielles
    for E, al_f in ((E0, lambda x: 1 - x), (E1, lambda x: x)):
        autre = E1 if E is E0 else E0
        for a, s in E['charges'].items():
            commun = autre['charges'].get(a) == s
            if commun and E is E1:
                continue
            al = 1.0 if commun else al_f(u)
            if al > 0.02:
                c.ligne([P[a][0] + 0.38], [P[a][1] + 0.38], ls='none',
                        marker=r'$\oplus$' if s == '+' else r'$\ominus$', ms=11,
                        color='#c0392b' if s == '+' else '#2471a3', alpha=al, zorder=7)
    al_d = min(1.0, t / 0.6) * (1 - lisse((t - T2) / 1.0))
    if al_d > 0.02:
        for a, s in E0['delta'].items():
            c.ligne([P[a][0] + 0.45], [P[a][1] - 0.38], ls='none',
                    marker=r'$\delta^+$' if s == '+' else r'$\delta^-$', ms=13,
                    color='#c0392b' if s == '+' else '#2471a3', alpha=al_d, zorder=7)
    # --- Sites donneur et accepteur
    if t < T3:
        al_s = min(1.0, t / 0.6) * (1 - lisse((t - T2) / 1.5))
        if al_s > 0.02:
            src = point(E0['pos'], M, acte['donneur'])
            c.ligne([src[0]], [src[1]], 'o', color=C_DONNEUR, ms=30, alpha=0.25 * al_s, zorder=1)
            acc = E0['pos'][acte['accepteur']]
            c.ligne([acc[0]], [acc[1]], 'o', color=C_ACCEPTEUR, ms=34, alpha=0.25 * al_s, zorder=1)
    # --- Flèches courbes : tracées progressivement, puis le doublet les parcourt
    s_tr = lisse((t - T1) / (T2 - T1 - 0.3))
    al_f = 1 - lisse((t - T3) / 0.8)
    if s_tr > 0 and al_f > 0.02:
        for src, dst, bend in acte['fleches']:
            P0 = point(P, M, src)                  # les flèches suivent les atomes
            P2 = point(P, M, dst, cible_de=P0)
            pts = courbe(P0, P2, bend)
            n = max(2, int(s_tr * len(pts)))
            c.ligne(pts[:n, 0], pts[:n, 1], color=C_FLECHE, lw=2.2, alpha=al_f, zorder=8)
            if s_tr > 0.97:
                c.fleche(pts[-4, 0], pts[-4, 1], pts[-1, 0], pts[-1, 1], style='-|>',
                         color=C_FLECHE, lw=2.0, taille=14, alpha=al_f, zorder=8)
            if T2 <= t <= T3:                      # le doublet d'électrons se déplace
                q = pts[min(int(u * (len(pts) - 1)), len(pts) - 1)]
                c.ligne([q[0] - 0.08, q[0] + 0.08], [q[1], q[1]], 'o', ls='none',
                        color='#f39c12', ms=6, mec='#7e5109', zorder=9)
    c.texte(0.25, 9.1, M['bilan'], color='#1a1a2e', fontsize=12, va='top', zorder=9)
    c.texte(0.25, 0.8, f"Acte élémentaire {k + 1} / {nA}", color='#555', fontsize=10,
            fontweight='bold', zorder=9)
    c.fin()

    # --- Explications
    c = c_i
    c.debut()
    T = ax_i.transAxes
    col_t = C_TYPE.get(acte['type'], '#f1c40f')
    c.texte(0.04, 0.95, f"Acte {k + 1} : {acte['titre']}", transform=T, color='white',
            fontsize=10.5, fontweight='bold', va='top')
    c.texte(0.04, 0.88, acte['type'].upper(), transform=T, color='#0d0d20', fontsize=9,
            fontweight='bold', va='top', bbox=dict(boxstyle='round,pad=0.3', fc=col_t, ec='none'))
    phases = ["1. repérer les sites donneurs et accepteurs", "2. tracer les flèches courbes",
              "3. le doublet d'électrons se déplace", "4. bilan de l'acte"]
    ph = 0 if t < T1 else 1 if t < T2 else 2 if t < T3 else 3
    for j, txt in enumerate(phases):
        c.texte(0.06, 0.79 - 0.055 * j, ('▶ ' if j == ph else '   ') + txt, transform=T,
                color='#f1c40f' if j == ph else '#777', fontsize=9.5,
                fontweight='bold' if j == ph else 'normal', va='top')
    y = 0.53
    for ligne in acte['texte']:
        c.texte(0.04, y, ligne, transform=T, color='#ddd', fontsize=9.2, va='top')
        y -= 0.06
    y -= 0.03
    for col, txt in ((C_DONNEUR, 'site donneur (doublet d\'électrons)'),
                     (C_ACCEPTEUR, 'site accepteur (δ+ ou ⊕)'),
                     ('#27ae60', 'liaison qui se forme'), ('#c0392b', 'liaison qui se rompt')):
        c.ligne([0.06], [y - 0.015], 'o', color=col, ms=9, transform=T)
        c.texte(0.10, y, txt, transform=T, color='#aaa', fontsize=8.8, va='top')
        y -= 0.05
    c.fin()

    # --- Frise des actes
    c = c_t
    c.debut()
    T = ax_t.transAxes
    larg = 0.96 / nA
    for j, a in enumerate(M['actes']):
        x0 = 0.02 + j * larg
        col = C_TYPE.get(a['type'], '#f1c40f')
        fait = j < k or (j == k and t >= T3)
        c.rectangle(x0, 0.08, larg - 0.01, 0.84, facecolor=col if j == k else '#1c1c38',
                    edgecolor=col, lw=1.5, alpha=0.9 if j == k else 1.0)
        c.texte(x0 + 0.01, 0.78, f"acte {j + 1}" + ("  ✔" if fait else ""), transform=T,
                color='#0d0d20' if j == k else col, fontsize=8.5, fontweight='bold', va='top')
        lim = int(larg * 125)                        # nombre de caractères qui tiennent
        c.texte(x0 + 0.01, 0.40, a['titre'] if len(a['titre']) <= lim else a['titre'][:lim - 1] + '…',
                transform=T, color='#0d0d20' if j == k else '#ccc', fontsize=8, va='top')
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def aller(k):
    nA = len(MECANISMES[etat['meca']]['actes'])
    etat['acte'] = int(np.clip(k, 0, nA - 1))
    etat['t'] = 0.0

def basculer(cle):
    if cle == 'prec':
        aller(etat['acte'] - 1)
    elif cle == 'suiv':
        aller(etat['acte'] + 1)
    elif cle == 'rejouer':
        etat['t'] = 0.0
    else:
        etat['auto'] = not etat['auto']
        boutons['auto'].label.set_text('Enchaîner : ' + ('oui' if etat['auto'] else 'non'))

radio.on_clicked(choisir)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

choisir(etat['meca'])
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(MECANISMES)

def regler(k_meca, k_acte):
    if etat['meca'] != NOMS[k_meca]:
        radio.set_active(k_meca)
    aller(k_acte)
    if etat['auto']:
        basculer('auto')               # l'explication reste sur l'acte choisi

def atome(a):
    M = MECANISMES[etat['meca']]
    k = etat['acte']
    u = lisse((etat['t'] - T2) / (T3 - T2))
    p = (1 - u) * M['etats'][k]['pos'][a] + u * M['etats'][k + 1]['pos'][a]
    return ax_m, p[0], p[1]

def milieu(a, b):
    _, xa, ya = atome(a)
    _, xb, yb = atome(b)
    return ax_m, (xa + xb) / 2, (ya + yb) / 2

ETAPES = [
    dict(titre="1. Des liaisons polarisées",
         texte="Le chlore est plus électronégatif que le carbone : il attire à lui le doublet de la liaison C–Cl. "
               "Le chlore porte une charge partielle δ−, le carbone une charge partielle δ+.",
         eq=r"$\chi(\mathrm{Cl}) = 3{,}2 > \chi(\mathrm{C}) = 2{,}6 \quad\Rightarrow\quad "
            r"\mathrm{C^{\delta+}{-}Cl^{\delta-}}$",
         action=lambda: regler(0, 0), cible=lambda: milieu('C', 'Cl'), duree=9),
    dict(titre="2. Une flèche courbe pour une rupture de liaison",
         texte="Une flèche courbe représente le déplacement d'un doublet d'électrons. Elle part de la liaison C–Cl "
               "et pointe vers Cl : le doublet part entièrement sur le chlore. Il se forme un carbocation C⊕ "
               "(lacune électronique) et un ion chlorure Cl⊖.",
         eq=r"$\mathrm{(CH_3)_3C{-}Cl \longrightarrow (CH_3)_3C^+ + Cl^-}$",
         cible=lambda: atome('C'), duree=10),
    dict(titre="3. Une flèche courbe pour une formation de liaison",
         texte="La flèche part d'un site donneur (un doublet non liant de HO⊖) et va vers un site accepteur "
               "(le carbone C⊕). Le doublet devient la liaison C–O. Le carbocation, formé puis consommé, est "
               "un intermédiaire réactionnel.",
         eq=r"$\mathrm{(CH_3)_3C^+ + HO^- \longrightarrow (CH_3)_3C{-}OH}$",
         action=lambda: regler(0, 1), cible=lambda: atome('O'), duree=10),
    dict(titre="4. Une réaction acide-base : un transfert de proton",
         texte="Le doublet non liant de HO⊖ se lie à l'atome H (δ+) de l'acide, et le doublet de la liaison O–H "
               "part sur l'oxygène : deux flèches pour un seul acte élémentaire. Le proton H⁺ passe de "
               "l'acide à la base.",
         eq=r"$\mathrm{CH_3COOH + HO^- \longrightarrow CH_3COO^- + H_2O}$",
         action=lambda: regler(1, 0), cible=lambda: atome('H'), duree=10),
    dict(titre="5. Saponification : addition sur C=O",
         texte="Dans un ester, le carbone du groupe C=O porte δ+. L'ion hydroxyde s'y fixe, et un doublet de la "
               "double liaison part sur l'oxygène, qui devient O⊖ : on obtient un intermédiaire tétraédrique.",
         eq=r"$\mathrm{R{-}COOR' + HO^- \longrightarrow R{-}C(O^-)(OH){-}OR'}$",
         action=lambda: regler(2, 0), cible=lambda: atome('C'), duree=10),
    dict(titre="6. Saponification : élimination",
         texte="Le doublet de O⊖ reforme la double liaison C=O, et la liaison C–OR' se rompt : l'ion alcoolate "
               "R'O⊖ est éliminé. Il reste un acide carboxylique.",
         eq=r"$\mathrm{R{-}C(O^-)(OH){-}OR' \longrightarrow R{-}COOH + R'O^-}$",
         action=lambda: regler(2, 1), cible=lambda: atome('O2'), duree=10),
    dict(titre="7. Saponification : l'acte acide-base final",
         texte="L'ion alcoolate, base forte, arrache le proton de l'acide : on obtient l'ion carboxylate et "
               "l'alcool. Cet acte est quasi total, c'est pourquoi la saponification est totale.",
         eq=r"$\mathrm{R{-}COOH + R'O^- \longrightarrow R{-}COO^- + R'OH}$",
         action=lambda: regler(2, 2), cible=lambda: atome('H3'), duree=10),
    dict(titre="8. Estérification : 1. protonation (acide-base)",
         texte="L'estérification est lente : on la catalyse avec un acide (H⁺). Le proton se fixe sur l'oxygène "
               "du groupe C=O. Le carbone devient C⊕, bien plus accepteur que C δ+.",
         eq=r"$\mathrm{R{-}COOH + H^+ \longrightarrow R{-}C^+(OH)_2}$",
         action=lambda: regler(3, 0), cible=lambda: atome('Hc'), duree=10),
    dict(titre="9. Estérification : 2. addition de l'alcool",
         texte="Un doublet non liant de l'oxygène de l'alcool attaque le carbone C⊕. C'est cette liaison C–O "
               "qui restera dans l'ester : l'oxygène central de l'ester vient de l'alcool.",
         eq=r"$\mathrm{{-}C^+ + R'{-}OH \longrightarrow {-}C{-}O^+H{-}R'}$",
         action=lambda: regler(3, 1), cible=lambda: atome('O3'), duree=10),
    dict(titre="10. Estérification : 3. transfert de proton (acide-base)",
         texte="Un proton passe de l'oxygène venu de l'alcool vers un groupe OH, qui devient –OH₂⊕ : une "
               "molécule d'eau prête à partir.",
         eq=r"$\mathrm{{-}O^+H{-}R' \rightarrow {-}O{-}R'}\qquad\mathrm{{-}OH \rightarrow {-}OH_2^+}$",
         action=lambda: regler(3, 2), cible=lambda: atome('Hb'), duree=10),
    dict(titre="11. Estérification : 4. élimination d'eau",
         texte="La liaison C–O se rompt, le doublet part sur l'oxygène : une molécule d'eau est éliminée. "
               "L'oxygène de l'eau provient de l'acide carboxylique.",
         eq=r"$\mathrm{{-}C{-}OH_2^+ \longrightarrow {-}C^+ + H_2O}$",
         action=lambda: regler(3, 3), cible=lambda: atome('O2'), duree=10),
    dict(titre="12. Estérification : 5. le catalyseur est régénéré",
         texte="La liaison O–H se rompt et la double liaison C=O se reforme : l'ester est obtenu et H⁺ est "
               "libéré. Consommé à l'acte 1, régénéré à l'acte 5 : H⁺ est un catalyseur. Il n'apparaît pas "
               "dans l'équation de la réaction.",
         eq=r"$\mathrm{R{-}COOH + R'{-}OH \rightleftharpoons R{-}COO{-}R' + H_2O}$",
         action=lambda: regler(3, 4), cible=lambda: atome('Hc'), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Substitution : pourquoi la liaison C–Cl se rompt-elle en donnant Cl⊖
#    et non Cl⊕ ? (électronégativité)
# 2. Pour chaque flèche, nommez le site donneur et le site accepteur.
# 3. Estérification : repérez les actes acide-base (transferts de H⁺).
#    Montrez que H⁺ est un catalyseur. Listez les intermédiaires réactionnels.
# 4. Estérification : d'où vient l'atome d'oxygène central de l'ester ?
#    Et celui de la molécule d'eau ?
# 5. Comparez estérification (équilibre, lente) et saponification (totale) :
#    quel acte rend la saponification totale ?
