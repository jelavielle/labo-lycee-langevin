# Créé par lavie, le 20/04/2026 en Python 3.7
# Amélioré le 04/10/2026 : animation fluide (décor construit une seule fois)

# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# CINETIQUE CHIMIQUE
# A  ->  P   (reactif A donne produit P)
# v = k * [A]^n
#
# Equation differentielle :
#   d[A]/dt = -k * [A]^n
#
# Solutions analytiques :
#   Ordre 0   : [A] = [A]0 - k*t
#   Ordre 1/2 : [A] = ([A]0^(1/2) - k*t/2)^2
#   Ordre 1   : [A] = [A]0 * exp(-k*t)
#   Ordre 3/2 : [A] = 1 / ([A]0^(-1/2) + k*t/2)^2
#   Ordre 2   : [A] = [A]0 / (1 + k*[A]0*t)
#   Ordre 3   : [A] = [A]0 / sqrt(1 + 2*k*[A]0^2*t)
#
# Linearisations :
#   Ordre 0   : [A] = f(t)        -> droite
#   Ordre 1   : ln([A]) = f(t)    -> droite, pente = -k
#   Ordre 2   : 1/[A] = f(t)      -> droite, pente = k
#
# Niveau : Terminale, CPGE, Licence
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# ============================================================
# FONCTIONNALITÉS :
#   - Animation fluide (blitting, temps réel)
#   - [A](t) et [P](t), vitesse v(t), linéarisation selon l'ordre
#   - Panneau : lois, valeurs en temps réel, schéma de particules A -> P
#   - Sliders k, [A]0, vitesse ; choix de l'ordre ; Pause / Reset
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox
import matplotlib.gridspec as gridspec

# ============================================================
# PARAMETRES
# ============================================================

ORDRES = {
    'Ordre 0'  : 0.0,
    'Ordre 1/2': 0.5,
    'Ordre 1'  : 1.0,
    'Ordre 3/2': 1.5,
    'Ordre 2'  : 2.0,
    'Ordre 3'  : 3.0,
}

COULEURS_ORDRE = {
    'Ordre 0'  : '#3498db',
    'Ordre 1/2': '#2ecc71',
    'Ordre 1'  : '#f1c40f',
    'Ordre 3/2': '#e67e22',
    'Ordre 2'  : '#e74c3c',
    'Ordre 3'  : '#9b59b6',
}

INFO_LOIS = {
    0.0: ("[A] = [A]0 - k.t",         "Pente = -k",
          "d[A]/dt = -k"),
    0.5: ("[A] = ([A]0^0.5 - k.t/2)²","linearise : [A]^0.5 = f(t)",
          "d[A]/dt = -k.[A]^(1/2)"),
    1.0: ("[A] = [A]0.exp(-k.t)",      "ln([A]/[A]0) = -k.t",
          "d[A]/dt = -k.[A]"),
    1.5: ("[A] = 1/([A]0^-0.5+k.t/2)²","linearise : [A]^(-1/2) = f(t)",
          "d[A]/dt = -k.[A]^(3/2)"),
    2.0: ("[A] = [A]0/(1+k.[A]0.t)",   "1/[A] - 1/[A]0 = k.t",
          "d[A]/dt = -k.[A]²"),
    3.0: ("[A] = [A]0/sqrt(1+2k.[A]0².t)", "1/[A]² - 1/[A]0² = 2k.t",
          "d[A]/dt = -k.[A]³"),
}

DUREE_ANIM = 20.0     # durée (s) d'une réaction complète à vitesse 1
N_PART = 15           # nombre de particules du schéma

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
# FIGURE
# ============================================================

