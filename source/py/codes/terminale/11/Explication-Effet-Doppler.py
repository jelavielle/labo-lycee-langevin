# Créé par lavie, le 19/04/2026 en Python 3.7
# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# SIMULATION INTERACTIVE : Effet Doppler
# Version 3 — animation fluide (blitting, temps réel)
# Niveau : Terminale, STL, Prépa
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# ============================================================
# FONCTIONNALITÉS :
#   - Animation fluide (blitting, temps réel)
#   - Source mobile traversant le champ de gauche à droite
#   - 3 observateurs : gauche, centre (fixe), droite
#   - L'observateur CENTRAL voit la fréquence chuter au passage
#   - Graphique F_perçue(t) : la discontinuité au passage est visible
#   - Slider vitesse (0 → 1.5 × v_son) et fréquence (100 → 1000 Hz)
#   - Cône de Mach si vitesse ≥ v_son
#   - Bouton Rejouer
# ============================================================

import time
import matplotlib as mpl
from matplotlib.transforms import Bbox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.patches import Circle, FancyArrowPatch

# ============================================================
# PARAMÈTRES
# ============================================================

V_SON      = 340.0
V_SRC_INIT = 0.5
F_SRC_INIT = 440.0

XMIN, XMAX = -800, 800
YMIN, YMAX = -500, 500

OBS_GAUCHE  = (-620,  0)
OBS_CENTRE  = (   0, -180)   # légèrement en dessous pour ne pas bloquer la source
OBS_DROITE  = ( 620,  0)

DT_SIM = 0.08   # secondes simulées par image de 40 ms
ACCEL = DT_SIM / 0.040   # temps simulé = ACCEL x temps réel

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
# FIGURE — 3 zones : animation | info | graphique F(t)
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a1a')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')
anim = Animateur(fig)

ax      = fig.add_axes([0.01, 0.30, 0.58, 0.66])   # animation principale
ax_info = fig.add_axes([0.61, 0.55, 0.37, 0.41])   # panneau info
ax_Ft   = fig.add_axes([0.61, 0.30, 0.37, 0.21])   # graphique F(t) observateur centre
ax_fv   = fig.add_axes([0.01, 0.05, 0.37, 0.20])   # graphique F perçue vs vitesse

ax_sl_v  = fig.add_axes([0.42, 0.17, 0.25, 0.03])
ax_sl_f  = fig.add_axes([0.42, 0.11, 0.25, 0.03])
ax_btn   = fig.add_axes([0.70, 0.10, 0.08, 0.08])

# ============================================================
# SETUP AXES
# ============================================================

