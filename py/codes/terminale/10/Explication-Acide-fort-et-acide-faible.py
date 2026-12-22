# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Réaction d'un acide avec l'eau — acide fort, acide faible
# Niveau : Terminale spécialité (chapitre 10 : force des acides et des bases)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Un acide AH réagit avec l'eau :   AH + H2O  ⇌  A⁻ + H3O⁺
#   - acide FORT : la réaction est totale (τ = 1) ;
#   - acide FAIBLE : la réaction conduit à un équilibre (τ < 1), décrit par
#     Ka = [A⁻][H3O⁺] / ([AH] c°).
#
# Le bécher montre 60 molécules d'acide qui représentent la solution.
# Les transferts de proton se font au hasard, dans les deux sens : la
# probabilité de la réaction inverse est réglée pour que l'équilibre
# respecte Ka. On voit ainsi un ÉQUILIBRE DYNAMIQUE : des réactions ont
# toujours lieu, mais les quantités ne varient plus en moyenne.
#
# Utilisation : choisir l'acide, régler la concentration c, « Diluer ×10 ».
# (Pour le professeur : l'autoprotolyse de l'eau est négligée, ce qui est
#  justifié pour c ≥ 10⁻⁴ mol/L avec les couples proposés.)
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

ACIDES = {   # nom affiché : (formule de l'acide, formule de la base, pKa ou None si fort)
    'Acide chlorhydrique (fort)': ('HCl', 'Cl⁻', None),
    'Acide méthanoïque (pKa 3,8)': ('HCOOH', 'HCOO⁻', 3.8),
    'Acide lactique (pKa 3,9)': ('C₃H₆O₃', 'C₃H₅O₃⁻', 3.9),
    'Acide benzoïque (pKa 4,2)': ('C₆H₅COOH', 'C₆H₅COO⁻', 4.2),
    'Acide éthanoïque (pKa 4,8)': ('CH₃COOH', 'CH₃COO⁻', 4.8),
    'Acide hypochloreux (pKa 7,5)': ('HClO', 'ClO⁻', 7.5),
}
N = 60                       # molécules d'acide représentées
K_INV = 2.0                  # « vitesse » de la réaction inverse (s⁻¹)
XL, YL = 10.0, 7.0           # dimensions du liquide dans le bécher
C_AH, C_A, C_H3O, C_EAU = '#3498db', '#1abc9c', '#e74c3c', '#5d6d7e'
T_HIST = 40.0                # durée affichée sur le graphique (s)

def theorie(pKa, c):
    """x_f = [H3O+]_f (mol/L) et τ_f, solution de x² + Ka x − Ka c = 0."""
    if pKa is None:
        return c, 1.0
    Ka = 10**(-pKa)
    x = (-Ka + np.sqrt(Ka**2 + 4 * Ka * c)) / 2
    return x, x / c