fig = plt.figure(figsize=(17, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("", fontsize=11, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(2, 3, figure=fig,
                       left=0.04, right=0.99,
                       top=0.92, bottom=0.20,
                       wspace=0.32, hspace=0.42)

ax_conc   = fig.add_subplot(gs[0, 0:2])  # [A](t) et [P](t)
ax_vitesse= fig.add_subplot(gs[1, 0])    # v(t)
ax_lin    = fig.add_subplot(gs[1, 1])    # linearisation
ax_info   = fig.add_subplot(gs[0:2, 2]) # panneau + particules

# Sliders
ax_sk  = fig.add_axes([0.20, 0.13, 0.22, 0.025])
ax_sA0 = fig.add_axes([0.20, 0.08, 0.22, 0.025])
ax_sv  = fig.add_axes([0.20, 0.03, 0.22, 0.025])

for a in [ax_sk, ax_sA0, ax_sv]:
    a.set_facecolor('#0d0d20')

sl_k  = Slider(ax_sk,  'k  (constante de vitesse)', 0.01, 2.0,
               valinit=0.3, valstep=0.01, color='#e74c3c')
sl_A0 = Slider(ax_sA0, '[A]0  (conc. initiale mol/L)', 0.2, 3.0,
               valinit=1.0, valstep=0.1, color='#3498db')
sl_v  = Slider(ax_sv,  'Vitesse animation', 0.5, 5.0,
               valinit=1.5, valstep=0.1, color='#2ecc71')

for sl in [sl_k, sl_A0, sl_v]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

# Radio boutons ordre
ax_radio = fig.add_axes([0.50, 0.01, 0.16, 0.16])
ax_radio.set_facecolor('#0d0d20')
ax_radio.set_title("Ordre", fontsize=9, color='white')
radio = sans_blit(RadioButtons, ax_radio, list(ORDRES.keys()),
                  active=2, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_fontsize(9)
    lbl.set_color('white')

# Boutons
ax_btn = fig.add_axes([0.70, 0.07, 0.08, 0.06])
ax_rst = fig.add_axes([0.80, 0.07, 0.08, 0.06])
btn     = sans_blit(Button, ax_btn, 'Pause', color='#1a1a2e', hovercolor='#2a2a4e')
btn_rst = sans_blit(Button, ax_rst, 'Reset', color='#1a1a2e', hovercolor='#2a2a4e')
btn.label.set_color('white')
btn_rst.label.set_color('white')

etat = {
    'ordre' : 'Ordre 1',
    't'     : 0.0,
    'pause' : False,
    'scene' : None,      # données et éléments de la scène courante
}

# ============================================================
# CALCUL ANALYTIQUE
# ============================================================

def A_de_t(t, A0, k, n):
    """Concentration [A](t) selon l ordre n."""
    if n == 0.0:
        val = A0 - k * t
    elif n == 0.5:
        val_int = np.sqrt(A0) - k * t / 2.0
        val = val_int**2 if val_int > 0 else 0.0
    elif n == 1.0:
        val = A0 * np.exp(-k * t)
    elif n == 1.5:
        val_int = 1.0 / np.sqrt(A0) + k * t / 2.0
        val = 1.0 / val_int**2
    elif n == 2.0:
        val = A0 / (1.0 + k * A0 * t)
    elif n == 3.0:
        val = A0 / np.sqrt(1.0 + 2.0 * k * A0**2 * t)
    else:
        # Integration numerique (Euler) pour ordres quelconques
        dt = 0.001
        val = A0
        for _ in range(int(t / dt)):
            val = max(val - k * val**n * dt, 0)
    return max(val, 0.0)

def A_vecteur(t_arr, A0, k, n):
    return np.array([A_de_t(ti, A0, k, n) for ti in t_arr])

def t_demi_vie(A0, k, n):
    """Temps de demi-vie t(1/2) tel que [A] = [A]0/2."""
    if n == 0.0:
        return A0 / (2.0 * k)
    elif n == 0.5:
        return 2.0 * (np.sqrt(A0) - np.sqrt(A0/2.0)) / k
    elif n == 1.0:
        return np.log(2.0) / k
    elif n == 1.5:
        return 2.0 * (np.sqrt(2.0) - 1.0) / (k * np.sqrt(A0))
    elif n == 2.0:
        return 1.0 / (k * A0)
    elif n == 3.0:
        return 3.0 / (2.0 * k * A0**2)
    else:
        # Numerique
        target = A0 / 2.0
        t = 0.0; dt = 0.01; val = A0
        while val > target and t < 1e5:
            val = max(val - k * val**n * dt, 0)
            t += dt
        return t

def t_max_affichage(A0, k, n):
    """Temps pour que [A] tombe a 1% de [A]0 (formules exactes)."""
    if n == 0.0:
        return A0 * 0.99 / k
    elif n == 0.5:
        return 2.0 * (np.sqrt(A0) - np.sqrt(0.01 * A0)) / k
    elif n == 1.0:
        return np.log(100.0) / k
    elif n == 1.5:
        return 2.0 * (10.0 - 1.0) / (k * np.sqrt(A0))
    elif n == 2.0:
        return 99.0 / (k * A0)
    else:                                   # ordre 3
        return (1e4 - 1.0) / (2.0 * k * A0**2)

def linearisation(A_arr, A0, k, n):
    """Grandeur linéarisée, libellé, titre et pente théorique."""
    if n == 0.0:
        return A_arr, "[A]", "Ordre 0 : [A] = f(t)  (droite)", -k
    elif n == 0.5:
        return np.sqrt(A_arr), "[A]^(1/2)", "Ordre 1/2 : [A]^(1/2) = f(t)", -k / 2.0
    elif n == 1.0:
        return (np.log(A_arr / A0), "ln([A]/[A]0)",
                "Ordre 1 : ln([A]/[A]0) = -k.t  (droite)", -k)
    elif n == 1.5:
        return 1.0 / np.sqrt(A_arr), "1/[A]^(1/2)", "Ordre 3/2 : 1/[A]^(1/2) = f(t)", k / 2.0
    elif n == 2.0:
        return (1.0 / A_arr - 1.0 / A0, "1/[A] - 1/[A]0",
                "Ordre 2 : 1/[A] = f(t)  (droite, pente=k)", k)
    else:
        return (1.0 / A_arr**2 - 1.0 / A0**2, "1/[A]² - 1/[A]0²",
                "Ordre 3 : 1/[A]² = f(t)  (droite, pente=2k)", 2.0 * k)

# ============================================================
# CONSTRUCTION DE LA SCENE (une fois par réglage)
# ============================================================

def style_axe(ax, xlabel, ylabel, titre_ax, taille=8):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=taille - 1)
    ax.grid(True, alpha=0.15, color='#333')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlabel(xlabel, fontsize=taille, color='#aaa')
    ax.set_ylabel(ylabel, fontsize=taille, color='#aaa')
    ax.set_title(titre_ax, fontsize=9, color='white', pad=4)

def construire():
    """Dessine le décor fixe et crée les éléments animés."""
    nom = etat['ordre']
    n, col = ORDRES[nom], COULEURS_ORDRE[nom]
    k, A0 = sl_k.val, sl_A0.val
    for ax in (ax_conc, ax_vitesse, ax_lin, ax_info):
        ax.cla()

    t_max = t_max_affichage(A0, k, n)
    t_arr = np.linspace(0, t_max, 300)
    A_arr = A_vecteur(t_arr, A0, k, n)
    P_arr = A0 - A_arr
    v_arr = k * A_arr**n
    A_pos = np.maximum(A_arr, 1e-9)
    y_arr, ylabel, titre_lin, pente = linearisation(A_pos, A0, k, n)
    t12 = t_demi_vie(A0, k, n)
    sc = {'n': n, 'col': col, 'k': k, 'A0': A0, 'nom': nom, 't_max': t_max,
          't_arr': t_arr, 'A_arr': A_arr, 'P_arr': P_arr, 'v_arr': v_arr,
          'y_arr': y_arr, 't12': t12}
    el = {}

    # --- [A](t) et [P](t)
    style_axe(ax_conc, "Temps t", "Concentration (mol/L)",
              "[A](t)  et  [P](t) = [A]0 - [A](t)", 9)
    ax_conc.set_xlim(0, t_max * 1.05)
    ax_conc.set_ylim(0, A0 * 1.12)
    ax_conc.plot(t_arr, A_arr, color=col, lw=1.5, alpha=0.30)
    ax_conc.plot(t_arr, P_arr, color='#2ecc71', lw=1.5, alpha=0.30)
    el['A_prog'], = ax_conc.plot([], [], color=col, lw=2.5, label="[A](t) reactif")
    el['P_prog'], = ax_conc.plot([], [], color='#2ecc71', lw=2.5,
                                 label="[P](t) = [A]0 - [A]")
    if t12 < t_max:
        ax_conc.axvline(x=t12, color='#f39c12', lw=1.5, linestyle=':', alpha=0.8)
        ax_conc.axhline(y=A0/2, color='#f39c12', lw=1.0, linestyle=':', alpha=0.6)
        ax_conc.text(t12 * 1.01, A0 * 0.06, "t1/2=" + f"{t12:.3f}",
                     color='#f39c12', fontsize=7.5)
    el['A_pt'], = ax_conc.plot([], [], 'o', color=col, markersize=10, zorder=6)
    el['P_pt'], = ax_conc.plot([], [], 'o', color='#2ecc71', markersize=10, zorder=6)
    ax_conc.legend(fontsize=8, facecolor='#0d0d20',
                   labelcolor='white', edgecolor='#333', loc='center right')

    # --- Vitesse
    style_axe(ax_vitesse, "Temps t", "v = k.[A]^n", "Vitesse v(t)")
    ax_vitesse.set_xlim(0, t_max * 1.05)
    ax_vitesse.set_ylim(0, v_arr[0] * 1.15)
    ax_vitesse.plot(t_arr, v_arr, color=col, lw=2.0, alpha=0.35)
    el['v_prog'], = ax_vitesse.plot([], [], color=col, lw=2.5)
    el['v_pt'], = ax_vitesse.plot([], [], 'o', color=col, markersize=9, zorder=5)
    ax_vitesse.text(0.97, 0.92, "v0 = " + f"{k * A0**n:.4f}",
                    transform=ax_vitesse.transAxes, color=col, fontsize=8, ha='right',
                    bbox=dict(boxstyle='round,pad=0.2', facecolor='#0a0a18',
                              edgecolor=col, alpha=0.9))

    # --- Linéarisation
    style_axe(ax_lin, "Temps t", ylabel, titre_lin)
    ax_lin.set_xlim(0, t_max * 1.05)
    ax_lin.plot(t_arr, y_arr, color=col, lw=1.5, alpha=0.30)
    ax_lin.plot([0, t_max], [y_arr[0], y_arr[0] + pente * t_max],
                color='white', lw=1.2, linestyle='--', alpha=0.5,
                label="pente = " + f"{pente:.4f}")
    el['lin_prog'], = ax_lin.plot([], [], color=col, lw=2.5)
    el['lin_pt'], = ax_lin.plot([], [], 'o', color=col, markersize=9, zorder=5)
    ax_lin.legend(fontsize=7, facecolor='#0d0d20', labelcolor='white', edgecolor='#333')

    # --- Panneau info
    ax_info.set_facecolor('#080818')
    ax_info.axis('off')
    ax_info.set_xlim(0, 10)
    ax_info.set_ylim(0, 10)
    ax_info.text(5, 9.7, nom, ha='center', va='top',
                 color=col, fontsize=14, fontweight='bold')
    infos_loi = INFO_LOIS.get(n, ("", "", ""))
    ax_info.text(5, 9.15, infos_loi[2], ha='center', va='top', color='#aaa', fontsize=8.5,
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='#0d1b2a',
                           edgecolor='#555', alpha=0.9))
    ax_info.text(5, 8.55, infos_loi[0], ha='center', va='top', color=col, fontsize=8.5,
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='#0a0a18',
                           edgecolor=col, alpha=0.9))
    ax_info.text(5, 7.95, infos_loi[1], ha='center', va='top', color='white', fontsize=8,
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='#0d0d20',
                           edgecolor='#555', alpha=0.9))
    noms = [("k", col), ("[A]0", '#3498db'), ("t actuel", 'white'), ("[A](t)", col),
            ("[P](t)", '#2ecc71'), ("v(t)", col), ("Avancement", '#f1c40f'),
            ("t(1/2)", '#f39c12')]
    el['vals'] = []
    y = 7.10; pas = 0.30
    for (label, c) in noms:
        ax_info.text(0.3, y, label + " :", ha='left', va='center',
                     color='#aaa', fontsize=8.5, zorder=5)
        el['vals'].append(ax_info.text(9.7, y, "", ha='right', va='center',
                                       color=c, fontsize=8.5, fontweight='bold', zorder=5))
        y -= pas

    # Schéma particules
    ax_info.add_patch(patches.FancyBboxPatch(
        (0.2, 0.3), 4.0, 3.0, boxstyle='round,pad=0.1',
        facecolor='#0d1b2a', edgecolor=col, lw=1.5, alpha=0.9))
    ax_info.text(2.2, 3.50, "Reactif A", ha='center', va='bottom',
                 color=col, fontsize=8, fontweight='bold')
    ax_info.add_patch(patches.FancyBboxPatch(
        (5.8, 0.3), 4.0, 3.0, boxstyle='round,pad=0.1',
        facecolor='#0d2a1a', edgecolor='#2ecc71', lw=1.5, alpha=0.9))
    ax_info.text(7.8, 3.50, "Produit P", ha='center', va='bottom',
                 color='#2ecc71', fontsize=8, fontweight='bold')
    ax_info.annotate("", xy=(5.6, 1.80), xytext=(4.4, 1.80),
                     arrowprops=dict(arrowstyle='->', color='white', lw=2.0))
    ax_info.text(5.0, 2.05, "v = k.[A]^n", ha='center', va='bottom',
                 color='white', fontsize=7.5)
    pos_A = [(0.5 + ((i*137)%34)/34*3.4, 0.45 + ((i*97) %25)/25*2.5) for i in range(N_PART)]
    pos_P = [(6.0 + ((i*113)%34)/34*3.5, 0.45 + ((i*79) %25)/25*2.5) for i in range(N_PART)]
    el['part_A'], el['part_P'] = [], []
    for liste, pos, c, lettre in ((el['part_A'], pos_A, col, "A"),
                                   (el['part_P'], pos_P, '#2ecc71', "P")):
        for (xi, yi) in pos:
            cercle = patches.Circle((xi, yi), 0.18, facecolor=c, alpha=0.85, zorder=5)
            ax_info.add_patch(cercle)
            txt = ax_info.text(xi, yi, lettre, ha='center', va='center',
                               color='white', fontsize=6, fontweight='bold', zorder=6)
            liste.append((cercle, txt))

    # Barre d'avancement
    ax_info.add_patch(patches.Rectangle((0.2, 0.05), 9.6, 0.18, facecolor='#222', alpha=0.8))
    el['barre'] = patches.Rectangle((0.2, 0.05), 0.0, 0.18, facecolor=col, alpha=0.85)
    ax_info.add_patch(el['barre'])
    el['barre_txt'] = ax_info.text(5.0, 0.14, "", ha='center', va='center', color='white',
                                   fontsize=7.5, fontweight='bold', zorder=6)

    # Suivi par l'animateur
    mobiles = [el[c] for c in ('A_prog', 'P_prog', 'A_pt', 'P_pt', 'v_prog', 'v_pt',
                               'lin_prog', 'lin_pt', 'barre', 'barre_txt')] + el['vals']
    for (c, t) in el['part_A'] + el['part_P']:
        mobiles += [c, t]
    anciens = etat['scene']['mobiles'] if etat['scene'] else []
    sc['el'], sc['mobiles'] = el, mobiles
    etat['scene'] = sc
    anim.remplacer(anciens, mobiles)

# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    sc = etat['scene']
    el, n, col, k, A0 = sc['el'], sc['n'], sc['col'], sc['k'], sc['A0']
    t_max = sc['t_max']
    if not etat['pause']:
        etat['t'] = min(etat['t'] + dt * t_max * sl_v.val / DUREE_ANIM, t_max)
    t_cur = etat['t']

    # Courbes jusqu'à t_cur
    i = np.searchsorted(sc['t_arr'], t_cur, side='right')
    t_arr = sc['t_arr']
    el['A_prog'].set_data(t_arr[:i], sc['A_arr'][:i])
    el['P_prog'].set_data(t_arr[:i], sc['P_arr'][:i])
    el['v_prog'].set_data(t_arr[:i], sc['v_arr'][:i])
    el['lin_prog'].set_data(t_arr[:i], sc['y_arr'][:i])

    # Points courants
    A_cur = A_de_t(t_cur, A0, k, n)
    P_cur = A0 - A_cur
    v_cur = k * A_cur**n
    el['A_pt'].set_data([t_cur], [A_cur])
    el['P_pt'].set_data([t_cur], [P_cur])
    el['v_pt'].set_data([t_cur], [v_cur])
    y_cur = linearisation(np.array([max(A_cur, 1e-9)]), A0, k, n)[0][0]
    el['lin_pt'].set_data([t_cur], [y_cur])

    # Valeurs du panneau
    avancement = min((A0 - A_cur) / A0, 1.0) if A0 > 0 else 0
    valeurs = [f"{k:.4f}", f"{A0:.3f} mol/L", f"{t_cur:.3f}", f"{A_cur:.4f} mol/L",
               f"{P_cur:.4f} mol/L", f"{v_cur:.5f} mol/L/t", f"{avancement:.1%}",
               f"{sc['t12']:.4f}"]
    for txt, v in zip(el['vals'], valeurs):
        txt.set_text(v)

    # Particules : seules celles dont la visibilité change sont redessinées
    n_A = max(int(round(avancement * (-N_PART) + N_PART)), 0)
    for j, (c, t) in enumerate(el['part_A']):
        vis = j < n_A
        if c.get_visible() != vis:
            c.set_visible(vis); t.set_visible(vis)
    for j, (c, t) in enumerate(el['part_P']):
        vis = j < N_PART - n_A
        if c.get_visible() != vis:
            c.set_visible(vis); t.set_visible(vis)

    largeur = 9.6 * avancement
    if el['barre'].get_width() != largeur:
        el['barre'].set_width(largeur)
    el['barre_txt'].set_text(f"Avancement : {avancement:.0%}")

    titre.set_text(
        sc['nom'] + "   |   k=" + f"{k:.3f}" +
        "   [A]0=" + f"{A0:.2f}" +
        "   [A]=" + f"{A_cur:.4f}" +
        "   v=" + f"{v_cur:.5f}" +
        "   t=" + f"{t_cur:.3f}"
    )

