# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Systèmes à ALI — suiveur, non inverseur, inverseur, sommateur
# Niveau : BTS CIEL (C9 : amplificateur linéaire intégré)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# ALI idéal : i⁺ = i⁻ = 0 ; en régime linéaire (bouclage sur E⁻) :
#       v⁺ = v⁻   soit   ε = v⁺ − v⁻ = 0
#   suiveur          s = e
#   non inverseur    s = (1 + R2/R1) e
#   inverseur        s = −(R2/R1) e
#   sommateur        s = −R (e1/R1 + e2/R2)
# La sortie ne peut pas dépasser ±V_sat : sinon elle est écrêtée
# (régime saturé).
# Produit gain-bande passante : |T_0| × Δf = constante (≈ 1 MHz) :
# plus on amplifie, plus la bande passante est étroite.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

MONTAGES = ['suiveur', 'non inverseur', 'inverseur', 'sommateur']
V_SAT = 13.5
GBW = 1e6                     # produit gain-bande passante (Hz)
C_E, C_E2, C_S = '#f1c40f', '#e67e22', '#00d2ff'

def fmt(v, n=2):
    return f"{v:.{n}f}".replace('.', ',')

def ffmt(f):
    return (f"{f / 1e6:.3g} MHz" if f >= 1e6 else f"{f / 1e3:.3g} kHz" if f >= 1e3 else f"{f:.3g} Hz").replace('.', ',')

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
titre = fig.suptitle("Systèmes à ALI : amplifier, suivre, sommer… et saturer", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_c = fig.add_axes([0.02, 0.50, 0.33, 0.42])
ax_o = fig.add_axes([0.40, 0.53, 0.30, 0.37])
ax_b = fig.add_axes([0.06, 0.22, 0.64, 0.22])
ax_i = fig.add_axes([0.74, 0.05, 0.25, 0.86])
ax_c.set_facecolor('#0d0d20'); ax_c.set_xticks([]); ax_c.set_yticks([])
ax_c.set_xlim(0, 12); ax_c.set_ylim(0, 8)
for sp in ax_c.spines.values(): sp.set_edgecolor('#333')
for ax in (ax_o, ax_b):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444', which='both')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_o.set_xlim(0, 2); ax_o.set_ylim(-16, 16)
ax_o.set_xlabel("t / T", fontsize=8.5, color='#aaa', labelpad=1)
ax_o.set_ylabel("tension (V)", fontsize=8.5, color='#aaa')
ax_o.axhline(V_SAT, color='#e74c3c', lw=1, ls='--'); ax_o.axhline(-V_SAT, color='#e74c3c', lw=1, ls='--')
ax_o.text(1.98, V_SAT + 0.5, '+V_sat', color='#e74c3c', fontsize=8, ha='right')
ax_o.text(1.98, -V_SAT - 0.5, '−V_sat', color='#e74c3c', fontsize=8, ha='right', va='top')
ax_o.set_title("e(t) en jaune, s(t) en bleu", fontsize=9.5, color='white', pad=3)
ax_b.set_xscale('log'); ax_b.set_xlim(10, 1e7); ax_b.set_ylim(-20, 45)
ax_b.set_xlabel("f (Hz)", fontsize=8.5, color='#aaa', labelpad=1)
ax_b.set_ylabel("G_dB", fontsize=8.5, color='#aaa')
ax_b.set_title("Gain du système (ALI réel : produit gain-bande)", fontsize=9.5, color='white', pad=3)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)

le, = ax_o.plot([], [], color=C_E, lw=2)
le2, = ax_o.plot([], [], color=C_E2, lw=1.5, ls='--')
lsl, = ax_o.plot([], [], color=C_S, lw=1, ls=':', alpha=0.7)
ls_, = ax_o.plot([], [], color=C_S, lw=2.4)
lb, = ax_b.plot([], [], color=C_S, lw=2)
pb, = ax_b.plot([], [], 'o', color='white', ms=8, mec=C_S, mew=2)
anim.ajouter(le, le2, lsl, ls_, pb)
c_c, c_o, c_b, c_i = (Calque(anim, a) for a in (ax_c, ax_o, ax_b, ax_i))

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.02, 0.02, 0.10, 0.13]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, MONTAGES, active=2, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

