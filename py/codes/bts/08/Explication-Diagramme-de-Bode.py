# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Diagramme de Bode, gabarit, Butterworth et Chebyshev
# Niveau : BTS CIEL (C8 : diagramme de Bode)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
#   Gain en décibel : G_dB = 20 log T
#   Coupure à G_dB,max − 3 dB ; pente des asymptotes : −20 n dB/décade
#   (n = ordre du filtre) ; T_0 = 10^(G_0,dB / 20)
#   Ordre 2 : influence du facteur de qualité Q (ω_C = ω_0 si Q = 0,707)
#   Gabarit : le gain doit rester au-dessus de G_P jusqu'à f_P (bande
#   passante) et sous G_A à partir de f_A (bande coupée).
#   Butterworth : gain le plus plat possible dans la bande passante.
#   Chebyshev (ondulation 1 dB) : coupure plus raide à ordre égal,
#   mais le gain ondule dans la bande passante.
# Un wobulateur balaie les fréquences : on voit le point se déplacer
# sur le diagramme et le signal de sortie correspondant.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

MODELES = ['Ordre 1', 'Ordre 2 (facteur Q)', 'Butterworth (ordre n)', 'Chebyshev 1 dB (ordre n)']
NATURES = ['passe-bas', 'passe-haut', 'passe-bande']
EPS = np.sqrt(10**0.1 - 1)                       # ondulation de 1 dB
F = np.logspace(1, 6, 800)
GAB = dict(fP=1000.0, GP=-3.0, fA=4000.0, GA=-40.0)   # gabarit passe-bas
C_G, C_P, C_A = '#f1c40f', '#00d2ff', '#ff6b81'

def poles(modele, n):
    """Pôles normalisés (ω_c = 1) d'un passe-bas de Butterworth ou de Chebyshev."""
    k = np.arange(1, n + 1)
    if modele.startswith('Butterworth'):
        return np.exp(1j * np.pi * (2 * k + n - 1) / (2 * n)), 1.0
    a = np.arcsinh(1 / EPS) / n
    th = (2 * k - 1) * np.pi / (2 * n)
    p = -np.sinh(a) * np.sin(th) + 1j * np.cosh(a) * np.cos(th)
    return p, (1.0 if n % 2 else 1 / np.sqrt(1 + EPS**2))

def transmittance(modele, nature, f, fc, Q, n, T0):
    x = f / fc
    if nature == 'passe-bande' or modele == 'Ordre 2 (facteur Q)':
        if nature == 'passe-bas':
            H = 1 / (1 - x**2 + 1j * x / Q)
        elif nature == 'passe-haut':
            H = -x**2 / (1 - x**2 + 1j * x / Q)
        else:
            H = (1j * x / Q) / (1 - x**2 + 1j * x / Q)
        return T0 * H
    if modele == 'Ordre 1':
        H = 1 / (1 + 1j * x) if nature == 'passe-bas' else 1j * x / (1 + 1j * x)
        return T0 * H
    s = 1j * x if nature == 'passe-bas' else 1 / (1j * x)   # passe-haut : s → 1/s
    p, g = poles(modele, n)
    H = g * np.prod(-p) / np.prod(s[:, None] - p[None, :], axis=1)
    return T0 * H

def fmt(v, n=1):
    return f"{v:.{n}f}".replace('.', ',')

