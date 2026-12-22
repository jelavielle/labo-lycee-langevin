# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Structure électronique, stabilité et schémas de Lewis
# Niveau : Seconde (C6 : structure électronique et stabilité)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - Structure électronique (Z ≤ 18) : remplissage 1s, 2s, 2p, 3s, 3p
# - Électrons de valence = électrons de la dernière couche ; ils fixent la
#   colonne (famille chimique) dans le tableau périodique.
# - Les gaz nobles (couche externe pleine : duet ou octet) sont stables.
# - Les autres atomes gagnent ou perdent des électrons pour avoir la
#   structure du gaz noble le plus proche : ions monoatomiques.
# - Ou bien ils mettent des électrons en commun : liaisons covalentes.
#   Schéma de Lewis : doublets liants (traits entre atomes) et doublets
#   non liants (traits autour de l'atome) ; règles du duet et de l'octet.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

SYMB = ['H', 'He', 'Li', 'Be', 'B', 'C', 'N', 'O', 'F', 'Ne', 'Na', 'Mg', 'Al', 'Si', 'P', 'S', 'Cl', 'Ar']
SOUS = [('1s', 2), ('2s', 2), ('2p', 6), ('3s', 2), ('3p', 6)]
FAMILLES = {1: 'alcalins (sauf H)', 2: 'alcalino-terreux', 17: 'halogènes', 18: 'gaz nobles'}
SUP = str.maketrans('0123456789+-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻')
# Molécules : atomes (symbole, x, y), liaisons (i, j, ordre), doublets non liants {i: [angles]}
MOLECULES = {
    'HCl': ([('H', -1.0, 0), ('Cl', 0.8, 0)], [(0, 1, 1)], {1: [0, 90, 270]}),
    'H₂O': ([('O', 0, 0.3), ('H', -1.3, -0.7), ('H', 1.3, -0.7)], [(0, 1, 1), (0, 2, 1)], {0: [60, 120]}),
    'NH₃': ([('N', 0, 0.4), ('H', -1.4, -0.4), ('H', 1.4, -0.4), ('H', 0, -1.3)], [(0, 1, 1), (0, 2, 1), (0, 3, 1)],
            {0: [90]}),
    'CH₄': ([('C', 0, 0), ('H', -1.5, 0), ('H', 1.5, 0), ('H', 0, 1.5), ('H', 0, -1.5)],
            [(0, 1, 1), (0, 2, 1), (0, 3, 1), (0, 4, 1)], {}),
    'CO₂': ([('O', -1.7, 0), ('C', 0, 0), ('O', 1.7, 0)], [(0, 1, 2), (1, 2, 2)], {0: [135, 225], 2: [45, 315]}),
    'N₂': ([('N', -0.9, 0), ('N', 0.9, 0)], [(0, 1, 3)], {0: [180], 1: [0]}),
}

def structure(n):
    res, reste = [], n
    for nom, cap in SOUS:
        k = min(cap, reste)
        if k > 0:
            res.append((nom, k))
        reste -= k
    return res

def config_txt(n):
    return ' '.join(f"{nom}{str(k).translate(SUP)}" for nom, k in structure(n)) or '—'

def valence(Z):
    return Z if Z <= 2 else (Z - 2 if Z <= 10 else Z - 10)

def colonne(Z):
    v = valence(Z)
    if Z == 2:
        return 18
    if Z <= 2:
        return 1
    return v if v <= 2 else v + 10

def ion(Z):
    """Ion monoatomique stable (charge) : vers le gaz noble le plus proche."""
    v = valence(Z)
    if Z in (2, 10, 18):
        return 0
    if Z == 1:
        return +1
    if v <= 3:
        return +v
    if v >= 5:
        return -(8 - v)
    return None                                    # C, Si : pas d'ion courant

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
titre = fig.suptitle("Structure électronique, stabilité et schémas de Lewis", fontsize=13, fontweight='bold',
                     color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.02, 0.50, 0.36, 0.42])