def setup_axes():
    # --- Panneau animation ---
    ax.cla()
    ax.set_xlim(XMIN, XMAX)
    ax.set_ylim(YMIN, YMAX)
    ax.set_aspect('equal')
    ax.set_facecolor('#080818')
    ax.axis('off')
    # Ligne de passage de la source
    ax.axhline(y=0, color='#ffffff', lw=0.4, alpha=0.15, linestyle='--')

    # --- Panneau info ---
    ax_info.cla()
    ax_info.axis('off')
    ax_info.set_facecolor('#0d0d2b')
    ax_info.set_title("Valeurs en temps réel", fontsize=9, color='#aaa', pad=4)

    # --- Graphique F(t) observateur central ---
    ax_Ft.cla()
    ax_Ft.set_facecolor('#0d0d2b')
    ax_Ft.set_xlabel("Temps simulé (s)", fontsize=8, color='#aaa')
    ax_Ft.set_ylabel("F perçue (Hz)", fontsize=8, color='#aaa')
    ax_Ft.set_title("Fréquence perçue par l'observateur central",
                    fontsize=9, color='#2ecc71', fontweight='bold')
    ax_Ft.tick_params(colors='#aaa', labelsize=7)
    ax_Ft.grid(True, alpha=0.2, color='#333')
    for sp in ax_Ft.spines.values(): sp.set_edgecolor('#333')
    # Ligne de référence F_src
    F_src_ref = sl_f.val if hasattr(sl_f, 'val') else F_SRC_INIT
    ax_Ft.axhline(y=F_src_ref, color='#f1c40f', lw=1, linestyle=':',
                  alpha=0.7, label=f'F source = {F_src_ref:.0f} Hz')
    ax_Ft.legend(fontsize=7, facecolor='#1a1a2e', labelcolor='white',
                 edgecolor='#333', loc='upper right')

    # --- Graphique F perçue vs vitesse ---
    ax_fv.cla()
    ax_fv.set_facecolor('#0d0d2b')
    ax_fv.set_xlabel("Vitesse source (× v_son)", fontsize=8, color='#aaa')
    ax_fv.set_ylabel("F perçue (Hz)", fontsize=8, color='#aaa')
    ax_fv.set_title("F perçue vs vitesse source", fontsize=9, color='white')
    ax_fv.tick_params(colors='#aaa', labelsize=7)
    ax_fv.grid(True, alpha=0.2, color='#333')
    for sp in ax_fv.spines.values(): sp.set_edgecolor('#333')
    v_r = np.linspace(0, 0.95, 200)
    F0  = sl_f.val if hasattr(sl_f, 'val') else F_SRC_INIT
    ax_fv.plot(v_r, F0 * V_SON / (V_SON - v_r*V_SON), color='#e74c3c',
               lw=1.5, label="Approche (avant)")
    ax_fv.plot(v_r, F0 * V_SON / (V_SON + v_r*V_SON), color='#3498db',
               lw=1.5, label="Éloignement (arrière)")
    ax_fv.axvline(x=1.0, color='#f39c12', lw=1, linestyle='--', alpha=0.6)
    ax_fv.text(1.02, F0*0.5, 'Mach 1', color='#f39c12', fontsize=7)
    ax_fv.legend(fontsize=7, facecolor='#1a1a2e', labelcolor='white',
                 edgecolor='#333', loc='upper left')

# ============================================================
# ÉTAT
# ============================================================

etat = {
    'running'    : True,
    'fronts'     : [],
    't'          : 0.0,
    'x_src'      : float(XMIN + 100),
    't_dernier'  : 0.0,
    # Historique pour le graphique F(t) de l'observateur central
    't_hist'     : [],
    'F_centre_hist' : [],
    # État "côté" de la source par rapport à l'observateur central
    'cote'       : 'avant',   # 'avant' ou 'apres'
}

# ============================================================
# CRÉATION DES ÉLÉMENTS GRAPHIQUES
# ============================================================