def notation(v):
    """1.3e-3 → '1,3 × 10⁻³'"""
    if v <= 0:
        return '0'
    e = int(np.floor(np.log10(v)))
    m = v / 10**e
    if abs(e) <= 1:
        return f"{v:.3g}".replace('.', ',')
    exp = str(e).replace('-', '⁻')
    for a, b in zip('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'):
        exp = exp.replace(a, b)
    return f"{m:.2g}".replace('.', ',') + f" × 10{exp}"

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
titre = fig.suptitle("Réaction d'un acide avec l'eau : acide fort ou acide faible ?", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_b = fig.add_axes([0.02, 0.22, 0.42, 0.70])
ax_g = fig.add_axes([0.50, 0.62, 0.47, 0.28])
ax_i = fig.add_axes([0.48, 0.05, 0.50, 0.48])

ax_b.set_facecolor('#0a0a18'); ax_b.set_xticks([]); ax_b.set_yticks([])
for sp in ax_b.spines.values(): sp.set_visible(False)
ax_b.set_xlim(-0.8, XL + 0.8); ax_b.set_ylim(-0.8, YL + 1.6); ax_b.set_aspect('equal')
ax_b.add_patch(mpl.patches.Rectangle((0, 0), XL, YL, facecolor='#13233d', edgecolor='none',
                                     zorder=0))
ax_b.plot([-0.15, -0.15, XL + 0.15, XL + 0.15], [YL + 1.3, -0.15, -0.15, YL + 1.3], color='#bdc3c7',
          lw=3, solid_capstyle='round', zorder=5)
ax_b.set_title("Le bécher (chaque symbole représente des milliards de molécules)", fontsize=9.5,
               color='#aaa', pad=4)

# Molécules : eau (décor mobile), AH, A⁻, H3O⁺
rng = np.random.default_rng(3)
eau_p = rng.uniform([0.2, 0.2], [XL - 0.2, YL - 0.2], (140, 2))
pts_eau, = ax_b.plot([], [], 'o', color=C_EAU, ms=4, alpha=0.6, zorder=1)
pts_ah, = ax_b.plot([], [], 'o', color=C_AH, ms=12, mec='white', mew=0.8, zorder=3)
pts_h, = ax_b.plot([], [], 'o', color='white', ms=5, zorder=4)
pts_a, = ax_b.plot([], [], 'o', color=C_A, ms=12, mec='white', mew=0.8, zorder=3)
sg_a, = ax_b.plot([], [], ls='none', marker='$-$', color='white', ms=7, zorder=4)
pts_h3o, = ax_b.plot([], [], 'o', color=C_H3O, ms=10, mec='white', mew=0.8, zorder=3)
sg_h3o, = ax_b.plot([], [], ls='none', marker='$+$', color='white', ms=7, zorder=4)
anim.ajouter(pts_eau, pts_ah, pts_h, pts_a, sg_a, pts_h3o, sg_h3o)
c_b = Calque(anim, ax_b)

ax_g.set_facecolor('#080818')
ax_g.set_xlim(0, T_HIST)
ax_g.set_xlabel("t (s)", fontsize=9, color='#aaa', labelpad=1)
ax_g.set_ylabel("taux d'avancement τ", fontsize=9, color='#aaa')
ax_g.tick_params(colors='#aaa', labelsize=8)
ax_g.grid(True, alpha=0.15, color='#444')
for sp in ax_g.spines.values(): sp.set_edgecolor('#333')
ax_g.set_title("Évolution du taux d'avancement (molécules du bécher)", fontsize=9.5,
               color='white', pad=4)
courbe, = ax_g.plot([], [], color='#f1c40f', lw=1.8, drawstyle='steps-post')
ligne_th = ax_g.axhline(0, color='#2ecc71', lw=1.5, ls='--')
anim.ajouter(courbe)
c_g = Calque(anim, ax_g)

ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
c_i = Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.02, 0.02, 0.21, 0.17])
ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(ACIDES), active=4, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(8.5)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
ax_s = fig.add_axes([0.29, 0.15, 0.13, 0.025])
ax_s.set_facecolor('#0d0d20')
sl_c = Slider(ax_s, 'log c', -4, 0, valinit=-2, valstep=0.1, color='#f1c40f')
sl_c.label.set_color('white'); sl_c.valtext.set_color('white')
anim.curseur(sl_c)
ax_b1 = fig.add_axes([0.25, 0.07, 0.085, 0.05])
ax_b2 = fig.add_axes([0.345, 0.07, 0.085, 0.05])
ax_b3 = fig.add_axes([0.25, 0.01, 0.18, 0.05])
btn_dil = sans_blit(Button, ax_b1, 'Diluer ×10', color='#1f4e79', hovercolor='#1f4e79')
btn_pau = sans_blit(Button, ax_b2, 'Pause', color='#333344', hovercolor='#333344')
btn_rej = sans_blit(Button, ax_b3, 'Recommencer (acide pur ajouté)', color='#333344',
                    hovercolor='#333344')
for b in (btn_dil, btn_pau, btn_rej):
    b.label.set_color('white'); b.label.set_fontsize(8.5)
anim.ajouter(btn_pau.label, lent=True)

# ============================================================
# ÉTAT DES MOLÉCULES
# ============================================================

etat = {'acide': list(ACIDES)[4], 't': 0.0, 'pause': False, 'flash': []}

