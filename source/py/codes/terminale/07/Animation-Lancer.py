# ============================================================
# SIMULATION INTERACTIVE : Lancer balistique
# Niveau : 2nde, Première, Terminale, STL
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : animation fluide en temps réel ; trajectoire
#   calculée avec les équations horaires exactes (portée = v0² sin2θ / g)
# ============================================================
# FONCTIONNALITÉS :
#   - Animation fluide (blitting, temps réel : 1 s simulée = 1 s)
#   - Slider angle de tir (0° → 90°)
#   - Slider vitesse initiale (1 → 50 m/s)
#   - Affichage en temps réel : portée, flèche (hauteur max), durée
#   - Vecteurs vitesse animés (v total, vx, vy)
#   - Graphique vx, vy, ||v|| tracé en live
#   - Bouton Rejouer pour relancer l'animation
# ============================================================

import time
import matplotlib as mpl
from matplotlib.transforms import Bbox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch

# ============================================================
# PARAMÈTRES INITIAUX
# ============================================================

V0_INIT    = 20.0   # vitesse initiale (m/s)
ANGLE_INIT = 45.0   # angle de tir (degrés)
G          = 9.81   # pesanteur (m/s²)
DT         = 0.02   # pas de temps (s)
ECHELLE_V  = 0.5    # échelle des vecteurs vitesse

# ============================================================
# CALCUL DE LA TRAJECTOIRE
# ============================================================

def calculer_trajectoire(v0, angle_deg):
    """
    Calcule tous les points de la trajectoire d'un projectile.
    Retourne des tableaux numpy : x, y, vx, vy, t
    """
    angle_rad = np.radians(angle_deg)
    v0x = v0 * np.cos(angle_rad)
    v0y = v0 * np.sin(angle_rad)

    # Équations horaires exactes (seule force : le poids)
    #   vx = v0x            x = v0x.t
    #   vy = v0y - g.t      y = v0y.t - g.t²/2
    t_vol = 2 * v0y / G                       # durée du vol (y revient à 0)
    t  = np.append(np.arange(0, t_vol, DT), t_vol)
    vx = np.full_like(t, v0x)
    vy = v0y - G * t
    x  = v0x * t
    y  = np.maximum(v0y * t - 0.5 * G * t**2, 0.0)

    return x, y, vx, vy, t

def grandeurs_caracteristiques(x, y, t):
    """Calcule portée, flèche (hauteur max) et durée de vol."""
    portee  = x[-1]
    fleche  = y.max()
    duree   = t[-1]
    return portee, fleche, duree

# ============================================================
# DONNÉES INITIALES
# ============================================================

x, y, vx, vy, t_arr = calculer_trajectoire(V0_INIT, ANGLE_INIT)
v_norme = np.sqrt(vx**2 + vy**2)
n = len(x)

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
# FIGURE ET AXES
# ============================================================

fig = plt.figure(figsize=(15, 8))
fig.patch.set_facecolor('#f5f5f2')
anim = Animateur(fig)

# Titre dynamique (mis à jour avec les sliders)
titre = fig.suptitle(
    f"Lancer balistique — v₀ = {V0_INIT:.0f} m/s, θ = {ANGLE_INIT:.0f}°",
    fontsize=13, fontweight='bold'
)

# Axes principaux
ax1 = fig.add_axes([0.04, 0.22, 0.50, 0.70])   # trajectoire
ax2 = fig.add_axes([0.58, 0.22, 0.40, 0.70])   # graphique vitesses

# Axes widgets
ax_sl_v0    = fig.add_axes([0.04, 0.13, 0.35, 0.03])
ax_sl_angle = fig.add_axes([0.04, 0.08, 0.35, 0.03])
ax_btn_play = fig.add_axes([0.42, 0.08, 0.10, 0.07])

# ============================================================
# MISE EN FORME DES AXES (sera réinitialisée à chaque recalcul)
# ============================================================

