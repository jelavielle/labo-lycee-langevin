# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : 3e loi de Kepler (loi des périodes) — applications
# Niveau : Terminale spécialité (chapitre 8 : lois de Kepler)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Pour tous les satellites d'un MÊME astre central (orbites circulaires) :
#       T² / r³ = 4π² / (G M)       (même valeur pour tous)
# Applications :
#   - l'ISS fait le tour de la Terre en 1 h 33 ; la Lune en 27,3 jours ;
#   - le satellite géostationnaire : T = 86 164 s (jour sidéral)
#       → r = 42 164 km, altitude h ≈ 35 800 km ;
#   - « peser » un astre : M = 4π² r³ / (G T²) (masse de la Terre avec la
#     Lune, de Mars avec Déimos, de Jupiter avec ses lunes galiléennes).
# Les satellites tournent avec leurs vraies périodes (temps accéléré) ;
# l'échelle des distances est comprimée (r affiché ∝ √r) pour tout montrer.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

G_UNIV = 6.674e-11
ASTRES = {
    'Terre': dict(M=5.972e24, R=6371e3, col='#2e86c1', sats=[
        ('ISS', 6371e3 + 420e3, '#ecf0f1'), ('Hubble', 6371e3 + 540e3, '#bb8fce'),
        ('GPS', 26560e3, '#2ecc71'), ('géostationnaire', 42164e3, '#f1c40f'),
        ('Lune', 384400e3, '#bdc3c7')], T_obs={'ISS': 92.9 * 60, 'Hubble': 95.4 * 60,
                                             'GPS': 43080, 'géostationnaire': 86164,
                                             'Lune': 27.32 * 86400}),
    'Mars': dict(M=6.417e23, R=3390e3, col='#c0392b', sats=[
        ('Phobos', 9376e3, '#d5dbdb'), ('Déimos', 23458e3, '#aab7b8')],
        T_obs={'Phobos': 7.654 * 3600, 'Déimos': 30.31 * 3600}),
    'Jupiter': dict(M=1.898e27, R=69911e3, col='#e59866', sats=[
        ('Io', 421800e3, '#f39c12'), ('Europe', 671100e3, '#74b9ff'),
        ('Ganymède', 1070400e3, '#b0b0b0'), ('Callisto', 1882700e3, '#a29bfe')],
        T_obs={'Io': 1.769 * 86400, 'Europe': 3.551 * 86400, 'Ganymède': 7.155 * 86400,
               'Callisto': 16.689 * 86400}),
}
VITESSES = {'1 s = 5 min': 300, '1 s = 1 h': 3600, '1 s = 12 h': 43200, '1 s = 3 jours': 259200}

def periode(M, r):
    return 2 * np.pi * np.sqrt(r**3 / (G_UNIV * M))

def duree(s):
    if s < 3 * 3600:
        return f"{int(s // 3600)} h {int(s % 3600 // 60):02d} min" if s >= 3600 else f"{s / 60:.0f} min"
    if s < 3 * 86400:
        return f"{int(s // 3600)} h {int(s % 3600 // 60):02d}"
    return f"{s / 86400:.2f} j".replace('.', ',')

def sci(v, n=2):
    e = int(np.floor(np.log10(abs(v))))
    return (f"{v / 10**e:.{n}f}".replace('.', ',') + r"\times 10^{%d}" % e)

def num(v, n=0):
    return f"{v:,.{n}f}".replace(',', ' ').replace('.', ',')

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
titre = fig.suptitle("3e loi de Kepler : la loi des périodes et ses applications", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_o = fig.add_axes([0.01, 0.20, 0.45, 0.72])
ax_g = fig.add_axes([0.52, 0.58, 0.20, 0.32])
ax_b = fig.add_axes([0.78, 0.58, 0.20, 0.32])
ax_i = fig.add_axes([0.49, 0.04, 0.50, 0.46])
ax_o.set_facecolor('#05050f'); ax_o.set_xticks([]); ax_o.set_yticks([])
ax_o.set_aspect('equal', adjustable='box')
for sp in ax_o.spines.values(): sp.set_edgecolor('#333')
for ax in (ax_g, ax_b):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=7.5)
    ax.grid(True, alpha=0.15, color='#444', which='both')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_g.set_xscale('log'); ax_g.set_yscale('log')