ax_t = fig.add_axes([0.02, 0.22, 0.36, 0.24])
ax_l = fig.add_axes([0.40, 0.50, 0.25, 0.42])
ax_m = fig.add_axes([0.40, 0.08, 0.25, 0.38])
ax_i = fig.add_axes([0.68, 0.05, 0.31, 0.87])
for ax in (ax_s, ax_t, ax_l, ax_m, ax_i):
    ax.set_facecolor('#0d0d20'); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_s.set_xlim(0, 10); ax_s.set_ylim(0, 6)
ax_s.set_title("Remplissage des sous-couches", fontsize=10, color='white', pad=4)
ax_t.set_xlim(0.4, 8.6); ax_t.set_ylim(3.6, 0.4)
ax_t.set_title("Tableau périodique (3 premières périodes)", fontsize=9.5, color='white', pad=3)
for Z in range(1, 19):
    per = 1 if Z <= 2 else 2 if Z <= 10 else 3
    col = colonne(Z)
    cc = col if col <= 2 else col - 10
    ax_t.add_patch(mpl.patches.Rectangle((cc - 0.45, per - 0.42), 0.9, 0.84, facecolor='#1c2833', edgecolor='#566573'))
    ax_t.text(cc, per, SYMB[Z - 1], color='#ccc', fontsize=9, ha='center', va='center')
for ax, t in ((ax_l, "Schéma de Lewis de l'atome"), (ax_m, "Schéma de Lewis d'une molécule")):
    ax.set_xlim(-3, 3); ax.set_ylim(-2.5, 2.5); ax.set_aspect('equal')
    ax.set_title(t, fontsize=10, color='white', pad=4)
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
c_s, c_t, c_l, c_m, c_i = (Calque(anim, a) for a in (ax_s, ax_t, ax_l, ax_m, ax_i))

# ============================================================
# WIDGETS
# ============================================================

