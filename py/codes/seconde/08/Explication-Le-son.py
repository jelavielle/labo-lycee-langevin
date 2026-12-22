# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Le son — émission, propagation, fréquence, timbre, niveau
# Niveau : Seconde (C8 : le son)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - Un son est produit par la vibration d'un objet (membrane du
#   haut-parleur) ; il se propage de proche en proche dans un milieu
#   matériel (compressions et dilatations de l'air), pas dans le vide.
# - Vitesse dans l'air : v ≈ 340 m/s ;  v = d / Δt
# - Signal périodique : période T, fréquence f = 1/T (en Hz)
#   hauteur : grave (f faible) ou aigu (f élevée) ; audible : 20 Hz à 20 kHz
# - Timbre : un son complexe = fondamental (f) + harmoniques (2f, 3f…)
# - Intensité sonore : niveau L en décibels (dB) ; danger au-delà de 85 dB.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

TIMBRES = {   # amplitudes relatives des harmoniques 1, 2, 3, ...
    'Diapason (son pur)': [1.0],
    'Flûte': [1.0, 0.35, 0.12, 0.05],
    'Clarinette': [1.0, 0.05, 0.6, 0.04, 0.35, 0.03, 0.2],
    'Violon': [1.0, 0.7, 0.55, 0.45, 0.35, 0.3, 0.2, 0.15],
}
V_SON = 340.0
F_LIST = [20, 50, 110, 220, 440, 880, 1760, 5000, 10000, 20000]
rng = np.random.default_rng(3)
NX, NY = 46, 9
X0 = np.repeat(np.linspace(1.5, 13.5, NX), NY).reshape(NX, NY).T.ravel()
Y0 = np.tile(np.linspace(0.6, 4.4, NY), NX) + rng.uniform(-0.05, 0.05, NX * NY)
X0 = X0 + rng.uniform(-0.02, 0.02, NX * NY)

def fmt(v, n=1):
    return f"{v:.{n}f}".replace('.', ',')

def ffmt(f):
    return (f"{f / 1e3:.3g} kHz" if f >= 1000 else f"{f:.3g} Hz").replace('.', ',')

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
titre = fig.suptitle("Le son : une onde qui se propage dans la matière", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_p = fig.add_axes([0.02, 0.60, 0.62, 0.32])
ax_o = fig.add_axes([0.05, 0.28, 0.34, 0.25])
ax_s = fig.add_axes([0.43, 0.28, 0.21, 0.25])
ax_n = fig.add_axes([0.67, 0.60, 0.05, 0.32])
ax_i = fig.add_axes([0.75, 0.05, 0.24, 0.87])
ax_p.set_facecolor('#0b1a2a'); ax_p.set_xticks([]); ax_p.set_yticks([])
ax_p.set_xlim(0, 14); ax_p.set_ylim(0, 5)
for sp in ax_p.spines.values(): sp.set_edgecolor('#333')
ax_p.set_title("Propagation : les couches d'air se compriment et se dilatent (ralenti)", fontsize=10,
               color='white', pad=4)
for ax in (ax_o, ax_s):
    ax.set_facecolor('#03140c')
    ax.tick_params(colors='#aaa', labelsize=7.5)
    ax.grid(True, alpha=0.2, color='#145a32')
    for sp in ax.spines.values(): sp.set_edgecolor('#1e8449')
ax_o.set_title("Signal reçu par le microphone", fontsize=9.5, color='white', pad=3)
ax_o.set_xlabel("t (ms)", fontsize=8, color='#aaa', labelpad=1)
ax_o.set_ylim(-2.2, 2.2); ax_o.set_yticks([])
ax_s.set_title("Spectre", fontsize=9.5, color='white', pad=3)
ax_s.set_xlabel("f (Hz)", fontsize=8, color='#aaa', labelpad=1)
ax_s.set_ylim(0, 1.15); ax_s.set_yticks([])
ax_n.set_facecolor('#0d0d20'); ax_n.set_xticks([])
ax_n.set_ylim(0, 140); ax_n.set_xlim(0, 1)
ax_n.tick_params(colors='#aaa', labelsize=7.5)
ax_n.set_title("L (dB)", fontsize=9, color='white', pad=3)
for y0, y1, col in ((0, 85, '#1e8449'), (85, 120, '#e67e22'), (120, 140, '#c0392b')):
    ax_n.add_patch(mpl.patches.Rectangle((0, y0), 1, y1 - y0, facecolor=col, alpha=0.35))
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
pts, = ax_p.plot([], [], 'o', color='#85c1e9', ms=3, ls='none')
sig, = ax_o.plot([], [], color='#f1c40f', lw=2)
anim.ajouter(pts, sig)
c_p, c_o, c_s, c_n, c_i = (Calque(anim, a) for a in (ax_p, ax_o, ax_s, ax_n, ax_i))

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.02, 0.03, 0.15, 0.17]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
ax_r.set_title('timbre', fontsize=8.5, color='white', pad=2)
radio = sans_blit(RadioButtons, ax_r, list(TIMBRES), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(8.5)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
a1 = fig.add_axes([0.26, 0.15, 0.25, 0.022]); a1.set_facecolor('#0d0d20')
sl_f = Slider(a1, 'fréquence', 0, len(F_LIST) - 1, valinit=4, valstep=1, color='#f1c40f')
a2 = fig.add_axes([0.26, 0.10, 0.25, 0.022]); a2.set_facecolor('#0d0d20')
sl_L = Slider(a2, 'niveau (dB)', 20, 130, valinit=70, valstep=1, color='#e67e22')
for s in (sl_f, sl_L):
    s.label.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)
