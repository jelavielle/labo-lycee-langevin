# Créé par lavie, le 19/04/2026 en Python 3.7

# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# SIMULATION INTERACTIVE : Décroissance radioactive
# Niveau : Terminale générale, STL
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : animation fluide en temps réel (T½ = 3 s dure
#   vraiment 3 s) ; chaque atome affiché se désintègre à un instant aléatoire
# ============================================================
# FONCTIONNALITÉS :
#   - Animation fluide (blitting, temps réel)
#   - Visualisation des atomes : points verts (stables) et
#     rouges (radioactifs) qui "désintègrent" en temps réel
#   - Slider N₀ : nombre initial de noyaux (100 → 2000)
#   - Slider T½ : période radioactive (0.5 → 20 s simulés)
#   - Graphique N(t) avec courbe théorique superposée
#   - Graphique activité A(t) = -dN/dt
#   - Affichage : N actuel, activité, temps en demi-vies écoulées
#   - Bouton Rejouer
# ============================================================

import time
import matplotlib as mpl
from matplotlib.transforms import Bbox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.patches import Circle
import matplotlib.patches as mpatches

# ============================================================
# PARAMÈTRES INITIAUX
# ============================================================

N0_INIT    = 1000     # nombre initial de noyaux radioactifs
T_DEMI_INIT = 3.0    # période radioactive (s simulés)
DT         = 0.05    # pas de temps (s)
DUREE_INIT = 30.0    # durée totale (s) = environ 10 × T½

# Grille d'affichage des atomes
COLS = 40             # colonnes de la grille
ROWS = 20             # lignes de la grille
N_MAX_AFFICHE = COLS * ROWS   # 800 atomes max affichés

# ============================================================
# CALCUL DE LA SIMULATION
# ============================================================

def calculer(N0, T_demi, duree):
    """
    Calcule la décroissance radioactive par la loi N(t) = N0 × e^(-λt)
    et simule aléatoirement quand chaque noyau se désintègre.
    """
    lam   = np.log(2) / T_demi          # constante radioactive λ = ln2 / T½
    temps = np.arange(0, duree, DT)
    n_pts = len(temps)

    # --- Courbe théorique (continue) ---
    N_theo = N0 * np.exp(-lam * temps)
    A_theo = lam * N0 * np.exp(-lam * temps)   # activité A = λN

    # --- Simulation stochastique ---
    # On tire aléatoirement pour chaque noyau l'instant de désintégration
    # selon une loi exponentielle de paramètre λ
    np.random.seed(42)   # graine fixe pour la reproductibilité

    # Instant de désintégration de chaque noyau (loi exponentielle)
    t_desintegration = np.random.exponential(1 / lam, N0)

    # À chaque instant t, N(t) = nombre de noyaux dont t_desint > t
    N_sim = np.array([np.sum(t_desintegration > t) for t in temps])

    # Activité simulée = nombre de désintégrations par unité de temps,
    # comptées sur une fenêtre de 0,5 s (comme un compteur Geiger)
    k = max(1, int(round(0.5 / DT)))
    A_sim = np.zeros(n_pts)
    for i in range(1, n_pts):
        j = max(0, i - k)
        A_sim[i] = max(0, N_sim[j] - N_sim[i]) / ((i - j) * DT)

    return {
        'temps'           : temps,
        'n_pts'           : n_pts,
        'N_theo'          : N_theo,
        'A_theo'          : A_theo,
        'N_sim'           : N_sim,
        'A_sim'           : A_sim,
        't_desintegration': t_desintegration,
        'lam'             : lam,
        'T_demi'          : T_demi,
        'N0'              : N0,
        'duree'           : duree,
    }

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
fig.patch.set_facecolor('#f0f4f8')
anim = Animateur(fig)

titre = fig.suptitle("", fontsize=13, fontweight='bold', color='#1a1a2e')

# Panneau atomes (gauche)
ax_atomes = fig.add_axes([0.02, 0.22, 0.38, 0.72])

# Graphiques (droite)
ax_N = fig.add_axes([0.45, 0.55, 0.52, 0.37])   # N(t)
ax_A = fig.add_axes([0.45, 0.22, 0.52, 0.28])   # A(t)

# Widgets
ax_sl_N0   = fig.add_axes([0.08, 0.14, 0.30, 0.03])
ax_sl_T    = fig.add_axes([0.08, 0.09, 0.30, 0.03])
ax_sl_dur  = fig.add_axes([0.08, 0.04, 0.30, 0.03])
ax_btn     = fig.add_axes([0.41, 0.07, 0.08, 0.07])

# ============================================================
# SETUP DES AXES
# ============================================================

def setup_axes(d):
    for ax in [ax_atomes, ax_N, ax_A]:
        ax.cla()

    # --- Panneau atomes ---
    ax_atomes.set_xlim(-0.5, COLS + 0.5)
    ax_atomes.set_ylim(-0.5, ROWS + 0.5)
    ax_atomes.set_aspect('equal')
    ax_atomes.axis('off')
    ax_atomes.set_facecolor('#1a1a2e')   # fond sombre = "boîte de détection"

    # --- Graphique N(t) ---
    ax_N.set_xlim(0, d['duree'])
    ax_N.set_ylim(0, d['N0'] * 1.08)
    ax_N.set_ylabel("Nombre de noyaux N", fontsize=9)
    ax_N.set_title("Décroissance N(t)", fontsize=10, fontweight='bold')
    ax_N.grid(True, alpha=0.3)

    # Lignes de repère : N0/2, N0/4, N0/8
    for k, (frac, label) in enumerate([(0.5, 'N₀/2'), (0.25, 'N₀/4'), (0.125, 'N₀/8')]):
        ax_N.axhline(y=d['N0']*frac, color='#aaa', linestyle=':', lw=0.8, alpha=0.6)
        ax_N.text(d['duree']*0.01, d['N0']*frac + d['N0']*0.01,
                  label, fontsize=7, color='#888')

    # Lignes verticales : T½, 2T½, 3T½...
    n_demi_vies = int(d['duree'] / d['T_demi'])
    for k in range(1, min(n_demi_vies + 1, 11)):
        ax_N.axvline(x=k * d['T_demi'], color='#cc8844', linestyle='--', lw=0.8, alpha=0.5)
        if k <= 5:
            ax_N.text(k * d['T_demi'] + d['duree']*0.005, d['N0']*1.02,
                      f'{k}T½', fontsize=7, color='#cc8844')

    # Courbe théorique (tracée d'avance en gris)
    ax_N.plot(d['temps'], d['N_theo'], color='#aaaaaa', lw=1.5,
              linestyle='--', label='Théorique', alpha=0.7)
    ax_N.legend(fontsize=8, loc='upper right')

    # --- Graphique A(t) ---
    ax_A.set_xlim(0, d['duree'])
    ax_A.set_ylim(0, d['A_theo'][0] * 1.15)
    ax_A.set_xlabel("Temps (s)", fontsize=9)
    ax_A.set_ylabel("Activité A (noyaux/s)", fontsize=9)
    ax_A.set_title("Activité A(t) = λN(t)", fontsize=10, fontweight='bold')
    ax_A.grid(True, alpha=0.3)
    ax_A.plot(d['temps'], d['A_theo'], color='#aaaaaa', lw=1.5,
              linestyle='--', alpha=0.7)

    for k in range(1, min(n_demi_vies + 1, 11)):
        ax_A.axvline(x=k * d['T_demi'], color='#cc8844', linestyle='--', lw=0.8, alpha=0.4)

# ============================================================
# CRÉATION DES ÉLÉMENTS ANIMÉS
# ============================================================

def creer_elements(d):
    el = {}
    N0     = d['N0']
    N_aff  = min(N0, N_MAX_AFFICHE)   # nombre d'atomes réellement affichés

    # --- Positions fixes sur la grille ---
    # On répartit N_aff atomes sur la grille COLS × ROWS
    positions_x = []
    positions_y = []
    for idx in range(N_aff):
        col = idx % COLS
        row = idx // COLS
        # Légère perturbation pour un aspect plus naturel
        px = col + np.random.uniform(-0.3, 0.3)
        py = row + np.random.uniform(-0.3, 0.3)
        positions_x.append(px)
        positions_y.append(py)

    el['pos_x'] = np.array(positions_x)
    el['pos_y'] = np.array(positions_y)
    el['N_aff'] = N_aff
    # Chaque atome affiché a son propre instant de désintégration (aléatoire) :
    # échantillon des instants tirés pour les N0 noyaux de la simulation
    el['t_des'] = np.random.default_rng(1).choice(d['t_desintegration'], N_aff,
                                                  replace=False)

    # Si N0 > N_MAX_AFFICHE, chaque point représente plusieurs noyaux
    el['echelle'] = N0 / N_aff if N_aff > 0 else 1

    # Points : radioactifs (rouge/orange) et désintégrés (gris foncé)
    # On les trace tous séparément pour pouvoir changer couleur facilement
    el['pts_actifs'],  = ax_atomes.plot(
        positions_x, positions_y, 'o',
        color='#e74c3c', markersize=4.5,
        markeredgecolor='#ff6b6b', markeredgewidth=0.5,
        alpha=0.9, zorder=3
    )
    el['pts_desint'],  = ax_atomes.plot(
        [], [], 'o',
        color='#2c3e50', markersize=4.5,
        markeredgecolor='#34495e', markeredgewidth=0.5,
        alpha=0.5, zorder=2
    )

    # Effet "flash" : points qui viennent de se désintégrer (jaune vif)
    el['pts_flash'],   = ax_atomes.plot(
        [], [], '*',
        color='#f1c40f', markersize=8,
        alpha=0, zorder=4
    )

    # Texte info sur le panneau atomes
    el['txt_info'] = ax_atomes.text(
        COLS / 2, ROWS + 0.1,
        "", ha='center', va='bottom', fontsize=10, color='white',
        fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#1a1a2e',
                  edgecolor='#444', alpha=0.9)
    )

    # Barre de progression (noyaux restants)
    el['barre_fond'] = ax_atomes.fill_betweenx(
        [-0.5, -0.3], 0, COLS, color='#2c3e50', alpha=0.8
    )
    el['barre_val'],  = ax_atomes.plot([], [], lw=8, color='#e74c3c',
                                        solid_capstyle='butt')

    # Texte demi-vies écoulées
    el['txt_demivie'] = ax_atomes.text(
        COLS / 2, -0.4, "", ha='center', va='center',
        fontsize=8, color='#f39c12', fontweight='bold'
    )

    # Légende atomes
    leg_actif  = mpatches.Patch(color='#e74c3c', label='Noyau radioactif')
    leg_desint = mpatches.Patch(color='#2c3e50', label='Noyau désintégré')
    ax_atomes.legend(handles=[leg_actif, leg_desint],
                     loc='lower right', fontsize=8,
                     facecolor='#1a1a2e', edgecolor='#555',
                     labelcolor='white')

    # Courbes graphiques live
    el['lg_N'],  = ax_N.plot([], [], color='#e74c3c', lw=2, label='Simulation')
    el['cur_N'], = ax_N.plot([], [], 'o', color='#e74c3c', ms=6)
    el['lg_A'],  = ax_A.plot([], [], color='#f39c12', lw=2, label='Simulation')
    el['cur_A'], = ax_A.plot([], [], 'o', color='#f39c12', ms=6)
    ax_N.legend(fontsize=8, loc='upper right')
    ax_A.legend(fontsize=8, loc='upper right')

    # Ligne verticale temps courant
    el['vline_N'], = ax_N.plot([], [], color='gray', lw=1, linestyle=':', alpha=0.7)
    el['vline_A'], = ax_A.plot([], [], color='gray', lw=1, linestyle=':', alpha=0.7)

    # Texte résultats en temps réel (graphique N)
    el['txt_vals'] = ax_N.text(
        0.98, 0.80, "", transform=ax_N.transAxes,
        fontsize=9, va='top', ha='right', color='#1a1a2e',
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#fffbe6',
                  edgecolor='#ddd', alpha=0.92)
    )

    el['flash_alpha'] = [0.0]   # alpha du flash (décroît à chaque frame)

    return el


