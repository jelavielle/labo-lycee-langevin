# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : pH et dilution d'une solution acide ou basique
# Niveau : Terminale STI2D (Chap. 8 : acides et bases)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - pH = −log[H₃O⁺]   ⇔   [H₃O⁺] = 10^(−pH)   (en mol/L)
# - Solution acide : pH < 7 ; neutre : pH = 7 ; basique : pH > 7
# - Dilution : la quantité de soluté se conserve :  C₁ V₁ = C₂ V₂
#   facteur de dilution  F = C₁ / C₂ = V₂ / V₁
# - Diluer 10 fois : le pH d'un acide fort augmente de 1, celui d'une
#   base forte diminue de 1… sans jamais dépasser 7 (l'eau apporte
#   elle-même des ions H₃O⁺ et HO⁻ : [H₃O⁺][HO⁻] = 10⁻¹⁴).
# Les points rouges représentent les ions H₃O⁺ (ou HO⁻) apportés :
# leur NOMBRE ne change pas pendant la dilution.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

KE = 1e-14
V2 = 100.0                 # volume de la fiole jaugée (mL)
CYCLE = 11.0
N_IONS = 45
PRODUITS = [(1.5, "suc gastrique"), (2.5, "citron"), (5.0, "café"), (7.0, "eau pure"), (8.2, "eau de mer"),
            (10.0, "savon"), (12.5, "eau de Javel")]
rng = np.random.default_rng(8)

def fmt(v, n=2):
    return f"{v:,.{n}f}".replace(',', ' ').replace('.', ',')

EXPOSANTS = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')

def sci(v, n=1, maths=False):
    e = int(np.floor(np.log10(v)))
    m = v / 10 ** e
    if maths:
        return r"%s \times 10^{%d}" % (fmt(m, n), e)
    return f"{fmt(m, n)} × 10{str(e).translate(EXPOSANTS)}"

def ph(c, acide):
    """pH d'un acide fort (ou d'une base forte) de concentration c, eau comprise."""
    x = (c + np.sqrt(c ** 2 + 4 * KE)) / 2
    return -np.log10(x) if acide else 14 + np.log10(x)

# Forme de la fiole jaugée : demi-largeur w(y), jauge à y = 0,86
Y_ = np.linspace(0, 1, 400)
W_ = np.where(Y_ < 0.30, 0.30, np.where(Y_ < 0.52, 0.055 + 0.245 * (0.5 + 0.5 * np.cos(np.pi * (Y_ - 0.30) / 0.22)),
                                        0.055))
VOL_ = np.r_[0, np.cumsum((W_[1:] ** 2 + W_[:-1] ** 2) / 2 * np.diff(Y_))]
Y_JAUGE = 0.86
V_JAUGE = np.interp(Y_JAUGE, Y_, VOL_)

