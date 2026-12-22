# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Spectroscopie infrarouge — identifier les groupes
# Niveau : Terminale spécialité (chapitre 2 : méthodes physiques d'analyse)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Un spectre IR donne la transmittance T en fonction du nombre d'onde
# σ = 1/λ (en cm⁻¹, axe gradué de 4000 à 400 cm⁻¹).
# Une liaison absorbe le rayonnement IR dont la fréquence correspond à sa
# fréquence de vibration : chaque bande d'absorption (creux du spectre)
# signale un type de liaison (table du cours).
#
# Utilisation :
#   - déplacez le curseur (ou cliquez sur le spectre) : si une liaison de la molécule
#     absorbe à ce nombre d'onde, elle se met à vibrer ;
#   - « Molécule mystère » : identifiez les groupes à partir du spectre.
#
# (Pour le professeur : spectres modélisés par des bandes gaussiennes placées
#  d'après les tables ; l'empreinte digitale < 1500 cm⁻¹ est simplifiée.)
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

# ============================================================
# TABLE DU COURS
# ============================================================

TABLE = [  # (liaison, min, max, intensité, couleur)
    ('O–H alcool libre', 3500, 3700, 'forte, fine', '#5dade2'),
    ('O–H alcool lié', 3200, 3400, 'forte, large', '#3498db'),
    ('O–H acide carboxylique', 2500, 3200, 'forte à moyenne, large', '#1abc9c'),
    ('N–H amine', 3100, 3500, 'moyenne', '#9b59b6'),
    ('N–H amine ou amide', 1560, 1640, 'forte ou moyenne', '#8e44ad'),
    ('C_tri–H', 3000, 3100, 'moyenne', '#f5b041'),
    ('C_tét–H', 2800, 3000, 'forte', '#e67e22'),
    ('C=O ester', 1700, 1740, 'forte', '#e74c3c'),
    ('C=O aldéhyde et cétone', 1650, 1730, 'forte', '#ec7063'),
    ('C=O acide', 1680, 1710, 'forte', '#c0392b'),
    ('C–O (hors table)', 1000, 1300, 'forte', '#7f8c8d'),
]
NOM_TABLE = [l[0] for l in TABLE]

# ============================================================
# MOLÉCULES : atomes (texte, x, y), liaisons (i, j, ordre), bandes
#   bande : (centre en cm⁻¹, largeur, profondeur, ligne de la table, liaison qui vibre)
# ============================================================

def chaine(*groupes, y=0.0, pas=1.25):
    return [(g, k * pas, y) for k, g in enumerate(groupes)]

