# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Spectrophotométrie et loi de Beer-Lambert
# Niveau : Terminale spécialité (chapitre 2 : méthodes physiques d'analyse)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
#   Absorbance :  A = log( I0 / I )          (sans unité)
#   Loi de Beer-Lambert :  A = ε · l · C
#     ε : coefficient d'absorption molaire (L·mol⁻¹·cm⁻¹), dépend de λ
#     l : largeur de la cuve (cm) ;  C : concentration (mol·L⁻¹)
#
#   - On mesure à λmax (maximum du spectre) : meilleure sensibilité.
#   - La couleur de la solution est la complémentaire de la couleur la
#     plus absorbée (étoile chromatique).
#   - Dosage par étalonnage : droite A = k·C avec des solutions étalons,
#     puis lecture de la concentration d'une solution inconnue.
#   - Validité : concentrations modérées. Aux fortes absorbances, la
#     lumière parasite de l'appareil fait plafonner la mesure (A < 2 environ).
#
# MODÈLE (pour le professeur) : spectres = sommes de gaussiennes proches
#   des spectres réels ; lumière parasite de 0,3 % ;
#   couleur calculée à partir de la lumière transmise.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

# ============================================================
# DONNÉES
# ============================================================

LAM = np.linspace(380, 780, 401)
ESPECES = {
    # nom : (pics (λ, ε, largeur), unité d'affichage, facteur, C max, pas, C initiale)
    'Bleu de méthylène': ([(664, 8.0e4, 20), (612, 3.0e4, 24), (500, 1.5e3, 60)],
                          'µmol/L', 1e-6, 30, 0.5, 10),
    'Permanganate de potassium': ([(525, 2.3e3, 15), (546, 2.3e3, 12), (507, 1.5e3, 11),
                                   (566, 1.2e3, 11)], 'mmol/L', 1e-3, 0.80, 0.01, 0.25),
    'Tartrazine (colorant jaune E102)': ([(427, 2.7e4, 38)], 'µmol/L', 1e-6, 80, 1, 25),
}
PARASITE = 0.003                     # lumière parasite (fraction de I0)

def lam2rgb(l):
    if   380 <= l < 440: r, g, b = (440 - l) / 60, 0.0, 1.0
    elif 440 <= l < 490: r, g, b = 0.0, (l - 440) / 50, 1.0
    elif 490 <= l < 510: r, g, b = 0.0, 1.0, (510 - l) / 20
    elif 510 <= l < 580: r, g, b = (l - 510) / 70, 1.0, 0.0
    elif 580 <= l < 645: r, g, b = 1.0, (645 - l) / 65, 0.0
    else:                r, g, b = 1.0, 0.0, 0.0
    f = (0.3 + 0.7 * (l - 380) / 40 if l < 420 else 0.3 + 0.7 * (780 - l) / 80 if l > 700
         else 1.0)
    return np.array([r * f, g * f, b * f])

RGB = np.array([lam2rgb(l) for l in LAM])            # couleur de chaque longueur d'onde

def epsilon(nom, lam):
    pics = ESPECES[nom][0]
    lam = np.asarray(lam, dtype=float)
    return sum(e * np.exp(-0.5 * ((lam - l0) / s)**2) for l0, e, s in pics)

def A_mesuree(A_vraie):
    """Absorbance affichée par l'appareil (lumière parasite : plafond vers 2,5)."""
    T = 10**(-np.asarray(A_vraie))
    return -np.log10((T + PARASITE) / (1 + PARASITE))