def on_radio(label):
    etat['ordre'] = label
    etat['t']     = 0.0
    construire()

def on_btn(event):
    etat['pause'] = not etat['pause']
    btn.label.set_text('Play' if etat['pause'] else 'Pause')
    anim.tout_redessiner()

def on_reset(event):
    etat['t'] = 0.0

def on_slider(val):
    etat['t'] = 0.0
    construire()

radio.on_clicked(on_radio)
btn.on_clicked(on_btn)
btn_rst.on_clicked(on_reset)
for sl in [sl_k, sl_A0]:
    sl.on_changed(on_slider)

construire()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(k=0.3, A0=1.0, ordre=2):
    sl_v.set_val(1.5)
    radio.set_active(ordre)          # 2 = ordre 1
    sl_A0.set_val(A0); sl_k.set_val(k)
    etat['t'] = 0.0

def demi_reaction():
    sc = etat['scene']
    return ax_conc, sc['t12'], sc['A0'] / 2

ETAPES = [
    dict(titre="1. Suivre une transformation au cours du temps",
         texte="Le réactif A se transforme en produit P. La concentration [A] diminue au cours du temps, "
               "celle de P augmente : [P] = [A]0 − [A].",
         eq=r"$A \rightarrow P$",
         action=lambda: regler(), cible=lambda: (ax_conc, etat['t'], A_de_t(etat['t'], sl_A0.val,
                                                 sl_k.val, 1.0)), duree=13),
    dict(titre="2. La vitesse volumique de disparition",
         texte="La vitesse de disparition de A est l'opposé de la dérivée de [A] par rapport au temps : "
               "c'est la pente (changée de signe) de la tangente à la courbe [A](t). Elle diminue au cours "
               "du temps.",
         eq=r"$v = -\dfrac{d[A]}{dt}$",
         cible=lambda: (ax_vitesse, etat['t'], sl_k.val * A_de_t(etat['t'], sl_A0.val, sl_k.val,
                                                                 1.0)), duree=14),
    dict(titre="3. Une loi de vitesse d'ordre 1",
         texte="Pour beaucoup de réactions, la vitesse est proportionnelle à la concentration du réactif : "
               "on dit que la réaction suit une loi de vitesse d'ordre 1. k est la constante de vitesse "
               "(en s⁻¹).",
         eq=r"$v = k\,[A]$",
         cible=lambda: (ax_info, 5.0, 8.6), duree=13),
    dict(titre="4. L'évolution de [A]",
         texte="En résolvant l'équation différentielle d[A]/dt = −k[A], on obtient une décroissance "
               "exponentielle de la concentration du réactif.",
         eq=r"$[A](t) = [A]_0\,e^{-k t}$",
         action=lambda: regler(), cible=lambda: (ax_conc, 2.0, 0.55), duree=13),
    dict(titre="5. Le temps de demi-réaction",
         texte="C'est la durée au bout de laquelle la moitié du réactif limitant a été consommée : "
               "[A] = [A]0 / 2. Pour une réaction d'ordre 1, il ne dépend que de k.",
         eq=r"$t_{1/2} = \dfrac{\ln 2}{k}$",
         cible=demi_reaction, duree=14),
    dict(titre="6. Vérifier que l'ordre est 1",
         texte="Si la réaction est d'ordre 1, ln([A]/[A]0) est une fonction linéaire du temps : on obtient "
               "une droite de pente −k (graphique de linéarisation).",
         eq=r"$\ln\dfrac{[A]}{[A]_0} = -k\,t$",
         cible=lambda: (ax_lin, etat['scene']['t_max'] * 0.5, -sl_k.val * etat['scene']['t_max'] * 0.5),
         duree=14),
    dict(titre="7. Une réaction plus rapide",
         texte="On double k (plus haute température, catalyseur...) : la réaction est deux fois plus rapide, "
               "le temps de demi-réaction est divisé par 2.",
         eq=r"$k \times 2 \;\Rightarrow\; t_{1/2} \div 2$",
         action=lambda: regler(k=0.6), cible=demi_reaction, duree=13),
    dict(titre="8. t½ ne dépend pas de [A]0 (ordre 1)",
         texte="On double la concentration initiale : le temps de demi-réaction ne change pas. C'est une "
               "propriété caractéristique des réactions d'ordre 1.",
         eq=r"$t_{1/2}$ indépendant de $[A]_0$",
         action=lambda: regler(A0=2.0), cible=demi_reaction, duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D EXPLORATION
# ============================================================
# 1. Ordre 1 : la demi-vie t(1/2) = ln(2)/k est INDEPENDANTE de [A]0
#    Changez [A]0 : t(1/2) ne bouge pas. Caracteristique de l ordre 1.
#
# 2. Ordre 2 : t(1/2) = 1/(k*[A]0) depend de [A]0.
#    Doublez [A]0 : t(1/2) est divise par 2.
#
# 3. Ordre 0 : [A] diminue lineairement. La reaction s arrete
#    brutalement quand [A] = 0 (pas d extinction progressive).
#
# 4. La linearisation donne une DROITE uniquement pour l ordre correct.
#    Si on trace ln([A]) pour un ordre 2 : ce n est pas une droite.
#    Outil puissant pour identifier l ordre experimentalement.
#
# 5. Comparer ordre 1, 2, 3 avec meme k et [A]0 :
#    L ordre 3 ralentit beaucoup plus vite que l ordre 1.
#
# 6. Vérification à la main (ordre 1) : k = 0,30 ; t(1/2) = ln 2 / k
#    t(1/2) = 0,693 / 0,30 ≈ 2,31 : comparez avec le panneau.
