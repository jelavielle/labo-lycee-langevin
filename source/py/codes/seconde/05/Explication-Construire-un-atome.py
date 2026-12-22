# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Construire un atome — noyau, électrons, écriture conventionnelle
# Niveau : Seconde (C5 : atomes)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Un atome = un noyau (Z protons + N neutrons = A nucléons) entouré de
# Z électrons. Écriture conventionnelle du noyau : ᴬ_Z X.
#   - masse de l'atome ≈ masse du noyau ≈ A × m_nucléon (1,67 × 10⁻²⁷ kg)
#   - l'atome est électriquement neutre : autant d'électrons que de protons
#   - avec des électrons en plus ou en moins, on obtient un ION
#   - le noyau est environ 100 000 fois plus petit que l'atome
#   - le numéro atomique Z définit l'élément chimique (place dans le
#     tableau périodique).
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox

ELEMENTS = [('H', 'hydrogène', 0), ('He', 'hélium', 2), ('Li', 'lithium', 4), ('Be', 'béryllium', 5),
            ('B', 'bore', 6), ('C', 'carbone', 6), ('N', 'azote', 7), ('O', 'oxygène', 8), ('F', 'fluor', 10),
            ('Ne', 'néon', 10), ('Na', 'sodium', 12), ('Mg', 'magnésium', 12), ('Al', 'aluminium', 14),
            ('Si', 'silicium', 14), ('P', 'phosphore', 16), ('S', 'soufre', 16), ('Cl', 'chlore', 18),
            ('Ar', 'argon', 22), ('K', 'potassium', 20), ('Ca', 'calcium', 20)]
M_NUC = 1.67e-27
E_CH = 1.6e-19
C_P, C_N, C_E = '#e74c3c', '#95a5a6', '#3498db'
POS_TAB = {}                         # position dans le tableau (période, colonne) pour Z ≤ 20
for z in range(1, 21):
    if z <= 2:
        POS_TAB[z] = (1, 1 if z == 1 else 18)
    elif z <= 10:
        POS_TAB[z] = (2, z - 2 if z <= 4 else z + 8)
    elif z <= 18:
        POS_TAB[z] = (3, z - 10 if z <= 12 else z)
    else:
        POS_TAB[z] = (4, z - 18)