MOLECULES = {
    'Pentane': dict(
        atomes=chaine('H₃C', 'CH₂', 'CH₂', 'CH₂', 'CH₃') + [('H', 1.25, 1.0)],
        liaisons=[(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 1), (1, 5, 1)],
        bandes=[(2960, 35, 0.85, 'C_tét–H', 4), (2875, 30, 0.6, 'C_tét–H', 4),
                (1465, 18, 0.45, None, None), (1380, 12, 0.3, None, None)]),
    'Éthanol (liquide)': dict(
        atomes=chaine('H₃C', 'CH₂', 'O', 'H') + [('H', 1.25, 1.0)],
        liaisons=[(0, 1, 1), (1, 2, 1), (2, 3, 1), (1, 4, 1)],
        bandes=[(3330, 150, 0.75, 'O–H alcool lié', 2), (2975, 30, 0.7, 'C_tét–H', 3),
                (2890, 25, 0.45, 'C_tét–H', 3), (1050, 25, 0.8, 'C–O (hors table)', 1),
                (1380, 15, 0.3, None, None), (880, 12, 0.35, None, None)]),
    'Éthanol (gaz)': dict(
        atomes=chaine('H₃C', 'CH₂', 'O', 'H') + [('H', 1.25, 1.0)],
        liaisons=[(0, 1, 1), (1, 2, 1), (2, 3, 1), (1, 4, 1)],
        bandes=[(3660, 18, 0.5, 'O–H alcool libre', 2), (2985, 30, 0.65, 'C_tét–H', 3),
                (2900, 25, 0.4, 'C_tét–H', 3), (1065, 25, 0.75, 'C–O (hors table)', 1)]),
    'Éthanal': dict(
        atomes=[('H₃C', 0, 0), ('C', 1.25, 0), ('O', 2.2, 0.75), ('H', 2.2, -0.75),
                ('H', 0, 1.0)],
        liaisons=[(0, 1, 1), (1, 2, 2), (1, 3, 1), (0, 4, 1)],
        bandes=[(1730, 20, 0.95, 'C=O aldéhyde et cétone', 1), (2820, 18, 0.5, None, 2),
                (2720, 18, 0.45, None, 2), (2990, 20, 0.25, 'C_tét–H', 3),
                (1390, 15, 0.45, None, None), (1120, 15, 0.45, None, None)]),
    'Propanone': dict(
        atomes=[('H₃C', 0, 0), ('C', 1.25, 0), ('O', 1.25, 1.1), ('CH₃', 2.5, 0),
                ('H', 0, 1.0)],
        liaisons=[(0, 1, 1), (1, 2, 2), (1, 3, 1), (0, 4, 1)],
        bandes=[(1715, 22, 0.95, 'C=O aldéhyde et cétone', 1), (3005, 25, 0.35, 'C_tét–H', 3),
                (1360, 15, 0.65, None, None), (1220, 18, 0.65, None, None)]),
    'Acide éthanoïque': dict(
        atomes=[('H₃C', 0, 0), ('C', 1.25, 0), ('O', 1.25, 1.1), ('O', 2.5, 0), ('H', 3.5, 0),
                ('H', 0, 1.0)],
        liaisons=[(0, 1, 1), (1, 2, 2), (1, 3, 1), (3, 4, 1), (0, 5, 1)],
        bandes=[(3000, 280, 0.6, 'O–H acide carboxylique', 3), (1710, 22, 0.95, 'C=O acide', 1),
                (1290, 22, 0.65, 'C–O (hors table)', 2), (2950, 20, 0.25, 'C_tét–H', 4),
                (1410, 15, 0.4, None, None), (940, 25, 0.4, None, None)]),
    "Éthanoate d'éthyle (ester)": dict(
        atomes=[('H₃C', 0, 0), ('C', 1.25, 0), ('O', 1.25, 1.1), ('O', 2.5, 0), ('CH₂', 3.75, 0),
                ('CH₃', 5.0, 0), ('H', 0, 1.0)],
        liaisons=[(0, 1, 1), (1, 2, 2), (1, 3, 1), (3, 4, 1), (4, 5, 1), (0, 6, 1)],
        bandes=[(1742, 20, 0.95, 'C=O ester', 1), (1240, 25, 0.85, 'C–O (hors table)', 2),
                (2985, 28, 0.5, 'C_tét–H', 5), (1050, 20, 0.6, None, None),
                (1370, 15, 0.45, None, None)]),
    'Éthylamine (amine)': dict(
        atomes=chaine('H₃C', 'CH₂', 'N', 'H') + [('H', 2.5, 1.0), ('H', 1.25, 1.0)],
        liaisons=[(0, 1, 1), (1, 2, 1), (2, 3, 1), (2, 4, 1), (1, 5, 1)],
        bandes=[(3370, 35, 0.4, 'N–H amine', 2), (3290, 35, 0.35, 'N–H amine', 3),
                (1600, 30, 0.4, 'N–H amine ou amide', 2), (2965, 30, 0.7, 'C_tét–H', 4),
                (2870, 25, 0.45, 'C_tét–H', 4), (1080, 20, 0.35, None, None)]),
}
SIGMA = np.linspace(400, 4000, 1800)

