# Créé par lavie, le 03/10/2026 en Python 3.14
# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# TRANSFERT DE PROTON : LA RÉACTION ACIDE-BASE (BRØNSTED)
# Chapitre 1 - parties I, III, IV et V du cours
#   Acide : espèce capable de CÉDER un ion H⁺
#   Base  : espèce capable de CAPTER un ion H⁺
#   Demi-équations :  Acide₁ → Base₁ + H⁺      Base₂ + H⁺ → Acide₂
#   Bilan          :  Acide₁ + Base₂ → Base₁ + Acide₂
# Niveau : Terminale spécialité
# Environnement : Thonny (ou EduPython) / Python 3 + matplotlib
# ============================================================
# FONCTIONNALITÉS :
#   - Animation fluide (blitting, temps réel) : ~40-50 images/s même sous
#     Thonny (seuls les éléments qui bougent sont redessinés)
#   - Schémas de Lewis des espèces (doublets liants et non liants, charges)
#   - Animation du transfert de H⁺ : rupture de la liaison X–H (le doublet
#     reste sur X), vol du proton, capture par le doublet non liant de la base
#   - Écriture progressive des demi-équations puis de l'équation bilan
#   - 7 réactions au choix (dont l'eau et HCO₃⁻ amphotères)
#   - Panneau "Méthode 1" du cours, étape active surlignée
#   - Slider vitesse, boutons Rejouer et Pause
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.patches import FancyBboxPatch, Circle
from matplotlib.transforms import Bbox

# ---- Finition globale --------------------------------------
mpl.rcParams.update({
    'figure.dpi'          : 100,
    'font.family'         : 'DejaVu Sans',
    'font.size'           : 10,
    'axes.titleweight'    : 'bold',
    'lines.antialiased'   : True,
    'lines.solid_capstyle': 'round',
    'patch.antialiased'   : True,
    'text.color'          : 'white',
    'axes.labelcolor'     : '#b9b6d6',
    'xtick.color'         : '#8f8cae',
    'ytick.color'         : '#8f8cae',
})

# ============================================================
# PARAMÈTRES
# ============================================================

S  = 0.95                       # longueur d'une liaison dans la scène
OA = np.array([-2.1, 0.0])      # atome réactif de l'acide 1 (porte le H cédé)
OB = np.array([ 2.1, 0.0])      # atome réactif de la base 2 (porte le doublet)
XMIN, XMAX, YMIN, YMAX = -6.2, 6.2, -2.7, 3.3

COUL_ATOME = {'O': '#ff6b6b', 'N': '#5dade2', 'C': '#e0e0e0', 'H': '#ffffff'}
COUL_1 = '#f39c12'              # couple 1 (Acide₁ / Base₁)
COUL_2 = '#22d3ee'              # couple 2 (Acide₂ / Base₂)
COUL_H = '#f1c40f'              # ion H⁺
VITESSE_INIT = 0.7
DUREE = 9.5                     # durée d'un cycle (s, à vitesse 1)

# Chronologie (en s) : début / fin de chaque étape
T_RUPT = (2.8, 3.5)             # rupture de la liaison X–H
T_VOL  = (3.5, 5.5)             # vol de H⁺
T_CAPT = (5.5, 6.4)             # capture par le doublet de la base
T_BIL  = (6.6, 7.2)             # équation bilan


def espece(atomes, liaisons, doublets, charges=None):
    """atomes : [(symbole, x, y)] en unités de liaison, l'atome 0 est l'atome
    réactif placé en (0, 0) ; liaisons : [(i, j, ordre)] ;
    doublets non liants : [(i, angle en degrés)] ; charges : {i: ±1}."""
    return {'atomes': atomes, 'liaisons': liaisons,
            'doublets': doublets, 'charges': charges or {}}


