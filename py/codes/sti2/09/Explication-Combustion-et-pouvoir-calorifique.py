# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Combustion complète — réactif limitant et pouvoir calorifique
# Niveau : Terminale STI2D (Chap. 9 : combustion)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - Combustion complète d'un composé organique : seuls produits CO₂ et H₂O
#   (sinon combustion incomplète : CO, gaz toxique)
# - Réactif limitant : le plus petit rapport n₀ / coefficient
# - Bilan : n_cons(combustible)/a = n_cons(O₂)/b = n_formée(CO₂)/c = n_formée(H₂O)/d
# - Énergie libérée :  Q_PCI = m_consommée × PCI
#                      Q_PCS = m_consommée × PCI + m_eau × L_liquéfaction
# ============================================================

import time
from fractions import Fraction
from math import lcm
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

L_LIQ = 2.26e6
COMBUSTIBLES = {   # nom : (formule mathtext, C, H, O, M en g/mol, PCI en MJ/kg)
    'méthane': (r'CH_4', 1, 4, 0, 16, 50.0),
    'propane': (r'C_3H_8', 3, 8, 0, 44, 46.3),
    'butane': (r'C_4H_{10}', 4, 10, 0, 58, 45.8),
    'heptane': (r'C_7H_{16}', 7, 16, 0, 100, 44.6),
    'éthanol': (r'C_2H_6O', 2, 6, 1, 46, 26.8),
}
CYCLE = 10.0
NMAX = 70
rng = np.random.default_rng(9)

def fmt(v, n=2):
    return f"{v:,.{n}f}".replace(',', ' ').replace('.', ',')

def coefficients(x, y, z):
    """Coefficients entiers a, b, c, d de : a CxHyOz + b O2 → c CO2 + d H2O."""
    b = Fraction(x) + Fraction(y, 4) - Fraction(z, 2)
    fr = [Fraction(1), b, Fraction(x), Fraction(y, 2)]
    m = lcm(*[f.denominator for f in fr])
    return [int(f * m) for f in fr]

def coef(k):
    return '' if k == 1 else str(k)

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
titre = fig.suptitle("Combustion complète : réactif limitant et énergie libérée", fontsize=13, fontweight='bold',
                     color='white')
anim = Animateur(fig)

ax_m = fig.add_axes([0.03, 0.36, 0.34, 0.56])
ax_b = fig.add_axes([0.41, 0.36, 0.27, 0.56])
ax_q = fig.add_axes([0.03, 0.08, 0.34, 0.20])
ax_i = fig.add_axes([0.71, 0.05, 0.28, 0.87])
for a in (ax_m, ax_b, ax_q, ax_i):
    a.set_facecolor('#0d0d20'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_xlim(0, 1); a.set_ylim(0, 1)
ax_m.set_title("dans la chambre de combustion (1 point ≈ même quantité de matière)", fontsize=9.5, color='white', pad=4)
ax_b.set_title("quantités de matière (mol)", fontsize=10, color='white', pad=4)
ax_q.set_title("énergie libérée", fontsize=10, color='white', pad=4)
ESP = [('comb', '#bdc3c7', 9), ('O2', '#e74c3c', 7), ('CO2', '#566573', 8), ('H2O', '#3498db', 6)]
POS = {k: np.column_stack([rng.uniform(0.05, 0.95, NMAX), rng.uniform(0.2, 0.92, NMAX)]) for k, _, _ in ESP}
arts = {}
for k, col, ms in ESP:
    arts[k], = ax_m.plot([], [], 'o', color=col, ms=ms, mec='white', mew=0.5, ls='none')
anim.ajouter(*arts.values())
c_m, c_b, c_q, c_i = Calque(anim, ax_m), Calque(anim, ax_b), Calque(anim, ax_q), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.41, 0.05, 0.11, 0.24]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
ax_r.set_title('combustible', fontsize=9, color='white', pad=2)
radio = sans_blit(RadioButtons, ax_r, list(COMBUSTIBLES), active=2, activecolor='#f1c40f')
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

sl_n = curseur([0.59, 0.22, 0.09, 0.022], 'n₀ comb. (mol)', 0.5, 10, 3, 0.5, '#bdc3c7')
sl_o = curseur([0.59, 0.17, 0.09, 0.022], 'n₀(O₂) (mol)', 1, 40, 7, 0.5, '#e74c3c')
ax_bt = fig.add_axes([0.55, 0.06, 0.13, 0.05])
b_re = sans_blit(Button, ax_bt, 'rallumer', color='#2c3e50', hovercolor='#34495e')
b_re.label.set_color('white'); b_re.label.set_fontsize(9)

