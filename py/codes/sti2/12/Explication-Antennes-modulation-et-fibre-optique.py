# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Ondes électromagnétiques — antennes, modulation, fibre optique
# Niveau : Terminale STI2D (Chap. 12 : ondes électromagnétiques)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Trois pages :
# 1. Spectre et antennes : λ = c / f ; antenne demi-onde L = λ / 2
# 2. Modulation d'amplitude : s(t) = x_m(t) × x_p(t) ; le spectre contient
#    f_p et les deux fréquences latérales f_p − f_m et f_p + f_m
# 3. Fibre optique : la lumière est guidée par réflexion totale à la
#    frontière cœur / gaine (n_cœur > n_gaine) ; vitesse v = c / n
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

C = 3.0e8
N1, N2 = 1.48, 1.46            # indices du cœur et de la gaine
DOMAINES = [(-14, -11, 'γ', '#8e44ad'), (-11, -8, 'X', '#6c3483'), (-8, np.log10(4e-7), 'UV', '#5b2c6f'),
            (np.log10(4e-7), np.log10(8e-7), '', None), (np.log10(8e-7), -3, 'IR', '#922b21'),
            (-3, -1, 'micro-ondes', '#a04000'), (-1, 5, 'ondes radio', '#1f618d')]
OBJETS = [(0.15, 'smartphone'), (1.8, 'humain'), (12, 'bus'), (100, 'terrain de foot'), (330, 'tour Eiffel')]
EXEMPLES = [(864e3, 'radio AM'), (100e6, 'radio FM'), (470e6, 'TNT'), (700e6, '4G'), (2.4e9, 'WiFi'),
            (3.5e9, '5G')]

def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(',', ' ').replace('.', ',')

