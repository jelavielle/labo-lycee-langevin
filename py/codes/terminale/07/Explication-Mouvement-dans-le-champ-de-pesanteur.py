# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Mouvement dans un champ de pesanteur uniforme
# Niveau : Terminale spécialité (chapitre 7 : mouvement dans un champ uniforme)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Démarche du cours, frottements de l'air négligés :
#   1. 2e loi de Newton : m a = m g   donc   a = g  (a_x = 0 ; a_z = −g)
#   2. primitives        : v_x = v0 cos α        v_z = −g t + v0 sin α
#   3. primitives        : x = v0 cos α · t      z = −½ g t² + v0 sin α · t + h0
#   4. on élimine t      : z(x) = −g x² / (2 v0² cos² α) + tan α · x + h0
#                          → la trajectoire est une PARABOLE
#   5. énergie           : Em = Ec + Epp se conserve
#
# Situations : la balle du cours (α = 60°, v0 = 10 m/s), le service au
# tennis (exercice du cours), un lancer franc au basket, un saut en longueur.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

G = 9.81
SITUATIONS = {   # v0 (m/s), α (°), h0 (m), masse (kg), objet
    'Balle du cours': dict(v0=10.0, a=60, h0=0.0, m=0.100, objet=None),
    'Service au tennis': dict(v0=20.0, a=0, h0=2.5, m=0.058,
                              objet=dict(type='filet', x=12.0, h=0.90, fin=18.4)),
    'Lancer franc (basket)': dict(v0=7.5, a=52, h0=2.0, m=0.62,
                                  objet=dict(type='panier', x=4.6, h=3.05)),
    'Saut en longueur': dict(v0=9.5, a=20, h0=1.0, m=70.0, objet=None),
}
C_X, C_Z, C_V, C_G = '#3498db', '#e74c3c', '#2ecc71', '#f1c40f'

def num(v, n=2):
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
titre = fig.suptitle("Mouvement dans un champ de pesanteur uniforme (sans frottements)",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.05, 0.47, 0.57, 0.45])
ax_v = fig.add_axes([0.05, 0.24, 0.40, 0.17])
ax_e = fig.add_axes([0.50, 0.24, 0.12, 0.17])
ax_i = fig.add_axes([0.65, 0.05, 0.34, 0.87])

for ax in (ax_s, ax_v, ax_e):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_s.set_xlabel("x (m)", fontsize=9, color='#aaa', labelpad=1)
ax_s.set_ylabel("z (m)", fontsize=9, color='#aaa')
ax_s.grid(True, alpha=0.15, color='#444')
ax_v.set_xlabel("t (s)", fontsize=9, color='#aaa', labelpad=1)
ax_v.set_ylabel("vitesse (m/s)", fontsize=9, color='#aaa')
ax_v.grid(True, alpha=0.15, color='#444')
ax_v.axhline(0, color='#555', lw=0.8)
ax_e.set_title("Énergies (J)", fontsize=9, color='white', pad=3)
ax_e.set_xticks([0, 1, 2]); ax_e.set_xticklabels(['Ec', 'Epp', 'Em'])
ax_e.set_xlim(-0.6, 2.6)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)

traj_th, = ax_s.plot([], [], color='#666', lw=1, ls='--', zorder=1)
traj, = ax_s.plot([], [], color='white', lw=1.8, zorder=3)
balle, = ax_s.plot([], [], 'o', color='#f39c12', ms=11, mec='white', zorder=7)
cvx, = ax_v.plot([], [], color=C_X, lw=2, label='$v_x$')
cvz, = ax_v.plot([], [], color=C_Z, lw=2, label='$v_z$')
ax_v.legend(fontsize=8, loc='upper right', facecolor='#0d0d20', labelcolor='white', edgecolor='#333')
anim.ajouter(traj, balle, cvx, cvz)
c_s, c_v, c_e, c_i = (Calque(anim, a) for a in (ax_s, ax_v, ax_e, ax_i))

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.05, 0.03, 0.15, 0.15])
ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(SITUATIONS), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
axs = [fig.add_axes([0.27, y, 0.21, 0.022]) for y in (0.14, 0.095, 0.05)]
for a in axs:
    a.set_facecolor('#0d0d20')