def ffmt(f):
    return (f"{f / 1e3:.3g} kHz" if f >= 1e3 else f"{f:.3g} Hz").replace('.', ',')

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
titre = fig.suptitle("Diagramme de Bode d'un filtre : gain, phase, gabarit", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_g = fig.add_axes([0.06, 0.55, 0.58, 0.36])
ax_p = fig.add_axes([0.06, 0.24, 0.58, 0.25], sharex=ax_g)
ax_w = fig.add_axes([0.69, 0.66, 0.30, 0.25])
ax_i = fig.add_axes([0.69, 0.05, 0.30, 0.56])
for ax in (ax_g, ax_p, ax_w):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.18, color='#444', which='both')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_g.set_xscale('log'); ax_g.set_xlim(10, 1e6); ax_g.set_ylim(-80, 25)
ax_g.set_ylabel("G_dB (dB)", fontsize=9, color='#aaa')
ax_g.set_title("Courbe de gain", fontsize=10, color='white', pad=4)
ax_g.tick_params(labelbottom=False)
ax_p.set_ylim(-200, 200); ax_p.set_yticks([-180, -90, 0, 90, 180])
ax_p.set_ylabel("φ (°)", fontsize=9, color='#aaa')
ax_p.set_xlabel("f (Hz) — échelle logarithmique", fontsize=9, color='#aaa', labelpad=1)
ax_w.set_xlim(0, 2); ax_w.set_ylim(-3, 3)
ax_w.set_title("Wobulateur : entrée (gris) et sortie", fontsize=9.5, color='white', pad=3)
ax_w.tick_params(labelbottom=False)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)

lg, = ax_g.plot([], [], color=C_G, lw=2.4)
lp, = ax_p.plot([], [], color=C_P, lw=2.2)
pg, = ax_g.plot([], [], 'o', color='white', ms=8, mec=C_G, mew=2, zorder=6)
pp, = ax_p.plot([], [], 'o', color='white', ms=7, mec=C_P, mew=2, zorder=6)
we, = ax_w.plot([], [], color='#888', lw=1.5)
ws, = ax_w.plot([], [], color=C_G, lw=2)
anim.ajouter(pg, pp, we, ws)
c_g, c_p, c_w, c_i = (Calque(anim, a) for a in (ax_g, ax_p, ax_w, ax_i))

# ============================================================
# WIDGETS
# ============================================================

def radio_(rect, noms, actif):
    a = fig.add_axes(rect); a.set_facecolor('#0d0d20')
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    r = sans_blit(RadioButtons, a, noms, active=actif, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(8.5)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio_m = radio_([0.02, 0.02, 0.15, 0.15], MODELES, 0)
radio_n = radio_([0.18, 0.02, 0.08, 0.15], NATURES, 0)

def curseur(rect, nom, a, b, v0, pas, col):
    ax = fig.add_axes(rect); ax.set_facecolor('#0d0d20')
    s = Slider(ax, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white')
    anim.curseur(s)
    return s

sl_fc = curseur([0.33, 0.14, 0.18, 0.022], 'log f_C', 1.5, 5.5, 3.0, 0.01, C_G)
sl_Q = curseur([0.33, 0.10, 0.18, 0.022], 'Q', 0.2, 10, 0.707, 0.01, C_G)
sl_n = curseur([0.33, 0.06, 0.18, 0.022], 'ordre n', 1, 8, 2, 1, C_G)
sl_T0 = curseur([0.33, 0.02, 0.18, 0.022], 'G_0 (dB)', -10, 20, 0, 1, C_G)
boutons = {}
for k, (cle, txt) in enumerate([('gabarit', 'Gabarit : non'), ('asympt', 'Asymptotes : oui'),
                                ('wobu', 'Wobulateur : oui')]):
    axb = fig.add_axes([0.56, 0.125 - 0.05 * k, 0.09, 0.042])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8.5)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'modele': MODELES[0], 'nature': 'passe-bas', 'gabarit': False, 'asympt': True, 'wobu': True,
        'lf': 1.0, 'sens': 1, 'phase': 0.0}

def params():
    return 10**sl_fc.val, sl_Q.val, int(sl_n.val), 10**(sl_T0.val / 20)

def ordre():
    if etat['nature'] == 'passe-bande' or etat['modele'] == 'Ordre 2 (facteur Q)':
        return 2
    return 1 if etat['modele'] == 'Ordre 1' else int(sl_n.val)