def creer_elements():
    el = {}

    # --- Source ---
    el['source'], = ax.plot([], [], 'o', color='#f1c40f', ms=13,
                             markeredgecolor='#fff', markeredgewidth=1.5, zorder=10)
    el['sillage'], = ax.plot([], [], '-', color='#f1c40f', lw=1, alpha=0.25, zorder=5)
    el['fleche_v'] = FancyArrowPatch((0, 0), (0, 0), arrowstyle="-|>", color='#f1c40f',
                                     lw=2.0, mutation_scale=14, zorder=8,
                                     shrinkA=0, shrinkB=0)
    ax.add_patch(el['fleche_v'])

    # --- Observateur gauche ---
    el['obs_g'], = ax.plot(*OBS_GAUCHE, 's', color='#3498db', ms=13,
                            markeredgecolor='white', markeredgewidth=1.5, zorder=9)
    ax.text(OBS_GAUCHE[0], OBS_GAUCHE[1]-60, '← Gauche',
            ha='center', color='#3498db', fontsize=8, fontweight='bold')

    # --- Observateur central (vert, mis en avant) ---
    el['obs_c'], = ax.plot(*OBS_CENTRE, 'D', color='#2ecc71', ms=14,
                            markeredgecolor='white', markeredgewidth=2.0, zorder=9)
    ax.text(OBS_CENTRE[0], OBS_CENTRE[1]-65, 'Centre ★',
            ha='center', color='#2ecc71', fontsize=9, fontweight='bold')
    # Ligne verticale de référence (axe de passage)
    ax.axvline(x=OBS_CENTRE[0], color='#2ecc71', lw=0.8, linestyle='--', alpha=0.3)

    # --- Observateur droit ---
    el['obs_d'], = ax.plot(*OBS_DROITE, 's', color='#e74c3c', ms=13,
                            markeredgecolor='white', markeredgewidth=1.5, zorder=9)
    ax.text(OBS_DROITE[0], OBS_DROITE[1]-60, 'Droite →',
            ha='center', color='#e74c3c', fontsize=8, fontweight='bold')

    # --- Fronts d'onde (cercles) ---
    el['cercles'] = []
    for _ in range(150):
        c = Circle((0,0), 0, fill=False, color='#00bfff',
                   linewidth=0.8, alpha=0, zorder=4)
        ax.add_patch(c)
        el['cercles'].append(c)

    # --- Pulsations observateurs ---
    for key, pos, col in [('pulse_g', OBS_GAUCHE, '#3498db'),
                           ('pulse_c', OBS_CENTRE, '#2ecc71'),
                           ('pulse_d', OBS_DROITE, '#e74c3c')]:
        circ = Circle(pos, 0, fill=False, color=col, lw=2.5, alpha=0, zorder=8)
        ax.add_patch(circ)
        el[key]           = circ
        el[key+'_alpha']  = [0.0]
        el[key+'_r']      = [0.0]

    # --- Cône de Mach ---
    el['cone_h'], = ax.plot([], [], color='#f39c12', lw=2, linestyle='--', alpha=0, zorder=6)
    el['cone_b'], = ax.plot([], [], color='#f39c12', lw=2, linestyle='--', alpha=0, zorder=6)
    el['txt_mach'] = ax.text(0, 0, '', color='#f39c12', fontsize=9,
                              fontweight='bold', ha='center', alpha=0)

    # --- Étiquette fréquence au-dessus de chaque observateur (dynamique) ---
    el['lbl_F_g'] = ax.text(OBS_GAUCHE[0], OBS_GAUCHE[1]+70, '',
                             ha='center', color='#3498db', fontsize=8,
                             bbox=dict(boxstyle='round,pad=0.2', facecolor='#0a0a2a',
                                       edgecolor='#3498db', alpha=0.85))
    el['lbl_F_c'] = ax.text(OBS_CENTRE[0], OBS_CENTRE[1]+70, '',
                             ha='center', color='#2ecc71', fontsize=9, fontweight='bold',
                             bbox=dict(boxstyle='round,pad=0.3', facecolor='#0a1a0a',
                                       edgecolor='#2ecc71', alpha=0.9))
    el['lbl_F_d'] = ax.text(OBS_DROITE[0], OBS_DROITE[1]+70, '',
                             ha='center', color='#e74c3c', fontsize=8,
                             bbox=dict(boxstyle='round,pad=0.2', facecolor='#1a0a0a',
                                       edgecolor='#e74c3c', alpha=0.85))

    # --- Panneau info ---
    el['info_src']   = ax_info.text(0.04, 0.93, '', transform=ax_info.transAxes,
                                     fontsize=10, color='#f1c40f', fontweight='bold', va='top')
    el['info_mach']  = ax_info.text(0.04, 0.78, '', transform=ax_info.transAxes,
                                     fontsize=10, color='white', fontweight='bold', va='top')
    el['info_Fd']    = ax_info.text(0.04, 0.63, '', transform=ax_info.transAxes,
                                     fontsize=9, color='#e74c3c', va='top')
    el['info_Fg']    = ax_info.text(0.04, 0.50, '', transform=ax_info.transAxes,
                                     fontsize=9, color='#3498db', va='top')
    el['info_Fc']    = ax_info.text(0.04, 0.35, '', transform=ax_info.transAxes,
                                     fontsize=10, color='#2ecc71', fontweight='bold', va='top')
    el['info_lam']   = ax_info.text(0.04, 0.16, '', transform=ax_info.transAxes,
                                     fontsize=8, color='#aaa', va='top')
    el['info_pos']   = ax_info.text(0.04, 0.04, '', transform=ax_info.transAxes,
                                     fontsize=8, color='#666', va='top')
    ax_info.set_facecolor('#0d0d2b')
    ax_info.set_title("Valeurs en temps réel", fontsize=9, color='#aaa', pad=4)

    # --- Graphique F(t) ---
    # Courbe F perçue par l'observateur central (change au passage)
    el['lg_Ft'],  = ax_Ft.plot([], [], color='#2ecc71', lw=2, label='F centre')
    el['cur_Ft'], = ax_Ft.plot([], [], 'o', color='#2ecc71', ms=6, zorder=5)
    # Ligne verticale = instant du passage
    el['vline_passage'], = ax_Ft.plot([], [], color='white', lw=1.2,
                                       linestyle='--', alpha=0, zorder=4)
    el['txt_passage'] = ax_Ft.text(0, 0, '', color='white', fontsize=7,
                                    ha='left', va='bottom', alpha=0)
    ax_Ft.legend(fontsize=7, facecolor='#1a1a2e', labelcolor='white',
                 edgecolor='#333', loc='upper right')

    # --- Curseurs graphique F vs vitesse ---
    el['cur_fv_avant'],  = ax_fv.plot([], [], 'o', color='#e74c3c', ms=8, zorder=5)
    el['cur_fv_arriere'],= ax_fv.plot([], [], 'o', color='#3498db', ms=8, zorder=5)

    el['sillage_x'] = []
    el['sillage_y'] = []

    # Échelles du graphique F(t) fixées à l'avance (évite de tout redessiner)
    mach, F0 = sl_v.val, sl_f.val
    v = mach * V_SON
    F_ap = F0 * V_SON / (V_SON + v)
    F_av = F0 * V_SON / (V_SON - v) if mach < 1 else F_ap
    ax_Ft.set_ylim(min(F_ap, F0) * 0.88, max(F_av, F0) * 1.12)
    duree = (XMAX - 50 - (XMIN + 100)) / v if v > 0 else 20.0
    ax_Ft.set_xlim(0, duree * 1.05)

    return el


