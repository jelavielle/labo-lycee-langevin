# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Solution tampon — le pH qui résiste
# Niveau : Terminale spécialité (chapitre 10 : force des acides et des bases)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# Une SOLUTION TAMPON est un mélange d'un acide faible AH et de sa base
# conjuguée A⁻, de concentrations voisines : son pH varie peu quand on
# ajoute modérément un acide ou une base.
#   ajout d'acide : A⁻ + H₃O⁺ → AH + H₂O   (les H₃O⁺ ajoutés sont consommés)
#   ajout de base : AH + HO⁻ → A⁻ + H₂O    (les HO⁻ ajoutés sont consommés)
#   pH = pKa + log( [A⁻] / [AH] )
#
# On compare 100 mL d'eau et 100 mL de solution tampon, en ajoutant la même
# quantité d'acide fort ou de base forte aux deux béchers.
#
# MODÈLE (pour le professeur) : pH calculé exactement (électroneutralité,
#   dichotomie), en tenant compte de la dilution.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

# ============================================================
# DONNÉES
# ============================================================

KE = 1e-14
V0 = 100.0                       # volume initial de chaque bécher (mL)
GOUTTE = 1.0                     # volume d'un ajout (mL)
C_AJOUT = 0.10                   # concentration de l'acide / de la base ajoutés (mol/L)
COUPLES = {   # nom : (pKa, rapport [A⁻]/[AH] initial, acide, base)
    'Acide éthanoïque / éthanoate (pH 4,8)': (4.76, 1.0, 'CH₃COOH', 'CH₃COO⁻'),
    'Phosphates H₂PO₄⁻ / HPO₄²⁻ (pH 7,2)': (7.20, 1.0, 'H₂PO₄⁻', 'HPO₄²⁻'),
    'Sang : H₂CO₃ / HCO₃⁻ (pH 7,4)': (6.35, 11.2, 'H₂CO₃', 'HCO₃⁻'),
}

def couleur_pH(pH):
    """Couleur de l'indicateur universel."""
    pts = [(0, (0.85, 0.1, 0.1)), (3, (0.95, 0.3, 0.1)), (4.5, (1.0, 0.6, 0.1)),
           (6, (0.95, 0.9, 0.15)), (7, (0.3, 0.8, 0.25)), (8.5, (0.1, 0.6, 0.6)),
           (10, (0.15, 0.3, 0.85)), (12, (0.4, 0.15, 0.7)), (14, (0.35, 0.05, 0.45))]
    xs = [p for p, _ in pts]
    return tuple(np.interp(pH, xs, [c[k] for _, c in pts]) for k in range(3))

def pH_solution(Ct, Na, Cl, pKa):
    """pH par électroneutralité : [H₃O⁺] + [Na⁺] = [HO⁻] + [Cl⁻] + [A⁻] (dichotomie)."""
    Ka = 10**(-pKa)
    bas, haut = 0.0, 14.0
    for _ in range(60):
        pH = (bas + haut) / 2
        h = 10**(-pH)
        charges = h + Na - KE / h - Cl - Ct * Ka / (Ka + h)
        if charges > 0:
            bas = pH
        else:
            haut = pH
    return (bas + haut) / 2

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
titre = fig.suptitle("Solution tampon : un pH qui résiste aux ajouts d'acide et de base",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.02, 0.27, 0.48, 0.65])
ax_g = fig.add_axes([0.56, 0.56, 0.42, 0.35])
ax_i = fig.add_axes([0.56, 0.20, 0.42, 0.28])

ax_s.set_xlim(0, 10); ax_s.set_ylim(0, 8); ax_s.axis('off')
for x0, nom in ((0.6, 'Eau pure'), (5.6, 'Solution tampon')):
    ax_s.plot([x0, x0, x0 + 3.6, x0 + 3.6], [4.6, 0.5, 0.5, 4.6], color='#ddd', lw=2.5,
              zorder=4)
    ax_s.text(x0 + 1.8, 0.1, f'{nom} ({V0:.0f} mL)', color='white', fontsize=10, ha='center',
              va='top', fontweight='bold')
c_s = Calque(anim, ax_s)
gouttes, = ax_s.plot([], [], 'o', color='white', ms=8, zorder=6)
anim.ajouter(gouttes)

ax_g.set_facecolor('#080818')
ax_g.set_title("pH en fonction de la quantité ajoutée", fontsize=10, color='white', pad=4)
ax_g.set_xlim(-12, 12); ax_g.set_ylim(0, 14)
ax_g.set_xlabel("← acide ajouté (mmol)        base ajoutée (mmol) →", fontsize=9,
                color='#aaa')
