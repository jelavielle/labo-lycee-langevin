# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Analyse de Fourier et filtrage d'un signal périodique
# Niveau : BTS CIEL (C4 : représentation fréquentielle et filtrage)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Théorème de Fourier : un signal périodique de fréquence f est la somme
#   - d'une composante continue ⟨u⟩,
#   - d'un fondamental (fréquence f),
#   - d'harmoniques de fréquences n × f.
# On reconstruit le signal harmonique par harmonique, on lit son spectre
# en amplitude, puis on le fait passer dans un filtre (passe-bas,
# passe-haut, passe-bande) : le filtre agit sur chaque raie du spectre.
#   carré       : A_n = 4E / (nπ)       (n impair)
#   triangle    : A_n = 8E / (n²π²)     (n impair)
#   dent de scie: A_n = 2E / (nπ)       (tous les n)
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

E = 2.0                        # amplitude du signal (V)
F0 = 1000.0                    # fréquence du signal (Hz)
U_MOY = 1.0                    # composante continue (V)
NMAX = 20
FORMES = ['carré', 'triangulaire', 'dent de scie']
FILTRES = ['aucun', 'passe-bas', 'passe-haut', 'passe-bande']
COULS = ['#e74c3c', '#2ecc71', '#9b59b6', '#1abc9c', '#e67e22']
C_IN, C_OUT, C_FI = '#f1c40f', '#00d2ff', '#ff6b81'

def coefficients(forme, n):
    """Amplitude et phase (cosinus) de l'harmonique de rang n."""
    if forme == 'carré':
        return (4 * E / (n * np.pi), -np.pi / 2) if n % 2 else (0.0, 0.0)
    if forme == 'triangulaire':
        return (8 * E / (n * np.pi)**2, 0.0) if n % 2 else (0.0, 0.0)
    return 2 * E / (n * np.pi), (np.pi / 2 if n % 2 else -np.pi / 2)

def ideal(forme, t):
    ph = np.mod(F0 * t, 1.0)
    if forme == 'carré':
        return U_MOY + np.where(ph < 0.5, E, -E)
    if forme == 'triangulaire':
        return U_MOY + E * (1 - 4 * np.abs(ph - 0.5))
    return U_MOY + E * (1 - 2 * np.mod(ph + 0.5, 1.0))

def filtre(nature, f, fc):
    """Transmittance complexe d'un filtre du 1er ordre (passe-bande : ordre 2, Q = 5)."""
    x = f / fc
    if nature == 'passe-bas':
        return 1 / (1 + 1j * x)
    if nature == 'passe-haut':
        return 1j * x / (1 + 1j * x)
    if nature == 'passe-bande':
        Q = 5.0
        return 1 / (1 + 1j * Q * (x - 1 / np.maximum(x, 1e-9)))
    return np.ones_like(x) + 0j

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
titre = fig.suptitle("Analyse de Fourier : spectre d'un signal périodique et filtrage", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_t = fig.add_axes([0.05, 0.56, 0.60, 0.35])
ax_s = fig.add_axes([0.05, 0.20, 0.60, 0.27])
ax_i = fig.add_axes([0.69, 0.20, 0.30, 0.71])
for ax in (ax_t, ax_s):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_t.set_xlim(0, 2.0); ax_t.set_ylim(-2.6, 4.6)
ax_t.set_xlabel("t (ms)", fontsize=9, color='#aaa', labelpad=1)
ax_t.set_ylabel("u (V)", fontsize=9, color='#aaa')
ax_s.set_xlim(-0.3, 20.5); ax_s.set_ylim(0, 2.9)
ax_s.set_xlabel("f (kHz)", fontsize=9, color='#aaa', labelpad=1)
ax_s.set_ylabel("amplitude (V)", fontsize=9, color='#aaa')
ax_s.set_title("Spectre en amplitude : entrée (jaune) et sortie du filtre (bleu)", fontsize=10,
               color='white', pad=4)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)

l_ideal, = ax_t.plot([], [], color='#777', lw=1, ls='--', label='signal réel')
l_somme, = ax_t.plot([], [], color=C_IN, lw=2.2, label='somme des harmoniques')
l_sortie, = ax_t.plot([], [], color=C_OUT, lw=2.0, label='sortie du filtre')
ax_t.legend(fontsize=8, loc='upper right', facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
            ncol=3)