def recalculer(v=None):
    fc, Q, n, T0 = params()
    H = transmittance(etat['modele'], etat['nature'], F, fc, Q, n, T0)
    lg.set_data(F, 20 * np.log10(np.abs(H)))
    ph = np.degrees(np.unwrap(np.angle(H)))
    ph = ph - 360 * np.round(ph[0] / 360)
    lp.set_data(F, ph)
    bas = min(-200, 90 * np.floor(ph.min() / 90) - 20)
    haut = max(200, 90 * np.ceil(ph.max() / 90) + 20)
    ax_p.set_ylim(bas, haut)
    ax_p.set_yticks(np.arange(90 * np.ceil(bas / 90), haut, 90 if haut - bas < 500 else 180))
    anim.tout_redessiner()

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    fc, Q, n, T0 = params()
    nat, mod = etat['nature'], etat['modele']
    N = ordre()
    if etat['wobu']:
        etat['lf'] += etat['sens'] * dt * 0.35
        if etat['lf'] > 6 or etat['lf'] < 1:
            etat['sens'] *= -1
            etat['lf'] = min(max(etat['lf'], 1), 6)
    f = 10**etat['lf']
    H = transmittance(mod, nat, np.array([f]), fc, Q, n, T0)[0]
    G = 20 * np.log10(abs(H))
    ph = float(np.interp(np.log10(f), np.log10(F), lp.get_ydata()))
    pg.set_data([f], [G]); pp.set_data([f], [ph])
    etat['phase'] = (etat['phase'] + dt * 0.9) % 1
    x = np.linspace(0, 2, 300)
    we.set_data(x, np.cos(2 * np.pi * (x - etat['phase'])))
    ws.set_data(x, min(abs(H), 3.0) * np.cos(2 * np.pi * (x - etat['phase']) + np.angle(H)))

    G0 = 20 * np.log10(T0)
    Gmax = lg.get_ydata().max()
    Gy = lg.get_ydata()
    # fréquences de coupure (G = Gmax − 3 dB)
    dedans = Gy >= Gmax - 3
    bords = np.nonzero(np.diff(dedans.astype(int)))[0]
    fcs = [F[i] for i in bords]

    c = c_g
    c.debut()
    c.hligne(Gmax - 3, color='#2ecc71', lw=1, ls='--')
    c.texte(12, Gmax - 3 + 1, 'G_max − 3 dB', color='#2ecc71', fontsize=8.5, va='bottom')
    for j, fk in enumerate(fcs):
        c.vligne(fk, color='#2ecc71', lw=1, ls=':')
        c.texte(fk * (1.07 if j else 0.93), -76 + 8 * j, 'f_C = ' + ffmt(fk), color='#2ecc71', fontsize=8.5,
                ha='left' if j else ('right' if len(fcs) > 1 else 'left'))
    if etat['asympt']:
        if nat == 'passe-bas':
            c.ligne([10, fc], [G0, G0], color='white', lw=1.2, ls='--', alpha=0.7)
            c.ligne([fc, 1e6], [G0, G0 - 20 * N * np.log10(1e6 / fc)], color='white', lw=1.2, ls='--',
                    alpha=0.7)
            xt = fc * 10**(45 / (20 * N))                  # là où l'asymptote vaut G0 − 45 dB
            c.texte(xt * 1.15, G0 - 45, f"pente −{20 * N} dB/déc", color='white',
                    fontsize=9, fontweight='bold', clip_on=True)
        elif nat == 'passe-haut':
            c.ligne([fc, 1e6], [G0, G0], color='white', lw=1.2, ls='--', alpha=0.7)
            c.ligne([10, fc], [G0 - 20 * N * np.log10(fc / 10), G0], color='white', lw=1.2, ls='--',
                    alpha=0.7)
            xt = fc / 10**(45 / (20 * N))
            c.texte(xt / 1.15, G0 - 45, f"pente +{20 * N} dB/déc", color='white',
                    fontsize=9, fontweight='bold', ha='right', clip_on=True)
        else:
            G0b = G0 - 20 * np.log10(Q)
            c.ligne([10, fc], [G0b - 20 * np.log10(fc / 10), G0b], color='white', lw=1.2, ls='--', alpha=0.7)
            c.ligne([fc, 1e6], [G0b, G0b - 20 * np.log10(1e6 / fc)], color='white', lw=1.2, ls='--', alpha=0.7)
            c.texte(fc * 20, G0b - 26 + 4, "pente −20 dB/déc", color='white', fontsize=9)
            c.texte(fc / 20, G0b - 26 + 4, "+20 dB/déc", color='white', fontsize=9, ha='right')
    ok = None
    if etat['gabarit'] and nat == 'passe-bas':
        g = GAB
        c.rectangle(10, -80, g['fP'] - 10, g['GP'] + 80, facecolor='#e74c3c', alpha=0.18)
        c.rectangle(g['fA'], g['GA'], 1e6 - g['fA'], 25 - g['GA'], facecolor='#e74c3c', alpha=0.18)
        c.texte(30, -50, 'zone interdite', color='#e74c3c', fontsize=9)
        c.texte(g['fA'] * 2, 12, 'zone interdite', color='#e74c3c', fontsize=9)
        Gp = 20 * np.log10(np.abs(transmittance(mod, nat, np.array([g['fP']]), fc, Q, n, T0)))[0]
        Ga = 20 * np.log10(np.abs(transmittance(mod, nat, np.array([g['fA']]), fc, Q, n, T0)))[0]
        mb = Gy[F <= g['fP']].min() >= g['GP'] - 1e-9
        mc = Gy[F >= g['fA']].max() <= g['GA'] + 1e-9
        ok = (mb and mc, Gp, Ga)
        c.ligne([g['fP']], [g['GP']], 'o', color='#e74c3c', ms=7)
        c.texte(g['fP'], g['GP'] + 3, 'P', color='#e74c3c', fontsize=10, fontweight='bold')
        c.ligne([g['fA']], [g['GA']], 'o', color='#e74c3c', ms=7)
        c.texte(g['fA'], g['GA'] + 3, 'A', color='#e74c3c', fontsize=10, fontweight='bold')
    c.fin()

    c = c_p
    c.debut()
    c.texte(12, ax_p.get_ylim()[1] - 20, f"φ = {ph:+.0f}° à {ffmt(f)}", color=C_P, fontsize=8.5, va='top')
    c.fin()

    c = c_w
    c.debut()
    c.texte(0.03, 2.75, f"f = {ffmt(f)}   T = {abs(H):.3g}   G = {G:+.1f} dB".replace('.', ','), color='white',
            fontsize=8.5, va='top')
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    lignes = [
        ("Gain en décibel", C_G, 11, 'bold', False),
        (r"$G_{dB} = 20\log T \qquad T_0 = 10^{\,G_{0,dB}/20} = %s$" % fmt(T0, 2), 'white', 12.5, 'normal', True),
        (f"filtre {nat}, ordre {N}  →  asymptotes : ±{20 * (1 if nat == 'passe-bande' else N)} dB/décade", 'white', 9.5, 'normal',
         False),
        ("Fréquence(s) de coupure à G_max − 3 dB : " + (", ".join(ffmt(x) for x in fcs) if fcs else '—'),
         '#2ecc71', 9.5, 'bold', False),
    ]
    if N == 2 and mod == 'Ordre 2 (facteur Q)' and nat != 'passe-bande':
        lignes.append((f"Q = {fmt(Q, 2)} : " + ("RÉSONANCE (Q > 0,707)" if Q > 1 / np.sqrt(2) else
                       "pas de résonance") + ("  — ω_C = ω_0 pour Q = 0,707" if abs(Q - 0.707) < 0.01 else ""),
                       '#e67e22' if Q > 1 / np.sqrt(2) else '#ccc', 9.5, 'bold', False))
    if nat == 'passe-bande':
        lignes.append((f"passe-bande : Q = f_0 / Δf = {fmt(Q, 2)}  →  Δf = {ffmt(fc / Q)}", '#ccc', 9.5,
                       'normal', False))
    if mod.startswith('Butterworth'):
        lignes.append(("Butterworth : gain très plat dans la bande passante.", '#ccc', 9.5, 'normal', False))
    if mod.startswith('Chebyshev'):
        lignes.append(("Chebyshev : coupure plus raide, mais ondulation de 1 dB", '#ccc', 9.5, 'normal', False))
        lignes.append(("dans la bande passante.", '#ccc', 9.5, 'normal', False))
    lignes.append(("", None, 0, '', False))
    if etat['gabarit']:
        if nat != 'passe-bas':
            lignes.append(("Le gabarit proposé concerne un passe-bas.", '#aaa', 9.5, 'normal', False))
        else:
            lignes += [
                ("Cahier des charges (gabarit)", '#e74c3c', 11, 'bold', False),
                ("G ≥ −3 dB jusqu'à 1 kHz ;  G ≤ −40 dB au-delà de 4 kHz", 'white', 9.5, 'normal', False),
                (f"G(1 kHz) = {fmt(ok[1])} dB     G(4 kHz) = {fmt(ok[2])} dB", '#ccc', 9.5, 'normal', False),
                ("✔ GABARIT RESPECTÉ" if ok[0] else "✘ gabarit non respecté", '#2ecc71' if ok[0] else '#e74c3c',
                 11, 'bold', False),
                ("Cherchez l'ordre minimal en Butterworth, puis en Chebyshev.", '#aaa', 9, 'normal', False),
            ]
    else:
        lignes += [("Activez le gabarit pour tester un cahier des charges.", '#888', 9.5, 'normal', False)]
    y = 0.96
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.11 if maths else 0.065
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_modele(label):
    etat['modele'] = label
    recalculer()