def couleur_solution(nom, C, l=1.0):
    """Couleur perçue : lumière blanche × transmittance, ramenée en RVB."""
    T = 10**(-epsilon(nom, LAM) * l * C)
    rgb = (RGB * T[:, None]).sum(axis=0) / RGB.sum(axis=0)
    return tuple(np.clip(rgb, 0, 1))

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
titre = fig.suptitle("Spectrophotométrie : absorbance et loi de Beer-Lambert", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_app = fig.add_axes([0.02, 0.58, 0.46, 0.33])
ax_sp = fig.add_axes([0.54, 0.60, 0.44, 0.31])
ax_cal = fig.add_axes([0.54, 0.13, 0.44, 0.37])
ax_inf = fig.add_axes([0.02, 0.33, 0.46, 0.21])

# --- Le spectrophotomètre (décor)
ax_app.set_xlim(0, 10); ax_app.set_ylim(0, 4); ax_app.axis('off')
ax_app.set_title("Le spectrophotomètre", fontsize=10, color='white', pad=4)
ax_app.add_patch(mpl.patches.Circle((0.6, 2), 0.35, facecolor='#fdfefe', edgecolor='#aaa',
                                    zorder=3))
ax_app.text(0.6, 1.3, 'lampe\n(lumière blanche)', color='#aaa', fontsize=8, ha='center',
            va='top')
ax_app.annotate('', xy=(1.95, 2), xytext=(1.0, 2),
                arrowprops=dict(arrowstyle='-|>', color='white', lw=3))
ax_app.add_patch(mpl.patches.Polygon([[2.0, 1.4], [2.7, 1.4], [2.35, 2.6]], facecolor='#aed6f1',
                                     alpha=0.6, edgecolor='white', zorder=3))
ax_app.text(2.35, 1.3, 'prisme', color='#aaa', fontsize=8, ha='center', va='top')
for l, dy in zip(np.linspace(400, 750, 8), np.linspace(0.65, -0.65, 8)):
    ax_app.plot([2.6, 3.55], [2.0, 2.0 + dy], color=lam2rgb(l), lw=1.5, alpha=0.8)
ax_app.add_patch(mpl.patches.Rectangle((3.6, 1.15), 0.12, 0.75, facecolor='#555', zorder=4))
ax_app.add_patch(mpl.patches.Rectangle((3.6, 2.1), 0.12, 0.75, facecolor='#555', zorder=4))
ax_app.text(3.66, 1.05, 'fente', color='#aaa', fontsize=8, ha='center', va='top')
ax_app.add_patch(mpl.patches.Rectangle((8.4, 1.3), 1.2, 1.4, facecolor='#1c2833',
                                       edgecolor='#aaa', zorder=3))
ax_app.text(9.0, 1.2, 'détecteur', color='#aaa', fontsize=8, ha='center', va='top')
c_app = Calque(anim, ax_app)

# --- Spectre
ax_sp.set_facecolor('#080818')
ax_sp.set_title("Spectre d'absorption A = f(λ)  (cuve actuelle)", fontsize=10, color='white',
                pad=4)
ax_sp.set_xlim(380, 780); ax_sp.set_ylim(0, 2.8)
ax_sp.set_xlabel("λ (nm)", fontsize=9, color='#aaa')
ax_sp.set_ylabel("A", fontsize=9, color='#aaa')
ax_sp.tick_params(colors='#aaa', labelsize=8)
ax_sp.grid(True, alpha=0.15, color='#444')
for sp in ax_sp.spines.values(): sp.set_edgecolor('#333')
ax_sp.imshow(RGB[None, :, :], extent=[380, 780, 0, 0.08], aspect='auto', zorder=1)
ax_sp.set_xlim(380, 780); ax_sp.set_ylim(0, 2.8)
spectre, = ax_sp.plot([], [], color='white', lw=2.2, zorder=3)
anim.ajouter(spectre)
c_sp = Calque(anim, ax_sp)

# --- Droite d'étalonnage
ax_cal.set_facecolor('#080818')
ax_cal.set_title("Dosage par étalonnage : A = f(C)", fontsize=10, color='white', pad=4)
ax_cal.set_ylabel("A", fontsize=9, color='#aaa')
ax_cal.tick_params(colors='#aaa', labelsize=8)
ax_cal.grid(True, alpha=0.15, color='#444')
for sp in ax_cal.spines.values(): sp.set_edgecolor('#333')
ax_cal.set_ylim(0, 2.8)
c_cal = Calque(anim, ax_cal)

ax_inf.set_facecolor('#0d0d20')
ax_inf.set_xticks([]); ax_inf.set_yticks([])
for sp in ax_inf.spines.values(): sp.set_edgecolor('#333')
c_inf = Calque(anim, ax_inf)

# ============================================================
# WIDGETS
# ============================================================

axs = [fig.add_axes([0.13, y, 0.33, 0.022]) for y in (0.26, 0.22, 0.18)]
for a in axs:
    a.set_facecolor('#0d0d20')
sl_lam = Slider(axs[0], 'λ choisie (nm)', 380, 780, valinit=664, valstep=1, color='#888')
sl_C = Slider(axs[1], 'Concentration C', 0, 30, valinit=10, valstep=0.5, color='#5dade2')
sl_l = Slider(axs[2], 'Largeur de cuve l (cm)', 0.5, 2.0, valinit=1.0, valstep=0.5,
              color='#aaa')
for sl in (sl_lam, sl_C, sl_l):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)
    if hasattr(sl, 'vline'):
        sl.vline.set_visible(False)         # (repère de la valeur initiale inutile ici)