def suivre(el):
    """Éléments qui bougent (pour l'animateur)."""
    return [el[k] for k in ('pts_actifs', 'pts_desint', 'pts_flash', 'txt_info',
                            'barre_val', 'txt_demivie', 'lg_N', 'cur_N', 'lg_A',
                            'cur_A', 'vline_N', 'vline_A', 'txt_vals')]

# ============================================================
# ÉTAT GLOBAL
# ============================================================

data  = calculer(N0_INIT, T_DEMI_INIT, DUREE_INIT)
setup_axes(data)
elems = creer_elements(data)
anim.ajouter(*suivre(elems))

anim_state = {'frame': 0, 'temps': 0.0, 't_prec': 0.0, 'running': True, 'data': data}

def maj_titre(N0, T_demi):
    lam = np.log(2) / T_demi
    titre.set_text(
        f"Décroissance radioactive — N₀ = {N0}  |  T½ = {T_demi:.1f} s  |  λ = {lam:.3f} s⁻¹"
    )

maj_titre(N0_INIT, T_DEMI_INIT)

# ============================================================
# WIDGETS
# ============================================================

sl_N0  = Slider(ax_sl_N0,  'N₀ (noyaux)', 100, 2000,
                valinit=N0_INIT,     valstep=50,  color='#e74c3c')