# ACIDES : le H cédé est implicite, à droite de l'atome 0 (angle 0°)
ACIDES = {
    'H2O'     : espece([('O', 0, 0), ('H', -1, 0)], [(0, 1, 1)],
                       [(0, 90), (0, 270)]),
    'H3O+'    : espece([('O', 0, 0), ('H', -1, 0), ('H', 0, -1)],
                       [(0, 1, 1), (0, 2, 1)], [(0, 90)], {0: +1}),
    'NH4+'    : espece([('N', 0, 0), ('H', -1, 0), ('H', 0, 1), ('H', 0, -1)],
                       [(0, 1, 1), (0, 2, 1), (0, 3, 1)], [], {0: +1}),
    'CH3COOH' : espece([('O', 0, 0), ('C', -1, 0), ('O', -1, 1), ('H₃C', -2, 0)],
                       [(0, 1, 1), (1, 2, 2), (1, 3, 1)],
                       [(0, 90), (0, 270), (2, 45), (2, 135)]),
    'lactique': espece([('O', 0, 0), ('C', -1, 0), ('O', -1, 1),
                        ('CH₃–CH(OH)', -2, 0)],
                       [(0, 1, 1), (1, 2, 2), (1, 3, 1)],
                       [(0, 90), (0, 270), (2, 45), (2, 135)]),
    'HCO3-'   : espece([('O', 0, 0), ('C', -1, 0), ('O', -1, 1), ('O', -1, -1)],
                       [(0, 1, 1), (1, 2, 2), (1, 3, 1)],
                       [(0, 90), (0, 270), (2, 45), (2, 135),
                        (3, 180), (3, 270), (3, 0)], {3: -1}),
}

# BASES : le doublet qui capte H⁺ est implicite, à gauche de l'atome 0 (180°)
BASES = {
    'H2O'  : espece([('O', 0, 0), ('H', 1, 0), ('H', 0, -1)],
                    [(0, 1, 1), (0, 2, 1)], [(0, 90)]),
    'HO-'  : espece([('O', 0, 0), ('H', 1, 0)], [(0, 1, 1)],
                    [(0, 90), (0, 270)], {0: -1}),
    'NH3'  : espece([('N', 0, 0), ('H', 1, 0), ('H', 0, 1), ('H', 0, -1)],
                    [(0, 1, 1), (0, 2, 1), (0, 3, 1)], []),
    'HCO3-': espece([('O', 0, 0), ('C', 1, 0), ('O', 1, 1), ('O', 1, -1),
                     ('H', 2, -1)],
                    [(0, 1, 1), (1, 2, 2), (1, 3, 1), (3, 4, 1)],
                    [(0, 90), (0, 270), (2, 45), (2, 135), (3, 180), (3, 270)],
                    {0: -1}),
}

# Réactions proposées : noms en mathtext (A1 + B2 -> B1 + A2)
REACTIONS = [
    {'radio': "CH₃COOH + H₂O", 'A1': 'CH3COOH', 'B2': 'H2O',
     'nA1': r'CH_3COOH', 'nB1': r'CH_3COO^-', 'nB2': r'H_2O', 'nA2': r'H_3O^+',
     'note': "L'eau CAPTE un ion H⁺ :\nici elle joue le rôle de BASE\n"
             "(couple H₃O⁺ / H₂O)."},
    {'radio': "NH₄⁺ + HO⁻", 'A1': 'NH4+', 'B2': 'HO-',
     'nA1': r'NH_4^+', 'nB1': r'NH_3', 'nB2': r'HO^-', 'nA2': r'H_2O',
     'note': "L'ion hydroxyde HO⁻ capte H⁺\net devient une molécule d'eau\n"
             "(couple H₂O / HO⁻)."},
    {'radio': "H₂O + NH₃", 'A1': 'H2O', 'B2': 'NH3',
     'nA1': r'H_2O', 'nB1': r'HO^-', 'nB2': r'NH_3', 'nA2': r'NH_4^+',
     'note': "Ici l'eau CÈDE un ion H⁺ :\nelle joue le rôle d'ACIDE\n"
             "(couple H₂O / HO⁻).\n→ L'eau est AMPHOTÈRE."},
    {'radio': "HCO₃⁻ + HO⁻", 'A1': 'HCO3-', 'B2': 'HO-',
     'nA1': r'HCO_3^-', 'nB1': r'CO_3^{2-}', 'nB2': r'HO^-', 'nA2': r'H_2O',
     'note': "HCO₃⁻ cède H⁺ : c'est l'ACIDE\ndu couple HCO₃⁻ / CO₃²⁻."},
    {'radio': "H₃O⁺ + HCO₃⁻", 'A1': 'H3O+', 'B2': 'HCO3-',
     'nA1': r'H_3O^+', 'nB1': r'H_2O', 'nB2': r'HCO_3^-', 'nA2': r'H_2CO_3',
     'note': "HCO₃⁻ capte H⁺ : c'est la BASE\ndu couple H₂CO₃ / HCO₃⁻.\n"
             "→ HCO₃⁻ est AMPHOTÈRE."},
    {'radio': "Ac. lactique + H₂O", 'A1': 'lactique', 'B2': 'H2O',
     'nA1': r'CH_3{-}CHOH{-}COOH', 'nB1': r'CH_3{-}CHOH{-}COO^-',
     'nB2': r'H_2O', 'nA2': r'H_3O^+',
     'note': "Seul le H du groupe carboxyle\n–COOH est cédé : on obtient\n"
             "l'ion lactate (exercice 6)."},
    {'radio': "CH₃COOH + NH₃", 'A1': 'CH3COOH', 'B2': 'NH3',
     'nA1': r'CH_3COOH', 'nB1': r'CH_3COO^-', 'nB2': r'NH_3', 'nA2': r'NH_4^+',
     'note': "Le doublet non liant de N capte\nH⁺ et devient liant : l'azote\n"
             "porte alors la charge ⊕."},
]

