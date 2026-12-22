# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Identifier une espèce chimique — masse volumique et CCM
# Niveau : Seconde (C1 : corps purs et mélanges)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# 1. Masse volumique : on pèse l'échantillon (balance) et on mesure son
#    volume (éprouvette ; pour un solide, par déplacement d'eau).
#       ρ = m / V        densité d = ρ / ρ_eau   (ρ_eau = 1,00 g/mL)
#    On compare à la table pour identifier l'espèce. Un corps de densité
#    inférieure à 1 flotte sur l'eau.
# 2. Chromatographie sur couche mince (CCM) : l'éluant monte le long de
#    la plaque et entraîne les espèces plus ou moins loin.
#       rapport frontal R_f = h / H
#    Deux taches à la même hauteur (même R_f) = même espèce.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, RadioButtons
from matplotlib.transforms import Bbox

TABLE = [('éthanol', 0.79), ('cyclohexane', 0.78), ('huile', 0.92), ('eau', 1.00), ('glycérol', 1.26),
         ('bois (chêne)', 0.75), ('aluminium', 2.70), ('fer', 7.87), ('argent', 10.5), ('plomb', 11.3),
         ('or', 19.3)]
ECHANTILLONS = {   # nom : (espèce, volume en mL, solide ?)
    'Liquide A': ('éthanol', 50.0, False),
    'Liquide B': ('huile', 40.0, False),
    'Liquide C': ('glycérol', 30.0, False),
    'Pépite': ('or', 5.0, True),
    'Médaille': ('plomb', 5.0, True),
    'Cube': ('aluminium', 8.0, True),
}
RHO = dict(TABLE)
# CCM : espèces (couleur, R_f) ; le mélange M contient E1 et E3
ESPECES = {'E1': ('#f1c40f', 0.30), 'E2': ('#e74c3c', 0.55), 'E3': ('#3498db', 0.75)}
DEPOTS = [('M', ['E1', 'E3']), ('E1', ['E1']), ('E2', ['E2']), ('E3', ['E3'])]
DUREE_CCM = 14.0

def fmt(v, n=2):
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
titre = fig.suptitle("Identifier une espèce chimique : masse volumique et chromatographie", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_m = fig.add_axes([0.02, 0.30, 0.44, 0.62])
ax_t = fig.add_axes([0.02, 0.05, 0.30, 0.22])
ax_c = fig.add_axes([0.50, 0.30, 0.24, 0.62])
ax_i = fig.add_axes([0.76, 0.05, 0.23, 0.87])
for ax in (ax_m, ax_c):
    ax.set_facecolor('#0d0d20'); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_m.set_xlim(0, 12); ax_m.set_ylim(0, 10)
ax_m.set_title("Mesurer la masse et le volume", fontsize=10.5, color='white', pad=4)
ax_c.set_xlim(0, 6); ax_c.set_ylim(0, 10)
ax_c.set_title("Chromatographie sur couche mince", fontsize=10.5, color='white', pad=4)
for ax in (ax_t, ax_i):
    ax.set_facecolor('#0d0d20'); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
c_m, c_t, c_c, c_i = (Calque(anim, a) for a in (ax_m, ax_t, ax_c, ax_i))

# Décor : balance et éprouvette
ax_m.add_patch(mpl.patches.FancyBboxPatch((0.6, 1.0), 4.6, 1.3, boxstyle='round,pad=0.1', facecolor='#566573',
                                          edgecolor='#aab7b8', lw=1.5))
ax_m.add_patch(mpl.patches.Rectangle((1.2, 1.25), 2.4, 0.8, facecolor='#0b3d2e', edgecolor='#1e8449'))
ax_m.plot([0.9, 4.9], [2.45, 2.45], color='#d5dbdb', lw=6, solid_capstyle='round')
ax_m.text(2.9, 0.6, 'balance', color='#aaa', fontsize=9, ha='center')
EX, EY, EL, EH = 7.6, 1.0, 1.4, 7.5             # éprouvette (100 mL)
ax_m.plot([EX, EX, EX + EL, EX + EL], [EY + EH, EY, EY, EY + EH], color='#d5dbdb', lw=2)
ax_m.plot([EX - 0.5, EX + EL + 0.5], [EY - 0.05, EY - 0.05], color='#d5dbdb', lw=3)
for k in range(0, 101, 10):
    y = EY + EH * k / 100 * 0.95
    ax_m.plot([EX + EL - 0.35, EX + EL], [y, y], color='#d5dbdb', lw=1)
    if k % 20 == 0:
        ax_m.text(EX + EL + 0.1, y, f"{k}", color='#aaa', fontsize=7.5, va='center')
ax_m.text(EX + EL / 2, 0.6, 'éprouvette (mL)', color='#aaa', fontsize=9, ha='center')
# Décor : plaque de CCM
ax_c.add_patch(mpl.patches.Rectangle((0.8, 0.8), 4.4, 8.6, facecolor='#ecf0f1', edgecolor='#bdc3c7'))
Y0, YMAX = 1.8, 9.0
ax_c.plot([0.9, 5.1], [Y0, Y0], color='#7f8c8d', lw=1, ls='--')
for k, (nom, _) in enumerate(DEPOTS):
    ax_c.text(1.5 + k * 1.0, 1.3, nom, color='#2c3e50', fontsize=10, ha='center', fontweight='bold')

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.34, 0.05, 0.12, 0.22]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
ax_r.set_title('Échantillon', fontsize=9, color='white', pad=3)
radio = sans_blit(RadioButtons, ax_r, list(ECHANTILLONS), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
boutons = {}
for k, (cle, txt) in enumerate([('mesurer', 'Refaire la mesure'), ('reveler', 'Révéler l\'espèce'),
                                ('ccm', 'Relancer la CCM')]):
    axb = fig.add_axes([0.50 + 0.085 * k, 0.20, 0.08, 0.05])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8)
    boutons[cle] = b

