# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Géométrie et polarité des molécules
# Niveau : Première spécialité (Chap. 7 : structure et polarité)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - Théorie VSEPR : les doublets (liants et non liants) autour de l'atome
#   central se repoussent et s'écartent au maximum : géométrie linéaire,
#   plane trigonale, tétraédrique, pyramidale, coudée.
# - Électronégativité χ : aptitude d'un atome à attirer les électrons
#   d'une liaison. Liaison polarisée si Δχ ≥ 0,4 : charges partielles
#   δ− sur l'atome le plus électronégatif, δ+ sur l'autre.
# - Molécule polaire si le barycentre des charges partielles positives
#   (G+) ne coïncide pas avec celui des charges négatives (G−).
# La molécule tourne pour montrer sa géométrie dans l'espace.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, RadioButtons
from matplotlib.transforms import Bbox

CHI = {'H': 2.20, 'B': 2.04, 'C': 2.55, 'N': 3.04, 'O': 3.44, 'F': 3.98, 'Cl': 3.16}
COUL = {'H': '#ecf0f1', 'B': '#f5b041', 'C': '#566573', 'N': '#3498db', 'O': '#e74c3c', 'F': '#2ecc71',
        'Cl': '#27ae60'}
T_ = 109.47
def tetra():
    return np.array([[0, 0, 1], [0.943, 0, -0.333], [-0.471, 0.816, -0.333], [-0.471, -0.816, -0.333]])
TE = tetra()
MOLECULES = {   # atomes (symbole, position) ; liaisons ; doublets non liants (directions) ; géométrie
    'H₂O': ([('O', (0, 0, 0)), ('H', TE[1] * 1.0), ('H', TE[2] * 1.0)], [(0, 1), (0, 2)], [TE[0], TE[3]], 'coudée'),
    'NH₃': ([('N', (0, 0, 0)), ('H', TE[1]), ('H', TE[2]), ('H', TE[3])], [(0, 1), (0, 2), (0, 3)], [TE[0]],
            'pyramidale'),
    'CH₄': ([('C', (0, 0, 0)), ('H', TE[0]), ('H', TE[1]), ('H', TE[2]), ('H', TE[3])], [(0, k) for k in range(1, 5)],
            [], 'tétraédrique'),
    'CO₂': ([('C', (0, 0, 0)), ('O', (1.2, 0, 0)), ('O', (-1.2, 0, 0))], [(0, 1), (0, 2)], [], 'linéaire'),
    'BF₃': ([('B', (0, 0, 0)), ('F', (1.2, 0, 0)), ('F', (-0.6, 1.04, 0)), ('F', (-0.6, -1.04, 0))],
            [(0, 1), (0, 2), (0, 3)], [], 'plane trigonale'),
    'HCl': ([('H', (-0.65, 0, 0)), ('Cl', (0.65, 0, 0))], [(0, 1)], [], 'linéaire'),
    'CHCl₃': ([('C', (0, 0, 0)), ('H', TE[0]), ('Cl', TE[1] * 1.3), ('Cl', TE[2] * 1.3), ('Cl', TE[3] * 1.3)],
              [(0, k) for k in range(1, 5)], [], 'tétraédrique'),
}