anim.ajouter(l_ideal, l_somme, l_sortie)
c_t, c_s, c_i = Calque(anim, ax_t), Calque(anim, ax_s), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def radio_(rect, noms, actif, titre_):
    a = fig.add_axes(rect)
    a.set_facecolor('#0d0d20')
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_title(titre_, fontsize=9, color='white', pad=3, loc='left')
    r = sans_blit(RadioButtons, a, noms, active=actif, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(9)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio_f = radio_([0.05, 0.02, 0.10, 0.12], FORMES, 0, 'Signal')
radio_k = radio_([0.16, 0.02, 0.10, 0.12], FILTRES, 0, 'Filtre')
a1 = fig.add_axes([0.36, 0.10, 0.20, 0.022]); a1.set_facecolor('#0d0d20')
sl_n = Slider(a1, "rang max", 1, NMAX, valinit=1, valstep=1, color=C_IN)
a2 = fig.add_axes([0.36, 0.05, 0.20, 0.022]); a2.set_facecolor('#0d0d20')
sl_fc = Slider(a2, 'f_c (kHz)', 0.5, 15, valinit=2.0, valstep=0.1, color=C_FI)
for s in (sl_n, sl_fc):
    s.label.set_color('white'); s.valtext.set_color('white')
    anim.curseur(s)
boutons = {}
for k, (cle, txt) in enumerate([('construire', 'Construction auto : oui'), ('harm', 'Harmoniques : oui')]):
    axb = fig.add_axes([0.69, 0.11 - 0.055 * k, 0.14, 0.045])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(9)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'forme': 'carré', 'filtre': 'aucun', 'construire': True, 'harm': True, 'chrono': 0.0}