def recommencer(event=None):
    etat['pos'] = rng.uniform([0.4, 0.4], [XL - 0.4, YL - 0.4], (N, 2))
    etat['dis'] = np.zeros(N, bool)            # molécule dissociée (A⁻) ?
    etat['h3o'] = np.zeros((0, 2))             # positions des ions H3O⁺
    etat['t'] = 0.0
    etat['hist_t'], etat['hist_tau'] = [0.0], [0.0]
    etat['flash'] = []
    reglages()

def constantes():
    pKa = ACIDES[etat['acide']][2]
    c = 10**sl_c.val
    if pKa is None:
        return pKa, c, 3.0                      # acide fort : réaction directe rapide, pas d'inverse
    return pKa, c, K_INV * 10**(-pKa) / c       # k_direct = k_inverse × Ka / c

def reglages():
    pKa, c, _ = constantes()
    x, tau = theorie(pKa, c)
    ligne_th.set_ydata([tau, tau])
    ax_g.set_ylim(0, 1.05 if tau > 0.4 else max(2.5 * tau, 0.04))
    anim.tout_redessiner()

def bouger(p, dt, pas=1.2):
    p += rng.normal(0, pas * np.sqrt(dt), p.shape)
    p[:, 0] = np.abs(p[:, 0]); p[:, 1] = np.abs(p[:, 1])
    p[:, 0] = XL - np.abs(XL - p[:, 0]); p[:, 1] = YL - np.abs(YL - p[:, 1])
    np.clip(p, [0.25, 0.25], [XL - 0.25, YL - 0.25], out=p)