def spectre(nom):
    """Transmittance T(σ) de la molécule (bandes gaussiennes)."""
    T = 0.93 - 0.03 * (SIGMA - 400) / 3600
    for c, w, d, _, _ in MOLECULES[nom]['bandes']:
        T = T * (1 - d * np.exp(-0.5 * ((SIGMA - c) / w)**2))
    # petites bandes de l'empreinte digitale (toujours les mêmes pour une molécule)
    r = np.random.default_rng(sum(map(ord, nom)))
    for c in r.uniform(450, 1450, 7):
        T = T * (1 - r.uniform(0.05, 0.2) * np.exp(-0.5 * ((SIGMA - c) / 10)**2))
    return T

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
titre = fig.suptitle("", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_sp = fig.add_axes([0.05, 0.56, 0.92, 0.37])
ax_mol = fig.add_axes([0.02, 0.04, 0.30, 0.37])
ax_r = fig.add_axes([0.33, 0.04, 0.17, 0.37])
ax_tab = fig.add_axes([0.52, 0.04, 0.46, 0.37])

ax_sp.set_facecolor('#fbfbf8')
ax_sp.set_xlim(4000, 400); ax_sp.set_ylim(0, 1.12)
ax_sp.set_xlabel("nombre d'onde σ (cm⁻¹)", fontsize=9.5, color='#ccc')
ax_sp.set_ylabel("Transmittance", fontsize=9.5, color='#ccc')
ax_sp.tick_params(colors='#ccc', labelsize=8.5)
ax_sp.grid(True, alpha=0.25)
courbe, = ax_sp.plot([], [], color='#1a1a1a', lw=1.6, zorder=3)
anim.ajouter(courbe)
c_sp = Calque(anim, ax_sp)

ax_mol.set_facecolor('#05050f'); ax_mol.set_xticks([]); ax_mol.set_yticks([])
for sp in ax_mol.spines.values(): sp.set_edgecolor('#333')
ax_mol.set_xlim(-1.0, 6.0); ax_mol.set_ylim(-2.2, 2.4); ax_mol.set_aspect('equal')
ax_mol.set_title("La molécule", fontsize=10, color='white', pad=4)
c_mol = Calque(anim, ax_mol)

ax_tab.set_facecolor('#0d0d20'); ax_tab.set_xticks([]); ax_tab.set_yticks([])
for sp in ax_tab.spines.values(): sp.set_edgecolor('#333')
ax_tab.set_xlim(0, 1); ax_tab.set_ylim(0, 1)
ax_tab.set_title("Table spectroscopique IR (simplifiée, cours)", fontsize=10, color='white',
                 pad=4)
for k, (nom, a, b, inten, col) in enumerate(TABLE):
    y = 0.91 - k * 0.079
    ax_tab.text(0.03, y, nom.replace('_tri', 'tri').replace('_tét', 'tét'), color=col,
                fontsize=9, va='center', fontweight='bold')
    ax_tab.text(0.50, y, f"{a} – {b} cm⁻¹", color='#ddd', fontsize=9, va='center')
    ax_tab.text(0.76, y, inten, color='#aaa', fontsize=8, va='center')
c_tab = Calque(anim, ax_tab)

ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
ax_r.set_title("Molécule", fontsize=9, color='white', pad=3, loc='left')
radio = sans_blit(RadioButtons, ax_r, list(MOLECULES), active=1, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(8.5)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

ax_s = fig.add_axes([0.07, 0.475, 0.53, 0.022])
ax_s.set_facecolor('#0d0d20')
# curseur gradué comme le spectre (de 4000 à 400 cm⁻¹) : on règle -σ
sl = Slider(ax_s, 'σ', -4000, -400, valinit=-3330, valstep=5, color='#f1c40f')
sl.label.set_color('white'); sl.valtext.set_visible(False)
anim.curseur(sl)
boutons = {}
for k, (cle, txt) in enumerate([('attrib', 'Attributions : oui'), ('zones', 'Zones de la table'),
                                ('mystere', 'Molécule mystère')]):
    axb = fig.add_axes([0.64 + 0.115 * k, 0.463, 0.105, 0.045])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(9)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'mol': list(MOLECULES)[1], 'attrib': True, 'zones': False, 'mystere': False,
        'phase': 0.0}

def choisir(nom):
    etat['mol'] = nom
    etat['T'] = spectre(nom)
    courbe.set_data(SIGMA, etat['T'])

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    etat['phase'] += dt
    mol = MOLECULES[etat['mol']]
    s = -sl.val                                   # nombre d'onde σ (cm⁻¹)
    # Absorption de chaque bande au nombre d'onde du curseur
    absorb = [d * np.exp(-0.5 * ((s - c) / w)**2) for c, w, d, _, _ in mol['bandes']]
    k_max = int(np.argmax(absorb))
    a_max = absorb[k_max]
    bande = mol['bandes'][k_max]
    actif = a_max > 0.15

    # --- Spectre
    c = c_sp
    c.debut()
    if etat['zones']:
        for nom, a, b, inten, col in TABLE:
            c.rectangle(b, 0, a - b, 1.12, facecolor=col, alpha=0.12, zorder=1)
    if etat['attrib'] and not etat['mystere']:
        # une seule étiquette par liaison, placée sur sa bande la plus intense
        meilleure = {}
        for cc, w, d, cle, lia in mol['bandes']:
            if cle is None and lia is None:
                continue
            nom = (cle or 'C–H aldéhyde').replace('_tri', 'tri').replace('_tét', 'tét')
            if nom not in meilleure or d > meilleure[nom][2]:
                meilleure[nom] = (cc, w, d, cle)
        for nom, (cc, w, d, cle) in meilleure.items():
            T_c = float(np.interp(cc, SIGMA, etat['T']))
            col = next((t[4] for t in TABLE if t[0] == cle), '#555')
            if T_c > 0.2:      # sous le creux
                c.texte(cc, T_c - 0.05, nom, color=col, fontsize=8.5, ha='center',
                        va='top', fontweight='bold', zorder=5)
            else:              # creux profond : à droite de la bande
                c.texte(cc - 1.2 * w - 15, 0.12, nom, color=col, fontsize=8.5, ha='left',
                        va='center', fontweight='bold', zorder=5)
    c.vligne(s, color='#f39c12', lw=2, alpha=0.9, zorder=4)
    T_s = float(np.interp(s, SIGMA, etat['T']))
    c.ligne([s], [T_s], 'o', color='#f39c12', ms=8, zorder=6)
    c.texte(s, 1.10, f'{s:.0f} cm⁻¹  →  T = {T_s:.2f}', color='#d35400', fontsize=9,
            ha='center', va='top', fontweight='bold', zorder=6,
            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='#f39c12', alpha=0.9))
    c.fin()

    # --- Molécule : la liaison qui absorbe vibre
    c = c_mol
    c.debut()
    if etat['mystere']:
        c.texte(2.5, 0.0, '?', color='#f1c40f', fontsize=60, ha='center', va='center',
                fontweight='bold')
        c.texte(2.5, -1.9, 'Quels groupes caractéristiques ?', color='#ccc', fontsize=9.5,
                ha='center')
    else:
        pos = np.array([[x, y] for _, x, y in mol['atomes']], float)
        vib = bande[4] if actif else None
        if vib is not None:
            i, j, _ = mol['liaisons'][vib]
            dirv = pos[j] - pos[i]
            dirv = dirv / np.linalg.norm(dirv)
            amp = 0.18 * min(a_max / 0.6, 1.0)
            freq = bande[0] / 1000.0                  # plus σ est grand, plus c'est rapide
            pos[j] = pos[j] + amp * np.sin(2 * np.pi * freq * 2 * etat['phase']) * dirv
        for n, (i, j, ordre) in enumerate(mol['liaisons']):
            p, q = pos[i], pos[j]
            u = (q - p) / np.linalg.norm(q - p)
            p2, q2 = p + 0.32 * u, q - 0.32 * u
            col = '#f39c12' if n == vib else '#ccc'
            lw = 3 if n == vib else 2
            if ordre == 2:
                nrm = np.array([-u[1], u[0]]) * 0.09
                for sgn in (1, -1):
                    c.ligne([p2[0] + sgn * nrm[0], q2[0] + sgn * nrm[0]],
                            [p2[1] + sgn * nrm[1], q2[1] + sgn * nrm[1]], color=col, lw=lw)
            else:
                c.ligne([p2[0], q2[0]], [p2[1], q2[1]], color=col, lw=lw)
        for (txt, _, _), (x, y) in zip(mol['atomes'], pos):
            col = {'O': '#e74c3c', 'N': '#5dade2', 'H': '#ecf0f1'}.get(txt, '#bdc3c7')
            c.texte(x, y, txt, color=col, fontsize=13, ha='center', va='center',
                    fontweight='bold', zorder=5)
        if actif:
            cle = bande[3] or 'C–H aldéhyde'
            c.texte(2.5, -1.9, f"la liaison {cle.replace('_tri', 'tri').replace('_tét', 'tét')} "
                    f"absorbe et vibre", color='#f39c12', fontsize=10, ha='center',
                    fontweight='bold')
        else:
            c.texte(2.5, -1.9, "aucune liaison n'absorbe ici (T ≈ 1)", color='#888',
                    fontsize=9.5, ha='center')
    c.fin()

    # --- Table : ligne correspondant au curseur
    c = c_tab
    c.debut()
    for k, (nom, a, b, inten, col) in enumerate(TABLE):
        if a <= s <= b:
            y = 0.91 - k * 0.079
            c.rectangle(0.01, y - 0.035, 0.98, 0.07, facecolor='#f1c40f', alpha=0.18, zorder=0)
    c.fin()
    titre.set_text("Spectre infrarouge : " + ("molécule mystère" if etat['mystere'] else
                                               etat['mol']))

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_mol(label):
    choisir(label)

