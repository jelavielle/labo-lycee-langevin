# ============================================================
# SIMULATION INTERACTIVE : Chute libre vs Chute avec frottements
# Niveau : 2nde, Première, Terminale, STL
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# ============================================================
# FONCTIONNALITÉS :
#   - Animation fluide (blitting, temps réel)
#   - Slider masse (0.1 → 10 kg)
#   - Slider coefficient de frottement k (0.01 → 2 kg/s)
#   - Slider durée de simulation (1 → 15 s)
#   - Affichage en temps réel : vitesse limite théorique
#   - Vecteurs vitesse animés sur chaque balle
#   - Graphique v(t) live avec v_limite
#   - Bouton Rejouer
# ============================================================

import time
import matplotlib as mpl
from matplotlib.transforms import Bbox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.patches import FancyArrowPatch

# ============================================================
# PARAMÈTRES INITIAUX
# ============================================================

MASSE_INIT  = 4.0     # kg
K_INIT      = 0.1     # coefficient de frottement (kg/s)
DUREE_INIT  = 5.0     # durée totale (s)
G           = 9.81    # m/s²
V0          = 0.0     # vitesse initiale (m/s)
DT          = 0.05    # pas de temps (s)

# ============================================================
# CALCUL DE LA SIMULATION
# ============================================================

def calculer(masse, k, duree):
    """
    Calcule les tableaux de position et vitesse pour les deux chutes.
    Retourne un dictionnaire avec tous les résultats.
    """
    v_limite = (masse * G) / k
    temps    = np.arange(0, duree, DT)
    n        = len(temps)

    vitesse_avec  = np.zeros(n)
    vitesse_sans  = np.zeros(n)
    position_avec = np.zeros(n)
    position_sans = np.zeros(n)

    vitesse_avec[0] = V0
    vitesse_sans[0] = V0

    for i in range(1, n):
        # Avec frottements : a = g - (k/m)*v
        a_avec           = G - (k / masse) * vitesse_avec[i-1]
        vitesse_avec[i]  = vitesse_avec[i-1] + a_avec * DT
        position_avec[i] = position_avec[i-1] + vitesse_avec[i-1] * DT
        # Sans frottements : a = g
        vitesse_sans[i]  = vitesse_sans[i-1] + G * DT
        position_sans[i] = position_sans[i-1] + vitesse_sans[i-1] * DT

    h_max    = position_sans[-1]
    echelle_v = h_max / (G * duree) * 0.6

    return {
        'temps'         : temps,
        'n'             : n,
        'vitesse_avec'  : vitesse_avec,
        'vitesse_sans'  : vitesse_sans,
        'position_avec' : position_avec,
        'position_sans' : position_sans,
        'v_limite'      : v_limite,
        'h_max'         : h_max,
        'echelle_v'     : echelle_v,
    }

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
fig.patch.set_facecolor('#f5f5f5')
anim = Animateur(fig)

titre = fig.suptitle("", fontsize=13, fontweight='bold')

ax_sans  = fig.add_axes([0.08, 0.22, 0.20, 0.70])   # panneau chute libre
ax_avec  = fig.add_axes([0.31, 0.22, 0.20, 0.70])   # panneau avec frottements
ax_graph = fig.add_axes([0.56, 0.22, 0.42, 0.70])   # graphique v(t)

ax_sl_m    = fig.add_axes([0.10, 0.14, 0.32, 0.03])
ax_sl_k    = fig.add_axes([0.10, 0.09, 0.32, 0.03])
ax_sl_dur  = fig.add_axes([0.10, 0.04, 0.32, 0.03])
ax_btn     = fig.add_axes([0.45, 0.07, 0.09, 0.07])

# ============================================================
# SETUP DES PANNEAUX
# ============================================================