ax_g.set_ylabel("pH", fontsize=9, color='#aaa')
ax_g.tick_params(colors='#aaa', labelsize=8)
ax_g.grid(True, alpha=0.15, color='#444')
for sp in ax_g.spines.values(): sp.set_edgecolor('#333')
ax_g.axvline(0, color='#555', lw=0.8)
lig_eau, = ax_g.plot([], [], 'o-', color='#5dade2', ms=4, lw=1.8, label='eau pure')
lig_tp, = ax_g.plot([], [], 'o-', color='#f39c12', ms=4, lw=1.8, label='solution tampon')
ax_g.legend(fontsize=8.5, facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
            loc='upper left')
anim.ajouter(lig_eau, lig_tp)
c_g = Calque(anim, ax_g)

ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
c_i = Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_sl = fig.add_axes([0.17, 0.19, 0.28, 0.022])
ax_sl.set_facecolor('#0d0d20')
sl_C = Slider(ax_sl, 'Concentration du tampon (mol/L)', 0.005, 0.20, valinit=0.05,
              valstep=0.005, color='#f39c12')
sl_C.label.set_color('white'); sl_C.valtext.set_color('white')
anim.curseur(sl_C)

ax_r = fig.add_axes([0.56, 0.03, 0.26, 0.13])
ax_r.set_facecolor('#0d0d20')
ax_r.set_title("Couple acide / base du tampon", fontsize=9, color='white', pad=3, loc='left')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(COUPLES), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(8.5)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

boutons = []
for k, (txt, coul) in enumerate([(f'+ {GOUTTE:g} mL d\'acide (HCl)', '#922b21'),
                                 (f'+ {GOUTTE:g} mL de base (NaOH)', '#1f4e79'),
                                 ('Recommencer', '#333344')]):
    axb = fig.add_axes([0.03 + 0.155 * k, 0.07, 0.145, 0.07])
    b = sans_blit(Button, axb, txt, color=coul, hovercolor=coul)
    b.label.set_color('white'); b.label.set_fontsize(9)
    boutons.append(b)
fig.text(0.03, 0.035, f"Acide et base ajoutés à {C_AJOUT} mol/L : chaque ajout apporte "
         f"{C_AJOUT * GOUTTE:.2f} mmol, dans les DEUX béchers.", color='#888', fontsize=8.5)

# ============================================================
# ÉTAT ET CALCULS
# ============================================================

etat = {'couple': list(COUPLES)[0], 'gouttes': []}

def recommencer(event=None):
    etat.update(n_acide=0.0, n_base=0.0, gouttes=[], hist=[(0.0, *pH_actuels(0, 0))])

def composition(n_acide, n_base):
    """Quantités (mmol) et concentrations des deux béchers."""
    pKa, r, _, _ = COUPLES[etat['couple']]
    V = V0 + (n_acide + n_base) / C_AJOUT              # mL
    n_tot = sl_C.val * V0                              # mmol de AH + A⁻
    n_Abase0 = n_tot * r / (1 + r)                     # A⁻ apporté sous forme de sel (Na⁺)
    return pKa, V, n_tot, n_Abase0

def pH_actuels(n_acide, n_base):
    pKa, V, n_tot, n_A0 = composition(n_acide, n_base)
    pH_eau = pH_solution(0.0, n_base / V, n_acide / V, pKa)
    pH_tp = pH_solution(n_tot / V, (n_A0 + n_base) / V, n_acide / V, pKa)
    return pH_eau, pH_tp