def evoluer(dt):
    pKa, c, k_dir = constantes()
    dis, pos = etat['dis'], etat['pos']
    # réaction directe : AH + H2O → A⁻ + H3O⁺
    for i in np.nonzero(~dis)[0]:
        if rng.random() < k_dir * dt:
            dis[i] = True
            ang = rng.uniform(0, 2 * np.pi)
            p = pos[i] + 0.55 * np.array([np.cos(ang), np.sin(ang)])
            etat['h3o'] = np.vstack([etat['h3o'], p])
            etat['flash'].append((pos[i].copy(), p, etat['t'], 'direct'))
    # réaction inverse : A⁻ + H3O⁺ → AH + H2O (rencontre de deux ions)
    if pKa is not None:
        nA = int(dis.sum())
        for i in np.nonzero(dis)[0]:
            if len(etat['h3o']) and rng.random() < K_INV * len(etat['h3o']) / N * dt:
                j = int(np.argmin(((etat['h3o'] - pos[i])**2).sum(axis=1)))
                etat['flash'].append((etat['h3o'][j].copy(), pos[i].copy(), etat['t'], 'inverse'))
                etat['h3o'] = np.delete(etat['h3o'], j, axis=0)
                dis[i] = False
    etat['flash'] = [f for f in etat['flash'] if etat['t'] - f[2] < 0.8]

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    dt = min(dt, 0.05)
    if not etat['pause']:
        etat['t'] += dt
        evoluer(dt)
        bouger(etat['pos'], dt)
        if len(etat['h3o']):
            bouger(etat['h3o'], dt, 1.8)
        bouger(eau_p, dt, 1.5)
        tau = etat['dis'].mean()
        etat['hist_t'].append(etat['t']); etat['hist_tau'].append(tau)
        if etat['hist_t'][0] < etat['t'] - T_HIST - 1:     # on oublie le passé lointain
            del etat['hist_t'][:50], etat['hist_tau'][:50]
    pos, dis = etat['pos'], etat['dis']
    pts_eau.set_data(eau_p[:, 0], eau_p[:, 1])
    pts_ah.set_data(pos[~dis, 0], pos[~dis, 1])
    pts_h.set_data(pos[~dis, 0] + 0.22, pos[~dis, 1] + 0.18)
    pts_a.set_data(pos[dis, 0], pos[dis, 1])
    sg_a.set_data(pos[dis, 0], pos[dis, 1])
    h = etat['h3o']
    pts_h3o.set_data(h[:, 0], h[:, 1])
    sg_h3o.set_data(h[:, 0], h[:, 1])
    decal = max(0.0, etat['t'] - T_HIST)                 # le graphique défile
    courbe.set_data(np.array(etat['hist_t']) - decal, etat['hist_tau'])

    acide, base, pKa = ACIDES[etat['acide']]
    c_v = 10**sl_c.val
    x_th, tau_th = theorie(pKa, c_v)
    nA = int(dis.sum())

    # --- Bécher : transferts de proton récents, légende, compteurs
    c = c_b
    c.debut()
    # (la légende d'abord : ses textes gardent toujours la même place dans le calque)
    leg = [(C_AH, f'{acide} (AH) : {N - nA}'), (C_A, f'{base} (A⁻) : {nA}'),
           (C_H3O, f'H₃O⁺ : {len(h)}'), (C_EAU, 'H₂O (solvant)')]
    for k, (col, txt) in enumerate(leg):
        x0 = 0.1 + 2.6 * k
        c.ligne([x0], [YL + 0.75], 'o', color=col, ms=9, mec='white', mew=0.6)
        c.texte(x0 + 0.3, YL + 0.75, txt, color='white', fontsize=8.5, va='center')
    for p0, p1, t0, sens in etat['flash']:
        u = (etat['t'] - t0) / 0.8
        col = '#f1c40f' if sens == 'direct' else '#e67e22'
        c.fleche(p0[0], p0[1], p1[0], p1[1], style='-|>', color=col, lw=2, taille=12,
                 alpha=1 - u, zorder=6)
        c.ligne([(p0[0] + p1[0]) / 2], [(p0[1] + p1[1]) / 2 + 0.3], marker='$H^+$', color=col,
                ms=11, ls='none', alpha=1 - u, zorder=6)
    c.fin()

    # --- Graphique : moyenne sur les 10 dernières secondes
    c = c_g
    c.debut()
    tt = np.array(etat['hist_t']); m = tt > tt[-1] - 10
    moy = float(np.mean(np.array(etat['hist_tau'])[m]))
    c.texte(T_HIST * 0.02, ax_g.get_ylim()[1] * 0.9,
            f"τ théorique = {100 * tau_th:.3g} %   ·   τ du bécher (moyenne 10 s) = {100 * moy:.0f} %"
            .replace('.', ','), color='white', fontsize=8.5, va='top',
            bbox=dict(boxstyle='round,pad=0.3', fc='#080818', ec='#333', alpha=0.85))
    c.fin()

    # --- Panneau d'explications
    c = c_i
    c.debut()
    T = ax_i.transAxes
    if pKa is None:
        lignes = [
            ("ACIDE FORT : réaction totale avec l'eau", '#e74c3c', 11, 'bold', False),
            (r"$\mathrm{AH + H_2O \longrightarrow A^- + H_3O^+}$", 'white', 15, 'normal', True),
            ("Toutes les molécules d'acide ont cédé leur proton : il ne reste plus d'AH.", '#ccc', 9.5,
             'normal', False),
            ("", None, 0, '', False),
            (r"$[\mathrm{H_3O^+}]_f = c \qquad \tau = 1 \qquad \mathrm{pH} = -\log c$", '#f1c40f', 14,
             'normal', True),
            (f"c = {notation(c_v)} mol/L   →   pH = {-np.log10(c_v):.1f}".replace('.', ','), 'white',
             10.5, 'bold', False),
        ]
    else:
        Ka = 10**(-pKa)
        Qr = ((nA / N * c_v)**2 / ((1 - nA / N) * c_v)) if nA < N else np.inf
        lignes = [
            ("ACIDE FAIBLE : la réaction conduit à un équilibre", '#2ecc71', 11, 'bold', False),
            (r"$\mathrm{AH + H_2O \rightleftharpoons A^- + H_3O^+}\qquad "
             r"K_A = \dfrac{[\mathrm{A^-}]_{\mathrm{éq}}\,[\mathrm{H_3O^+}]_{\mathrm{éq}}}{[\mathrm{AH}]_{\mathrm{éq}}\;c^\circ}$",
             'white', 14, 'normal', True),
            (f"pKa = {pKa:.1f}   →   Ka = 10^(−pKa) = {notation(Ka)}".replace('.', ','), '#ccc', 10,
             'normal', False),
            ("", None, 0, '', False),
            ("Avec x = [H₃O⁺]f = [A⁻]f  et  [AH]f = c − x :", '#f1c40f', 10, 'bold', False),
            (r"$K_A = \dfrac{x^2}{c - x} \;\Rightarrow\; x^2 + K_A\,x - K_A\,c = 0 \qquad "
             r"\tau = \dfrac{x}{c}$", 'white', 14, 'normal', True),
            (f"c = {notation(c_v)} mol/L   →   x = {notation(x_th)} mol/L   →   pH = "
             f"{-np.log10(x_th):.2f}   ;   τ = {100 * tau_th:.3g} %".replace('.', ','), 'white', 10.5,
             'bold', False),
            ("", None, 0, '', False),
            ("Équilibre dynamique : les deux réactions continuent (flèches jaunes : sens direct,",
             '#ccc', 9.5, 'normal', False),
            ("orange : sens inverse) mais se compensent, et Qr reste en moyenne égal à Ka.", '#ccc',
             9.5, 'normal', False),
            (f"Bécher :  Qr = {notation(Qr) if np.isfinite(Qr) else '∞'}   (Ka = {notation(Ka)})",
             '#f1c40f', 10, 'bold', False),
        ]
    y = 0.95
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.03
            continue
        c.texte(0.03, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.135 if maths else 0.075
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_acide(label):
    etat['acide'] = label
    recommencer()

def diluer(event=None):
    sl_c.set_val(max(sl_c.val - 1, sl_c.valmin))

def pause(event=None):
    etat['pause'] = not etat['pause']
    btn_pau.label.set_text('Reprendre' if etat['pause'] else 'Pause')

radio.on_clicked(on_acide)
sl_c.on_changed(lambda v: reglages())
btn_dil.on_clicked(diluer)
btn_pau.on_clicked(pause)
btn_rej.on_clicked(recommencer)

# ============================================================
# LANCEMENT
# ============================================================

recommencer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(ACIDES)

def regler(acide, logc, repartir=True):
    if sl_c.val != logc:
        sl_c.set_val(logc)
    if repartir:
        radio.set_active(NOMS.index(acide))
        recommencer()
    if etat['pause']:
        pause()

def plateau():
    return ax_g, T_HIST * 0.8, ligne_th.get_ydata()[0]

ETAPES = [
    dict(titre="1. Un acide fort dans l'eau",
         texte="On verse de l'acide chlorhydrique dans l'eau. Chaque molécule HCl cède un proton H⁺ à une "
               "molécule d'eau : il se forme des ions chlorure Cl⁻ et des ions oxonium H₃O⁺. Très vite, il ne "
               "reste plus aucune molécule HCl : la réaction est totale.",
         eq=r"$\mathrm{HCl + H_2O \longrightarrow Cl^- + H_3O^+}\qquad \tau = 1$",
         action=lambda: regler('Acide chlorhydrique (fort)', -2), cible=lambda: (ax_b, XL / 2, YL / 2),
         duree=12),
    dict(titre="2. Le pH d'une solution d'acide fort",
         texte="Pour un acide fort, la quantité d'ions H₃O⁺ formés est égale à la quantité d'acide apporté : "
               "[H₃O⁺] = c. Avec c = 1,0 × 10⁻² mol/L, le pH vaut 2.",
         eq=r"$[\mathrm{H_3O^+}]_f = c \qquad \mathrm{pH} = -\log c = -\log(10^{-2}) = 2$",
         cible=lambda: (ax_i, 0.3, 0.55, 'axes'), duree=10),
    dict(titre="3. Un acide faible à la même concentration",
         texte="Avec l'acide éthanoïque à la même concentration, seule une petite partie des molécules "
               "réagit avec l'eau : le taux d'avancement final est très inférieur à 1. La réaction n'est "
               "pas totale, elle aboutit à un équilibre : on écrit une double flèche.",
         eq=r"$\mathrm{CH_3COOH + H_2O \rightleftharpoons CH_3COO^- + H_3O^+}\qquad \tau < 1$",
         action=lambda: regler('Acide éthanoïque (pKa 4,8)', -2), cible=plateau, duree=16),
    dict(titre="4. Un équilibre dynamique",
         texte="Dans le bécher, des transferts de proton continuent d'avoir lieu, dans le sens direct (flèches "
               "jaunes) comme dans le sens inverse (flèches orange). Les deux sens se compensent : en moyenne "
               "les quantités ne varient plus.",
         eq=r"$\mathrm{v_{directe} = v_{inverse}}\quad \Rightarrow \quad Q_r = K_A$",
         cible=lambda: (ax_b, XL / 2, YL / 2), duree=12),
    dict(titre="5. La constante d'acidité",
         texte="L'état d'équilibre est caractérisé par la constante d'acidité Ka du couple, qui ne dépend que "
               "de la température. On utilise aussi pKa = −log Ka : plus le pKa est petit, plus l'acide réagit.",
         eq=r"$K_A = \dfrac{[\mathrm{A^-}]_{\mathrm{éq}}\,[\mathrm{H_3O^+}]_{\mathrm{éq}}}"
            r"{[\mathrm{AH}]_{\mathrm{éq}}\;c^\circ}\qquad \mathrm{p}K_A = -\log K_A$",
         cible=lambda: (ax_i, 0.5, 0.82, 'axes'), duree=12),
    dict(titre="6. Calculer le taux d'avancement final",
         texte="Avec x = [H₃O⁺]f = [A⁻]f et [AH]f = c − x, on obtient une équation du second degré. Pour "
               "l'acide éthanoïque à c = 1,0 × 10⁻³ mol/L : x = 1,2 × 10⁻⁴ mol/L, pH = 3,9 et τ = 12 %.",
         eq=r"$x^2 + K_A\,x - K_A\,c = 0 \;\Rightarrow\; x = \dfrac{-K_A + \sqrt{K_A^2 + 4K_A c}}{2}"
            r"\qquad \tau = \dfrac{x}{c}$",
         action=lambda: regler('Acide éthanoïque (pKa 4,8)', -3), cible=lambda: (ax_i, 0.4, 0.47, 'axes'),
         duree=15),
    dict(titre="7. L'effet d'une dilution",
         texte="On dilue 10 fois : le quotient de réaction devient inférieur à Ka, la réaction évolue dans le "
               "sens direct. Le taux d'avancement passe de 12 % à 33 % : la dilution favorise la "
               "dissociation de l'acide faible. Le pH n'augmente que de 0,6 (contre 1 pour un acide fort).",
         eq=r"$c \div 10 \;\Rightarrow\; Q_r < K_A \;\Rightarrow\; \mathrm{sens\ direct}\qquad "
            r"\tau : 12\,\% \rightarrow 33\,\%$",
         action=lambda: regler('', -4, repartir=False), cible=plateau, duree=15),
    dict(titre="8. Un acide très faible",
         texte="L'acide hypochloreux (pKa = 7,5) réagit à peine avec l'eau : à c = 1,0 × 10⁻² mol/L, "
               "τ ≈ 0,2 %. Le bécher montre presque uniquement des molécules HClO.",
         eq=r"$\mathrm{p}K_A \nearrow \;\Rightarrow\; \tau \searrow \;\Rightarrow\; \mathrm{acide\ plus\ faible}$",
         action=lambda: regler('Acide hypochloreux (pKa 7,5)', -2), cible=lambda: (ax_b, XL / 2, YL / 2),
         duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Acide chlorhydrique : toutes les molécules réagissent (τ = 1). Acide
#    éthanoïque à la même concentration : seule une petite fraction réagit.
# 2. Observez le bécher à l'équilibre : des transferts de proton ont encore
#    lieu dans les deux sens. Pourquoi les quantités ne varient-elles plus ?
# 3. Classez les acides par τ à c = 10⁻² mol/L. Lien avec le pKa ?
# 4. « Diluer ×10 » : le taux d'avancement de l'acide faible augmente
#    (la dilution favorise la dissociation), le pH augmente de moins d'une
#    unité. Comparez avec l'acide fort (pH + 1).
# 5. Vérifiez le calcul du cours : acide éthanoïque, c = 1,0 × 10⁻³ mol/L
#    → pH = 3,9 et τ = 12 %.
