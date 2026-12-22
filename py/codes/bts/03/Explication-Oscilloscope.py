# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : L'oscilloscope — grandeurs caractéristiques d'un signal
# Niveau : BTS CIEL (C3 : signaux temporels)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Un oscilloscope virtuel à deux voies :
#   - voie 1 : signal sinusoïdal, carré, rectangulaire ou triangulaire
#     (amplitude U_m, composante continue, fréquence f, rapport cyclique r) ;
#   - voie 2 : signal sinusoïdal de même fréquence, déphasé de φ.
# On règle les calibres (V/div, s/div), le couplage DC/AC, et on lit :
#   T, f = 1/T, ω = 2πf, U_max, U_min, U_cc, ⟨u⟩, U_m, r = T_H/T,
#   Δt et Δφ = 2π Δt / T.
# Notations du cours : u(t) = U_m × cos(2π f t + φ).
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

V_DIV = [0.1, 0.2, 0.5, 1.0, 2.0, 5.0]                                  # V/div
S_DIV = [10e-6, 20e-6, 50e-6, 100e-6, 200e-6, 500e-6, 1e-3, 2e-3, 5e-3, 10e-3, 20e-3]   # s/div
F_LIST = [10, 20, 50, 100, 200, 250, 500, 1000, 2000, 2500, 5000, 10000]   # Hz
FORMES = ['sinusoïdal', 'carré', 'rectangulaire', 'triangulaire']
C1, C2 = '#f1c40f', '#00d2ff'
NX = 600

def fmt_t(s):
    if s >= 1e-3:
        return f"{s * 1e3:.3g} ms".replace('.', ',')
    return f"{s * 1e6:.3g} µs".replace('.', ',')