LEGENDES = [
    (0.0,       "Repérer l'ACIDE (il possède un H cédable) et la BASE (elle possède un doublet non liant)."),
    (T_RUPT[0], "La liaison {X}–H se rompt : le doublet de liaison RESTE sur {X}, l'ion H⁺ part seul."),
    (T_VOL[0],  "Transfert de l'ion H⁺ (un proton) de l'acide₁ vers la base₂."),
    (T_CAPT[0], "Le doublet non liant de la base capte H⁺ : il devient un doublet liant."),
    (T_BIL[0],  "Bilan : Acide₁ + Base₂ → Base₁ + Acide₂   (H⁺ n'apparaît pas dans le bilan)."),
]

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
            suivi = self._txt.get(id(a))
            if suivi is None:
                self._txt[id(a)] = [voulu, t, voulu]
                continue
            if voulu != suivi[0]:
                suivi[2] = voulu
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
# FIGURE
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a1a')
fig.suptitle("Réaction acide-base : un transfert d'ion H⁺ entre deux couples",
             fontsize=15, fontweight='bold', color='white')
anim = Animateur(fig)

ax       = fig.add_axes([0.02, 0.36, 0.66, 0.56])
ax_eq    = fig.add_axes([0.02, 0.03, 0.43, 0.30])
ax_radio = fig.add_axes([0.47, 0.03, 0.21, 0.30])
ax_info  = fig.add_axes([0.70, 0.36, 0.28, 0.56])
ax_sl    = fig.add_axes([0.76, 0.25, 0.18, 0.03])
ax_btn1  = fig.add_axes([0.71, 0.10, 0.12, 0.07])
ax_btn2  = fig.add_axes([0.85, 0.10, 0.12, 0.07])


def styler_slider(axs, label, vmin, vmax, vinit, col):
    axs.set_facecolor('#20204a')
    s = Slider(axs, label, vmin, vmax, valinit=vinit, color=col, initcolor='none')
    s.label.set_color('white'); s.valtext.set_color('#b9b6d6')
    if hasattr(s, 'track'):
        s.track.set_facecolor('#2a2a55')
    for sp in axs.spines.values(): sp.set_visible(False)
    return s


def styler_bouton(axb, texte):
    axb.set_facecolor('#20204a')
    b = sans_blit(Button, axb, texte, color='#20204a', hovercolor='#7c4dff')
    b.label.set_color('white'); b.label.set_fontsize(11)
    for sp in axb.spines.values(): sp.set_visible(False)
    return b


sl_v  = styler_slider(ax_sl, "Vitesse", 0.2, 2.0, VITESSE_INIT, '#7c4dff')
anim.curseur(sl_v)
btn_r = styler_bouton(ax_btn1, "Rejouer")
btn_p = styler_bouton(ax_btn2, "Pause")

ax_radio.set_facecolor('#141430')
for sp in ax_radio.spines.values(): sp.set_edgecolor('#2a2a55')
radio = sans_blit(RadioButtons, ax_radio, [r['radio'] for r in REACTIONS],
                  active=0, activecolor='#2ecc71')
for lab in radio.labels:
    lab.set_color('white'); lab.set_fontsize(11)
ax_radio.set_title("Choix de la réaction", fontsize=10, color='#2ecc71')

# ============================================================
# SETUP AXES
# ============================================================


def panneau(axp, titre):
    axp.set_xlim(0, 1); axp.set_ylim(0, 1); axp.axis('off')
    axp.add_patch(FancyBboxPatch((0.015, 0.0), 0.975, 0.97,
                  boxstyle="round,pad=0.0,rounding_size=0.03",
                  transform=axp.transAxes, facecolor='#000000', alpha=0.25,
                  edgecolor='none', zorder=0))
    axp.add_patch(FancyBboxPatch((0.005, 0.02), 0.975, 0.97,
                  boxstyle="round,pad=0.0,rounding_size=0.03",
                  transform=axp.transAxes, facecolor='#141430',
                  edgecolor='#2a2a55', lw=1.2, alpha=0.95, zorder=1))
    axp.text(0.5, 0.91, titre, ha='center', color='#2ecc71', fontsize=12,
             fontweight='bold', transform=axp.transAxes, zorder=3)