ax_g.set_xlabel("r³ (m³)", fontsize=8.5, color='#aaa', labelpad=1)
ax_g.set_ylabel("T² (s²)", fontsize=8.5, color='#aaa', labelpad=1)
ax_g.set_title("T² en fonction de r³ (échelles log)", fontsize=9, color='white', pad=3)
ax_b.set_title("T² / r³ pour chaque satellite", fontsize=9, color='white', pad=3)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
droite, = ax_g.plot([], [], color='#e74c3c', lw=1.2, ls='--')
c_o, c_g, c_b, c_i = (Calque(anim, a) for a in (ax_o, ax_g, ax_b, ax_i))

# ============================================================
# WIDGETS
# ============================================================

def radio_(rect, noms, actif):
    a = fig.add_axes(rect)
    a.set_facecolor('#0d0d20')
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    r = sans_blit(RadioButtons, a, noms, active=actif, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(9)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio = radio_([0.02, 0.03, 0.10, 0.14], list(ASTRES), 0)
radio_v = radio_([0.13, 0.03, 0.11, 0.14], list(VITESSES), 0)
ax_s = fig.add_axes([0.30, 0.12, 0.15, 0.025])
ax_s.set_facecolor('#0d0d20')
sl_h = Slider(ax_s, 'votre satellite\nlog(h / km)', 2.3, 6.0, valinit=np.log10(20000),
              valstep=0.001, color='#e67e22')
sl_h.label.set_color('white'); sl_h.label.set_fontsize(8.5); sl_h.valtext.set_color('white')
anim.curseur(sl_h)
ax_bp = fig.add_axes([0.30, 0.04, 0.15, 0.045])
btn_pau = sans_blit(Button, ax_bp, 'Pause', color='#2c2c54', hovercolor='#2c2c54')
btn_pau.label.set_color('white')
anim.ajouter(btn_pau.label, lent=True)

etat = {'astre': 'Terre', 't': 0.0, 'pause': False, 'acc': 300}

def r_aff(A, r):
    """Rayon affiché (échelle comprimée : ∝ √r, la surface de l'astre est à 1)."""
    return np.sqrt(r / A['R'])

def choisir(nom):
    etat['astre'] = nom
    A = ASTRES[nom]
    rmax = r_aff(A, max(r for _, r, _ in A['sats']))
    lim = rmax * 1.12
    ax_o.set_xlim(-lim, lim); ax_o.set_ylim(-lim, lim)
    rs = np.array([r for _, r, _ in A['sats']])
    r3 = np.logspace(np.log10((A['R'] * 1.02)**3), np.log10(rs.max()**3 * 8), 50)
    droite.set_data(r3, 4 * np.pi**2 / (G_UNIV * A['M']) * r3)
    ax_g.set_xlim(r3[0], r3[-1]); ax_g.set_ylim(droite.get_ydata()[0], droite.get_ydata()[-1])
    k = 4 * np.pi**2 / (G_UNIV * A['M'])
    ax_b.set_ylim(0, 1.4 * k)
    ax_b.set_xlim(-0.6, len(A['sats']) - 0.4)
    ax_b.set_xticks(range(len(A['sats'])))
    ax_b.set_xticklabels([n if len(n) < 9 else n[:5] + '.' for n, _, _ in A['sats']], fontsize=7)
    anim.tout_redessiner()

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    if not etat['pause']:
        etat['t'] += dt * etat['acc']
    t = etat['t']
    A = ASTRES[etat['astre']]
    M, R = A['M'], A['R']
    k = 4 * np.pi**2 / (G_UNIV * M)
    h_v = 10**sl_h.val * 1e3
    r_v = R + h_v
    T_v = periode(M, r_v)
    sats = A['sats'] + [('votre satellite', r_v, '#e67e22')]

    c = c_o
    c.debut()
    th = np.linspace(0, 2 * np.pi, 100)
    c.polygone(np.column_stack([np.cos(th), np.sin(th)]), facecolor=A['col'], edgecolor='white',
               lw=0.8, zorder=3)
    c.texte(0, 0, etat['astre'], color='white', fontsize=9, ha='center', va='center',
            fontweight='bold', zorder=4)
    for j, (nom, r, col) in enumerate(sats):
        ra = r_aff(A, r)
        T = periode(M, r)
        c.ligne(ra * np.cos(th), ra * np.sin(th), color=col, lw=0.8, alpha=0.45,
                ls='--' if nom == 'votre satellite' else '-', zorder=2)
        ang = 2 * np.pi * t / T + 0.7 * j
        c.ligne([ra * np.cos(ang)], [ra * np.sin(ang)], 'o', color=col, ms=7, mec='white',
                mew=0.6, zorder=6)
    for j, (nom, r, col) in enumerate(sats):          # étiquettes : nombre fixe, après les points
        ra = r_aff(A, r)
        ang = 2 * np.pi * t / periode(M, r) + 0.7 * j
        c.texte(ra * np.cos(ang), ra * np.sin(ang) + 0.18 * (1 + ra / 8), nom, color=col,
                fontsize=8, ha='center', zorder=7)
    c.texte(-0.97 * ax_o.get_xlim()[1], -0.97 * ax_o.get_xlim()[1],
            "distances comprimées (r affiché ∝ √r)", color='#666', fontsize=8, va='bottom')
    c.fin()

    c = c_g
    c.debut()
    for nom, r, col in sats:
        c.ligne([r**3], [periode(M, r)**2 if nom == 'votre satellite' else A['T_obs'][nom]**2],
                'o', color=col, ms=7, mec='white', mew=0.6, zorder=5)
    c.fin()

    c = c_b
    c.debut()
    for j, (nom, r, col) in enumerate(A['sats']):
        q = A['T_obs'][nom]**2 / r**3
        c.rectangle(j - 0.35, 0, 0.7, q, facecolor=col, alpha=0.85)
    c.hligne(k, color='#e74c3c', lw=1.2, ls='--')
    c.texte(-0.5, k * 1.05, r'$4\pi^2/(GM)$', color='#e74c3c', fontsize=9, va='bottom')
    c.fin()

    # --- Panneau : applications chiffrées
    c = c_i
    c.debut()
    T = ax_i.transAxes
    lignes = [
        ("Loi des périodes (orbites circulaires, même astre central)", '#f1c40f', 10.5, 'bold', False),
        (r"$\dfrac{T^2}{r^3} = \dfrac{4\pi^2}{G\,M} = %s\ \mathrm{s^2\,m^{-3}}$" % sci(k), 'white',
         13, 'normal', True),
    ]
    if etat['astre'] == 'Terre':
        r_geo = (G_UNIV * M * 86164**2 / (4 * np.pi**2))**(1 / 3)
        r_l, T_l = 384400e3, 27.32 * 86400
        lignes += [
            ("Satellite géostationnaire : T = 86 164 s (jour sidéral)", '#f1c40f', 10, 'bold', False),
            (r"$r = \left(\dfrac{G M T^2}{4\pi^2}\right)^{1/3} = %s\ \mathrm{km} \quad h = r - R_T = "
             r"%s\ \mathrm{km}$" % (num(r_geo / 1e3), num((r_geo - R) / 1e3)), 'white', 12, 'normal',
             True),
            (f"vitesse : v = 2πr/T = {num(2 * np.pi * r_geo / 86164 / 1e3, 2)} km/s ; "
             "ISS : v = " + num(2 * np.pi * (R + 420e3) / (92.9 * 60) / 1e3, 2) +
             " km/s, " + num(86400 / (92.9 * 60), 1) + " tours par jour", '#ccc', 9.5, 'normal', False),
            ("« Peser » la Terre avec la Lune (r = 384 400 km, T = 27,32 j) :", '#f1c40f', 10, 'bold',
             False),
            (r"$M_T = \dfrac{4\pi^2 r^3}{G\,T^2} = %s\ \mathrm{kg}$" % sci(4 * np.pi**2 * r_l**3 /
                                                                         (G_UNIV * T_l**2)),
             'white', 12.5, 'normal', True),
        ]
    else:
        nom, r, _ = A['sats'][-1]
        To = A['T_obs'][nom]
        lignes += [
            (f"« Peser » {etat['astre']} avec {nom} (r = {num(r / 1e3)} km, T = {duree(To)}) :",
             '#f1c40f', 10, 'bold', False),
            (r"$M = \dfrac{4\pi^2 r^3}{G\,T^2} = %s\ \mathrm{kg}$" % sci(4 * np.pi**2 * r**3 /
                                                                      (G_UNIV * To**2)),
             'white', 12.5, 'normal', True),
            (f"valeur de référence : {sci(M).replace(chr(92) + 'times 10^{', ' × 10^').replace('}', '')} kg",
             '#ccc', 9.5, 'normal', False),
        ]
    lignes += [
        (f"Votre satellite : h = {num(h_v / 1e3)} km  →  T = {duree(T_v)},  v = "
         f"{num(2 * np.pi * r_v / T_v / 1e3, 2)} km/s", '#e67e22', 10, 'bold', False),
        ("Plus un satellite est loin, plus sa période est longue et plus il est lent.", '#ccc', 9.5,
         'normal', False),
    ]
    y = 0.95
    for txt, col, taille, poids, maths in lignes:
        c.texte(0.03, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.15 if maths else 0.085
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_vitesse(label):
    etat['acc'] = VITESSES[label]

def pause(event=None):
    etat['pause'] = not etat['pause']
    btn_pau.label.set_text('Reprendre' if etat['pause'] else 'Pause')

radio.on_clicked(choisir)
radio_v.on_clicked(on_vitesse)
btn_pau.on_clicked(pause)

# ============================================================
# LANCEMENT
# ============================================================

choisir(etat['astre'])
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(astre='Terre', vitesse=0, h=None):
    if etat['astre'] != astre:
        radio.set_active(list(ASTRES).index(astre))
    radio_v.set_active(vitesse)
    if h is not None and abs(sl_h.val - np.log10(h)) > 1e-6:
        sl_h.set_val(round(np.log10(h), 3))
    if etat['pause']:
        pause()

def sat(nom):
    A = ASTRES[etat['astre']]
    sats = A['sats'] + [('votre satellite', A['R'] + 10**sl_h.val * 1e3, '')]
    for j, (n, r, _) in enumerate(sats):
        if n == nom:
            ra = r_aff(A, r)
            ang = 2 * np.pi * etat['t'] / periode(A['M'], r) + 0.7 * j
            return ax_o, ra * np.cos(ang), ra * np.sin(ang)
    return ax_o, 0, 0

ETAPES = [
    dict(titre="1. Des satellites autour de la Terre",
         texte="L'ISS, Hubble, les satellites GPS, un satellite géostationnaire et la Lune tournent autour de la "
               "Terre, avec leurs vraies périodes (temps accéléré : 1 s = 5 min). L'ISS fait un tour en 1 h 33.",
         eq=r"$T_{ISS} = 92{,}9\ \mathrm{min} \qquad T_{Lune} = 27{,}3\ \mathrm{j}$",
         action=lambda: regler(), cible=lambda: sat('ISS'), duree=12),
    dict(titre="2. La troisième loi de Kepler",
         texte="Pour tous les satellites d'un même astre central, le rapport T²/r³ a la même valeur. Elle ne "
               "dépend que de la masse M de l'astre central.",
         eq=r"$\dfrac{T^2}{r^3} = \dfrac{4\pi^2}{G\,M}$",
         cible=lambda: (ax_b, 0.5, 0.75, 'axes'), duree=12),
    dict(titre="3. Une droite sur le graphique",
         texte="T² est proportionnel à r³ : avec des échelles logarithmiques (indispensables, des distances de "
               "6 800 km à 384 400 km), tous les points s'alignent sur la même droite.",
         eq=r"$T^2 = \dfrac{4\pi^2}{G\,M}\, r^3$",
         cible=lambda: (ax_g, 0.5, 0.5, 'axes'), duree=11),
    dict(titre="4. Le satellite géostationnaire",
         texte="Il reste au-dessus du même point de l'équateur : sa période est le jour sidéral, 86 164 s. La "
               "loi de Kepler donne son rayon d'orbite, puis son altitude : environ 35 800 km.",
         eq=r"$r = \left(\dfrac{G\,M\,T^2}{4\pi^2}\right)^{1/3} = 42\,164\ \mathrm{km} \qquad h = r - R_T$",
         action=lambda: regler(vitesse=1), cible=lambda: sat('géostationnaire'), duree=14),
    dict(titre="5. À vous : trouver l'orbite géostationnaire",
         texte="Le curseur règle l'altitude de « votre satellite ». À 35 800 km, sa période vaut 23 h 56 : il "
               "tourne exactement avec la Terre.",
         eq=r"$h \approx 35\,800\ \mathrm{km} \;\Rightarrow\; T \approx 23\ \mathrm{h}\ 56$",
         action=lambda: regler(vitesse=1, h=35786), cible=lambda: sat('votre satellite'), duree=12),
    dict(titre="6. « Peser » la Terre avec la Lune",
         texte="En mesurant la période et le rayon de l'orbite d'un satellite, on calcule la masse de l'astre "
               "central. Avec la Lune : M_T ≈ 6,0 × 10²⁴ kg.",
         eq=r"$M_T = \dfrac{4\pi^2\,r^3}{G\,T^2} = \dfrac{4\pi^2 \times (3{,}844\times 10^8)^3}"
            r"{6{,}67\times 10^{-11} \times (2{,}36\times 10^6)^2}$",
         action=lambda: regler(vitesse=3), cible=lambda: sat('Lune'), duree=14),
    dict(titre="7. Un autre astre central : Mars",
         texte="Phobos et Déimos ont leur propre valeur de T²/r³, différente de celle des satellites de la "
               "Terre : l'astre central n'est pas le même. Avec Déimos, on retrouve la masse de Mars.",
         eq=r"$M_{Mars} = \dfrac{4\pi^2\,r^3}{G\,T^2} \approx 6{,}4\times 10^{23}\ \mathrm{kg}$",
         action=lambda: regler('Mars', vitesse=1), cible=lambda: sat('Déimos'), duree=12),
    dict(titre="8. Les lunes de Jupiter",
         texte="Les quatre lunes découvertes par Galilée vérifient aussi la loi des périodes, avec une constante "
               "bien plus petite : Jupiter est 300 fois plus massive que la Terre.",
         eq=r"$\dfrac{T^2}{r^3}\ \mathrm{plus\ petit} \;\Leftrightarrow\; M\ \mathrm{plus\ grand}$",
         action=lambda: regler('Jupiter', vitesse=2), cible=lambda: (ax_b, 0.5, 0.75, 'axes'), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Vérifiez que T²/r³ a la même valeur pour l'ISS, le GPS et la Lune.
# 2. Retrouvez par le calcul l'altitude d'un satellite géostationnaire.
# 3. Réglez « votre satellite » pour obtenir T = 24 h. Que remarquez-vous ?
# 4. Pourquoi ne peut-on pas comparer T²/r³ de la Lune et celui de Io ?
# 5. Mars : retrouvez la masse de Mars avec Déimos (exercice du cours).