sl_T   = Slider(ax_sl_T,   'T½ (s)',       0.5, 20.0,
                valinit=T_DEMI_INIT, valstep=0.5, color='#9b59b6')
sl_dur = Slider(ax_sl_dur, 'Durée (s)',    5.0, 60.0,
                valinit=DUREE_INIT,  valstep=5.0, color='#27ae60')

for curseur in (sl_N0, sl_T, sl_dur):
    anim.curseur(curseur)

btn = sans_blit(Button, ax_btn, '▶ Rejouer', color='#eaf4ff', hovercolor='#c8e6ff')
btn.label.set_fontsize(10); btn.label.set_fontweight('bold')
btn.label.set_color('#1a7acc')

def recalculer(val=None):
    global elems
    N0     = int(sl_N0.val)
    T_demi = sl_T.val
    duree  = sl_dur.val

    d = calculer(N0, T_demi, duree)
    anim_state.update({'frame': 0, 'temps': 0.0, 't_prec': 0.0, 'running': True,
                       'data': d})

    anciens = suivre(elems)
    setup_axes(d)
    elems = creer_elements(d)
    maj_titre(N0, T_demi)
    anim.remplacer(anciens, suivre(elems))

def rejouer(event):
    anim_state['frame']   = 0
    anim_state['temps']   = 0.0
    anim_state['t_prec']  = 0.0
    anim_state['running'] = True