def setup_panneaux(d):
    """Remet en forme les 3 axes selon les nouvelles données."""
    h      = d['h_max']
    # Hauteur de chute avec frottements (toujours < h_max)
    # On prend le max des deux pour que les deux balles restent visibles
    h_avec = d['position_avec'][-1]
    # Échelle commune : on montre jusqu'à h_max (chute libre) mais
    # on ajoute un repère visuel à h_avec pour montrer le retard
    v_lim  = d['v_limite']

    for ax in [ax_sans, ax_avec, ax_graph]:
        ax.cla()

    # --- Panneau chute libre ---
    ax_sans.set_xlim(-1, 1)
    ax_sans.set_ylim(h * 1.08, -h * 0.05)
    ax_sans.set_title("Chute LIBRE\n(sans frottements)",
                       fontsize=10, color='darkorange', fontweight='bold', pad=14)
    ax_sans.set_xticks([])
    ax_sans.set_ylabel("Position (m)")
    ax_sans.axhline(y=0,  color='gray',        linestyle='--', lw=1, alpha=0.5)
    ax_sans.axhline(y=h,  color='saddlebrown', lw=3)
    ax_sans.text(0, h * 1.03, "Sol",    ha='center', color='saddlebrown', fontsize=8)
    ax_sans.text(0, -h*0.03,  "Départ", ha='center', color='gray',        fontsize=8)
    ax_sans.grid(axis='y', alpha=0.3)
    ax_sans.set_facecolor('#eaf4fb')

    # --- Panneau avec frottements ---
    # Même échelle que chute libre pour comparaison directe
    ax_avec.set_xlim(-1, 1)
    ax_avec.set_ylim(h * 1.08, -h * 0.05)
    ax_avec.set_title("Chute avec\nFROTTEMENTS",
                       fontsize=10, color='royalblue', fontweight='bold', pad=14)
    ax_avec.set_xticks([])
    ax_avec.set_ylabel("Position (m)")
    ax_avec.axhline(y=0,      color='gray',        linestyle='--', lw=1, alpha=0.5)
    ax_avec.axhline(y=h,      color='saddlebrown', lw=3)
    # Ligne pointillée montrant où en est la balle avec frottements
    # quand la balle libre touche le sol
    ax_avec.axhline(y=h_avec, color='royalblue', linestyle=':', lw=1.2, alpha=0.6,
                    label=f"Position finale : {h_avec:.1f} m")
    ax_avec.text(0, h * 1.03,   "Sol",    ha='center', color='saddlebrown', fontsize=8)
    ax_avec.text(0, -h*0.03,    "Départ", ha='center', color='gray',        fontsize=8)
    ax_avec.text(0.65, h_avec, f"{h_avec:.0f}m", color='royalblue', fontsize=7, va='center')
    ax_avec.grid(axis='y', alpha=0.3)
    ax_avec.set_facecolor('#eaf4fb')

    # --- Graphique v(t) ---
    # On limite l'axe Y à 1.5× la vitesse limite pour que la courbe avec
    # frottements soit bien visible et que la croissance linéaire de la
    # chute libre sorte clairement du cadre (flèche ou coupure)
    y_max_graph = min(d['vitesse_sans'][-1] * 1.12, d['v_limite'] * 1.5)
    ax_graph.set_xlim(0, d['temps'][-1])
    ax_graph.set_ylim(0, y_max_graph)
    ax_graph.set_xlabel("Temps (s)")
    ax_graph.set_ylabel("Vitesse (m/s)")
    ax_graph.set_title("Vitesse v(t)", fontsize=11, fontweight='bold')
    ax_graph.axhline(y=v_lim, color='purple', linestyle=':', lw=1.5,
                     label=f"v limite = {v_lim:.1f} m/s")
    ax_graph.grid(True, alpha=0.4)
    ax_graph.legend(fontsize=9, loc='lower right')

def fleche(ax, couleur, lw, taille, style='solid'):
    """Flèche (vecteur) modifiable avec set_positions(origine, extrémité)."""
    f = FancyArrowPatch((0, 0), (0, 0), arrowstyle='-|>', color=couleur, lw=lw,
                        mutation_scale=taille, linestyle=style, zorder=6,
                        shrinkA=0, shrinkB=0)
    ax.add_patch(f)
    return f