sl_v0 = Slider(axs[0], 'v0 (m/s)', 1, 25, valinit=10, valstep=0.1, color=C_V)
sl_a = Slider(axs[1], 'α (°)', -30, 90, valinit=60, valstep=1, color=C_G)
sl_h0 = Slider(axs[2], 'h0 (m)', 0, 5, valinit=0, valstep=0.05, color=C_X)
for sl in (sl_v0, sl_a, sl_h0):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)
boutons = {}
for k, (cle, txt) in enumerate([('rejouer', 'Rejouer'), ('pause', 'Pause'),
                                ('ralenti', 'Ralenti : non')]):
    axb = fig.add_axes([0.52, 0.125 - 0.045 * k, 0.10, 0.038])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(9)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'sit': 'Balle du cours', 't': 0.0, 'pause': False, 'ralenti': False, 'attente': 0.0}

# ============================================================
# PHYSIQUE (équations horaires exactes)
# ============================================================

def param():
    al = np.radians(sl_a.val)
    return sl_v0.val, al, sl_h0.val

def horaire(t):
    v0, al, h0 = param()
    t = np.asarray(t, float)
    x = v0 * np.cos(al) * t
    z = -0.5 * G * t**2 + v0 * np.sin(al) * t + h0
    vx = v0 * np.cos(al) + 0 * t
    vz = -G * t + v0 * np.sin(al)
    return x, z, vx, vz

def duree_vol():
    v0, al, h0 = param()
    vz0 = v0 * np.sin(al)
    tf = (vz0 + np.sqrt(vz0**2 + 2 * G * h0)) / G
    ob = SITUATIONS[etat['sit']]['objet']
    vx0 = v0 * np.cos(al)
    if ob and ob['type'] == 'panier' and vx0 > 0.01:
        d = vz0**2 - 2 * G * (ob['h'] - h0)          # passage à la hauteur du panier
        if d >= 0:
            t_d = (vz0 + np.sqrt(d)) / G             # en descendant
            if abs(vx0 * t_d - ob['x']) < 0.23:
                return t_d                           # la balle tombe dans le panier
        tb = (ob['x'] + 0.38) / vx0                  # la balle touche la planche
        zb = -0.5 * G * tb**2 + vz0 * tb + h0
        if tb < tf and ob['h'] - 0.1 <= zb <= ob['h'] + 1.0:
            return tb
    return tf

def reglages():
    S = SITUATIONS[etat['sit']]
    tf = duree_vol()
    ts = np.linspace(0, tf, 300)
    x, z, _, _ = horaire(ts)
    traj_th.set_data(x, z)
    xmax = max(x.max(), 1.0)
    zmax = max(z.max(), 0.5)
    ob = S['objet']
    if ob:
        xmax = max(xmax, ob.get('fin', ob['x'] + 1))
        zmax = max(zmax, ob['h'] + 0.6)
    ax_s.set_xlim(-0.03 * xmax, 1.08 * xmax)
    ax_s.set_ylim(-0.05 * zmax, 1.3 * zmax)
    v0, al, h0 = param()
    ax_v.set_xlim(0, max(tf, 0.1))
    vm = max(v0, abs(v0 * np.sin(al) - G * tf)) * 1.15
    ax_v.set_ylim(-vm, vm)
    em = 0.5 * S['m'] * v0**2 + S['m'] * G * h0
    ax_e.set_ylim(0, em * 1.15)
    anim.tout_redessiner()

def choisir(nom):
    etat['sit'] = nom
    S = SITUATIONS[nom]
    for sl, v in ((sl_v0, S['v0']), (sl_a, S['a']), (sl_h0, S['h0'])):
        sl.eventson = False
        sl.set_val(v)
        sl.eventson = True
    rejouer()