def on_nature(label):
    etat['nature'] = label
    recalculer()

def basculer(cle):
    etat[cle] = not etat[cle]
    nom = {'gabarit': 'Gabarit', 'asympt': 'Asymptotes', 'wobu': 'Wobulateur'}[cle]
    boutons[cle].label.set_text(nom + ' : ' + ('oui' if etat[cle] else 'non'))

radio_m.on_clicked(on_modele)
radio_n.on_clicked(on_nature)
for s in (sl_fc, sl_Q, sl_n, sl_T0):
    s.on_changed(recalculer)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

recalculer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(modele=0, nature=0, fc=3.0, Q=0.707, n=2, G0=0, gabarit=False):
    if etat['modele'] != MODELES[modele]:
        radio_m.set_active(modele)
    if etat['nature'] != NATURES[nature]:
        radio_n.set_active(nature)
    for s, v in ((sl_fc, fc), (sl_Q, Q), (sl_n, n), (sl_T0, G0)):
        if s.val != v:
            s.set_val(v)
    if etat['gabarit'] != gabarit:
        basculer('gabarit')

ETAPES = [
    dict(titre="1. Le gain en décibel",
         texte="L'amplification T varie énormément avec la fréquence : on utilise le gain en décibel. T = 1 donne "
               "0 dB, T = 0,1 donne −20 dB, T = 0,01 donne −40 dB.",
         eq=r"$G_{dB} = 20\log T$",
         action=lambda: regler(), cible=lambda: (ax_g, 100, 0), duree=12),
    dict(titre="2. Le diagramme de Bode",
         texte="On trace G_dB et le déphasage φ en fonction de la fréquence, en échelle logarithmique. Le point "
               "blanc suit le wobulateur, qui balaie toutes les fréquences.",
         eq=r"$G_{dB}(f)\ \mathrm{et}\ \varphi(f),\ f\ \mathrm{en\ échelle\ log}$",
         cible=lambda: (ax_w, 0.5, 0.5, 'axes'), duree=12),
    dict(titre="3. La fréquence de coupure",
         texte="La bande passante contient les fréquences où le gain est supérieur à G_max − 3 dB. La fréquence "
               "de coupure se lit à l'intersection de la courbe et de la droite G_max − 3 dB.",
         eq=r"$G_{dB}(f_C) = G_{dB,max} - 3\ \mathrm{dB}$",
         cible=lambda: (ax_g, 1000, -3), duree=13),
    dict(titre="4. Asymptotes et ordre",
         texte="À haute fréquence, la courbe suit une asymptote de pente −20 dB par décade pour un filtre "
               "d'ordre 1 : le gain perd 20 dB chaque fois que la fréquence est multipliée par 10.",
         eq=r"$n = \dfrac{\mathrm{pente\ HF}}{-20\ \mathrm{dB/décade}}$",
         cible=lambda: (ax_g, 3e4, -30), duree=13),
    dict(titre="5. L'amplification T_0",
         texte="Avec G_0 = 20 dB, le filtre amplifie dans sa bande passante : T_0 = 10. Toute la courbe est "
               "translatée vers le haut.",
         eq=r"$T_0 = 10^{\,G_{0,dB}/20} = 10^{20/20} = 10$",
         action=lambda: regler(G0=20), cible=lambda: (ax_g, 100, 20), duree=12),
    dict(titre="6. Ordre 2 et facteur de qualité",
         texte="Pour un passe-bas d'ordre 2, la pente vaut −40 dB/décade. Si Q > 0,707, une résonance apparaît "
               "près de f_0 ; pour Q = 0,707, ω_C = ω_0.",
         eq=r"$\mathrm{pente} = -40\ \mathrm{dB/déc} \qquad Q > 0{,}707 \Rightarrow \mathrm{résonance}$",
         action=lambda: regler(modele=1, Q=3.0), cible=lambda: (ax_g, 1000, 9.5), duree=14),
    dict(titre="7. Un passe-bande",
         texte="Le passe-bande d'ordre 2 a deux asymptotes de pentes +20 et −20 dB/décade, et deux fréquences "
               "de coupure. Plus Q est grand, plus la bande passante est étroite.",
         eq=r"$Q = \dfrac{f_0}{\Delta f}$",
         action=lambda: regler(modele=1, nature=2, Q=3.0), cible=lambda: (ax_g, 1000, -3), duree=13),
    dict(titre="8. Le gabarit",
         texte="Le cahier des charges impose : gain ≥ −3 dB jusqu'à 1 kHz, gain ≤ −40 dB au-delà de 4 kHz. La "
               "courbe ne doit pas entrer dans les zones rouges. Un ordre 1 ne suffit pas.",
         eq=r"$P(1\ \mathrm{kHz} ; -3\ \mathrm{dB}) \qquad A(4\ \mathrm{kHz} ; -40\ \mathrm{dB})$",
         action=lambda: regler(gabarit=True), cible=lambda: (ax_g, 4000, -40), duree=14),
    dict(titre="9. Butterworth",
         texte="Le filtre de Butterworth a un gain très plat dans la bande passante. Pour respecter ce gabarit, "
               "il faut un ordre 4.",
         eq=r"$\mathrm{Butterworth\ ordre\ 4} : G(4\ \mathrm{kHz}) \approx -48\ \mathrm{dB}$",
         action=lambda: regler(modele=2, n=4, gabarit=True), cible=lambda: (ax_i, 0.4, 0.3, 'axes'), duree=13),
    dict(titre="10. Chebyshev",
         texte="À ordre égal, le filtre de Chebyshev coupe plus raide : un ordre 3 suffit (−42 dB à 4 kHz), ce qui coûte "
               "moins cher. En contrepartie, son gain ondule dans la bande passante.",
         eq=r"$\mathrm{Chebyshev\ :\ ordre\ 3\ au\ lieu\ de\ 4}$",
         action=lambda: regler(modele=3, n=3, gabarit=True), cible=lambda: (ax_g, 600, 0), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Ordre 1 : vérifiez G = −3 dB et φ = −45° à f_C. Pente à haute fréquence ?
# 2. Ordre 2 : faites varier Q. Pour quelle valeur apparaît la résonance ?
# 3. Mesurez la pente pour n = 1, 2, 3 (Butterworth) : relation avec n ?
# 4. Gabarit : quel ordre minimal faut-il en Butterworth ? en Chebyshev ?
# 5. Passe-bande : comment Q modifie-t-il la largeur de la bande passante ?
# 6. G_0 = 20 dB : que vaut T_0 ?