def setup_axes():
    ax.set_xlim(XMIN, XMAX); ax.set_ylim(YMIN, YMAX)
    ax.set_aspect('equal'); ax.axis('off')
    grad = np.linspace(0, 1, 256).reshape(-1, 1)
    cmap = mpl.colors.LinearSegmentedColormap.from_list('fond', ['#0b0b1e', '#161634'])
    ax.imshow(grad, extent=[XMIN, XMAX, YMIN, YMAX], aspect='auto',
              cmap=cmap, zorder=0, alpha=0.9, origin='lower')
    ax.axvline(0, color='#ffffff', lw=0.6, alpha=0.08, ls='--', zorder=1)
    panneau(ax_eq, "Écriture de l'équation")
    panneau(ax_info, "Méthode 1 : écrire une réaction acide-base")


setup_axes()

# ============================================================
# ÉTAT
# ============================================================

etat = {'t': 0.0, 'running': True, 'idx': 0, 'dyn': [], 'X': 'O'}

# ============================================================
# CRÉATION DES ÉLÉMENTS
# ============================================================


def direction(angle_deg):
    a = np.radians(angle_deg)
    return np.array([np.cos(a), np.sin(a)])


def est_groupe(sym):
    return sym not in COUL_ATOME


def xy_doublet(p, angle):
    """Petit trait (doublet non liant) placé à côté de l'atome p."""
    d = direction(angle)
    c = p + 0.34 * S * d
    n = np.array([-d[1], d[0]]) * 0.15
    return [c[0] - n[0], c[0] + n[0]], [c[1] - n[1], c[1] + n[1]]


def xy_liaison(p1, p2, r1=0.24, r2=0.24, decal=0.0):
    u = (p2 - p1) / np.linalg.norm(p2 - p1)
    n = np.array([-u[1], u[0]]) * decal
    a, b = p1 + u * r1 + n, p2 - u * r2 + n
    return [a[0], b[0]], [a[1], b[1]]


def symbole_charge(q):
    return {1: '⊕', -1: '⊖'}.get(q, '')


def dessiner_espece(esp, origine, liste):
    """Dessine la partie fixe d'une espèce (sans le site réactif)."""
    pos = [origine + S * np.array([x, y]) for (_, x, y) in esp['atomes']]
    for i, (sym, _, _) in enumerate(esp['atomes']):
        if est_groupe(sym):
            liste.append(ax.text(pos[i][0] + 0.2, pos[i][1], sym, ha='right',
                                 va='center', fontsize=14, color='#b9b6d6', zorder=6))
        else:
            liste.append(ax.text(pos[i][0], pos[i][1], sym, ha='center',
                                 va='center', fontsize=18, fontweight='bold',
                                 color=COUL_ATOME[sym], zorder=6))
    for (i, j, ordre) in esp['liaisons']:
        r1 = 0.24 if not est_groupe(esp['atomes'][i][0]) else 0.32
        r2 = 0.24 if not est_groupe(esp['atomes'][j][0]) else 0.32
        decals = [0.0] if ordre == 1 else [-0.07, 0.07]
        for dc in decals:
            xs, ys = xy_liaison(pos[i], pos[j], r1, r2, dc)
            liste.append(ax.plot(xs, ys, color='#d0d0e0', lw=2.2, zorder=5)[0])
    for (i, ang) in esp['doublets']:
        xs, ys = xy_doublet(pos[i], ang)
        liste.append(ax.plot(xs, ys, color='#d0d0e0', lw=2.2, zorder=5)[0])
    for i, q in esp['charges'].items():
        if i == 0:
            continue                       # charge de l'atome réactif : animée
        p = pos[i] + 0.42 * direction(45)
        liste.append(ax.text(p[0], p[1], symbole_charge(q), ha='center',
                             va='center', fontsize=13, color='#ffffff', zorder=7))


def m(formule):
    return r"$\mathrm{" + formule + "}$"