def curseur(rect, nom, a, b, v0, pas, col):
    ax = fig.add_axes(rect); ax.set_facecolor('#0d0d20')
    s = Slider(ax, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white')
    anim.curseur(s)
    return s

sl_E = curseur([0.19, 0.13, 0.15, 0.022], 'E (V)', 0.1, 10, 1.0, 0.1, C_E)
sl_R1 = curseur([0.19, 0.09, 0.15, 0.022], 'R1 (kΩ)', 1, 100, 10, 1, '#bbb')
sl_R2 = curseur([0.19, 0.05, 0.15, 0.022], 'R2 (kΩ)', 1, 470, 47, 1, '#bbb')
sl_e2 = curseur([0.19, 0.01, 0.15, 0.022], 'e2 (V)', -5, 5, 2.0, 0.1, C_E2)
sl_f = curseur([0.45, 0.13, 0.18, 0.022], 'log f', 1, 7, 3, 0.01, C_S)
sl_f.valtext.set_visible(False)
etiq_f = fig.text(0.665, 0.141, '', color='white', fontsize=9, va='center')
anim.ajouter(etiq_f, lent=True)
axb = fig.add_axes([0.45, 0.06, 0.08, 0.045])
btn = sans_blit(Button, axb, 'Pause', color='#2c2c54', hovercolor='#2c2c54')
btn.label.set_color('white')
anim.ajouter(btn.label, lent=True)

etat = {'montage': 'inverseur', 'phase': 0.0, 'pause': False}

def gain():
    R1, R2 = sl_R1.val, sl_R2.val
    return {'suiveur': 1.0, 'non inverseur': 1 + R2 / R1, 'inverseur': -R2 / R1,
            'sommateur': -R2 / R1}[etat['montage']]

def bande():
    """Bande passante Δf du système : |T_0| × Δf = GBW (non inverseur, suiveur) ;
    pour l'inverseur on prend aussi |T_0| × Δf ≈ GBW (cours)."""
    return GBW / max(abs(gain()), 1.0)

def recalculer(v=None):
    T0 = abs(gain())
    f = np.logspace(1, 7, 300)
    lb.set_data(f, 20 * np.log10(T0 / np.sqrt(1 + (f / bande())**2)))
    anim.tout_redessiner()

# ============================================================
# SCHÉMA
# ============================================================

def resistance(c, x0, y0, x1, y1, nom, val):
    d = np.array([x1 - x0, y1 - y0]); L = np.hypot(*d); u = d / L
    a = np.array([x0, y0]) + u * (L / 2 - 0.55); b = np.array([x0, y0]) + u * (L / 2 + 0.55)
    c.ligne([x0, a[0]], [y0, a[1]], color='#ddd', lw=1.5)
    c.ligne([b[0], x1], [b[1], y1], color='#ddd', lw=1.5)
    n = np.array([-u[1], u[0]]) * 0.22
    c.polygone([a + n, b + n, b - n, a - n], facecolor='#0d0d20', edgecolor='#bdc3c7', lw=1.8)
    m = (a + b) / 2
    c.texte(m[0] + n[0] * 3, m[1] + n[1] * 3 + 0.1, f"{nom} = {val:.0f} kΩ", color='#bdc3c7', fontsize=8.5,
            ha='center', va='center')

def ali(c, x, y, vp, vm):
    """Triangle de l'ALI, entrée E⁻ en haut, E⁺ en bas, sortie à droite."""
    c.polygone([[x, y + 1.3], [x, y - 1.3], [x + 2.4, y]], facecolor='#1c2833', edgecolor='white', lw=2)
    c.texte(x + 0.25, y + 0.65, '−', color='white', fontsize=13, va='center', fontweight='bold')
    c.texte(x + 0.25, y - 0.65, '+', color='white', fontsize=13, va='center', fontweight='bold')
    c.texte(x + 0.9, y, '∞', color='#aaa', fontsize=11, va='center')
    c.texte(x - 0.15, y + 0.95, f"v⁻ = {fmt(vm)} V", color='#aaa', fontsize=8, ha='right')
    c.texte(x - 0.15, y - 1.15, f"v⁺ = {fmt(vp)} V", color='#aaa', fontsize=8, ha='right', va='top')

def schema(c, e, e2, s, sature):
    m = etat['montage']
    R1, R2 = sl_R1.val, sl_R2.val
    x, y = 5.0, 4.0
    vm = 0.0 if m in ('inverseur', 'sommateur') else e
    vp = 0.0 if m in ('inverseur', 'sommateur') else e
    if sature:
        vm = {'suiveur': s, 'non inverseur': s * R1 / (R1 + R2)}.get(m, (e * R2 + s * R1) / (R1 + R2))
    ali(c, x, y, vp, vm)
    c.ligne([x + 2.4, 10.5], [y, y], color='#ddd', lw=1.5)                  # sortie
    c.ligne([10.5], [y], 'o', color=C_S, ms=6)
    c.texte(10.6, y + 0.35, 's', color=C_S, fontsize=11, fontweight='bold')
    c.ligne([10.5, 10.5], [y - 0.2, 0.8], color=C_S, lw=1, ls=':')
    if m == 'suiveur':
        c.ligne([x, 2.0], [y - 0.65, y - 0.65], color='#ddd', lw=1.5)
        c.ligne([x, x - 0.6, x - 0.6, 8.5, 8.5], [y + 0.65, y + 0.65, 6.8, 6.8, y], color='#ddd', lw=1.5)
        entree = (2.0, y - 0.65)
    elif m == 'non inverseur':
        c.ligne([x, 2.0], [y - 0.65, y - 0.65], color='#ddd', lw=1.5)
        c.ligne([x, x - 0.6, x - 0.6], [y + 0.65, y + 0.65, 6.8], color='#ddd', lw=1.5)
        resistance(c, x - 0.6, 6.8, 8.5, 6.8, 'R2', R2)
        c.ligne([8.5, 8.5], [6.8, y], color='#ddd', lw=1.5)
        resistance(c, 3.2, 6.8, x - 0.6, 6.8, 'R1', R1)
        c.ligne([3.2, 3.2], [6.8, 6.2], color='#ddd', lw=1.5)
        c.ligne([2.9, 3.5], [6.2, 6.2], color='#ddd', lw=2)                 # masse
        entree = (2.0, y - 0.65)
    else:
        c.ligne([x, x - 0.6, x - 0.6], [y - 0.65, y - 0.65, y - 1.8], color='#ddd', lw=1.5)
        c.ligne([x - 0.9, x - 0.3], [y - 1.8, y - 1.8], color='#ddd', lw=2)  # masse
        resistance(c, 1.0, y + 0.65, x, y + 0.65, 'R1', R1)
        c.ligne([x - 0.6, x - 0.6], [y + 0.65, 6.8], color='#ddd', lw=1.5)
        resistance(c, x - 0.6, 6.8, 8.5, 6.8, 'R2' if m == 'inverseur' else 'R', R2)
        c.ligne([8.5, 8.5], [6.8, y], color='#ddd', lw=1.5)
        entree = (1.0, y + 0.65)
        if m == 'sommateur':
            resistance(c, 1.0, 2.6, x - 0.6, 2.6, 'R2', R1)
            c.ligne([x - 0.6, x - 0.6], [2.6, y + 0.65], color='#ddd', lw=1.5)
            c.ligne([1.0], [2.6], 'o', color=C_E2, ms=6)
            c.texte(0.3, 2.6, 'e2', color=C_E2, fontsize=11, va='center', fontweight='bold')
    c.ligne([entree[0]], [entree[1]], 'o', color=C_E, ms=6)
    c.texte(entree[0] - 0.7, entree[1], 'e' if m != 'sommateur' else 'e1', color=C_E, fontsize=11,
            va='center', fontweight='bold')
    c.texte(6.0, 0.6, "ALI idéal : i⁺ = i⁻ = 0" + ("   ;   ε = v⁺ − v⁻ = 0" if not sature else
                                                 "   ;   SATURATION : ε ≠ 0"),
            color='#2ecc71' if not sature else '#e74c3c', fontsize=9, ha='center', fontweight='bold')

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    if not etat['pause']:
        etat['phase'] = (etat['phase'] + dt * 0.6) % 1.0
    m = etat['montage']
    E, e2 = sl_E.val, sl_e2.val
    f = 10**sl_f.val
    G = gain()
    fc = bande()
    H = G / (1 + 1j * f / fc)                         # ALI réel : passe-bas du 1er ordre
    x = np.linspace(0, 2, 400)
    e = E * np.sin(2 * np.pi * (x - etat['phase']))
    if m == 'sommateur':
        s_lin = -(sl_R2.val / sl_R1.val) * (e + e2) * abs(H) / abs(G)
    else:
        s_lin = abs(H) * E * np.sin(2 * np.pi * (x - etat['phase']) + np.angle(H))
    s = np.clip(s_lin, -V_SAT, V_SAT)
    sature = np.abs(s_lin).max() > V_SAT
    le.set_data(x, e)
    le2.set_data(x, np.full_like(x, e2)) if m == 'sommateur' else le2.set_data([], [])
    lsl.set_data(x, s_lin) if sature else lsl.set_data([], [])
    ls_.set_data(x, s)
    pb.set_data([f], [20 * np.log10(abs(H))])
    etiq_f.set_text(ffmt(f))
    k = 0
    e0, s0 = e[k], s[k]

    c = c_c
    c.debut()
    schema(c, e0, e2, s0, sature)
    c.fin()

    c = c_b
    c.debut()
    c.hligne(20 * np.log10(abs(G)) - 3, color='#2ecc71', lw=1, ls='--')
    c.vligne(fc, color='#2ecc71', lw=1, ls=':')
    c.texte(fc * 1.15, 38, 'Δf = ' + ffmt(fc), color='#2ecc71', fontsize=8.5)
    c.fin()

    c = c_i
    c.debut()
    T = ax_i.transAxes
    R1, R2 = sl_R1.val, sl_R2.val
    eq = {'suiveur': r"$s = e \qquad T_0 = 1$",
          'non inverseur': r"$s = \left(1 + \dfrac{R_2}{R_1}\right) e$",
          'inverseur': r"$s = -\dfrac{R_2}{R_1}\,e$",
          'sommateur': r"$s = -R\left(\dfrac{e_1}{R_1} + \dfrac{e_2}{R_2}\right)$"}[m]
    lignes = [
        (f"Système {m}", '#f1c40f', 11, 'bold', False),
        (eq, 'white', 13, 'normal', True),
        (f"amplification T_0 = {fmt(G)}   →   G_0 = {fmt(20 * np.log10(abs(G)), 1)} dB", 'white', 10, 'normal',
         False),
    ]
    if m == 'inverseur':
        lignes.append(("signe − : s est en opposition de phase avec e", '#ccc', 9.5, 'normal', False))
    if m == 'sommateur':
        lignes.append(("avec R = R1 = R2 : s = −(e1 + e2) (ici R1 = R2)", '#ccc', 9.5, 'normal', False))
    lignes += [
        ("", None, 0, '', False),
        ("Régime de fonctionnement", '#f1c40f', 11, 'bold', False),
        (f"amplitude de s prévue (linéaire) : {fmt(np.abs(s_lin).max(), 1)} V", 'white', 10, 'normal', False),
        ("RÉGIME SATURÉ : s est écrêtée à ±V_sat = ±13,5 V" if sature else
         "régime linéaire : −V_sat < s < +V_sat", '#e74c3c' if sature else '#2ecc71', 10, 'bold', False),
        ("", None, 0, '', False),
        ("Produit gain-bande passante", '#f1c40f', 11, 'bold', False),
        (r"$|T_0| \times \Delta f = \mathrm{constante} = 1\ \mathrm{MHz}$", 'white', 13, 'normal', True),
        (f"|T_0| = {fmt(abs(G), 1)}  →  Δf = {ffmt(fc)}", 'white', 10, 'normal', False),
        (f"à f = {ffmt(f)} : |T| = {fmt(abs(H))}" + ("  (atténué !)" if f > fc else ""),
         '#e67e22' if f > fc else '#ccc', 10, 'normal', False),
        ("Plus on amplifie, plus la bande passante se rétrécit.", '#aaa', 9.5, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.08 if maths else 0.048
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_montage(label):
    etat['montage'] = label
    recalculer()

def pause(event=None):
    etat['pause'] = not etat['pause']
    btn.label.set_text('Reprendre' if etat['pause'] else 'Pause')

radio.on_clicked(on_montage)
for s_ in (sl_R1, sl_R2):
    s_.on_changed(recalculer)
btn.on_clicked(pause)

# ============================================================
# LANCEMENT
# ============================================================

recalculer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(montage=2, E=1.0, R1=10, R2=47, e2=2.0, f=3.0):
    if etat['montage'] != MONTAGES[montage]:
        radio.set_active(montage)
    for s, v in ((sl_E, E), (sl_R1, R1), (sl_R2, R2), (sl_e2, e2), (sl_f, f)):
        if s.val != v:
            s.set_val(v)

ETAPES = [
    dict(titre="1. L'ALI idéal",
         texte="L'amplificateur linéaire intégré a deux entrées, E⁺ et E⁻, et une sortie S. Idéal, il n'absorbe "
               "aucun courant par ses entrées.",
         eq=r"$i^+ = i^- = 0\ \mathrm{A}$",
         action=lambda: regler(montage=0), cible=lambda: (ax_c, 6.0, 4.0), duree=11),
    dict(titre="2. Le régime linéaire",
         texte="Si la sortie est reliée à l'entrée E⁻ (bouclage), l'ALI fonctionne en régime linéaire : les "
               "potentiels des deux entrées sont égaux.",
         eq=r"$v^+ = v^- \quad\mathrm{soit}\quad \varepsilon = v^+ - v^- = 0$",
         cible=lambda: (ax_c, 4.0, 4.0), duree=11),
    dict(titre="3. Le suiveur",
         texte="Le suiveur recopie la tension d'entrée : s = e. Son intérêt : il ne prélève aucun courant à la "
               "source (impédance d'entrée infinie), il « isole » deux étages.",
         eq=r"$s = e \qquad T_0 = 1 \qquad G_{dB} = 0\ \mathrm{dB}$",
         cible=lambda: (ax_o, 0.5, 0.5, 'axes'), duree=12),
    dict(titre="4. L'inverseur",
         texte="La loi des nœuds en E⁻ (avec i⁻ = 0 et v⁻ = 0) donne s = −(R2/R1) e. Ici T_0 = −4,7 : la sortie "
               "est amplifiée et en opposition de phase.",
         eq=r"$\dfrac{e - 0}{R_1} = \dfrac{0 - s}{R_2} \;\Rightarrow\; s = -\dfrac{R_2}{R_1}\,e$",
         action=lambda: regler(montage=2), cible=lambda: (ax_o, 0.5, 0.5, 'axes'), duree=13),
    dict(titre="5. La saturation",
         texte="La sortie ne peut pas dépasser ±V_sat (proche de l'alimentation). Avec E = 4 V, la sortie "
               "calculée atteindrait 18,8 V : elle est écrêtée. L'ALI est en régime saturé.",
         eq=r"$|s| \leq V_{sat}$",
         action=lambda: regler(montage=2, E=4.0), cible=lambda: (ax_o, 0.6, 13.5), duree=13),
    dict(titre="6. Le non inverseur",
         texte="Avec l'entrée sur E⁺, la sortie est en phase avec l'entrée et amplifiée de 1 + R2/R1.",
         eq=r"$s = \left(1 + \dfrac{R_2}{R_1}\right) e \qquad T_0 = 5{,}7$",
         action=lambda: regler(montage=1, E=1.0), cible=lambda: (ax_o, 0.5, 0.5, 'axes'), duree=12),
    dict(titre="7. Le sommateur",
         texte="Le sommateur additionne les tensions d'entrée (au signe près). Ici un signal sinusoïdal e1 et une "
               "tension continue e2 : la sortie est décalée.",
         eq=r"$s = -R\left(\dfrac{e_1}{R_1} + \dfrac{e_2}{R_2}\right)$",
         action=lambda: regler(montage=3, E=1.0, R2=10, e2=2.0), cible=lambda: (ax_o, 0.5, 0.3, 'axes'), duree=13),
    dict(titre="8. Le produit gain-bande passante",
         texte="Un ALI réel se comporte comme un passe-bas : le produit de l'amplification par la bande passante "
               "est constant (ici 1 MHz). Avec |T_0| = 4,7, la bande passante est d'environ 213 kHz.",
         eq=r"$|T_0| \times \Delta f = \mathrm{constante} \approx 1\ \mathrm{MHz}$",
         action=lambda: regler(montage=2, f=5.6), cible=lambda: (ax_b, 2.1e5, 10), duree=14),
    dict(titre="9. Amplifier plus, c'est réduire la bande passante",
         texte="Avec R2 = 470 kΩ, |T_0| = 47 : la bande passante n'est plus que de 21 kHz. Pour amplifier fort "
               "sur une large bande, on met plusieurs étages en cascade.",
         eq=r"$\Delta f = \dfrac{1\ \mathrm{MHz}}{47} \approx 21\ \mathrm{kHz}$",
         action=lambda: regler(montage=2, R2=470, E=0.2, f=4.5), cible=lambda: (ax_b, 2.1e4, 30), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Inverseur : R1 = 10 kΩ, R2 = 47 kΩ. Calculez T_0 et vérifiez.
# 2. Augmentez E : à partir de quelle amplitude la sortie sature-t-elle ?
# 3. Suiveur : quel est son intérêt si s = e ? (impédance d'entrée infinie)
# 4. Non inverseur : choisissez R1 et R2 pour T_0 = 11.
# 5. Augmentez f : à partir de quelle fréquence le gain chute-t-il ?
#    Vérifiez |T_0| × Δf = 1 MHz pour deux gains différents.
# 6. Sommateur : e1 sinusoïdal et e2 continu. Que voit-on en sortie ?