def suivre(el):
    """Indique à l'animateur les éléments qui bougent."""
    mob = [v for k, v in el.items() if not k.endswith(('_alpha', '_r', '_x', '_y'))
           and k != 'cercles']
    return mob + el['cercles']

# ============================================================
# WIDGETS
# ============================================================

ax_sl_v.set_facecolor('#0d0d2b')
ax_sl_f.set_facecolor('#0d0d2b')

sl_v = Slider(ax_sl_v, 'Vitesse (× v_son)', 0.0, 1.5,
              valinit=V_SRC_INIT, valstep=0.05, color='#f39c12')
sl_f = Slider(ax_sl_f, 'Fréquence (Hz)',    100, 1000,
              valinit=F_SRC_INIT, valstep=10,  color='#9b59b6')
for curseur in (sl_v, sl_f):
    curseur.label.set_color('white'); curseur.valtext.set_color('white')
    anim.curseur(curseur)

btn = sans_blit(Button, ax_btn, '▶ Rejouer', color='#1a2a3a', hovercolor='#1a3a5a')
btn.label.set_fontsize(10); btn.label.set_fontweight('bold')
btn.label.set_color('#7fb3d3')

setup_axes()

elems = creer_elements()
anim.ajouter(*suivre(elems))

def maj_titre():
    titre.set_text(
        f"Effet Doppler — Mach = {sl_v.val:.2f}  |  "
        f"F₀ = {sl_f.val:.0f} Hz  |  v_son = {V_SON} m/s"
    )

maj_titre()

def rejouer(event):
    global elems
    etat.update({
        'running': True, 'fronts': [], 't': 0.0,
        'x_src': float(XMIN+100), 't_dernier': 0.0,
        't_hist': [], 'F_centre_hist': [], 'cote': 'avant'
    })
    elems['sillage_x'].clear()
    elems['sillage_y'].clear()
    anciens = suivre(elems)
    setup_axes()
    elems = creer_elements()
    maj_titre()
    anim.remplacer(anciens, suivre(elems))

