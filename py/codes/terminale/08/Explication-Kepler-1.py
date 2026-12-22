# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# KEPLER — 1ere LOI : Les orbites sont des ellipses
# L'etoile est placee au FOYER de l'ellipse (pas au centre)
# Niveau : Terminale, STL, Prepa
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : animation fluide (décor construit une seule fois)
# ============================================================
#
# RAPPELS GEOMETRIQUES :
#   Ellipse de demi-grand axe a et demi-petit axe b
#   Excentricite : e = c/a  avec c = distance centre-foyer
#   Relation     : b² = a²(1 - e²)
#   e = 0  -> cercle
#   e -> 1 -> ellipse tres allongee (comete)
#
# EQUATION EN COORDONNEES POLAIRES (foyer comme origine) :
#   r = a(1 - e²) / (1 + e*cos(theta))
#   r_min = a(1-e)  (perihelie)
#   r_max = a(1+e)  (aphelie)
#
# FONCTIONNALITES :
#   - Animation fluide (blitting, temps réel)
#   - Slider excentricite e (0 -> 0.99)
#   - Slider demi-grand axe a
#   - Animation de la planete sur son orbite
#   - Affichage : foyer, centre, perihelie, aphelie
#   - Cotations : a, b, c, r_min, r_max
#   - Panneau numerique
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox
import matplotlib.gridspec as gridspec

# ============================================================
# PARAMETRES INITIAUX
# ============================================================

E_INIT = 0.40    # excentricite initiale
A_INIT = 5.0     # demi-grand axe (UA, echelle arbitraire)
VITESSE = 25.0   # facteur de vitesse de l'animation (omega en rad/s ~ VITESSE / r²)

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
# FIGURE
# ============================================================