ax_r = fig.add_axes([0.02, 0.02, 0.20, 0.12])
ax_r.set_facecolor('#0d0d20')
ax_r.set_title("Espèce colorée", fontsize=9, color='white', pad=3, loc='left')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(ESPECES), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(8.5)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

boutons = {}
for k, (cle, txt, coul) in enumerate([('mesurer', 'Mesurer cet étalon', '#1f4e79'),
                                      ('inconnue', 'Solution inconnue', '#922b21'),
                                      ('effacer', 'Effacer', '#333344')]):
    ax_b = fig.add_axes([0.24 + 0.083 * k, 0.05, 0.078, 0.06])
    b = sans_blit(Button, ax_b, txt, color=coul, hovercolor=coul)
    b.label.set_color('white'); b.label.set_fontsize(8.5)
    boutons[cle] = b

# ============================================================
# ÉTAT ET CALCULS
# ============================================================

etat = {'espece': list(ESPECES)[0], 'points': [], 'inconnue': None, 'vue': False,
        'reglage_points': None}

def unite():
    return ESPECES[etat['espece']][1], ESPECES[etat['espece']][2]

def C_molaire():
    return sl_C.val * unite()[1]

def mesure(C_mol):
    """Absorbance lue à la longueur d'onde et avec la cuve choisies."""
    return float(A_mesuree(epsilon(etat['espece'], sl_lam.val) * sl_l.val * C_mol))

def changer_espece(nom):
    etat['espece'] = nom
    pics, u, f, cmax, pas, c_init = ESPECES[nom]
    lam_max = LAM[np.argmax(epsilon(nom, LAM))]
    sl_C.valmax = cmax; sl_C.ax.set_xlim(0, cmax)
    sl_C.valstep = pas
    sl_C.label.set_text(f'Concentration C ({u})')
    ax_cal.set_xlim(0, cmax)
    ax_cal.set_xlabel(f"C ({u})", fontsize=9, color='#aaa')
    sl_C.set_val(c_init)
    sl_lam.set_val(int(lam_max))
    effacer()
    anim.tout_redessiner()

# ============================================================
# TRACÉS
# ============================================================