def ajouter(sorte):
    etat['gouttes'].append([sorte, 7.6])                # (type, altitude de la goutte)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    # Gouttes qui tombent ; à l'arrivée, l'ajout est fait
    arrivees = []
    for g in etat['gouttes']:
        g[1] -= 9.0 * dt
        if g[1] <= 4.0:
            arrivees.append(g)
    for g in arrivees:
        etat['gouttes'].remove(g)
        if g[0] == 'acide':
            etat['n_acide'] += C_AJOUT * GOUTTE
        else:
            etat['n_base'] += C_AJOUT * GOUTTE
        etat['hist'].append((etat['n_base'] - etat['n_acide'],
                             *pH_actuels(etat['n_acide'], etat['n_base'])))
    xs, ys = [], []
    for sorte, y in etat['gouttes']:
        xs += [2.4, 7.4]; ys += [y, y]
    gouttes.set_data(xs, ys)

    pH_eau, pH_tp = pH_actuels(etat['n_acide'], etat['n_base'])
    pKa, V, n_tot, n_A0 = composition(etat['n_acide'], etat['n_base'])
    _, _, nom_a, nom_b = COUPLES[etat['couple']]
    # Quantités dans le tampon (réactions supposées totales, pour l'affichage)
    n_A = min(max(n_A0 + etat['n_base'] - etat['n_acide'], 0), n_tot)
    n_AH = n_tot - n_A

    # --- Béchers et pH-mètres
    c = c_s
    c.debut()
    h_liq = 3.2 * V / V0
    for x0, pH in ((0.6, pH_eau), (5.6, pH_tp)):
        c.rectangle(x0 + 0.08, 0.55, 3.44, min(h_liq, 4.0), facecolor=couleur_pH(pH),
                    alpha=0.8, zorder=2)
        c.rectangle(x0 + 0.9, 5.2, 1.8, 0.9, facecolor='black', edgecolor='#2ecc71', lw=1.5,
                    zorder=5)
        c.texte(x0 + 1.8, 5.65, f'pH = {pH:.2f}', color='#2ecc71', fontsize=12,
                family='monospace', fontweight='bold', ha='center', va='center', zorder=6)
        c.ligne([x0 + 2.6, x0 + 2.9], [5.2, 1.2], color='#aaa', lw=2, zorder=3)
    # Composition du tampon (petites barres)
    for k, (nom, n, col) in enumerate(((nom_a, n_AH, '#e74c3c'), (nom_b, n_A, '#3498db'))):
        hb = 2.2 * n / max(n_tot, 1e-9)
        c.rectangle(6.15 + 1.2 * k, 0.75, 0.8, hb, facecolor=col, edgecolor='white', lw=0.8,
                    zorder=3)
        c.texte(6.55 + 1.2 * k, 0.8 + hb + 0.05, f'{nom}\n{n:.2f} mmol', color='white',
                fontsize=7.5, ha='center', zorder=4)
    c.fin()

    # --- Graphique
    hh = np.array(etat['hist'])
    lig_eau.set_data(hh[:, 0], hh[:, 1])
    lig_tp.set_data(hh[:, 0], hh[:, 2])
    c = c_g
    c.debut()
    c.hligne(pKa, color='#f39c12', lw=0.8, ls=':')
    c.texte(11.8, pKa + 0.25, f'pKa = {pKa:.2f}', color='#f39c12', fontsize=8.5, ha='right')
    c.ligne([-n_A0, -n_A0], [0, 14], color='#e74c3c', lw=0.8, ls='--', alpha=0.6)
    c.ligne([n_tot - n_A0, n_tot - n_A0], [0, 14], color='#3498db', lw=0.8, ls='--',
            alpha=0.6)
    c.texte(-n_A0 + 0.15, 0.4, 'tout le A⁻\nconsommé', color='#e74c3c', fontsize=7.5)
    c.texte(n_tot - n_A0 + 0.15, 0.4, 'tout le AH\nconsommé', color='#3498db', fontsize=7.5)
    c.fin()

    # --- Explications
    c = c_i
    c.debut()
    T = ax_i.transAxes
    d_eau = pH_eau - hh[0, 1]
    d_tp = pH_tp - hh[0, 2]
    lignes = [(f"Variation du pH depuis le début :   eau {d_eau:+.2f}     tampon {d_tp:+.2f}",
               'white', 10.5, 'bold')]
    if etat['n_acide'] > etat['n_base']:
        lignes.append((f"Acide ajouté : {nom_b} + H₃O⁺ → {nom_a} + H₂O", '#e74c3c', 10, 'bold'))
        lignes.append(("La base du tampon consomme les ions H₃O⁺ apportés.", '#ccc', 9.5,
                       'normal'))
    elif etat['n_base'] > etat['n_acide']:
        lignes.append((f"Base ajoutée : {nom_a} + HO⁻ → {nom_b} + H₂O", '#3498db', 10, 'bold'))
        lignes.append(("L'acide du tampon consomme les ions HO⁻ apportés.", '#ccc', 9.5,
                       'normal'))
    else:
        lignes.append(("Ajoutez de l'acide ou de la base dans les deux béchers.", '#ccc', 9.5,
                       'normal'))
    if n_A > 1e-9 and n_AH > 1e-9:
        lignes.append((f"pH = pKa + log([{nom_b}]/[{nom_a}]) = {pKa:.2f} + "
                       f"log({n_A:.2f}/{n_AH:.2f}) = {pKa + np.log10(n_A / n_AH):.2f}",
                       '#f39c12', 9.5, 'normal'))
    else:
        lignes.append(("Le tampon est épuisé : il ne résiste plus !", '#e74c3c', 10.5, 'bold'))
    lignes.append((f"Capacité du tampon : environ {min(n_A0, n_tot - n_A0):.1f} mmol d'acide "
                   f"ou de base", '#999', 9, 'normal'))
    y = 0.9
    for txt, col, taille, poids in lignes:
        c.texte(0.03, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.17
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_couple(label):
    etat['couple'] = label
    recommencer()

boutons[0].on_clicked(lambda e: ajouter('acide'))
boutons[1].on_clicked(lambda e: ajouter('base'))
boutons[2].on_clicked(recommencer)
radio.on_clicked(on_couple)
sl_C.on_changed(lambda v: recommencer())

# ============================================================
# LANCEMENT
# ============================================================

recommencer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(couple=0, C=0.05, acide=0, base=0):
    radio.set_active(couple)
    sl_C.set_val(C)
    recommencer()
    for _ in range(acide):
        ajouter('acide')
    for _ in range(base):
        ajouter('base')

ETAPES = [
    dict(titre="1. Une solution tampon",
         texte="Le bécher de droite contient un acide faible (acide éthanoïque) et sa base conjuguée "
               "(ion éthanoate) en quantités égales : c'est une solution tampon. Son pH est alors égal "
               "au pKa du couple. À gauche : de l'eau pure.",
         eq=r"$\mathrm{pH} = \mathrm{p}K_a + \log\dfrac{[A^-]}{[AH]}$",
         action=lambda: regler(), cible=lambda: (ax_s, 7.4, 5.65), duree=13),
    dict(titre="2. On ajoute de l'acide",
         texte="On verse 5 mL d'acide chlorhydrique dans chaque bécher. Dans l'eau, le pH chute. Dans le "
               "tampon, la base A⁻ consomme les ions H₃O⁺ apportés : le pH varie très peu.",
         eq=r"$A^- + H_3O^+ \rightarrow AH + H_2O$",
         action=lambda: regler(acide=5), cible=lambda: (ax_g, -0.5, 4.6), duree=14),
    dict(titre="3. On ajoute de la base",
         texte="Même expérience avec de la soude : dans l'eau le pH monte fortement, alors que dans le "
               "tampon l'acide AH consomme les ions HO⁻ apportés.",
         eq=r"$AH + HO^- \rightarrow A^- + H_2O$",
         action=lambda: regler(base=5), cible=lambda: (ax_g, 0.5, 4.9), duree=14),
    dict(titre="4. La capacité du tampon",
         texte="Le tampon ne résiste que tant qu'il lui reste de la base A⁻ (ou de l'acide AH). Ici "
               "on ajoute 3 mmol d'acide, plus que les 2,5 mmol de A⁻ : le tampon est épuisé et le pH "
               "s'effondre.",
         eq=r"$n_{\mathrm{ajout}} > n(A^-) \;\Rightarrow\;$ tampon épuisé",
         action=lambda: regler(acide=30), cible=lambda: (ax_g, -2.6, 3.0), duree=15),
    dict(titre="5. Un tampon plus concentré résiste mieux",
         texte="Avec un tampon 4 fois plus concentré, les mêmes 3 mmol d'acide ne changent presque pas "
               "le pH : il contient assez de A⁻ pour les consommer.",
         eq=r"$C \nearrow \;\Rightarrow\;$ capacité $\nearrow$",
         action=lambda: regler(C=0.2, acide=30), cible=lambda: (ax_g, -3.0, 4.6), duree=14),
    dict(titre="6. Le sang est une solution tampon",
         texte="Le couple H₂CO₃ / HCO₃⁻ maintient le pH du sang autour de 7,4 (entre 7,35 et 7,45), "
               "indispensable au fonctionnement des enzymes et des cellules.",
         eq=r"$\mathrm{pH} = 6{,}35 + \log\dfrac{[HCO_3^-]}{[H_2CO_3]} = 7{,}4$",
         action=lambda: regler(couple=2), cible=lambda: (ax_s, 7.4, 5.65), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Ajoutez 1 mL d'acide : le pH de l'eau chute de 7 à 4 environ,
#    celui du tampon change à peine (de quelques centièmes).
# 2. Continuez à ajouter de l'acide : quand tout le A⁻ est consommé,
#    le tampon ne fonctionne plus (capacité dépassée).
# 3. Diminuez la concentration du tampon : il résiste moins longtemps.
# 4. Le sang (pH 7,4) : pourquoi est-il vital que son pH reste
#    entre 7,35 et 7,45 ?
