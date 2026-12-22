# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : PFD, frottements et théorème de l'énergie cinétique (véhicule)
# Niveau : Terminale STI2D (Chap. 6 : PFD et forces de frottement)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Véhicule de masse m sur une route horizontale.
# - PFD projeté sur (Ox) :  m a = F_m − f − F_r
#     f = μ × R_n = μ m g        frottement solide (roulement), constant
#     F_r = k v²                  frottement fluide (résistance de l'air)
# - Vitesse limite (a = 0) :  F_m = f + k v_lim²
# - Théorème de l'énergie cinétique :  ΔE_c = Σ W(F_ext)
#     avec W(F) = F × AB × cos α ; un frottement a un travail négatif.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox

M, G = 1200.0, 9.81
ACCEL = 3.0                # le temps de la simulation défile 3 fois plus vite
T_MAX = 100.0

def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(',', ' ').replace('.', ',')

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
titre = fig.suptitle("Véhicule sur route : PFD, frottements et énergie cinétique", fontsize=13, fontweight='bold',
                     color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.03, 0.62, 0.64, 0.28])
ax_v = fig.add_axes([0.05, 0.08, 0.35, 0.45])
ax_e = fig.add_axes([0.45, 0.30, 0.22, 0.23])
ax_i = fig.add_axes([0.70, 0.05, 0.29, 0.87])
ax_s.set_facecolor('#0d0d20'); ax_s.set_xticks([]); ax_s.set_yticks([])
for sp in ax_s.spines.values(): sp.set_edgecolor('#333')
ax_s.set_xlim(-15, 15); ax_s.set_ylim(-1.2, 5.5)
ax_v.set_facecolor('#080818'); ax_v.tick_params(colors='#aaa', labelsize=8)
ax_v.grid(True, alpha=0.15, color='#444')
for sp in ax_v.spines.values(): sp.set_edgecolor('#333')
ax_v.set_xlim(0, T_MAX); ax_v.set_ylim(0, 200)
ax_v.set_xlabel("t (s)", fontsize=9, color='#aaa', labelpad=1)
ax_v.set_ylabel("v (km/h)", fontsize=9, color='#aaa')
ax_v.set_title("vitesse du véhicule", fontsize=10, color='white', pad=4)
for a in (ax_e, ax_i):
    a.set_facecolor('#0d0d20'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_xlim(0, 1); a.set_ylim(0, 1)
ax_e.set_title("bilan d'énergie depuis le départ", fontsize=10, color='white', pad=4)
trace, = ax_v.plot([], [], color='#2ecc71', lw=2)
anim.ajouter(trace)
c_s, c_v, c_e, c_i = Calque(anim, ax_s), Calque(anim, ax_v), Calque(anim, ax_e), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def curseur(rect, nom, a, b, v0, pas, col):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)
    return s

sl_F = curseur([0.53, 0.22, 0.13, 0.022], 'force motrice (N)', 0, 3000, 1000, 50, '#2ecc71')
sl_mu = curseur([0.53, 0.18, 0.13, 0.022], 'coefficient μ', 0, 0.8, 0.015, 0.005, '#e67e22')
sl_k = curseur([0.53, 0.14, 0.13, 0.022], 'k air (kg/m)', 0, 1.5, 0.4, 0.05, '#e74c3c')
sl_v0 = curseur([0.53, 0.10, 0.13, 0.022], 'v départ (km/h)', 0, 130, 0, 5, '#3498db')

def bouton(rect, txt):
    a = fig.add_axes(rect)
    b = sans_blit(Button, a, txt, color='#2c3e50', hovercolor='#34495e')
    b.label.set_color('white'); b.label.set_fontsize(9)
    return b

b_mot = bouton([0.45, 0.025, 0.105, 0.045], 'couper le moteur')
b_re = bouton([0.565, 0.025, 0.105, 0.045], 'recommencer')

etat = {}

def recommencer(ev=None):
    v0 = sl_v0.val / 3.6
    etat.update(t=0.0, x=0.0, v=v0, Ec0=0.5 * M * v0 ** 2, Wm=0.0, Wf=0.0, moteur=etat.get('moteur', True),
                hist_t=[0.0], hist_v=[v0 * 3.6], x_coupe=None, Ec_coupe=None, t_coupe=None)
    if etat['moteur']:
        etat['x_coupe'] = None
    else:
        etat.update(x_coupe=0.0, Ec_coupe=etat['Ec0'], t_coupe=0.0)