def tout_tracer(val=None):
    nom = etat['espece']
    u, f = unite()
    C = C_molaire()
    l, lam = sl_l.val, sl_lam.val
    eps = float(epsilon(nom, lam))
    A_vraie = eps * l * C
    A = float(A_mesuree(A_vraie))
    T = 10**(-A)
    coul_sol = couleur_solution(nom, C, l)
    coul_lam = tuple(lam2rgb(lam))
    lam_max = LAM[np.argmax(epsilon(nom, LAM))]

    # --- Appareil
    c = c_app
    c.debut()
    c.rectangle(3.72, 1.9, 1.48, 0.2, facecolor=coul_lam, alpha=0.95, zorder=2)
    c.rectangle(5.2, 1.0, 0.9, 2.0, facecolor=coul_sol, edgecolor='white', lw=1.5, zorder=3)
    c.texte(5.65, 0.85, f'cuve (l = {l:g} cm)', color='#aaa', fontsize=8, ha='center', va='top')
    c.rectangle(6.1, 1.9, 2.3, 0.2, facecolor=coul_lam, alpha=max(0.95 * T, 0.03), zorder=2)
    c.texte(4.45, 2.25, 'I0', color='white', fontsize=10, ha='center', fontweight='bold')
    c.texte(7.25, 2.25, 'I', color='white', fontsize=10, ha='center', fontweight='bold')
    c.texte(9.0, 2.35, f'I/I0 = {100 * T:.1f} %', color='#2ecc71', fontsize=9, ha='center',
            family='monospace', zorder=5)
    c.texte(9.0, 1.75, f'A = {A:.3f}', color='#2ecc71', fontsize=11, ha='center',
            family='monospace', fontweight='bold', zorder=5)
    c.texte(4.45, 3.3, f'λ = {lam:.0f} nm', color=coul_lam, fontsize=10, ha='center',
            fontweight='bold')
    c.texte(5.65, 3.3, 'solution', color=coul_sol, fontsize=10, ha='left', fontweight='bold')
    c.fin()

    # --- Spectre
    A_spec = A_mesuree(epsilon(nom, LAM) * l * C)
    spectre.set_data(LAM, A_spec)
    c = c_sp
    c.debut()
    c.vligne(lam, color=coul_lam, lw=2)
    c.ligne([lam], [A], 'o', color='white', ms=8, zorder=5)
    c.vligne(lam_max, color='#f1c40f', lw=1, ls=':')
    c.texte(lam_max + 4, 2.62, f'λmax = {lam_max:.0f} nm', color='#f1c40f', fontsize=8.5)
    c.fin()

    # --- Étalonnage
    c = c_cal
    c.debut()
    pts = etat['points']
    cmax = ESPECES[nom][3]
    if pts:
        cs = np.array([p[0] for p in pts]); As = np.array([p[1] for p in pts])
        c.ligne(cs, As, 'o', color='#5dade2', ms=8, zorder=5)
        lin = As < 1.5                                   # domaine où la loi est valable
        if lin.sum() >= 2:
            k = (cs[lin] * As[lin]).sum() / (cs[lin]**2).sum()   # droite passant par O
            c.ligne([0, cmax], [0, k * cmax], color='#5dade2', lw=1.4, ls='--')
            c.texte(0.03 * cmax, 2.55, f'droite : A = k·C avec k = {k:.3g} L/{u.split("/")[0]}',
                    color='#5dade2', fontsize=9)
            etat['k'] = k
        else:
            etat['k'] = None
        if (As > 1.5).any():
            c.texte(0.97 * cmax, 0.25, 'A > 1,5 : les points s\'écartent\nde la droite '
                    '(loi non valable)', color='#e74c3c', fontsize=8.5, ha='right')
    if etat['inconnue'] is not None:
        Ai = mesure(etat['inconnue'])
        c.hligne(Ai, color='#e74c3c', lw=1.2, ls=':')
        c.texte(0.03 * cmax, Ai + 0.06, f'solution inconnue : A = {Ai:.3f}', color='#e74c3c',
                fontsize=9)
        if etat.get('k'):
            Ci = Ai / etat['k']
            c.ligne([Ci, Ci], [0, Ai], color='#e74c3c', lw=1.2, ls=':')
            c.ligne([Ci], [Ai], 'o', color='#e74c3c', ms=9, zorder=6)
            c.texte(Ci + 0.01 * cmax, 0.08, f'C = {Ci:.3g} {u}', color='#e74c3c', fontsize=9,
                    fontweight='bold')
    c.fin()

    # --- Informations
    c = c_inf
    c.debut()
    Tr = ax_inf.transAxes
    lignes = [
        (f"A = ε × l × C = {eps:.3g} × {l:g} × {C:.3g} = {A_vraie:.3f}"
         + (f"   (appareil : {A:.3f})" if abs(A - A_vraie) > 0.01 else ''), 'white', 10, 'bold'),
        (f"ε({lam:.0f} nm) = {eps:.3g} L·mol⁻¹·cm⁻¹  ;  à λmax = {lam_max:.0f} nm : "
         f"ε = {float(epsilon(nom, lam_max)):.3g}", '#ccc', 9.5, 'normal'),
        (f"La solution absorbe surtout vers {lam_max:.0f} nm : elle a la couleur "
         "complémentaire.", '#ccc', 9.5, 'normal'),
    ]
    if abs(lam - lam_max) > 15:
        lignes.append(("Vous n'êtes pas à λmax : la mesure est moins sensible.", '#e67e22', 9.5,
                       'bold'))
    if etat['points'] and etat['reglage_points'] != (lam, l):
        lignes.append(("Attention : λ ou l a changé depuis les mesures des étalons !",
                       '#e74c3c', 9.5, 'bold'))
    if etat['vue'] and etat['inconnue'] is not None:
        lignes.append((f"Valeur vraie de l'inconnue : C = {etat['inconnue'] / f:.3g} {u}",
                       '#e67e22', 9.5, 'bold'))
    y = 0.9
    for txt, col, taille, poids in lignes:
        c.texte(0.02, y, txt, transform=Tr, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.19
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def mesurer(event):
    if etat['points'] and etat['reglage_points'] != (sl_lam.val, sl_l.val):
        etat['points'] = []                         # nouveaux réglages : nouvelle série
    etat['reglage_points'] = (sl_lam.val, sl_l.val)
    etat['points'].append((sl_C.val, mesure(C_molaire())))
    tout_tracer()

def inconnue(event):
    if etat['inconnue'] is None or etat['vue']:
        cmax = ESPECES[etat['espece']][3] * unite()[1]
        etat['inconnue'] = float(np.random.uniform(0.15, 0.75) * cmax)
        etat['vue'] = False
    else:
        etat['vue'] = True                          # 2e clic : on révèle la valeur
    boutons['inconnue'].label.set_text('Révéler la valeur' if not etat['vue']
                                       else 'Nouvelle inconnue')
    tout_tracer()

def effacer(event=None):
    etat.update(points=[], inconnue=None, vue=False, k=None, reglage_points=None)
    boutons['inconnue'].label.set_text('Solution inconnue')
    tout_tracer()

anim.ajouter(boutons['inconnue'].label, lent=True)
for sl in (sl_lam, sl_C, sl_l):
    sl.on_changed(tout_tracer)
radio.on_clicked(changer_espece)
boutons['mesurer'].on_clicked(mesurer)
boutons['inconnue'].on_clicked(inconnue)
boutons['effacer'].on_clicked(effacer)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
changer_espece(list(ESPECES)[0])
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

BLEU = list(ESPECES)[0]

def depart(C=10):
    if etat['espece'] != BLEU:
        radio.set_active(0)
    effacer()
    sl_l.set_val(1.0); sl_lam.set_val(664); sl_C.set_val(C)

def gamme(lam=664, Cs=(5, 10, 15, 20)):
    depart()
    sl_lam.set_val(lam)
    for C in Cs:
        sl_C.set_val(C)
        mesurer(None)

ETAPES = [
    dict(titre="1. L'absorbance",
         texte="Le spectrophotomètre envoie une lumière de longueur d'onde λ choisie à travers la cuve et "
               "mesure l'intensité transmise I. Plus la solution absorbe, plus I est faible devant I0 : "
               "l'absorbance A est grande.",
         eq=r"$A = \log\dfrac{I_0}{I}$",
         action=depart, cible=lambda: (ax_app, 9.0, 1.75), duree=13),
    dict(titre="2. Le spectre d'absorption",
         texte="En faisant varier λ on obtient le spectre A = f(λ). Le bleu de méthylène absorbe surtout "
               "vers 664 nm (orange-rouge) : c'est λmax.",
         eq=r"$\lambda_{max} = 664\ \mathrm{nm}$",
         cible=lambda: (ax_sp, 664, 2.0), duree=13),
    dict(titre="3. Couleur de la solution",
         texte="La solution absorbe l'orange-rouge et laisse passer le reste : elle apparaît bleue, la "
               "couleur complémentaire (étoile chromatique). La couleur de la cuve est calculée à partir "
               "de la lumière transmise.",
         eq=r"absorbe le rouge $\Rightarrow$ paraît bleue",
         cible=lambda: (ax_app, 5.65, 2.0), duree=13),
    dict(titre="4. La loi de Beer-Lambert",
         texte="À λ fixée, l'absorbance est proportionnelle à la concentration C et à la largeur de cuve l. "
               "ε, le coefficient d'absorption molaire, dépend de l'espèce et de λ.",
         eq=r"$A = \varepsilon\,\ell\,C$",
         cible=lambda: (ax_inf, 0.3, 0.85), duree=13),
    dict(titre="5. La droite d'étalonnage",
         texte="On mesure l'absorbance de solutions étalons de concentrations connues (5, 10, 15, 20 µmol/L) "
               "à λmax. Les points sont alignés sur une droite passant par l'origine : A = k·C.",
         eq=r"$A = k\,C$",
         action=gamme, cible=lambda: (ax_cal, 15, 1.2), duree=14),
    dict(titre="6. Doser une solution inconnue",
         texte="On mesure l'absorbance de la solution inconnue et on lit sa concentration sur la droite "
               "(ou on la calcule). Le second clic sur le bouton révèle la valeur vraie.",
         eq=r"$C = \dfrac{A}{k}$",
         action=lambda: inconnue(None), cible=lambda: (ax_cal, 3, 0.3), duree=14),
    dict(titre="7. Pourquoi mesurer à λmax ?",
         texte="Même gamme à 560 nm : la droite est beaucoup moins pentue. Une petite erreur sur A donne "
               "une grande erreur sur C : la mesure est moins précise. À λmax, la sensibilité est maximale.",
         eq=r"$\lambda \neq \lambda_{max} \;\Rightarrow\; k \searrow$",
         action=lambda: gamme(lam=560), cible=lambda: (ax_cal, 15, 0.3), duree=14),
    dict(titre="8. Les limites de la loi",
         texte="Aux fortes concentrations (A > 1,5 environ), les points s'écartent de la droite : la loi de "
               "Beer-Lambert n'est valable que pour des solutions diluées. Il faut alors diluer.",
         eq=r"$A > 1{,}5 \;\Rightarrow\;$ diluer",
         action=lambda: gamme(Cs=(5, 10, 15, 20, 25, 30)), cible=lambda: (ax_cal, 27, 2.1),
         duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(lambda dt: None)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Bleu de méthylène : où est λmax ? Quelle couleur absorbe-t-il ?
#    Vérifiez avec l'étoile chromatique que la solution est bleue.
# 2. Faites une gamme d'étalons (5, 10, 15, 20 µmol/L) à λmax, puis
#    « Solution inconnue » : lisez sa concentration sur la droite.
#    Vérifiez avec « Révéler la valeur ».
# 3. Recommencez à 550 nm : la droite est moins pentue (moins sensible).
# 4. Doublez la largeur de la cuve : l'absorbance double (A ∝ l).
# 5. Concentrations fortes : au-delà de A ≈ 1,5 les points ne sont plus
#    alignés. Il faut alors diluer la solution.
