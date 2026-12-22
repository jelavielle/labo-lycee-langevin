# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Chocs efficaces — interprétation microscopique
#             des facteurs cinétiques
# Niveau : Terminale spécialité (chapitre 12)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# CE QUE MONTRE L'ANIMATION :
#   Des entités A (rouges) et B (bleues) s'agitent et se heurtent.
#   La réaction A + B → C + D n'a lieu que si le choc est EFFICACE :
#   l'énergie du choc doit dépasser l'énergie d'activation Ea.
#
#   - Concentration ↑ : plus d'entités dans le même volume
#                       → plus de chocs par seconde → réaction plus rapide
#   - Température ↑   : entités plus rapides → plus de chocs ET des chocs
#                       plus énergétiques → beaucoup plus de chocs efficaces
#   - Catalyseur      : autre chemin réactionnel, Ea plus faible
#                       → une plus grande part des chocs est efficace
#
# MODÈLE (pour le professeur) :
#   Gaz à deux dimensions, chocs élastiques entre disques identiques ;
#   le solvant (non dessiné) redonne régulièrement à chaque entité une
#   vitesse tirée à la température T (thermostat).
#   Énergie d'un choc = énergie cinétique relative le long de la ligne
#   des centres. Sa distribution est exponentielle :
#     p(E) = e^(−E/kT) / kT  →  proportion de chocs efficaces = e^(−Ea/kT)
#   (énergies en unités arbitraires : kT = 1 à 300 K)
#   La part mesurée est souvent un peu plus faible (10 à 15 %) : les A et
#   B les plus rapides réagissent en premier, les restants sont un peu
#   moins agités ; et le nombre de chocs observés est petit.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

# ============================================================
# PARAMÈTRES
# ============================================================

T_INIT   = 300       # température (K)
N_INIT   = 30        # nombre d'entités A (et autant de B)
EA_INIT  = 2.5       # énergie d'activation (unités arbitraires, kT = 1 à 300 K)
CATA     = 0.5       # le catalyseur divise Ea par 2
RAYON    = 0.015     # rayon des entités (la boîte fait 1 × 1)
SIGMA0   = 0.5       # agitation (boîte/s) quand kT = 1
DUREE    = 40.0      # durée affichée sur le graphique (s)
BAIN     = 3.0       # agitation thermique apportée par le solvant (fois par seconde)
A_, B_, C_, D_ = 0, 1, 2, 3
COUL = {A_: '#e74c3c', B_: '#3498db', C_: '#2ecc71', D_: '#f1c40f'}