def basculer(cle):
    if cle == 'attrib':
        etat['attrib'] = not etat['attrib']
        boutons['attrib'].label.set_text('Attributions : ' + ('oui' if etat['attrib'] else 'non'))
    elif cle == 'zones':
        etat['zones'] = not etat['zones']
    else:
        if not etat['mystere']:
            noms = [n for n in MOLECULES if n != etat['mol']]
            choisir(noms[np.random.randint(len(noms))])
            etat['mystere'] = True
            boutons['mystere'].label.set_text('Révéler')
        else:
            etat['mystere'] = False
            boutons['mystere'].label.set_text('Molécule mystère')

def on_clic(event):
    # un clic sur le spectre place le curseur
    if event.inaxes is ax_sp and event.xdata is not None:
        sl.set_val(-round(event.xdata / 5) * 5)

radio.on_clicked(on_mol)
fig.canvas.mpl_connect('button_press_event', on_clic)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

choisir(etat['mol'])
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(MOLECULES)

def regler(mol, sigma, zones=False):
    if etat['mystere']:
        basculer('mystere')
    radio.set_active(NOMS.index(mol))
    sl.set_val(-sigma)
    if etat['zones'] != zones:
        basculer('zones')

def creux():
    s = -sl.val
    return ax_sp, s, float(np.interp(s, SIGMA, etat['T']))