etat = {'t': 0.0}

def rallumer(*a):
    etat['t'] = 0.0

radio.on_clicked(rallumer)
b_re.on_clicked(rallumer)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    nom = radio.value_selected
    form, x, y, z, M, PCI = COMBUSTIBLES[nom]
    a, b, cc, d = coefficients(x, y, z)
    n0, o0 = sl_n.val, sl_o.val
    xmax = min(n0 / a, o0 / b)
    limitant = 'comb' if n0 / a < o0 / b else ('O2' if o0 / b < n0 / a else 'les deux')
    etat['t'] = (etat['t'] + dt) % CYCLE
    t = etat['t']
    f = np.clip((t - 1.0) / 6.0, 0, 1)
    xi = f * xmax
    n = {'comb': n0 - a * xi, 'O2': o0 - b * xi, 'CO2': cc * xi, 'H2O': d * xi}
    nfin = {'comb': n0 - a * xmax, 'O2': o0 - b * xmax, 'CO2': cc * xmax, 'H2O': d * xmax}
    ech = 45 / (n0 + o0)
    for k, _, _ in ESP:
        N = min(int(round(n[k] * ech)), NMAX)
        P = POS[k].copy()
        P += rng.normal(0, 0.003, P.shape)
        POS[k][:] = np.clip(P, 0.03, 0.97)
        xs = np.where(np.arange(NMAX) < N, POS[k][:, 0], np.nan)
        arts[k].set_data(xs, POS[k][:, 1])
    m_cons = a * xi * M / 1000          # kg
    m_eau = d * xi * 18 / 1000
    Qpci = m_cons * PCI * 1e6
    Qpcs = Qpci + m_eau * L_LIQ
    Qpcs_max = (a * xmax * M / 1000) * PCI * 1e6 + d * xmax * 18 / 1000 * L_LIQ

    # --- Chambre : flamme pendant la réaction
    c_m.debut()
    if 0 < f < 1:
        for dx, hf in ((0.42, 0.10), (0.5, 0.14), (0.58, 0.09)):
            c_m.polygone(np.array([(dx - 0.05, 0.14), (dx + 0.05, 0.14), (dx, 0.14 + hf * (1 + 0.2 * np.sin(9 * t)))]),
                         facecolor='#f39c12', edgecolor='#e74c3c', lw=1, alpha=0.9)
    for j, (k, col, _) in enumerate(ESP):
        lab = {'comb': nom, 'O2': 'O₂', 'CO2': 'CO₂', 'H2O': 'H₂O'}[k]
        c_m.ligne([0.05 + 0.24 * j], [0.08], 'o', color=col, ms=8, mec='white', mew=0.5)
        c_m.texte(0.08 + 0.24 * j, 0.08, lab, color=col, fontsize=9, va='center')
    c_m.texte(0.5, 0.97, "réaction terminée" if f >= 1 else ("combustion en cours…" if f > 0 else "allumage…"),
              color='#f1c40f', fontsize=10, ha='center', va='top', fontweight='bold')
    c_m.fin()

    # --- Barres des quantités
    vmax = max(n0, o0, cc * xmax, d * xmax)
    c_b.debut()
    noms = [(r'$\mathrm{%s}$' % form, 'comb'), ('O₂', 'O2'), ('CO₂', 'CO2'), ('H₂O', 'H2O')]
    for j, (lab, k) in enumerate(noms):
        col = ESP[j][1]
        xb = 0.06 + 0.235 * j
        h = 0.72 * n[k] / vmax
        c_b.rectangle(xb, 0.12, 0.16, h, facecolor=col, alpha=0.85)
        if k in ('comb', 'O2'):
            h0 = 0.12 + 0.72 * (n0 if k == 'comb' else o0) / vmax
            c_b.ligne([xb, xb, xb + 0.16, xb + 0.16], [0.12, h0, h0, 0.12], '--', color=col, lw=1)
        c_b.texte(xb + 0.08, 0.06, lab, color=col, fontsize=10, ha='center', va='center', fontweight='bold')
        c_b.texte(xb + 0.08, 0.14 + h, fmt(n[k], 2), color='white', fontsize=9, ha='center')
        if k == limitant or (limitant == 'les deux' and k in ('comb', 'O2')):
            c_b.texte(xb + 0.08, 0.89, "limitant", color='#f1c40f', fontsize=9, ha='center', fontweight='bold')
    c_b.texte(0.5, 0.99, f"avancement x = {fmt(xi, 2)} mol", color='white', fontsize=9.5, ha='center', va='top')
    c_b.fin()

    # --- Énergie
    c_q.debut()
    L = 0.9 * Qpci / max(Qpcs_max, 1)
    c_q.rectangle(0.05, 0.55, L, 0.22, facecolor='#e67e22')
    c_q.rectangle(0.05, 0.18, 0.9 * Qpcs / max(Qpcs_max, 1), 0.22, facecolor='#c0392b')
    c_q.texte(0.06, 0.66, f"Q_PCI = {fmt(Qpci / 1e6, 1)} MJ", color='white', fontsize=10, va='center',
              fontweight='bold')
    c_q.texte(0.06, 0.29, f"Q_PCS = {fmt(Qpcs / 1e6, 1)} MJ (eau liquéfiée)", color='white', fontsize=10,
              va='center', fontweight='bold')
    c_q.fin()

    # --- Panneau
    eq = r"$\mathrm{%s%s + %sO_2 \rightarrow %sCO_2 + %sH_2O}$" % (coef(a), form, coef(b), coef(cc), coef(d))
    c_i.debut()
    T = ax_i.transAxes
    lignes = [
        ("Combustion complète du " + nom if nom[0] not in 'éa' else "Combustion complète de l'" + nom, '#f1c40f',
         11, 'bold', False),
        (eq, 'white', 13, 'normal', True),
        ("", None, 0, '', False),
        ("Réactif limitant", '#f1c40f', 11, 'bold', False),
        (r"$\dfrac{n_0(\mathrm{%s})}{%d} = %s \qquad \dfrac{n_0(\mathrm{O_2})}{%d} = %s$" % (
            form, a, fmt(n0 / a, 2), b, fmt(o0 / b, 2)), 'white', 13, 'normal', True),
        (("réactif limitant : " + {'comb': nom, 'O2': 'dioxygène O₂', 'les deux': 'mélange stœchiométrique'}[
            limitant]) + f"   x_max = {fmt(xmax, 2)} mol", '#2ecc71', 10, 'bold', False),
        (f"état final : {nom} {fmt(nfin['comb'], 2)} mol ; O₂ {fmt(nfin['O2'], 2)} mol", '#ccc', 9.5, 'normal',
         False),
        (f"CO₂ formé {fmt(nfin['CO2'], 2)} mol ; H₂O formée {fmt(nfin['H2O'], 2)} mol", '#ccc', 9.5, 'normal',
         False),
        ("", None, 0, '', False),
        ("Énergie libérée", '#f1c40f', 11, 'bold', False),
        (r"$Q_{PCI} = m_{consommée} \times \mathrm{PCI}$", 'white', 12, 'normal', True),
        (f"m = n × M = {fmt(a * xi, 2)} × {M} = {fmt(1000 * m_cons, 0)} g   PCI = {fmt(PCI, 1)} MJ/kg", '#e67e22', 9.5,
         'normal', False),
        (r"$Q_{PCS} = Q_{PCI} + m_{eau} \times L_{liq}$", 'white', 12, 'normal', True),
        (f"m_eau = {fmt(1000 * m_eau, 0)} g ; L_liq = 2,26 MJ/kg", '#c0392b', 9.5, 'normal', False),
    ]
    if limitant == 'O2':
        lignes += [("", None, 0, '', False),
                   ("Manque de dioxygène : en réalité, la combustion", '#e74c3c', 9.5, 'bold', False),
                   ("devient incomplète et produit du CO, très toxique.", '#e74c3c', 9.5, 'bold', False)]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.085 if maths else 0.046
    c_i.fin()

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(comb=2, n=3.0, o=19.5):
    if list(COMBUSTIBLES).index(radio.value_selected) != comb:
        radio.set_active(comb)
    for s, v in ((sl_n, n), (sl_o, o)):
        if s.val != v:
            s.set_val(v)
    rallumer()