rng = np.random.default_rng()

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
titre = fig.suptitle("Chocs efficaces : pourquoi la température et la concentration "
                     "accélèrent une réaction", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_boite = fig.add_axes([0.02, 0.27, 0.35, 0.65])
ax_n     = fig.add_axes([0.43, 0.62, 0.32, 0.30])
ax_E     = fig.add_axes([0.43, 0.27, 0.32, 0.26])
ax_info  = fig.add_axes([0.78, 0.27, 0.21, 0.65])

# ============================================================
# DÉCOR FIXE
# ============================================================

# --- Boîte (même échelle en x et en y)
ax_boite.set_facecolor('#05050f')
ax_boite.set_xlim(0, 1); ax_boite.set_ylim(0, 1)
ax_boite.set_aspect('equal')
ax_boite.set_xticks([]); ax_boite.set_yticks([])
for sp in ax_boite.spines.values(): sp.set_edgecolor('#666'); sp.set_linewidth(2)
ax_boite.set_title("Le milieu réactionnel vu à l'échelle microscopique", fontsize=10,
                   color='white', pad=6)
legende_boite = [('A', COUL[A_]), ('B', COUL[B_]), ('C', COUL[C_]), ('D', COUL[D_])]
for k, (nom, c) in enumerate(legende_boite):
    fig.text(0.04 + 0.075 * k, 0.235, '●', color=c, fontsize=13, va='center')
    fig.text(0.055 + 0.075 * k, 0.235, nom + (' (réactif)' if k < 2 else ' (produit)'),
             color='#ccc', fontsize=8.5, va='center')
fig.text(0.04, 0.205, "★ choc efficace : A + B → C + D", color='#f1c40f', fontsize=9,
         va='center')

# Taille des disques à l'écran : diamètre 2·RAYON en unités de la boîte
cote_pt = 0.65 * 9 * 72                       # côté de la boîte en points
TAILLE = 2 * RAYON * cote_pt
points = {t: ax_boite.plot([], [], 'o', color=COUL[t], ms=TAILLE, mec='none',
                           ls='none', zorder=3)[0] for t in (A_, B_, C_, D_)}
eclairs, = ax_boite.plot([], [], '*', color='#fff3a0', ms=22, mec='#f39c12', mew=1.2,
                         ls='none', zorder=4)
anim.ajouter(*points.values(), eclairs)

# --- Quantité de A au cours du temps
ax_n.set_facecolor('#080818')
ax_n.set_title("Nombre d'entités A restantes au cours du temps", fontsize=10, color='white',
               pad=4)
ax_n.set_xlabel("t (s)", fontsize=9, color='#aaa')
ax_n.set_ylabel("N(A)", fontsize=9, color='#aaa')
ax_n.tick_params(colors='#aaa', labelsize=8)
ax_n.grid(True, alpha=0.15, color='#444')
for sp in ax_n.spines.values(): sp.set_edgecolor('#333')
ax_n.set_xlim(0, DUREE); ax_n.set_ylim(0, 62)
courbe_prec, = ax_n.plot([], [], color='#777', lw=1.5, ls='--', label='essai précédent')
courbe, = ax_n.plot([], [], color=COUL[A_], lw=2.2, label='essai en cours')
ax_n.legend(fontsize=8, facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
            loc='upper right')
txt_prec = ax_n.text(0.99, 0.70, '', transform=ax_n.transAxes, ha='right', va='top',
                     color='#999', fontsize=8)
anim.ajouter(courbe_prec, courbe, txt_prec)

# --- Distribution de l'énergie des chocs
E_MAX = 8.0
ax_E.set_facecolor('#080818')
ax_E.set_title("Énergie des chocs : seuls ceux au-delà de Ea sont efficaces", fontsize=10,
               color='white', pad=4)
ax_E.set_xlabel("Énergie du choc (unité arbitraire)", fontsize=9, color='#aaa')
ax_E.set_ylabel("proportion", fontsize=9, color='#aaa')
ax_E.set_yticks([])
ax_E.tick_params(colors='#aaa', labelsize=8)
for sp in ax_E.spines.values(): sp.set_edgecolor('#333')
ax_E.set_xlim(0, E_MAX); ax_E.set_ylim(0, 1.75)
c_E = Calque(anim, ax_E)

# --- Panneau d'informations
ax_info.set_facecolor('#0d0d20')
ax_info.set_xticks([]); ax_info.set_yticks([])
for sp in ax_info.spines.values(): sp.set_edgecolor('#333')
c_info = Calque(anim, ax_info)

# ============================================================
# WIDGETS
# ============================================================

ax_sT  = fig.add_axes([0.47, 0.17, 0.28, 0.025])
ax_sN  = fig.add_axes([0.47, 0.12, 0.28, 0.025])
ax_sEa = fig.add_axes([0.47, 0.07, 0.28, 0.025])
for a in (ax_sT, ax_sN, ax_sEa):
    a.set_facecolor('#0d0d20')
sl_T = Slider(ax_sT, 'Température T (K)', 200, 600, valinit=T_INIT, valstep=10, color='#e67e22')
sl_N = Slider(ax_sN, 'Concentration (nombre de A)', 5, 60, valinit=N_INIT, valstep=1,
              valfmt='%d', color='#9b59b6')
sl_Ea = Slider(ax_sEa, "Énergie d'activation Ea", 0.5, 5.0, valinit=EA_INIT, valstep=0.1,
               color='#e74c3c')
for sl in (sl_T, sl_N, sl_Ea):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

ax_cata = fig.add_axes([0.79, 0.09, 0.20, 0.10])
ax_cata.set_facecolor('#0d0d20')
for sp in ax_cata.spines.values(): sp.set_edgecolor('#333')
radio_cata = sans_blit(RadioButtons, ax_cata, ['Sans catalyseur', 'Avec catalyseur'], active=0,
                       activecolor='#f1c40f')
for lbl in radio_cata.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio_cata.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

ax_relancer = fig.add_axes([0.04, 0.07, 0.14, 0.06])
ax_pause    = fig.add_axes([0.20, 0.07, 0.14, 0.06])
btn_relancer = sans_blit(Button, ax_relancer, 'Relancer', color='#1f4e79', hovercolor='#2e6da4')
btn_pause    = sans_blit(Button, ax_pause, 'Pause', color='#333344', hovercolor='#444466')
for b in (btn_relancer, btn_pause):
    b.label.set_color('white'); b.label.set_fontsize(10)
anim.ajouter(btn_pause.label, lent=True)      # son texte change (Pause / Reprendre)
fig.text(0.04, 0.035, "« Relancer » garde l'essai précédent en pointillés pour comparer.",
         color='#888', fontsize=8.5)

# ============================================================
# SIMULATION
# ============================================================

etat = {'pause': False, 'cata': False, 'precedent': None, 'reglages_prec': ''}

def kT():
    return sl_T.val / 300.0

def Ea():
    return sl_Ea.val * (CATA if etat['cata'] else 1.0)

def relancer(event=None):
    """Nouvel essai avec les réglages actuels (l'essai en cours devient « précédent »)."""
    if 'temps' in etat and len(etat['temps']) > 5:
        etat['precedent'] = (list(etat['temps']), list(etat['nA']))
        etat['reglages_prec'] = etat['reglages']
    N = int(sl_N.val)
    types = np.array([A_] * N + [B_] * N)
    # positions sans chevauchement (tirages successifs)
    pos = []
    while len(pos) < 2 * N:
        p = rng.uniform(RAYON, 1 - RAYON, 2)
        if all((p[0] - q[0])**2 + (p[1] - q[1])**2 > (2.2 * RAYON)**2 for q in pos):
            pos.append(p)
    etat.update(pos=np.array(pos), types=types, t=0.0, temps=[0.0], nA=[N],
                vit=rng.normal(0, SIGMA0 * np.sqrt(kT()), (2 * N, 2)), T_vit=sl_T.val,
                eclairs=[], energies=[], n_AB=0, n_eff=0, n_tous=0, chocs_recents=[],
                reglages=f"T = {sl_T.val:.0f} K, N = {N}, Ea = {Ea():.1f}")
    remettre_compteurs()

def remettre_compteurs():
    etat.update(n_AB=0, n_eff=0, energies=[])

def chocs():
    """Détecte les chocs, les rend élastiques, et fait réagir les chocs A–B efficaces."""
    pos, vit, types = etat['pos'], etat['vit'], etat['types']
    dx = pos[:, None, :] - pos[None, :, :]
    d2 = (dx**2).sum(axis=2)
    i_s, j_s = np.nonzero(np.triu(d2 < (2 * RAYON)**2, k=1))
    for i, j in zip(i_s, j_s):
        n = dx[i, j] / np.sqrt(d2[i, j])
        u = np.dot(vit[i] - vit[j], n)           # vitesse relative le long des centres
        if u >= 0:                                # déjà en train de s'éloigner
            continue
        vit[i] -= u * n                           # choc élastique (masses égales)
        vit[j] += u * n
        recouvrement = 2 * RAYON - np.sqrt(d2[i, j])
        pos[i] += 0.5 * recouvrement * n          # on les remet juste au contact
        pos[j] -= 0.5 * recouvrement * n          # (sinon ils se « recognent » sans fin)
        etat['n_tous'] += 1
        etat['chocs_recents'].append(etat['t'])
        if {types[i], types[j]} == {A_, B_}:      # choc entre un A et un B
            E = 0.25 * u**2 / SIGMA0**2           # énergie du choc (kT = 1 à 300 K)
            etat['n_AB'] += 1
            efficace = E >= Ea()
            etat['energies'] = (etat['energies'] + [(E, efficace)])[-40:]
            if efficace:                          # la réaction a lieu
                etat['n_eff'] += 1
                a, b = (i, j) if types[i] == A_ else (j, i)
                types[a], types[b] = C_, D_
                etat['eclairs'].append(((pos[i] + pos[j]) / 2, etat['t']))

def avancer(dt):
    pos, vit = etat['pos'], etat['vit']
    vmax = np.abs(vit).max() + 1e-9
    n_pas = int(np.ceil(vmax * dt / (0.5 * RAYON)))
    h = dt / n_pas
    sigma = SIGMA0 * np.sqrt(kT())
    for _ in range(n_pas):
        # Le solvant (non dessiné) maintient l'agitation thermique : de temps en
        # temps, une entité reçoit une nouvelle vitesse tirée à la température T
        tire = rng.random(len(vit)) < BAIN * h
        vit[tire] = rng.normal(0, sigma, (tire.sum(), 2))
        pos += vit * h
        for k in range(2):                        # rebond sur les parois
            bas, haut = pos[:, k] < RAYON, pos[:, k] > 1 - RAYON
            vit[bas, k] = np.abs(vit[bas, k]); vit[haut, k] = -np.abs(vit[haut, k])
            pos[:, k] = np.clip(pos[:, k], RAYON, 1 - RAYON)
        chocs()
        etat['t'] += h

def update(dt):
    if etat['pause']:
        return
    if sl_T.val != etat['T_vit']:                 # thermostat : nouvelle température
        etat['vit'] *= np.sqrt(sl_T.val / etat['T_vit'])
        etat['T_vit'] = sl_T.val
        remettre_compteurs()
    avancer(dt)
    etat['reglages'] = (f"T = {sl_T.val:.0f} K, N = {int(sl_N.val)}, Ea = {Ea():.1f}"
                        + (" (cata.)" if etat['cata'] else ""))
    t = etat['t']
    nA = int((etat['types'] == A_).sum())
    if t <= DUREE:
        etat['temps'].append(t); etat['nA'].append(nA)
    # Dessins
    for typ, ligne in points.items():
        m = etat['types'] == typ
        ligne.set_data(etat['pos'][m, 0], etat['pos'][m, 1])
    etat['eclairs'] = [(p, t0) for p, t0 in etat['eclairs'] if t - t0 < 0.5]
    eclairs.set_data([p[0] for p, _ in etat['eclairs']], [p[1] for p, _ in etat['eclairs']])
    courbe.set_data(etat['temps'], etat['nA'])
    dessiner_energie()
    dessiner_info(nA)

def dessiner_energie():
    c = c_E
    c.debut()
    kt, ea = kT(), Ea()
    E = np.linspace(0, E_MAX, 200)
    p = np.exp(-E / kt) / kt
    c.ligne(E, p, color='#ddd', lw=2)
    m = E >= ea
    if m.any():
        c.polygone(np.column_stack([np.r_[ea, E[m], E_MAX], np.r_[0, p[m], 0]]),
                   facecolor='#2ecc71', alpha=0.45)
    c.polygone(np.column_stack([np.r_[0, E[~m], ea], np.r_[0, p[~m], 0]]),
               facecolor='#555', alpha=0.35)
    c.vligne(ea, color='#e74c3c', lw=2)
    c.texte(ea + 0.08, 1.58, f'Ea = {ea:.1f}', color='#e74c3c', fontsize=9, fontweight='bold')
    if etat['cata']:
        c.vligne(sl_Ea.val, color='#e74c3c', lw=1.2, ls='--', alpha=0.6)
        c.texte(sl_Ea.val + 0.08, 1.35, 'Ea sans\ncatalyseur', color='#e74c3c', fontsize=7.5,
                alpha=0.8)
    frac = np.exp(-ea / kt)
    c.texte(E_MAX * 0.97, 1.0, f'aire verte = part des chocs\nassez énergétiques\n'
            f'e^(−Ea/kT) = {100 * frac:.1f} %', color='#2ecc71', fontsize=8.5, ha='right')
    # Énergies des derniers chocs A–B (traits verts : efficaces)
    en = etat['energies']
    c.ligne([e for e, ok in en if ok], [0.1] * sum(ok for _, ok in en), '|', color='#2ecc71',
            ms=14, mew=2)
    c.ligne([min(e, E_MAX - 0.05) for e, ok in en if not ok],
            [0.1] * sum(not ok for _, ok in en), '|', color='#aaa', ms=10, mew=1.2)
    c.fin()

def dessiner_info(nA):
    c = c_info
    c.debut()
    T = ax_info.transAxes
    t = etat['t']
    recents = [x for x in etat['chocs_recents'] if t - x < 2.0]
    etat['chocs_recents'] = recents
    N = int(sl_N.val)
    tps, nAs = etat['temps'], etat['nA']
    k0 = next((k for k in range(len(tps)) if tps[k] >= tps[-1] - 2.0), 0)
    vitesse = (nAs[k0] - nAs[-1]) / max(tps[-1] - tps[k0], 1e-9) if len(tps) > 1 else 0.0
    frac_mesuree = etat['n_eff'] / etat['n_AB'] if etat['n_AB'] else 0.0
    lignes = [
        ("Essai en cours", '#f1c40f', 10.5, 'bold'),
        (f"T = {sl_T.val:.0f} K     Ea = {Ea():.1f}" + ("  (catalyseur)" if etat['cata'] else ""),
         'white', 9.5, 'normal'),
        (f"t = {t:5.1f} s", 'white', 9.5, 'normal'),
        ("", None, 0, ''),
        ("Entités", '#f1c40f', 10.5, 'bold'),
        (f"A restants : {nA} / {N}", COUL[A_], 9.5, 'normal'),
        (f"C formés : {N - nA}", COUL[C_], 9.5, 'normal'),
        ("", None, 0, ''),
        ("Chocs", '#f1c40f', 10.5, 'bold'),
        (f"chocs par seconde : {len(recents) / 2.0:5.1f}", 'white', 9.5, 'normal'),
        (f"chocs A–B observés : {etat['n_AB']}", 'white', 9.5, 'normal'),
        (f"dont efficaces : {etat['n_eff']}", '#2ecc71', 9.5, 'normal'),
        (f"part efficace mesurée : {100 * frac_mesuree:4.1f} %", '#2ecc71', 9.5, 'normal'),
        (f"part prévue ≈ e^(−Ea/kT) : {100 * np.exp(-Ea() / kT()):4.1f} %", '#2ecc71', 9.5,
         'normal'),
        ("", None, 0, ''),
        ("Vitesse de disparition de A", '#f1c40f', 10.5, 'bold'),
        (f"≈ {vitesse:4.2f} entité(s) par seconde", 'white', 9.5, 'normal'),
        ("(mesurée sur les 2 dernières secondes)", '#888', 8, 'normal'),
    ]
    y = 0.97
    for txt, coul, taille, poids in lignes:
        if txt:
            c.texte(0.05, y, txt, transform=T, color=coul, fontsize=taille, fontweight=poids,
                    va='top')
            y -= 0.052
        else:
            y -= 0.025
    c.fin()
    if etat['precedent'] is not None:
        tp, na = etat['precedent']
        courbe_prec.set_data(tp, na)
        txt_prec.set_text('essai précédent :\n' + etat['reglages_prec'])

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_N(val):
    relancer()

def on_reglage(val):
    remettre_compteurs()          # la part efficace mesurée repart de zéro

def on_cata(label):
    etat['cata'] = (label == 'Avec catalyseur')
    remettre_compteurs()

def on_pause(event):
    etat['pause'] = not etat['pause']
    btn_pause.label.set_text('Reprendre' if etat['pause'] else 'Pause')

sl_N.on_changed(on_N)
sl_Ea.on_changed(on_reglage)
radio_cata.on_clicked(on_cata)
btn_relancer.on_clicked(relancer)
btn_pause.on_clicked(on_pause)

# ============================================================
# LANCEMENT
# ============================================================

relancer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(T=300, N=30, Ea=2.5, cata=0, nouveau=True):
    sl_T.set_val(T); sl_Ea.set_val(Ea)
    radio_cata.set_active(cata)
    if int(sl_N.val) != N:
        sl_N.set_val(N)                 # (relance automatiquement)
    elif nouveau:
        relancer()

ETAPES = [
    dict(titre="1. Pour réagir, les entités doivent se rencontrer",
         texte="Les entités A (rouges) et B (bleues) sont en mouvement permanent (agitation thermique) et "
               "se heurtent sans cesse. Une réaction chimique ne peut se produire qu'au cours d'un choc "
               "entre un A et un B.",
         eq=r"$A + B \rightarrow C + D$",
         action=lambda: regler(), cible=lambda: (ax_boite, 0.5, 0.5), duree=12),
    dict(titre="2. Tous les chocs ne sont pas efficaces",
         texte="Un choc n'est efficace (étoile) que s'il est assez énergétique pour rompre des liaisons : "
               "son énergie doit dépasser l'énergie d'activation Ea. Les traits en bas du graphique "
               "montrent l'énergie des derniers chocs : verts s'ils sont efficaces.",
         eq=r"$E_{\mathrm{choc}} \geq E_a$",
         cible=lambda: (ax_E, sl_Ea.val, 0.3), duree=14),
    dict(titre="3. La part des chocs efficaces",
         texte="L'aire verte sous la courbe représente la part des chocs assez énergétiques. Elle est "
               "donnée approximativement par la loi d'Arrhenius (comparez à la part mesurée, à droite).",
         eq=r"$\dfrac{N_{\mathrm{efficaces}}}{N_{\mathrm{chocs}}} \approx e^{-E_a/kT}$",
         cible=lambda: (ax_E, sl_Ea.val + 1.0, 0.15), duree=14),
    dict(titre="4. Influence de la température",
         texte="On relance à 400 K (l'essai à 300 K reste en pointillés). Les entités sont plus rapides : "
               "les chocs sont plus fréquents ET plus énergétiques. La réaction est beaucoup plus rapide.",
         eq=r"$T \nearrow \;\Rightarrow\; e^{-E_a/kT} \nearrow$",
         action=lambda: regler(T=400), cible=lambda: (ax_n, 6.0, 15.0), duree=16),
    dict(titre="5. Influence de la concentration",
         texte="À 300 K avec presque deux fois plus d'entités dans le même volume : les chocs sont plus "
               "fréquents, la vitesse de disparition de A augmente, mais la PART des chocs efficaces ne "
               "change pas.",
         eq=r"$[A] \nearrow \;\Rightarrow\;$ chocs plus fréquents",
         action=lambda: regler(N=55), cible=lambda: (ax_n, 6.0, 40.0), duree=16),
    dict(titre="6. Le rôle d'un catalyseur",
         texte="Un catalyseur offre un autre chemin réactionnel, d'énergie d'activation plus faible : une "
               "plus grande part des chocs devient efficace. Il est régénéré en fin de réaction.",
         eq=r"$E_a' < E_a$",
         action=lambda: regler(cata=1), cible=lambda: (ax_E, sl_Ea.val * CATA, 0.6), duree=15),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Laissez la réaction se faire à 300 K, puis « Relancer » à 400 K.
#    Comparez les deux courbes : la réaction est beaucoup plus rapide.
#    Regardez la part des chocs efficaces (aire verte) : elle augmente
#    fortement avec T.
# 2. Concentration : passez de 15 à 50 entités A (et B).
#    Les chocs sont plus fréquents : la vitesse de disparition de A augmente,
#    alors que la PART des chocs efficaces ne change pas.
# 3. Ea grand (4 ou 5) : presque aucun choc n'est efficace.
#    Avec le catalyseur, Ea est divisée par 2 : la réaction redevient rapide.
# 4. Pourquoi la réaction ralentit-elle au cours du temps ?
#    (il reste de moins en moins de A et de B : les chocs A–B se raréfient)