def unite(v, u):
    for k, p in ((1e9, 'G'), (1e6, 'M'), (1e3, 'k'), (1, ''), (1e-2, 'c'), (1e-3, 'm'), (1e-6, 'µ'), (1e-9, 'n')):
        if v >= k:
            return f"{fmt(v / k, 2 if v / k < 10 else 1 if v / k < 100 else 0)} {p}{u}"
    return f"{v:.1e} {u}"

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
titre = fig.suptitle("Ondes électromagnétiques : antennes, modulation et fibre optique", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

def axe(rect, xl=None, yl=None, nu=False):
    a = fig.add_axes(rect)
    a.set_facecolor('#0d0d20' if nu else '#080818')
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.tick_params(colors='#aaa', labelsize=8)
    if nu:
        a.set_xticks([]); a.set_yticks([])
    if xl:
        a.set_xlabel(xl, fontsize=9, color='#aaa', labelpad=1)
    if yl:
        a.set_ylabel(yl, fontsize=9, color='#aaa')
    return a

# --- Page 1 : spectre et antennes
ax_sp = axe([0.04, 0.72, 0.63, 0.15], "longueur d'onde λ (m)")
ax_sp.set_xlim(-14, 5); ax_sp.set_ylim(0, 1); ax_sp.set_yticks([])
ax_sp.set_xticks(range(-14, 6, 2)); ax_sp.set_xticklabels([f"10$^{{{k}}}$" for k in range(-14, 6, 2)])
for x0, x1, nom, col in DOMAINES:
    if col is None:
        for k in range(30):
            l = 400e-9 + k * (400e-9 / 30)
            ax_sp.axvspan(np.log10(l), np.log10(l + 400e-9 / 30), color=mpl.colormaps['nipy_spectral'](0.1 + 0.75 * k / 30))
    else:
        ax_sp.axvspan(x0, x1, color=col, alpha=0.7)
        ax_sp.text((x0 + x1) / 2, 0.5, nom, color='white', fontsize=9, ha='center', va='center')
ax_sp.set_title("spectre électromagnétique", fontsize=10, color='white', pad=4)
ax_w = axe([0.04, 0.38, 0.63, 0.26], nu=True)
ax_w.set_xlim(-0.6, 2.2); ax_w.set_ylim(-1.4, 1.4)
ax_w.set_title("onde reçue par une antenne demi-onde (la longueur d'onde sert d'unité)", fontsize=10, color='white',
               pad=4)
ax_an = axe([0.04, 0.17, 0.63, 0.13], "longueur (m)")
ax_an.set_xscale('log'); ax_an.set_xlim(0.01, 1000); ax_an.set_ylim(0, 1); ax_an.set_yticks([])
for L_, nom in OBJETS:
    ax_an.plot([L_, L_], [0, 0.35], color='#aab7b8', lw=1)
    ax_an.text(L_, 0.4, nom, color='#aab7b8', fontsize=8.5, ha='center', rotation=0)
ax_an.set_title("taille de l'antenne comparée à des objets connus", fontsize=10, color='white', pad=4)
P1 = [ax_sp, ax_w, ax_an]

# --- Page 2 : modulation d'amplitude
ax_t = axe([0.04, 0.50, 0.63, 0.40], "t (µs)")
ax_t.set_ylim(-7.5, 4.0); ax_t.set_yticks([])
ax_t.set_title("signal modulant, porteuse et signal modulé", fontsize=10, color='white', pad=4)
ax_fq = axe([0.04, 0.17, 0.63, 0.24], "fréquence (kHz)", "amplitude")
ax_fq.set_ylim(0, 1.3)
ax_fq.set_title("spectre du signal modulé", fontsize=10, color='white', pad=4)
P2 = [ax_t, ax_fq]

# --- Page 3 : fibre optique
ax_fb = axe([0.04, 0.38, 0.63, 0.50], nu=True)
ax_fb.set_xlim(-2.5, 12); ax_fb.set_ylim(-1.3, 1.3)
ax_fb.set_title("propagation dans une fibre optique (échelle verticale dilatée)", fontsize=10, color='white', pad=4)
ax_fb.add_patch(mpl.patches.Rectangle((0, -0.8), 12, 1.6, color='#5d6d7e', alpha=0.45))
ax_fb.add_patch(mpl.patches.Rectangle((0, -0.5), 12, 1.0, color='#aed6f1', alpha=0.35))
ax_fb.text(11.8, 0.62, f"gaine n₂ = {fmt(N2, 2)}", color='#d5dbdb', fontsize=9, ha='right')
ax_fb.text(11.8, 0.05, f"cœur n₁ = {fmt(N1, 2)}", color='#d6eaf8', fontsize=9, ha='right')
ax_fb.text(-2.4, 1.2, "air", color='#aaa', fontsize=9, va='top')
ax_lg = axe([0.04, 0.17, 0.63, 0.13], "distance parcourue (km)")
ax_lg.set_ylim(0, 1); ax_lg.set_yticks([])
ax_lg.set_title("un signal lumineux dans un câble sous-marin", fontsize=10, color='white', pad=4)
P3 = [ax_fb, ax_lg]

ax_i = axe([0.71, 0.05, 0.28, 0.72], nu=True)
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)

onde, = ax_w.plot([], [], color='#f1c40f', lw=2.5)
x_m, = ax_t.plot([], [], color='#2ecc71', lw=1.8)
x_p, = ax_t.plot([], [], color='#3498db', lw=0.8)
s_m, = ax_t.plot([], [], color='#e74c3c', lw=0.8)
env, = ax_t.plot([], [], color='#f1c40f', lw=1.2, ls='--')
anim.ajouter(onde, x_m, x_p, s_m, env)
c_sp, c_w, c_an = Calque(anim, ax_sp), Calque(anim, ax_w), Calque(anim, ax_an)
c_t, c_fq, c_fb, c_lg = Calque(anim, ax_t), Calque(anim, ax_fq), Calque(anim, ax_fb), Calque(anim, ax_lg)
c_i = Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.71, 0.80, 0.28, 0.11]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
PAGES = ['Spectre et antennes', "Modulation d'amplitude", 'Fibre optique']
radio = sans_blit(RadioButtons, ax_r, PAGES, active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(10)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

def curseur(rect, nom, a, b, v0, pas, col):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)
    return s