def rejouer(event=None):
    etat['t'] = 0.0
    etat['attente'] = 0.0
    reglages()

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    S = SITUATIONS[etat['sit']]
    tf = duree_vol()
    if not etat['pause']:
        if etat['t'] < tf:
            etat['t'] = min(etat['t'] + dt * (0.25 if etat['ralenti'] else 1.0), tf)
        else:
            etat['attente'] += dt
            if etat['attente'] > 2.0:
                etat['t'], etat['attente'] = 0.0, 0.0
    t = etat['t']
    v0, al, h0 = param()
    ts = np.linspace(0, t, max(2, int(200 * t / max(tf, 1e-6)) + 2))
    X, Z, VX, VZ = horaire(ts)
    x, z, vx, vz = (float(q) for q in horaire(t))
    traj.set_data(X, Z)
    balle.set_data([x], [z])
    cvx.set_data(ts, VX)
    cvz.set_data(ts, VZ)

    # --- Scène : sol, objet, chronophotographie, vecteurs
    c = c_s
    c.debut()
    x0, x1 = ax_s.get_xlim()
    z0, z1 = ax_s.get_ylim()
    c.rectangle(x0, z0, x1 - x0, -z0, facecolor='#1e3d2f', zorder=0)
    ob = S['objet']
    if ob and ob['type'] == 'filet':
        c.ligne([ob['x'], ob['x']], [0, ob['h']], color='white', lw=3, zorder=4)
        c.ligne([ob['fin'], ob['fin']], [0, 0.15 * (z1 - z0)], color='white', lw=1, ls='--')
        c.texte(ob['x'], ob['h'] + 0.08, 'filet', color='white', fontsize=8.5, ha='center')
        c.texte(ob['fin'], 0.16 * (z1 - z0), 'limite\ndu service', color='#aaa', fontsize=8,
                ha='center')
    elif ob and ob['type'] == 'panier':
        c.ligne([ob['x'] - 0.23, ob['x'] + 0.23], [ob['h'], ob['h']], color='#e67e22', lw=3,
                zorder=4)
        c.ligne([ob['x'] + 0.38, ob['x'] + 0.38], [ob['h'] - 0.1, ob['h'] + 1.0], color='white',
                lw=4, zorder=4)
        c.texte(ob['x'], ob['h'] - 0.35, 'panier (3,05 m)', color='#e67e22', fontsize=8.5,
                ha='center')
    for k in range(int(t / 0.1) + 1):                    # une position toutes les 0,1 s
        xk, zk, _, _ = horaire(k * 0.1)
        c.ligne([float(xk)], [float(zk)], 'o', color='#f39c12', ms=4, alpha=0.6, zorder=2)
    tv = 0.12 * (x1 - x0) / max(v0, 1)                   # « durée » des flèches vitesse
    c.fleche(x, z, x + vx * tv, z + vz * tv, color=C_V, lw=2.4, taille=14, zorder=8)
    c.fleche(x, z, x + vx * tv, z, color=C_X, lw=1.5, taille=10, ls='--', zorder=8)
    c.fleche(x, z, x, z + vz * tv, color=C_Z, lw=1.5, taille=10, ls='--', zorder=8)
    lg = 0.13 * (z1 - z0)
    c.fleche(x, z, x, z - lg, color=C_G, lw=2, taille=12, zorder=8)
    c.texte(x + 0.01 * (x1 - x0), z - lg, ' a = g', color=C_G, fontsize=9, va='top', zorder=8,
            clip_on=True)
    c.texte(x + vx * tv, z + vz * tv, '  v', color=C_V, fontsize=10, fontweight='bold', zorder=8,
            clip_on=True)
    # sommet S
    if v0 * np.sin(al) > 0:
        tS = v0 * np.sin(al) / G
        xS, zS, _, _ = horaire(tS)
        c.ligne([float(xS)], [float(zS)], 'x', color='#bbb', ms=8, mew=2, zorder=5)
        c.texte(float(xS), float(zS) + 0.05 * (z1 - z0), 'S', color='#bbb', fontsize=9,
                ha='center')
    c.fin()

    # --- Énergies
    m = S['m']
    Ec, Ep = 0.5 * m * (vx**2 + vz**2), m * G * z
    c = c_e
    c.debut()
    for k, (val, col) in enumerate(((Ec, C_V), (Ep, C_X), (Ec + Ep, C_G))):
        c.rectangle(k - 0.35, 0, 0.7, val, facecolor=col, alpha=0.85)
    c.fin()
    c_v.debut()
    c_v.vligne(t, color='white', lw=0.8, alpha=0.5)
    c_v.fin()

    # --- Panneau : la démarche du cours avec les valeurs
    c = c_i
    c.debut()
    T = ax_i.transAxes
    ca, sa = np.cos(al), np.sin(al)
    A = G / (2 * v0**2 * ca**2) if abs(ca) > 1e-6 else np.inf
    zS = h0 + (v0 * sa)**2 / (2 * G) if sa > 0 else h0
    vz0 = v0 * sa
    xP = v0 * ca * (vz0 + np.sqrt(vz0**2 + 2 * G * h0)) / G     # portée : retour au sol
    lignes = [
        ("1. Deuxième loi de Newton (référentiel terrestre galiléen)", C_G, 10, 'bold', False),
        (r"$m\,\vec a = m\,\vec g \;\Rightarrow\; \vec a = \vec g \qquad a_x = 0 \quad a_z = -g$",
         'white', 13, 'normal', True),
        ("2. Primitives : vitesse (v0 et α à t = 0)", C_G, 10, 'bold', False),
        (r"$v_x = v_0\cos\alpha = %s \qquad v_z = -g\,t + v_0\sin\alpha = -9{,}81\,t %+.2f$"
         % (num(v0 * ca), v0 * sa), 'white', 12.5, 'normal', True),
        ("3. Primitives : position (départ en x = 0, z = h0)", C_G, 10, 'bold', False),
        (r"$x = %s\,t \qquad z = -4{,}905\,t^2 %+.2f\,t + %s$" % (num(v0 * ca), v0 * sa, num(h0)),
         'white', 12.5, 'normal', True),
        ("4. Équation de la trajectoire (on élimine t) : une parabole", C_G, 10, 'bold', False),
        ((r"$z(x) = -\dfrac{g}{2v_0^2\cos^2\alpha}x^2 + \tan\alpha\, x + h_0 = -%s\,x^2 %+.3f\,x + %s$"
          % (num(A, 3), np.tan(al), num(h0))) if np.isfinite(A) else
         r"$\alpha = 90°$ : mouvement vertical", 'white', 11.5, 'normal', True),
        ("", None, 0, '', False),
        (f"flèche (sommet S) : {num(zS)} m     portée : {num(xP)} m     durée : {num(tf)} s",
         'white', 10, 'bold', False),
        (f"à t = {num(t)} s :  x = {num(x)} m   z = {num(max(z, 0.0))} m   v = {num(np.hypot(vx, vz))} m/s",
         '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("5. Énergie mécanique (pas de frottements) : elle se conserve", C_G, 10, 'bold', False),
        (r"$E_m = \dfrac{1}{2}m v^2 + m g z = %s\ \mathrm{J} = \mathrm{constante}$" % num(Ec + Ep),
         'white', 12.5, 'normal', True),
    ]
    if ob and ob['type'] == 'filet':
        zf = float(horaire(ob['x'] / (v0 * ca))[1]) if ca > 0.01 else -1
        ok = zf > ob['h']
        lignes.append((f"Au filet (x = 12 m) : z = {num(zf)} m  →  " +
                       ("la balle passe ✔" if ok else "filet ! ✘"), '#2ecc71' if ok else '#e74c3c',
                       10.5, 'bold', False))
        lignes.append((f"Point de chute : x = {num(xP)} m  →  " +
                       ("service bon ✔" if ok and xP <= ob['fin'] else "faute ✘"),
                       '#2ecc71' if ok and xP <= ob['fin'] else '#e74c3c', 10.5, 'bold', False))
    elif ob and ob['type'] == 'panier':
        if ca > 0.01:
            tp = ob['x'] / (v0 * ca)
            zp, vzp = float(horaire(tp)[1]), float(horaire(tp)[3])
            ok = abs(zp - ob['h']) < 0.12 and vzp < 0
            lignes.append((f"Au panier (x = 4,6 m) : z = {num(zp)} m  →  " +
                           ("PANIER ✔" if ok else "raté ✘"), '#2ecc71' if ok else '#e74c3c', 10.5,
                           'bold', False))
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.015
            continue
        c.texte(0.03, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.07 if maths else 0.042
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def basculer(cle):
    if cle == 'rejouer':
        rejouer()
    elif cle == 'pause':
        etat['pause'] = not etat['pause']
        boutons['pause'].label.set_text('Reprendre' if etat['pause'] else 'Pause')
    else:
        etat['ralenti'] = not etat['ralenti']
        boutons['ralenti'].label.set_text('Ralenti : ' + ('oui' if etat['ralenti'] else 'non'))

radio.on_clicked(choisir)
for sl in (sl_v0, sl_a, sl_h0):
    sl.on_changed(lambda v: rejouer())
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

choisir(etat['sit'])
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(SITUATIONS)

def regler(k, **val):
    if etat['sit'] != NOMS[k]:
        radio.set_active(k)
    for nom, sl in (('v0', sl_v0), ('a', sl_a), ('h0', sl_h0)):
        v = val.get(nom, SITUATIONS[NOMS[k]][nom])
        if sl.val != v:
            sl.set_val(v)
    rejouer()
    if etat['pause']:
        basculer('pause')

def balle_():
    x, z, _, _ = horaire(etat['t'])
    return ax_s, float(x), float(z)

def sommet():
    v0, al, h0 = param()
    tS = max(v0 * np.sin(al) / G, 0)
    x, z, _, _ = horaire(tS)
    return ax_s, float(x), float(z)

ETAPES = [
    dict(titre="1. Le système et les forces",
         texte="On étudie une balle de 100 g lancée à 10 m/s avec un angle de 60°, dans le référentiel terrestre "
               "supposé galiléen. Les frottements de l'air sont négligés : la balle n'est soumise qu'à son poids.",
         eq=r"$\vec P = m\,\vec g$",
         action=lambda: regler(0), cible=balle_, duree=11),
    dict(titre="2. La deuxième loi de Newton",
         texte="La somme des forces est égale à m a : ici m a = m g, donc a = g. L'accélération est constante, "
               "verticale, vers le bas (flèche jaune), quelle que soit la position de la balle.",
         eq=r"$\Sigma\vec F = m\,\vec a \;\Rightarrow\; \vec a = \vec g \qquad a_x = 0 \qquad a_z = -g$",
         cible=lambda: (ax_i, 0.3, 0.9, 'axes'), duree=12),
    dict(titre="3. Première primitive : la vitesse",
         texte="La vitesse est une primitive de l'accélération ; les constantes sont fixées par la vitesse "
               "initiale. v_x reste constante (droite horizontale), v_z diminue linéairement avec une pente −g.",
         eq=r"$v_x = v_0\cos\alpha \qquad v_z = -g\,t + v_0\sin\alpha$",
         action=lambda: regler(0), cible=lambda: (ax_v, 0.5, 0.75, 'axes'), duree=13),
    dict(titre="4. Deuxième primitive : la position",
         texte="La position est une primitive de la vitesse ; les constantes sont fixées par la position "
               "initiale. Les points orange (toutes les 0,1 s) sont régulièrement espacés horizontalement, "
               "mais pas verticalement.",
         eq=r"$x = v_0\cos\alpha\; t \qquad z = -\dfrac{1}{2}g\,t^2 + v_0\sin\alpha\; t + h_0$",
         cible=balle_, duree=13),
    dict(titre="5. L'équation de la trajectoire",
         texte="On tire t = x / (v0 cos α) de la première équation et on le remplace dans la seconde : z est un "
               "polynôme du second degré en x. La trajectoire est une parabole.",
         eq=r"$z(x) = -\dfrac{g}{2\,v_0^2\cos^2\alpha}\,x^2 + \tan\alpha\; x + h_0$",
         cible=lambda: (ax_i, 0.5, 0.58, 'axes'), duree=13),
    dict(titre="6. La flèche et la portée",
         texte="Au sommet S, v_z = 0. La portée est la distance horizontale au retour au sol. Pour la balle du "
               "cours : flèche 3,82 m, portée 8,83 m.",
         eq=r"$z_S = \dfrac{v_0^2\sin^2\alpha}{2g} \qquad x_P = \dfrac{v_0^2\sin(2\alpha)}{g}$",
         cible=sommet, duree=12),
    dict(titre="7. Conservation de l'énergie mécanique",
         texte="Sans frottements, l'énergie mécanique se conserve : l'énergie cinétique se transforme en énergie "
               "potentielle de pesanteur pendant la montée, puis inversement.",
         eq=r"$E_m = \dfrac{1}{2}m\,v^2 + m\,g\,z = \mathrm{constante}$",
         cible=lambda: (ax_e, 2, 2.5), duree=11),
    dict(titre="8. L'angle de portée maximale",
         texte="Depuis le sol (h0 = 0), la portée est maximale quand sin(2α) = 1, c'est-à-dire pour α = 45° : "
               "x_P = v0² / g = 10,2 m.",
         eq=r"$\sin(2\alpha) = 1 \;\Rightarrow\; \alpha = 45° \qquad x_{P,max} = \dfrac{v_0^2}{g}$",
         action=lambda: regler(0, a=45), cible=lambda: (ax_s, 10.19, 0), duree=12),
    dict(titre="9. Le service au tennis",
         texte="Balle frappée horizontalement à 20 m/s depuis 2,50 m. Au niveau du filet (x = 12 m), z = 0,73 m : "
               "c'est inférieur à 0,90 m, la balle est dans le filet ! Essayez d'autres vitesses.",
         eq=r"$z(12) = -\dfrac{9{,}81 \times 12^2}{2 \times 20^2} + 2{,}50 = 0{,}73\ \mathrm{m} < 0{,}90\ \mathrm{m}$",
         action=lambda: regler(1), cible=lambda: (ax_s, 12.0, 0.9), duree=13),
    dict(titre="10. Le lancer franc",
         texte="Depuis 2,0 m, avec v0 = 7,5 m/s et α = 52°, la balle passe à la hauteur du panier (3,05 m) à "
               "4,6 m du lanceur, en descendant : panier ! Cherchez d'autres réglages qui marquent.",
         eq=r"$z(4{,}6) \approx 3{,}05\ \mathrm{m}$",
         action=lambda: regler(2), cible=lambda: (ax_s, 4.6, 3.05), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Balle du cours : vérifiez la flèche (3,82 m) et la portée (8,83 m).
# 2. Observez v_x(t) et v_z(t) : pourquoi v_x reste-t-elle constante ?
#    Que vaut la pente de v_z(t) ?
# 3. Les positions toutes les 0,1 s : sont-elles régulièrement espacées
#    horizontalement ? verticalement ?
# 4. Pour quel angle la portée est-elle maximale (h0 = 0) ?
# 5. Tennis : trouvez la vitesse minimale pour passer le filet et la vitesse
#    maximale pour que le service soit bon.
# 6. Basket : trouvez plusieurs couples (v0, α) qui marquent le panier.
# 7. Énergies : Ec et Epp s'échangent, Em reste constante.