def construire(idx):
    """(Re)crée tous les éléments qui dépendent de la réaction choisie."""
    anim.retirer(*etat['dyn'])
    for art in etat['dyn']:
        art.remove()
    etat['dyn'] = []
    L = etat['dyn']
    R = REACTIONS[idx]
    acide, base = ACIDES[R['A1']], BASES[R['B2']]
    etat['X'] = acide['atomes'][0][0]
    el = {}

    dessiner_espece(acide, OA, L)
    dessiner_espece(base, OB, L)

    # Site de l'acide : liaison X–H (disparaît), doublet (apparaît)
    H0 = OA + np.array([S, 0.0])
    xs, ys = xy_liaison(OA, H0, 0.24, 0.17)
    el['liaison_A'], = ax.plot(xs, ys, color='#d0d0e0', lw=2.2, zorder=5)
    xs, ys = xy_doublet(OA, 0)
    el['doublet_A'], = ax.plot(xs, ys, color=COUL_1, lw=2.6, zorder=5)

    # Site de la base : doublet (devient liant), liaison X–H (apparaît)
    H1 = OB - np.array([S, 0.0])
    xs, ys = xy_doublet(OB, 180)
    el['doublet_B'], = ax.plot(xs, ys, color=COUL_2, lw=2.6, zorder=5)
    xs, ys = xy_liaison(H1, OB, 0.17, 0.24)
    el['liaison_B'], = ax.plot(xs, ys, color=COUL_2, lw=2.6, zorder=5)

    # Charges de l'atome réactif : avant / après
    qA, qB = acide['charges'].get(0, 0), base['charges'].get(0, 0)
    pA, pB = OA + 0.42 * direction(45), OB + 0.42 * direction(45)
    kw = dict(ha='center', va='center', fontsize=13, zorder=7)
    el['qA_av'] = ax.text(pA[0], pA[1], symbole_charge(qA), color='white', **kw)
    el['qA_ap'] = ax.text(pA[0], pA[1], symbole_charge(qA - 1), color=COUL_1, **kw)
    el['qB_av'] = ax.text(pB[0], pB[1], symbole_charge(qB), color='white', **kw)
    el['qB_ap'] = ax.text(pB[0], pB[1], symbole_charge(qB + 1), color=COUL_2, **kw)

    # Rôles et noms (avant / après)
    kw = dict(ha='center', va='center', zorder=7)
    el['role_A_av'] = ax.text(OA[0] - 0.6, 2.25, "Acide₁  (cède H⁺)", color=COUL_1,
                              fontsize=13, fontweight='bold', **kw)
    el['role_A_ap'] = ax.text(OA[0] - 0.6, 2.25, "Base₁", color=COUL_1,
                              fontsize=13, fontweight='bold', **kw)
    el['role_B_av'] = ax.text(OB[0] + 0.6, 2.25, "Base₂  (capte H⁺)", color=COUL_2,
                              fontsize=13, fontweight='bold', **kw)
    el['role_B_ap'] = ax.text(OB[0] + 0.6, 2.25, "Acide₂", color=COUL_2,
                              fontsize=13, fontweight='bold', **kw)
    el['nom_A_av'] = ax.text(OA[0] - 0.6, -1.95, m(R['nA1']), color='white', fontsize=16, **kw)
    el['nom_A_ap'] = ax.text(OA[0] - 0.6, -1.95, m(R['nB1']), color=COUL_1, fontsize=16, **kw)
    el['nom_B_av'] = ax.text(OB[0] + 0.6, -1.95, m(R['nB2']), color='white', fontsize=16, **kw)
    el['nom_B_ap'] = ax.text(OB[0] + 0.6, -1.95, m(R['nA2']), color=COUL_2, fontsize=16, **kw)

    # Équations (panneau du bas)
    T = dict(transform=ax_eq.transAxes, fontsize=14, zorder=3, va='center')
    el['eq1'] = ax_eq.text(0.04, 0.72, "Couple 1 :   " + m(R['nA1']) + "  →  "
                           + m(R['nB1']) + "  +  " + m('H^+'), color=COUL_1, **T)
    el['eq2'] = ax_eq.text(0.04, 0.53, "Couple 2 :   " + m(R['nB2']) + "  +  "
                           + m('H^+') + "  →  " + m(R['nA2']), color=COUL_2, **T)
    el['eq3'] = ax_eq.text(0.04, 0.32, "Bilan :   " + m(R['nA1']) + "  +  " + m(R['nB2'])
                           + "  →  " + m(R['nB1']) + "  +  " + m(R['nA2']),
                           color='white', fontweight='bold', **T)
    el['eq4'] = ax_eq.text(0.04, 0.12, "Couples mis en jeu :   " + m(R['nA1']) + " / "
                           + m(R['nB1']) + "     et     " + m(R['nA2']) + " / "
                           + m(R['nB2']), color='#b9b6d6', **T)

    # Remarque propre à la réaction (panneau de droite)
    el['note'] = ax_info.text(0.07, 0.15, R['note'], color=COUL_H, fontsize=11,
                              va='center', transform=ax_info.transAxes, zorder=3)

    L.extend(el.values())
    elems.update(el)
    # Traits qui changent à chaque image : mobiles ; textes : lents
    anim.ajouter(el['liaison_A'], el['doublet_A'], el['doublet_B'], el['liaison_B'])
    anim.ajouter(*[el[k] for k in ('qA_av', 'qA_ap', 'qB_av', 'qB_ap',
                                   'role_A_av', 'role_A_ap', 'role_B_av', 'role_B_ap',
                                   'nom_A_av', 'nom_A_ap', 'nom_B_av', 'nom_B_ap',
                                   'eq1', 'eq2', 'eq3', 'eq4')], lent=True)
    anim.tout_redessiner()