sl_N0.on_changed(recalculer)
sl_T.on_changed(recalculer)
sl_dur.on_changed(recalculer)
btn.on_clicked(rejouer)

# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    if not anim_state['running']:
        return []

    d  = anim_state['data']
    anim_state['temps'] += dt                    # temps réel
    fr = int(anim_state['temps'] / DT)

    if fr >= d['n_pts']:
        anim_state['running'] = False
        fr = d['n_pts'] - 1

    t_actuel  = d['temps'][fr]
    N_actuel  = d['N_sim'][fr]
    A_actuel  = d['A_sim'][fr]
    N0        = d['N0']
    T_demi    = d['T_demi']
    lam       = d['lam']
    N_aff     = elems['N_aff']
    echelle   = elems['echelle']

    # --- Atomes affichés : chacun se désintègre à son propre instant ---
    actif = elems['t_des'] > t_actuel
    elems['pts_actifs'].set_data(elems['pos_x'][actif], elems['pos_y'][actif])
    elems['pts_desint'].set_data(elems['pos_x'][~actif], elems['pos_y'][~actif])

    # Flash sur les atomes qui viennent de se désintégrer
    t_prec = anim_state['t_prec']
    anim_state['t_prec'] = t_actuel
    elems['flash_alpha'][0] = max(0.0, elems['flash_alpha'][0] - 3.75 * dt)
    vient = (elems['t_des'] > t_prec) & (elems['t_des'] <= t_actuel)
    if vient.any():
        elems['pts_flash'].set_data(elems['pos_x'][vient], elems['pos_y'][vient])
        elems['flash_alpha'][0] = 0.9
    elems['pts_flash'].set_alpha(elems['flash_alpha'][0])

    # --- Texte info panneau atomes ---
    demi_vies_ecoulees = t_actuel / T_demi
    pct_restant = N_actuel / N0 * 100 if N0 > 0 else 0
    elems['txt_info'].set_text(
        f"t = {t_actuel:.1f} s   |   N = {N_actuel}   |   {pct_restant:.1f}% restants"
    )

    # Barre de progression
    elems['barre_val'].set_data(
        [0, (N_actuel / N0) * COLS if N0 > 0 else 0],
        [-0.4, -0.4]
    )

    elems['txt_demivie'].set_text(
        f"{demi_vies_ecoulees:.2f} demi-vie(s) écoulée(s)"
    )

    # --- Graphiques ---
    elems['lg_N'].set_data(d['temps'][:fr+1], d['N_sim'][:fr+1])
    elems['lg_A'].set_data(d['temps'][:fr+1], d['A_sim'][:fr+1])
    elems['cur_N'].set_data([t_actuel], [N_actuel])
    elems['cur_A'].set_data([t_actuel], [A_actuel])

    y_max_N = ax_N.get_ylim()[1]
    y_max_A = ax_A.get_ylim()[1]
    elems['vline_N'].set_data([t_actuel, t_actuel], [0, y_max_N])
    elems['vline_A'].set_data([t_actuel, t_actuel], [0, y_max_A])

    # Texte valeurs numériques
    N_theo_t = N0 * np.exp(-lam * t_actuel)
    elems['txt_vals'].set_text(
        f"t = {t_actuel:.2f} s\n"
        f"N simulé  = {N_actuel}\n"
        f"N théorique = {N_theo_t:.0f}\n"
        f"Activité  = {A_actuel:.1f} s⁻¹\n"
        f"Demi-vies = {demi_vies_ecoulees:.2f}"
    )

    return []