def on_slider(val):
    maj_titre()
    rejouer(None)

btn.on_clicked(rejouer)
sl_v.on_changed(on_slider)
sl_f.on_changed(on_slider)

# ============================================================
# CALCUL FRÉQUENCE PERÇUE PAR L'OBSERVATEUR CENTRAL
# ============================================================

def freq_centre(F_src, x_src, v_src, obs_x):
    """
    Fréquence perçue par un observateur fixe quand la source
    se déplace horizontalement.
    Avant le passage (x_src < obs_x) : source s'approche → F augmentée
    Après le passage (x_src > obs_x) : source s'éloigne → F diminuée
    """
    if abs(v_src) < 1e-6:
        return F_src, F_src, F_src
    mach = v_src / V_SON
    if mach >= 1.0:
        F_av  = None
        F_ap  = F_src * V_SON / (V_SON + v_src)
    else:
        F_av  = F_src * V_SON / (V_SON - v_src)   # source approche
        F_ap  = F_src * V_SON / (V_SON + v_src)   # source s'éloigne

    if x_src < obs_x:
        F_actuelle = F_av    # source encore à gauche → approche
    else:
        F_actuelle = F_ap    # source passée → éloignement

    return F_actuelle, F_av, F_ap

# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    if not etat['running']:
        return []

    DT_SIM = ACCEL * dt                  # pas de temps simulé de cette image
    mach  = sl_v.val
    F_src = sl_f.val
    v_src = mach * V_SON
    T_emit = max(1.0/F_src, 0.04)

    t     = etat['t']
    x_src = etat['x_src']

    etat['t']     += DT_SIM
    etat['x_src'] += v_src * DT_SIM

    # Remise à zéro quand la source sort du cadre
    if etat['x_src'] > XMAX - 50:
        etat['x_src']        = float(XMIN + 100)
        etat['fronts']       = []
        etat['t_dernier']    = etat['t']
        etat['t_hist']       = []
        etat['F_centre_hist'] = []
        etat['cote']         = 'avant'
        elems['sillage_x'].clear()
        elems['sillage_y'].clear()
        elems['vline_passage'].set_alpha(0)
        elems['txt_passage'].set_alpha(0)
        if mach == 0:
            ax_Ft.set_xlim(0, 20.0)
            anim.tout_redessiner()

    # Émission d'un front
    if t - etat['t_dernier'] >= T_emit:
        etat['fronts'].append({'x_em': x_src, 'y_em': 0.0, 't_em': t})
        etat['t_dernier'] = t

    # Suppression des fronts sortis du cadre
    etat['fronts'] = [f for f in etat['fronts']
                      if (t - f['t_em']) * V_SON < 1600]

    # --- Fronts d'onde ---
    n = len(etat['fronts'])
    for idx, c in enumerate(elems['cercles']):
        if idx < n:
            fr    = etat['fronts'][idx]
            rayon = (t - fr['t_em']) * V_SON
            c.center = (fr['x_em'], fr['y_em'])
            c.radius = rayon
            age_n = idx / max(n-1, 1)
            r_c = int(50  + age_n * 180)
            g_c = int(150 - age_n * 80)
            b_c = int(255 - age_n * 200)
            c.set_edgecolor((r_c/255, g_c/255, b_c/255))
            c.set_alpha(max(0.04, 0.65 - rayon/1300))
            c.set_linewidth(max(0.3, 1.1 - rayon/1100))
        elif c.get_alpha() != 0:         # cercle inutilisé : on ne le touche plus
            c.set_alpha(0); c.radius = 0

    # --- Source et sillage ---
    elems['source'].set_data([x_src], [0])
    elems['sillage_x'].append(x_src); elems['sillage_y'].append(0)
    if len(elems['sillage_x']) > 100:
        elems['sillage_x'].pop(0); elems['sillage_y'].pop(0)
    elems['sillage'].set_data(elems['sillage_x'], elems['sillage_y'])
    lv = 70 + mach * 180
    elems['fleche_v'].set_positions((x_src, 0), (x_src + lv, 0))

    # --- Cône de Mach ---
    if mach >= 1.0:
        mu = np.arcsin(min(1.0, 1.0/mach))
        L  = 1000
        dy = L * np.tan(mu)
        elems['cone_h'].set_data([x_src, x_src-L], [0,  dy]); elems['cone_h'].set_alpha(0.7)
        elems['cone_b'].set_data([x_src, x_src-L], [0, -dy]); elems['cone_b'].set_alpha(0.7)
        elems['txt_mach'].set_position((x_src-L*0.45, dy*0.55))
        elems['txt_mach'].set_text(f'Cône Mach\nμ={np.degrees(mu):.0f}°')
        elems['txt_mach'].set_alpha(0.9)
    else:
        elems['cone_h'].set_alpha(0); elems['cone_b'].set_alpha(0)
        elems['txt_mach'].set_alpha(0)

    # --- Fréquences perçues ---
    # Gauche : source toujours à droite → éloignement sauf au tout début
    # Droite  : source toujours à gauche → approche
    if mach < 1:
        F_droite = F_src * V_SON / (V_SON - v_src)
        F_gauche = F_src * V_SON / (V_SON + v_src)
    else:
        F_droite = None
        F_gauche = F_src * V_SON / (V_SON + v_src)

    # Centre : dépend de quel côté est la source
    F_actuelle, F_av, F_ap = freq_centre(F_src, x_src, v_src, OBS_CENTRE[0])

    # Détection du passage (changement de côté)
    nouveau_cote = 'apres' if x_src >= OBS_CENTRE[0] else 'avant'
    if etat['cote'] == 'avant' and nouveau_cote == 'apres':
        # Vient de passer ! On trace la ligne verticale
        elems['vline_passage'].set_data([t, t], [0, 2000])
        elems['vline_passage'].set_alpha(0.8)
        elems['txt_passage'].set_position((t + 0.05, F_src * 1.1))
        elems['txt_passage'].set_text(f'Passage\nt={t:.1f}s')
        elems['txt_passage'].set_alpha(0.9)
    etat['cote'] = nouveau_cote

    # Historique fréquence centre
    if F_actuelle is not None:
        etat['t_hist'].append(t)
        etat['F_centre_hist'].append(F_actuelle)

    # Mise à jour graphique F(t)
    if len(etat['t_hist']) > 1:
        elems['lg_Ft'].set_data(etat['t_hist'], etat['F_centre_hist'])
        elems['cur_Ft'].set_data([etat['t_hist'][-1]], [etat['F_centre_hist'][-1]])
        if etat['t_hist'][-1] > ax_Ft.get_xlim()[1]:        # (source immobile)
            ax_Ft.set_xlim(0, etat['t_hist'][-1] * 1.5)
            anim.tout_redessiner()

    # --- Pulsations observateurs ---
    tol = V_SON * DT_SIM * 1.8
    for front in etat['fronts']:
        rayon = (t - front['t_em']) * V_SON
        for key, obs in [('pulse_g', OBS_GAUCHE),
                          ('pulse_c', OBS_CENTRE),
                          ('pulse_d', OBS_DROITE)]:
            dist = np.hypot(obs[0]-front['x_em'], obs[1]-front['y_em'])
            if abs(rayon - dist) < tol:
                elems[key+'_alpha'][0] = 1.0
                elems[key+'_r'][0]     = 12

    k = dt / 0.040                        # (réglages prévus pour 40 ms par image)
    for key in ['pulse_g', 'pulse_c', 'pulse_d']:
        if elems[key+'_alpha'][0] > 0:
            elems[key+'_alpha'][0] = max(0, elems[key+'_alpha'][0] - 0.06 * k)
            elems[key+'_r'][0]     = min(55, elems[key+'_r'][0] + 4 * k)
            elems[key].set_radius(elems[key+'_r'][0])
            elems[key].set_alpha(elems[key+'_alpha'][0])

    # --- Étiquettes fréquence sur le canvas ---
    if F_droite is not None:
        elems['lbl_F_d'].set_text(f"{F_droite:.0f} Hz")
    else:
        elems['lbl_F_d'].set_text("—")
    elems['lbl_F_g'].set_text(f"{F_gauche:.0f} Hz")
    if F_actuelle is not None:
        elems['lbl_F_c'].set_text(
            f"{'↑' if nouveau_cote=='avant' else '↓'} {F_actuelle:.0f} Hz"
        )

    # --- Panneau info ---
    elems['info_src'].set_text(f"F source = {F_src:.0f} Hz")
    elems['info_mach'].set_text(
        f"Mach = {mach:.2f}"
        + ("  ● SUPERSONIQUE" if mach >= 1 else
           ("  ⚠ Proche Mach 1" if mach > 0.8 else ""))
    )
    if F_droite is not None:
        elems['info_Fd'].set_text(f"F droite (approche) = {F_droite:.1f} Hz")
    else:
        elems['info_Fd'].set_text("F droite = — (cône de choc)")
    elems['info_Fg'].set_text(f"F gauche (éloignement) = {F_gauche:.1f} Hz")

    if F_actuelle is not None and F_av is not None and F_ap is not None:
        elems['info_Fc'].set_text(
            f"F centre = {F_actuelle:.1f} Hz\n"
            f"  avant passage : {F_av:.1f} Hz\n"
            f"  après passage : {F_ap:.1f} Hz\n"
            f"  écart : Δ = {F_av - F_ap:.1f} Hz"
        )
    elif F_actuelle is not None:
        elems['info_Fc'].set_text(f"F centre = {F_actuelle:.1f} Hz")

    lam_av = (V_SON - v_src) / F_src if mach < 1 else 0
    lam_ap = (V_SON + v_src) / F_src
    if mach < 1:
        elems['info_lam'].set_text(
            f"λ avant = {lam_av:.2f} m  |  λ arrière = {lam_ap:.2f} m"
        )
    else:
        elems['info_lam'].set_text(f"λ arrière = {lam_ap:.2f} m  |  choc à l'avant")

    elems['info_pos'].set_text(
        f"x source = {x_src:.0f} m  |  t = {t:.2f} s\n"
        f"Source {'avant' if x_src < OBS_CENTRE[0] else 'après'} l'obs. central"
    )

    # Curseurs graphique F vs vitesse
    if mach < 1:
        F_a = F_src * V_SON / (V_SON - mach*V_SON)
        F_e = F_src * V_SON / (V_SON + mach*V_SON)
        elems['cur_fv_avant'].set_data([mach], [F_a])
        elems['cur_fv_arriere'].set_data([mach], [F_e])
    else:
        elems['cur_fv_avant'].set_data([], [])
        elems['cur_fv_arriere'].set_data([], [])

    return []

