# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Statique des fluides — pression, profondeur et vérin hydraulique
# Niveau : Terminale STI2D (Chap. 17 : mécanique des fluides)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - Pression et force pressante :  P = F / S   ⇔   F = P × S  (1 bar = 10⁵ Pa)
# - Pression relative = pression absolue − pression atmosphérique
#   (manomètre : relative ; baromètre : absolue)
# - Loi fondamentale de la statique des fluides :
#     P_B − P_A = ρ g (z_A − z_B)   ;   sous la surface : P = P₀ + ρ g h
# - Vérin / presse hydraulique : la pression se transmet dans le liquide,
#     F₁ / S₁ = F₂ / S₂   →   F₂ = F₁ × S₂ / S₁
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

P0, G = 1.013e5, 9.81
RHO_MER = 1025.0
rng = np.random.default_rng(17)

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
titre = fig.suptitle("Statique des fluides : pression, profondeur et vérin hydraulique", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax = fig.add_axes([0.03, 0.22, 0.40, 0.70])
ax_g = fig.add_axes([0.48, 0.22, 0.20, 0.70])
ax_i = fig.add_axes([0.71, 0.05, 0.28, 0.73])
for a in (ax, ax_i):
    a.set_facecolor('#0d0d20'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_edgecolor('#333')
ax.set_xlim(0, 10); ax.set_ylim(0, 10)
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
ax_g.set_facecolor('#080818'); ax_g.tick_params(colors='#aaa', labelsize=8)
ax_g.grid(True, alpha=0.15, color='#444')
for sp in ax_g.spines.values(): sp.set_edgecolor('#333')
courbe, = ax_g.plot([], [], color='#3498db', lw=2.5)
courbe2, = ax_g.plot([], [], color='#2ecc71', lw=1.5, ls='--')
anim.ajouter(courbe, courbe2)
c, c_g, c_i = Calque(anim, ax), Calque(anim, ax_g), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.71, 0.80, 0.28, 0.12]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
MODES = ['Plongeur : pression et profondeur', 'Barrage', 'Vérin hydraulique']
radio = sans_blit(RadioButtons, ax_r, MODES, active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(10)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

def curseur(rect, nom, a, b, v0, pas, col):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)
    return s

sl_h = curseur([0.13, 0.12, 0.25, 0.022], 'profondeur h (m)', 0, 40, 10, 0.5, '#3498db')
sl_H = curseur([0.13, 0.12, 0.25, 0.022], "hauteur d'eau H (m)", 10, 100, 60, 1, '#3498db')
sl_F1 = curseur([0.13, 0.12, 0.25, 0.022], 'force F₁ (N)', 10, 300, 100, 5, '#e67e22')
sl_S = curseur([0.13, 0.06, 0.25, 0.022], 'rapport S₂ / S₁', 2, 50, 20, 1, '#2ecc71')
WID = {0: [sl_h], 1: [sl_H], 2: [sl_F1, sl_S]}

etat = {'mode': 0, 't': 0.0, 'b': np.column_stack([rng.uniform(3.5, 6.5, 12), rng.uniform(0, 1, 12)])}

def montrer(w, vis):
    for a in [w.ax, *w.ax.get_children(), w.label, w.valtext]:
        if not hasattr(a, '_vis0'):
            a._vis0 = a.get_visible()
        a.set_visible(vis and a._vis0)

def changer(label=None):
    m = MODES.index(radio.value_selected)
    etat['mode'] = m
    for k, ws in WID.items():
        for w in ws:
            montrer(w, k == m)
    if m == 0:
        ax_g.set_xlim(0, 6); ax_g.set_ylim(40, 0)
        ax_g.set_xlabel("pression (bar)", fontsize=9, color='#aaa', labelpad=1)
        ax_g.set_ylabel("profondeur h (m)", fontsize=9, color='#aaa')
        hh = np.linspace(0, 40, 50)
        courbe.set_data((P0 + RHO_MER * G * hh) / 1e5, hh)
        courbe2.set_data(RHO_MER * G * hh / 1e5, hh)
        ax_g.set_title("bleu : absolue   vert : relative", fontsize=9.5, color='white', pad=4)
    elif m == 1:
        ax_g.set_xlim(0, 11); ax_g.set_ylim(100, 0)
        ax_g.set_xlabel("pression relative (bar)", fontsize=9, color='#aaa', labelpad=1)
        ax_g.set_ylabel("profondeur (m)", fontsize=9, color='#aaa')
        courbe.set_data([], []); courbe2.set_data([], [])
        ax_g.set_title("pression sur le barrage", fontsize=9.5, color='white', pad=4)
    else:
        ax_g.set_xlim(0, 1); ax_g.set_ylim(0, 1)
        ax_g.set_xlabel("", fontsize=9); ax_g.set_ylabel("", fontsize=9)
        courbe.set_data([], []); courbe2.set_data([], [])
        ax_g.set_title("forces sur les pistons", fontsize=9.5, color='white', pad=4)
    ax_g.set_xticks([]) if m == 2 else ax_g.set_xticks(ax_g.get_xticks())
    if m != 2:
        ax_g.xaxis.set_major_locator(mpl.ticker.AutoLocator()); ax_g.yaxis.set_major_locator(mpl.ticker.AutoLocator())
    else:
        ax_g.set_yticks([])
    anim.tout_redessiner()

radio.on_clicked(changer)

# ============================================================
# TRACÉS
# ============================================================

def lignes_panneau(lignes):
    c_i.debut()
    T = ax_i.transAxes
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.095 if maths else 0.054
    c_i.fin()

def plongeur(dt):
    h = sl_h.val
    Prel = RHO_MER * G * h
    Pabs = P0 + Prel
    yd = 9 - 8 * h / 40                   # position du plongeur dans la scène
    b = etat['b']
    b[:, 1] = (b[:, 1] + dt * 0.25) % 1
    yb = yd + 0.6 + b[:, 1] * (9 - yd - 0.6)
    c.debut()
    c.rectangle(0, 0, 10, 9, facecolor='#154360', alpha=0.9)
    c.rectangle(0, 9, 10, 1, facecolor='#1b2631')
    c.texte(0.2, 9.5, f"air : P₀ = 1,013 bar", color='#ccc', fontsize=9, va='center')
    c.ligne(np.where(h > 0.5, b[:, 0] + 0.15 * np.sin(6 * b[:, 1]), np.nan), yb, 'o', color='#d6eaf8', ms=4,
            mfc='none')
    for k in range(0, 41, 10):
        c.hligne(9 - 8 * k / 40, color='#5dade2', lw=0.5, ls=':')
        c.texte(9.8, 9 - 8 * k / 40 + 0.08, f"{k} m", color='#85c1e9', fontsize=8.5, ha='right', va='bottom')
    # plongeur stylisé
    c.ligne([5.0], [yd + 0.35], 'o', color='#f5cba7', ms=14, mec='#17202a')
    c.ligne([5.0, 5.0], [yd + 0.1, yd - 0.9], '-', color='#17202a', lw=7)
    c.ligne([4.5, 5.0, 5.5], [yd - 0.5, yd - 0.1, yd - 0.5], '-', color='#17202a', lw=3)
    c.ligne([4.8, 4.6], [yd - 0.9, yd - 1.4], '-', color='#17202a', lw=3)
    c.ligne([5.2, 5.4], [yd - 0.9, yd - 1.4], '-', color='#17202a', lw=3)
    L = 0.25 + 0.35 * Pabs / 5e5
    for a in np.linspace(0, 2 * np.pi, 9)[:-1]:
        x0, y0 = 5 + 1.3 * np.cos(a), yd - 0.3 + 1.3 * np.sin(a)
        c.fleche(x0, y0, x0 - L * np.cos(a), y0 - L * np.sin(a), color='#f1c40f', lw=1.5, taille=8)
    c.texte(5.0, yd - 1.8, f"P_abs = {fmt(Pabs / 1e5, 2)} bar", color='white', fontsize=10, ha='center', va='top',
            fontweight='bold')
    c.texte(0.2, 0.4, "les forces pressantes s'exercent dans toutes les directions", color='#f9e79f', fontsize=8.5)
    c.fin()
    c_g.debut()
    c_g.ligne([Pabs / 1e5], [h], 'o', color='white', ms=8)
    c_g.ligne([Prel / 1e5], [h], 'o', color='#2ecc71', ms=7)
    c_g.fin()
    lignes_panneau([
        ("Pression et force pressante", '#f1c40f', 11, 'bold', False),
        (r"$P = \dfrac{F}{S} \qquad 1\ \mathrm{bar} = 10^5\ \mathrm{Pa}$", 'white', 13, 'normal', True),
        ("Loi fondamentale de la statique des fluides", '#f1c40f', 11, 'bold', False),
        (r"$P = P_0 + \rho\,g\,h$", 'white', 14, 'normal', True),
        (f"ρ(eau de mer) = 1 025 kg/m³ ; h = {fmt(h, 1)} m", '#ccc', 9.5, 'normal', False),
        (f"ρ g h = 1 025 × 9,81 × {fmt(h, 1)} = {fmt(Prel / 1e5, 2)} bar", '#2ecc71', 10, 'bold', False),
        (f"pression absolue : {fmt(Pabs / 1e5, 2)} bar (baromètre)", '#3498db', 10, 'bold', False),
        (f"pression relative : {fmt(Prel / 1e5, 2)} bar (manomètre)", '#2ecc71', 10, 'bold', False),
        ("", None, 0, '', False),
        ("Tous les 10 m environ, la pression augmente", '#ccc', 9.5, 'normal', False),
        ("de 1 bar. Elle ne dépend que de la profondeur.", '#ccc', 9.5, 'normal', False),
        (f"Sur un masque de 100 cm² : F = P × S = {fmt(Pabs * 0.01, 0)} N", '#f1c40f', 9.5, 'normal', False),
    ])

def barrage(dt):
    H = sl_H.val
    ech = 8.0 / 100
    yh = 1 + H * ech
    c.debut()
    c.rectangle(0, 1, 6, H * ech, facecolor='#154360', alpha=0.9)
    c.polygone(np.array([(6, 1), (6, 9.5), (6.8, 9.5), (8.5, 1)]), facecolor='#7f8c8d', edgecolor='#bdc3c7', lw=1.2)
    c.rectangle(0, 0, 10, 1, facecolor='#6e2c00', alpha=0.6)
    for k in range(1, 9):
        z = H * k / 8
        y = yh - z * ech
        L = 2.5 * z / 100
        c.fleche(6 - L - 0.05, y, 6 - 0.05, y, color='#f1c40f', lw=1.5, taille=8)
    c.ligne([6 - 2.5 * H / 100, 6], [1, 1], '-', color='#f1c40f', lw=1)
    c.ligne([6, 6 - 2.5 * H / 100], [yh, 1], '--', color='#f1c40f', lw=1)
    c.texte(0.2, yh + 0.15, "surface libre : P = P₀", color='#85c1e9', fontsize=9, va='bottom')
    c.texte(0.2, 1.2, f"fond : P_rel = {fmt(RHO_MER / RHO_MER * 1000 * G * H / 1e5, 2)} bar", color='white',
            fontsize=10, fontweight='bold')
    c.texte(7.3, 0.4, "barrage", color='#d5dbdb', fontsize=10, ha='center')
    c.fin()
    zz = np.linspace(0, H, 30)
    c_g.debut()
    c_g.ligne(1000 * G * zz / 1e5, zz, '-', color='#3498db', lw=2.5)
    c_g.ligne([1000 * G * H / 1e5], [H], 'o', color='white', ms=8)
    c_g.fin()
    Pm = 1000 * G * H / 2
    lignes_panneau([
        ("Pression sur un barrage", '#f1c40f', 11, 'bold', False),
        (r"$P_{rel}(z) = \rho\,g\,z$", 'white', 14, 'normal', True),
        ("La pression augmente linéairement avec la", '#ccc', 9.5, 'normal', False),
        ("profondeur : elle est maximale au pied du barrage.", '#ccc', 9.5, 'normal', False),
        (f"au fond (z = {fmt(H, 0)} m) : P_rel = 1 000 × 9,81 × {fmt(H, 0)}", '#ccc', 9.5, 'normal', False),
        (f"P_rel = {fmt(1000 * G * H / 1e5, 2)} bar", '#2ecc71', 11, 'bold', False),
        ("", None, 0, '', False),
        ("Force pressante (par mètre de largeur)", '#f1c40f', 11, 'bold', False),
        (r"$F = P_{moy} \times S \qquad P_{moy} = \dfrac{\rho\,g\,H}{2}$", 'white', 13, 'normal', True),
        (f"F = {fmt(Pm / 1e5, 2)} × 10⁵ × {fmt(H, 0)} × 1 = {fmt(Pm * H / 1e6, 1)} × 10⁶ N", '#e67e22', 10,
         'bold', False),
        ("C'est pourquoi un barrage est plus épais à la base.", '#ccc', 9.5, 'normal', False),
    ])

def verin(dt):
    F1, r = sl_F1.val, sl_S.val
    S1 = 1e-3                               # 10 cm²
    S2 = r * S1
    P = F1 / S1
    F2 = P * S2
    etat['t'] = (etat['t'] + dt * 0.3) % 2
    u = etat['t'] if etat['t'] < 1 else 2 - etat['t']        # aller-retour du piston
    d1 = 2.0 * u                            # course du petit piston
    d2 = d1 / r * 2.5                       # course du grand piston (amplifiée ×2,5 pour être visible)
    w1, w2 = 0.6, 0.6 * np.sqrt(r) * 0.6
    w2 = min(w2, 3.6)
    x1, x2 = 1.8, 6.5
    c.debut()
    niv1 = 6.5 - d1
    niv2 = 5.0 + d2
    c.polygone(np.array([(x1 - w1 / 2, 1), (x2 + w2 / 2, 1), (x2 + w2 / 2, niv2), (x2 - w2 / 2, niv2),
                         (x2 - w2 / 2, 2), (x1 + w1 / 2, 2), (x1 + w1 / 2, niv1), (x1 - w1 / 2, niv1)]),
               facecolor='#a04000', alpha=0.85, edgecolor='#d5dbdb', lw=1.5)
    c.rectangle(x1 - w1 / 2, niv1, w1, 0.25, facecolor='#bdc3c7', edgecolor='white', lw=1)
    c.rectangle(x2 - w2 / 2, niv2, w2, 0.25, facecolor='#bdc3c7', edgecolor='white', lw=1)
    c.fleche(x1, niv1 + 0.25 + 0.4 + 1.2 * F1 / 300, x1, niv1 + 0.3, color='#e67e22', lw=3, taille=14)
    c.texte(x1 + 0.4, niv1 + 1.0, "F₁", color='#e67e22', fontsize=12, fontweight='bold')
    # voiture sur le grand piston
    yc = niv2 + 0.25
    c.rectangle(x2 - 1.2, yc + 0.25, 2.4, 0.6, facecolor='#2874a6', edgecolor='white', lw=1)
    c.rectangle(x2 - 0.7, yc + 0.85, 1.3, 0.45, facecolor='#2874a6', edgecolor='white', lw=1)
    for xr in (x2 - 0.75, x2 + 0.75):
        c.ligne([xr], [yc + 0.22], 'o', color='#17202a', ms=11, mec='#aab7b8', mew=1.5)
    c.texte(x2 + 1.4, yc + 0.6, "F₂", color='#2ecc71', fontsize=12, fontweight='bold')
    c.texte(5.0, 0.4, f"même pression partout dans le liquide : P = {fmt(P / 1e5, 1)} bar", color='#f9e79f',
            fontsize=10, ha='center', fontweight='bold')
    c.fin()
    c_g.debut()
    hmax = max(F2, 1)
    c_g.rectangle(0.12, 0.08, 0.3, 0.85 * F1 / hmax, facecolor='#e67e22')
    c_g.rectangle(0.58, 0.08, 0.3, 0.85, facecolor='#2ecc71')
    c_g.texte(0.27, 0.03, "F₁", color='#e67e22', fontsize=11, ha='center', fontweight='bold')
    c_g.texte(0.73, 0.03, "F₂", color='#2ecc71', fontsize=11, ha='center', fontweight='bold')
    c_g.texte(0.27, 0.1 + 0.85 * F1 / hmax, f"{fmt(F1, 0)} N", color='white', fontsize=9, ha='center')
    c_g.texte(0.73, 0.95, f"{fmt(F2, 0)} N", color='white', fontsize=9, ha='center')
    c_g.fin()
    lignes_panneau([
        ("Transmission de la pression (vérin)", '#f1c40f', 11, 'bold', False),
        (r"$P = \dfrac{F_1}{S_1} = \dfrac{F_2}{S_2}$", 'white', 14, 'normal', True),
        (f"S₁ = 10 cm² ; S₂ = {fmt(S2 * 1e4, 0)} cm²", '#ccc', 10, 'normal', False),
        (f"P = {fmt(F1, 0)} / (10 × 10⁻⁴) = {fmt(P / 1e5, 2)} × 10⁵ Pa", '#f9e79f', 10, 'normal', False),
        (r"$F_2 = F_1 \times \dfrac{S_2}{S_1} = %s \times %d = %s\ \mathrm{N}$" % (fmt(F1, 0), int(r), fmt(F2, 0)),
         '#2ecc71', 13, 'normal', True),
        (f"soit le poids d'une masse de {fmt(F2 / G, 0)} kg", '#2ecc71', 10, 'bold', False),
        ("", None, 0, '', False),
        ("Le liquide étant incompressible, le volume", '#ccc', 9.5, 'normal', False),
        ("déplacé est le même : le grand piston monte", '#ccc', 9.5, 'normal', False),
        (f"{int(r)} fois moins que le petit ne descend.", '#ccc', 9.5, 'normal', False),
        ("On gagne en force ce que l'on perd en déplacement.", '#ccc', 9.5, 'normal', False),
    ])

def update(dt):
    m = etat['mode']

    (plongeur, barrage, verin)[m](dt)

# ============================================================
# LANCEMENT
# ============================================================

changer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(mode=0, h=10, H=60, F1=100, r=20):
    if etat['mode'] != mode:
        radio.set_active(mode)
    for s, v in ((sl_h, h), (sl_H, H), (sl_F1, F1), (sl_S, r)):
        if s.val != v:
            s.set_val(v)

ETAPES = [
    dict(titre="1. La pression atmosphérique",
         texte="L'air exerce une pression sur toute surface : 1,013 bar. Sur 1 m², la force pressante vaut environ "
               "10⁵ N, le poids de 10 tonnes !",
         eq=r"$P = \dfrac{F}{S} \qquad F = P_0 \times S = 1{,}013 \times 10^5\ \mathrm{N}$",
         action=lambda: regler(h=0), cible=lambda: (ax, 2.0, 9.5), duree=12),
    dict(titre="2. Les forces pressantes dans l'eau",
         texte="Sous l'eau, le plongeur subit des forces pressantes perpendiculaires à sa surface, dans toutes les "
               "directions.",
         eq=r"$\vec{F}\ \mathrm{perpendiculaire\ à\ la\ paroi}$",
         action=lambda: regler(h=10), cible=lambda: (ax, 5.0, 6.7), duree=11),
    dict(titre="3. La loi fondamentale de la statique des fluides",
         texte="La pression augmente avec la profondeur : à la pression de l'air s'ajoute le poids de la colonne "
               "d'eau située au-dessus.",
         eq=r"$P = P_0 + \rho\,g\,h = 1{,}013 + 1{,}01 = 2{,}02\ \mathrm{bar}$",
         cible=lambda: (ax_i, 0.3, 0.75, 'axes'), duree=13),
    dict(titre="4. Pression absolue et pression relative",
         texte="Un baromètre mesure la pression absolue (par rapport au vide), un manomètre la pression relative "
               "(par rapport à l'atmosphère).",
         eq=r"$P_{rel} = P_{abs} - P_{atm}$",
         cible=lambda: (ax_g, 1.0, 10), duree=12),
    dict(titre="5. Plus profond",
         texte="À 30 m, la pression absolue atteint 4 bar : environ 1 bar de plus tous les 10 m.",
         eq=r"$P(30\ \mathrm{m}) = 1{,}013 + 3{,}02 = 4{,}0\ \mathrm{bar}$",
         action=lambda: regler(h=30), cible=lambda: (ax_g, 4.03, 30), duree=12),
    dict(titre="6. La pression sur un barrage",
         texte="La pression de l'eau sur le barrage augmente linéairement avec la profondeur : elle est maximale au "
               "pied du mur.",
         eq=r"$P_{rel} = \rho\,g\,H = 1\,000 \times 9{,}81 \times 60 = 5{,}9\ \mathrm{bar}$",
         action=lambda: regler(mode=1), cible=lambda: (ax, 4.0, 1.4), duree=13),
    dict(titre="7. La force sur le barrage",
         texte="La force pressante totale sur chaque mètre de largeur se calcule avec la pression moyenne : c'est "
               "pourquoi le barrage est plus épais à sa base.",
         eq=r"$F = \dfrac{\rho\,g\,H}{2} \times H = 1{,}8 \times 10^7\ \mathrm{N}$",
         cible=lambda: (ax_i, 0.5, 0.37, 'axes'), duree=13),
    dict(titre="8. Le vérin hydraulique",
         texte="La pression exercée sur le petit piston se transmet dans tout le liquide. Sur un piston 20 fois plus "
               "grand, la force est 20 fois plus grande.",
         eq=r"$\dfrac{F_1}{S_1} = \dfrac{F_2}{S_2} \Rightarrow F_2 = 100 \times 20 = 2\,000\ \mathrm{N}$",
         action=lambda: regler(mode=2), cible=lambda: (ax, 6.5, 6.0), duree=13),
    dict(titre="9. Soulever une voiture",
         texte="Pour soulever une voiture de 1 200 kg avec un rapport de surfaces de 50, il suffit d'une force de "
               "235 N : le poids d'environ 24 kg.",
         eq=r"$F_1 = \dfrac{m\,g}{50} = \dfrac{1\,200 \times 9{,}81}{50} = 235\ \mathrm{N}$",
         action=lambda: regler(mode=2, F1=235, r=50), cible=lambda: (ax_g, 0.27, 0.15, 'axes'), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Quelle est la pression absolue à 30 m de profondeur ?
# 2. Un manomètre indique 2,5 bar : quelle est la pression absolue ?
# 3. Pourquoi un barrage est-il plus épais à sa base ?
# 4. Quelle force faut-il exercer pour soulever une voiture de 1 200 kg avec S₂/S₁ = 50 ?