# ---- Éléments communs à toutes les réactions ----------------
elems = {}
# Halos (H cédable et doublet de la base)
elems['halo_H'] = Circle((0, 0), 0.33, color=COUL_H, alpha=0.0, zorder=3)
elems['halo_B'] = Circle((0, 0), 0.30, color=COUL_2, alpha=0.0, zorder=3)
ax.add_patch(elems['halo_H']); ax.add_patch(elems['halo_B'])
# Le proton qui voyage
elems['H']      = ax.text(0, 0, "H", ha='center', va='center', fontsize=18,
                          fontweight='bold', color='white', zorder=9)
elems['Hplus']  = ax.text(0, 0, "+", ha='center', va='center', fontsize=13,
                          fontweight='bold', color=COUL_H, zorder=9)
elems['arc'],   = ax.plot([], [], ls=(0, (2, 3)), color=COUL_H, lw=1.5, zorder=2)
# Légende de l'étape en cours
elems['legende'] = ax.text(0, 3.0, "", ha='center', va='center', fontsize=12,
                           color='white', zorder=8,
                           bbox=dict(boxstyle='round,pad=0.4', fc='#141430',
                                     ec='#2a2a55', alpha=0.9))

# Panneau Méthode 1 + définitions
TI = dict(transform=ax_info.transAxes, zorder=3, va='center')
ETAPES_METHODE = ["1. Identifier les 2 couples acide/base.",
                  "2. Prendre l'acide du 1ᵉʳ couple\n    et la base du 2ᵉ couple.",
                  "3. Additionner les demi-équations\n    sans faire figurer H⁺."]
elems['etapes'] = [ax_info.text(0.07, y, s, fontsize=12, **TI)
                   for y, s in zip([0.79, 0.67, 0.53], ETAPES_METHODE)]
ax_info.text(0.07, 0.40, "Acide (Brønsted) : CÈDE un ion H⁺", color=COUL_1,
             fontsize=11, **TI)
ax_info.text(0.07, 0.33, "Base (Brønsted) : CAPTE un ion H⁺", color=COUL_2,
             fontsize=11, **TI)
ax_info.plot([0.07, 0.93], [0.27, 0.27], color='#2a2a55', lw=1,
             transform=ax_info.transAxes, zorder=3)
anim.ajouter(elems['halo_H'], elems['halo_B'], elems['H'], elems['Hplus'], elems['arc'])
anim.ajouter(elems['legende'], *elems['etapes'], lent=True)

construire(0)

# ============================================================
# CALLBACKS
# ============================================================


def rejouer(event):
    etat['t'] = 0.0
    etat['running'] = True
    btn_p.label.set_text("Pause")
    anim.tout_redessiner()


def pause(event):
    etat['running'] = not etat['running']
    btn_p.label.set_text("Pause" if etat['running'] else "Lecture")
    anim.tout_redessiner()


def choisir(label):
    etat['idx'] = [r['radio'] for r in REACTIONS].index(label)
    construire(etat['idx'])
    rejouer(None)


btn_r.on_clicked(rejouer)
btn_p.on_clicked(pause)
radio.on_clicked(choisir)

# ============================================================
# UPDATE
# ============================================================


def lisse(t, t0, t1):
    """Rampe douce de 0 (t <= t0) à 1 (t >= t1)."""
    u = np.clip((t - t0) / (t1 - t0), 0.0, 1.0)
    return u * u * (3 - 2 * u)


def palier(k, n=6):
    """Fondu par paliers : les textes ne sont redessinés que n fois."""
    return round(k * n) / n


def fondu(a_av, a_ap, k):
    k = palier(k)
    a_av.set_alpha(1 - k); a_ap.set_alpha(k)