# ============================================================
# LANCEMENT
# ============================================================

# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(N0=1000, T=3.0, duree=30.0):
    sl_N0.set_val(N0); sl_T.set_val(T); sl_dur.set_val(duree)
    recalculer()

def ici_N(k):
    """Point de la courbe N(t) après k demi-vies."""
    d = anim_state['data']
    return ax_N, k * d['T_demi'], d['N0'] / 2**k

ETAPES = [
    dict(titre="1. Des noyaux instables",
         texte="Un noyau radioactif est instable : il se désintègre spontanément en un autre noyau en "
               "émettant un rayonnement (α, β⁻, β⁺, γ). Chaque point rouge représente un noyau radioactif ; "
               "il devient gris quand il s'est désintégré.",
         eq=r"${}^{A}_{Z}\mathrm{X} \;\rightarrow\; {}^{A'}_{Z'}\mathrm{Y} + \mathrm{particule}$",
         action=lambda: regler(), cible=lambda: (ax_atomes, COLS / 2, ROWS / 2), duree=13),
    dict(titre="2. Un phénomène aléatoire",
         texte="On ne peut pas prévoir QUAND un noyau donné va se désintégrer : c'est aléatoire. Mais pour "
               "un grand nombre de noyaux, le nombre de noyaux restants suit une loi exponentielle "
               "décroissante (courbe grise).",
         eq=r"$N(t) = N_0\,e^{-\lambda t}$",
         cible=lambda: (ax_N, anim_state['temps'], max(int(np.interp(anim_state['temps'],
                        anim_state['data']['temps'], anim_state['data']['N_sim'])), 1)), duree=14),
    dict(titre="3. La demi-vie",
         texte="La demi-vie t½ est la durée au bout de laquelle la moitié des noyaux présents se sont "
               "désintégrés. Ici t½ = 3 s : à t = 3 s il reste environ 500 noyaux sur 1000.",
         eq=r"$N(t_{1/2}) = \dfrac{N_0}{2}$",
         action=lambda: regler(), cible=lambda: ici_N(1), duree=14),
    dict(titre="4. Après plusieurs demi-vies",
         texte="Au bout de chaque nouvelle demi-vie, il reste la moitié des noyaux restants : N0/2, N0/4, "
               "N0/8... Après 10 demi-vies, il reste environ un millième des noyaux.",
         eq=r"$N(n\,t_{1/2}) = \dfrac{N_0}{2^n}$",
         cible=lambda: ici_N(3), duree=14),
    dict(titre="5. La constante radioactive",
         texte="On double la demi-vie (6 s) : la décroissance est deux fois plus lente. La constante "
               "radioactive λ et la demi-vie sont liées.",
         eq=r"$\lambda = \dfrac{\ln 2}{t_{1/2}}$",
         action=lambda: regler(T=6.0), cible=lambda: ici_N(1), duree=15),
    dict(titre="6. L'activité",
         texte="L'activité A est le nombre de désintégrations par seconde (en becquerels, Bq). Elle est "
               "proportionnelle au nombre de noyaux restants : elle décroît avec la même demi-vie.",
         eq=r"$A(t) = \lambda\,N(t) = A_0\,e^{-\lambda t}$",
         action=lambda: regler(), cible=lambda: (ax_A, 3.0, anim_state['data']['A_theo'][0] / 2),
         duree=14),
    dict(titre="7. Le hasard se voit sur un petit nombre",
         texte="Avec seulement 100 noyaux, la courbe simulée s'écarte nettement de la loi théorique : la "
               "loi exponentielle n'est valable que statistiquement, pour un grand nombre de noyaux.",
         eq=r"$N_0$ petit $\Rightarrow$ fluctuations",
         action=lambda: regler(N0=100), cible=lambda: (ax_N, 6.0, 25.0), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION POUR LES ÉLÈVES
# ============================================================
# 1. À chaque demi-vie, combien de noyaux restent-il ?
#    Vérifiez : N(T½) = N0/2, N(2T½) = N0/4, N(3T½) = N0/8...
# 2. Doublez T½ : la décroissance est-elle deux fois plus lente ?
# 3. Doublez N0 : l'activité initiale A(0) est-elle doublée ?
#    (A = λN → A(0) = λ N0)
# 4. Comparez la courbe simulée (rouge) et théorique (grise) :
#    avec N0 petit (100), les fluctuations sont grandes.
#    Avec N0 grand (2000), elles sont presque invisibles. Pourquoi ?
#    → Loi des grands nombres : la statistique "lisse" les fluctuations.
# 5. Quelle est l'unité de l'activité ? (le becquerel, 1 Bq = 1 désint/s)
# 6. Observez les atomes : peut-on prévoir lequel va se désintégrer ?
#    (non : la désintégration d'un noyau est aléatoire)
# 7. Vérification à la main : N0 = 1000, T½ = 3,0 s
#    λ = ln2 / T½ = 0,231 s⁻¹ ; A(0) = λ N0 ≈ 231 Bq ; N(6 s) = N0/4 = 250