fig = plt.figure(figsize=(15, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(1, 2, figure=fig,
                       left=0.04, right=0.99,
                       top=0.92, bottom=0.18,
                       wspace=0.30)

ax_orb  = fig.add_subplot(gs[0, 0])   # schema orbite
ax_info = fig.add_subplot(gs[0, 1])   # panneau + graphe r(theta)

# Sliders
ax_sl_e = fig.add_axes([0.08, 0.10, 0.55, 0.025])
ax_sl_a = fig.add_axes([0.08, 0.05, 0.55, 0.025])

for ax_s in [ax_sl_e, ax_sl_a]:
    ax_s.set_facecolor('#0d0d20')

sl_e = Slider(ax_sl_e, 'Excentricite e', 0.0, 0.99,
              valinit=E_INIT, valstep=0.01, color='#f39c12')
sl_a = Slider(ax_sl_a, 'Demi-grand axe a', 1.0, 10.0,
              valinit=A_INIT, valstep=0.5, color='#3498db')

for sl in [sl_e, sl_a]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

# Bouton pause/play
ax_btn = fig.add_axes([0.70, 0.05, 0.10, 0.06])
ax_btn.set_facecolor('#0d0d20')
btn = sans_blit(Button, ax_btn, 'Pause', color='#1a1a2e', hovercolor='#2a2a4e')
btn.label.set_color('white')

etat = {'pause': False, 'angle': 0.0, 'd': None, 'el': {}, 'mobiles': []}

# Axe polaire cree UNE SEULE FOIS
pos = ax_info.get_position()
ax_pol = fig.add_axes([pos.x0 + 0.01, pos.y0 + 0.35,
                        pos.width * 0.95, pos.height * 0.58],
                       projection='polar')
ax_pol.set_facecolor('#060612')

# ============================================================
# CALCULS
# ============================================================

def calculer(e, a):
    b     = a * np.sqrt(1 - e**2)
    c     = a * e
    r_min = a * (1 - e)
    r_max = a * (1 + e)
    p     = a * (1 - e**2)   # parametre de l'ellipse
    return {'e': e, 'a': a, 'b': b, 'c': c,
            'r_min': r_min, 'r_max': r_max, 'p': p}

def position_planete(theta, d):
    """Position (x,y) de la planete a l'angle theta (origine = foyer)."""
    r = d['p'] / (1 + d['e'] * np.cos(theta))
    x = r * np.cos(theta)
    y = r * np.sin(theta)
    return x, y, r

def vitesse_angulaire(theta, d):
    """Vitesse angulaire proportionnelle a 1/r² (loi des aires)."""
    r = d['p'] / (1 + d['e'] * np.cos(theta))
    return 1.0 / r**2   # proportionnel

# ============================================================
# DECOR (construit une fois par réglage)
# ============================================================

def construire():
    d = calculer(sl_e.val, sl_a.val)
    etat['d'] = d
    el = {}
    ax_orb.cla()
    ax_orb.set_facecolor('#060612')
    ax_orb.set_aspect('equal')
    a = d['a']; b = d['b']; c = d['c']
    marge = (a + c) * 1.3
    ax_orb.set_xlim(-marge, marge)
    ax_orb.set_ylim(-b * 1.5, b * 1.5)
    ax_orb.set_xlabel("x (UA)", fontsize=9, color='#aaa')
    ax_orb.set_ylabel("y (UA)", fontsize=9, color='#aaa')
    ax_orb.set_title("1ere loi de Kepler — Orbite elliptique",
                     fontsize=10, color='white', pad=5)
    ax_orb.tick_params(colors='#aaa', labelsize=8)
    ax_orb.grid(True, alpha=0.08, color='#333')
    for sp in ax_orb.spines.values():
        sp.set_edgecolor('#333')

    # Fond étoilé
    rng = np.random.RandomState(42)
    xs = rng.uniform(-marge, marge, 120)
    ys = rng.uniform(-b*1.5, b*1.5, 120)
    ss = rng.uniform(0.5, 2.5, 120)
    ax_orb.scatter(xs, ys, s=ss, color='white', alpha=0.4, zorder=0)

    # Orbite (repère du foyer)
    theta_ell = np.linspace(0, 2*np.pi, 600)
    r_ell = d['p'] / (1 + d['e'] * np.cos(theta_ell))
    ax_orb.plot(r_ell * np.cos(theta_ell), r_ell * np.sin(theta_ell),
                color='#3498db', lw=1.8, alpha=0.7, zorder=2)
    decal = max(a * 0.04, 0.08)
    ax_orb.axhline(y=0, color='#333', lw=0.8, linestyle='--', alpha=0.5)
    ax_orb.plot([-c, -c], [-b, b], color='#444', lw=0.8, linestyle='--', alpha=0.5)
    ax_orb.plot(-c, 0, '+', color='#888', markersize=10, markeredgewidth=1.5, zorder=4)
    ax_orb.text(-c + decal, decal, 'O', color='#888', fontsize=9)
    # Étoile au foyer F
    ax_orb.plot(0, 0, 'o', color='#f1c40f', markersize=18, zorder=5)
    r_ray = a * 0.07
    for ang_ray in np.linspace(0, 2*np.pi, 12, endpoint=False):
        ax_orb.plot([0, r_ray*np.cos(ang_ray)], [0, r_ray*np.sin(ang_ray)],
                    color='#f1c40f', lw=1.2, alpha=0.5, zorder=4)
    ax_orb.text(decal, -b*0.14, 'F', color='#f1c40f', fontsize=9, fontweight='bold')
    if c > 0.01:
        ax_orb.plot(-2*c, 0, 'x', color='#888', markersize=8, markeredgewidth=1.5, zorder=4)
        ax_orb.text(-2*c + decal, decal, "F'", color='#888', fontsize=9)
    ax_orb.plot(d['r_min'], 0, 'D', color='#2ecc71', markersize=7, zorder=5)
    ax_orb.text(d['r_min'] + decal, b*0.10, 'P', color='#2ecc71', fontsize=9, fontweight='bold')
    ax_orb.plot(-d['r_max'], 0, 'D', color='#e74c3c', markersize=7, zorder=5)
    ax_orb.text(-d['r_max'] + decal, b*0.10, 'A', color='#e74c3c', fontsize=9, fontweight='bold')
    # Cotations
    y_cot = -b * 0.35
    ax_orb.annotate("", xy=(d['r_min'], y_cot), xytext=(-c, y_cot),
                    arrowprops=dict(arrowstyle='<->', color='#3498db', lw=1.5))
    ax_orb.text((d['r_min'] - c)/2, y_cot - b*0.12, f"a = {a:.2f}",
                ha='center', color='#3498db', fontsize=9)
    ax_orb.annotate("", xy=(-c, b), xytext=(-c, 0),
                    arrowprops=dict(arrowstyle='<->', color='#9b59b6', lw=1.5))
    ax_orb.text(-c + a*0.05, b*0.5, f"b = {b:.2f}", color='#9b59b6', fontsize=9)
    if c > a * 0.05:
        y_cot2 = b * 0.20
        ax_orb.annotate("", xy=(-c, y_cot2), xytext=(0, y_cot2),
                        arrowprops=dict(arrowstyle='<->', color='#f39c12', lw=1.5))
        ax_orb.text(-c/2, y_cot2 + b*0.10, f"c = {c:.2f}", ha='center',
                    color='#f39c12', fontsize=9)
    if   d['e'] < 0.05: desc = "quasi-circulaire"
    elif d['e'] < 0.30: desc = "peu excentrique"
    elif d['e'] < 0.60: desc = "moderement excentrique"
    elif d['e'] < 0.90: desc = "tres excentrique"
    else:               desc = "type cometaire"
    ax_orb.text(0.02, 0.97, f"e = {d['e']:.2f}  ({desc})", transform=ax_orb.transAxes,
                color='#f39c12', fontsize=10, fontweight='bold', va='top',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a0f00',
                          edgecolor='#f39c12', alpha=0.85))

    # Éléments animés de l'orbite
    el['rayon'], = ax_orb.plot([], [], color='#e74c3c', lw=1.5, alpha=0.8, zorder=3)
    el['r_txt'] = ax_orb.text(0, 0, "", color='#e74c3c', fontsize=8)
    el['queue'] = [ax_orb.plot([], [], 'o', color='#74b9ff', markersize=2.5,
                               alpha=al, zorder=3, linestyle='none')[0]
                   for al in (0.06, 0.14, 0.23, 0.33)]
    el['planete'], = ax_orb.plot([], [], 'o', color='#74b9ff', markersize=12, zorder=6)

    # Graphe polaire
    ax_info.cla()
    ax_info.set_facecolor('#060612')
    ax_info.axis('off')
    ax_pol.cla()
    ax_pol.set_facecolor('#060612')
    ax_pol.tick_params(colors='#555', labelsize=7)
    ax_pol.grid(color='#222', alpha=0.8)
    theta_r = np.linspace(0, 2*np.pi, 500)
    ax_pol.plot(theta_r, d['p'] / (1 + d['e'] * np.cos(theta_r)), color='#3498db', lw=2)
    ax_pol.set_title("r(theta) — equation polaire", color='white', fontsize=9, pad=10)
    el['pol_pt'], = ax_pol.plot([], [], 'o', color='#74b9ff', markersize=10)

    # Panneau numérique
    infos = [
        ("-- Ellipse --",      '',          '#f1c40f'),
        ("Demi-grand axe a",   f"{d['a']:.2f} UA", '#3498db'),
        ("Demi-petit axe b",   f"{d['b']:.2f} UA", '#9b59b6'),
        ("Distance centre-foyer c", f"{d['c']:.2f} UA", '#f39c12'),
        ("Excentricite e",     f"{d['e']:.2f}",    '#f39c12'),
        ("",                   '',          'white'),
        ("-- Distances --",    '',          '#f1c40f'),
        ("Perihelie r_min",    f"{d['r_min']:.2f} UA", '#2ecc71'),
        ("Aphelie  r_max",     f"{d['r_max']:.2f} UA", '#e74c3c'),
        ("r actuel",           "r",         '#74b9ff'),
        ("",                   '',          'white'),
        ("-- Relations --",    '',          '#f1c40f'),
        ("b² = a²(1 - e²)",   '',          '#888'),
        ("r = p/(1+e.cos θ)", '',          '#888'),
        ("p = a(1-e²)",        f"{d['p']:.2f} UA", '#888'),
    ]
    y0 = 0.32
    pas = 0.060
    for (label, valeur, col) in infos:
        if label == '':
            y0 -= pas * 0.5
            continue
        ax_info.text(0.03, y0, label, transform=ax_info.transAxes,
                     fontsize=8.5, color='#aaa' if valeur else col, va='center',
                     fontweight='bold' if not valeur else 'normal')
        if valeur == "r":
            el['r_actuel'] = ax_info.text(0.80, y0, "", transform=ax_info.transAxes,
                                          fontsize=9, color=col, va='center',
                                          fontweight='bold', ha='right')
        elif valeur:
            ax_info.text(0.80, y0, valeur, transform=ax_info.transAxes,
                         fontsize=9, color=col, va='center', fontweight='bold', ha='right')
        y0 -= pas

    titre.set_text(
        f"1ere loi de Kepler  |  "
        f"a = {d['a']:.1f} UA  e = {d['e']:.2f}  "
        f"r_min = {d['r_min']:.2f}  r_max = {d['r_max']:.2f} UA"
    )
    mobiles = [el['rayon'], el['r_txt'], el['planete'], el['pol_pt'], el['r_actuel']] + el['queue']
    anim.remplacer(etat['mobiles'], mobiles)
    etat['el'], etat['mobiles'] = el, mobiles

# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    d, el = etat['d'], etat['el']
    if not etat['pause']:
        # Vitesse angulaire variable (loi des aires)
        omega = vitesse_angulaire(etat['angle'], d)
        etat['angle'] = (etat['angle'] + omega * VITESSE * dt) % (2 * np.pi)
    th = etat['angle']
    if etat.get('dessine') == (th, id(d)):
        return
    etat['dessine'] = (th, id(d))
    xp, yp, r_cur = position_planete(th, d)
    decal = max(d['a'] * 0.04, 0.08)
    el['rayon'].set_data([0, xp], [0, yp])
    el['r_txt'].set_position((xp/2 + decal, yp/2 + decal))
    el['r_txt'].set_text(f"r={r_cur:.2f}")
    el['planete'].set_data([xp], [yp])
    tq = np.linspace(th - 0.6, th, 40)
    xq, yq, _ = position_planete(tq, d)
    for k, ln in enumerate(el['queue']):
        ln.set_data(xq[k*10:(k+1)*10], yq[k*10:(k+1)*10])
    el['pol_pt'].set_data([th], [r_cur])
    el['r_actuel'].set_text(f"{r_cur:.2f} UA")

def on_slider(val):
    etat['angle'] = 0.0
    construire()

def on_btn(event):
    etat['pause'] = not etat['pause']
    btn.label.set_text('Play' if etat['pause'] else 'Pause')
    anim.tout_redessiner()

sl_e.on_changed(on_slider)
sl_a.on_changed(on_slider)
btn.on_clicked(on_btn)

construire()
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(e=0.5, a=5.0):
    sl_a.set_val(a); sl_e.set_val(e)
    on_slider(None)

def sur_planete():
    x, y, _ = position_planete(etat['angle'], etat['d'])
    return ax_orb, x, y

ETAPES = [
    dict(titre="1. Première loi de Kepler : une orbite elliptique",
         texte="Dans le référentiel héliocentrique, la trajectoire du centre d'une planète est une ellipse "
               "dont le centre du Soleil occupe l'un des foyers (F). Le second foyer F' est vide.",
         eq=r"$FP + F'P = 2a$",
         action=lambda: regler(), cible=lambda: (ax_orb, 0.0, 0.0), duree=13),
    dict(titre="2. Le demi-grand axe a",
         texte="La plus grande dimension de l'ellipse est le grand axe, de longueur 2a. La distance au "
               "Soleil varie entre le périhélie P (distance minimale) et l'aphélie A (distance maximale).",
         eq=r"$r_{min} + r_{max} = 2a$",
         cible=lambda: (ax_orb, etat['d']['r_min'], 0.0), duree=13),
    dict(titre="3. L'excentricité e",
         texte="L'excentricité mesure l'aplatissement de l'ellipse : c est la distance entre le centre O et "
               "un foyer. Plus e est proche de 1, plus l'ellipse est allongée.",
         eq=r"$e = \dfrac{c}{a} \qquad 0 \leq e < 1$",
         action=lambda: regler(e=0.8), cible=lambda: (ax_orb, -etat['d']['c'] / 2, 0.0), duree=13),
    dict(titre="4. Un cercle est une ellipse particulière",
         texte="Avec e = 0, les deux foyers sont confondus avec le centre : l'orbite est un cercle et la "
               "distance au Soleil est constante. Les orbites des planètes du Système solaire sont presque "
               "circulaires (Terre : e = 0,017).",
         eq=r"$e = 0 \;\Rightarrow\; r = a = \mathrm{constante}$",
         action=lambda: regler(e=0.0), cible=sur_planete, duree=13),
    dict(titre="5. Périhélie et aphélie",
         texte="Les distances minimale et maximale au Soleil s'expriment avec a et e.",
         eq=r"$r_{min} = a\,(1 - e) \qquad r_{max} = a\,(1 + e)$",
         action=lambda: regler(e=0.5), cible=lambda: (ax_orb, -etat['d']['r_max'], 0.0), duree=13),
    dict(titre="6. La vitesse n'est pas constante",
         texte="Observez la planète : elle va plus vite près du Soleil (périhélie) que loin du Soleil "
               "(aphélie). C'est la deuxième loi de Kepler, la loi des aires (animation Kepler 2).",
         eq=r"$v_{\mathrm{périhélie}} > v_{\mathrm{aphélie}}$",
         action=lambda: regler(e=0.6), cible=sur_planete, duree=15),
    dict(titre="7. Une comète",
         texte="Les comètes ont des orbites très excentriques (e proche de 1) : elles passent très près du "
               "Soleil puis s'en éloignent beaucoup. La comète de Halley : e = 0,97.",
         eq=r"$e \to 1$",
         action=lambda: regler(e=0.9), cible=sur_planete, duree=15),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. e = 0 : orbite circulaire. Le foyer et le centre coincident.
#    r_min = r_max = a. La planete tourne a vitesse constante.
#
# 2. e = 0.017 : Terre (quasi-circulaire)
#    e = 0.093 : Mars
#    e = 0.206 : Mercure (la plus excentrique des planetes)
#    e = 0.967 : comete de Halley (quasi-parabolique)
#
# 3. Observez la vitesse de la planete :
#    Elle accelere au perihelie et ralentit a l'aphelie.
#    C'est la 2eme loi de Kepler (loi des aires) deja visible ici !
#
# 4. Verifiez : b² = a²(1 - e²) avec les valeurs affichees.
#    Exemple : a = 5,0 et e = 0,40 -> b = 5,0 x racine(1 - 0,16) = 4,58
#
# 5. e -> 0.99 : l'ellipse devient tres allongee.
#    r_max / r_min = (1+e)/(1-e) -> tres grand.
#    Pour Halley : r_max/r_min ~ 57 !