T_MS = np.linspace(0, 2.0, 800)
TS = T_MS * 1e-3

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    if etat['construire']:
        etat['chrono'] += dt
        if etat['chrono'] > 0.7:                 # une harmonique de plus toutes les 0,7 s
            etat['chrono'] = 0.0
            sl_n.set_val(sl_n.val + 1 if sl_n.val < 15 else 1)
    forme, nat = etat['forme'], etat['filtre']
    N = int(sl_n.val)
    fc = sl_fc.val * 1e3
    rangs = np.arange(1, N + 1)
    A = np.array([coefficients(forme, n)[0] for n in rangs])
    P = np.array([coefficients(forme, n)[1] for n in rangs])
    H = filtre(nat, rangs * F0, fc)
    H0 = filtre(nat, np.array([1e-6]), fc)[0].real if nat in ('aucun', 'passe-bas') else 0.0
    somme = U_MOY + (A[:, None] * np.cos(2 * np.pi * F0 * rangs[:, None] * TS + P[:, None])).sum(0)
    sortie = U_MOY * H0 + (np.abs(H)[:, None] * A[:, None] *
                          np.cos(2 * np.pi * F0 * rangs[:, None] * TS + P[:, None] + np.angle(H)[:, None])
                          ).sum(0)
    l_ideal.set_data(T_MS, ideal(forme, TS))
    l_somme.set_data(T_MS, somme)
    l_sortie.set_data(T_MS, sortie) if nat != 'aucun' else l_sortie.set_data([], [])

    c = c_t
    c.debut()
    if etat['harm']:
        j = 0
        for n, a, p in zip(rangs, A, P):
            if a > 1e-9 and j < 5:
                c.ligne(T_MS, U_MOY + a * np.cos(2 * np.pi * F0 * n * TS + p), color=COULS[j], lw=1,
                        alpha=0.55)
                j += 1
    c.hligne(U_MOY, color='#e74c3c', lw=0.8, ls=':')
    c.fin()

    # --- Spectre
    c = c_s
    c.debut()
    c.ligne([0, 0], [0, U_MOY], color=C_IN, lw=4)
    c.texte(0, U_MOY + 0.07, '⟨u⟩', color=C_IN, fontsize=8, ha='center')
    for n, a in zip(rangs, A):
        if a > 1e-9:
            c.ligne([n - 0.12, n - 0.12], [0, a], color=C_IN, lw=4)
    if nat != 'aucun':
        ff = np.linspace(0.01, 20.5, 400) * 1e3
        c.ligne(ff / 1e3, np.abs(filtre(nat, ff, fc)) * 2.6, color=C_FI, lw=1.5, ls='--')
        c.texte(20.3, 2.65, '|T| (échelle : 1 en haut)', color=C_FI, fontsize=8, ha='right')
        c.ligne([0.12, 0.12], [0, U_MOY * H0], color=C_OUT, lw=4)
        for n, a, h in zip(rangs, A, H):
            if a > 1e-9:
                c.ligne([n + 0.12, n + 0.12], [0, a * abs(h)], color=C_OUT, lw=4)
        c.vligne(fc / 1e3, color=C_FI, lw=1, ls=':')
    for n, a in zip(rangs[:7], A[:7]):
        if a > 1e-9:
            c.texte(n, -0.25, 'fondamental' if n == 1 else f'h{n}', color='#aaa', fontsize=7.5,
                    ha='center', va='top', clip_on=False)
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    form = {'carré': r"$A_n = \dfrac{4E}{n\pi}\ \ (n\ \mathrm{impair})$",
            'triangulaire': r"$A_n = \dfrac{8E}{n^2\pi^2}\ \ (n\ \mathrm{impair})$",
            'dent de scie': r"$A_n = \dfrac{2E}{n\pi}\ \ (\mathrm{tout}\ n)$"}[forme]
    P_tot = U_MOY**2 + (A**2).sum() / 2
    P_inf = U_MOY**2 + E**2 * {'carré': 1, 'triangulaire': 1 / 3, 'dent de scie': 1 / 3}[forme]
    lignes = [
        ("Théorème de Fourier", C_IN, 11, 'bold', False),
        (r"$u(t) = \langle u\rangle + \sum_{n \geq 1} A_n \cos(2\pi\, n f\, t + \varphi_n)$", 'white', 12.5,
         'normal', True),
        (f"signal {forme} : f = 1 kHz, E = 2 V, ⟨u⟩ = 1 V", '#ccc', 9.5, 'normal', False),
        (form, 'white', 13, 'normal', True),
        ("", None, 0, '', False),
        (f"Somme jusqu'au rang {N} : raies à 1, 2, 3 … {N} kHz", 'white', 10, 'bold', False),
        ("fondamental : A₁ = " + fmt(A[0]) + " V à f = 1 kHz", '#ccc', 9.5, 'normal', False),
        (f"puissance transportée : {100 * P_tot / P_inf:.1f} % du total".replace('.', ','), '#2ecc71', 10,
         'bold', False),
        ("Plus on ajoute d'harmoniques, plus la somme ressemble", '#ccc', 9.5, 'normal', False),
        ("au signal : les fronts raides demandent des harmoniques élevés.", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
    ]
    if nat == 'aucun':
        lignes += [("Choisissez un filtre pour voir son effet sur le spectre.", '#888', 9.5, 'normal', False)]
    else:
        lignes += [
            (f"Filtre {nat} (f_c = {fmt(sl_fc.val, 1)} kHz)", C_FI, 11, 'bold', False),
            ("Le filtre multiplie chaque raie par |T(f)| :", '#ccc', 9.5, 'normal', False),
            (r"$A_{n,\,sortie} = |T(n f)| \times A_{n,\,entrée}$", 'white', 13, 'normal', True),
            ({'passe-bas': "il garde ⟨u⟩ et les basses fréquences : la sortie est lissée.",
              'passe-haut': "il supprime ⟨u⟩ et atténue le fondamental : il garde les fronts.",
              'passe-bande': "il ne garde qu'une bande autour de f_c : on isole une harmonique !"}[nat],
             '#ccc', 9.5, 'normal', False),
        ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.085 if maths else 0.05
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_forme(label):
    etat['forme'] = label

def on_filtre(label):
    etat['filtre'] = label

def basculer(cle):
    etat[cle] = not etat[cle]
    nom = {'construire': 'Construction auto', 'harm': 'Harmoniques'}[cle]
    boutons[cle].label.set_text(nom + ' : ' + ('oui' if etat[cle] else 'non'))

radio_f.on_clicked(on_forme)
radio_k.on_clicked(on_filtre)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(forme=0, filtre=0, n=1, fc=2.0, construire=False, harm=True):
    if etat['forme'] != FORMES[forme]:
        radio_f.set_active(forme)
    if etat['filtre'] != FILTRES[filtre]:
        radio_k.set_active(filtre)
    if etat['construire'] != construire:
        basculer('construire')
    if etat['harm'] != harm:
        basculer('harm')
    if sl_n.val != n:
        sl_n.set_val(n)
    if sl_fc.val != fc:
        sl_fc.set_val(fc)

ETAPES = [
    dict(titre="1. Un signal carré",
         texte="Le signal carré (pointillés) a une fréquence de 1 kHz, une amplitude E = 2 V et une valeur moyenne "
               "de 1 V. Fourier affirme qu'on peut l'obtenir en additionnant des sinusoïdes.",
         eq=r"$u(t) = \langle u\rangle + \sum_{n \geq 1} A_n \cos(2\pi\,n f\,t + \varphi_n)$",
         action=lambda: regler(n=1), cible=lambda: (ax_t, 0.25, 3.0), duree=12),
    dict(titre="2. Le fondamental",
         texte="La première sinusoïde, de même fréquence que le signal (1 kHz), est le fondamental. Seule, elle "
               "donne déjà l'allure générale du signal.",
         eq=r"$A_1 = \dfrac{4E}{\pi} \approx 2{,}55\ \mathrm{V}$",
         cible=lambda: (ax_s, 1, 2.55), duree=11),
    dict(titre="3. Les harmoniques",
         texte="On ajoute les harmoniques de rang 3, 5, 7… (fréquences 3, 5, 7 kHz). Pour un carré, les "
               "harmoniques de rang pair sont nulles et les amplitudes décroissent en 1/n.",
         eq=r"$A_n = \dfrac{4E}{n\pi}\ \ (n\ \mathrm{impair})$",
         action=lambda: regler(n=7), cible=lambda: (ax_s, 5, 0.6), duree=13),
    dict(titre="4. La construction du signal",
         texte="Plus on ajoute d'harmoniques, plus la somme (jaune) se rapproche du carré : les fronts raides "
               "demandent des harmoniques de rang élevé.",
         eq=r"$\mathrm{fronts\ raides} \;\Leftrightarrow\; \mathrm{harmoniques\ élevés}$",
         action=lambda: regler(n=1, construire=True), cible=lambda: (ax_t, 0.5, 1.0), duree=14),
    dict(titre="5. Le spectre en amplitude",
         texte="Le spectre représente chaque composante par une raie : la composante continue à f = 0, le "
               "fondamental à f, les harmoniques à n f. La hauteur est l'amplitude.",
         eq=r"$\mathrm{raies\ à}\ 0,\ f,\ 2f,\ 3f,\ \ldots$",
         action=lambda: regler(n=15), cible=lambda: (ax_s, 0.5, 0.5, 'axes'), duree=12),
    dict(titre="6. Le triangle : un spectre plus « pauvre »",
         texte="Pour un signal triangulaire, les amplitudes décroissent en 1/n² : très vite. Quelques harmoniques "
               "suffisent : l'encombrement spectral est plus faible.",
         eq=r"$A_n = \dfrac{8E}{n^2\pi^2}\ \ (n\ \mathrm{impair})$",
         action=lambda: regler(forme=1, n=5), cible=lambda: (ax_t, 0.5, 3.0), duree=12),
    dict(titre="7. Un filtre passe-bas",
         texte="Un filtre multiplie chaque raie par |T(f)|. Le passe-bas (f_c = 1,5 kHz) conserve ⟨u⟩ et le "
               "fondamental mais atténue fortement les harmoniques : la sortie (bleue) est arrondie.",
         eq=r"$A_{n,\,sortie} = |T(n f)| \times A_{n,\,entrée}$",
         action=lambda: regler(n=15, filtre=1, fc=1.5), cible=lambda: (ax_s, 3, 0.5), duree=14),
    dict(titre="8. Un filtre passe-haut",
         texte="Le passe-haut supprime la composante continue et atténue le fondamental : il ne reste que les "
               "variations rapides, les fronts du signal.",
         eq=r"$|T(0)| = 0 \;\Rightarrow\; \langle s \rangle = 0$",
         action=lambda: regler(n=15, filtre=2, fc=3.0), cible=lambda: (ax_s, 0, 0.3), duree=12),
    dict(titre="9. Isoler une harmonique",
         texte="Un passe-bande sélectif centré sur 3 kHz ne laisse passer que l'harmonique de rang 3 : à partir "
               "d'un carré, on obtient une sinusoïde de fréquence 3 kHz.",
         eq=r"$f_0 = 3\ \mathrm{kHz} \;\Rightarrow\; s(t) \approx A_3 \cos(2\pi \times 3f\,t + \varphi_3)$",
         action=lambda: regler(n=15, filtre=3, fc=3.0), cible=lambda: (ax_s, 3, 0.85), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Signal carré : quels rangs d'harmoniques sont présents ? Calculez A₁ et A₃.
# 2. Pourquoi le triangle se reconstruit-il plus vite que le carré ?
# 3. Combien d'harmoniques faut-il pour transporter 95 % de la puissance ?
#    (encombrement spectral)
# 4. Passe-bas avec f_c = 1,5 kHz : que reste-t-il du carré ?
# 5. Passe-bande centré sur 3 kHz : on obtient une sinusoïde. Laquelle ?
# 6. Passe-haut : que devient la composante continue ?