def creer_elements():
    """Crée tous les objets animés sur les axes."""
    el = {}

    # Balles
    el['balle_sans'], = ax_sans.plot([], [], 'o', color='darkorange', ms=18, zorder=5)
    el['balle_avec'], = ax_avec.plot([], [], 'o', color='royalblue',  ms=18, zorder=5)

    # Tracés verticaux
    el['trace_sans'], = ax_sans.plot([], [], color='darkorange', lw=1, alpha=0.4)
    el['trace_avec'], = ax_avec.plot([], [], color='royalblue',  lw=1, alpha=0.4)

    # Vecteur vitesse (rouge, vers le bas)
    el['fv_sans'] = fleche(ax_sans, 'red', 2.5, 18)
    el['fv_avec'] = fleche(ax_avec, 'red', 2.5, 18)

    # Vecteur poids (violet, pointillés, vers le bas, longueur fixe)
    el['fp_sans'] = fleche(ax_sans, 'purple', 2.0, 15, 'dashed')
    el['fp_avec'] = fleche(ax_avec, 'purple', 2.0, 15, 'dashed')

    # Vecteur frottement (vert, pointillés, vers le haut — sur panneau avec frottements)
    el['ff_avec'] = fleche(ax_avec, 'green', 2.0, 15, 'dashed')

    # Étiquettes vitesse
    el['lbl_sans'] = ax_sans.text(0.35, 0, "", color='red',   fontsize=9, va='center')
    el['lbl_avec'] = ax_avec.text(0.35, 0, "", color='red',   fontsize=9, va='center')

    # Étiquettes poids
    el['lbl_p_sans'] = ax_sans.text(0.1, 0, "P", color='purple', fontsize=8,
                                     fontweight='bold', va='center', alpha=0)
    el['lbl_p_avec'] = ax_avec.text(0.1, 0, "P", color='purple', fontsize=8,
                                     fontweight='bold', va='center', alpha=0)

    # Étiquette frottement
    el['lbl_f_avec'] = ax_avec.text(-0.6, 0, "f", color='green', fontsize=8,
                                     fontweight='bold', va='center', alpha=0)

    # Infos position
    el['info_sans'] = ax_sans.text(0, 0, "", ha='center', va='top', fontsize=9,
                                    color='darkorange',
                                    bbox=dict(boxstyle='round,pad=0.2',
                                              facecolor='white', alpha=0.7))
    el['info_avec'] = ax_avec.text(0, 0, "", ha='center', va='top', fontsize=9,
                                    color='royalblue',
                                    bbox=dict(boxstyle='round,pad=0.2',
                                              facecolor='white', alpha=0.7))

    # Courbes graphique
    el['lg_sans'], = ax_graph.plot([], [], color='darkorange', lw=2, label='Sans frottements')
    el['lg_avec'], = ax_graph.plot([], [], color='royalblue',  lw=2, label='Avec frottements')
    el['cur_sans'],= ax_graph.plot([], [], 'o', color='darkorange', ms=7)
    el['cur_avec'],= ax_graph.plot([], [], 'o', color='royalblue',  ms=7)

    # Curseur vertical animé (ligne grise qui avance avec le temps)
    el['vline_t'], = ax_graph.plot([], [], color='gray', lw=1, linestyle=':', alpha=0.6)

    # Pourcentage d'atteinte de v_limite sur le panneau avec frottements
    el['txt_vlim_pct'] = ax_avec.text(
        -0.95, 0, "", fontsize=8, color='purple', fontweight='bold',
        va='center', ha='left',
        bbox=dict(boxstyle='round,pad=0.25', facecolor='#f5eeff', alpha=0.85)
    )

    # Annotation v_limite sur le graphique : flèche pointant vers la ligne purple
    el['txt_vlim_graph'] = ax_graph.text(
        0.98, 0, "", fontsize=8, color='purple', fontweight='bold',
        va='center', ha='right', transform=ax_graph.get_yaxis_transform(),
        bbox=dict(boxstyle='round,pad=0.2', facecolor='#f5eeff', alpha=0.9)
    )

    ax_graph.legend(loc='lower right', fontsize=9)

    # Texte temps
    el['txt_t'] = ax_graph.text(0.05, 0.95, "", transform=ax_graph.transAxes,
                                 fontsize=10, va='top',
                                 bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

    # Légende vecteurs (dans ax_sans)
    from matplotlib.lines import Line2D
    leg = [
        Line2D([0],[0], color='red',    lw=2,                  label='v (vitesse)'),
        Line2D([0],[0], color='purple', lw=2, linestyle='--',  label='P (poids)'),
        Line2D([0],[0], color='green',  lw=2, linestyle='--',  label='f (frottement)'),
    ]
    ax_avec.legend(handles=leg, loc='lower right', fontsize=7.5)

    return el

# ============================================================
# ÉTAT GLOBAL
# ============================================================

data  = calculer(MASSE_INIT, K_INIT, DUREE_INIT)
setup_panneaux(data)
elems = creer_elements()
anim.ajouter(*elems.values())

anim_state = {'frame': 0, 't': 0.0, 'running': True, 'data': data}

def maj_titre(masse, k):
    v_lim = (masse * G) / k
    titre.set_text(
        f"Chute libre vs Frottements — m = {masse:.1f} kg, "
        f"k = {k:.2f} kg/s, v_lim = {v_lim:.1f} m/s"
    )

maj_titre(MASSE_INIT, K_INIT)

# ============================================================
# WIDGETS
# ============================================================

sl_m   = Slider(ax_sl_m,   'Masse (kg)',  0.1, 10.0, valinit=MASSE_INIT, valstep=0.1,  color='#e67e22')
sl_k   = Slider(ax_sl_k,   'k (kg/s)',   0.01, 20.0,  valinit=K_INIT,     valstep=0.01, color='#3498db')
sl_dur = Slider(ax_sl_dur, 'Durée (s)',  1.0,  15.0, valinit=DUREE_INIT, valstep=0.5,  color='#27ae60')

for curseur in (sl_m, sl_k, sl_dur):
    anim.curseur(curseur)

btn = sans_blit(Button, ax_btn, '▶ Rejouer', color='#eaf4ff', hovercolor='#c8e6ff')
btn.label.set_fontsize(10); btn.label.set_fontweight('bold')
btn.label.set_color('#1a7acc')

def recalculer(val=None):
    global elems
    masse = sl_m.val
    k     = sl_k.val
    duree = sl_dur.val

    d = calculer(masse, k, duree)
    anim_state.update({'frame': 0, 't': 0.0, 'running': True, 'data': d})

    anciens = list(elems.values())
    setup_panneaux(d)
    elems = creer_elements()
    maj_titre(masse, k)
    anim.remplacer(anciens, elems.values())

def rejouer(event):
    anim_state['frame']   = 0
    anim_state['t']       = 0.0
    anim_state['running'] = True

sl_m.on_changed(recalculer)
sl_k.on_changed(recalculer)
sl_dur.on_changed(recalculer)
btn.on_clicked(rejouer)

# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    if not anim_state['running']:
        return []

    d  = anim_state['data']
    anim_state['t'] += dt                    # temps réel : 1 s simulée = 1 s
    fr = int(anim_state['t'] / DT)
    n  = d['n']

    if fr >= n:
        anim_state['running'] = False
        fr = n - 1

    i        = fr
    y_sans   = d['position_sans'][i]
    y_avec   = d['position_avec'][i]
    v_sans   = d['vitesse_sans'][i]
    v_avec   = d['vitesse_avec'][i]
    h        = d['h_max']
    ev       = d['echelle_v']
    v_lim    = d['v_limite']

    # --- Balles et tracés ---
    elems['balle_sans'].set_data([0], [y_sans])
    elems['balle_avec'].set_data([0], [y_avec])
    elems['trace_sans'].set_data([0, 0], [0, y_sans])
    elems['trace_avec'].set_data([0, 0], [0, y_avec])

    # --- Vecteur vitesse (rouge, vers le bas) ---
    l_sans = v_sans * ev
    l_avec = v_avec * ev

    elems['fv_sans'].set_positions((0, y_sans), (0, y_sans + l_sans))
    elems['fv_avec'].set_positions((0, y_avec), (0, y_avec + l_avec))

    elems['lbl_sans'].set_position((0.42, y_sans + l_sans / 2))
    elems['lbl_sans'].set_text(f"{v_sans:.1f} m/s")
    elems['lbl_avec'].set_position((0.42, y_avec + l_avec / 2))
    elems['lbl_avec'].set_text(f"{v_avec:.1f} m/s")

    # --- Vecteur poids (violet pointillés, longueur fixe, vers le bas) ---
    # Longueur fixe = 15% de h_max pour rester lisible
    l_poids = h * 0.15

    elems['fp_sans'].set_positions((0, y_sans), (0, y_sans + l_poids))
    elems['lbl_p_sans'].set_position((-0.55, y_sans + l_poids))
    elems['lbl_p_sans'].set_alpha(1)

    elems['fp_avec'].set_positions((0, y_avec), (0, y_avec + l_poids))
    elems['lbl_p_avec'].set_position((-0.55, y_avec + l_poids))
    elems['lbl_p_avec'].set_alpha(1)

    # --- Vecteur frottement (vert pointillés, vers le HAUT, sur panneau avec frottements) ---
    # Force de frottement = k * v, opposée au mouvement (vers le haut)
    # Longueur proportionnelle à la vitesse actuelle (comme la force réelle)
    masse  = sl_m.val
    k_val  = sl_k.val
    f_frott = k_val * v_avec           # valeur de la force de frottement (N)
    f_max   = k_val * v_lim            # force max = poids (à v_limite)
    # On normalise la longueur par rapport à la longueur du poids
    l_frott = l_poids * (f_frott / f_max) if f_max > 0 else 0

    elems['ff_avec'].set_positions((0, y_avec), (0, y_avec - l_frott))   # vers le haut
    elems['lbl_f_avec'].set_position((-0.55, y_avec - l_frott / 2))
    elems['lbl_f_avec'].set_alpha(1 if l_frott > 0.01 else 0)

    # --- Infos position ---
    elems['info_sans'].set_position((0, y_sans + h * 0.03))
    elems['info_sans'].set_text(f"y = {y_sans:.1f} m")
    elems['info_avec'].set_position((0, y_avec + h * 0.03))
    elems['info_avec'].set_text(f"y = {y_avec:.1f} m")

    # --- Graphique vitesses ---
    elems['lg_sans'].set_data(d['temps'][:i+1], d['vitesse_sans'][:i+1])
    elems['lg_avec'].set_data(d['temps'][:i+1], d['vitesse_avec'][:i+1])
    elems['cur_sans'].set_data([d['temps'][i]], [v_sans])
    elems['cur_avec'].set_data([d['temps'][i]], [v_avec])

    # Curseur vertical (ligne pointillée grise qui avance)
    y_max_graph = ax_graph.get_ylim()[1]
    elems['vline_t'].set_data([d['temps'][i], d['temps'][i]], [0, y_max_graph])

    # Pourcentage d'atteinte de v_limite (sur panneau avec frottements)
    pct = min(100.0, v_avec / v_lim * 100) if v_lim > 0 else 0
    # Couleur : rouge si < 50%, orange si < 90%, vert si ≥ 90%
    if pct >= 90:
        col_pct = '#1a9c3e'   # vert : proche de v_limite
    elif pct >= 50:
        col_pct = '#e67e22'   # orange : en cours
    else:
        col_pct = '#cc2222'   # rouge : loin
    elems['txt_vlim_pct'].set_text(f"v / v_lim\n{pct:.0f}%")
    elems['txt_vlim_pct'].set_color(col_pct)
    elems['txt_vlim_pct'].set_position((-0.95, h * 0.08))
    elems['txt_vlim_pct'].get_bbox_patch().set_facecolor(
        '#eaffea' if pct >= 90 else ('#fff3e0' if pct >= 50 else '#ffeeee')
    )

    # Annotation v_limite sur le graphique (à droite de la ligne purple)
    elems['txt_vlim_graph'].set_text(f"v_lim = {v_lim:.1f} m/s  ({pct:.0f}%)")
    elems['txt_vlim_graph'].set_y(v_lim)

    elems['txt_t'].set_text(
        f"t = {d['temps'][i]:.2f} s\n"
        f"v (libre)  = {v_sans:.1f} m/s\n"
        f"v (frott.) = {v_avec:.1f} m/s\n"
        f"v_lim      = {v_lim:.1f} m/s"
    )

    return []

# ============================================================
# LANCEMENT
# ============================================================

anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Augmentez k : le vecteur frottement (vert) grandit-il plus vite ?
#    La vitesse limite diminue-t-elle ?
# 2. À la vitesse limite, que remarquez-vous sur les vecteurs P et f ?
#    (ils doivent être égaux et opposés → accélération nulle)
# 3. Mettez k très petit (0.01) : les deux balles sont-elles presque identiques ?
# 4. Doublez la masse : que devient la vitesse limite ? (v_lim = m*g/k)
# 5. Observez le vecteur vitesse rouge : il grandit indéfiniment (libre)
#    vs il plafonne (frottements). Pourquoi ?