# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Modéliser une action mécanique — forces et principe d'inertie
# Niveau : Seconde (C4 : modéliser une action mécanique)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Une action mécanique est modélisée par une FORCE : un vecteur avec un
# point d'application, une direction, un sens et une valeur (en newtons).
#   - poids : P = m × g   (vertical, vers le bas ; g dépend de l'astre)
#   - réaction d'un support : perpendiculaire au support s'il n'y a pas
#     de frottement
#   - interaction gravitationnelle : F = G × m_A × m_B / d²
#   - principe des actions réciproques : F_A/B = −F_B/A
#   - principe d'inertie : si les forces se compensent, le système est
#     immobile ou en mouvement rectiligne uniforme (et réciproquement).
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

CAS = ['Livre posé sur une table', 'Lampe suspendue', 'Palet sur la glace', 'Pomme qui tombe',
       'Terre et Lune']
ASTRES = {'Terre': 9.81, 'Lune': 1.62, 'Mars': 3.71, 'Jupiter': 24.8}
G_UNIV = 6.67e-11
M_T, M_L = 5.97e24, 7.35e22
C_P, C_R, C_T, C_F = '#e74c3c', '#2ecc71', '#f1c40f', '#3498db'

def fmt(v, n=1):
    return f"{v:.{n}f}".replace('.', ',')

def sci(v):
    e = int(np.floor(np.log10(abs(v))))
    return f"{v / 10**e:.2f}".replace('.', ',') + " × 10" + str(e).translate(str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹'))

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
titre = fig.suptitle("Modéliser une action mécanique : forces et principe d'inertie", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.03, 0.24, 0.62, 0.68])
ax_i = fig.add_axes([0.68, 0.05, 0.31, 0.87])
ax_s.set_facecolor('#080818'); ax_s.set_xticks([]); ax_s.set_yticks([])
for sp in ax_s.spines.values(): sp.set_edgecolor('#333')
ax_s.set_xlim(0, 16); ax_s.set_ylim(0, 10); ax_s.set_aspect('equal')
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
c_s, c_i = Calque(anim, ax_s), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def radio_(rect, noms, actif, titre_):
    a = fig.add_axes(rect); a.set_facecolor('#0d0d20')
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_title(titre_, fontsize=8.5, color='white', pad=2)
    r = sans_blit(RadioButtons, a, noms, active=actif, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(8.5)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio = radio_([0.03, 0.03, 0.16, 0.16], CAS, 0, 'situation')
radio_a = radio_([0.20, 0.03, 0.08, 0.16], list(ASTRES), 0, 'astre')
a1 = fig.add_axes([0.35, 0.15, 0.20, 0.022]); a1.set_facecolor('#0d0d20')
sl_m = Slider(a1, 'masse m (kg)', 0.1, 5, valinit=1.0, valstep=0.1, color=C_P)
a2 = fig.add_axes([0.35, 0.10, 0.20, 0.022]); a2.set_facecolor('#0d0d20')
sl_d = Slider(a2, 'distance Terre-Lune (×10⁸ m)', 1, 8, valinit=3.84, valstep=0.01, color=C_F)
for s in (sl_m, sl_d):
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(8.5)
    anim.curseur(s)
boutons = {}
for k, (cle, txt) in enumerate([('frott', 'Frottements : non'), ('lancer', 'Relancer')]):
    axb = fig.add_axes([0.35 + 0.105 * k, 0.03, 0.10, 0.045])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8.5)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'cas': CAS[0], 'astre': 'Terre', 'frott': False, 't': 0.0, 'x': 2.0, 'v': 3.0, 'y': 8.5, 'vy': 0.0}

def relancer(event=None):
    etat.update(t=0.0, x=2.0, v=3.0, y=8.5, vy=0.0)

ECH = 0.25                      # longueur de flèche (unités du dessin) pour 1 N