a1 = fig.add_axes([0.07, 0.175, 0.26, 0.025]); a1.set_facecolor('#0d0d20')
sl_Z = Slider(a1, 'Z', 1, 18, valinit=8, valstep=1, color='#f1c40f')
sl_Z.label.set_color('white'); sl_Z.valtext.set_color('white')
anim.curseur(sl_Z)
axb = fig.add_axes([0.04, 0.06, 0.13, 0.05])
btn_ion = sans_blit(Button, axb, "Former l'ion stable", color='#2c2c54', hovercolor='#2c2c54')
btn_ion.label.set_color('white'); btn_ion.label.set_fontsize(8.5)
anim.ajouter(btn_ion.label, lent=True)
ax_r = fig.add_axes([0.20, 0.01, 0.18, 0.15]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(MOLECULES), active=1, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

etat = {'n_aff': 8.0, 'ion': False, 'mol': 'H₂O'}

# ============================================================
# TRACÉS
# ============================================================

def doublets(c, x, y, v, rayon=0.55, taille=0.28, col='white', lw=2.5):
    """Lewis d'un atome : v électrons de valence répartis sur 4 côtés (célibataires puis doublets)."""
    cotes = [90, 0, 270, 180]
    n = [0] * 4
    for k in range(v):
        n[k % 4] += 1
    for a, nk in zip(cotes, n):
        d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
        q = np.array([x, y]) + rayon * d
        t = np.array([-d[1], d[0]]) * taille / 2
        if nk == 2:
            c.ligne([q[0] - t[0], q[0] + t[0]], [q[1] - t[1], q[1] + t[1]], color=col, lw=lw)
        elif nk == 1:
            c.ligne([q[0]], [q[1]], 'o', color='#f1c40f', ms=6)

def update(dt):
    Z = int(sl_Z.val)
    ch = ion(Z) if etat['ion'] else 0
    if ch is None:
        ch = 0
    n_cible = Z - ch
    etat['n_aff'] += np.clip(n_cible - etat['n_aff'], -dt * 6, dt * 6)   # les électrons arrivent un à un
    n = int(round(etat['n_aff']))

    # --- Sous-couches (cases)
    c = c_s
    c.debut()
    y0 = {'1s': 1.0, '2s': 2.3, '2p': 2.3, '3s': 3.6, '3p': 3.6}
    x0 = {'1s': 1.0, '2s': 1.0, '2p': 3.0, '3s': 1.0, '3p': 3.0}
    reste = n
    for nom, cap in SOUS:
        cases = cap // 2
        for j in range(cases):
            x, y = x0[nom] + j * 1.1, y0[nom]
            c.rectangle(x - 0.45, y - 0.4, 0.9, 0.8, facecolor='#1c2833', edgecolor='#85929e', lw=1)
        k = min(cap, max(reste, 0))
        for e in range(k):
            j = e % cases if nom.endswith('p') else 0
            haut = e < cases if nom.endswith('p') else e == 0
            x, y = x0[nom] + j * 1.1 + (-0.15 if haut else 0.15), y0[nom]
            c.fleche(x, y - 0.25 if haut else y + 0.25, x, y + 0.25 if haut else y - 0.25, color='#f1c40f', lw=2,
                     taille=10)
        c.texte(x0[nom] - 0.8, y0[nom], nom, color='#aaa', fontsize=10, ha='right', va='center')
        reste -= k
    c.texte(5.0, 5.4, config_txt(n), color='white', fontsize=15, ha='center', fontweight='bold')
    c.fin()

    # --- Tableau
    per = 1 if Z <= 2 else 2 if Z <= 10 else 3
    col = colonne(Z)
    cc = col if col <= 2 else col - 10
    c = c_t
    c.debut()
    c.rectangle(cc - 0.47, per - 0.44, 0.94, 0.88, facecolor='#f1c40f', alpha=0.45, edgecolor='#f1c40f', lw=2)
    c.fin()

    # --- Lewis de l'atome / de l'ion
    v = valence(Z)
    c = c_l
    c.debut()
    sym = SYMB[Z - 1]
    if etat['ion'] and ion(Z):
        q = ion(Z)
        txt = sym + ((str(abs(q)) if abs(q) > 1 else '') + ('+' if q > 0 else '-')).translate(SUP)
        vv = 0 if q > 0 else 8
        c.texte(0, 0, txt, color='#e67e22', fontsize=30, ha='center', va='center', fontweight='bold')
        doublets(c, 0, 0, vv if Z > 2 else 0, rayon=0.85)
        if q < 0:
            c.texte(0, -2.1, "octet complet", color='#2ecc71', fontsize=10, ha='center')
    else:
        c.texte(0, 0, sym, color='white', fontsize=30, ha='center', va='center', fontweight='bold')
        doublets(c, 0, 0, 2 if Z == 2 else v, rayon=0.7)
        c.texte(0, -2.1, f"{v} électron{'s' if v > 1 else ''} de valence", color='#aaa', fontsize=10, ha='center')
    c.fin()

    # --- Molécule
    atomes, liaisons, dnl = MOLECULES[etat['mol']]
    c = c_m
    c.debut()
    for i, j, o in liaisons:
        A, B = np.array(atomes[i][1:]), np.array(atomes[j][1:])
        d = (B - A) / np.linalg.norm(B - A)
        nrm = np.array([-d[1], d[0]])
        for k in range(o):
            dec = (k - (o - 1) / 2) * 0.16
            p, q = A + 0.35 * d + dec * nrm, B - 0.35 * d + dec * nrm
            c.ligne([p[0], q[0]], [p[1], q[1]], color='#2ecc71', lw=2.5)
    for i, angs in dnl.items():
        x, y = atomes[i][1:]
        for a in angs:
            dd = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
            p = np.array([x, y]) + 0.5 * dd
            t = np.array([-dd[1], dd[0]]) * 0.15
            c.ligne([p[0] - t[0], p[0] + t[0]], [p[1] - t[1], p[1] + t[1]], color='#e67e22', lw=2.5)
    for s, x, y in atomes:
        c.texte(x, y, s, color='white', fontsize=17, ha='center', va='center', fontweight='bold')
    c.texte(0, -2.2, "vert : doublets liants   orange : doublets non liants", color='#aaa', fontsize=8.5,
            ha='center')
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    q = ion(Z)
    fam = FAMILLES.get(col, '')
    gn = {1: 'He', 2: 'He', 3: 'Ne'}
    lignes = [
        (f"{sym} (Z = {Z}) : {config_txt(Z)}", '#f1c40f', 12, 'bold', False),
        (f"période {per} (dernière couche n = {per}), colonne {col}" + (f" : {fam}" if fam else ''), 'white', 9.5,
         'normal', False),
        (f"{v} électron{'s' if v > 1 else ''} de valence (couche externe)", 'white', 10, 'normal', False),
        ("", None, 0, '', False),
        ("Stabilité", '#f1c40f', 11, 'bold', False),
    ]
    if q == 0:
        lignes.append(("gaz noble : couche externe saturée, très stable", '#2ecc71', 10, 'bold', False))
    elif q is None:
        lignes.append(("pas d'ion courant : forme 4 liaisons covalentes", '#ccc', 10, 'normal', False))
    else:
        noble = 'He' if Z <= 4 else ('Ne' if Z <= 13 else 'Ar')
        sens = f"perd {q} électron{'s' if q > 1 else ''}" if q > 0 else f"gagne {-q} électron{'s' if q < -1 else ''}"
        txt_ion = sym + ((str(abs(q)) if abs(q) > 1 else '') + ('+' if q > 0 else '-')).translate(SUP)
        lignes += [(f"pour avoir la structure de {noble}, il {sens}", 'white', 10, 'normal', False),
                   (f"→ ion {txt_ion} : {config_txt(Z - q)}", '#e67e22', 11, 'bold', False)]
    nl = 0 if Z <= 2 else max(0, 8 - v) if v >= 4 else v
    if Z == 1:
        nl = 1
    lignes += [
        ("", None, 0, '', False),
        ("Liaisons covalentes", '#f1c40f', 11, 'bold', False),
        (("H forme 1 liaison (règle du duet)" if Z == 1 else
          "gaz noble : aucune liaison" if q == 0 else
          f"{sym} forme plutôt un ion positif (métal)" if (q is not None and q > 0) else
          f"{sym} forme {8 - v if v >= 4 else v} liaison(s) pour respecter l'octet"), 'white', 10, 'normal', False),
        ("", None, 0, '', False),
        (f"Molécule {etat['mol']}", '#2ecc71', 11, 'bold', False),
        ("Chaque atome est entouré de 4 doublets (octet),", '#ccc', 9.5, 'normal', False),
        ("sauf H entouré d'un seul doublet (duet).", '#ccc', 9.5, 'normal', False),
    ]
    y = 0.97
    for txt, col_, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.05, y, txt, transform=T, color=col_, fontsize=taille, fontweight=poids, va='top')
        y -= 0.05
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def former_ion(event=None):
    etat['ion'] = not etat['ion']
    btn_ion.label.set_text("Revenir à l'atome" if etat['ion'] else "Former l'ion stable")