ETAPES = [
    dict(titre="1. Lire un spectre infrarouge",
         texte="Un spectre IR donne la transmittance T (fraction du rayonnement transmise) en fonction du "
               "nombre d'onde σ = 1/λ, en cm⁻¹. L'axe est gradué de droite à gauche, de 4000 à 400 cm⁻¹. "
               "Une absorption se lit comme un creux, appelé bande.",
         eq=r"$\sigma = \dfrac{1}{\lambda}\qquad T = 1\ :\ \mathrm{pas\ d'absorption}$",
         action=lambda: regler('Pentane', 3600), cible=lambda: (ax_sp, 3600, 0.9), duree=13),
    dict(titre="2. Une liaison absorbe à son nombre d'onde",
         texte="Chaque liaison vibre à une fréquence qui lui est propre. Elle absorbe le rayonnement IR de même "
               "fréquence : la liaison C–H des alcanes absorbe entre 2800 et 3000 cm⁻¹. Le pentane ne "
               "possède que des liaisons C–H et C–C.",
         eq=r"$\mathrm{C_{tét}{-}H}\ :\ 2800 - 3000\ \mathrm{cm^{-1}}$",
         action=lambda: regler('Pentane', 2960), cible=creux, duree=13),
    dict(titre="3. La table spectroscopique",
         texte="On identifie les bandes avec la table : chaque zone colorée correspond à un type de liaison. "
               "La zone sous 1500 cm⁻¹, très chargée, est l'empreinte digitale de la molécule : on ne "
               "l'exploite pas en détail.",
         eq=r"$\mathrm{bande} \;\rightarrow\; \mathrm{table} \;\rightarrow\; \mathrm{liaison} "
            r"\;\rightarrow\; \mathrm{groupe\ caractéristique}$",
         action=lambda: regler('Pentane', 2960, zones=True), cible=lambda: (ax_tab, 0.5, 0.5, 'axes'),
         duree=12),
    dict(titre="4. La bande O–H d'un alcool",
         texte="L'éthanol liquide présente une bande forte et très large vers 3300 cm⁻¹ : c'est la liaison O–H "
               "d'un alcool, élargie par les liaisons hydrogène entre molécules (O–H lié).",
         eq=r"$\mathrm{O{-}H\ lié}\ :\ 3200 - 3400\ \mathrm{cm^{-1}},\ \mathrm{forte\ et\ large}$",
         action=lambda: regler('Éthanol (liquide)', 3330), cible=creux, duree=13),
    dict(titre="5. Liquide ou gaz : l'effet des liaisons hydrogène",
         texte="À l'état gazeux, les molécules sont éloignées : plus de liaisons hydrogène. La bande O–H devient "
               "fine et se décale vers 3650 cm⁻¹ (O–H libre).",
         eq=r"$\mathrm{O{-}H\ libre}\ :\ 3500 - 3700\ \mathrm{cm^{-1}},\ \mathrm{forte\ et\ fine}$",
         action=lambda: regler('Éthanol (gaz)', 3660), cible=creux, duree=12),
    dict(titre="6. La bande C=O",
         texte="L'éthanal et la propanone ont une liaison C=O : une bande intense et fine vers 1700–1740 cm⁻¹, "
               "facile à repérer. C'est la signature d'un aldéhyde, d'une cétone, d'un acide ou d'un ester.",
         eq=r"$\mathrm{C{=}O}\ :\ 1650 - 1740\ \mathrm{cm^{-1}},\ \mathrm{forte}$",
         action=lambda: regler('Propanone', 1715), cible=creux, duree=13),
    dict(titre="7. L'acide carboxylique",
         texte="L'acide éthanoïque cumule une bande C=O vers 1710 cm⁻¹ et une bande O–H très large qui s'étale "
               "de 2500 à 3200 cm⁻¹ et recouvre les bandes C–H.",
         eq=r"$\mathrm{C{=}O} : 1710 \quad \mathrm{O{-}H} : 2500 - 3200\ \mathrm{cm^{-1}}$",
         action=lambda: regler('Acide éthanoïque', 3000), cible=creux, duree=13),
    dict(titre="8. L'ester",
         texte="L'éthanoate d'éthyle a une bande C=O vers 1740 cm⁻¹ mais aucune bande O–H. Une bande forte "
               "vers 1240 cm⁻¹ correspond à la liaison C–O.",
         eq=r"$\mathrm{ester}\ :\ \mathrm{C{=}O}\ 1700 - 1740\ \mathrm{cm^{-1}},\ \mathrm{pas\ de\ O{-}H}$",
         action=lambda: regler("Éthanoate d'éthyle (ester)", 1742), cible=creux, duree=12),
    dict(titre="9. À vous : la molécule mystère",
         texte="Cliquez sur « Molécule mystère » : identifiez les bandes et les groupes caractéristiques avec "
               "la table, proposez une famille de molécules, puis cliquez sur « Révéler ».",
         eq=r"$\mathrm{O{-}H}\ ?\quad \mathrm{C{=}O}\ ?\quad \mathrm{N{-}H}\ ?$",
         action=lambda: regler('Éthanol (liquide)', 3330, zones=True),
         cible=lambda: (boutons['mystere'].ax, 0.5, 0.5, 'axes'), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Éthanol liquide : placez le curseur sur la large bande vers 3300 cm⁻¹.
#    Quelle liaison vibre ? Comparez avec l'éthanol gazeux (bande fine vers
#    3650 cm⁻¹ : O–H libre, sans liaisons hydrogène).
# 2. Comparez éthanal, propanone, acide éthanoïque et ester : tous ont une
#    bande C=O forte vers 1700–1750 cm⁻¹. Qu'est-ce qui les distingue ?
#    (bande O–H très large de l'acide, C–O de l'ester...)
# 3. Pentane : seulement des liaisons C–H et C–C : une seule bande forte
#    vers 2900 cm⁻¹.
# 4. « Molécule mystère » : identifiez les groupes caractéristiques avec la
#    table, puis révélez.