def force(c, x, y, fx, fy, col, nom, val, decal=(0.25, 0.0)):
    c.fleche(x, y, x + fx, y + fy, color=col, lw=3, taille=16, zorder=7)
    c.ligne([x], [y], 'o', color='white', ms=5, zorder=8)
    c.texte(x + fx + decal[0], y + fy + decal[1], f"{nom} = {val}", color=col, fontsize=10.5,
            fontweight='bold', va='center', zorder=8)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    cas = etat['cas']
    g = ASTRES[etat['astre']]
    m = sl_m.val
    P = m * g
    etat['t'] += dt
    c = c_s
    c.debut()
    lp = P * ECH
    resume = ''
    if cas == CAS[0]:
        c.rectangle(3, 2.5, 10, 0.4, facecolor='#8e6e53', edgecolor='#c9a37b', lw=1)
        c.rectangle(3.5, 0, 0.4, 2.5, facecolor='#6e5440'); c.rectangle(12.1, 0, 0.4, 2.5, facecolor='#6e5440')
        c.rectangle(7, 2.9, 2.0, 0.6, facecolor='#2471a3', edgecolor='white', lw=1)
        force(c, 8.0, 3.2, 0, -lp, C_P, 'P', f"{fmt(P)} N")
        force(c, 8.0, 3.2, 0, lp, C_R, 'R', f"{fmt(P)} N")
        resume = 'immobile : P et R se compensent'
    elif cas == CAS[1]:
        c.ligne([8, 8], [9.8, 6.5], color='#bbb', lw=2)
        c.rectangle(6, 9.8, 4, 0.2, facecolor='#566573')
        c.polygone([[7.2, 6.5], [8.8, 6.5], [9.2, 5.5], [6.8, 5.5]], facecolor='#f4d03f', edgecolor='white', lw=1)
        force(c, 8.0, 6.0, 0, -lp, C_P, 'P', f"{fmt(P)} N")
        force(c, 8.0, 6.0, 0, lp, C_T, 'T', f"{fmt(P)} N", decal=(0.3, -0.3))
        resume = 'immobile : P et T (tension du fil) se compensent'
    elif cas == CAS[2]:
        f = 0.6 if etat['frott'] else 0.0
        etat['v'] = max(etat['v'] - f * dt, 0.0)
        etat['x'] += etat['v'] * dt
        if etat['x'] > 14.5:
            relancer()
        c.rectangle(0.2, 2.0, 15.6, 0.5, facecolor='#d6eaf8', alpha=0.8)
        x = etat['x']
        c.rectangle(x - 0.6, 2.5, 1.2, 0.35, facecolor='#212f3d', edgecolor='white', lw=1)
        force(c, x, 2.7, 0, -lp, C_P, 'P', f"{fmt(P)} N")
        force(c, x, 2.7, 0, lp, C_R, 'R', f"{fmt(P)} N", decal=(0.3, 0.2))
        if etat['frott'] and etat['v'] > 0:
            force(c, x - 0.6, 2.7, -1.2, 0, C_F, 'f', 'frottements', decal=(-0.6, 0.5))
        if etat['v'] > 0.05:
            c.fleche(x, 4.5, x + etat['v'] * 0.8, 4.5, color='white', lw=1.5, taille=10)
        c.texte(x, 4.9, f"v = {fmt(etat['v'])} m/s", color='white', fontsize=9.5, ha='center')
        resume = ("forces compensées : mouvement rectiligne UNIFORME" if not etat['frott'] else
                  "frottements non compensés : le palet ralentit" if etat['v'] > 0 else "le palet s'est arrêté")
    elif cas == CAS[3]:
        etat['vy'] -= g * dt * 0.15
        etat['y'] += etat['vy'] * dt
        if etat['y'] < 1.0:
            relancer()
        c.rectangle(0.2, 0.2, 15.6, 0.5, facecolor='#1e8449')
        c.ligne([5.0], [etat['y']], 'o', color='#e74c3c', ms=22, mec='white', zorder=6)
        force(c, 5.0, etat['y'], 0, -lp, C_P, 'P', f"{fmt(P)} N")
        resume = "une seule force, non compensée : la chute s'accélère"
        c.texte(9, 5, "les frottements de l'air\nsont négligés", color='#888', fontsize=9, ha='center')
    else:
        d = sl_d.val * 1e8
        F = G_UNIV * M_T * M_L / d**2
        xT, xL = 3.0, 3.0 + 10.0 * sl_d.val / 8
        c.ligne([xT], [5], 'o', color='#2e86c1', ms=55, mec='#85c1e9', zorder=5)
        c.ligne([xL], [5], 'o', color='#bdc3c7', ms=18, mec='white', zorder=5)
        c.texte(xT, 3.4, 'Terre', color='#85c1e9', fontsize=10, ha='center')
        c.texte(xL, 4.0, 'Lune', color='#ddd', fontsize=10, ha='center')
        L = min(F / 2e20 * 1.2, 4.0)
        c.fleche(xL, 5, xL - L, 5, color=C_F, lw=3, taille=16, zorder=7)
        c.fleche(xT, 5, xT + L, 5, color=C_T, lw=3, taille=16, zorder=7)
        c.texte(xL - L / 2, 5.5, 'F_T/L', color=C_F, fontsize=10.5, ha='center', fontweight='bold')
        c.texte(xT + L / 2, 4.3, 'F_L/T', color=C_T, fontsize=10.5, ha='center', fontweight='bold')
        c.ligne([xT, xL], [6.6, 6.6], color='#777', lw=1)
        c.texte((xT + xL) / 2, 6.8, f"d = {fmt(sl_d.val, 2)} × 10⁸ m", color='#aaa', fontsize=9, ha='center')
        resume = "actions réciproques : même valeur, sens opposés"
    c.texte(8, 9.6, resume, color='white', fontsize=11, ha='center', va='top', fontweight='bold')
    if cas != CAS[4]:
        yb = 9.0 if cas == CAS[3] else 0.4
        c.ligne([14.0, 15.0], [yb, yb], color='#aaa', lw=3)
        c.texte(14.5, yb + 0.25, 'échelle : 4 N', color='#aaa', fontsize=8.5, ha='center')
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    lignes = [
        ("Modéliser une action par une force", '#f1c40f', 11, 'bold', False),
        ("point d'application, direction, sens, valeur (N)", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Le poids", C_P, 11, 'bold', False),
        (r"$P = m \times g = %s \times %s = %s\ \mathrm{N}$" % (fmt(m), fmt(g, 2), fmt(P, 2)), 'white', 13,
         'normal', True),
        (f"sur {etat['astre']} : g = {fmt(g, 2)} N/kg", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
    ]
    if cas == CAS[4]:
        d = sl_d.val * 1e8
        F = G_UNIV * M_T * M_L / d**2
        lignes += [
            ("Interaction gravitationnelle", C_F, 11, 'bold', False),
            (r"$F = G \times \dfrac{m_T \times m_L}{d^2}$", 'white', 14, 'normal', True),
            (f"F = {sci(F)} N", 'white', 11, 'bold', False),
            ("Si la distance double, la force est divisée par 4.", '#ccc', 9.5, 'normal', False),
            ("", None, 0, '', False),
            ("Principe des actions réciproques", C_T, 11, 'bold', False),
            (r"$\vec{F}_{T/L} = -\vec{F}_{L/T}$", 'white', 14, 'normal', True),
        ]
    else:
        lignes += [
            ("Principe d'inertie", C_R, 11, 'bold', False),
            ("Si les forces qui s'exercent sur un système se compensent,", '#ccc', 9.5, 'normal', False),
            ("il est immobile ou en mouvement rectiligne uniforme.", '#ccc', 9.5, 'normal', False),
            (r"$\sum \vec{F} = \vec{0} \;\Leftrightarrow\; \mathrm{immobile\ ou\ rectiligne\ uniforme}$", 'white',
             12, 'normal', True),
            ("Sinon, la vitesse varie (valeur ou direction).", '#ccc', 9.5, 'normal', False),
        ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.09 if maths else 0.048
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_cas(label):
    etat['cas'] = label
    relancer()

def on_astre(label):
    etat['astre'] = label

def basculer(cle):
    if cle == 'lancer':
        relancer()
    else:
        etat['frott'] = not etat['frott']
        boutons['frott'].label.set_text('Frottements : ' + ('oui' if etat['frott'] else 'non'))

radio.on_clicked(on_cas)
radio_a.on_clicked(on_astre)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(k=0, astre=0, m=1.0, frott=False, d=3.84):
    radio.set_active(k)
    radio_a.set_active(astre)
    on_cas(CAS[k])
    for s, v in ((sl_m, m), (sl_d, d)):
        if s.val != v:
            s.set_val(v)
    if etat['frott'] != frott:
        basculer('frott')

ETAPES = [
    dict(titre="1. Modéliser une action par une force",
         texte="Une action mécanique est modélisée par une force, représentée par un vecteur : point "
               "d'application, direction, sens et valeur (en newtons, N). Ici le livre posé sur la table.",
         eq=r"$\vec{F}\ :\ \mathrm{point,\ direction,\ sens,\ valeur\ (N)}$",
         action=lambda: regler(0), cible=lambda: (ax_s, 8.0, 3.2), duree=12),
    dict(titre="2. Le poids",
         texte="La Terre attire le livre : c'est son poids, vertical, vers le bas, appliqué au centre du livre. "
               "Sa valeur est proportionnelle à la masse.",
         eq=r"$P = m \times g = 1{,}0 \times 9{,}81 = 9{,}8\ \mathrm{N}$",
         cible=lambda: (ax_s, 8.0, 0.9), duree=11),
    dict(titre="3. Le poids dépend de l'astre",
         texte="Sur la Lune, l'intensité de la pesanteur est 6 fois plus faible : le même livre pèse 1,6 N. Sa "
               "masse, elle, ne change pas.",
         eq=r"$P_{Lune} = 1{,}0 \times 1{,}62 = 1{,}6\ \mathrm{N}$",
         action=lambda: regler(0, astre=1), cible=lambda: (ax_i, 0.4, 0.75, 'axes'), duree=12),
    dict(titre="4. La réaction du support",
         texte="La table empêche le livre de tomber : elle exerce une force verticale vers le haut, la réaction R. "
               "Elle compense exactement le poids.",
         eq=r"$\vec{P} + \vec{R} = \vec{0}$",
         action=lambda: regler(0), cible=lambda: (ax_s, 8.0, 5.6), duree=11),
    dict(titre="5. Le principe d'inertie",
         texte="Sur la glace sans frottement, le poids et la réaction se compensent : le palet garde la même "
               "vitesse, en ligne droite. Il est en mouvement rectiligne uniforme.",
         eq=r"$\sum \vec{F} = \vec{0} \;\Leftrightarrow\; \mathrm{immobile\ ou\ rectiligne\ uniforme}$",
         action=lambda: regler(2), cible=lambda: (ax_s, etat['x'], 2.7), duree=13),
    dict(titre="6. Des forces non compensées",
         texte="Avec des frottements, les forces ne se compensent plus : la vitesse du palet diminue jusqu'à "
               "l'arrêt.",
         eq=r"$\sum \vec{F} \neq \vec{0} \;\Rightarrow\; \mathrm{la\ vitesse\ varie}$",
         action=lambda: regler(2, frott=True), cible=lambda: (ax_s, etat['x'], 2.7), duree=13),
    dict(titre="7. La chute",
         texte="La pomme qui tombe n'est soumise qu'à son poids (frottements de l'air négligés) : la force n'est "
               "pas compensée, la vitesse augmente.",
         eq=r"$\vec{P}\ \mathrm{seule} \;\Rightarrow\; \mathrm{chute\ accélérée}$",
         action=lambda: regler(3), cible=lambda: (ax_s, 5.0, etat['y']), duree=11),
    dict(titre="8. L'interaction gravitationnelle",
         texte="La Terre et la Lune s'attirent mutuellement. La force est proportionnelle aux masses et "
               "inversement proportionnelle au carré de la distance.",
         eq=r"$F = G \times \dfrac{m_T \times m_L}{d^2} = 1{,}98 \times 10^{20}\ \mathrm{N}$",
         action=lambda: regler(4), cible=lambda: (ax_i, 0.4, 0.65, 'axes'), duree=13),
    dict(titre="9. Les actions réciproques",
         texte="La Lune attire la Terre avec une force de même valeur que celle avec laquelle la Terre attire la "
               "Lune : même direction, sens opposés.",
         eq=r"$\vec{F}_{T/L} = -\vec{F}_{L/T}$",
         cible=lambda: (ax_s, 6.0, 5.0), duree=11),
    dict(titre="10. Influence de la distance",
         texte="Si l'on double la distance Terre-Lune, la force est divisée par 4.",
         eq=r"$d \times 2 \;\Rightarrow\; F \div 4$",
         action=lambda: regler(4, d=7.68), cible=lambda: (ax_i, 0.4, 0.6, 'axes'), duree=11),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Calculez le poids d'une masse de 1 kg sur la Terre, puis sur la Lune.
# 2. Le livre est immobile : que peut-on dire des forces qui s'exercent sur lui ?
# 3. Palet sans frottement : comment est son mouvement ? Et avec frottements ?
# 4. Pomme : pourquoi sa vitesse augmente-t-elle ?
# 5. Terre-Lune : quelle force est la plus grande, F_T/L ou F_L/T ?
