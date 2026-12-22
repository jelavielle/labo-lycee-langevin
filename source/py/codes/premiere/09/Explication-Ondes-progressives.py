# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Ondes mécaniques progressives — retard, célérité, λ = vT
# Niveau : Première spécialité (Chap. 9 : ondes mécaniques)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Une onde mécanique progressive est la propagation d'une perturbation
# dans un milieu matériel, SANS transport de matière (mais avec transport
# d'énergie).
#   - transversale (corde) : la perturbation est perpendiculaire à la
#     direction de propagation ; longitudinale (ressort) : parallèle.
#   - le point N reproduit le mouvement de M avec un retard τ = MN / v
#   - onde périodique : période T, fréquence f = 1/T, longueur d'onde
#       λ = v × T = v / f   (période spatiale)
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

L = 10.0                       # longueur du milieu (m)
C_M, C_N = '#e74c3c', '#3498db'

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
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("Ondes mécaniques progressives", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.04, 0.58, 0.60, 0.33])
ax_t = fig.add_axes([0.04, 0.24, 0.60, 0.26])
ax_i = fig.add_axes([0.67, 0.05, 0.32, 0.87])
for ax in (ax_s, ax_t):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_s.set_xlim(0, L); ax_s.set_ylim(-1.6, 1.6)
ax_s.set_xlabel("x (m)", fontsize=9, color='#aaa', labelpad=1)
ax_s.set_title("Le milieu à l'instant t (photographie)", fontsize=10, color='white', pad=4)
ax_t.set_ylim(-1.4, 1.4)
ax_t.set_xlabel("t (s)", fontsize=9, color='#aaa', labelpad=1)
ax_t.set_title("Mouvement des points M (rouge) et N (bleu) au cours du temps", fontsize=10, color='white', pad=4)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
corde, = ax_s.plot([], [], color='#f1c40f', lw=2.5)
spires, = ax_s.plot([], [], color='#f1c40f', lw=1.2)
pm, = ax_s.plot([], [], 'o', color=C_M, ms=10, mec='white', zorder=5)
pn, = ax_s.plot([], [], 'o', color=C_N, ms=10, mec='white', zorder=5)
ym, = ax_t.plot([], [], color=C_M, lw=2)
yn, = ax_t.plot([], [], color=C_N, lw=2)
anim.ajouter(corde, spires, pm, pn, ym, yn)
c_s, c_t, c_i = Calque(anim, ax_s), Calque(anim, ax_t), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def radio_(rect, noms, actif, t):
    a = fig.add_axes(rect); a.set_facecolor('#0d0d20')
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_title(t, fontsize=8.5, color='white', pad=2)
    r = sans_blit(RadioButtons, a, noms, active=actif, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(9)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio_m = radio_([0.04, 0.03, 0.11, 0.13], ['corde (transversale)', 'ressort (longitudinale)'], 0, 'milieu')
radio_o = radio_([0.16, 0.03, 0.11, 0.13], ['ébranlement', 'onde périodique'], 0, 'source')

def curseur(rect, nom, a, b, v0, pas, col):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(8.5)
    anim.curseur(s)
    return s

sl_v = curseur([0.36, 0.15, 0.20, 0.022], 'célérité v (m/s)', 0.5, 4, 2.0, 0.1, '#f1c40f')
sl_f = curseur([0.36, 0.11, 0.20, 0.022], 'fréquence f (Hz)', 0.2, 2, 0.5, 0.05, '#2ecc71')
sl_xm = curseur([0.36, 0.07, 0.20, 0.022], 'position de M (m)', 0.5, 9, 2.0, 0.1, C_M)
sl_xn = curseur([0.36, 0.03, 0.20, 0.022], 'position de N (m)', 0.5, 9.5, 6.0, 0.1, C_N)
axb = fig.add_axes([0.58, 0.07, 0.06, 0.05])
btn = sans_blit(Button, axb, 'Relancer', color='#1f4e79', hovercolor='#1f4e79')
btn.label.set_color('white')

etat = {'t': 0.0, 'milieu': 'corde', 'source': 'ébranlement'}
X = np.linspace(0, L, 600)

def source(t):
    """Mouvement imposé à l'extrémité x = 0."""
    if etat['source'] == 'ébranlement':
        return np.where((t > 0) & (t < 0.8), np.sin(np.pi * t / 0.8)**2, 0.0)
    return np.where(t > 0, np.sin(2 * np.pi * sl_f.val * t), 0.0)

def recadrer(v=None):
    duree = L / sl_v.val + 2
    ax_t.set_xlim(0, duree)
    anim.tout_redessiner()

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    v = sl_v.val
    duree = L / v + 2
    etat['t'] += dt
    if etat['t'] > duree and etat['source'] == 'ébranlement':
        etat['t'] = 0.0
    if etat['t'] > duree * 1.5:
        etat['t'] = 0.0
    t = etat['t']
    u = source(t - X / v)
    xm, xn = sl_xm.val, sl_xn.val
    if etat['milieu'] == 'corde':
        corde.set_data(X, u)
        spires.set_data([], [])
        pm.set_data([xm], [float(source(t - xm / v))])
        pn.set_data([xn], [float(source(t - xn / v))])
    else:
        corde.set_data([], [])
        xs = np.linspace(0, L, 50)
        dx = 0.12 * source(t - xs / v)
        xx = xs + dx
        yy = np.tile([0.5, -0.5], 25)
        spires.set_data(np.repeat(xx, 1), yy)
        pm.set_data([xm + 0.12 * float(source(t - xm / v))], [0])
        pn.set_data([xn + 0.12 * float(source(t - xn / v))], [0])
    ts = np.linspace(0, t, 300)
    ym.set_data(ts, source(ts - xm / v))
    yn.set_data(ts, source(ts - xn / v))
    tau = abs(xn - xm) / v

    c = c_s
    c.debut()
    c.ligne([0], [float(source(t)) if etat['milieu'] == 'corde' else 0], 's', color='#bbb', ms=12)
    c.texte(0.1, 1.45, 'source', color='#aaa', fontsize=8.5, va='top')
    if etat['source'] == 'onde périodique' and etat['milieu'] == 'corde':
        lam = v / sl_f.val
        if lam < L * 0.9 and t * v > lam + 1:
            # deux crêtes successives
            k = np.floor((t * v - 0.25 * lam) / lam)
            xc = t * v - (k + 0.75) * lam
            xc = xc if xc > 0 else xc + lam
            c.fleche(xc, 1.25, xc + lam, 1.25, style='<->', color='#2ecc71', lw=1.5, taille=10)
            c.texte(xc + lam / 2, 1.32, 'λ', color='#2ecc71', fontsize=12, ha='center', fontweight='bold')
    c.ligne([xm, xm], [-1.5, -1.3], color=C_M, lw=2)
    c.ligne([xn, xn], [-1.5, -1.3], color=C_N, lw=2)
    c.texte(xm, -1.25, 'M', color=C_M, fontsize=10, ha='center', fontweight='bold')
    c.texte(xn, -1.25, 'N', color=C_N, fontsize=10, ha='center', fontweight='bold')
    c.texte(9.9, 1.45, f"t = {fmt(t)} s", color='white', fontsize=9.5, ha='right', va='top')
    c.fin()

    c = c_t
    c.debut()
    if etat['source'] == 'ébranlement':
        t1, t2 = xm / v + 0.4, xn / v + 0.4
        if t > max(t1, t2):
            c.fleche(t1, 1.15, t2, 1.15, style='<->', color='white', lw=1.4, taille=10)
            c.texte((t1 + t2) / 2, 1.2, 'τ', color='white', fontsize=12, ha='center', fontweight='bold')
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    lignes = [
        ("Onde mécanique progressive", '#f1c40f', 11, 'bold', False),
        ("propagation d'une perturbation dans un milieu matériel", '#ccc', 9.5, 'normal', False),
        ("sans transport de matière (les points oscillent sur place)", '#ccc', 9.5, 'normal', False),
        (("onde TRANSVERSALE : déplacement perpendiculaire" if etat['milieu'] == 'corde' else
          "onde LONGITUDINALE : déplacement parallèle"), '#2ecc71', 10, 'bold', False),
        ("", None, 0, '', False),
        ("Retard et célérité", '#f1c40f', 11, 'bold', False),
        ("N reproduit le mouvement de M avec un retard τ :", '#ccc', 9.5, 'normal', False),
        (r"$\tau = \dfrac{MN}{v} = \dfrac{%s}{%s} = %s\ \mathrm{s}$" % (fmt(abs(xn - xm), 1), fmt(v, 1), fmt(tau)),
         'white', 13, 'normal', True),
        ("", None, 0, '', False),
    ]
    if etat['source'] == 'onde périodique':
        lam = v / sl_f.val
        Tp = 1 / sl_f.val
        lignes += [
            ("Onde progressive périodique", '#f1c40f', 11, 'bold', False),
            (r"$T = \dfrac{1}{f} = %s\ \mathrm{s} \qquad \lambda = v \times T = %s\ \mathrm{m}$" % (fmt(Tp), fmt(lam)),
             'white', 13, 'normal', True),
            ("λ : distance entre deux points qui vibrent en phase", '#ccc', 9.5, 'normal', False),
            ("(période spatiale) ; T : période temporelle.", '#ccc', 9.5, 'normal', False),
            (("M et N vibrent EN PHASE (MN multiple de λ)" if abs((abs(xn - xm) / lam) - round(abs(xn - xm) / lam)) < 0.03
              else "M et N en OPPOSITION de phase (MN = λ/2 + kλ)" if abs((abs(xn - xm) / lam) % 1 - 0.5) < 0.03
              else "M et N ne vibrent pas en phase"), '#e67e22', 10, 'bold', False),
        ]
    else:
        lignes += [("Ébranlement : une seule perturbation se propage.", '#ccc', 9.5, 'normal', False),
                   ("Mesurer τ entre M et N permet de calculer v.", '#ccc', 9.5, 'normal', False)]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.09 if maths else 0.047
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_milieu(label):
    etat['milieu'] = 'corde' if label.startswith('corde') else 'ressort'

def on_source(label):
    etat['source'] = label
    etat['t'] = 0.0

def relancer(event=None):
    etat['t'] = 0.0

radio_m.on_clicked(on_milieu)
radio_o.on_clicked(on_source)
btn.on_clicked(relancer)
sl_v.on_changed(recadrer)

# ============================================================
# LANCEMENT
# ============================================================

recadrer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(milieu=0, source_=0, v=2.0, f=0.5, xm=2.0, xn=6.0):
    radio_m.set_active(milieu)
    radio_o.set_active(source_)
    for s, val in ((sl_v, v), (sl_f, f), (sl_xm, xm), (sl_xn, xn)):
        if s.val != val:
            s.set_val(val)
    relancer()

ETAPES = [
    dict(titre="1. Une perturbation qui se propage",
         texte="On secoue une fois l'extrémité de la corde : une bosse (un ébranlement) se déplace le long de la "
               "corde. C'est une onde mécanique progressive.",
         eq=r"$\mathrm{onde} : \mathrm{propagation\ d'une\ perturbation}$",
         action=lambda: regler(), cible=lambda: (ax_s, 0.3, 0.7, 'axes'), duree=11),
    dict(titre="2. Pas de transport de matière",
         texte="Le point M monte puis redescend, mais il reste à la même abscisse : l'onde transporte de l'énergie, "
               "pas de matière.",
         eq=r"$\mathrm{transport\ d'énergie,\ pas\ de\ matière}$",
         cible=lambda: (ax_s, 2.0, 0.5), duree=11),
    dict(titre="3. Le retard",
         texte="Le point N reproduit le mouvement de M avec un retard τ : le temps mis par la perturbation pour aller "
               "de M à N.",
         eq=r"$\tau = \dfrac{MN}{v} = \dfrac{4{,}0}{2{,}0} = 2{,}0\ \mathrm{s}$",
         action=lambda: regler(), cible=lambda: (ax_t, 0.4, 0.85, 'axes'), duree=14),
    dict(titre="4. La célérité",
         texte="Si la célérité double, le retard est divisé par deux. La célérité dépend du milieu (tension et masse "
               "de la corde), pas de la forme de la perturbation.",
         eq=r"$v = \dfrac{MN}{\tau}$",
         action=lambda: regler(v=4.0), cible=lambda: (ax_i, 0.4, 0.6, 'axes'), duree=12),
    dict(titre="5. Transversale ou longitudinale",
         texte="Sur la corde, les points se déplacent perpendiculairement à la propagation : onde transversale. Sur "
               "le ressort, les spires se compriment dans la direction de propagation : onde longitudinale (comme le son).",
         eq=r"$\mathrm{corde} : \perp \qquad \mathrm{ressort} : \parallel$",
         action=lambda: regler(milieu=1), cible=lambda: (ax_s, 0.4, 0.5, 'axes'), duree=13),
    dict(titre="6. Une onde périodique",
         texte="Si la source oscille régulièrement, l'onde est périodique : chaque point oscille avec la même période "
               "T que la source.",
         eq=r"$T = \dfrac{1}{f} = 2{,}0\ \mathrm{s}$",
         action=lambda: regler(source_=1), cible=lambda: (ax_t, 0.3, 0.6, 'axes'), duree=13),
    dict(titre="7. La longueur d'onde",
         texte="La longueur d'onde λ est la distance parcourue par l'onde pendant une période : c'est la période "
               "spatiale de l'onde (distance entre deux crêtes successives).",
         eq=r"$\lambda = v \times T = \dfrac{v}{f} = 2{,}0 \times 2{,}0 = 4{,}0\ \mathrm{m}$",
         cible=lambda: (ax_s, 0.55, 0.9, 'axes'), duree=13),
    dict(titre="8. Points en phase",
         texte="M et N, distants de 4,0 m = λ, vibrent en phase : ils sont toujours dans le même état. À une distance "
               "λ/2, ils vibreraient en opposition de phase.",
         eq=r"$MN = k\,\lambda \;\Rightarrow\; \mathrm{en\ phase}$",
         cible=lambda: (ax_i, 0.4, 0.3, 'axes'), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Ébranlement : mesurez le retard τ entre M et N, calculez v.
# 2. Le point M se déplace-t-il le long de la corde ?
# 3. Onde périodique : mesurez λ sur la photographie ; vérifiez λ = v/f.
# 4. Placez N pour qu'il vibre en phase avec M, puis en opposition.
# 5. Comparez corde et ressort : transversale ou longitudinale ?