sl_f = curseur([0.20, 0.05, 0.40, 0.025], 'log₁₀ f (f en Hz)', 5, 15, 8, 0.01, '#f1c40f')
sl_fp = curseur([0.12, 0.07, 0.18, 0.022], 'porteuse f_p (kHz)', 100, 1000, 900, 10, '#3498db')
sl_fm = curseur([0.12, 0.03, 0.18, 0.022], 'modulant f_m (kHz)', 5, 20, 15, 1, '#2ecc71')
sl_m = curseur([0.45, 0.05, 0.18, 0.022], 'amplitude du modulant', 0.1, 1.0, 0.5, 0.05, '#2ecc71')
sl_th = curseur([0.12, 0.05, 0.18, 0.022], "angle d'entrée θ (°)", 0, 30, 10, 0.5, '#e67e22')
sl_L = curseur([0.45, 0.05, 0.18, 0.022], 'longueur du câble (km)', 100, 10000, 6600, 100, '#aed6f1')
W1, W2, W3 = [sl_f], [sl_fp, sl_fm, sl_m], [sl_th, sl_L]

etat = {'page': 0, 't': 0.0, 'ph': 0.0, 'sl': 0.0}

def montrer(w, vis):
    """Affiche ou cache un curseur et tous ses éléments graphiques."""
    for a in [w.ax, *w.ax.get_children(), w.label, w.valtext]:
        if not hasattr(a, '_vis0'):
            a._vis0 = a.get_visible()
        a.set_visible(vis and a._vis0)

def afficher(label=None):
    p = PAGES.index(radio.value_selected)
    etat['page'] = p
    for k, (axes, ws) in enumerate(((P1, W1), (P2, W2), (P3, W3))):
        for a in axes:
            a.set_visible(k == p)
        for w in ws:
            montrer(w, k == p)
    recadrer()

def recadrer(v=None):
    fm = sl_fm.val
    ax_t.set_xlim(0, 1000 / fm)
    ax_fq.set_xlim(sl_fp.val - 3 * 20, sl_fp.val + 3 * 20)
    ax_lg.set_xlim(0, sl_L.val)
    anim.tout_redessiner()

radio.on_clicked(afficher)
for s in (sl_fp, sl_fm, sl_L):
    s.on_changed(recadrer)

def trajet(theta):
    """Rayon dans la fibre : liste de points, et indication de fuite."""
    th = np.radians(theta)
    thr = np.arcsin(np.sin(th) / N1)
    i = np.pi / 2 - thr
    guide = N1 * np.sin(i) > N2
    pts = [(-2.5, -2.5 * np.tan(th)), (0.0, 0.0)]
    if thr < 1e-6:
        pts.append((12.0, 0.0))
        return np.array(pts), True, np.degrees(thr), np.degrees(i)
    x, y, s = 0.0, 0.0, 1
    while x < 12:
        dx = (0.5 - s * y) / np.tan(thr)
        if x + dx > 12:
            pts.append((12.0, y + s * (12 - x) * np.tan(thr)))
            break
        x, y = x + dx, 0.5 * s
        pts.append((x, y))
        if not guide:
            r = np.arcsin(min(1.0, N1 * np.sin(i) / N2))
            pts.append((x + 0.3 / np.tan(np.pi / 2 - r), y + s * 0.3))
            pts.append((x + 1.3 / np.tan(np.pi / 2 - r), y + s * 1.3))
            break
        s = -s
    return np.array(pts), guide, np.degrees(thr), np.degrees(i)

# ============================================================
# TRACÉS
# ============================================================

def lignes_panneau(lignes):
    c_i.debut()
    T = ax_i.transAxes
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.1 if maths else 0.055
    c_i.fin()