def setup_axes(x, y, v0, angle_deg):
    """Configure les limites et décorations des deux axes."""
    marge_x = max(x.max() * 0.08, 1.0)
    marge_y = max(y.max() * 0.15, 1.0)

    ax1.cla()
    ax1.set_xlim(-marge_x, x.max() + marge_x)
    ax1.set_ylim(-marge_y * 0.3, y.max() + marge_y * 2.5)
    ax1.set_xlabel("x (m)", fontsize=10)
    ax1.set_ylabel("y (m)", fontsize=10)
    ax1.set_title("Trajectoire", fontsize=11)
    ax1.set_aspect('equal')
    ax1.grid(True, alpha=0.4)
    ax1.axhline(y=0, color='saddlebrown', linewidth=3)

    ax2.cla()
    t_total = len(x) * DT
    ax2.set_xlim(0, t_total)
    vy = calculer_trajectoire(v0, angle_deg)[3]
    ax2.set_ylim(min(vy) * 1.25, v0 * 1.2)
    ax2.set_xlabel("Temps (s)", fontsize=10)
    ax2.set_ylabel("Vitesse (m/s)", fontsize=10)
    ax2.set_title("Composantes de la vitesse", fontsize=11)
    ax2.axhline(y=0, color='black', lw=0.8)
    ax2.grid(True, alpha=0.4)

setup_axes(x, y, V0_INIT, ANGLE_INIT)

# ============================================================
# ÉLÉMENTS ANIMÉS (recréés à chaque recalcul)
# ============================================================

def creer_elements(x, y):
    """Crée tous les objets graphiques animés."""
    elems = {}

    # Trajectoire complète (fantôme pointillé)
    ax1.plot(x, y, color='lightsteelblue', linestyle='--',
             linewidth=1.2, label='Trajectoire complète', zorder=1)

    # Marqueur du sommet
    idx_sommet = np.argmax(y)
    ax1.plot(x[idx_sommet], y[idx_sommet], 'g^', markersize=8,
             label=f'Sommet ({x[idx_sommet]:.1f} m, {y[idx_sommet]:.1f} m)', zorder=3)

    # Tracé parcouru (live)
    elems['trace'], = ax1.plot([], [], color='royalblue', lw=2, zorder=2)
    # Balle
    elems['balle'], = ax1.plot([], [], 'o', color='crimson', markersize=12, zorder=6)

    # Vecteurs (flèches annotate)
    def fleche(couleur, lw, style='solid'):
        f = FancyArrowPatch((0, 0), (0, 0), arrowstyle='->', color=couleur, lw=lw,
                            linestyle=style, mutation_scale=15, shrinkA=0, shrinkB=0,
                            zorder=5)
        ax1.add_patch(f)
        return f
    elems['fv']  = fleche("crimson", 2.2)
    elems['fvx'] = fleche("#2ecc71", 1.8)
    elems['fvy'] = fleche("darkorange", 1.8)
    # Vecteur poids (flèche violette pointillée, longueur fixe vers le bas)
    elems['fpoids'] = fleche("purple", 1.8, 'dashed')
    # Label "P" affiché à côté du vecteur poids
    elems['lbl_poids'] = ax1.text(0, 0, 'P', fontsize=9, color='purple',
                                   fontweight='bold', ha='left', va='center', alpha=0)

    # Légende vecteurs
    leg_elems = [
        Line2D([0],[0], color='crimson',    lw=2, label='v (total)'),
        Line2D([0],[0], color='#2ecc71',    lw=2, label='vx (horizontal)'),
        Line2D([0],[0], color='darkorange', lw=2, label='vy (vertical)'),
        Line2D([0],[0], color='purple',     lw=2, linestyle='--', label='P (poids)'),
    ]
    ax1.legend(handles=leg_elems, loc='upper right', fontsize=8)

    # Texte info
    elems['info'] = ax1.text(0.02, 0.97, "", transform=ax1.transAxes,
                              fontsize=9, va='top',
                              bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.85))

    # Graphique vitesses
    elems['l_vx'],  = ax2.plot([], [], color='#2ecc71',    lw=2, label='vx (const.)')
    elems['l_vy'],  = ax2.plot([], [], color='darkorange',  lw=2, label='vy')
    elems['l_vn'],  = ax2.plot([], [], color='royalblue',   lw=2, linestyle='--', label='‖v‖')
    elems['curs'],  = ax2.plot([], [], 'ro', markersize=7)
    ax2.legend(loc='upper right', fontsize=8)

    return elems