etat = {'ech': 'Liquide A', 't': 0.0, 'tc': 0.0, 'reveler': False}

# ============================================================
# TRACÉS
# ============================================================

def lisse(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)

def update(dt):
    etat['t'] += dt
    etat['tc'] = min(etat['tc'] + dt, DUREE_CCM)
    esp, V, solide = ECHANTILLONS[etat['ech']]
    rho = RHO[esp]
    m = rho * V
    u = lisse((etat['t'] - 0.5) / 2.5)            # remplissage / immersion
    v_eau = 50.0 if solide else 0.0
    niveau = v_eau + V * u
    # --- Balance + éprouvette
    c = c_m
    c.debut()
    if solide:
        c.rectangle(2.4, 2.55, 1.0, 0.7 * (1 - u) + 0.001, facecolor='#f39c12' if esp == 'or' else '#95a5a6',
                    edgecolor='white', lw=1, alpha=1 - u)
        c.texte(2.9, 1.65, f"{fmt(m * (1 - 0) if u < 1 else m, 1)} g", color='#2ecc71', fontsize=16,
                ha='center', va='center', family='monospace', fontweight='bold')
        yb = EY + EH * min(niveau, 100) / 100 * 0.95
        ys = EY + 0.5 + (1 - u) * 6.5
        c.rectangle(EX + 0.35, ys, 0.7, 0.55, facecolor='#f39c12' if esp == 'or' else '#95a5a6',
                    edgecolor='white', lw=1, alpha=u)
    else:
        c.texte(2.9, 1.65, f"{fmt(m * u, 1)} g", color='#2ecc71', fontsize=16, ha='center', va='center',
                family='monospace', fontweight='bold')
        yb = EY + EH * min(niveau, 100) / 100 * 0.95
        couleur = {'éthanol': '#d6eaf8', 'huile': '#f9e79f', 'glycérol': '#e8daef'}.get(esp, '#aed6f1')
        c.rectangle(2.2, 2.55, 1.4, 0.2 + 1.2 * u, facecolor=couleur, edgecolor='none', alpha=0.8)
        c.ligne([2.15, 2.15, 3.65, 3.65], [4.3, 2.52, 2.52, 4.3], color='#d5dbdb', lw=1.5)   # bécher
    c.rectangle(EX + 0.05, EY + 0.02, EL - 0.1, yb - EY, facecolor='#5dade2', alpha=0.45)
    c.ligne([EX + 0.05, EX + EL - 0.05], [yb, yb], color='#d6eaf8', lw=1.5)
    if solide:
        c.texte(EX - 0.3, yb, f"{fmt(niveau, 0)} mL", color='white', fontsize=9, ha='right', va='center')
        c.texte(EX - 0.3, EY + EH * 50 / 100 * 0.95 - 0.25, "50 mL avant", color='#888', fontsize=8,
                ha='right', va='top')
    # flotte ou coule ?
    c.rectangle(1.0, 5.0, 2.4, 2.0, facecolor='#5dade2', alpha=0.25)
    c.ligne([1.0, 1.0, 3.4, 3.4], [7.8, 5.0, 5.0, 7.8], color='#d5dbdb', lw=1.5)
    yobj = 6.75 if rho < 1 else 5.15
    c.rectangle(1.95, yobj, 0.5, 0.45, facecolor='#f39c12' if esp == 'or' else '#95a5a6' if solide else '#f9e79f',
                edgecolor='white', lw=1)
    c.texte(2.2, 8.0, 'flotte (d < 1)' if rho < 1 else 'coule (d > 1)', color='#ddd', fontsize=9, ha='center')
    c.texte(2.2, 4.65, "test : dans l'eau", color='#888', fontsize=8, ha='center')
    c.fin()

    # --- Table des masses volumiques
    c = c_t
    c.debut()
    c.texte(0.02, 0.95, "Table : masse volumique ρ (g/mL ou g/cm³)", color='#f1c40f', fontsize=9,
            fontweight='bold', va='top')
    for k, (nom, r) in enumerate(TABLE):
        x, y = 0.02 + 0.33 * (k // 4), 0.74 - 0.19 * (k % 4)
        ok = etat['reveler'] and nom == esp
        c.texte(x, y, f"{nom} : {fmt(r)}", color='#2ecc71' if ok else '#ccc', fontsize=9,
                fontweight='bold' if ok else 'normal', va='top')
    c.fin()

    # --- CCM
    c = c_c
    c.debut()
    s = lisse(etat['tc'] / DUREE_CCM)
    front = Y0 + (YMAX - Y0) * s
    c.rectangle(0.82, 0.82, 4.36, max(front - 0.82, 0.01), facecolor='#aed6f1', alpha=0.35)
    c.ligne([0.85, 5.15], [front, front], color='#2980b9', lw=1.2)
    c.rectangle(0.3, 0.0, 5.4, 1.0, facecolor='#5dade2', alpha=0.35)
    for k, (nom, esps) in enumerate(DEPOTS):
        x = 1.5 + k * 1.0
        for e in esps:
            col, rf = ESPECES[e]
            y = Y0 + rf * (front - Y0)
            c.ligne([x], [y], 'o', color=col, ms=11, alpha=0.85)
    if etat['tc'] >= DUREE_CCM:
        H = front - Y0
        c.fleche(5.45, Y0, 5.45, front, style='<->', color='#2c3e50', lw=1.2, taille=9)
        c.texte(5.55, (Y0 + front) / 2, 'H', color='#ecf0f1', fontsize=10, va='center')
        for j, e in enumerate(['E1', 'E3']):
            y = Y0 + ESPECES[e][1] * H
            c.fleche(0.95 + 0.2 * j, Y0, 0.95 + 0.2 * j, y, style='<->', color=ESPECES[e][0], lw=1.2, taille=8)
        c.texte(3.0, 9.6, 'front du solvant', color='#2980b9', fontsize=8.5, ha='center')
    c.texte(3.0, 0.4, 'éluant', color='#ecf0f1', fontsize=8.5, ha='center', va='center')
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    vol = V
    d = rho / 1.00
    lignes = [
        ("1. Masse volumique", '#f1c40f', 11, 'bold', False),
        (f"{etat['ech']} : m = {fmt(m, 1)} g" + ('' if solide else ' (bécher taré)'), 'white', 10, 'normal', False),
        ((f"V = {fmt(50 + V, 0)} − 50 = {fmt(V, 1)} mL (déplacement d'eau)") if solide else f"V = {fmt(V, 1)} mL",
         'white', 10, 'normal', False),
        (r"$\rho = \dfrac{m}{V} = \dfrac{%s}{%s} = %s\ \mathrm{g/mL}$" % (fmt(m, 1), fmt(vol, 1), fmt(rho)),
         'white', 13, 'normal', True),
        (r"$d = \dfrac{\rho}{\rho_{eau}} = %s$" % fmt(d), 'white', 13, 'normal', True),
        (("→ c'est " + ("de l'" if esp[0] in 'aeiouéh' else "du ") + esp + " !") if etat['reveler'] else
         "→ comparez à la table, puis « Révéler »", '#2ecc71' if etat['reveler'] else '#aaa', 10, 'bold', False),
        ("", None, 0, '', False),
        ("2. Chromatographie (CCM)", '#3498db', 11, 'bold', False),
        (r"$R_f = \dfrac{h}{H}$", 'white', 14, 'normal', True),
        ("h : distance parcourue par la tache", '#ccc', 9, 'normal', False),
        ("H : distance parcourue par l'éluant", '#ccc', 9, 'normal', False),
        ("M donne deux taches : c'est un MÉLANGE.", 'white', 9.5, 'normal', False),
        ("Ses taches sont à la hauteur de E1 (R_f = 0,30)", 'white', 9.5, 'normal', False),
        ("et de E3 (R_f = 0,75) : M contient E1 et E3.", 'white', 9.5, 'normal', False),
        ("Un corps pur ne donne qu'une seule tache.", '#aaa', 9, 'normal', False),
    ]
    if etat['tc'] < DUREE_CCM:
        lignes[-4:-1] = [("… l'éluant monte, attendez la fin.", '#aaa', 9.5, 'normal', False)] * 1 + \
                        [("", None, 0, '', False)] * 2
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.085 if maths else 0.045
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_ech(label):
    etat['ech'] = label
    etat['t'] = 0.0
    etat['reveler'] = False

def basculer(cle):
    if cle == 'mesurer':
        etat['t'] = 0.0
    elif cle == 'reveler':
        etat['reveler'] = True
    else:
        etat['tc'] = 0.0

radio.on_clicked(on_ech)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(ECHANTILLONS)

def choisir(nom, reveler=False):
    radio.set_active(NOMS.index(nom))
    on_ech(nom)
    if reveler:
        basculer('reveler')

ETAPES = [
    dict(titre="1. Mesurer une masse",
         texte="On pose le liquide A dans un bécher taré sur la balance : elle affiche directement la masse de "
               "liquide, en grammes.",
         eq=r"$m = 39{,}5\ \mathrm{g}$",
         action=lambda: choisir('Liquide A'), cible=lambda: (ax_m, 2.9, 1.65), duree=10),
    dict(titre="2. Mesurer un volume",
         texte="On lit le volume dans l'éprouvette graduée, au bas du ménisque : ici 50 mL.",
         eq=r"$V = 50\ \mathrm{mL}$",
         cible=lambda: (ax_m, EX + EL / 2, EY + EH * 0.475), duree=10),
    dict(titre="3. La masse volumique",
         texte="La masse volumique est la masse d'un millilitre (ou d'un cm³) de l'espèce. Elle est caractéristique "
               "d'une espèce chimique : on la compare à la table.",
         eq=r"$\rho = \dfrac{m}{V} = \dfrac{39{,}5}{50} = 0{,}79\ \mathrm{g/mL}$",
         cible=lambda: (ax_i, 0.5, 0.75, 'axes'), duree=12),
    dict(titre="4. Identifier l'espèce",
         texte="0,79 g/mL : c'est la masse volumique de l'éthanol. Attention, le cyclohexane (0,78) est très "
               "proche : d'autres tests seraient nécessaires pour conclure.",
         eq=r"$\rho = 0{,}79\ \mathrm{g/mL} \;\Rightarrow\; \mathrm{éthanol}$",
         action=lambda: choisir('Liquide A', True), cible=lambda: (ax_t, 0.1, 0.7, 'axes'), duree=12),
    dict(titre="5. La densité",
         texte="La densité compare la masse volumique à celle de l'eau. Elle n'a pas d'unité. Un corps de densité "
               "inférieure à 1 flotte sur l'eau.",
         eq=r"$d = \dfrac{\rho}{\rho_{eau}} = \dfrac{0{,}79}{1{,}00} = 0{,}79 < 1$",
         cible=lambda: (ax_m, 2.2, 6.0), duree=12),
    dict(titre="6. Le volume d'un solide",
         texte="Pour un solide de forme quelconque, comme une pépite, on mesure son volume par déplacement d'eau : "
               "on lit le niveau avant (50 mL) et après (55 mL).",
         eq=r"$V = 55 - 50 = 5{,}0\ \mathrm{cm^3}$",
         action=lambda: choisir('Pépite'), cible=lambda: (ax_m, EX + EL / 2, EY + EH * 0.52), duree=12),
    dict(titre="7. La pépite est-elle en or ?",
         texte="m = 96,5 g pour 5,0 cm³ : ρ = 19,3 g/cm³, c'est bien la masse volumique de l'or !",
         eq=r"$\rho = \dfrac{96{,}5}{5{,}0} = 19{,}3\ \mathrm{g/cm^3} \;\Rightarrow\; \mathrm{or}$",
         action=lambda: choisir('Pépite', True), cible=lambda: (ax_t, 0.7, 0.5, 'axes'), duree=12),
    dict(titre="8. La chromatographie",
         texte="On dépose le mélange M et trois espèces de référence sur la ligne de dépôt. L'éluant monte par "
               "capillarité et entraîne chaque espèce plus ou moins loin.",
         eq=r"$\mathrm{dépôts\ :\ M,\ E1,\ E2,\ E3}$",
         action=lambda: basculer('ccm'), cible=lambda: (ax_c, 3.0, 2.5), duree=15),
    dict(titre="9. Le rapport frontal",
         texte="On mesure h (tache) et H (front de l'éluant). Le rapport frontal ne dépend que de l'espèce (pour un "
               "éluant donné). M donne deux taches, aux hauteurs de E1 et E3 : c'est un mélange de E1 et E3.",
         eq=r"$R_f = \dfrac{h}{H} \qquad R_f(E1) = 0{,}30 \qquad R_f(E3) = 0{,}75$",
         cible=lambda: (ax_c, 1.5, 5.0), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Calculez ρ pour chaque échantillon et identifiez-le avec la table.
# 2. Pourquoi mesure-t-on le volume d'un solide par déplacement d'eau ?
# 3. Quels échantillons flottent sur l'eau ? Lien avec la densité ?
# 4. CCM : mesurez h et H pour les taches de M et calculez les R_f.
# 5. Le mélange M contient-il l'espèce E2 ? Justifiez.