ETAPES = [
    dict(titre="1. La combustion complète",
         texte="Un combustible brûle avec le dioxygène de l'air (le comburant). La combustion est complète si les "
               "seuls produits sont le dioxyde de carbone et l'eau.",
         eq=r"$\mathrm{combustible + O_2 \rightarrow CO_2 + H_2O}$",
         action=lambda: regler(), cible=lambda: (ax_m, 0.5, 0.2), duree=12),
    dict(titre="2. Ajuster l'équation",
         texte="On conserve les atomes : 4 atomes de carbone donnent 4 CO₂, 10 atomes d'hydrogène donnent 5 H₂O, "
               "puis on compte les atomes d'oxygène. On multiplie par 2 pour avoir des nombres entiers.",
         eq=r"$\mathrm{2C_4H_{10} + 13O_2 \rightarrow 8CO_2 + 10H_2O}$",
         cible=lambda: (ax_i, 0.45, 0.88, 'axes'), duree=13),
    dict(titre="3. Le réactif limitant",
         texte="Avec 3 mol de butane et seulement 7 mol de dioxygène, on compare les rapports n₀/coefficient : le "
               "plus petit désigne le réactif limitant.",
         eq=r"$\dfrac{3}{2} = 1{,}5 \ > \ \dfrac{7}{13} = 0{,}54 \Rightarrow \mathrm{O_2\ limitant}$",
         action=lambda: regler(o=7.0), cible=lambda: (ax_i, 0.5, 0.70, 'axes'), duree=13),
    dict(titre="4. Le bilan de matière",
         texte="Les quantités consommées et formées sont proportionnelles aux coefficients : le butane est en excès, "
               "il en reste à la fin.",
         eq=r"$\dfrac{n_{cons}(\mathrm{C_4H_{10}})}{2} = \dfrac{n_{cons}(\mathrm{O_2})}{13} = \dfrac{n_{f}(\mathrm{CO_2})}{8} = \dfrac{n_{f}(\mathrm{H_2O})}{10}$",
         cible=lambda: (ax_b, 0.5, 0.5, 'axes'), duree=13),
    dict(titre="5. Attention au manque d'air",
         texte="Quand le dioxygène manque, la combustion réelle devient incomplète : il se forme du monoxyde de "
               "carbone, gaz incolore, inodore et mortel.",
         eq=r"$\mathrm{CO} : \mathrm{toxique}$",
         cible=lambda: (ax_i, 0.5, 0.20, 'axes'), duree=11),
    dict(titre="6. L'énergie libérée : le PCI",
         texte="Avec assez de dioxygène, les 3 mol de butane brûlent entièrement. Leur masse est m = n × M = 174 g. "
               "Le pouvoir calorifique donne l'énergie libérée par kilogramme.",
         eq=r"$Q_{PCI} = m \times \mathrm{PCI} = 0{,}174 \times 45{,}8 = 7{,}97\ \mathrm{MJ}$",
         action=lambda: regler(), cible=lambda: (ax_q, 0.3, 0.66, 'axes'), duree=14),
    dict(titre="7. Le PCS : récupérer la chaleur de l'eau",
         texte="Si l'on liquéfie la vapeur d'eau des fumées (chaudière à condensation), on récupère en plus son "
               "énergie de liquéfaction : 15 mol d'eau, soit 270 g.",
         eq=r"$Q_{PCS} = 7{,}97 + 0{,}270 \times 2{,}26 = 8{,}58\ \mathrm{MJ}$",
         cible=lambda: (ax_q, 0.4, 0.29, 'axes'), duree=13),
    dict(titre="8. Comparer les combustibles",
         texte="L'éthanol contient déjà de l'oxygène : il demande moins de dioxygène, mais son pouvoir calorifique "
               "est presque deux fois plus faible que celui du butane.",
         eq=r"$\mathrm{C_2H_6O + 3O_2 \rightarrow 2CO_2 + 3H_2O} \qquad \mathrm{PCI} = 26{,}8\ \mathrm{MJ/kg}$",
         action=lambda: regler(comb=4, o=9.0), cible=lambda: (ax_i, 0.5, 0.35, 'axes'), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Équilibrez la combustion complète du butane, de l'heptane et de l'éthanol.
# 2. 3 mol de butane et 7 mol de O₂ : quel est le réactif limitant ?
# 3. Quelle quantité de O₂ faut-il pour brûler entièrement 3 mol de butane ?
# 4. Pourquoi le PCS est-il supérieur au PCI ?