elems = creer_elements(x, y)

# ============================================================
# ENCADRÉ DES GRANDEURS CARACTÉRISTIQUES (fixe, haut droite)
# ============================================================

portee0, fleche0, duree0 = grandeurs_caracteristiques(x, y, t_arr)

txt_grandeurs = fig.text(
    0.60, 0.94,
    f"Portée  : {portee0:.2f} m\n"
    f"Flèche  : {fleche0:.2f} m\n"
    f"Durée   : {duree0:.2f} s",
    fontsize=10, va='top', ha='left', fontweight='bold',
    color='#333',
    bbox=dict(boxstyle='round,pad=0.5', facecolor='#fffbe6',
              edgecolor='#ddd', linewidth=1.2)
)

# ============================================================
# WIDGETS : sliders et bouton
# ============================================================

sl_v0    = Slider(ax_sl_v0,    'v₀ (m/s)', 1.0, 50.0,
                  valinit=V0_INIT, valstep=0.5, color='#e74c3c')
sl_angle = Slider(ax_sl_angle, 'Angle (°)', 1.0, 89.0,
                  valinit=ANGLE_INIT, valstep=1.0, color='#3498db')

anim.curseur(sl_v0); anim.curseur(sl_angle)
anim.ajouter(*elems.values())

btn_play = sans_blit(Button, ax_btn_play, '▶ Rejouer',
                  color='#eaf4ff', hovercolor='#c8e6ff')
btn_play.label.set_fontsize(10)
btn_play.label.set_fontweight('bold')
btn_play.label.set_color('#1a7acc')

# ============================================================
# ÉTAT DE L'ANIMATION
# ============================================================

anim_state = {
    'frame'   : 0,
    'temps'   : 0.0,
    'running' : True,
    'x'  : x,  'y'  : y,
    'vx' : vx, 'vy' : vy,
    'vn' : v_norme,
    't'  : t_arr,
    'n'  : n,
}

# ============================================================
# RECALCUL LORS DU CHANGEMENT DE SLIDER
# ============================================================

def recalculer(val=None):
    """Recalcule la trajectoire avec les nouvelles valeurs de sliders."""
    global elems

    v0        = sl_v0.val
    angle_deg = sl_angle.val

    # Recalcul
    xn, yn, vxn, vyn, tn = calculer_trajectoire(v0, angle_deg)
    vnn = np.sqrt(vxn**2 + vyn**2)

    # Mise à jour de l'état
    anim_state.update({
        'frame': 0, 'temps': 0.0, 'running': True,
        'x': xn, 'y': yn, 'vx': vxn, 'vy': vyn,
        'vn': vnn, 't': tn, 'n': len(xn)
    })

    # Reconstruction des axes et éléments
    anciens = list(elems.values())
    setup_axes(xn, yn, v0, angle_deg)
    elems = creer_elements(xn, yn)

    # Mise à jour titre
    titre.set_text(f"Lancer balistique — v₀ = {v0:.0f} m/s, θ = {angle_deg:.0f}°")

    # Mise à jour grandeurs caractéristiques
    portee, fleche, duree = grandeurs_caracteristiques(xn, yn, tn)
    txt_grandeurs.set_text(
        f"Portée  : {portee:.2f} m\n"
        f"Flèche  : {fleche:.2f} m\n"
        f"Durée   : {duree:.2f} s"
    )

    anim.remplacer(anciens, elems.values())

