# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Le tableau d'avancement — avancement maximal, réactif limitant
# Niveau : Première spécialité (Chap. 2 : tableau d'avancement)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Pour une réaction  a A + b B → c C + d D , l'avancement x (en mol)
# permet d'exprimer toutes les quantités de matière :
#       n(A) = n₀(A) − a x      n(C) = n₀(C) + c x
# L'avancement maximal x_max est la plus petite des valeurs annulant
# la quantité d'un réactif : ce réactif est le réactif limitant.
#       x_max = min( n₀(A)/a ; n₀(B)/b )
# Mélange stœchiométrique : n₀(A)/a = n₀(B)/b (tous les réactifs sont
# consommés).
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

REACTIONS = {   # (espèces, coefficients, nombre de réactifs)
    'CH₄ + 2 O₂ → CO₂ + 2 H₂O': (['CH₄', 'O₂', 'CO₂', 'H₂O'], [1, 2, 1, 2]),
    '2 Al + 3 Cu²⁺ → 2 Al³⁺ + 3 Cu': (['Al', 'Cu²⁺', 'Al³⁺', 'Cu'], [2, 3, 2, 3]),
    'Fe + 2 H⁺ → Fe²⁺ + H₂': (['Fe', 'H⁺', 'Fe²⁺', 'H₂'], [1, 2, 1, 1]),
    '4 Fe + 3 O₂ → 2 Fe₂O₃': (['Fe', 'O₂', 'Fe₂O₃'], [4, 3, 2]),
}
COUL = ['#3498db', '#e67e22', '#2ecc71', '#9b59b6']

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
titre = fig.suptitle("Le tableau d'avancement", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_t = fig.add_axes([0.02, 0.56, 0.62, 0.36])
ax_g = fig.add_axes([0.06, 0.22, 0.35, 0.28])
ax_b = fig.add_axes([0.46, 0.22, 0.18, 0.28])
ax_i = fig.add_axes([0.67, 0.05, 0.32, 0.87])
for ax in (ax_t, ax_i):
    ax.set_facecolor('#0d0d20'); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
for ax in (ax_g, ax_b):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_g.set_xlabel("avancement x (mol)", fontsize=9, color='#aaa', labelpad=1)
ax_g.set_ylabel("n (mol)", fontsize=9, color='#aaa')
ax_g.set_title("Quantités de matière en fonction de x", fontsize=9.5, color='white', pad=3)
ax_b.set_title("État actuel", fontsize=9.5, color='white', pad=3)
ax_b.set_xticks([])
lignes_g = [ax_g.plot([], [], color=c_, lw=2)[0] for c_ in COUL]
curseur_x, = ax_g.plot([], [], color='white', lw=1, ls='--')
anim.ajouter(*lignes_g, curseur_x)
c_t, c_g, c_b, c_i = (Calque(anim, a) for a in (ax_t, ax_g, ax_b, ax_i))

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.02, 0.03, 0.18, 0.15]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(REACTIONS), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(8.5)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
a1 = fig.add_axes([0.30, 0.14, 0.20, 0.022]); a1.set_facecolor('#0d0d20')
a2 = fig.add_axes([0.30, 0.10, 0.20, 0.022]); a2.set_facecolor('#0d0d20')
sl_A = Slider(a1, 'n₀(réactif 1) (mol)', 0.1, 5, valinit=1.5, valstep=0.1, color=COUL[0])
sl_B = Slider(a2, 'n₀(réactif 2) (mol)', 0.1, 5, valinit=2.0, valstep=0.1, color=COUL[1])
for s in (sl_A, sl_B):
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(8.5)
boutons = {}
for k, (cle, txt) in enumerate([('lancer', 'Faire avancer'), ('pause', 'Pause')]):
    axb = fig.add_axes([0.30 + 0.105 * k, 0.03, 0.10, 0.045])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white')
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'reac': list(REACTIONS)[0], 'x': 0.0, 'pause': False}

def donnees():
    esp, coef = REACTIONS[etat['reac']]
    n0 = [sl_A.val, sl_B.val] + [0.0] * (len(esp) - 2)
    xmax = min(n0[0] / coef[0], n0[1] / coef[1])
    return esp, coef, n0, xmax

def quantite(k, x, esp, coef, n0):
    return n0[k] - coef[k] * x if k < 2 else n0[k] + coef[k] * x