SUP = str.maketrans('-0123456789+', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹⁺')

def fmt(v, n=2):
    return f"{v:.{n}f}".replace('.', ',')

def sci(v):
    if v == 0:
        return '0'
    e = int(np.floor(np.log10(abs(v))))
    return f"{v / 10**e:.2f}".replace('.', ',') + " × 10" + str(e).translate(SUP)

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
titre = fig.suptitle("Construire un atome : noyau, électrons, élément chimique", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_a = fig.add_axes([0.02, 0.22, 0.42, 0.70])
ax_n = fig.add_axes([0.45, 0.55, 0.20, 0.37])
ax_t = fig.add_axes([0.45, 0.22, 0.20, 0.30])
ax_i = fig.add_axes([0.68, 0.05, 0.31, 0.87])
for ax in (ax_a, ax_n):
    ax.set_facecolor('#05050f'); ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect('equal')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_a.set_xlim(-6, 6); ax_a.set_ylim(-6, 6)
ax_a.set_title("L'atome (le noyau est ici énormément grossi)", fontsize=10, color='white', pad=4)
ax_n.set_xlim(-2.2, 2.2); ax_n.set_ylim(-2.2, 2.2)
ax_n.set_title("Le noyau", fontsize=10, color='white', pad=4)
ax_t.set_facecolor('#0d0d20'); ax_t.set_xticks([]); ax_t.set_yticks([])
for sp in ax_t.spines.values(): sp.set_edgecolor('#333')
ax_t.set_xlim(0.4, 18.6); ax_t.set_ylim(4.6, 0.3)
ax_t.set_title("Tableau périodique (Z ≤ 20)", fontsize=9.5, color='white', pad=3)
for z, (per, col) in POS_TAB.items():
    ax_t.add_patch(mpl.patches.Rectangle((col - 0.45, per - 0.45), 0.9, 0.9, facecolor='#1c2833', edgecolor='#566573',
                                         lw=0.8))
    ax_t.text(col, per, ELEMENTS[z - 1][0], color='#ccc', fontsize=7, ha='center', va='center')
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
pts_e, = ax_a.plot([], [], 'o', color=C_E, ms=8, mec='white', mew=0.6, zorder=6)
pts_p, = ax_n.plot([], [], 'o', color=C_P, mec='#ff9f9f', mew=0.6, ls='none', zorder=4)
pts_nn, = ax_n.plot([], [], 'o', color=C_N, mec='#d5dbdb', mew=0.6, ls='none', zorder=4)
anim.ajouter(pts_e, pts_p, pts_nn)
c_a, c_n, c_t, c_i = (Calque(anim, a) for a in (ax_a, ax_n, ax_t, ax_i))

# ============================================================
# WIDGETS
# ============================================================

def curseur(rect, nom, a, b, v0, col):
    ax = fig.add_axes(rect); ax.set_facecolor('#0d0d20')
    s = Slider(ax, nom, a, b, valinit=v0, valstep=1, color=col)
    s.label.set_color('white'); s.valtext.set_color('white')
    anim.curseur(s)
    return s

sl_Z = curseur([0.12, 0.14, 0.22, 0.022], 'protons Z', 1, 20, 6, C_P)
sl_N = curseur([0.12, 0.10, 0.22, 0.022], 'neutrons N', 0, 22, 6, C_N)
sl_e = curseur([0.12, 0.06, 0.22, 0.022], 'électrons', 0, 22, 6, C_E)
boutons = {}
for k, (cle, txt) in enumerate([('neutre', 'Rendre neutre'), ('stable', 'Isotope courant'), ('echelle', 'Échelle réelle')]):
    axb = fig.add_axes([0.40 + 0.085 * k, 0.07, 0.08, 0.05])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8.5)
    boutons[cle] = b

etat = {'t': 0.0, 'echelle': False}

def disposer(A):
    k = np.arange(A) + 0.5
    r = np.sqrt(k / max(A, 1))
    th = k * np.pi * (3 - np.sqrt(5))
    R = 0.29 * np.sqrt(A)
    return np.column_stack([R * r * np.cos(th), R * r * np.sin(th)])

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    etat['t'] += dt
    Z, N, ne = int(sl_Z.val), int(sl_N.val), int(sl_e.val)
    A = Z + N
    t = etat['t']
    # noyau : protons et neutrons répartis
    P = disposer(A)
    rng = np.random.default_rng(Z * 100 + N)
    est_p = np.zeros(A, bool)
    est_p[rng.choice(A, Z, replace=False)] = True
    jig = 0.03 * np.sin(7 * t + np.arange(A))[:, None]
    P = P + jig
    pt_par_unite = ax_n.bbox.width / 4.4 * 72 / fig.dpi
    ms = 0.52 * pt_par_unite                       # nucléons jointifs
    pts_p.set_markersize(ms); pts_nn.set_markersize(ms)
    pts_p.set_data(P[est_p, 0], P[est_p, 1])
    pts_nn.set_data(P[~est_p, 0], P[~est_p, 1])
    # électrons : couches de rayons 2, 3,4, 4,8 (2, 8, 8, ...)
    couches = []
    reste = ne
    for cap in (2, 8, 8, 4):
        n_c = min(cap, reste)
        couches.append(n_c)
        reste -= n_c
    xs, ys = [], []
    for k, n_c in enumerate(couches):
        r = 2.0 + 1.4 * k
        for j in range(n_c):
            a = 2 * np.pi * j / max(n_c, 1) + t * (1.2 - 0.25 * k)
            xs.append(r * np.cos(a)); ys.append(r * np.sin(a))
    pts_e.set_data(xs, ys)

    c = c_a
    c.debut()
    th = np.linspace(0, 2 * np.pi, 120)
    c.polygone(np.column_stack([5.6 * np.cos(th), 5.6 * np.sin(th)]), facecolor='#3498db', alpha=0.06)
    for k, n_c in enumerate(couches):
        if n_c:
            r = 2.0 + 1.4 * k
            c.ligne(r * np.cos(th), r * np.sin(th), color='#34495e', lw=1, ls=':')
    c.ligne([0], [0], 'o', color='#f39c12', ms=14, mec='white', zorder=5)
    c.texte(0, -0.6, 'noyau', color='#f39c12', fontsize=8.5, ha='center', va='top')
    if etat['echelle']:
        c.texte(0, 5.0, "À l'échelle : si l'atome avait la taille d'un stade (100 m),", color='white', fontsize=9.5,
                ha='center', fontweight='bold')
        c.texte(0, 4.5, "le noyau serait une tête d'épingle de 1 mm au centre !", color='white', fontsize=9.5,
                ha='center', fontweight='bold')
        c.texte(0, -5.2, "atome : 10⁻¹⁰ m     noyau : 10⁻¹⁵ m     rapport : 10⁵", color='#f1c40f', fontsize=10,
                ha='center', fontweight='bold')
    c.fin()

    c = c_n
    c.debut()
    sym = ELEMENTS[Z - 1][0]
    c.texte(-2.1, 2.1, f"{A}", color='white', fontsize=11, va='top')
    c.fin()

    c = c_t
    c.debut()
    per, col = POS_TAB[Z]
    c.rectangle(col - 0.48, per - 0.48, 0.96, 0.96, facecolor='#f1c40f', alpha=0.5, edgecolor='#f1c40f', lw=2)
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    charge = Z - ne
    nom = ELEMENTS[Z - 1][1]
    if charge == 0:
        nature = f"ATOME de {nom} (neutre)"
        formule = sym
    else:
        q = ('' if abs(charge) == 1 else str(abs(charge))) + ('+' if charge > 0 else '−')
        nature = f"ION {'positif (cation)' if charge > 0 else 'négatif (anion)'} : {sym}{q.translate(SUP)}"
        formule = sym
    stable = N == ELEMENTS[Z - 1][2] or (Z == 1 and N == 0)
    lignes = [
        (f"Élément : {nom} (Z = {Z})", '#f1c40f', 12, 'bold', False),
        (r"$^{%d}_{%d}\mathrm{%s}$" % (A, Z, sym), 'white', 28, 'normal', True),
        (f"A = Z + N = {Z} + {N} = {A} nucléons", 'white', 10.5, 'normal', False),
        ("isotope le plus courant" if stable else "autre isotope (même Z, N différent)", '#2ecc71' if stable else '#e67e22',
         9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Masse", '#f1c40f', 11, 'bold', False),
        (r"$m_{atome} \approx A \times m_{nucléon} = %d \times 1{,}67\times 10^{-27}$" % A, 'white', 12, 'normal', True),
        (f"m ≈ {sci(A * M_NUC)} kg  (les électrons comptent peu)", 'white', 10, 'normal', False),
        ("", None, 0, '', False),
        ("Charge électrique", '#f1c40f', 11, 'bold', False),
        (f"{Z} protons (+e) et {ne} électrons (−e)", 'white', 10, 'normal', False),
        (f"charge totale : ({Z} − {ne}) × e = {sci(charge * E_CH) if charge else '0'} C", 'white', 10, 'normal', False),
        (nature, '#2ecc71' if charge == 0 else '#e67e22', 11, 'bold', False),
        ("", None, 0, '', False),
        ("C'est Z qui définit l'élément chimique : il fixe la place", '#aaa', 9.5, 'normal', False),
        ("de l'élément dans le tableau périodique.", '#aaa', 9.5, 'normal', False),
    ]
    y = 0.97
    for txt, col_, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.05, y, txt, transform=T, color=col_, fontsize=taille, fontweight=poids, va='top')
        y -= (0.1 if taille > 20 else 0.08) if maths else 0.045
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def basculer(cle):
    Z = int(sl_Z.val)
    if cle == 'neutre':
        sl_e.set_val(Z)
    elif cle == 'stable':
        sl_N.set_val(ELEMENTS[Z - 1][2])
    else:
        etat['echelle'] = not etat['echelle']

for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

def on_Z(v):
    # nouvel élément : atome neutre, isotope le plus courant
    sl_N.set_val(ELEMENTS[int(v) - 1][2] if v > 1 else 0)
    sl_e.set_val(int(v))

sl_Z.on_changed(on_Z)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(Z=6, N=None, e=None, echelle=False):
    if sl_Z.val != Z:
        sl_Z.set_val(Z)
    if N is not None and sl_N.val != N:
        sl_N.set_val(N)
    if e is not None and sl_e.val != e:
        sl_e.set_val(e)
    if etat['echelle'] != echelle:
        basculer('echelle')

ETAPES = [
    dict(titre="1. La constitution d'un atome",
         texte="Un atome est constitué d'un noyau, chargé positivement, autour duquel se déplacent des électrons, "
               "chargés négativement. Voici l'atome de carbone.",
         eq=r"$\mathrm{atome} = \mathrm{noyau} + \mathrm{électrons}$",
         action=lambda: regler(6, 6, 6), cible=lambda: (ax_a, 0, 0), duree=11),
    dict(titre="2. Le noyau",
         texte="Le noyau contient des protons (rouges, charge +e) et des neutrons (gris, neutres). Protons et "
               "neutrons sont les nucléons.",
         eq=r"$A = Z + N$",
         cible=lambda: (ax_n, 0, 0), duree=11),
    dict(titre="3. L'écriture conventionnelle",
         texte="On note le noyau avec le symbole de l'élément, le nombre de nucléons A en haut et le numéro "
               "atomique Z (nombre de protons) en bas.",
         eq=r"$^{A}_{Z}\mathrm{X} \qquad ^{12}_{\ 6}\mathrm{C}$",
         cible=lambda: (ax_i, 0.2, 0.86, 'axes'), duree=11),
    dict(titre="4. Un atome est neutre",
         texte="Il y a autant d'électrons que de protons : les charges se compensent.",
         eq=r"$Z \times (+e) + Z \times (-e) = 0$",
         cible=lambda: (ax_i, 0.3, 0.38, 'axes'), duree=10),
    dict(titre="5. La masse de l'atome",
         texte="Un électron est environ 2 000 fois plus léger qu'un nucléon : la masse de l'atome est presque "
               "entièrement concentrée dans le noyau.",
         eq=r"$m_{atome} \approx A \times m_{nucléon} = 12 \times 1{,}67\times 10^{-27} = 2{,}0\times 10^{-26}\ \mathrm{kg}$",
         cible=lambda: (ax_i, 0.4, 0.58, 'axes'), duree=12),
    dict(titre="6. Un noyau minuscule",
         texte="Le noyau est environ 100 000 fois plus petit que l'atome : l'atome est essentiellement constitué "
               "de vide. C'est une structure lacunaire.",
         eq=r"$\dfrac{r_{atome}}{r_{noyau}} \approx \dfrac{10^{-10}\ \mathrm{m}}{10^{-15}\ \mathrm{m}} = 10^{5}$",
         action=lambda: regler(6, echelle=True), cible=lambda: (ax_a, 0, 4.8), duree=13),
    dict(titre="7. Le sodium",
         texte="Le sodium a 11 protons : c'est Z qui définit l'élément et sa place dans le tableau périodique.",
         eq=r"$^{23}_{11}\mathrm{Na} \qquad N = 23 - 11 = 12$",
         action=lambda: regler(11), cible=lambda: (ax_t, POS_TAB[11][1], POS_TAB[11][0]), duree=11),
    dict(titre="8. Un ion positif",
         texte="En perdant un électron, l'atome de sodium devient l'ion sodium Na⁺ : il porte une charge positive.",
         eq=r"$\mathrm{Na} \rightarrow \mathrm{Na^+} + e^-$",
         action=lambda: regler(11, e=10), cible=lambda: (ax_i, 0.4, 0.33, 'axes'), duree=11),
    dict(titre="9. Un ion négatif",
         texte="En gagnant un électron, l'atome de chlore devient l'ion chlorure Cl⁻.",
         eq=r"$\mathrm{Cl} + e^- \rightarrow \mathrm{Cl^-}$",
         action=lambda: regler(17, e=18), cible=lambda: (ax_a, 5.0, 0), duree=11),
    dict(titre="10. Les isotopes",
         texte="Le carbone 14 a 6 protons et 8 neutrons : c'est toujours du carbone (même Z) mais un autre isotope.",
         eq=r"$^{12}_{\ 6}\mathrm{C}\ \mathrm{et}\ ^{14}_{\ 6}\mathrm{C} : \mathrm{isotopes}$",
         action=lambda: regler(6, N=8, e=6), cible=lambda: (ax_n, 0, 0), duree=11),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Construisez l'atome de sodium ²³₁₁Na. Combien de neutrons ?
# 2. Ajoutez un neutron au carbone : est-ce toujours du carbone ?
# 3. Retirez un électron au sodium : quel ion obtenez-vous ?
# 4. Ajoutez un électron au chlore : quel ion ?
# 5. Calculez la masse d'un atome de carbone 12.
