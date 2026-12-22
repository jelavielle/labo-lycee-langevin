# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Courbe de chauffage de l'eau — énergies de changement d'état
# Niveau : Terminale STI2D (Chap. 3 : changement d'état physique)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# On chauffe de la glace avec une résistance de puissance P constante.
# - Sans changement d'état, la température varie :  Q = m × c × ΔT
# - Pendant un changement d'état, la température reste CONSTANTE
#   (palier) :  Q = m × L
# Données : c_glace = 2,10 × 10³ J/kg/K ; c_eau = 4,18 × 10³ J/kg/K ;
#           c_vapeur = 2,01 × 10³ J/kg/K ;
#           L_fusion = 3,34 × 10⁵ J/kg ; L_vaporisation = 2,26 × 10⁶ J/kg
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox

C_G, C_E, C_V = 2100, 4180, 2010
L_F, L_V = 3.34e5, 2.26e6
N_MOL = 36
rng = np.random.default_rng(4)

def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(',', ' ').replace('.', ',')

def etapes(m, T0, Tf):
    """Liste des étapes : (nom, type, Q, T_début, T_fin, couleur)."""
    e = []
    if T0 < 0:
        e.append(("glace chauffée", 'c', m * C_G * (0 - T0), T0, 0, '#5dade2'))
    e.append(("fusion", 'L', m * L_F, 0, 0, '#a569bd'))
    e.append(("eau chauffée", 'c', m * C_E * (min(Tf, 100) - 0), 0, min(Tf, 100), '#3498db'))
    if Tf > 100:
        e.append(("vaporisation", 'L', m * L_V, 100, 100, '#e67e22'))
        e.append(("vapeur chauffée", 'c', m * C_V * (Tf - 100), 100, Tf, '#e74c3c'))
    return e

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
titre = fig.suptitle("Chauffer de la glace jusqu'à la vapeur : paliers de changement d'état", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax = fig.add_axes([0.05, 0.22, 0.42, 0.68])
ax_m = fig.add_axes([0.50, 0.40, 0.17, 0.50])
ax_i = fig.add_axes([0.70, 0.05, 0.29, 0.87])
ax.set_facecolor('#080818'); ax.tick_params(colors='#aaa', labelsize=8)
ax.grid(True, alpha=0.15, color='#444')
for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax.set_xlabel("énergie reçue Q (kJ)", fontsize=9, color='#aaa', labelpad=1)
ax.set_ylabel("température (°C)", fontsize=9, color='#aaa')
for a in (ax_m, ax_i):
    a.set_facecolor('#0d0d20'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_xlim(0, 1); a.set_ylim(0, 1)
ax_m.set_title("vue microscopique", fontsize=10, color='white', pad=4)
courbe, = ax.plot([], [], color='#555', lw=2, ls='--')
mol_s, = ax_m.plot([], [], 'o', color='#d6eaf8', ms=9, mec='white', mew=0.6, ls='none')
mol_l, = ax_m.plot([], [], 'o', color='#3498db', ms=9, mec='white', mew=0.6, ls='none')
mol_g, = ax_m.plot([], [], 'o', color='#e67e22', ms=9, mec='white', mew=0.6, ls='none')
anim.ajouter(courbe, mol_s, mol_l, mol_g)
c, c_m, c_i = Calque(anim, ax), Calque(anim, ax_m), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def curseur(rect, nom, a, b, v0, pas, col):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)
    return s

sl_m = curseur([0.15, 0.12, 0.20, 0.022], 'masse m (g)', 50, 1000, 200, 10, '#5dade2')
sl_P = curseur([0.15, 0.07, 0.20, 0.022], 'puissance P (W)', 500, 3000, 2000, 100, '#f1c40f')
sl_T0 = curseur([0.47, 0.12, 0.17, 0.022], 'T initiale (°C)', -30, 0, -10, 1, '#5dade2')
sl_Tf = curseur([0.47, 0.07, 0.17, 0.022], 'T finale (°C)', 20, 150, 120, 1, '#e74c3c')
ax_b = fig.add_axes([0.52, 0.25, 0.13, 0.05])
bouton = sans_blit(Button, ax_b, 'recommencer', color='#2c3e50', hovercolor='#34495e')
bouton.label.set_color('white'); bouton.label.set_fontsize(9)

grille = np.array([(0.27 + 0.09 * (k % 6), 0.1 + 0.08 * (k // 6)) for k in range(N_MOL)])
etat = {'Q': 0.0, 'pos': grille.copy(), 'vit': rng.normal(0, 1, (N_MOL, 2)), 'pause': 0.0}

def donnees():
    m = sl_m.val / 1000
    return m, sl_T0.val, sl_Tf.val, etapes(m, sl_T0.val, sl_Tf.val)

def recadrer(v=None):
    m, T0, Tf, e = donnees()
    Qs, Ts = [0.0], [T0]
    for _, _, q, ta, tb, _ in e:
        Qs.append(Qs[-1] + q); Ts.append(tb)
    courbe.set_data(np.array(Qs) / 1000, Ts)
    ax.set_xlim(0, Qs[-1] / 1000 * 1.03); ax.set_ylim(-35, 160)
    anim.tout_redessiner()

def recommencer(ev=None):
    etat['Q'] = 0.0
    etat['pos'][:] = grille

for s in (sl_m, sl_T0, sl_Tf):
    s.on_changed(lambda v: (recadrer(), recommencer()))
bouton.on_clicked(recommencer)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    m, T0, Tf, e = donnees()
    P = sl_P.val
    Qtot = sum(x[2] for x in e)
    # vitesse d'animation : le chauffage complet dure environ 25 s à 2 000 W
    if etat['Q'] >= Qtot:
        etat['pause'] += dt
        if etat['pause'] > 3:
            etat['pause'] = 0.0
            recommencer()
    else:
        etat['Q'] = min(Qtot, etat['Q'] + P * dt * Qtot / (2000 * 25))
    Q = etat['Q']
    # étape courante
    q0, k = 0.0, 0
    for k, (nom, typ, q, ta, tb, col) in enumerate(e):
        if Q <= q0 + q or k == len(e) - 1:
            break
        q0 += q
    nom, typ, q, ta, tb, col = e[k]
    f = 0 if q == 0 else min(1, (Q - q0) / q)
    T = ta + f * (tb - ta)
    # fraction de chaque état
    n_liq = n_gaz = 0
    if nom == 'fusion':
        n_liq = int(round(f * N_MOL))
    elif nom == 'eau chauffée':
        n_liq = N_MOL
    elif nom == 'vaporisation':
        n_gaz = int(round(f * N_MOL)); n_liq = N_MOL - n_gaz
    elif nom == 'vapeur chauffée':
        n_gaz = N_MOL

    # --- Molécules : solide (réseau), liquide (en bas, désordonné), gaz (partout, rapide)
    pos, vit = etat['pos'], etat['vit']
    agit = 0.004 + 0.0002 * (T + 30)
    n_sol = N_MOL - n_liq - n_gaz
    for i in range(N_MOL):
        if i < n_sol:
            pos[i] = grille[i] + rng.normal(0, agit, 2)
        elif i < n_sol + n_liq:
            pos[i] += rng.normal(0, 0.012, 2)
            pos[i, 0] = np.clip(pos[i, 0], 0.06, 0.94)
            pos[i, 1] = np.clip(pos[i, 1], 0.06, 0.48)
        else:
            pos[i] += vit[i] * dt * (0.3 + 0.004 * T)
            for d in (0, 1):
                if not 0.05 < pos[i, d] < 0.95:
                    vit[i, d] *= -1
                    pos[i, d] = np.clip(pos[i, d], 0.05, 0.95)
    for art, a, b in ((mol_s, 0, n_sol), (mol_l, n_sol, n_sol + n_liq), (mol_g, n_sol + n_liq, N_MOL)):
        art.set_data(pos[a:b, 0], pos[a:b, 1])

    # --- Courbe de chauffage
    c.debut()
    qa = 0.0
    for j, (nm, ty, qj, ta_, tb_, cl) in enumerate(e):
        if j < k:
            c.ligne([qa / 1000, (qa + qj) / 1000], [ta_, tb_], '-', color=cl, lw=3)
        elif j == k:
            c.ligne([qa / 1000, Q / 1000], [ta_, T], '-', color=cl, lw=3)
        qa += qj
    c.ligne([Q / 1000], [T], 'o', color='white', ms=8)
    c.hligne(0, color='#a569bd', lw=0.8, ls=':')
    c.hligne(100, color='#e67e22', lw=0.8, ls=':')
    c.texte(ax.get_xlim()[1] * 0.98, 2, "0 °C : fusion", color='#a569bd', fontsize=8.5, ha='right', va='bottom')
    c.texte(ax.get_xlim()[1] * 0.98, 102, "100 °C : ébullition", color='#e67e22', fontsize=8.5, ha='right',
            va='bottom')
    c.texte(Q / 1000, T + 8, f"{fmt(T, 1)} °C", color='white', fontsize=10, ha='center', fontweight='bold')
    c.fin()

    c_m.debut()
    etat_txt = ('solide' if n_sol == N_MOL else 'liquide' if n_liq == N_MOL else 'gaz' if n_gaz == N_MOL
                else nom)
    c_m.texte(0.5, 0.97, f"{etat_txt} — {fmt(T, 1)} °C", color=col, fontsize=10, ha='center', va='top',
              fontweight='bold')
    c_m.fin()

    # --- Panneau
    c_i.debut()
    Tr = ax_i.transAxes
    lignes = [
        ("Énergie reçue par l'eau", '#f1c40f', 11, 'bold', False),
        (r"$Q = m\,c\,\Delta T$  (sans changement d'état)", 'white', 12, 'normal', True),
        (r"$Q = m\,L$  (changement d'état : palier)", 'white', 12, 'normal', True),
        ("", None, 0, '', False),
        (f"m = {fmt(1000 * m, 0)} g   P = {fmt(P, 0)} W", '#ccc', 10, 'normal', False),
    ]
    for j, (nm, ty, qj, ta_, tb_, cl) in enumerate(e):
        if ty == 'c':
            cc = {'glace chauffée': C_G, 'eau chauffée': C_E, 'vapeur chauffée': C_V}[nm]
            det = f"{fmt(m, 3)} × {fmt(cc, 0)} × {fmt(tb_ - ta_, 0)}"
        else:
            det = f"{fmt(m, 3)} × {'3,34 × 10⁵' if nm == 'fusion' else '2,26 × 10⁶'}"
        marque = '▶ ' if j == k else '   '
        lignes.append((f"{marque}Q{j + 1} {nm} : {det} = {fmt(qj / 1000, 1)} kJ", cl, 9.5,
                       'bold' if j == k else 'normal', False))
    lignes += [
        ("", None, 0, '', False),
        (f"énergie totale : {fmt(Qtot / 1000, 1)} kJ", '#2ecc71', 11, 'bold', False),
        (f"durée de chauffage : Δt = Q / P = {fmt(Qtot / P / 60, 1)} min", '#2ecc71', 10, 'normal', False),
        (f"énergie déjà reçue : {fmt(Q / 1000, 1)} kJ  (t = {fmt(Q / P / 60, 1)} min)", 'white', 10, 'normal',
         False),
        ("", None, 0, '', False),
        ("Pendant un palier, l'énergie sert à rompre les", '#ccc', 9.5, 'normal', False),
        ("interactions entre molécules : T reste constante.", '#ccc', 9.5, 'normal', False),
        ("La vaporisation demande 7 fois plus d'énergie", '#ccc', 9.5, 'normal', False),
        ("que la fusion.", '#ccc', 9.5, 'normal', False),
    ]
    y = 0.97
    for txt, cl, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.04, y, txt, transform=Tr, color=cl, fontsize=taille, fontweight=poids, va='top')
        y -= 0.07 if maths else 0.045
    c_i.fin()

# ============================================================
# LANCEMENT
# ============================================================

recadrer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(Q=0.0, P=500, m=200, T0=-10, Tf=120):
    for s, v in ((sl_m, m), (sl_T0, T0), (sl_Tf, Tf), (sl_P, P)):
        if s.val != v:
            s.set_val(v)
    etat['Q'] = Q
    etat['pause'] = 0.0

ETAPES = [
    dict(titre="1. Chauffer la glace",
         texte="On chauffe 200 g de glace à −10 °C. Tant qu'elle reste solide, sa température augmente : l'énergie "
               "reçue est proportionnelle à l'élévation de température.",
         eq=r"$Q_1 = m\,c_{glace}\,\Delta T = 0{,}200 \times 2\,100 \times 10 = 4{,}2\ \mathrm{kJ}$",
         action=lambda: regler(), cible=lambda: (ax, etat['Q'] / 1000, -5), duree=11),
    dict(titre="2. Le palier de fusion",
         texte="À 0 °C, la glace fond : la température reste constante tant qu'il reste de la glace, alors que "
               "l'eau reçoit toujours de l'énergie.",
         eq=r"$Q_2 = m\,L_{fusion} = 0{,}200 \times 3{,}34 \times 10^5 = 66{,}8\ \mathrm{kJ}$",
         action=lambda: regler(Q=5000), cible=lambda: (ax, etat['Q'] / 1000, 0), duree=12),
    dict(titre="3. À l'échelle des molécules",
         texte="Pendant le palier, l'énergie sert à rompre les interactions qui maintiennent les molécules dans le "
               "réseau du solide : elles deviennent libres de glisser les unes sur les autres.",
         eq=r"$\mathrm{solide} \rightarrow \mathrm{liquide} : T = 0\ °\mathrm{C}$",
         cible=lambda: (ax_m, 0.5, 0.45, 'axes'), duree=12),
    dict(titre="4. Chauffer l'eau liquide",
         texte="Une fois toute la glace fondue, la température de l'eau liquide augmente à nouveau. La capacité "
               "thermique de l'eau est deux fois celle de la glace.",
         eq=r"$Q_3 = m\,c_{eau}\,\Delta T = 0{,}200 \times 4\,180 \times 100 = 83{,}6\ \mathrm{kJ}$",
         action=lambda: regler(Q=74000), cible=lambda: (ax, etat['Q'] / 1000, 50), duree=12),
    dict(titre="5. Le palier de vaporisation",
         texte="À 100 °C, l'eau bout. Ce palier est le plus long : séparer complètement les molécules demande "
               "beaucoup d'énergie.",
         eq=r"$Q_4 = m\,L_{vap} = 0{,}200 \times 2{,}26 \times 10^6 = 452\ \mathrm{kJ}$",
         action=lambda: regler(Q=170000, P=1500), cible=lambda: (ax, etat['Q'] / 1000, 100), duree=12),
    dict(titre="6. Le bilan énergétique",
         texte="L'énergie totale est la somme des énergies de chaque étape, avec ou sans changement d'état.",
         eq=r"$Q = Q_1 + Q_2 + Q_3 + Q_4 + Q_5 = 614{,}6\ \mathrm{kJ}$",
         cible=lambda: (ax_i, 0.3, 0.46, 'axes'), duree=11),
    dict(titre="7. La durée de chauffage",
         texte="Avec une résistance de 2 000 W, la durée du chauffage se déduit de la relation entre énergie et "
               "puissance.",
         eq=r"$\Delta t = \dfrac{Q}{P} = \dfrac{614{,}6 \times 10^3}{2\,000} = 307\ \mathrm{s} \approx 5{,}1\ \mathrm{min}$",
         action=lambda: regler(Q=300000, P=2000), cible=lambda: (ax_i, 0.5, 0.42, 'axes'), duree=12),
    dict(titre="8. Exercice du cours",
         texte="500 g de glace à −10 °C sont transformés en eau à 30 °C : il faut chauffer la glace, la fondre, "
               "puis chauffer l'eau liquide.",
         eq=r"$Q = 10{,}5 + 167 + 62{,}7 = 240\ \mathrm{kJ}$",
         action=lambda: regler(Q=0, P=1000, m=500, Tf=30), cible=lambda: (ax_i, 0.3, 0.52, 'axes'), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Pourquoi la température reste-t-elle constante pendant la fusion ?
# 2. Calculez l'énergie pour fondre un glaçon de 50 g à 0 °C.
# 3. Comparez la longueur des paliers de fusion et de vaporisation.
# 4. Doublez la puissance : que devient la durée de chauffage ?