def fmt_f(f):
    return (f"{f / 1e3:.3g} kHz" if f >= 1e3 else f"{f:.3g} Hz").replace('.', ',')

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
fig.patch.set_facecolor('#1b1f24')
titre = fig.suptitle("L'oscilloscope : lire les grandeurs caractéristiques d'un signal", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

# Façade de l'appareil
fig.patches.append(mpl.patches.FancyBboxPatch((0.015, 0.20), 0.60, 0.73, transform=fig.transFigure,
                                              boxstyle='round,pad=0.005,rounding_size=0.015',
                                              facecolor='#2c3e50', edgecolor='#566573', lw=2,
                                              zorder=-5))
ax_e = fig.add_axes([0.03, 0.24, 0.50, 0.66])
ax_e.set_facecolor('#03140c')
ax_e.set_xlim(0, 10); ax_e.set_ylim(-4, 4)
ax_e.set_xticks([]); ax_e.set_yticks([])
for sp in ax_e.spines.values(): sp.set_edgecolor('#1e8449'); sp.set_linewidth(2)
for k in range(1, 10):
    ax_e.axvline(k, color='#145a32', lw=0.8 if k != 5 else 1.2, zorder=0)
for k in range(-3, 4):
    ax_e.axhline(k, color='#145a32', lw=0.8 if k != 0 else 1.2, zorder=0)
for k in np.arange(0, 10.01, 0.2):
    ax_e.plot([k, k], [-0.08, 0.08], color='#196f3d', lw=0.8, zorder=0)
for k in np.arange(-4, 4.01, 0.2):
    ax_e.plot([4.92, 5.08], [k, k], color='#196f3d', lw=0.8, zorder=0)

halo1, = ax_e.plot([], [], color=C1, lw=6, alpha=0.12, zorder=2)
trace1, = ax_e.plot([], [], color=C1, lw=1.6, zorder=3)
halo2, = ax_e.plot([], [], color=C2, lw=6, alpha=0.12, zorder=2)
trace2, = ax_e.plot([], [], color=C2, lw=1.6, zorder=3)
spot, = ax_e.plot([], [], 'o', color='white', ms=5, zorder=5)
anim.ajouter(halo1, trace1, halo2, trace2, spot)
c_e = Calque(anim, ax_e)

ax_i = fig.add_axes([0.64, 0.05, 0.35, 0.88])
ax_i.set_facecolor('#11151a'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
c_i = Calque(anim, ax_i)

# ============================================================
# WIDGETS (boutons de la façade)
# ============================================================

def curseur(rect, nom, vmin, vmax, v0, pas, col):
    a = fig.add_axes(rect)
    a.set_facecolor('#1b1f24')
    s = Slider(a, nom, vmin, vmax, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.label.set_fontsize(8.5)
    s.valtext.set_visible(False)
    anim.curseur(s)
    return s

ax_r = fig.add_axes([0.54, 0.62, 0.07, 0.28])
ax_r.set_facecolor('#2c3e50')
for sp in ax_r.spines.values(): sp.set_edgecolor('#566573')
radio = sans_blit(RadioButtons, ax_r, FORMES, active=0, activecolor=C1)
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(7.5)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': C1})
except AttributeError:
    pass
sl_vdiv = curseur([0.54, 0.53, 0.045, 0.02], '', 0, len(V_DIV) - 1, 3, 1, C1)
sl_sdiv = curseur([0.54, 0.47, 0.045, 0.02], '', 0, len(S_DIV) - 1, 6, 1, '#bbb')
boutons = {}
for k, (cle, txt) in enumerate([('auto', 'AUTOSET'), ('couplage', 'Couplage : DC'),
                                ('voie2', 'Voie 2 : oui'), ('mesures', 'Repères : oui')]):
    axb = fig.add_axes([0.54, 0.40 - 0.045 * k, 0.07, 0.037])
    b = sans_blit(Button, axb, txt, color='#34495e', hovercolor='#34495e')
    b.label.set_color('white'); b.label.set_fontsize(7.5)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)
sl_um = curseur([0.07, 0.15, 0.17, 0.022], 'U_m (V)', 0.1, 5.0, 2.0, 0.1, C1)
sl_off = curseur([0.07, 0.105, 0.17, 0.022], 'continue (V)', -3.0, 3.0, 0.0, 0.1, C1)
sl_f = curseur([0.07, 0.06, 0.17, 0.022], 'fréquence f', 0, len(F_LIST) - 1, 6, 1, '#bbb')
sl_r = curseur([0.35, 0.15, 0.17, 0.022], 'r', 0.05, 0.95, 0.4, 0.05, C1)
sl_phi = curseur([0.35, 0.105, 0.17, 0.022], 'φ voie 2 (°)', -180, 180, -90, 5, C2)
sl_u2 = curseur([0.35, 0.06, 0.17, 0.022], 'U_m2 (V)', 0.1, 5.0, 1.5, 0.1, C2)
# valeurs lisibles à droite des curseurs
etiquettes = {}
for nom, sl in (('um', sl_um), ('off', sl_off), ('f', sl_f), ('r', sl_r), ('phi', sl_phi),
                ('u2', sl_u2), ('vdiv', sl_vdiv), ('sdiv', sl_sdiv)):
    bb = sl.ax.get_position()
    etiquettes[nom] = fig.text(bb.x1 + 0.005, bb.y0 + bb.height / 2, '', color='white',
                               fontsize=8.5, va='center')
    anim.ajouter(etiquettes[nom], lent=True)

etat = {'forme': 'sinusoïdal', 'ac': False, 'voie2': True, 'mesures': True, 'balayage': 0.0}

# ============================================================
# SIGNAUX
# ============================================================

def signal1(t):
    f, um, off, r = F_LIST[int(sl_f.val)], sl_um.val, sl_off.val, sl_r.val
    ph = np.mod(f * t, 1.0)
    if etat['forme'] == 'sinusoïdal':
        u = um * np.cos(2 * np.pi * f * t)
    elif etat['forme'] in ('carré', 'rectangulaire'):
        rr = 0.5 if etat['forme'] == 'carré' else r
        u = np.where(ph < rr, um, -um)
    else:
        u = um * (1 - 4 * np.abs(ph - 0.5))
    return u + off

def moyenne1():
    off, um = sl_off.val, sl_um.val
    if etat['forme'] == 'rectangulaire':
        return off + um * (2 * sl_r.val - 1)
    return off

def signal2(t):
    f = F_LIST[int(sl_f.val)]
    return sl_u2.val * np.cos(2 * np.pi * f * t + np.radians(sl_phi.val))

def autoset(event=None):
    f = F_LIST[int(sl_f.val)]
    T = 1 / f
    i = min(range(len(S_DIV)), key=lambda k: abs(10 * S_DIV[k] / T - 2.5))
    sl_sdiv.set_val(i)
    amp = max(abs(sl_um.val) + (0 if etat['ac'] else abs(sl_off.val)), sl_u2.val)
    ok = [k for k, v in enumerate(V_DIV) if amp / v <= 3.6]
    sl_vdiv.set_val(ok[0] if ok else len(V_DIV) - 1)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    vd, sd = V_DIV[int(sl_vdiv.val)], S_DIV[int(sl_sdiv.val)]
    f = F_LIST[int(sl_f.val)]
    T = 1 / f
    etat['balayage'] = (etat['balayage'] + dt / 0.8) % 1.15          # le spot balaie l'écran
    xb = min(etat['balayage'], 1.0) * 10
    t = np.linspace(0, 10 * sd, NX)
    x = np.linspace(0, 10, NX)
    moy = moyenne1()
    u1 = signal1(t) - (moy if etat['ac'] else 0.0)
    y1 = np.clip(u1 / vd, -4.3, 4.3)
    trace1.set_data(x, y1); halo1.set_data(x[x <= xb], y1[x <= xb])
    if etat['voie2']:
        y2 = np.clip(signal2(t) / vd, -4.3, 4.3)
        trace2.set_data(x, y2); halo2.set_data(x[x <= xb], y2[x <= xb])
    else:
        trace2.set_data([], []); halo2.set_data([], [])
    k = min(int(xb / 10 * (NX - 1)), NX - 1)
    spot.set_data([x[k]], [y1[k]] if xb < 10 else [np.nan])

    um, off, r = sl_um.val, sl_off.val, sl_r.val
    umax = (um + off) - (moy if etat['ac'] else 0)
    umin = (-um + off) - (moy if etat['ac'] else 0)
    moy_aff = 0.0 if etat['ac'] else moy

    # --- Repères de mesure sur l'écran
    c = c_e
    c.debut()
    c.texte(0.1, 3.75, f"CH1 {fmt(vd, 1)} V/div", color=C1, fontsize=9, va='top', fontweight='bold')
    c.texte(9.9, 3.75, f"{fmt_t(sd)}/div", color='#ddd', fontsize=9, va='top', ha='right',
            fontweight='bold')
    if etat['voie2']:
        c.texte(0.1, 3.3, f"CH2 {fmt(vd, 1)} V/div", color=C2, fontsize=9, va='top', fontweight='bold')
    c.texte(-0.05, 0, '▶', color=C1, fontsize=10, ha='right', va='center', clip_on=False)
    if etat['mesures']:
        ndiv = T / sd
        if ndiv <= 9.5:
            x0 = 0.3
            c.fleche(x0, -3.4, x0 + ndiv, -3.4, style='<->', color='white', lw=1.4, taille=10)
            c.texte(x0 + ndiv / 2, -3.3, f"T = {fmt(ndiv, 1)} div × {fmt_t(sd)}/div = {fmt_t(T)}",
                    color='white', fontsize=8.5, ha='center', va='bottom',
                    bbox=dict(boxstyle='round,pad=0.2', fc='#03140c', ec='none', alpha=0.8))
        if abs(umax / vd) < 4 and abs(umin / vd) < 4:
            c.fleche(9.3, umin / vd, 9.3, umax / vd, style='<->', color=C1, lw=1.4, taille=10)
            c.texte(9.2, (umax + umin) / 2 / vd, f"U_cc\n{fmt((umax - umin) / vd, 1)} div", color=C1,
                    fontsize=8, ha='right', va='center',
                    bbox=dict(boxstyle='round,pad=0.2', fc='#03140c', ec='none', alpha=0.8))
        c.hligne(moy_aff / vd, color='#e74c3c', lw=1.2, ls='--')
        c.texte(5.1, moy_aff / vd + 0.12, '⟨u⟩', color='#e74c3c', fontsize=9)
        if etat['voie2'] and etat['forme'] == 'sinusoïdal' and T / sd <= 9.5:
            dt_ = -np.radians(sl_phi.val) / (2 * np.pi) * T           # décalage de la voie 2
            tm1 = T                                                     # maximum de la voie 1
            tm2 = np.mod(tm1 + dt_, T) + (T if np.mod(tm1 + dt_, T) < T / 2 else 0)
            tm2 = tm1 + ((dt_ + T / 2) % T - T / 2)
            if 0 < tm2 / sd < 10:
                c.vligne(tm1 / sd, color=C1, lw=0.8, ls=':')
                c.vligne(tm2 / sd, color=C2, lw=0.8, ls=':')
                c.fleche(tm1 / sd, 3.0, tm2 / sd, 3.0, style='<->', color=C2, lw=1.2, taille=9)
                c.texte((tm1 + tm2) / 2 / sd, 3.05, 'Δt', color=C2, fontsize=9, ha='center',
                        va='bottom')
    c.fin()

    # --- Valeurs des curseurs
    etiquettes['um'].set_text(f"{fmt(um, 1)} V")
    etiquettes['off'].set_text(f"{fmt(off, 1)} V")
    etiquettes['f'].set_text(fmt_f(f))
    etiquettes['r'].set_text(f"{fmt(r, 2)}" if etat['forme'] == 'rectangulaire' else '—')
    etiquettes['phi'].set_text(f"{sl_phi.val:.0f}°")
    etiquettes['u2'].set_text(f"{fmt(sl_u2.val, 1)} V")
    etiquettes['vdiv'].set_text(f"{fmt(vd, 1)} V/div")
    etiquettes['sdiv'].set_text(fmt_t(sd) + '/div')

    # --- Panneau des grandeurs
    c = c_i
    c.debut()
    Tr = ax_i.transAxes
    lignes = [
        ("Grandeurs temporelles", C1, 11, 'bold', False),
        (f"période T = {fmt_t(T)}      fréquence f = 1/T = {fmt_f(f)}", 'white', 10, 'normal', False),
        (f"pulsation ω = 2πf = {2 * np.pi * f:,.0f} rad/s".replace(',', ' '), 'white', 10, 'normal', False),
    ]
    if etat['forme'] == 'rectangulaire':
        lignes.append((f"rapport cyclique r = T_H / T = {fmt(r, 2)}   (T_H = {fmt_t(r * T)})", 'white',
                       10, 'normal', False))
    elif etat['forme'] == 'carré':
        lignes.append(("motif carré : rapport cyclique r = 0,50", 'white', 10, 'normal', False))
    lignes += [
        ("", None, 0, '', False),
        ("Grandeurs en tension (voie 1" + (", couplage AC)" if etat['ac'] else ", couplage DC)"), C1, 11,
         'bold', False),
        (f"U_max = {fmt(umax)} V     U_min = {fmt(umin)} V", 'white', 10, 'normal', False),
        (r"$U_{cc} = U_{max} - U_{min} = %s\ \mathrm{V}$" % fmt(umax - umin), 'white', 13, 'normal', True),
        (r"$\langle u \rangle = %s\ \mathrm{V} \qquad U_m = \dfrac{U_{cc}}{2} = %s\ \mathrm{V}$"
         % (fmt(moy_aff), fmt((umax - umin) / 2)), 'white', 13, 'normal', True),
        ("signal " + ("ALTERNATIF (⟨u⟩ = 0)" if abs(moy_aff) < 1e-9 else "NON alternatif (⟨u⟩ ≠ 0)"),
         '#2ecc71' if abs(moy_aff) < 1e-9 else '#e67e22', 10, 'bold', False),
    ]
    if etat['forme'] == 'sinusoïdal':
        lignes.append((r"$u_1(t) = %s\cos(2\pi \times %s\, t)%s$"
                       % (fmt(um, 1), f"{f:.4g}".replace('.', ','),
                          ('' if etat['ac'] or abs(off) < 1e-9 else (' %+.1f' % off).replace('.', ','))),
                       C1, 13, 'normal', True))
    if etat['voie2']:
        phi = sl_phi.val
        dtv = abs(phi) / 360 * T
        if abs(phi) < 1e-9:
            nat = "en phase"
        elif abs(abs(phi) - 180) < 1e-9:
            nat = "en opposition de phase"
        elif abs(abs(phi) - 90) < 1e-9:
            nat = ("en avance" if phi > 0 else "en retard") + " et en quadrature"
        else:
            nat = "en avance" if phi > 0 else "en retard"
        lignes += [
            ("", None, 0, '', False),
            ("Déphasage de la voie 2 par rapport à la voie 1", C2, 11, 'bold', False),
            (r"$\Delta\varphi = \dfrac{2\pi}{T} \times \Delta t \qquad \Delta t = %s$"
             % fmt_t(dtv).replace('µ', r'\mu '), 'white', 13, 'normal', True),
            (f"Δφ = {phi:+.0f}° = {np.radians(phi):+.2f} rad   →   voie 2 {nat}".replace('.', ','),
             C2, 10, 'bold', False),
            (r"$u_2(t) = %s\cos(2\pi f t %s)$" % (fmt(sl_u2.val, 1),
                                                  ('%+.2f' % np.radians(phi)).replace('.', ',')),
             C2, 13, 'normal', True),
        ]
    nb = 10 * sd / T
    lignes += [("", None, 0, '', False),
               (f"Écran : {fmt(nb, 1)} périodes affichées" +
                ("  — réglez s/div !" if nb < 1 or nb > 12 else ""),
                '#e74c3c' if nb < 1 or nb > 12 else '#888', 9.5, 'normal', False)]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.015
            continue
        c.texte(0.04, y, txt, transform=Tr, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.068 if maths else 0.042
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_forme(label):
    etat['forme'] = label

def basculer(cle):
    if cle == 'auto':
        autoset()
    elif cle == 'couplage':
        etat['ac'] = not etat['ac']
        boutons['couplage'].label.set_text('Couplage : ' + ('AC' if etat['ac'] else 'DC'))
    elif cle == 'voie2':
        etat['voie2'] = not etat['voie2']
        boutons['voie2'].label.set_text('Voie 2 : ' + ('oui' if etat['voie2'] else 'non'))
    else:
        etat['mesures'] = not etat['mesures']
        boutons['mesures'].label.set_text('Repères : ' + ('oui' if etat['mesures'] else 'non'))

radio.on_clicked(on_forme)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(forme=0, um=2.0, off=0.0, fi=6, r=0.4, phi=-90, voie2=False, ac=False, auto=True, sdiv=None,
           vdiv=None):
    if radio.value_selected != FORMES[forme]:
        radio.set_active(forme)
    for s, v in ((sl_um, um), (sl_off, off), (sl_f, fi), (sl_r, r), (sl_phi, phi)):
        if s.val != v:
            s.set_val(v)
    if etat['voie2'] != voie2:
        basculer('voie2')
    if etat['ac'] != ac:
        basculer('couplage')
    if auto:
        autoset()
    if sdiv is not None:
        sl_sdiv.set_val(sdiv)
    if vdiv is not None:
        sl_vdiv.set_val(vdiv)

ETAPES = [
    dict(titre="1. L'écran de l'oscilloscope",
         texte="L'écran est quadrillé : 10 divisions horizontalement, 8 verticalement. Le calibre vertical (V/div) "
               "donne la tension d'une division, la base de temps (s/div) donne la durée d'une division.",
         eq=r"$\mathrm{tension} = \mathrm{nb\ de\ div} \times \mathrm{V/div} \qquad "
            r"\mathrm{durée} = \mathrm{nb\ de\ div} \times \mathrm{s/div}$",
         action=lambda: regler(), cible=lambda: (ax_e, 9.5, 3.6), duree=13),
    dict(titre="2. Mesurer la période",
         texte="La période T est la durée d'un motif. On compte le nombre de divisions d'un motif et on le "
               "multiplie par la base de temps. Ici 4,0 divisions × 500 µs/div = 2,0 ms.",
         eq=r"$T = n_{div} \times \mathrm{(s/div)}$",
         cible=lambda: (ax_e, 2.0, -3.4), duree=13),
    dict(titre="3. Fréquence et pulsation",
         texte="La fréquence est le nombre de motifs par seconde, l'inverse de la période. La pulsation ω, en "
               "radians par seconde, intervient dans l'expression mathématique du signal.",
         eq=r"$f = \dfrac{1}{T} \qquad \omega = 2\pi f = \dfrac{2\pi}{T}$",
         cible=lambda: (ax_i, 0.4, 0.92, 'axes'), duree=12),
    dict(titre="4. Valeur crête à crête et amplitude",
         texte="U_cc est l'écart entre la valeur maximale et la valeur minimale. Pour un motif simple, "
               "l'amplitude U_m vaut la moitié de U_cc.",
         eq=r"$U_{cc} = U_{max} - U_{min} \qquad U_m = \dfrac{U_{cc}}{2}$",
         cible=lambda: (ax_e, 9.3, 0), duree=12),
    dict(titre="5. Valeur moyenne et composante continue",
         texte="On ajoute une composante continue de 1,5 V : la courbe monte. Pour un motif simple, la valeur "
               "moyenne est le milieu entre U_max et U_min. Le signal n'est plus alternatif.",
         eq=r"$\langle u \rangle = \dfrac{U_{max} + U_{min}}{2}$",
         action=lambda: regler(off=1.5), cible=lambda: (ax_e, 5.3, 1.5 / V_DIV[int(sl_vdiv.val)]), duree=13),
    dict(titre="6. Le couplage AC",
         texte="En couplage AC, l'oscilloscope supprime la composante continue : on ne voit que la partie "
               "variable. Pratique pour observer de petites variations autour d'une grande tension continue.",
         eq=r"$\mathrm{couplage\ AC} : u - \langle u \rangle$",
         action=lambda: regler(off=1.5, ac=True), cible=lambda: (boutons['couplage'].ax, 0.5, 0.5, 'axes'),
         duree=11),
    dict(titre="7. Le rapport cyclique",
         texte="Pour un signal rectangulaire, le rapport cyclique r est la fraction de la période pendant "
               "laquelle le signal est au niveau haut. Un signal carré a r = 0,5.",
         eq=r"$r = \dfrac{T_H}{T}$",
         action=lambda: regler(forme=2, r=0.25), cible=lambda: (ax_e, 1.0, 2.0 / V_DIV[int(sl_vdiv.val)]),
         duree=12),
    dict(titre="8. Le signal sinusoïdal",
         texte="Un signal sinusoïdal alternatif s'écrit avec son amplitude, sa fréquence et sa phase à "
               "l'origine. Pour la voie 1, φ = 0.",
         eq=r"$u(t) = U_m \cos(2\pi f t + \varphi)$",
         action=lambda: regler(), cible=lambda: (ax_i, 0.4, 0.55, 'axes'), duree=12),
    dict(titre="9. Le déphasage",
         texte="La voie 2 est décalée dans le temps de Δt. On en déduit le déphasage. Ici la voie 2 atteint son "
               "maximum après la voie 1 : elle est en retard, et en quadrature (Δφ = −π/2).",
         eq=r"$\Delta\varphi = \dfrac{2\pi}{T} \times \Delta t$",
         action=lambda: regler(phi=-90, voie2=True), cible=lambda: (ax_e, 2.5, 3.0), duree=14),
    dict(titre="10. Opposition de phase",
         texte="Avec un décalage d'une demi-période, les deux signaux sont en opposition de phase : quand l'un est "
               "maximal, l'autre est minimal.",
         eq=r"$\Delta t = \dfrac{T}{2} \;\Rightarrow\; \Delta\varphi = \pi$",
         action=lambda: regler(phi=180, voie2=True), cible=lambda: (ax_i, 0.4, 0.3, 'axes'), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Mesurez la période en divisions, puis calculez T et f. Vérifiez.
# 2. Changez le calibre s/div : la période du signal change-t-elle ?
#    Combien de périodes faut-il afficher pour bien mesurer ?
# 3. Ajoutez une composante continue : qu'indique le couplage AC ?
# 4. Signal rectangulaire : mesurez T_H et calculez r. Comment évolue ⟨u⟩ ?
# 5. Voie 2 : réglez φ pour obtenir une quadrature retard, puis une
#    opposition de phase. Mesurez Δt et calculez Δφ.
# 6. AUTOSET : que fait-il exactement ?