def basculer(ev=None):
    etat['moteur'] = not etat['moteur']
    b_mot.label.set_text('couper le moteur' if etat['moteur'] else 'démarrer le moteur')
    if not etat['moteur']:
        etat.update(x_coupe=etat['x'], Ec_coupe=0.5 * M * etat['v'] ** 2, t_coupe=etat['t'])
    else:
        etat['x_coupe'] = None
    anim.tout_redessiner()

b_mot.on_clicked(basculer)
b_re.on_clicked(recommencer)
recommencer()

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    Fm = sl_F.val if etat['moteur'] else 0.0
    mu, k = sl_mu.val, sl_k.val
    f = mu * M * G
    h = dt * ACCEL / 10
    for _ in range(10):
        v = etat['v']
        if v <= 1e-9 and Fm <= f:
            etat['v'] = 0.0
            a = 0.0
            break
        Fr = k * v ** 2
        a = (Fm - f - Fr) / M
        dx = v * h
        etat['Wm'] += Fm * dx
        etat['Wf'] -= (f + Fr) * dx
        etat['v'] = max(0.0, v + a * h)
        etat['x'] += dx
        etat['t'] += h
    v = etat['v']
    Fr = k * v ** 2
    if v == 0.0 and Fm <= f:
        fs = Fm                    # frottement statique : compense exactement la force motrice
        a = 0.0
    else:
        fs = f
        a = (Fm - f - Fr) / M
    if etat['t'] - etat['hist_t'][-1] >= 0.25:
        etat['hist_t'].append(etat['t']); etat['hist_v'].append(v * 3.6)
    if etat['t'] > T_MAX:
        recommencer()
    trace.set_data(etat['hist_t'], etat['hist_v'])
    Ec = 0.5 * M * v ** 2

    # --- Scène : la caméra suit le véhicule
    x = etat['x']
    c_s.debut()
    c_s.rectangle(-15, -1.2, 30, 1.2, facecolor='#2c3e50')
    for xm in np.arange(-20, 21, 6) - (x % 6):
        c_s.ligne([xm, xm + 3], [-0.6, -0.6], '-', color='#f4f6f7', lw=2)

    if etat['x_coupe'] is not None and abs(etat['x_coupe'] - x) < 15:
        c_s.vligne(etat['x_coupe'] - x, color='#e67e22', lw=1, ls='--')
    caisse = np.array([(-2.2, 0.35), (2.2, 0.35), (2.2, 1.0), (1.2, 1.1), (0.6, 1.7), (-1.4, 1.7), (-2.0, 1.1),
                       (-2.2, 1.0)])
    c_s.polygone(caisse, facecolor='#2874a6', edgecolor='white', lw=1.2)
    for xr in (-1.4, 1.4):
        c_s.ligne([xr], [0.35], 'o', color='#17202a', ms=13, mec='#aab7b8', mew=2)
    ech = 1 / 250                  # 1 m pour 250 N
    if Fm > 0:
        c_s.fleche(2.2, 0.8, 2.2 + Fm * ech, 0.8, color='#2ecc71', lw=3, taille=14)
        c_s.texte(2.4 + Fm * ech, 0.95, "F_m", color='#2ecc71', fontsize=10, fontweight='bold')
    if Fr > 1:
        c_s.fleche(-2.2, 1.2, -2.2 - Fr * ech, 1.2, color='#e74c3c', lw=3, taille=14)
        c_s.texte(-2.4 - Fr * ech, 1.35, "F_r (air)", color='#e74c3c', fontsize=9, ha='right')
    if fs > 1:
        c_s.fleche(0, 0.0, -fs * ech, 0.0, color='#e67e22', lw=3, taille=12)
        c_s.texte(-fs * ech - 0.2, 0.15, "f", color='#e67e22', fontsize=10, ha='right', fontweight='bold')
    c_s.fleche(0, 1.0, 0, 3.4, color='#3498db', lw=2, taille=12)
    c_s.texte(0.15, 3.3, "R_n", color='#3498db', fontsize=9)
    c_s.texte(-14.7, 5.3, f"v = {fmt(3.6 * v, 1)} km/h", color='white', fontsize=11, va='top', fontweight='bold')
    c_s.texte(-14.7, 4.5, f"a = {fmt(a, 2)} m/s²", color='#f1c40f', fontsize=10, va='top')
    c_s.texte(14.7, 5.3, f"distance : {fmt(x, 0)} m", color='#ccc', fontsize=10, va='top', ha='right')
    if etat['x_coupe'] is not None:
        c_s.texte(14.7, 4.5, f"depuis l'arrêt du moteur : {fmt(x - etat['x_coupe'], 0)} m", color='#e67e22',
                  fontsize=10, va='top', ha='right')
    c_s.fin()

    # --- Graphique v(t)
    c_v.debut()
    vlim = np.sqrt(max(Fm - f, 0) / k) if (k > 0 and Fm > f) else None
    if vlim is not None and vlim * 3.6 < 200:
        c_v.hligne(vlim * 3.6, color='#f1c40f', lw=1.2, ls='--')
        c_v.texte(2, vlim * 3.6 + 3, f"v_lim = {fmt(vlim * 3.6, 0)} km/h", color='#f1c40f', fontsize=9)
    if etat['t_coupe'] is not None:
        c_v.vligne(etat['t_coupe'], color='#e67e22', lw=1, ls=':')
    c_v.fin()

    # --- Bilan d'énergie (barres proportionnelles)
    dEc = Ec - etat['Ec0']
    vals = [("ΔE_c", dEc, '#3498db'), ("W(F_m)", etat['Wm'], '#2ecc71'), ("W(frott.)", etat['Wf'], '#e74c3c')]
    vmax = max(1.0, max(abs(v_) for _, v_, _ in vals))
    c_e.debut()
    c_e.hligne(0.5, color='#888', lw=1)
    for j, (nom, val, col) in enumerate(vals):
        xb = 0.12 + j * 0.3
        hb = 0.38 * val / vmax
        c_e.rectangle(xb, 0.5 if hb >= 0 else 0.5 + hb, 0.18, abs(hb), facecolor=col, alpha=0.85)
        c_e.texte(xb + 0.09, 0.03, nom, color=col, fontsize=8.5, ha='center')
        c_e.texte(xb + 0.09, 0.5 + hb + 0.02 if hb >= 0 else 0.52, f"{fmt(val / 1000, 0)} kJ", color='white',
                  fontsize=8, ha='center')
    c_e.fin()

    # --- Panneau
    c_i.debut()
    T = ax_i.transAxes
    lignes = [
        ("Principe fondamental de la dynamique", '#f1c40f', 11, 'bold', False),
        (r"$\sum \vec{F}_{ext} = m\,\vec{a} \quad\Rightarrow\quad m\,a = F_m - f - F_r$", 'white', 13, 'normal', True),
        (f"f = μ m g = {fmt(mu, 3)} × {fmt(M, 0)} × 9,81 = {fmt(f, 0)} N", '#e67e22', 9.5, 'normal', False),
        (f"F_r = k v² = {fmt(k, 2)} × {fmt(v, 1)}² = {fmt(Fr, 0)} N", '#e74c3c', 9.5, 'normal', False),
        (f"a = ({fmt(Fm, 0)} − {fmt(fs, 0)} − {fmt(Fr, 0)}) / {fmt(M, 0)} = {fmt(a, 2)} m/s²", '#f1c40f', 9.5,
         'normal', False),
        ((f"vitesse limite : v_lim = √((F_m − f)/k) = {fmt(vlim * 3.6, 0)} km/h" if vlim is not None else
          "pas de vitesse limite (moteur coupé ou k = 0)"), '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Théorème de l'énergie cinétique", '#f1c40f', 11, 'bold', False),
        (r"$\Delta E_c = \sum W(\vec{F}_{ext}) \qquad W = F \times AB \times \cos\alpha$", 'white', 13, 'normal',
         True),
        (f"E_c = ½ m v² = {fmt(Ec / 1000, 1)} kJ", '#3498db', 9.5, 'normal', False),
        (f"ΔE_c = {fmt(dEc / 1000, 1)} kJ ; W(F_m) + W(frott.) = {fmt((etat['Wm'] + etat['Wf']) / 1000, 1)} kJ",
         'white', 9.5, 'normal', False),
        ("Les frottements ont un travail négatif (α = 180°).", '#ccc', 9.5, 'normal', False),
    ]
    if etat['x_coupe'] is not None:
        dist = x - etat['x_coupe']
        lignes += [
            ("", None, 0, '', False),
            ("Moteur coupé : le véhicule ralentit", '#e67e22', 11, 'bold', False),
            (f"E_c au moment de la coupure : {fmt(etat['Ec_coupe'] / 1000, 1)} kJ", '#e67e22', 9.5, 'normal', False),
            (f"distance parcourue depuis : {fmt(dist, 0)} m", '#e67e22', 9.5, 'normal', False),
        ]
        if v == 0 and dist > 1:
            lignes.append((f"frottement moyen = E_c / d = {fmt(etat['Ec_coupe'] / dist, 0)} N", '#2ecc71', 10, 'bold',
                           False))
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

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(F=1000, mu=0.015, k=0.4, v0=0, moteur=True, re=True):
    for s, v in ((sl_F, F), (sl_mu, mu), (sl_k, k), (sl_v0, v0)):
        if s.val != v:
            s.set_val(v)
    if etat['moteur'] != moteur:
        basculer()
    if re:
        recommencer()

ETAPES = [
    dict(titre="1. Les forces sur le véhicule",
         texte="Le véhicule de 1 200 kg est soumis à la force motrice, au frottement des roues sur la route, à la "
               "résistance de l'air, à son poids et à la réaction de la route.",
         eq=r"$\vec{F}_m + \vec{f} + \vec{F}_r + \vec{P} + \vec{R}_n = m\,\vec{a}$",
         action=lambda: regler(), cible=lambda: (ax_s, 0, 1.0), duree=12),
    dict(titre="2. Le PFD projeté sur l'axe du mouvement",
         texte="Le poids et la réaction se compensent. Sur l'axe horizontal, l'accélération dépend de la différence "
               "entre la force motrice et les frottements.",
         eq=r"$a = \dfrac{F_m - f - F_r}{m}$",
         cible=lambda: (ax_i, 0.4, 0.70, 'axes'), duree=12),
    dict(titre="3. Le frottement solide",
         texte="Le frottement des roues est proportionnel à la réaction normale de la route, donc au poids sur une "
               "route horizontale.",
         eq=r"$f = \mu\,R_n = \mu\,m\,g = 0{,}015 \times 1\,200 \times 9{,}81 = 177\ \mathrm{N}$",
         action=lambda: regler(re=False), cible=lambda: (ax_i, 0.4, 0.80, 'axes'), duree=12),
    dict(titre="4. La vitesse limite",
         texte="La résistance de l'air augmente avec la vitesse. Quand elle compense la force motrice, l'accélération "
               "s'annule : la vitesse devient constante.",
         eq=r"$F_m = f + k\,v_{lim}^2 \Rightarrow v_{lim} = \sqrt{\dfrac{1\,000 - 177}{0{,}4}} = 45\ \mathrm{m/s}$",
         action=lambda: regler(F=1500, re=False), cible=lambda: (ax_v, 20, 45 * 3.6 * 0.8 + 20), duree=14),
    dict(titre="5. Le théorème de l'énergie cinétique",
         texte="La variation d'énergie cinétique est égale à la somme des travaux des forces : le travail moteur est "
               "positif, celui des frottements est négatif.",
         eq=r"$\Delta E_c = W(\vec{F}_m) + W(\vec{f}) + W(\vec{F}_r)$",
         cible=lambda: (ax_e, 0.5, 0.5, 'axes'), duree=13),
    dict(titre="6. Couper le moteur",
         texte="Le véhicule lancé à 90 km/h roue libre : seuls les frottements travaillent, l'énergie cinétique "
               "diminue jusqu'à l'arrêt.",
         eq=r"$E_c = \dfrac{1}{2}\,m\,v^2 = \dfrac{1}{2} \times 1\,200 \times 25^2 = 375\ \mathrm{kJ}$",
         action=lambda: regler(v0=90, mu=0.07, k=0, moteur=False), cible=lambda: (ax_s, 0, 1.0), duree=13),
    dict(titre="7. En déduire la force de frottement",
         texte="Le véhicule s'arrête après environ 450 m. Le travail du frottement (α = 180°) a consommé toute "
               "l'énergie cinétique.",
         eq=r"$0 - E_c = -f \times d \Rightarrow f = \dfrac{375 \times 10^3}{450} = 833\ \mathrm{N}$",
         cible=lambda: (ax_i, 0.4, 0.22, 'axes'), duree=16),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Pourquoi le véhicule atteint-il une vitesse limite ?
# 2. Calculez la vitesse limite pour F_m = 1 000 N, μ = 0,015 et k = 0,4.
# 3. Coupez le moteur : vérifiez que ΔE_c est égale à la somme des travaux.
# 4. v départ = 90 km/h, moteur coupé, k = 0, μ = 0,07 : quelle distance d'arrêt ?