def update(dt):
    if etat['running'] and etat['t'] < DUREE:
        etat['t'] = min(DUREE, etat['t'] + dt * sl_v.val)
    t = etat['t']
    el = elems

    k_rupt = lisse(t, *T_RUPT)
    k_vol  = lisse(t, *T_VOL)
    k_capt = lisse(t, *T_CAPT)
    pulse  = 0.6 + 0.4 * np.sin(2 * np.pi * 1.2 * t)

    # --- Site de l'acide
    el['liaison_A'].set_alpha(1 - k_rupt)
    el['doublet_A'].set_alpha(k_rupt)
    fondu(el['qA_av'], el['qA_ap'], k_rupt)
    fondu(el['role_A_av'], el['role_A_ap'], k_rupt)
    fondu(el['nom_A_av'], el['nom_A_ap'], k_rupt)

    # --- Trajet du proton (arc au-dessus des deux espèces)
    H0 = OA + np.array([S, 0.0])
    H1 = OB - np.array([S, 0.0])
    depart = H0 + np.array([0.25 * k_rupt, 0.0])
    x = depart[0] + (H1[0] - depart[0]) * k_vol
    y = depart[1] + 1.4 * np.sin(np.pi * k_vol)
    el['H'].set_position((x, y))
    el['Hplus'].set_position((x + 0.2, y + 0.2))
    el['Hplus'].set_alpha(k_rupt * (1 - k_capt))
    el['halo_H'].set_center((x, y))
    el['halo_H'].set_alpha(0.35 * pulse * (1 - k_capt))

    u = np.linspace(0, 1, 60)
    el['arc'].set_data(H0[0] + 0.25 + (H1[0] - H0[0] - 0.25) * u,
                       H0[1] + 1.4 * np.sin(np.pi * u))
    el['arc'].set_alpha(0.6 * lisse(t, 2.3, 2.9) * (1 - lisse(t, *T_BIL)))

    # --- Site de la base
    el['doublet_B'].set_alpha(1 - k_capt)
    el['liaison_B'].set_alpha(k_capt)
    c = OB + 0.34 * S * direction(180)
    el['halo_B'].set_center((c[0], c[1]))
    el['halo_B'].set_alpha(0.30 * pulse * (1 - k_capt))
    fondu(el['qB_av'], el['qB_ap'], k_capt)
    fondu(el['role_B_av'], el['role_B_ap'], k_capt)
    fondu(el['nom_B_av'], el['nom_B_ap'], k_capt)

    # --- Équations
    el['eq1'].set_alpha(palier(lisse(t, 2.0, 2.6)))
    el['eq2'].set_alpha(palier(lisse(t, T_CAPT[0], T_CAPT[0] + 0.6)))
    el['eq3'].set_alpha(palier(lisse(t, *T_BIL)))
    el['eq4'].set_alpha(palier(lisse(t, T_BIL[1] + 0.2, T_BIL[1] + 0.8)))

    # --- Légende de l'étape
    texte = [s for (t0, s) in LEGENDES if t >= t0][-1]
    el['legende'].set_text(texte.format(X=etat['X']))

    # --- Méthode : étape active
    active = 0 if t < 2.0 else (1 if t < T_BIL[0] else 2)
    for i, txt in enumerate(el['etapes']):
        txt.set_color('white' if i == active else '#6f6c8e')
        txt.set_fontweight('bold' if i == active else 'normal')

# ============================================================
# LANCEMENT
# ============================================================


# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def reaction(i, t0=0.0):
    """Choisit la réaction i et place l'animation à la date t0 (puis elle continue)."""
    if etat['idx'] != i:
        radio.set_active(i)
    etat['t'] = t0
    etat['running'] = True
    btn_p.label.set_text("Pause")

def sur_H():
    x, y = elems['H'].get_position()
    return ax, x, y