def page1(dt):
    f = 10 ** sl_f.val
    lam = C / f
    L = lam / 2
    etat['ph'] = (etat['ph'] + dt * 0.5) % 1
    xx = np.linspace(-0.6, 2.2, 300)
    onde.set_data(xx, np.sin(2 * np.pi * (xx - etat['ph'])))
    c_sp.debut()
    c_sp.ligne([np.log10(lam)], [0.92], marker='v', color='white', ms=14, mec='black', ls='none')
    c_sp.fin()
    c_w.debut()
    c_w.rectangle(-0.25, -0.06, 0.5, 0.12, facecolor='#bdc3c7', edgecolor='white', lw=1)
    c_w.fleche(-0.25, -0.35, 0.25, -0.35, style='<->', color='#2ecc71', lw=1.5, taille=10)
    c_w.texte(0, -0.55, "L = λ/2", color='#2ecc71', fontsize=10, ha='center', va='top', fontweight='bold')
    c_w.fleche(0.25, 1.2, 1.25, 1.2, style='<->', color='#f1c40f', lw=1.5, taille=10)
    c_w.texte(0.75, 1.25, f"λ = {unite(lam, 'm')}", color='#f1c40f', fontsize=10, ha='center', va='bottom',
              fontweight='bold')
    c_w.fin()
    c_an.debut()
    if 0.01 <= L <= 1000:
        c_an.fleche(0.0105, 0.75, L, 0.75, color='#2ecc71', lw=3, taille=12)
        c_an.texte(L * 1.15, 0.75, f"antenne : {unite(L, 'm')}", color='#2ecc71', fontsize=10, va='center',
                   fontweight='bold')
    else:
        c_an.texte(0.012, 0.75, "antenne hors échelle" if L > 1000 else "antenne microscopique : on capte la "
                   "lumière avec d'autres récepteurs", color='#e67e22', fontsize=9.5, va='center')
    c_an.fin()
    dom = next(nom for x0, x1, nom, col in DOMAINES if x0 <= np.log10(lam) < x1) or 'visible'
    lignes = [
        ("Fréquence et longueur d'onde", '#f1c40f', 11, 'bold', False),
        (r"$\lambda = \dfrac{c}{f} \qquad c = 3{,}0 \times 10^8\ \mathrm{m/s}$", 'white', 13, 'normal', True),
        (f"f = {unite(f, 'Hz')} → λ = {unite(lam, 'm')}", '#f1c40f', 10.5, 'bold', False),
        (f"domaine : {dom}", '#ccc', 10, 'normal', False),
        ("", None, 0, '', False),
        ("Antenne demi-onde", '#f1c40f', 11, 'bold', False),
        (r"$L = \dfrac{\lambda}{2}$  (quart d'onde : $L = \lambda / 4$)", 'white', 13, 'normal', True),
        (f"L = {unite(L, 'm')}", '#2ecc71', 10.5, 'bold', False),
        ("", None, 0, '', False),
        ("Quelques exemples :", '#ccc', 9.5, 'bold', False),
    ]
    for fe, nom in EXEMPLES:
        lignes.append((f"{nom} {unite(fe, 'Hz')} : λ = {unite(C / fe, 'm')}, L = {unite(C / fe / 2, 'm')}", '#ccc',
                       9.5, 'normal', False))
    lignes.append(("Plus f est grande, plus l'antenne est petite.", '#2ecc71', 9.5, 'normal', False))
    lignes_panneau(lignes)

