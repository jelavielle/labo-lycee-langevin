# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Particule chargée dans un condensateur plan
# Niveau : Terminale spécialité (chapitre 7 : mouvement dans un champ uniforme)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# NOTATIONS (celles du cours) :
#   U = V_P − V_N : tension entre l'armature du haut (P) et celle du bas (N)
#   d : distance entre les armatures ;  E = U / d  (champ uniforme,
#       dirigé de P vers N si U > 0 :  E⃗ = −(U/d)·u⃗y )
#   Force électrique : F⃗ = q·E⃗   (poids négligé)
#
# MODE « DÉVIATION » : la particule entre en O avec v⃗0 = v0·u⃗x
#   a⃗ = qE⃗/m  →  x(t) = v0·t ;  y(t) = (qE_y / 2m)·t²
#   trajectoire :  y = (qE_y / (2·m·v0²))·x²   (parabole)
#
# MODE « ACCÉLÉRATION » (canon à électrons, accélérateur linéaire) :
#   la particule part sans vitesse d'une armature et traverse l'autre.
#   Théorème de l'énergie cinétique :  Ec = |q|·U  →  v = √(2|q|U / m)
#
# Le mouvement réel dure quelques nanosecondes : il est montré au ralenti.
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

e = 1.602e-19                           # charge élémentaire (C)
PARTICULES = {                          # (charge en C, masse en kg, couleur)
    'Électron':     (-e,      9.11e-31, '#3498db'),
    'Proton':       (+e,      1.673e-27, '#e74c3c'),
    'Particule α (He²⁺)': (+2 * e, 6.645e-27, '#e67e22'),
}
L_PLAQUES = 0.10                        # longueur des armatures (m)
X_ECRAN   = 0.16                        # position de l'écran (m)
Y_BORD    = 0.055                       # demi-hauteur de la zone dessinée (m)
DUREE_ANIM = 4.0                        # durée de l'animation à l'écran (s)
DEVIATION, ACCELERATION = 'Déviation (v⃗0 horizontale)', 'Accélération (départ au repos)'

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
titre = fig.suptitle("Particule chargée dans le champ uniforme d'un condensateur plan",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_sc = fig.add_axes([0.03, 0.27, 0.56, 0.65])
ax_v  = fig.add_axes([0.65, 0.64, 0.33, 0.27])
ax_E  = fig.add_axes([0.65, 0.27, 0.33, 0.27])

# --- Scène (en cm, même échelle en x et en y)
ax_sc.set_facecolor('#05050f')
ax_sc.set_xlim(-2.5, 17); ax_sc.set_ylim(-7.4, Y_BORD * 100)   # (bas : place pour les infos)
ax_sc.set_aspect('equal')
ax_sc.set_xlabel("x (cm)", fontsize=9, color='#aaa')
ax_sc.set_ylabel("y (cm)", fontsize=9, color='#aaa')
ax_sc.tick_params(colors='#aaa', labelsize=8)
for sp in ax_sc.spines.values(): sp.set_edgecolor('#333')
ax_sc.axvline(X_ECRAN * 100, color='#777', lw=4)
ax_sc.text(X_ECRAN * 100, Y_BORD * 100 - 0.4, 'écran ', color='#999', fontsize=8, ha='right',
           va='top')
c_sc = Calque(anim, ax_sc)

# --- Graphiques (axes normalisés : les graduations sont écrites par le programme)
for ax, t in ((ax_v, "Coordonnées de la vitesse"), (ax_E, "Énergie cinétique Ec")):
    ax.set_facecolor('#080818')
    ax.set_title(t, fontsize=10, color='white', pad=4)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlim(-0.02, 1.02)
ax_v.set_ylim(-1.15, 1.15); ax_v.axhline(0, color='#555', lw=0.8)
ax_E.set_ylim(-0.05, 1.15)
for ax in (ax_v, ax_E):
    for g in (0.25, 0.5, 0.75):
        ax.axvline(g, color='#222', lw=0.8)
lig_vx, = ax_v.plot([], [], color='#2ecc71', lw=2.2, label='vx(t)')
lig_vy, = ax_v.plot([], [], color='#f1c40f', lw=2.2, label='vy(t)')
ax_v.legend(fontsize=8.5, facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
            loc='lower left')
lig_Ec, = ax_E.plot([], [], color='#e67e22', lw=2.4)
anim.ajouter(lig_vx, lig_vy, lig_Ec)
c_v, c_E = Calque(anim, ax_v), Calque(anim, ax_E)

# ============================================================
# WIDGETS
# ============================================================

ax_sU  = fig.add_axes([0.13, 0.17, 0.30, 0.025])
ax_sv0 = fig.add_axes([0.13, 0.12, 0.30, 0.025])
ax_sd  = fig.add_axes([0.13, 0.07, 0.30, 0.025])
for a in (ax_sU, ax_sv0, ax_sd):
    a.set_facecolor('#0d0d20')
sl_U = Slider(ax_sU, 'U = V_P − V_N (V)', -500, 500, valinit=200, valstep=10, color='#e74c3c')
sl_v0 = Slider(ax_sv0, 'v0 (km/s)', 100, 40000, valinit=20000, valstep=100, color='#2ecc71')
sl_d = Slider(ax_sd, 'd : écart des armatures (cm)', 2, 8, valinit=4, valstep=0.5,
              color='#9b59b6')
for sl in (sl_U, sl_v0, sl_d):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

def creer_radio(rect, titre_r, options):
    ax = fig.add_axes(rect)
    ax.set_facecolor('#0d0d20')
    ax.set_title(titre_r, fontsize=9, color='white', pad=3, loc='left')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    r = sans_blit(RadioButtons, ax, options, active=0, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(9)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio_part = creer_radio([0.50, 0.05, 0.16, 0.14], "Particule", list(PARTICULES))
radio_mode = creer_radio([0.68, 0.08, 0.18, 0.11], "Expérience", [DEVIATION, ACCELERATION])
ax_btn = fig.add_axes([0.88, 0.10, 0.10, 0.06])
btn = sans_blit(Button, ax_btn, 'Relancer', color='#1f4e79', hovercolor='#2e6da4')
btn.label.set_color('white')

# ============================================================
# CALCUL DU MOUVEMENT
# ============================================================

etat = {'part': list(PARTICULES)[0], 'mode': DEVIATION, 't_anim': 0.0, 'mvt': None}

def calculer():
    """Prépare le mouvement complet pour les réglages actuels (unités SI)."""
    q, m, coul = PARTICULES[etat['part']]
    U, d, v0 = sl_U.val, sl_d.val / 100, sl_v0.val * 1e3
    Ey = -U / d                                     # E⃗ = −(U/d)·u⃗y
    a = q * Ey / m                                  # accélération selon y
    M = {'q': q, 'm': m, 'coul': coul, 'U': U, 'd': d, 'Ey': Ey, 'a': a, 'v0': v0,
         'heurte': False}
    if etat['mode'] == DEVIATION:
        t_s = L_PLAQUES / v0                        # sortie des armatures
        t_fin = t_s
        if a != 0:
            t_plaque = np.sqrt(2 * (d / 2) / abs(a))
            if t_plaque < t_s:                      # heurte une armature
                t_fin, M['heurte'] = t_plaque, True
        if not M['heurte']:
            t_fin = X_ECRAN / v0                    # vol jusqu'à l'écran
        M.update(t_s=t_s, t_fin=t_fin, x0=0.0, y0=0.0, vx0=v0)
    else:
        M.update(vx0=0.0, x0=0.05)
        if a == 0:
            M.update(t_s=1e-9, t_fin=1e-9, y0=0.0)
        else:
            y0 = -np.sign(a) * d / 2                # part de l'armature qui la repousse
            t_s = np.sqrt(2 * d / abs(a))           # arrivée sur l'autre armature
            v_s = abs(a) * t_s
            t_fin = t_s + max(0.042 - d / 2, 0.005) / v_s   # traverse le trou et continue
            M.update(t_s=t_s, t_fin=t_fin, y0=y0)
    return M

def position(M, t):
    """Position (m) et vitesse (m/s) à la date t (tableaux numpy acceptés)."""
    t = np.asarray(t, dtype=float)
    ti = np.minimum(t, M['t_s'])                    # dans le condensateur
    x = M['x0'] + M['vx0'] * t
    y = M['y0'] + 0.5 * M['a'] * ti**2 + M['a'] * M['t_s'] * (t - ti)
    vx = np.full_like(t, M['vx0'])
    vy = M['a'] * ti
    return x, y, vx, vy

def relancer(event=None):
    etat['mvt'] = calculer()
    etat['t_anim'] = 0.0
    tracer_fixe()

# ============================================================
# TRACÉS
# ============================================================

def tracer_fixe():
    """Armatures, champ, trajectoire prévue, graphiques : ne dépend pas du temps."""
    M = etat['mvt']
    c = c_sc
    c.debut()
    dcm = M['d'] * 100 / 2
    trou = etat['mode'] == ACCELERATION
    for s, sig in ((1, M['U'] >= 0), (-1, M['U'] < 0)):   # s = 1 : armature P (haut)
        couleur = '#c0392b' if (sig and M['U'] != 0) else '#2471a3' if M['U'] != 0 else '#777'
        if trou:                                    # trous pour laisser passer la particule
            c.rectangle(0, s * dcm - 0.15, 4.6, 0.3, facecolor=couleur)
            c.rectangle(5.4, s * dcm - 0.15, 4.6, 0.3, facecolor=couleur)
        else:
            c.rectangle(0, s * dcm - 0.15, L_PLAQUES * 100, 0.3, facecolor=couleur)
        signe = '+' if (s == 1) == (M['U'] > 0) else '−'
        if M['U'] != 0:
            for xs in (1, 3, 7, 9):
                c.texte(xs, s * (dcm + 0.6), signe, color=couleur, fontsize=13, ha='center',
                        va='center', fontweight='bold')
    c.texte(10.3, dcm, 'P', color='#ccc', fontsize=10, va='center')
    c.texte(10.3, -dcm, 'N', color='#ccc', fontsize=10, va='center')
    # Lignes de champ
    if M['U'] != 0:
        sens = -np.sign(M['U'])
        for xl in (2, 4, 6, 8) if not trou else (2, 3.5, 6.5, 8):
            c.fleche(xl, -sens * (dcm - 0.4), xl, sens * (dcm - 0.4), color='#555', lw=1.2,
                     taille=10, zorder=1)
        c.texte(8.4, 0.35 * dcm, 'E⃗', color='#888', fontsize=12)
    # Repère
    if not trou:
        c.fleche(0, 0, 1.6, 0, color='#aaa', lw=1, taille=8)
        c.texte(-0.3, -0.5, 'O', color='#aaa', fontsize=9, ha='right')
    # Trajectoire prévue (pointillés)
    t = np.linspace(0, M['t_fin'], 300)
    x, y, vx, vy = position(M, t)
    c.ligne(x * 100, y * 100, color=M['coul'], lw=1, ls=':', alpha=0.6)
    if M['heurte']:
        c.texte(x[-1] * 100, y[-1] * 100 + (0.9 if y[-1] > 0 else -1.3),
                'la particule heurte l\'armature !', color='#e74c3c', fontsize=9, ha='center')
    elif etat['mode'] == DEVIATION:
        c.texte(X_ECRAN * 100 - 0.3, y[-1] * 100, f'impact :\ny = {y[-1] * 100:.2f} cm ',
                color=M['coul'], fontsize=8.5, ha='right', va='center')
    tracer_infos(M)
    c.fin()
    tracer_graphes(M)

def tracer_infos(M):
    c = c_sc
    T = ax_sc.transAxes
    q, m, a = M['q'], M['m'], M['a']
    E = abs(M['Ey'])
    lignes = [f"{etat['part']} :  q = {q / e:+.0f} e = {q:+.3e} C ;  m = {m:.3e} kg",
              f"E = U / d = {abs(M['U']):.0f} / {M['d']:.3f} = {E:.3g} V/m   →   "
              f"a = |q|E / m = {abs(a):.3g} m/s²"]
    if etat['mode'] == DEVIATION:
        k = a / (2 * M['v0']**2)
        lignes += [f"x(t) = v0·t = {M['v0']:.3g}·t      y(t) = qE_y/(2m)·t² = {a / 2:.3g}·t²",
                   f"Trajectoire : y = qE_y/(2m·v0²)·x² = {k:.3g}·x²   (x, y en m)"]
        if not M['heurte']:
            ys = 0.5 * a * M['t_s']**2
            lignes.append(f"Sortie des armatures (x = {L_PLAQUES * 100:.0f} cm) : "
                          f"y = {ys * 100:.2f} cm, après {M['t_s'] * 1e9:.2f} ns")
    elif a != 0:
        vf = abs(a) * M['t_s']
        Ec = abs(q * M['U'])
        lignes += [f"Théorème de l'énergie cinétique :  Ec = |q|·U = {Ec:.3g} J "
                   f"= {Ec / e:.0f} eV",
                   f"v = √(2|q|U / m) = {vf:.3g} m/s   ({vf / 3e8 * 100:.1f} % de c)  "
                   f"en {M['t_s'] * 1e9:.2f} ns"]
    else:
        lignes.append("U = 0 : aucun champ, la particule reste immobile.")
    for k, txt in enumerate(lignes):
        c.texte(0.01, 0.02 + 0.055 * (len(lignes) - 1 - k), txt, transform=T, color='#ddd',
                fontsize=8.5, family='monospace' if k > 1 else 'sans-serif')

def graduation(c, ax, pos, txt, axe):
    """Écrit une graduation (en unités réelles) sur un axe normalisé."""
    if axe == 'x':
        c.texte(pos, -0.02, txt, transform=ax.get_xaxis_transform(), ha='center', va='top',
                color='#aaa', fontsize=7.5)
    else:
        c.texte(-0.01, pos, txt, transform=ax.get_yaxis_transform(), ha='right', va='center',
                color='#aaa', fontsize=7.5)

def tracer_graphes(M):
    t = np.linspace(0, M['t_fin'], 300)
    x, y, vx, vy = position(M, t)
    vmax = max(np.abs(vx).max(), np.abs(vy).max(), 1e-9)
    Ec = 0.5 * M['m'] * (vx**2 + vy**2)
    Emax = max(Ec.max(), 1e-30)
    M.update(t_graphe=t, vx=vx / vmax, vy=vy / vmax, Ec=Ec / Emax, vmax=vmax, Emax=Emax)
    for c, ax in ((c_v, ax_v), (c_E, ax_E)):
        c.debut()
        for f in (0, 0.5, 1):
            graduation(c, ax, f, f'{f * M["t_fin"] * 1e9:.2f}', 'x')
        c.texte(1.0, -0.12, 't (ns)', transform=ax.transAxes, ha='right', va='top',
                color='#aaa', fontsize=8)
        if M['t_s'] < M['t_fin']:                   # sortie des armatures
            c.vligne(M['t_s'] / M['t_fin'], color='#9b59b6', lw=1, ls='--')
            c.texte(M['t_s'] / M['t_fin'] + 0.01, 0.97, 'sortie du\ncondensateur',
                    transform=ax.get_xaxis_transform(), color='#9b59b6', fontsize=7.5, va='top')
    for f in (-1, 0, 1):
        graduation(c_v, ax_v, f, f'{f * vmax:.2g}', 'y')
    c_v.texte(0.01, 1.08, 'm/s', transform=ax_v.get_yaxis_transform(), color='#aaa',
              fontsize=7.5)
    for f in (0, 0.5, 1):
        graduation(c_E, ax_E, f, f'{f * Emax / e:.3g}', 'y')
    c_E.texte(0.01, 1.08, 'eV', transform=ax_E.get_yaxis_transform(), color='#aaa',
              fontsize=7.5)
    if etat['mode'] == DEVIATION and not M['heurte'] and M['a'] != 0:
        c_E.texte(0.98, 0.15, 'Ec augmente : la force électrique\nfournit un travail moteur',
                  transform=ax_E.transAxes, ha='right', color='#e67e22', fontsize=8)
    for c in (c_v, c_E):
        c.fin()

def update(dt):
    M = etat['mvt']
    etat['t_anim'] += dt
    if etat['t_anim'] > DUREE_ANIM + 1.5:           # pause puis recommence
        etat['t_anim'] = 0.0
    f = min(etat['t_anim'] / DUREE_ANIM, 1.0)
    t = f * M['t_fin']
    tt = M['t_graphe']
    k = max(1, int(f * (len(tt) - 1)) + 1)
    lig_vx.set_data(tt[:k] / M['t_fin'], M['vx'][:k])
    lig_vy.set_data(tt[:k] / M['t_fin'], M['vy'][:k])
    lig_Ec.set_data(tt[:k] / M['t_fin'], M['Ec'][:k])
    x, y, vx, vy = (float(v) for v in position(M, t))
    tr = np.linspace(0, t, 120)
    xt, yt, _, _ = position(M, tr)
    sc = M['vmax'] if M['vmax'] > 0 else 1
    c = particule
    c.debut()
    c.ligne(xt * 100, yt * 100, color=M['coul'], lw=2.2)
    c.ligne([x * 100], [y * 100], 'o', color=M['coul'], ms=11, mec='white', mew=1.2, zorder=6)
    L = 3.0                                         # longueur max des flèches (cm)
    if np.hypot(vx, vy) > 0:
        c.fleche(x * 100, y * 100, x * 100 + L * vx / sc, y * 100 + L * vy / sc,
                 color='#2ecc71', lw=2, taille=12, zorder=7)
        c.texte(x * 100 + L * vx / sc, y * 100 + L * vy / sc + 0.3, 'v⃗', color='#2ecc71',
                fontsize=11)
    dans = (etat['mode'] == DEVIATION and t < M['t_s']) or \
           (etat['mode'] == ACCELERATION and t < M['t_s'])
    if dans and M['a'] != 0:
        sF = np.sign(M['a'])
        c.fleche(x * 100, y * 100, x * 100, y * 100 + 1.8 * sF, color='#e74c3c', lw=2.4,
                 taille=12, zorder=7)
        c.texte(x * 100 + 0.25, y * 100 + 1.4 * sF, 'F⃗ = qE⃗', color='#e74c3c', fontsize=10)
    c.texte(0.01, 0.98, f't = {t * 1e9:.2f} ns  (ralenti)', transform=ax_sc.transAxes,
            ha='left', va='top', color='white', fontsize=9)
    c.fin()

particule = Calque(anim, ax_sc)

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_reglage(val=None):
    relancer()

def on_part(label):
    etat['part'] = label
    relancer()

def on_mode(label):
    etat['mode'] = label                           # (v0 ne sert qu'en déviation)
    relancer()

for sl in (sl_U, sl_v0, sl_d):
    sl.on_changed(on_reglage)
radio_part.on_clicked(on_part)
radio_mode.on_clicked(on_mode)
btn.on_clicked(relancer)

# ============================================================
# LANCEMENT
# ============================================================

relancer()
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(part=0, mode=0, U=100, v0=20000, d=4):
    """Met l'animation dans l'état voulu pour une étape."""
    radio_part.set_active(part)
    radio_mode.set_active(mode)
    sl_d.set_val(d); sl_v0.set_val(v0); sl_U.set_val(U)
    relancer()

def sur_particule():
    M = etat['mvt']
    t = min(etat['t_anim'] / DUREE_ANIM, 1.0) * M['t_fin']
    x, y, _, _ = position(M, t)
    return ax_sc, float(x) * 100, float(y) * 100

ETAPES = [
    dict(titre="1. Le condensateur plan crée un champ électrique uniforme",
         texte="Deux armatures planes et parallèles, distantes de d, sont soumises à la tension "
               "U = V_P − V_N. Entre elles règne un champ électrique uniforme E⃗ : même direction, "
               "même sens et même valeur en tout point. Il est perpendiculaire aux armatures et "
               "dirigé de l'armature + vers l'armature −.",
         eq=r"$E = \dfrac{U}{d}$",
         action=lambda: regler(), cible=lambda: (ax_sc, 4.0, 0.0), duree=12),
    dict(titre="2. La force électrique",
         texte="Une particule de charge q placée dans ce champ subit la force électrique "
               "F⃗ = qE⃗. Pour un électron (q < 0), la force est de sens opposé au champ : "
               "il est attiré par l'armature +. Le poids est négligeable devant cette force.",
         eq=r"$\vec{F} = q\,\vec{E}$",
         action=lambda: regler(), cible=sur_particule, duree=12),
    dict(titre="3. La deuxième loi de Newton",
         texte="Seule la force électrique agit : m·a⃗ = qE⃗. L'accélération est donc constante, "
               "verticale, et ne dépend que de q, E et m. Selon x, aucune force : la vitesse "
               "horizontale v_x reste égale à v0 (graphique des vitesses).",
         eq=r"$\vec{a} = \dfrac{q\,\vec{E}}{m}$",
         action=lambda: regler(), cible=lambda: (ax_v, 0.3, 0.9), duree=13),
    dict(titre="4. Les équations horaires",
         texte="En intégrant deux fois (conditions initiales : départ en O avec v⃗0 horizontale), "
               "on obtient x(t) et y(t). Mouvement uniforme selon x, uniformément accéléré "
               "selon y : v_y augmente linéairement dans le condensateur.",
         eq=r"$x(t) = v_0\,t \qquad y(t) = \dfrac{qE_y}{2m}\,t^2$",
         action=lambda: regler(), cible=lambda: (ax_v, 0.45, 0.3), duree=14),
    dict(titre="5. Une trajectoire parabolique",
         texte="En éliminant t = x / v0, on trouve l'équation de la trajectoire : c'est une "
               "parabole. Ici on double la tension U (de 100 V à 200 V) : la déviation à la sortie double "
               "(y est proportionnel à E, donc à U).",
         eq=r"$y = \dfrac{qE_y}{2\,m\,v_0^2}\,x^2$",
         action=lambda: regler(U=200), cible=sur_particule, duree=14),
    dict(titre="6. Plus la particule est rapide, moins elle est déviée",
         texte="On revient à U = 100 V et on double v0 : la particule passe deux fois moins de "
               "temps entre les armatures, la déviation est divisée par 4 (y est "
               "proportionnel à 1 / v0²).",
         eq=r"$y_{sortie} = \dfrac{qE_y\,L^2}{2\,m\,v_0^2}$",
         action=lambda: regler(v0=40000), cible=sur_particule, duree=13),
    dict(titre="7. Le proton est à peine dévié",
         texte="Mêmes réglages qu'au début avec un proton : sa charge a la même valeur que celle "
               "de l'électron (de signe opposé : il est dévié vers l'armature −), mais sa masse "
               "est 1836 fois plus grande. Son accélération est 1836 fois plus faible.",
         eq=r"$a = \dfrac{|q|\,E}{m}$",
         action=lambda: regler(part=1), cible=sur_particule, duree=13),
    dict(titre="8. Accélérer une particule : le canon à électrons",
         texte="L'électron part sans vitesse de l'armature − et est accéléré vers l'armature + ; "
               "il la traverse par un trou. D'après le théorème de l'énergie cinétique, le travail "
               "de la force électrique est égal à la variation d'énergie cinétique.",
         eq=r"$\Delta E_c = W(\vec{F}) = |q|\,U$",
         action=lambda: regler(mode=1, U=300), cible=sur_particule, duree=13),
    dict(titre="9. La vitesse atteinte",
         texte="L'énergie cinétique finale vaut |q|·U (ici 300 eV pour U = 300 V). On en déduit "
               "la vitesse de sortie. Elle ne dépend pas de la distance d : seule la tension "
               "compte. Comparez avec le graphique de l'énergie cinétique.",
         eq=r"$v = \sqrt{\dfrac{2\,|q|\,U}{m}}$",
         action=lambda: regler(mode=1, U=300), cible=lambda: (ax_E, 0.9, 0.95), duree=14),
]

# ============================================================
# LANCEMENT
# ============================================================

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Électron, U = 200 V : la trajectoire est une parabole tournée vers
#    l'armature + (l'électron est attiré par le + car q < 0).
#    Inversez le signe de U : la déviation s'inverse.
# 2. Doublez U : la déviation à la sortie double (y ∝ E ∝ U).
#    Doublez v0 : la déviation est divisée par 4 (y ∝ 1/v0²).
# 3. Choisissez le proton avec les mêmes réglages : il est à peine dévié.
#    Pourquoi ? (masse 1836 fois plus grande → accélération beaucoup plus faible)
#    Trouvez v0 pour qu'il soit dévié comme l'électron.
# 4. Graphique des vitesses : vx est constante (aucune force selon x),
#    vy varie linéairement dans le condensateur puis reste constante.
# 5. Mode accélération, électron, U = 300 V : Ec = 300 eV à la sortie.
#    Vérifiez v = √(2eU/m). Que se passe-t-il pour un proton avec la même
#    tension ? (même énergie, mais vitesse bien plus faible)