ETAPES = [
    dict(titre="1. Un acide selon Brønsted",
         texte="Un acide est une espèce chimique capable de CÉDER un ion hydrogène H⁺ (un proton). Ici "
               "l'acide éthanoïque CH₃COOH : le H lié à l'oxygène du groupe carboxyle peut être cédé.",
         eq=r"$\mathrm{AH} \;\rightarrow\; \mathrm{A^-} + \mathrm{H^+}$",
         action=lambda: reaction(0), cible=lambda: (ax, OA[0], OA[1]), duree=12),
    dict(titre="2. Une base selon Brønsted",
         texte="Une base est une espèce capable de CAPTER un ion H⁺. Elle possède un doublet non liant "
               "(ici sur l'oxygène de l'eau) qui va accueillir le proton.",
         eq=r"$\mathrm{B} + \mathrm{H^+} \;\rightarrow\; \mathrm{BH^+}$",
         action=lambda: reaction(0), cible=lambda: (ax, OB[0] - 0.3, OB[1]), duree=12),
    dict(titre="3. La liaison se rompt",
         texte="La liaison O–H de l'acide se rompt : le doublet de la liaison reste sur l'oxygène (qui "
               "porte alors une charge −), et l'ion H⁺ part seul.",
         eq=r"$\mathrm{CH_3COOH} \;\rightarrow\; \mathrm{CH_3COO^-} + \mathrm{H^+}$",
         action=lambda: reaction(0, T_RUPT[0] - 0.4), cible=sur_H, duree=10),
    dict(titre="4. Le transfert du proton",
         texte="L'ion H⁺ passe de l'acide vers la base. Une réaction acide-base est un TRANSFERT D'ION "
               "H⁺ entre l'acide d'un couple et la base d'un autre couple.",
         eq=r"$\mathrm{Acide_1} \;\rightarrow\; \mathrm{Base_2}$",
         action=lambda: reaction(0, T_VOL[0] - 0.2), cible=sur_H, duree=10),
    dict(titre="5. Le bilan",
         texte="Le doublet non liant de la base capte H⁺ et devient liant. L'ion H⁺ n'apparaît pas dans "
               "l'équation bilan : il est seulement échangé.",
         eq=r"$\mathrm{Acide_1 + Base_2 \;\rightarrow\; Base_1 + Acide_2}$",
         action=lambda: reaction(0, T_CAPT[0] - 0.2), cible=lambda: (ax_eq, 0.5, 0.5, 'axes'),
         duree=12),
    dict(titre="6. Les couples acide / base",
         texte="CH₃COOH / CH₃COO⁻ et H₃O⁺ / H₂O sont deux couples acide / base : dans chaque couple, "
               "l'acide et la base diffèrent d'un ion H⁺.",
         eq=r"$\mathrm{Acide} = \mathrm{Base} + \mathrm{H^+}$",
         cible=lambda: (ax_eq, 0.5, 0.5, 'axes'), duree=12),
    dict(titre="7. L'eau est amphotère",
         texte="Avec l'ammoniac, l'eau CÈDE un ion H⁺ : elle joue le rôle d'acide (couple H₂O / HO⁻). Avec "
               "l'acide éthanoïque, elle captait H⁺ (couple H₃O⁺ / H₂O). Une espèce qui peut être acide ou "
               "base est amphotère.",
         eq=r"$\mathrm{H_2O + NH_3 \;\rightarrow\; HO^- + NH_4^+}$",
         action=lambda: reaction(2), cible=lambda: (ax, OA[0], OA[1]), duree=14),
    dict(titre="8. L'ion hydrogénocarbonate est amphotère aussi",
         texte="HCO₃⁻ cède H⁺ à HO⁻ (il est l'acide du couple HCO₃⁻ / CO₃²⁻) mais capte H⁺ venant de H₃O⁺ "
               "(il est la base du couple H₂CO₃ / HCO₃⁻).",
         eq=r"$\mathrm{HCO_3^- + HO^- \;\rightarrow\; CO_3^{2-} + H_2O}$",
         action=lambda: reaction(3), cible=lambda: (ax, OA[0], OA[1]), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Pour CH₃COOH + H₂O : quelle liaison se rompt ? Sur quel atome reste le
#    doublet de cette liaison ? Pourquoi l'ion carboxylate porte-t-il un ⊖ ?
# 2. Comparez "CH₃COOH + H₂O" et "H₂O + NH₃" : quel rôle joue l'eau dans
#    chaque cas ? Quel mot du cours désigne une telle espèce ?
# 3. Même question pour HCO₃⁻ ("HCO₃⁻ + HO⁻" puis "H₃O⁺ + HCO₃⁻").
# 4. Écrivez à la main les deux demi-équations pour "NH₄⁺ + HO⁻", additionnez-les
#    puis vérifiez avec l'animation :
#       NH₄⁺ → NH₃ + H⁺   et   HO⁻ + H⁺ → H₂O   donc   NH₄⁺ + HO⁻ → NH₃ + H₂O
# 5. Vérifiez la conservation de la charge dans chaque bilan : par exemple
#    H₃O⁺ + HCO₃⁻ → H₂O + H₂CO₃ : (+1) + (−1) = 0 + 0.
# 6. Pourquoi, dans l'acide lactique CH₃–CHOH–COOH, n'est-ce pas le H du groupe
#    –OH du milieu de la chaîne qui est cédé ?
