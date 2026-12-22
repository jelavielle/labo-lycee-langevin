# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Mouvement circulaire et repère de Frenet
# Niveau : Terminale spécialité (chapitre 6 : cinématique du point)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# Repère de Frenet (M ; u⃗t ; u⃗n) :
#   u⃗t tangent à la trajectoire (sens du mouvement)
#   u⃗n perpendiculaire, orienté vers le CENTRE du cercle
#
#   v⃗ = v·u⃗t
#   a⃗ = at·u⃗t + an·u⃗n   avec   at = dv/dt   et   an = v² / R
#
# Mouvement circulaire UNIFORME : v constante → at = 0 ;
#   a⃗ = (v²/R)·u⃗n n'est PAS nul : il est dirigé vers le centre.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons, Button
from matplotlib.transforms import Bbox

# ============================================================
# PARAMÈTRES
# ============================================================

UNIFORME = 'Uniforme (v constante)'
ACCELERE = 'Accélération tangentielle constante'
VARIABLE = 'Vitesse qui varie (augmente puis diminue)'
FENETRE = 10.0                    # secondes affichées sur les graphiques
CHRONO = 0.25                     # intervalle de la chronophotographie (s)
C_V, C_A, C_AT, C_AN = '#2ecc71', '#e74c3c', '#f39c12', '#bb8fce'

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
titre = fig.suptitle("Mouvement circulaire : vitesse et accélération dans le repère de Frenet",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_c = fig.add_axes([0.02, 0.22, 0.45, 0.70])
ax_v = fig.add_axes([0.53, 0.66, 0.27, 0.25])
ax_a = fig.add_axes([0.53, 0.30, 0.27, 0.28])
ax_i = fig.add_axes([0.83, 0.30, 0.16, 0.61])

ax_c.set_xlim(-3.3, 3.3); ax_c.set_ylim(-3.3, 3.3); ax_c.set_aspect('equal'); ax_c.axis('off')
ax_c.plot([0], [0], '+', color='#aaa', ms=10)
ax_c.text(0.08, -0.25, 'O', color='#aaa', fontsize=10)
cercle, = ax_c.plot([], [], color='#555', lw=1.5)
anim.ajouter(cercle)
c_c = Calque(anim, ax_c)

for ax, t, yl, lim in ((ax_v, "Valeur de la vitesse v(t)", "v (m/s)", (0, 6)),
                       (ax_a, "Coordonnées de l'accélération", "(m/s²)", (-3, 35))):
    ax.set_facecolor('#080818')
    ax.set_title(t, fontsize=10, color='white', pad=4)
    ax.set_xlim(-FENETRE, 0); ax.set_ylim(*lim)
    ax.set_ylabel(yl, fontsize=9, color='#aaa')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_v.tick_params(labelbottom=False)
ax_a.set_xlabel("t (s) — 0 = maintenant", fontsize=9, color='#aaa')
ax_a.axhline(0, color='#555', lw=0.8)
lig_v, = ax_v.plot([], [], color=C_V, lw=2.2)
lig_at, = ax_a.plot([], [], color=C_AT, lw=2.2, label='at = dv/dt')
lig_an, = ax_a.plot([], [], color=C_AN, lw=2.2, label='an = v²/R')
ax_a.legend(fontsize=8.5, facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
            loc='upper left')
anim.ajouter(lig_v, lig_at, lig_an)

ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
c_i = Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

axs = [fig.add_axes([0.12, y, 0.30, 0.022]) for y in (0.15, 0.11, 0.07)]
for a in axs:
    a.set_facecolor('#0d0d20')
sl_R = Slider(axs[0], 'Rayon R (m)', 0.5, 2.5, valinit=1.5, valstep=0.1, color='#aaa')
sl_v0 = Slider(axs[1], 'Vitesse v0 (m/s)', 0.5, 4.0, valinit=2.0, valstep=0.1, color=C_V)
sl_at = Slider(axs[2], 'Accélération at (m/s²)', -1.0, 1.0, valinit=0.4, valstep=0.05,
               color=C_AT)
for sl in (sl_R, sl_v0, sl_at):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

ax_r = fig.add_axes([0.53, 0.05, 0.25, 0.14])
ax_r.set_facecolor('#0d0d20')
ax_r.set_title("Mouvement", fontsize=9, color='white', pad=3, loc='left')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, [UNIFORME, ACCELERE, VARIABLE], active=0,
                  activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

ax_b1 = fig.add_axes([0.81, 0.12, 0.08, 0.06])
ax_b2 = fig.add_axes([0.90, 0.12, 0.08, 0.06])
btn_rel = sans_blit(Button, ax_b1, 'Recommencer', color='#1f4e79', hovercolor='#2e6da4')
btn_pause = sans_blit(Button, ax_b2, 'Pause', color='#333344', hovercolor='#444466')
for b in (btn_rel, btn_pause):
    b.label.set_color('white')
anim.ajouter(btn_pause.label, lent=True)

# ============================================================
# MOUVEMENT
# ============================================================

etat = {'mode': UNIFORME, 'pause': False}

def recommencer(event=None):
    etat.update(t=0.0, theta=0.0, v=sl_v0.val, hist=[], photos=[], t_photo=0.0)

def vitesse_et_at(t):
    """Valeur de la vitesse et accélération tangentielle selon le mode."""
    v0 = sl_v0.val
    if etat['mode'] == UNIFORME:
        return v0, 0.0
    if etat['mode'] == ACCELERE:
        return etat['v'], sl_at.val
    w = 2 * np.pi / 6.0                                  # période de 6 s
    return v0 * (1 + 0.6 * np.sin(w * t)), v0 * 0.6 * w * np.cos(w * t)

def update(dt):
    R = sl_R.val
    if not etat['pause']:
        n = 10
        h = dt / n
        for _ in range(n):
            v, at = vitesse_et_at(etat['t'])
            if etat['mode'] == ACCELERE:
                etat['v'] = v + at * h
                if etat['v'] > 4.5 or etat['v'] < 0.05:   # on repart de v0
                    etat['v'] = sl_v0.val
            etat['theta'] += v / R * h
            etat['t'] += h
        t = etat['t']
        v, at = vitesse_et_at(t)
        etat['hist'].append((t, v, at, v * v / R))
        while etat['hist'] and etat['hist'][0][0] < t - FENETRE - 0.5:
            etat['hist'].pop(0)
        if t - etat['t_photo'] >= CHRONO:                 # chronophotographie
            etat['t_photo'] = t
            etat['photos'] = (etat['photos'] + [etat['theta']])[-14:]
    t = etat['t']
    v, at = vitesse_et_at(t)
    an = v * v / R
    th = etat['theta']

    # --- Cercle, point M, repère de Frenet, vecteurs
    ang = np.linspace(0, 2 * np.pi, 200)
    cercle.set_data(R * np.cos(ang), R * np.sin(ang))
    M = np.array([R * np.cos(th), R * np.sin(th)])
    ut = np.array([-np.sin(th), np.cos(th)])             # sens trigonométrique
    un = -M / R                                          # vers le centre
    ech_v = 2.4 / 4.5                                    # m de dessin par m/s
    # Échelle des accélérations : fixe pour un réglage (sinon les longueurs tromperaient)
    v_max = {UNIFORME: sl_v0.val, ACCELERE: 4.5, VARIABLE: 1.6 * sl_v0.val}[etat['mode']]
    ech_a = 1.8 / max(v_max**2 / R, 1.0)                # m de dessin par m/s²
    c = c_c
    c.debut()
    for k, tp in enumerate(etat['photos']):
        c.ligne([R * np.cos(tp)], [R * np.sin(tp)], 'o', color='#5dade2', ms=4,
                alpha=0.25 + 0.75 * k / max(len(etat['photos']), 1))
    c.ligne([0, M[0]], [0, M[1]], color='#555', lw=1, ls='--')
    c.texte(M[0] * 0.5 - 0.15, M[1] * 0.5, 'R', color='#888', fontsize=9)
    # Vecteurs unitaires
    for u, nom in ((ut, 'u⃗t'), (un, 'u⃗n')):
        c.fleche(*M, *(M + 0.35 * u), color='#ccc', lw=1.2, taille=8, zorder=6)
        c.texte(*(M + 0.35 * u - 0.22 * (ut if u is un else un)), nom, color='#ccc',
                fontsize=8.5, ha='center', va='center', zorder=6)
    # Vitesse
    pv = M + ech_v * v * ut
    c.fleche(*M, *pv, color=C_V, lw=3, taille=14, zorder=7)
    c.texte(*(pv + 0.18 * ut + 0.12 * un), f'v⃗ ({v:.2f} m/s)', color=C_V, fontsize=9.5,
            ha='center', zorder=7)
    # Accélération et ses coordonnées
    pa_t = M + ech_a * at * ut
    pa_n = M + ech_a * an * un
    pa = M + ech_a * (at * ut + an * un)
    if abs(at) > 1e-3:
        c.fleche(*M, *pa_t, color=C_AT, lw=1.8, taille=10, ls='--', zorder=5)
        c.ligne([pa_t[0], pa[0]], [pa_t[1], pa[1]], color='#666', lw=0.8, ls=':')
        c.ligne([pa_n[0], pa[0]], [pa_n[1], pa[1]], color='#666', lw=0.8, ls=':')
    c.fleche(*M, *pa_n, color=C_AN, lw=1.8, taille=10, ls='--', zorder=5)
    c.fleche(*M, *pa, color=C_A, lw=3, taille=14, zorder=8)
    c.texte(*(pa + 0.25 * (pa - M) / max(np.linalg.norm(pa - M), 1e-9)),
            f'a⃗ ({np.hypot(at, an):.2f} m/s²)', color=C_A, fontsize=9.5, ha='center', zorder=8)
    c.ligne([M[0]], [M[1]], 'o', color='white', ms=10, mec='black', zorder=9)
    c.texte(M[0] + 0.15 * M[0] / R, M[1] + 0.15 * M[1] / R - 0.05, 'M', color='white',
            fontsize=11, fontweight='bold', zorder=9)
    c.texte(-3.2, -3.2, "points bleus : positions toutes les 0,25 s (chronophotographie)",
            color='#5dade2', fontsize=8)
    c.fin()

    # --- Graphiques
    if etat['hist']:
        hh = np.array(etat['hist'])
        lig_v.set_data(hh[:, 0] - t, hh[:, 1])
        lig_at.set_data(hh[:, 0] - t, hh[:, 2])
        lig_an.set_data(hh[:, 0] - t, hh[:, 3])

    # --- Valeurs
    c = c_i
    c.debut()
    T = ax_i.transAxes
    lignes = [("Repère de Frenet", '#f1c40f', 10.5, 'bold'),
              ("v⃗ = v·u⃗t", C_V, 10, 'normal'),
              ("a⃗ = at·u⃗t + an·u⃗n", C_A, 10, 'normal'),
              ("", None, 0, ''),
              (f"R = {R:.1f} m", 'white', 10, 'normal'),
              (f"v = {v:.2f} m/s", C_V, 10, 'bold'),
              ("", None, 0, ''),
              ("at = dv/dt", C_AT, 10, 'normal'),
              (f"   = {at:+.2f} m/s²", C_AT, 10, 'bold'),
              ("an = v² / R", C_AN, 10, 'normal'),
              (f"   = {v:.2f}² / {R:.1f}", C_AN, 9.5, 'normal'),
              (f"   = {an:.2f} m/s²", C_AN, 10, 'bold'),
              ("", None, 0, ''),
              ("a = √(at² + an²)", C_A, 10, 'normal'),
              (f"   = {np.hypot(at, an):.2f} m/s²", C_A, 10, 'bold'),
              ("", None, 0, '')]
    if etat['mode'] == UNIFORME:
        lignes += [("Uniforme : at = 0", '#ccc', 9, 'normal'),
                   ("mais a⃗ ≠ 0 : il est", '#ccc', 9, 'normal'),
                   ("dirigé vers le centre", '#ccc', 9, 'normal'),
                   ("(la DIRECTION de v⃗", '#ccc', 9, 'normal'),
                   ("change).", '#ccc', 9, 'normal')]
    else:
        lignes += [("at > 0 : v augmente" if at > 0.01 else
                    "at < 0 : v diminue" if at < -0.01 else "at ≈ 0", '#ccc', 9, 'normal'),
                   ("a⃗ penche vers l'avant" if at > 0.01 else
                    "a⃗ penche vers l'arrière" if at < -0.01 else "a⃗ vers le centre",
                    '#ccc', 9, 'normal')]
    y = 0.97
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.06, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.048
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_mode(label):
    etat['mode'] = label
    recommencer()

def on_pause(event):
    etat['pause'] = not etat['pause']
    btn_pause.label.set_text('Reprendre' if etat['pause'] else 'Pause')

radio.on_clicked(on_mode)
btn_rel.on_clicked(recommencer)
btn_pause.on_clicked(on_pause)
sl_v0.on_changed(lambda val: recommencer() if etat['mode'] == ACCELERE else None)

# ============================================================
# LANCEMENT
# ============================================================

recommencer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(mode=0, R=1.5, v0=2.0, at=0.4):
    sl_R.set_val(R); sl_v0.set_val(v0); sl_at.set_val(at)
    radio.set_active(mode)
    recommencer()

def sur_M():
    R, th = sl_R.val, etat['theta']
    return ax_c, R * np.cos(th), R * np.sin(th)

ETAPES = [
    dict(titre="1. Le repère de Frenet",
         texte="Pour un mouvement circulaire, on utilise un repère qui suit le point M : u⃗t est tangent "
               "à la trajectoire (dans le sens du mouvement), u⃗n est perpendiculaire et dirigé vers le "
               "centre du cercle. La vitesse est toujours tangente à la trajectoire.",
         eq=r"$\vec{v} = v\,\vec{u}_t$",
         action=lambda: regler(), cible=sur_M, duree=13),
    dict(titre="2. Mouvement uniforme : l'accélération n'est pas nulle !",
         texte="La valeur de la vitesse est constante, mais sa DIRECTION change sans arrêt : le vecteur "
               "vitesse varie, donc l'accélération n'est pas nulle. Elle est dirigée vers le centre "
               "(accélération centripète).",
         eq=r"$\vec{a} = \dfrac{v^2}{R}\,\vec{u}_n$",
         action=lambda: regler(), cible=sur_M, duree=14),
    dict(titre="3. L'accélération normale",
         texte="On double la vitesse : an est multipliée par 4 (graphique du bas). Exercice du cours : "
               "pour R = 0,80 m et v = 2,5 m/s, an = 2,5² / 0,80 = 7,8 m/s².",
         eq=r"$a_n = \dfrac{v^2}{R}$",
         action=lambda: regler(v0=4.0), cible=lambda: (ax_a, -2.0, 10.7), duree=14),
    dict(titre="4. Le vérifier avec l'exercice du cours",
         texte="R = 0,80 m et v = 2,5 m/s : lisez an dans le panneau de droite.",
         eq=r"$a_n = \dfrac{2{,}5^2}{0{,}80} = 7{,}8\ \mathrm{m\,s^{-2}}$",
         action=lambda: regler(R=0.8, v0=2.5), cible=lambda: (ax_a, -2.0, 7.8), duree=12),
    dict(titre="5. L'accélération tangentielle : la vitesse augmente",
         texte="Si la valeur de la vitesse change, l'accélération a aussi une composante tangentielle "
               "at = dv/dt. Ici at > 0 : la vitesse augmente, a⃗ penche vers l'avant. Sur la "
               "chronophotographie, les points s'écartent.",
         eq=r"$a_t = \dfrac{dv}{dt}$",
         action=lambda: regler(mode=1, at=0.6), cible=sur_M, duree=14),
    dict(titre="6. Freinage",
         texte="Avec at < 0, la vitesse diminue : le vecteur accélération penche vers l'arrière.",
         eq=r"$a_t < 0$",
         action=lambda: regler(mode=1, v0=3.5, at=-0.5), cible=sur_M, duree=12),
    dict(titre="7. Cas général",
         texte="Quand la vitesse varie au cours du mouvement, a⃗ a deux composantes dans le repère de "
               "Frenet : at (variation de la valeur de la vitesse) et an (variation de sa direction).",
         eq=r"$\vec{a} = a_t\,\vec{u}_t + a_n\,\vec{u}_n$",
         action=lambda: regler(mode=2), cible=sur_M, duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Mouvement uniforme : la vitesse garde la même valeur, mais le vecteur
#    accélération n'est pas nul. Où est-il dirigé ?
# 2. Doublez v : que devient an ? (×4)   Doublez R : que devient an ? (÷2)
#    Vérifiez avec l'exercice du cours : R = 0,80 m, v = 2,5 m/s → an = 7,8 m/s².
# 3. Accélération tangentielle positive : a⃗ penche vers l'avant ;
#    négative (freinage) : vers l'arrière.
# 4. Sur la chronophotographie, les points s'écartent quand v augmente.