def on_Z(v):
    if etat['ion']:
        former_ion()

def on_mol(label):
    etat['mol'] = label

btn_ion.on_clicked(former_ion)
sl_Z.on_changed(on_Z)
radio.on_clicked(on_mol)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(MOLECULES)

def regler(Z=8, ion_=False, mol='H₂O'):
    if sl_Z.val != Z:
        sl_Z.set_val(Z)
    if etat['ion'] != ion_:
        former_ion()
    radio.set_active(NOMS.index(mol))

def case_tab():
    Z = int(sl_Z.val)
    per = 1 if Z <= 2 else 2 if Z <= 10 else 3
    col = colonne(Z)
    return ax_t, col if col <= 2 else col - 10, per

ETAPES = [
    dict(titre="1. La structure électronique",
         texte="Les électrons se répartissent dans des sous-couches, dans l'ordre 1s, 2s, 2p, 3s, 3p. Une "
               "sous-couche s contient au plus 2 électrons, une sous-couche p au plus 6.",
         eq=r"$\mathrm{O}\ (Z = 8) : 1s^2\,2s^2\,2p^4$",
         action=lambda: regler(8), cible=lambda: (ax_s, 5.0, 5.4), duree=12),
    dict(titre="2. Les électrons de valence",
         texte="Les électrons de la dernière couche (n = 2 pour l'oxygène) sont les électrons de valence : "
               "l'oxygène en a 6.",
         eq=r"$2s^2\,2p^4 \;\Rightarrow\; 6\ \mathrm{électrons\ de\ valence}$",
         cible=lambda: (ax_s, 3.0, 2.3), duree=11),
    dict(titre="3. La place dans le tableau",
         texte="La période correspond à la dernière couche occupée, la colonne au nombre d'électrons de valence. "
               "Les éléments d'une même colonne forment une famille chimique.",
         eq=r"$\mathrm{période\ 2,\ colonne\ 16}$",
         cible=case_tab, duree=11),
    dict(titre="4. Les gaz nobles, très stables",
         texte="Les gaz nobles (colonne 18) ont leur couche externe saturée : 2 électrons (duet) pour l'hélium, 8 "
               "(octet) pour les autres. Ils ne réagissent presque pas.",
         eq=r"$\mathrm{Ne} : 1s^2\,2s^2\,2p^6$",
         action=lambda: regler(10), cible=case_tab, duree=11),
    dict(titre="5. Former un ion",
         texte="Le sodium a 1 électron de valence. En le perdant, il acquiert la structure du néon : il devient "
               "l'ion Na⁺, stable.",
         eq=r"$\mathrm{Na} \rightarrow \mathrm{Na^+} + e^- \qquad 1s^2\,2s^2\,2p^6$",
         action=lambda: regler(11, ion_=True), cible=lambda: (ax_l, 0, 0), duree=12),
    dict(titre="6. Un ion négatif",
         texte="Le chlore a 7 électrons de valence. Il en gagne 1 pour avoir la structure de l'argon : ion Cl⁻.",
         eq=r"$\mathrm{Cl} + e^- \rightarrow \mathrm{Cl^-}$",
         action=lambda: regler(17, ion_=True), cible=lambda: (ax_l, 0, 0), duree=11),
    dict(titre="7. Le schéma de Lewis d'un atome",
         texte="On représente les électrons de valence autour du symbole : les doublets par des traits, les "
               "électrons célibataires par des points. L'azote a 3 électrons célibataires : il formera 3 liaisons.",
         eq=r"$\mathrm{N} : 1\ \mathrm{doublet} + 3\ \mathrm{célibataires}$",
         action=lambda: regler(7), cible=lambda: (ax_l, 0, 0), duree=12),
    dict(titre="8. La liaison covalente",
         texte="Deux atomes peuvent mettre en commun deux électrons : c'est une liaison covalente, ou doublet "
               "liant. Dans H₂O, l'oxygène forme 2 liaisons et garde 2 doublets non liants.",
         eq=r"$\mathrm{O} : 2\ \mathrm{liants} + 2\ \mathrm{non\ liants} = 4\ \mathrm{doublets\ (octet)}$",
         action=lambda: regler(8, mol='H₂O'), cible=lambda: (ax_m, 0, 0.3), duree=13),
    dict(titre="9. Liaisons multiples",
         texte="Dans CO₂, le carbone forme deux doubles liaisons. Chaque atome est entouré de 4 doublets : la règle "
               "de l'octet est respectée.",
         eq=r"$\mathrm{O=C=O}$",
         action=lambda: regler(6, mol='CO₂'), cible=lambda: (ax_m, 0, 0), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Écrivez la structure électronique du soufre (Z = 16). Combien
#    d'électrons de valence ? Dans quelle colonne est-il ?
# 2. Quel ion forme le magnésium ? le fluor ? Justifiez.
# 3. Pourquoi les gaz nobles ne forment-ils ni ions ni molécules ?
# 4. Combien de liaisons forme l'azote ? Vérifiez sur NH₃.
# 5. Vérifiez la règle de l'octet pour chaque atome de CO₂.
