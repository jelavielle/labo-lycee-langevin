# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Onde progressive périodique — double périodicité
# Niveau : Terminale spécialité (chapitre 11)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# Une source, en x = 0, vibre à la fréquence f. La perturbation se
# propage le long d'une corde à la célérité c.
#
#   s(x, t) = A·sin( 2π/T · (t − x/c) )     (0 tant que l'onde n'est pas arrivée)
#
#   Périodicité temporelle : la période T = 1/f   (graphique s(t))
#   Périodicité spatiale   : la longueur d'onde λ (graphique s(x))
#   Relation :  λ = c × T = c / f
#   Retard d'un point M situé à la distance d de M' :  τ = d / c
#   M et M' vibrent en phase si d = k·λ, en opposition si d = (k + ½)·λ
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox

# ============================================================
# PARAMÈTRES
# ============================================================

F_INIT, C_INIT = 0.5, 1.0        # fréquence (Hz) et célérité (m/s)
X1_INIT, D_INIT = 0.8, 1.0       # position de M1 et distance M1M2 (m)
X_MAX = 4.0                      # longueur de corde montrée (m)
T_MAX = 12.0                     # durée enregistrée (s), puis on recommence
A = 1.0
C1, C2 = '#2ecc71', '#e67e22'    # couleurs de M1 et M2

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
titre = fig.suptitle("Onde progressive périodique : double périodicité (T et λ)",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_x = fig.add_axes([0.05, 0.60, 0.62, 0.30])
ax_t = fig.add_axes([0.05, 0.24, 0.62, 0.27])
ax_info = fig.add_axes([0.71, 0.24, 0.27, 0.66])

for ax in (ax_x, ax_t):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_ylim(-1.7, 1.7)
    ax.axhline(0, color='#444', lw=0.8)
ax_x.set_xlim(-0.1, X_MAX)
ax_x.set_title("Photographie de la corde à l'instant t : s en fonction de x "
               "(périodicité SPATIALE)", fontsize=10, color='white', pad=4)
ax_x.set_xlabel("x (m)", fontsize=9, color='#aaa')
ax_x.set_ylabel("s", fontsize=9, color='#aaa')
ax_t.set_xlim(0, T_MAX)
ax_t.set_title("Mouvement des points M1 et M2 : s en fonction de t "
               "(périodicité TEMPORELLE)", fontsize=10, color='white', pad=4)
ax_t.set_xlabel("t (s)", fontsize=9, color='#aaa')
ax_t.set_ylabel("s", fontsize=9, color='#aaa')

corde, = ax_x.plot([], [], color='#5dade2', lw=2.5)
source, = ax_x.plot([0], [0], 'o', color='#e74c3c', ms=12)
pt1, = ax_x.plot([], [], 'o', color=C1, ms=11, mec='white')
pt2, = ax_x.plot([], [], 'o', color=C2, ms=11, mec='white')
s1t, = ax_t.plot([], [], color=C1, lw=2, label='s(M1, t)')
s2t, = ax_t.plot([], [], color=C2, lw=2, label='s(M2, t)')
ax_t.legend(fontsize=8.5, facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
            loc='upper right')
anim.ajouter(corde, source, pt1, pt2, s1t, s2t)
c_x, c_t = Calque(anim, ax_x), Calque(anim, ax_t)

ax_info.set_facecolor('#0d0d20')
ax_info.set_xticks([]); ax_info.set_yticks([])
for sp in ax_info.spines.values(): sp.set_edgecolor('#333')
c_info = Calque(anim, ax_info)

# ============================================================
# WIDGETS
# ============================================================

axs = [fig.add_axes([0.16, y, 0.40, 0.022]) for y in (0.15, 0.11, 0.07, 0.03)]
for a in axs:
    a.set_facecolor('#0d0d20')
sl_f = Slider(axs[0], 'Fréquence f (Hz)', 0.25, 2.0, valinit=F_INIT, valstep=0.05, color='#e74c3c')
sl_c = Slider(axs[1], 'Célérité c (m/s)', 0.25, 3.0, valinit=C_INIT, valstep=0.05, color='#5dade2')
sl_x1 = Slider(axs[2], 'Position de M1 (m)', 0.1, 2.0, valinit=X1_INIT, valstep=0.05, color=C1)
sl_d = Slider(axs[3], 'Distance M1M2 = d (m)', 0.0, 2.0, valinit=D_INIT, valstep=0.05, color=C2)
for sl in (sl_f, sl_c, sl_x1, sl_d):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

ax_b1 = fig.add_axes([0.62, 0.08, 0.10, 0.06])
ax_b2 = fig.add_axes([0.74, 0.08, 0.10, 0.06])
btn_rel = sans_blit(Button, ax_b1, 'Recommencer', color='#1f4e79', hovercolor='#2e6da4')
btn_pause = sans_blit(Button, ax_b2, 'Pause', color='#333344', hovercolor='#444466')
for b in (btn_rel, btn_pause):
    b.label.set_color('white')
anim.ajouter(btn_pause.label, lent=True)

# ============================================================
# CALCULS
# ============================================================

etat = {'t': 0.0, 'pause': False, 'tt': [], 's1': [], 's2': []}

def s(x, t):
    """Élongation au point x à la date t (0 tant que l'onde n'est pas arrivée)."""
    f, c = sl_f.val, sl_c.val
    retard = np.asarray(x) / c
    return np.where(t >= retard, A * np.sin(2 * np.pi * f * (t - retard)), 0.0)

def recommencer(event=None):
    etat.update(t=0.0, tt=[], s1=[], s2=[])

def phase_txt(d, lam):
    r = d / lam
    if abs(r - round(r)) < 0.02:
        return f"d = {round(r)}·λ : M1 et M2 vibrent EN PHASE", '#2ecc71'
    if abs(r - np.floor(r) - 0.5) < 0.02:
        return f"d = {np.floor(r):.0f},5·λ : vibrations EN OPPOSITION de phase", '#e74c3c'
    return f"d = {r:.2f}·λ : ni en phase, ni en opposition", '#aaa'

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    if not etat['pause']:
        etat['t'] += dt
        if etat['t'] > T_MAX:
            recommencer()
    t = etat['t']
    f, c = sl_f.val, sl_c.val
    T, lam = 1 / f, c / f
    x1 = sl_x1.val
    x2 = x1 + sl_d.val
    xs = np.linspace(0, X_MAX, 600)
    corde.set_data(xs, s(xs, t))
    source.set_data([0], [float(s(0, t))])
    pt1.set_data([x1], [float(s(x1, t))])
    pt2.set_data([x2], [float(s(x2, t))])
    if not etat['pause']:
        etat['tt'].append(t)
        etat['s1'].append(float(s(x1, t)))
        etat['s2'].append(float(s(x2, t)))
    s1t.set_data(etat['tt'], etat['s1'])
    s2t.set_data(etat['tt'], etat['s2'])

    # --- Photographie : λ, front d'onde, positions de M1 et M2
    c = c_x
    c.debut()
    xf = sl_c.val * t                                # position du front de l'onde
    if xf < X_MAX:
        c.vligne(xf, color='#888', lw=1, ls=':')
        c.texte(xf + 0.03, 1.45, "front de l'onde", color='#888', fontsize=8)
    # λ : entre deux crêtes successives visibles
    k0 = np.ceil((sl_c.val * t - 0.25 * lam - X_MAX) / lam)
    cretes = [sl_c.val * t - 0.25 * lam - k * lam for k in range(int(max(k0, 0)), int(k0) + 30)]
    cretes = sorted(x for x in cretes if 0 <= x <= min(xf, X_MAX))
    if len(cretes) >= 2:
        xa, xb = cretes[-2], cretes[-1]
        c.fleche(xa, 1.25, xb, 1.25, style='<->', color='#f1c40f', lw=1.6, taille=10)
        c.texte((xa + xb) / 2, 1.33, 'λ', color='#f1c40f', fontsize=12, ha='center',
                fontweight='bold')
    for x, col, nom in ((x1, C1, 'M1'), (x2, C2, 'M2')):
        c.vligne(x, color=col, lw=0.8, ls='--', alpha=0.6)
        c.texte(x, -1.6, nom, color=col, fontsize=9, ha='center', fontweight='bold')
    c.texte(0, -1.6, 'S', color='#e74c3c', fontsize=9, ha='center', fontweight='bold')
    c.fin()

    # --- Mouvements : T et retard τ
    c = c_t
    c.debut()
    tau = sl_d.val / sl_c.val
    t1 = x1 / sl_c.val                               # arrivée de l'onde en M1
    m1 = t1 + 0.25 * T                               # premier maximum de M1
    if m1 + T <= T_MAX:
        c.fleche(m1, 1.25, m1 + T, 1.25, style='<->', color='#f1c40f', lw=1.6, taille=10)
        c.texte(m1 + T / 2, 1.33, 'T', color='#f1c40f', fontsize=12, ha='center',
                fontweight='bold')
    if tau > 0.05 and m1 + tau <= T_MAX:
        c.fleche(m1, -1.3, m1 + tau, -1.3, style='<->', color='#e67e22', lw=1.6, taille=10)
        c.texte(m1 + tau / 2, -1.62, 'τ = d/c', color='#e67e22', fontsize=10, ha='center')
        c.vligne(m1 + tau, color=C2, lw=0.8, ls=':')
    c.vligne(m1, color=C1, lw=0.8, ls=':')
    c.vligne(t, color='white', lw=0.8, alpha=0.4)
    c.fin()

    # --- Informations
    c = c_info
    c.debut()
    Tr = ax_info.transAxes
    ptxt, pcol = phase_txt(sl_d.val, lam)
    lignes = [
        ("Périodicité temporelle", '#f1c40f', 11, 'bold'),
        (f"T = 1 / f = 1 / {f:.2f} = {T:.2f} s", 'white', 10.5, 'normal'),
        ("", None, 0, ''),
        ("Périodicité spatiale", '#f1c40f', 11, 'bold'),
        (f"λ = c × T = {sl_c.val:.2f} × {T:.2f} = {lam:.2f} m", 'white', 10.5, 'normal'),
        ("", None, 0, ''),
        ("Retard de M2 sur M1", '#f1c40f', 11, 'bold'),
        (f"τ = d / c = {sl_d.val:.2f} / {sl_c.val:.2f} = {tau:.2f} s", 'white', 10.5, 'normal'),
        (f"τ / T = {tau / T:.2f}   et   d / λ = {sl_d.val / lam:.2f}", '#ccc', 10, 'normal'),
        (ptxt, pcol, 10, 'bold'),
        ("", None, 0, ''),
        ("Expression de l'onde", '#f1c40f', 11, 'bold'),
        ("s(x, t) = A·sin( 2π/T·(t − x/c) )", '#ccc', 10, 'normal'),
        ("Un point situé à la distance x de la", '#999', 9, 'normal'),
        ("source reproduit le mouvement de la", '#999', 9, 'normal'),
        ("source avec un retard x / c.", '#999', 9, 'normal'),
        ("", None, 0, ''),
        (f"t = {t:5.2f} s", 'white', 10, 'normal'),
    ]
    y = 0.96
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.03
            continue
        c.texte(0.05, y, txt, transform=Tr, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.055
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_reglage(val):
    recommencer()

def on_pause(event):
    etat['pause'] = not etat['pause']
    btn_pause.label.set_text('Reprendre' if etat['pause'] else 'Pause')

for sl in (sl_f, sl_c, sl_x1, sl_d):
    sl.on_changed(on_reglage)
btn_rel.on_clicked(recommencer)
btn_pause.on_clicked(on_pause)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(f=0.5, c=1.0, x1=0.8, d=1.0):
    sl_f.set_val(f); sl_c.set_val(c); sl_x1.set_val(x1); sl_d.set_val(d)
    recommencer()

def sur_front():
    return ax_x, min(sl_c.val * etat['t'], X_MAX - 0.05), 0.0

def premier_max_M1():
    T = 1 / sl_f.val
    return ax_t, sl_x1.val / sl_c.val + 0.25 * T + 0.5 * T, 1.25

def une_crete():
    lam = sl_c.val / sl_f.val
    x = sl_c.val * etat['t'] - 0.25 * lam
    while x > X_MAX:
        x -= lam
    return ax_x, max(x - lam / 2, 0.1), 1.25

ETAPES = [
    dict(titre="1. Une perturbation qui se propage",
         texte="La source S vibre périodiquement. La perturbation se propage le long de la corde à la "
               "célérité c : chaque point se met à bouger quand l'onde l'atteint. Il n'y a pas de "
               "transport de matière, seulement d'énergie.",
         eq=r"$c = \dfrac{\mathrm{distance}}{\mathrm{durée}}$",
         action=lambda: regler(), cible=sur_front, duree=12),
    dict(titre="2. Le retard",
         texte="Le point M1, situé à la distance x de la source, reproduit le mouvement de la source avec "
               "un retard τ = x / c. Sur le graphique du bas, M1 reste immobile tant que l'onde n'est "
               "pas arrivée, puis M2 démarre encore plus tard.",
         eq=r"$\tau = \dfrac{x}{c}$",
         action=lambda: regler(), cible=lambda: (ax_t, sl_x1.val / sl_c.val, 0.0), duree=13),
    dict(titre="3. La périodicité temporelle : la période T",
         texte="Chaque point de la corde répète le même mouvement toutes les T secondes : c'est la période. "
               "On la mesure sur le graphique s = f(t), entre deux maxima successifs d'un même point.",
         eq=r"$T = \dfrac{1}{f}$",
         action=lambda: regler(), cible=premier_max_M1, duree=13),
    dict(titre="4. La périodicité spatiale : la longueur d'onde λ",
         texte="À un instant donné, la forme de la corde se répète tous les λ mètres : c'est la longueur "
               "d'onde. On la mesure sur la « photographie » s = f(x), entre deux crêtes successives. "
               "Pendant une période, l'onde avance d'une longueur d'onde.",
         eq=r"$\lambda = c \times T = \dfrac{c}{f}$",
         action=lambda: regler(), cible=une_crete, duree=14),
    dict(titre="5. On double la fréquence",
         texte="La célérité ne dépend que du milieu : elle ne change pas. Si la fréquence double, la "
               "période est divisée par 2 et la longueur d'onde aussi : les crêtes sont deux fois plus "
               "serrées.",
         eq=r"$f \times 2 \;\Rightarrow\; \lambda \div 2$",
         action=lambda: regler(f=1.0), cible=une_crete, duree=13),
    dict(titre="6. Deux points qui vibrent en phase",
         texte="Ici λ = 2 m et M1M2 = d = 2 m = λ. Les deux points ont exactement le même mouvement au "
               "même instant : ils vibrent en phase (le retard τ vaut une période).",
         eq=r"$d = k\,\lambda \quad (k\ \mathrm{entier})$",
         action=lambda: regler(d=2.0), cible=lambda: (ax_t, 9.0, 0.0), duree=14),
    dict(titre="7. Deux points en opposition de phase",
         texte="Avec d = 1 m = λ / 2, quand M1 est en haut, M2 est en bas : ils vibrent en opposition de "
               "phase (retard d'une demi-période).",
         eq=r"$d = \left(k + \dfrac{1}{2}\right)\lambda$",
         action=lambda: regler(d=1.0), cible=lambda: (ax_t, 9.0, 0.0), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Mesurez T sur le graphique du bas et λ sur celui du haut.
#    Vérifiez que λ = c × T.
# 2. Doublez la fréquence : T est divisée par 2, λ aussi (c ne change pas :
#    elle ne dépend que du milieu).
# 3. Réglez d pour que M1 et M2 vibrent en phase (d = λ, 2λ...), puis en
#    opposition de phase (d = λ/2, 3λ/2...). Que vaut alors τ / T ?
# 4. Le point M2 commence à bouger avec un retard τ = d / c sur M1 :
#    mesurez-le sur le graphique et comparez.