# ============================================================
# LANCEMENT
# ============================================================

# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(mach=0.5, f=440):
    sl_f.set_val(f)
    if sl_v.val != mach:
        sl_v.set_val(mach)                 # (relance la source)
    else:
        rejouer(None)

sur_source = lambda: (ax, etat['x_src'], 0.0)

ETAPES = [
    dict(titre="1. Une source immobile",
         texte="La source émet une onde sonore périodique de fréquence f_émetteur. Immobile, elle émet des "
               "fronts d'onde concentriques, régulièrement espacés d'une longueur d'onde : tous les "
               "observateurs reçoivent la même fréquence.",
         eq=r"$f_{\mathrm{réception}} = f_{\mathrm{émetteur}}$",
         action=lambda: regler(mach=0.0), cible=sur_source, duree=12),
    dict(titre="2. La source se déplace",
         texte="La source avance à la vitesse v (ici la moitié de la célérité c du son). Elle « rattrape » "
               "les fronts qu'elle a émis vers l'avant : devant elle ils sont resserrés, derrière elle "
               "ils sont espacés.",
         eq=r"$\lambda_{\mathrm{avant}} = (c - v)\,T_{\mathrm{émetteur}}$",
         action=lambda: regler(), cible=lambda: (ax, etat['x_src'] + 120, 0.0), duree=13),
    dict(titre="3. La source s'approche : le son est plus aigu",
         texte="L'observateur de droite voit la source s'approcher : il reçoit les fronts plus souvent, "
               "la fréquence reçue est plus grande que la fréquence émise.",
         eq=r"$f_{\mathrm{réception}} = f_{\mathrm{émetteur}} \times \dfrac{c}{c - v}$",
         cible=lambda: (ax, OBS_DROITE[0], OBS_DROITE[1]), duree=13),
    dict(titre="4. La source s'éloigne : le son est plus grave",
         texte="L'observateur de gauche voit la source s'éloigner : les fronts lui arrivent moins souvent, "
               "la fréquence reçue est plus petite.",
         eq=r"$f_{\mathrm{réception}} = f_{\mathrm{émetteur}} \times \dfrac{c}{c + v}$",
         cible=lambda: (ax, OBS_GAUCHE[0], OBS_GAUCHE[1]), duree=13),
    dict(titre="5. Le passage devant l'observateur",
         texte="L'observateur du centre entend d'abord un son plus aigu (approche) puis, au moment du "
               "passage, un son plus grave (éloignement) : c'est la sirène d'une ambulance qui passe.",
         eq=r"$\dfrac{\Delta f}{f_{\mathrm{émetteur}}} = \dfrac{v}{c - v}$",
         action=lambda: regler(), cible=lambda: (ax_Ft, etat['t'], etat['F_centre_hist'][-1]
                                                   if etat['F_centre_hist'] else sl_f.val), duree=15),
    dict(titre="6. À faible vitesse",
         texte="Si la vitesse de la source est petite devant c, le décalage Doppler relatif est simplement "
               "proportionnel à la vitesse (graphique en bas à gauche : les courbes partent en ligne "
               "droite).",
         eq=r"$\dfrac{\Delta f}{f_{\mathrm{émetteur}}} \approx \pm\dfrac{v}{c}$",
         action=lambda: regler(mach=0.1), cible=lambda: (ax_fv, 0.1, sl_f.val * 1.1), duree=13),
    dict(titre="7. Plus vite que le son",
         texte="Quand v dépasse c, la source dépasse ses propres fronts d'onde : ils s'accumulent sur un "
               "cône (cône de Mach), à l'origine du « bang » supersonique. La formule de Doppler n'est "
               "plus valable devant la source.",
         eq=r"$v > c \;\Rightarrow\;$ cône de Mach",
         action=lambda: regler(mach=1.3), cible=sur_source, duree=13),
    dict(titre="8. Mesurer une vitesse grâce à l'effet Doppler",
         texte="En mesurant Δf, on calcule la vitesse de la source : radars routiers, échographie Doppler "
               "(vitesse du sang), astronomie (vitesse des étoiles). Exemple du cours : f = 500 Hz et "
               "Δf = 100 Hz donnent v = 57 m/s.",
         eq=r"$v = \dfrac{c}{1 + \dfrac{f_{\mathrm{émetteur}}}{\Delta f}}$",
         action=lambda: regler(mach=0.15, f=500), cible=lambda: (ax_info, 0.3, 0.6), duree=15),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Vitesse à 0 : la courbe F(t) est-elle constante ?
# 2. Augmentez la vitesse : l'écart Δ = F_avant - F_après grandit-il ?
#    Calculez : Δ = F₀ × 2v_src × v_son / (v_son² - v_src²)
# 3. Observez le "saut" sur le graphique F(t) au moment du passage.
#    Plus la vitesse est grande, plus le saut est important.
# 4. Comparez F_gauche et F_droite : sont-elles symétriques par rapport à F₀ ?
#    (Non ! F₀ est leur moyenne HARMONIQUE : 2/F₀ = 1/F_avant + 1/F_après.)
#    Vérifiez avec Mach = 0,5 : 1/880 + 1/293 ≈ 2/440.
# 5. À Mach = 0.5 et F₀ = 440 Hz : calculez F_avant et F_après à la main.
#    F_avant = 440 × 340/(340-170) ≈ 880 Hz
#    F_après = 440 × 340/(340+170) ≈ 293 Hz