sl_f.valtext.set_visible(False)
etiq = fig.text(0.515, 0.161, '', color='white', fontsize=9, va='center')
anim.ajouter(etiq, lent=True)
sl_L.valtext.set_color('white')
axb = fig.add_axes([0.26, 0.03, 0.12, 0.045])
btn = sans_blit(Button, axb, 'Milieu : air', color='#2c2c54', hovercolor='#2c2c54')
btn.label.set_color('white')
anim.ajouter(btn.label, lent=True)

etat = {'timbre': 'Diapason (son pur)', 'vide': False, 't': 0.0}

def onde(timbre, f, t):
    a = TIMBRES[timbre]
    s = sum(ak * np.sin(2 * np.pi * (k + 1) * f * t) for k, ak in enumerate(a))
    u = np.linspace(0, 1 / f, 400)
    m = np.abs(sum(ak * np.sin(2 * np.pi * (k + 1) * f * u) for k, ak in enumerate(a))).max()
    return s / m

def recadrer(v=None):
    f = F_LIST[int(sl_f.val)]
    ax_o.set_xlim(0, 3 / f * 1e3)
    ax_s.set_xlim(0, f * 9)
    anim.tout_redessiner()

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    etat['t'] += dt
    t = etat['t']
    f = F_LIST[int(sl_f.val)]
    Lr = sl_L.val
    amp = 0.2 + 1.7 * (Lr - 20) / 110
    # --- propagation (ralentie : longueur d'onde affichée fixée par f relative)
    lam = 4.5 * (440 / f)**0.5                   # longueur d'onde affichée
    k = 2 * np.pi / lam
    w = 2 * np.pi * 0.8
    c = c_p
    c.debut()
    xm = 1.0 + 0.12 * amp * np.sin(w * t)
    c.polygone([[0.2, 1.2], [0.7, 1.6], [0.7, 3.4], [0.2, 3.8]], facecolor='#566573', edgecolor='#aab7b8', lw=1)
    c.ligne([xm, xm], [0.9, 4.1], color='#f1c40f', lw=4)
    c.texte(0.6, 4.6, 'haut-parleur', color='#aaa', fontsize=8.5, ha='center')
    if not etat['vide']:
        dxp = 0.5 * min(amp, 1.2) * np.sin(w * t - k * (X0 - 1.0))
        actif = (X0 - 1.0) < 1.2 * t * lam * 0.8 + 0.5
        pts.set_data(X0 + dxp * actif, Y0)
        c.texte(13.8, 4.75, 'air', color='#85c1e9', fontsize=9, ha='right', va='top')
        c.ligne([13.2], [2.5], 'D', color='#bbb', ms=10)
        c.texte(13.2, 1.9, 'micro', color='#aaa', fontsize=8.5, ha='center', va='top')
    else:
        pts.set_data([], [])
        c.texte(7.5, 2.5, "VIDE : pas de matière, le son ne se propage pas !", color='#e74c3c', fontsize=12,
                ha='center', fontweight='bold')
    c.fin()

    # --- oscillogramme
    ts = np.linspace(0, 3 / f, 500)
    recu = 0.0 if etat['vide'] else 1.0
    sig.set_data(ts * 1e3, recu * amp * onde(etat['timbre'], f, ts - t * 0.0005))
    c = c_o
    c.debut()
    if not etat['vide']:
        c.fleche(0, -1.9, 1 / f * 1e3, -1.9, style='<->', color='white', lw=1.2, taille=9)
        c.texte(0.5 / f * 1e3, -1.75, 'T', color='white', fontsize=10, ha='center')
    c.fin()

    # --- spectre
    c = c_s
    c.debut()
    if not etat['vide']:
        a = TIMBRES[etat['timbre']]
        for k_, ak in enumerate(a):
            c.ligne([(k_ + 1) * f] * 2, [0, ak], color='#f1c40f' if k_ == 0 else '#e67e22', lw=4)
        c.texte(f, 1.05, 'fondamental', color='#f1c40f', fontsize=8, ha='left')
    c.fin()

    # --- niveau sonore
    c = c_n
    c.debut()
    c.rectangle(0.2, 0, 0.6, Lr, facecolor='white', alpha=0.85)
    c.fin()
    etiq.set_text(ffmt(f))

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    if f < 20:
        dom = 'infrason (inaudible)'
    elif f > 20000:
        dom = 'ultrason (inaudible)'
    else:
        dom = 'audible (20 Hz – 20 kHz)'
    haut = 'grave' if f < 300 else ('médium' if f < 2000 else 'aigu')
    risque = ('sans danger' if Lr < 85 else 'DANGER pour l\'audition (> 85 dB)' if Lr < 120 else
              'seuil de douleur (120 dB) !')
    lignes = [
        ("Propagation", '#f1c40f', 11, 'bold', False),
        ("Le son a besoin d'un milieu matériel.", 'white', 9.5, 'normal', False),
        (r"$v = \dfrac{d}{\Delta t} \approx 340\ \mathrm{m/s}\ (\mathrm{air})$", 'white', 12.5, 'normal', True),
        ("", None, 0, '', False),
        ("Période et fréquence", '#f1c40f', 11, 'bold', False),
        (r"$f = \dfrac{1}{T} \qquad T = %s\ \mathrm{ms}$" % fmt(1e3 / f, 3 if f > 1000 else 2), 'white', 12.5,
         'normal', True),
        (f"f = {ffmt(f)} : son {haut}", 'white', 10, 'bold', False),
        (dom, '#2ecc71' if 20 <= f <= 20000 else '#e74c3c', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Timbre", '#f1c40f', 11, 'bold', False),
        ("son pur : une seule fréquence" if etat['timbre'].startswith('Diapason') else
         "son complexe : fondamental + harmoniques", 'white', 9.5, 'normal', False),
        ("même note (même f), timbres différents :", '#ccc', 9, 'normal', False),
        ("les harmoniques n'ont pas les mêmes amplitudes.", '#ccc', 9, 'normal', False),
        ("", None, 0, '', False),
        ("Niveau sonore", '#f1c40f', 11, 'bold', False),
        (f"L = {int(Lr)} dB : {risque}", '#2ecc71' if Lr < 85 else '#e74c3c', 9.5, 'bold', False),
        ("conversation 60 dB, concert 110 dB", '#aaa', 9, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.015
            continue
        c.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.07 if maths else 0.042
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_timbre(label):
    etat['timbre'] = label

def vide(event=None):
    etat['vide'] = not etat['vide']
    btn.label.set_text('Milieu : ' + ('vide' if etat['vide'] else 'air'))
    etat['t'] = 0.0

radio.on_clicked(on_timbre)
sl_f.on_changed(recadrer)
btn.on_clicked(vide)

# ============================================================
# LANCEMENT
# ============================================================

recadrer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(TIMBRES)

def regler(fi=4, L=70, timbre=0, vide_=False):
    if sl_f.val != fi:
        sl_f.set_val(fi)
    if sl_L.val != L:
        sl_L.set_val(L)
    radio.set_active(timbre)
    if etat['vide'] != vide_:
        vide()

ETAPES = [
    dict(titre="1. La production d'un son",
         texte="Un son est produit par un objet qui vibre : ici la membrane du haut-parleur, qui pousse et tire "
               "l'air en avant et en arrière.",
         eq=r"$\mathrm{vibration} \;\rightarrow\; \mathrm{son}$",
         action=lambda: regler(), cible=lambda: (ax_p, 1.0, 2.5), duree=11),
    dict(titre="2. La propagation",
         texte="La vibration se transmet de proche en proche aux couches d'air : zones comprimées et zones "
               "dilatées se propagent jusqu'au microphone. L'air, lui, ne fait qu'osciller sur place.",
         eq=r"$\mathrm{onde\ sonore} : \mathrm{compressions\ et\ dilatations}$",
         cible=lambda: (ax_p, 7.0, 2.5), duree=13),
    dict(titre="3. Pas de son dans le vide",
         texte="Sans matière, la vibration ne peut pas se transmettre : le son ne se propage pas dans le vide. Le "
               "microphone ne reçoit rien.",
         eq=r"$\mathrm{vide} \;\Rightarrow\; \mathrm{pas\ de\ propagation}$",
         action=lambda: regler(vide_=True), cible=lambda: (ax_p, 7.5, 2.5), duree=11),
    dict(titre="4. La vitesse du son",
         texte="Dans l'air, le son parcourt environ 340 mètres par seconde. Il va plus vite dans l'eau (1 500 m/s) "
               "et dans les solides.",
         eq=r"$v = \dfrac{d}{\Delta t} \approx 3{,}4 \times 10^2\ \mathrm{m/s}$",
         action=lambda: regler(), cible=lambda: (ax_i, 0.4, 0.85, 'axes'), duree=11),
    dict(titre="5. Période et fréquence",
         texte="Le signal du diapason est périodique : le motif se répète tous les T = 2,27 ms. La fréquence est le "
               "nombre de motifs par seconde.",
         eq=r"$f = \dfrac{1}{T} = \dfrac{1}{2{,}27 \times 10^{-3}} = 440\ \mathrm{Hz}$",
         cible=lambda: (ax_o, 1.1, -1.9), duree=12),
    dict(titre="6. La hauteur d'un son",
         texte="Plus la fréquence est grande, plus le son est aigu. À 110 Hz le son est grave ; à 1 760 Hz il est "
               "aigu.",
         eq=r"$f\ \nearrow \;\Rightarrow\; \mathrm{son\ plus\ aigu}$",
         action=lambda: regler(fi=2), cible=lambda: (ax_i, 0.4, 0.6, 'axes'), duree=11),
    dict(titre="7. Le domaine audible",
         texte="L'oreille humaine perçoit les sons de 20 Hz à 20 kHz. En dessous : infrasons ; au-dessus : "
               "ultrasons (utilisés par les chauves-souris et les échographies).",
         eq=r"$20\ \mathrm{Hz} \leq f_{audible} \leq 20\ \mathrm{kHz}$",
         action=lambda: regler(fi=9), cible=lambda: (ax_i, 0.4, 0.55, 'axes'), duree=11),
    dict(titre="8. Le timbre",
         texte="Une flûte et un violon jouant la même note ont la même fréquence fondamentale, mais leurs sons sont "
               "différents : leurs spectres n'ont pas les mêmes harmoniques. C'est le timbre.",
         eq=r"$f,\ 2f,\ 3f,\ \ldots \qquad \mathrm{fondamental} + \mathrm{harmoniques}$",
         action=lambda: regler(timbre=3), cible=lambda: (ax_s, 1760, 0.6), duree=13),
    dict(titre="9. Le niveau sonore",
         texte="L'intensité d'un son se mesure en décibels (dB) avec un sonomètre. Au-delà de 85 dB, une exposition "
               "prolongée abîme l'audition ; 120 dB est le seuil de douleur.",
         eq=r"$L > 85\ \mathrm{dB} \;\Rightarrow\; \mathrm{danger}$",
         action=lambda: regler(L=105, timbre=3), cible=lambda: (ax_n, 0.5, 105), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. La4 (440 Hz) : mesurez T sur l'oscillogramme. Vérifiez f = 1/T.
# 2. Passez de 220 Hz à 880 Hz : le son est-il plus grave ou plus aigu ?
# 3. Comparez le diapason et le violon pour la même note : qu'est-ce qui
#    change ? Qu'est-ce qui ne change pas ?
# 4. Quel niveau sonore est dangereux pour l'audition ?
# 5. Que se passe-t-il dans le vide ?