def fmt(v, n=2):
    return f"{v:.{n}f}".replace('.', ',')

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
titre = fig.suptitle("Géométrie et polarité des molécules", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax = fig.add_axes([0.02, 0.08, 0.55, 0.84])
ax_i = fig.add_axes([0.60, 0.30, 0.39, 0.62])
ax_x = fig.add_axes([0.60, 0.05, 0.39, 0.20])
ax.set_facecolor('#05050f'); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax.set_xlim(-1.7, 1.7); ax.set_ylim(-1.7, 1.7); ax.set_aspect('equal')
for a in (ax_i, ax_x):
    a.set_facecolor('#0d0d20'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_xlim(0, 1); a.set_ylim(0, 1)
ax_x.set_title("Électronégativité de Pauling", fontsize=9.5, color='white', pad=3)
for k, (s, v) in enumerate(CHI.items()):
    x = 0.07 + k * 0.135
    ax_x.add_patch(mpl.patches.Rectangle((x - 0.04, 0.2), 0.08, 0.6 * (v - 1.8) / 2.3, facecolor=COUL[s], alpha=0.8))
    ax_x.text(x, 0.08, s, color='white', fontsize=10, ha='center')
    ax_x.text(x, 0.25 + 0.6 * (v - 1.8) / 2.3, fmt(v), color='#ccc', fontsize=8, ha='center')
c, c_i = Calque(anim, ax), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.03, 0.10, 0.09, 0.22]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(MOLECULES), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(10)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
boutons = {}
for k, (cle, txt) in enumerate([('tourner', 'Rotation : oui'), ('charges', 'Charges δ : oui'),
                                ('doublets', 'Doublets non liants : oui')]):
    axb = fig.add_axes([0.42, 0.20 - 0.05 * k, 0.14, 0.04])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8.5)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'mol': 'H₂O', 'angle': 0.4, 'tourner': True, 'charges': True, 'doublets': True}

def charges_partielles(mol):
    atomes, liaisons, _, _ = MOLECULES[mol]
    q = np.zeros(len(atomes))
    for i, j in liaisons:
        d = CHI[atomes[j][0]] - CHI[atomes[i][0]]
        if abs(d) >= 0.4:
            q[i] += d                       # j plus électronégatif : i porte δ+
            q[j] -= d
    return q

# ============================================================
# TRACÉS
# ============================================================

def projeter(P, a):
    ca, sa = np.cos(a), np.sin(a)
    R = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
    Q = P @ R.T
    incl = np.radians(15)
    R2 = np.array([[1, 0, 0], [0, np.cos(incl), -np.sin(incl)], [0, np.sin(incl), np.cos(incl)]])
    return Q @ R2.T