def niveau(V):
    return np.interp(V / V2 * V_JAUGE, VOL_, Y_)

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
titre = fig.suptitle("pH d'une solution et effet d'une dilution", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_f = fig.add_axes([0.02, 0.06, 0.30, 0.86])
ax_sc = fig.add_axes([0.36, 0.76, 0.32, 0.10])
ax_g = fig.add_axes([0.38, 0.30, 0.30, 0.36])
ax_i = fig.add_axes([0.71, 0.05, 0.28, 0.87])
for a in (ax_f, ax_i):
    a.set_facecolor('#0d0d20'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_edgecolor('#333')
ax_f.set_xlim(-0.6, 0.6); ax_f.set_ylim(-0.08, 1.12)
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
ax_sc.set_xlim(0, 14); ax_sc.set_ylim(0, 1); ax_sc.set_yticks([])
ax_sc.set_facecolor('#0d0d20'); ax_sc.tick_params(colors='#aaa', labelsize=8)
ax_sc.set_xticks(range(15))
for sp in ax_sc.spines.values(): sp.set_edgecolor('#333')
cm = mpl.colormaps['RdYlBu']
for k in range(140):
    ax_sc.add_patch(mpl.patches.Rectangle((k / 10, 0), 0.1, 1, color=cm(k / 140 * 0.9 + 0.05), lw=0))
ax_sc.set_xlabel("échelle de pH", fontsize=9, color='#aaa', labelpad=1)
for j, (p, nom) in enumerate(PRODUITS):
    ax_sc.text(p, 1.08 if j % 2 == 0 else 1.55, nom, color='#ccc', fontsize=7.5, ha='center', va='bottom',
               clip_on=False)
    ax_sc.plot([p, p], [0.75, 1.05], color='#17202a', lw=1)
ax_g.set_facecolor('#080818'); ax_g.tick_params(colors='#aaa', labelsize=8)
ax_g.grid(True, alpha=0.15, color='#444', which='both')
for sp in ax_g.spines.values(): sp.set_edgecolor('#333')
ax_g.set_xscale('log'); ax_g.set_xlim(1, 1e5); ax_g.set_ylim(0, 14)
ax_g.set_xlabel("facteur de dilution F (échelle logarithmique)", fontsize=9, color='#aaa', labelpad=1)
ax_g.set_ylabel("pH", fontsize=9, color='#aaa')
ax_g.set_title("pH en fonction du facteur de dilution", fontsize=10, color='white', pad=4)
FF = np.logspace(0, 5, 200)
courbe, = ax_g.plot([], [], color='#e74c3c', lw=2.5)
ions, = ax_f.plot([], [], 'o', color='#e74c3c', ms=6, mec='white', mew=0.6, ls='none', zorder=4)
anim.ajouter(courbe, ions)
c_f, c_sc, c_g, c_i = Calque(anim, ax_f), Calque(anim, ax_sc), Calque(anim, ax_g), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.36, 0.04, 0.13, 0.12]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, ['acide chlorhydrique', 'soude (base)'], active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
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

sl_c = curseur([0.56, 0.13, 0.11, 0.022], 'log C₁ (mol/L)', -6, 0, -1, 0.1, '#e74c3c')
sl_F = curseur([0.56, 0.08, 0.11, 0.022], 'log F', 0, 4, 1, 0.1, '#3498db')

etat = {'t': 0.0, 'uv': rng.uniform(0.02, 0.98, N_IONS), 'ux': rng.uniform(-0.9, 0.9, N_IONS)}

def acide():
    return radio.value_selected.startswith('acide')

def rafraichir(v=None):
    C1 = 10 ** sl_c.val
    courbe.set_data(FF, ph(C1 / FF, acide()))
    courbe.set_color('#e74c3c' if acide() else '#3498db')
    ions.set_color('#e74c3c' if acide() else '#3498db')
    etat['t'] = 0.0
    anim.tout_redessiner()

radio.on_clicked(rafraichir)
sl_c.on_changed(rafraichir)
sl_F.on_changed(rafraichir)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    ac = acide()
    C1 = 10 ** sl_c.val
    F = 10 ** sl_F.val
    V1 = V2 / F
    etat['t'] = (etat['t'] + dt) % CYCLE
    t = etat['t']
    f = np.clip((t - 1.5) / 6.0, 0, 1)                        # avancement du remplissage
    V = V1 * (V2 / V1) ** f                                   # progression régulière sur une échelle log
    C = C1 * V1 / V
    p = ph(C, ac)
    remplit = 0 < f < 1

    # ions : répartis uniformément dans le volume de liquide (agitation lente)
    etat['uv'] = np.clip(etat['uv'] + rng.normal(0, 0.01, N_IONS), 0.01, 0.99)
    etat['ux'] = np.clip(etat['ux'] + rng.normal(0, 0.02, N_IONS), -0.9, 0.9)
    vl = V / V2 * V_JAUGE
    yi = np.interp(etat['uv'] * vl, VOL_, Y_)
    xi = etat['ux'] * np.interp(yi, Y_, W_)
    ions.set_data(xi, yi)

    # --- Fiole jaugée
    h = niveau(V)
    m = Y_ <= h
    yl = Y_[m]
    wl = W_[m]
    c_f.debut()
    if len(yl) > 1:
        c_f.polygone(np.column_stack([np.r_[-wl, wl[::-1]], np.r_[yl, yl[::-1]]]),
                     facecolor=cm(np.clip(p / 14, 0, 1) * 0.9 + 0.05), alpha=0.35, edgecolor='none')
    c_f.ligne(-W_, Y_, '-', color='#d5dbdb', lw=2)
    c_f.ligne(W_, Y_, '-', color='#d5dbdb', lw=2)
    c_f.ligne([-0.30, 0.30], [0, 0], '-', color='#d5dbdb', lw=2)
    c_f.ligne([-0.08, 0.08], [Y_JAUGE, Y_JAUGE], '-', color='white', lw=1.5)
    c_f.texte(0.09, Y_JAUGE, " trait de jauge 100 mL", color='#ccc', fontsize=8.5, va='center')
    if remplit:
        c_f.ligne([0.0, 0.0], [1.08, h], '-', color='#85c1e9', lw=3, alpha=0.8)
        c_f.texte(0.03, 1.07, "eau distillée", color='#85c1e9', fontsize=9, va='top')
    # pH-mètre
    c_f.rectangle(-0.57, 0.90, 0.36, 0.17, facecolor='#17202a', edgecolor='#aab7b8', lw=1.5)
    c_f.texte(-0.39, 1.035, "pH-mètre", color='#aab7b8', fontsize=8.5, ha='center', va='top')
    c_f.texte(-0.39, 0.925, fmt(p, 2), color='#2ecc71', fontsize=16, ha='center', va='bottom', fontweight='bold')
    c_f.texte(0, -0.06, f"V = {fmt(V, 2 if V < 10 else 1)} mL", color='white', fontsize=11, ha='center',
              fontweight='bold')
    c_f.texte(-0.57, 0.5, "points :\nions " + ("H₃O⁺" if ac else "HO⁻") + "\napportés", color='#e74c3c' if ac else
              '#3498db', fontsize=8.5, va='center')
    c_f.fin()

    # --- Échelle de pH
    c_sc.debut()
    c_sc.ligne([p], [0.5], marker='v', color='white', ms=14, mec='#17202a', ls='none')
    c_sc.fin()

    # --- Graphe
    c_g.debut()
    c_g.hligne(7, color='#aaa', lw=1, ls=':')
    c_g.vligne(F, color='#f1c40f', lw=1, ls='--')
    c_g.ligne([V / V1], [p], 'o', color='white', ms=9)
    c_g.texte(1.2, 7.3, "pH = 7 : limite", color='#aaa', fontsize=8.5)
    c_g.texte(F * 1.1, 13.2, f"F = {fmt(F, 0) if F >= 10 else fmt(F, 1)}", color='#f1c40f', fontsize=9)
    c_g.fin()

    # --- Panneau
    h0 = 10 ** -p
    p1 = ph(C1, ac)
    p2 = ph(C1 / F, ac)
    c_i.debut()
    T = ax_i.transAxes
    lignes = [
        ("Le pH", '#f1c40f', 11, 'bold', False),
        (r"$\mathrm{pH} = -\log\,[\mathrm{H_3O^+}] \qquad [\mathrm{H_3O^+}] = 10^{-\mathrm{pH}}$", 'white', 13,
         'normal', True),
        (r"$[\mathrm{H_3O^+}] = 10^{-%s} = %s\ \mathrm{mol/L}$" % (fmt(p, 2), sci(h0, maths=True)),
         '#e74c3c', 12, 'normal', True),
        ("acide" if p < 6.95 else "neutre" if p <= 7.05 else "basique", '#ccc', 10, 'bold', False),
        ("", None, 0, '', False),
        ("La dilution", '#f1c40f', 11, 'bold', False),
        (r"$C_1\,V_1 = C_2\,V_2 \qquad F = \dfrac{C_1}{C_2} = \dfrac{V_2}{V_1}$", 'white', 13, 'normal', True),
        (f"C₁ = {sci(C1)} mol/L   F = {fmt(F, 0) if F >= 10 else fmt(F, 1)}", '#ccc', 10, 'normal', False),
        (f"on prélève V₁ = V₂ / F = {fmt(V1, 2)} mL, on complète à 100 mL", '#ccc', 10, 'normal', False),
        (f"C₂ = {sci(C1 / F)} mol/L", '#ccc', 10, 'normal', False),
        (f"pH : {fmt(p1, 2)} → {fmt(p2, 2)}", '#2ecc71', 12, 'bold', False),
        ("", None, 0, '', False),
        ("Diluer 10 fois : le pH d'un acide augmente de 1," if ac else
         "Diluer 10 fois : le pH d'une base diminue de 1,", '#ccc', 9.5, 'normal', False),
        ("mais il se rapproche de 7 sans jamais le dépasser :", '#ccc', 9.5, 'normal', False),
        ("l'eau apporte elle-même des ions H₃O⁺ et HO⁻.", '#ccc', 9.5, 'normal', False),
        ("La quantité d'ions apportés ne change pas.", '#ccc', 9.5, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.08 if maths else 0.046
    c_i.fin()

# ============================================================
# LANCEMENT
# ============================================================

rafraichir()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(base=False, logc=-1.0, logF=1.0):
    if acide() == base:
        radio.set_active(1 if base else 0)
    for s, v in ((sl_c, logc), (sl_F, logF)):
        if s.val != v:
            s.set_val(v)

ETAPES = [
    dict(titre="1. La définition du pH",
         texte="Le pH mesure la concentration en ions oxonium H₃O⁺. Une solution d'acide chlorhydrique à "
               "0,1 mol/L a un pH de 1.",
         eq=r"$\mathrm{pH} = -\log\,[\mathrm{H_3O^+}] = -\log(10^{-1}) = 1$",
         action=lambda: regler(logF=0.0), cible=lambda: (ax_f, -0.39, 0.96), duree=12),
    dict(titre="2. Retrouver la concentration",
         texte="On inverse le logarithme : la concentration en ions H₃O⁺ est 10 puissance moins le pH. Pour un pH "
               "de 2,5 : [H₃O⁺] = 3,2 × 10⁻³ mol/L.",
         eq=r"$[\mathrm{H_3O^+}] = 10^{-\mathrm{pH}} = 10^{-2{,}5} \approx 3{,}2 \times 10^{-3}\ \mathrm{mol/L}$",
         cible=lambda: (ax_i, 0.5, 0.86, 'axes'), duree=12),
    dict(titre="3. L'échelle de pH",
         texte="À 25 °C, une solution est acide si pH < 7, neutre si pH = 7 et basique si pH > 7. Le citron est "
               "acide, l'eau de Javel très basique.",
         eq=r"$\mathrm{pH} < 7 : \mathrm{acide} \qquad \mathrm{pH} > 7 : \mathrm{basique}$",
         cible=lambda: (ax_sc, 7, 0.5), duree=11),
    dict(titre="4. Le protocole de dilution",
         texte="Pour diluer 10 fois, on prélève 10 mL de solution mère à la pipette jaugée, on les verse dans une "
               "fiole de 100 mL et on complète avec de l'eau distillée jusqu'au trait de jauge.",
         eq=r"$C_1\,V_1 = C_2\,V_2 \qquad V_1 = \dfrac{V_2}{F} = \dfrac{100}{10} = 10\ \mathrm{mL}$",
         action=lambda: regler(), cible=lambda: (ax_f, 0, 0.35), duree=14),
    dict(titre="5. La quantité d'ions se conserve",
         texte="Les ions H₃O⁺ prélevés se répartissent dans un volume 10 fois plus grand : leur nombre ne change "
               "pas, mais leur concentration est divisée par 10.",
         eq=r"$C_2 = \dfrac{C_1}{F} = 10^{-2}\ \mathrm{mol/L} \Rightarrow \mathrm{pH} = 2$",
         cible=lambda: (ax_g, 10, 2), duree=12),
    dict(titre="6. Diluer davantage",
         texte="Chaque dilution par 10 augmente le pH d'une unité : diluée 1 000 fois, la solution de pH 1 passe à "
               "pH 4.",
         eq=r"$F = 10^3 \Rightarrow \mathrm{pH} = 1 + 3 = 4$",
         action=lambda: regler(logF=3.0), cible=lambda: (ax_g, 1000, 4), duree=12),
    dict(titre="7. On ne dépasse jamais 7",
         texte="Une solution très diluée tend vers le pH de l'eau pure : l'eau apporte elle-même des ions H₃O⁺. Un "
               "acide dilué ne devient jamais basique.",
         eq=r"$\mathrm{pH} \rightarrow 7$",
         action=lambda: regler(logc=-5.0, logF=3.0), cible=lambda: (ax_g, 1000, 7), duree=12),
    dict(titre="8. Et pour une base ?",
         texte="Pour une solution de soude, la dilution fait diminuer le pH : diluée 100 fois, une solution de "
               "pH 12 passe à pH 10.",
         eq=r"$\mathrm{pH} : 12 \rightarrow 10$",
         action=lambda: regler(base=True, logc=-2.0, logF=2.0), cible=lambda: (ax_g, 100, 10), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Calculez [H₃O⁺] pour une solution de pH 2,5.
# 2. On dilue 10 fois une solution de pH 1 : quel est le nouveau pH ?
# 3. Quel volume prélever pour diluer 100 fois dans une fiole de 100 mL ?
# 4. Pourquoi une solution acide diluée ne devient-elle jamais basique ?