def page2(dt):
    fp, fm, a = sl_fp.val, sl_fm.val, sl_m.val
    Tm = 1000 / fm                      # µs (f_m en kHz)
    t = np.linspace(0, Tm, 4000)
    etat['t'] = (etat['t'] + dt * 0.15) % 1
    ph = 2 * np.pi * (t / Tm + etat['t'])
    xm = 1 + a * np.cos(ph)
    xp = np.cos(2 * np.pi * fp * t / 1000)
    x_m.set_data(t, xm + 1.5)
    x_p.set_data(t, 0.6 * xp - 0.9)
    s_m.set_data(t, xm * xp - 4.8)
    env.set_data(np.r_[t, np.nan, t], np.r_[xm - 4.8, np.nan, -xm - 4.8])
    c_t.debut()
    c_t.texte(Tm * 0.005, 3.8, "x_m(t) : signal modulant + composante continue", color='#2ecc71', fontsize=9, va='top')
    c_t.texte(Tm * 0.005, -0.1, "x_p(t) : porteuse", color='#3498db', fontsize=9, va='top')
    c_t.texte(Tm * 0.005, -2.4, "s(t) = x_m(t) × x_p(t) : signal modulé (enveloppe en pointillés)", color='#e74c3c',
              fontsize=9, va='top')
    c_t.fin()
    c_fq.debut()
    for fr, am, col in ((fp - fm, a / 2, '#e67e22'), (fp, 1.0, '#3498db'), (fp + fm, a / 2, '#e67e22')):
        c_fq.rectangle(fr - 1.2, 0, 2.4, am, facecolor=col)
        c_fq.texte(fr, am + 0.05, f"{fmt(fr, 0)} kHz", color=col, fontsize=9, ha='center')
    c_fq.fleche(fp - fm, 1.18, fp + fm, 1.18, style='<->', color='#2ecc71', lw=1.5, taille=10)
    c_fq.texte(fp, 1.22, f"bande occupée : 2 f_m = {fmt(2 * fm, 0)} kHz", color='#2ecc71', fontsize=9, ha='center')
    c_fq.fin()
    lignes = [
        ("Pourquoi moduler ?", '#f1c40f', 11, 'bold', False),
        ("Un son (≈ 15 kHz) a une longueur d'onde de 20 km :", '#ccc', 9.5, 'normal', False),
        ("antenne immense, et toutes les stations mélangées.", '#ccc', 9.5, 'normal', False),
        ("On le confie à une porteuse de haute fréquence.", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Modulation d'amplitude", '#f1c40f', 11, 'bold', False),
        (r"$s(t) = x_m(t) \times x_p(t)$", 'white', 14, 'normal', True),
        ("L'amplitude de la porteuse suit le signal modulant.", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Spectre du signal modulé", '#f1c40f', 11, 'bold', False),
        (r"$f_p - f_m \qquad f_p \qquad f_p + f_m$", 'white', 13, 'normal', True),
        (f"{fmt(fp - fm, 0)} kHz ; {fmt(fp, 0)} kHz ; {fmt(fp + fm, 0)} kHz", '#e67e22', 10, 'bold', False),
        ("Le récepteur filtre la bande [f_p − f_m ; f_p + f_m]", '#ccc', 9.5, 'normal', False),
        ("pour ne garder que la station choisie.", '#ccc', 9.5, 'normal', False),
        (f"λ de la porteuse : {unite(C / (fp * 1e3), 'm')}", '#3498db', 9.5, 'normal', False),
    ]
    lignes_panneau(lignes)

def page3(dt):
    th = sl_th.val
    pts, guide, thr, inc = trajet(th)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    Lt = np.r_[0, np.cumsum(seg)]
    etat['sl'] = (etat['sl'] + dt * 3.0) % (Lt[-1] + 2)
    d = min(etat['sl'], Lt[-1])
    k = min(np.searchsorted(Lt, d, side='right') - 1, len(seg) - 1)
    u = (d - Lt[k]) / max(seg[k], 1e-9)
    xph, yph = pts[k] + u * (pts[k + 1] - pts[k])
    ilim = np.degrees(np.arcsin(N2 / N1))
    thmax = np.degrees(np.arcsin(np.sqrt(N1 ** 2 - N2 ** 2)))
    c_fb.debut()
    c_fb.ligne(pts[:, 0], pts[:, 1], '-', color='#e74c3c', lw=1.8, alpha=0.8)
    c_fb.ligne([xph], [yph], 'o', color='#f1c40f', ms=10, mec='white')
    c_fb.ligne([-2.5, 0], [0, 0], ':', color='#888', lw=1)
    c_fb.texte(-1.2, 0.12, f"θ = {fmt(th, 1)}°", color='#e67e22', fontsize=10, ha='center')
    c_fb.texte(6, -1.05, "guidée par réflexions totales successives" if guide else
               "angle trop grand : la lumière s'échappe dans la gaine !", color='#2ecc71' if guide else '#e74c3c',
               fontsize=11, ha='center', fontweight='bold')
    c_fb.fin()
    Lkm = sl_L.val
    v = C / N1
    tps = Lkm * 1e3 / v
    etat['t'] = (etat['t'] + dt * 0.2) % 1.2
    c_lg.debut()
    xs = min(etat['t'], 1.0) * Lkm
    c_lg.rectangle(0, 0.35, Lkm, 0.3, facecolor='#5d6d7e', alpha=0.5)
    c_lg.ligne([xs], [0.5], 'o', color='#f1c40f', ms=10, mec='white')
    c_lg.texte(Lkm * 0.99, 0.9, f"t = {fmt(min(etat['t'], 1.0) * tps * 1000, 1)} ms", color='white', fontsize=10,
               ha='right', va='top', fontweight='bold')
    c_lg.fin()
    lignes = [
        ("Réflexion totale", '#f1c40f', 11, 'bold', False),
        (r"$n_1 \sin i_1 = n_2 \sin i_2$", 'white', 13, 'normal', True),
        (f"cœur n₁ = {fmt(N1, 2)} > gaine n₂ = {fmt(N2, 2)}", '#ccc', 9.5, 'normal', False),
        (f"angle limite : sin i_lim = n₂ / n₁ → i_lim = {fmt(ilim, 1)}°", '#ccc', 9.5, 'normal', False),
        (f"θ = {fmt(th, 1)}° → angle sur la gaine i = {fmt(inc, 1)}°", '#e67e22', 10, 'bold', False),
        (("i > i_lim : réflexion totale, la lumière est piégée" if guide else
          "i < i_lim : une partie de la lumière sort du cœur"), '#2ecc71' if guide else '#e74c3c', 9.5, 'bold',
         False),
        (f"angle d'entrée maximal : θ_max = {fmt(thmax, 1)}°", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Vitesse et durée de propagation", '#f1c40f', 11, 'bold', False),
        (r"$v = \dfrac{c}{n_1} = %s \times 10^8\ \mathrm{m/s} \qquad \Delta t = \dfrac{L}{v}$" % fmt(v / 1e8, 2),
         'white', 13, 'normal', True),
        (f"L = {fmt(Lkm, 0)} km → Δt = {fmt(tps * 1000, 1)} ms", '#aed6f1', 10.5, 'bold', False),
        ("", None, 0, '', False),
        ("Avantages : très faibles pertes, débit énorme,", '#ccc', 9.5, 'normal', False),
        ("insensible aux perturbations électromagnétiques.", '#ccc', 9.5, 'normal', False),
        ("Lumière infrarouge utilisée : λ = 1 550 nm.", '#ccc', 9.5, 'normal', False),
    ]
    lignes_panneau(lignes)

def update(dt):
    if etat['page'] == 0:
        page1(dt)
    elif etat['page'] == 1:
        page2(dt)
    else:
        page3(dt)
    for p_, calques, arts in ((0, (c_sp, c_w, c_an), (onde,)), (1, (c_t, c_fq), (x_m, x_p, s_m, env)),
                              (2, (c_fb, c_lg), ())):
        if p_ != etat['page']:
            for cq in calques:
                cq.debut(); cq.fin()
            for a in arts:
                a.set_data([], [])

# ============================================================
# LANCEMENT
# ============================================================

afficher()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(page=0, lf=8.0, fp=900, fm=15, th=10.0, L=6600):
    if etat['page'] != page:
        radio.set_active(page)
    for s, v in ((sl_f, lf), (sl_fp, fp), (sl_fm, fm), (sl_th, th), (sl_L, L)):
        if s.val != v:
            s.set_val(v)

ETAPES = [
    dict(titre="1. Fréquence et longueur d'onde",
         texte="Une onde électromagnétique se propage dans le vide à la vitesse de la lumière. Sa longueur d'onde est "
               "la distance parcourue pendant une période.",
         eq=r"$\lambda = \dfrac{c}{f} = \dfrac{3{,}0 \times 10^8}{100 \times 10^6} = 3{,}0\ \mathrm{m}$",
         action=lambda: regler(), cible=lambda: (ax_i, 0.4, 0.74, 'axes'), duree=12),
    dict(titre="2. Le spectre électromagnétique",
         texte="Des rayons gamma aux ondes radio, toutes ces ondes sont de même nature : seule leur longueur d'onde "
               "change. La radio FM appartient au domaine des ondes radio.",
         eq=r"$\gamma,\ X,\ UV,\ \mathrm{visible},\ IR,\ \mathrm{micro\!-\!ondes},\ \mathrm{radio}$",
         cible=lambda: (ax_sp, np.log10(3.0), 0.9), duree=12),
    dict(titre="3. Dimensionner une antenne",
         texte="Une antenne capte bien une onde si sa longueur vaut la moitié de la longueur d'onde. Pour la TNT à "
               "470 MHz, une antenne de toit de 32 cm suffit.",
         eq=r"$L = \dfrac{\lambda}{2} = \dfrac{0{,}64}{2} = 0{,}32\ \mathrm{m}$",
         action=lambda: regler(lf=8.67), cible=lambda: (ax_an, 0.32, 0.75), duree=13),
    dict(titre="4. Les grandes ondes",
         texte="Une station AM émet à 864 kHz : il faudrait une antenne de 174 m ! En pratique, on utilise des "
               "antennes plus compactes, moins efficaces.",
         eq=r"$\lambda = \dfrac{3{,}0 \times 10^8}{864 \times 10^3} = 347\ \mathrm{m} \qquad L = 174\ \mathrm{m}$",
         action=lambda: regler(lf=5.94), cible=lambda: (ax_an, 174, 0.75), duree=13),
    dict(titre="5. La modulation d'amplitude",
         texte="Le son (signal modulant) est confié à une porteuse de haute fréquence : le signal modulé est le "
               "produit des deux. Son enveloppe reproduit le signal modulant.",
         eq=r"$s(t) = x_m(t) \times x_p(t)$",
         action=lambda: regler(page=1), cible=lambda: (ax_t, 33, -4.8), duree=13),
    dict(titre="6. Le spectre du signal modulé",
         texte="Le spectre contient la fréquence de la porteuse et deux raies latérales décalées de f_m. La station "
               "occupe une bande de 30 kHz autour de 900 kHz.",
         eq=r"$f_p \pm f_m = 900 \pm 15\ \mathrm{kHz}$",
         cible=lambda: (ax_fq, 915, 0.25), duree=13),
    dict(titre="7. La fibre optique : réflexion totale",
         texte="Le cœur de la fibre est plus réfringent que la gaine. Si la lumière arrive sur la gaine avec un angle "
               "supérieur à l'angle limite, elle est totalement réfléchie : elle reste piégée.",
         eq=r"$\sin i_{lim} = \dfrac{n_2}{n_1} = \dfrac{1{,}46}{1{,}48} \Rightarrow i_{lim} = 80{,}6°$",
         action=lambda: regler(page=2, th=10.0), cible=lambda: (ax_fb, 3.1, 0.5), duree=14),
    dict(titre="8. Un angle d'entrée trop grand",
         texte="Au-delà de 14° à l'entrée, la lumière atteint la gaine sous un angle trop faible : une partie "
               "s'échappe et le signal s'affaiblit.",
         eq=r"$i = 76{,}6° < i_{lim}$",
         action=lambda: regler(page=2, th=20.0), cible=lambda: (ax_fb, 2.1, 0.5), duree=12),
    dict(titre="9. La durée de propagation",
         texte="Dans le verre, la lumière va moins vite que dans le vide. Un signal met environ 50 ms pour traverser "
               "un câble sous-marin de 10 000 km.",
         eq=r"$\Delta t = \dfrac{L}{v} = \dfrac{10^7}{2{,}0 \times 10^8} = 0{,}05\ \mathrm{s}$",
         action=lambda: regler(page=2, th=10.0, L=10000), cible=lambda: (ax_i, 0.4, 0.30, 'axes'), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Calculez la longueur d'onde de la radio FM à 100 MHz.
# 2. Quelle taille d'antenne pour la TNT (470 MHz) ? pour la 5G (3,5 GHz) ?
# 3. Quelles fréquences contient le signal modulé d'une station à 900 kHz ?
# 4. Pourquoi la lumière s'échappe-t-elle de la fibre si θ est trop grand ?