def update(dt):
    if etat['tourner']:
        etat['angle'] += dt * 0.6
    mol = etat['mol']
    atomes, liaisons, dnl, geo = MOLECULES[mol]
    P = np.array([p for _, p in atomes], float)
    Q = projeter(P, etat['angle'])
    q = charges_partielles(mol)
    c.debut()
    # doublets non liants (lobes) derrière
    if etat['doublets']:
        D = projeter(np.array(dnl, float).reshape(-1, 3) * 0.8, etat['angle']) if dnl else []
        for d in D:
            u = d[:2] / (np.linalg.norm(d[:2]) + 1e-9)
            n_ = np.array([-u[1], u[0]])
            pts = [Q[0, :2] + 0.15 * n_ * np.sin(t) + d[:2] * (0.3 + 0.7 * (1 - np.cos(t)) / 2) for t in
                   np.linspace(0, np.pi, 20)] + [Q[0, :2] - 0.15 * n_ * np.sin(t) + d[:2] * (0.3 + 0.7 * (1 - np.cos(t))
                                                                                             / 2) for t in
                                                 np.linspace(np.pi, 0, 20)]
            c.polygone(np.array(pts), facecolor='#f39c12', alpha=0.35, zorder=1)
    ordre = np.argsort(Q[:, 2])
    # nombre FIXE d'artistes (4 liaisons, 5 atomes) : le moteur les dessine dans l'ordre de création,
    # les étiquettes (créées ensuite) restent donc toujours au-dessus
    for m in range(4):
        if m < len(liaisons):
            i, j = liaisons[m]
            c.ligne([Q[i, 0], Q[j, 0]], [Q[i, 1], Q[j, 1]], color='#aab7b8', lw=8, alpha=0.9, zorder=2)
        else:
            c.ligne([np.nan], [np.nan], color='#aab7b8', lw=8)
    for m in range(5):
        if m < len(ordre):
            k = ordre[m]
            s = atomes[k][0]
            r = {'H': 30, 'Cl': 50}.get(s, 42) * (1 + 0.15 * Q[k, 2])
            c.ligne([Q[k, 0]], [Q[k, 1]], 'o', color=COUL[s], ms=r, mec='white', mew=1, zorder=3 + k)
        else:
            c.ligne([np.nan], [np.nan], 'o', color='white', ms=10)
    for k in range(len(atomes)):
        c.texte(Q[k, 0], Q[k, 1], atomes[k][0], color='#111' if atomes[k][0] in ('H', 'B') else 'white',
                fontsize=11, ha='center', va='center', fontweight='bold', zorder=20)
    if etat['charges']:
        for k in range(len(atomes)):
            if abs(q[k]) > 0.01:
                c.texte(Q[k, 0] + 0.17, Q[k, 1] + 0.17, 'δ+' if q[k] > 0 else 'δ−',
                        color='#ff7675' if q[k] > 0 else '#74b9ff', fontsize=12, fontweight='bold', zorder=21)
        qp, qm = np.clip(q, 0, None), np.clip(-q, 0, None)
        if qp.sum() > 0:
            Gp = (Q[:, :2] * qp[:, None]).sum(0) / qp.sum()
            Gm = (Q[:, :2] * qm[:, None]).sum(0) / qm.sum()
            c.ligne([Gp[0]], [Gp[1]], 'P', color='#ff7675', ms=13, zorder=22)
            c.ligne([Gm[0]], [Gm[1]], 'X', color='#74b9ff', ms=11, zorder=22)
            c.texte(Gp[0], Gp[1] - 0.25, 'G+', color='#ff7675', fontsize=9, ha='center', va='top', zorder=22)
            c.texte(Gm[0], Gm[1] + 0.25, 'G−', color='#74b9ff', fontsize=9, ha='center', zorder=22)
    c.fin()

    # --- Panneau
    qp, qm = np.clip(q, 0, None), np.clip(-q, 0, None)
    if qp.sum() > 0:
        Gp = (P * qp[:, None]).sum(0) / qp.sum()
        Gm = (P * qm[:, None]).sum(0) / qm.sum()
        polaire = np.linalg.norm(Gp - Gm) > 0.05
    else:
        polaire = False
    c_i.debut()
    T = ax_i.transAxes
    centre = atomes[0][0]
    nl = len(dnl)
    nlia = len([l for l in liaisons if l[0] == 0])
    lignes = [
        (f"Molécule {mol}", '#f1c40f', 13, 'bold'),
        (f"Atome central {centre} : {nlia} groupe(s) liant(s) + {nl} doublet(s) non liant(s)" if len(atomes) > 2 else
         "Molécule diatomique", 'white', 10.5, 'normal'),
        (f"Géométrie : {geo.upper()}", '#2ecc71', 12, 'bold'),
        ("(les doublets se repoussent et s'écartent au maximum)", '#aaa', 9.5, 'normal'),
        ("", None, 0, ''),
        ("Liaisons", '#f1c40f', 11, 'bold'),
    ]
    vus = set()
    for i, j in liaisons:
        a, b = atomes[i][0], atomes[j][0]
        if (a, b) in vus:
            continue
        vus.add((a, b))
        d = abs(CHI[a] - CHI[b])
        lignes.append((f"{a}–{b} : Δχ = |{fmt(CHI[a])} − {fmt(CHI[b])}| = {fmt(d)}  →  " +
                       ("polarisée" if d >= 0.4 else "non polarisée"), '#ccc', 10, 'normal'))
    lignes += [
        ("", None, 0, ''),
        ("Molécule POLAIRE : G+ et G− ne coïncident pas" if polaire else
         ("Molécule APOLAIRE : G+ et G− sont confondus (symétrie)" if qp.sum() > 0 else
          "Molécule APOLAIRE : aucune liaison polarisée"), '#e67e22' if polaire else '#3498db', 11.5, 'bold'),
        ("Une molécule polaire se dissout bien dans un solvant polaire (eau).", '#aaa', 9.5, 'normal'),
    ]
    y = 0.95
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.03
            continue
        c_i.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.075
    c_i.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_mol(label):
    etat['mol'] = label

def basculer(cle):
    etat[cle] = not etat[cle]
    nom = {'tourner': 'Rotation', 'charges': 'Charges δ', 'doublets': 'Doublets non liants'}[cle]
    boutons[cle].label.set_text(nom + ' : ' + ('oui' if etat[cle] else 'non'))

radio.on_clicked(on_mol)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(MOLECULES)