def recadrer(v=None):
    esp, coef, n0, xmax = donnees()
    xs = np.linspace(0, xmax, 50)
    for k, l in enumerate(lignes_g):
        if k < len(esp):
            l.set_data(xs, quantite(k, xs, esp, coef, n0))
        else:
            l.set_data([], [])
    ymax = max(max(quantite(k, xmax, esp, coef, n0) for k in range(len(esp))), max(n0)) * 1.15
    ax_g.set_xlim(0, xmax * 1.05); ax_g.set_ylim(0, ymax)
    ax_b.set_xlim(-0.6, len(esp) - 0.4); ax_b.set_ylim(0, ymax)
    etat['x'] = 0.0
    anim.tout_redessiner()

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    esp, coef, n0, xmax = donnees()
    if not etat['pause']:
        etat['x'] = min(etat['x'] + dt * xmax / 6.0, xmax)
    x = etat['x']
    curseur_x.set_data([x, x], [0, ax_g.get_ylim()[1]])
    nr = len(esp)
    lim = [k for k in range(2) if abs(n0[k] / coef[k] - xmax) < 1e-9]

    # --- Tableau
    c = c_t
    c.debut()
    cols = [0.02, 0.17, 0.30] + [0.40 + (k + 0.5) * 0.58 / nr for k in range(nr)]
    c.texte(0.5, 0.93, "Équation de la réaction :   " + etat['reac'], color='#f1c40f', fontsize=12, ha='center',
            va='top', fontweight='bold')
    entetes = ['État', 'Avancement'] + [''] + esp
    for j, h in enumerate(['État du système', 'Avancement (mol)']):
        c.texte(cols[j], 0.72, h, color='#aaa', fontsize=9.5, va='center', fontweight='bold')
    for k, e in enumerate(esp):
        c.texte(cols[3 + k] - 0.02, 0.72, e, color=COUL[k], fontsize=11, ha='center', va='center',
                fontweight='bold')
    rangs = [('état initial', '0', [fmt(n0[k]) for k in range(nr)]),
             ('en cours', 'x', [(f"{fmt(n0[k])} − {coef[k] if coef[k] > 1 else ''}x" if k < 2 else
                                 (f"{coef[k] if coef[k] > 1 else ''}x")) for k in range(nr)]),
             (f"x = {fmt(x)}", fmt(x), [fmt(quantite(k, x, esp, coef, n0)) for k in range(nr)]),
             ('état final', f"x_max = {fmt(xmax)}", [fmt(quantite(k, xmax, esp, coef, n0)) for k in range(nr)])]
    for i, (nom, av, vals) in enumerate(rangs):
        y = 0.55 - i * 0.15
        fond = '#1f2a44' if i == 2 else '#151a2e'
        c.rectangle(0.01, y - 0.065, 0.98, 0.13, facecolor=fond, edgecolor='#333', lw=0.8)
        c.texte(cols[0], y, nom, color='white', fontsize=10, va='center', fontweight='bold' if i == 2 else 'normal')
        c.texte(cols[1], y, av, color='white', fontsize=10, va='center')
        for k, v in enumerate(vals):
            gras = i == 3 and k in lim
            c.texte(cols[3 + k] - 0.02, y, v, color='#e74c3c' if gras else 'white', fontsize=10, ha='center',
                    va='center', fontweight='bold' if gras else 'normal')
    c.fin()

    # --- Barres
    c = c_b
    c.debut()
    for k in range(nr):
        q = quantite(k, x, esp, coef, n0)
        c.rectangle(k - 0.35, 0, 0.7, max(q, 0), facecolor=COUL[k], alpha=0.85)
        c.texte(k, -0.03 * ax_b.get_ylim()[1], esp[k], color='#ccc', fontsize=8.5, ha='center', va='top',
                clip_on=False)
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    x1, x2 = n0[0] / coef[0], n0[1] / coef[1]
    stoech = abs(x1 - x2) < 1e-9
    lignes = [
        ("L'avancement x", '#f1c40f', 11, 'bold', False),
        ("Il décrit l'évolution du système : à chaque avancement x,", '#ccc', 9.5, 'normal', False),
        ("les réactifs disparaissent et les produits apparaissent", '#ccc', 9.5, 'normal', False),
        ("en proportion des nombres stœchiométriques.", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Recherche de l'avancement maximal", '#f1c40f', 11, 'bold', False),
        (r"$n_0(%s) - %d\,x = 0 \Rightarrow x = %s\ \mathrm{mol}$" % (esp[0].replace('²⁺', '^{2+}').replace('⁺', '^+'),
                                                                     coef[0], fmt(x1)), COUL[0], 12, 'normal', True),
        (r"$n_0 - %d\,x = 0 \Rightarrow x = %s\ \mathrm{mol}\ \ (%s)$" % (coef[1], fmt(x2), esp[1]), COUL[1], 12,
         'normal', True),
        (f"x_max = la plus petite valeur = {fmt(xmax)} mol", 'white', 10.5, 'bold', False),
        ("MÉLANGE STŒCHIOMÉTRIQUE : tous les réactifs sont consommés" if stoech else
         f"Réactif limitant : {esp[lim[0]]} ; {esp[1 - lim[0]]} est en excès", '#2ecc71' if stoech else '#e74c3c',
         10.5, 'bold', False),
        ("", None, 0, '', False),
        ("Condition du mélange stœchiométrique", '#f1c40f', 11, 'bold', False),
        (r"$\dfrac{n_0(\mathrm{A})}{a} = \dfrac{n_0(\mathrm{B})}{b}$", 'white', 13, 'normal', True),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.085 if maths else 0.045
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_reac(label):
    etat['reac'] = label
    esp, _ = REACTIONS[label]
    sl_A.label.set_text(f"n₀({esp[0]}) (mol)")
    sl_B.label.set_text(f"n₀({esp[1]}) (mol)")
    recadrer()

def basculer(cle):
    if cle == 'lancer':
        etat['x'] = 0.0
    else:
        etat['pause'] = not etat['pause']
        boutons['pause'].label.set_text('Reprendre' if etat['pause'] else 'Pause')

radio.on_clicked(on_reac)
sl_A.on_changed(recadrer)
sl_B.on_changed(recadrer)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

on_reac(etat['reac'])
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(REACTIONS)

def regler(k=0, a=1.5, b=2.0):
    radio.set_active(k)
    for s, v in ((sl_A, a), (sl_B, b)):
        if s.val != v:
            s.set_val(v)
    on_reac(NOMS[k])

ETAPES = [
    dict(titre="1. L'état initial",
         texte="On mélange 1,5 mol de méthane et 2,0 mol de dioxygène. Les produits sont absents au départ.",
         eq=r"$\mathrm{CH_4 + 2\,O_2 \rightarrow CO_2 + 2\,H_2O}$",
         action=lambda: regler(), cible=lambda: (ax_t, 0.5, 0.55, 'axes'), duree=10),
    dict(titre="2. L'avancement x",
         texte="Quand l'avancement vaut x, x mol de CH₄ et 2x mol de O₂ ont été consommées ; x mol de CO₂ et 2x mol "
               "de H₂O ont été formées. Les nombres stœchiométriques fixent les proportions.",
         eq=r"$n(\mathrm{CH_4}) = 1{,}5 - x \qquad n(\mathrm{O_2}) = 2{,}0 - 2x$",
         cible=lambda: (ax_t, 0.5, 0.40, 'axes'), duree=13),
    dict(titre="3. Des droites",
         texte="Chaque quantité de matière est une fonction affine de x : les réactifs diminuent, les produits "
               "augmentent. Les pentes sont les nombres stœchiométriques.",
         eq=r"$n = n_0 \pm (\mathrm{coefficient}) \times x$",
         cible=lambda: (ax_g, 0.5, 0.5, 'axes'), duree=12),
    dict(titre="4. L'avancement maximal",
         texte="La transformation s'arrête dès qu'un réactif est épuisé. On résout n = 0 pour chaque réactif : on "
               "trouve 1,5 mol pour CH₄ et 1,0 mol pour O₂. On garde la plus petite valeur.",
         eq=r"$x_{max} = \min\left(\dfrac{1{,}5}{1} ; \dfrac{2{,}0}{2}\right) = 1{,}0\ \mathrm{mol}$",
         cible=lambda: (ax_i, 0.4, 0.62, 'axes'), duree=13),
    dict(titre="5. Le réactif limitant",
         texte="Le dioxygène est le réactif limitant ; il reste 0,5 mol de méthane en excès. L'état final se lit "
               "dans la dernière ligne du tableau.",
         eq=r"$n_f(\mathrm{CH_4}) = 1{,}5 - 1{,}0 = 0{,}5\ \mathrm{mol}$",
         cible=lambda: (ax_t, 0.5, 0.10, 'axes'), duree=12),
    dict(titre="6. Le mélange stœchiométrique",
         texte="Avec 3,0 mol de dioxygène pour 1,5 mol de méthane, les deux réactifs s'épuisent en même temps.",
         eq=r"$\dfrac{n_0(\mathrm{CH_4})}{1} = \dfrac{n_0(\mathrm{O_2})}{2} = 1{,}5\ \mathrm{mol}$",
         action=lambda: regler(0, 1.5, 3.0), cible=lambda: (ax_b, 0.5, 0.1, 'axes'), duree=13),
    dict(titre="7. Une autre réaction",
         texte="2 Al + 3 Cu²⁺ : avec 1,5 mol d'aluminium et 2,0 mol d'ions cuivre, x_max = 0,67 mol, les ions Cu²⁺ "
               "sont limitants.",
         eq=r"$x_{max} = \min\left(\dfrac{1{,}5}{2} ; \dfrac{2{,}0}{3}\right) = 0{,}67\ \mathrm{mol}$",
         action=lambda: regler(1, 1.5, 2.0), cible=lambda: (ax_i, 0.4, 0.58, 'axes'), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Méthane : n₀(CH₄) = 1,5 mol, n₀(O₂) = 2,0 mol. Calculez x_max et
#    identifiez le réactif limitant. Vérifiez l'état final.
# 2. Trouvez n₀(O₂) pour un mélange stœchiométrique avec 1,5 mol de CH₄.
# 3. Pourquoi les droites des réactifs ont-elles des pentes différentes ?