def rejouer(event):
    """Remet l'animation au début."""
    anim_state['frame']   = 0
    anim_state['temps']   = 0.0
    anim_state['running'] = True

sl_v0.on_changed(recalculer)
sl_angle.on_changed(recalculer)
btn_play.on_clicked(rejouer)

# ============================================================
# FONCTION D'ANIMATION
# ============================================================

def update(dt):
    """Appelée à chaque image par l'animateur (dt = durée réelle écoulée)."""
    if not anim_state['running']:
        return []

    anim_state['temps'] += dt                    # temps réel
    f  = int(anim_state['temps'] / DT)
    xd = anim_state['x']
    yd = anim_state['y']
    vxd = anim_state['vx']
    vyd = anim_state['vy']
    vnd = anim_state['vn']
    td  = anim_state['t']
    nd  = anim_state['n']

    if f >= nd:
        # Fin de trajectoire : on fige sur le dernier point
        anim_state['running'] = False
        f = nd - 1

    # Trajectoire parcourue
    elems['trace'].set_data(xd[:f+1], yd[:f+1])

    # Balle
    elems['balle'].set_data([xd[f]], [yd[f]])

    # Vecteurs vitesse
    echelle = ECHELLE_V
    elems['fv'].set_positions((xd[f], yd[f]), (xd[f] + vxd[f]*echelle, yd[f] + vyd[f]*echelle))
    elems['fvx'].set_positions((xd[f], yd[f]), (xd[f] + vxd[f]*echelle, yd[f]))
    elems['fvy'].set_positions((xd[f], yd[f]), (xd[f], yd[f] + vyd[f]*echelle))

    # Vecteur poids : vertical vers le bas, longueur fixe = échelle * v0_ref
    # On choisit une longueur visuelle fixe (indépendante de la vitesse)
    longueur_poids = echelle * anim_state['vn'][0] * 0.5   # proportionnel à v0 initial
    elems['fpoids'].set_positions((xd[f], yd[f]), (xd[f], yd[f] - longueur_poids))
    # Label "P" légèrement à droite de la pointe de la flèche
    elems['lbl_poids'].set_position((xd[f] + 0.3, yd[f] - longueur_poids))
    elems['lbl_poids'].set_alpha(1)

    # Graphique vitesses
    elems['l_vx'].set_data(td[:f+1],  vxd[:f+1])
    elems['l_vy'].set_data(td[:f+1],  vyd[:f+1])
    elems['l_vn'].set_data(td[:f+1],  vnd[:f+1])
    elems['curs'].set_data([td[f]],   [vnd[f]])

    # Texte d'info
    elems['info'].set_text(
        f"t   = {td[f]:.2f} s\n"
        f"x   = {xd[f]:.1f} m\n"
        f"y   = {yd[f]:.1f} m\n"
        f"vx  = {vxd[f]:.1f} m/s\n"
        f"vy  = {vyd[f]:.1f} m/s\n"
        f"‖v‖ = {vnd[f]:.1f} m/s"
    )

    return []

# ============================================================
# LANCEMENT
# ============================================================

anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. À quel angle la portée est-elle maximale ? Vérifiez avec la formule
#    R = v₀² × sin(2θ) / g
# 2. Comparez les angles complémentaires (30° et 60°) : même portée ?
# 3. Observez vx sur le graphique : est-il constant ? Pourquoi ?
# 4. Au sommet, que vaut vy ? Vérifiez sur le graphique.
# 5. Doublez v0 : la portée est-elle doublée ? (indice : formule ci-dessus)
# 6. Quelle est la relation entre la flèche et la durée de vol ?
# 7. Vérification à la main : v0 = 20 m/s, θ = 45°.
#    R = 20² × sin(90°) / 9,81 ≈ 40,8 m ;  durée = 2 v0 sin θ / g ≈ 2,88 s ;
#    flèche = (v0 sin θ)² / (2g) ≈ 10,2 m : comparez avec l'encadré.