def regler(mol='H₂O', charges=True, doublets=True):
    radio.set_active(NOMS.index(mol))
    for cle, v in (('charges', charges), ('doublets', doublets)):
        if etat[cle] != v:
            basculer(cle)

ETAPES = [
    dict(titre="1. La géométrie d'une molécule",
         texte="Autour de l'atome central, les doublets liants et non liants se repoussent : ils s'écartent le plus "
               "possible les uns des autres (théorie VSEPR). Le méthane est tétraédrique (angles de 109,5°).",
         eq=r"$\mathrm{CH_4} : 4\ \mathrm{doublets\ liants} \;\rightarrow\; \mathrm{tétraèdre}$",
         action=lambda: regler('CH₄', charges=False), cible=lambda: (ax, 0, 0), duree=13),
    dict(titre="2. Le rôle des doublets non liants",
         texte="Dans l'ammoniac, l'azote a 3 doublets liants et 1 doublet non liant (en orange) : la molécule est "
               "pyramidale. Dans l'eau, 2 doublets non liants : la molécule est coudée.",
         eq=r"$\mathrm{NH_3} : \mathrm{pyramidale} \qquad \mathrm{H_2O} : \mathrm{coudée}$",
         action=lambda: regler('NH₃', charges=False), cible=lambda: (ax, 0, 0.6), duree=13),
    dict(titre="3. L'électronégativité",
         texte="L'électronégativité χ mesure l'aptitude d'un atome à attirer vers lui les électrons d'une liaison. "
               "Elle augmente de gauche à droite dans une période du tableau.",
         eq=r"$\chi(\mathrm{O}) = 3{,}44 > \chi(\mathrm{H}) = 2{,}20$",
         action=lambda: regler('H₂O', charges=False), cible=lambda: (ax_x, 0.5, 0.5, 'axes'), duree=12),
    dict(titre="4. Une liaison polarisée",
         texte="Si Δχ ≥ 0,4, la liaison est polarisée : l'atome le plus électronégatif porte une charge partielle "
               "δ−, l'autre une charge partielle δ+. Les liaisons O–H de l'eau sont polarisées.",
         eq=r"$\Delta\chi = 3{,}44 - 2{,}20 = 1{,}24 \geq 0{,}4$",
         action=lambda: regler('H₂O'), cible=lambda: (ax_i, 0.4, 0.62, 'axes'), duree=13),
    dict(titre="5. Une molécule polaire",
         texte="Dans l'eau, le barycentre des charges positives G+ (entre les H) et celui des charges négatives G− "
               "(sur O) ne coïncident pas : la molécule est polaire.",
         eq=r"$G^+ \neq G^- \;\Rightarrow\; \mathrm{molécule\ polaire}$",
         cible=lambda: (ax, 0, 0), duree=12),
    dict(titre="6. Polarisée mais apolaire",
         texte="CO₂ possède deux liaisons C=O polarisées, mais la molécule est linéaire et symétrique : G+ et G− sont "
               "confondus sur le carbone. La molécule est apolaire.",
         eq=r"$G^+ = G^- \;\Rightarrow\; \mathrm{molécule\ apolaire}$",
         action=lambda: regler('CO₂'), cible=lambda: (ax, 0, 0), duree=13),
    dict(titre="7. Le rôle de la géométrie",
         texte="BF₃ (plane trigonale) est apolaire par symétrie. Dans CHCl₃, la symétrie est rompue par l'atome H : "
               "la molécule est polaire.",
         eq=r"$\mathrm{géométrie} + \mathrm{polarité\ des\ liaisons} \;\rightarrow\; \mathrm{polarité\ de\ la\ molécule}$",
         action=lambda: regler('CHCl₃'), cible=lambda: (ax_i, 0.4, 0.3, 'axes'), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Pourquoi la molécule d'eau est-elle coudée et non linéaire ?
# 2. CO₂ : ses liaisons sont polarisées, pourtant la molécule est apolaire.
#    Expliquez.
# 3. Comparez CH₄ et CHCl₃ : laquelle est polaire ?
# 4. Classez les liaisons C–H, O–H et C–Cl par polarité croissante.
