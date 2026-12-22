# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Décrire un mouvement — référentiel, trajectoire, vecteur vitesse
# Niveau : Seconde (C3 : décrire un mouvement)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Chronophotographie : positions M_0, M_1, ... à intervalles de temps Δt
# réguliers. Le vecteur vitesse au point M_i est approché par :
#       v_i = M_i M_(i+1) / Δt     (direction : tangente à la trajectoire)
# Nature du mouvement :
#   - trajectoire : rectiligne, circulaire ou curviligne ;
#   - vitesse : uniforme (norme constante), accéléré ou ralenti.
# Variation du vecteur vitesse : Δv = v_(i+1) − v_i  (nulle si le mouvement
# est rectiligne uniforme).
# Relativité du mouvement : la valve d'une roue de vélo décrit un cercle dans
# le référentiel du vélo, mais une cycloïde dans le référentiel terrestre.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

CAS = ['Voiture : vitesse constante', 'Voiture qui freine', 'Voiture qui accélère', 'Manège',
       'Ballon lancé', 'Valve d\'une roue de vélo']
G = 9.81
R_ROUE = 0.35

def position(cas, t, ref):
    """Position (x, y) en m à la date t."""
    if cas == CAS[0]:
        return 2 + 10 * t, 2 + 0 * t
    if cas == CAS[1]:
        tt = np.minimum(t, 5)
        return 2 + 15 * tt - 1.5 * tt**2, 2 + 0 * t
    if cas == CAS[2]:
        return 2 + 1.6 * t**2, 2 + 0 * t
    if cas == CAS[3]:
        w = 2 * np.pi / 4.0
        return 20 + 8 * np.cos(w * t), 9 + 8 * np.sin(w * t)
    if cas == CAS[4]:
        return 2 + 8 * t, 1 + 13 * t - 0.5 * G * t**2
    raise ValueError(cas)

K_VELO = 4.0 / R_ROUE                               # échelle d'affichage de la roue

def position_velo(t, ref):
    w = 2 * np.pi                                   # un tour par seconde
    R = 4.0                                         # rayon affiché
    v = w * R
    x = (1 + v * t - R * np.sin(w * t)) if ref == 'terrestre' else 20 - R * np.sin(w * t)
    y = (R - R * np.cos(w * t)) + 0.5 if ref == 'terrestre' else 9 - R * np.cos(w * t)
    return x, y

def fmt(v, n=1):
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
titre = fig.suptitle("Décrire un mouvement : chronophotographie et vecteur vitesse", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.03, 0.26, 0.62, 0.66])
ax_v = fig.add_axes([0.06, 0.05, 0.30, 0.15])
ax_i = fig.add_axes([0.68, 0.05, 0.31, 0.87])
ax_s.set_facecolor('#080818')
ax_s.tick_params(colors='#aaa', labelsize=8)
ax_s.grid(True, alpha=0.12, color='#444')
for sp in ax_s.spines.values(): sp.set_edgecolor('#333')
ax_s.set_xlim(0, 40); ax_s.set_ylim(-1, 19); ax_s.set_aspect('equal')
ax_s.set_xlabel("x (m)", fontsize=9, color='#aaa', labelpad=1)
ax_s.set_ylabel("y (m)", fontsize=9, color='#aaa')
ax_v.set_facecolor('#080818')
ax_v.tick_params(colors='#aaa', labelsize=7.5)
ax_v.grid(True, alpha=0.15, color='#444')
for sp in ax_v.spines.values(): sp.set_edgecolor('#333')
ax_v.set_title("Norme de la vitesse aux points M_i", fontsize=9, color='white', pad=3)
ax_v.set_xlabel("i", fontsize=8, color='#aaa', labelpad=0)
ax_v.set_ylabel("v (m/s)", fontsize=8, color='#aaa')
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
objet, = ax_s.plot([], [], 'o', color='#f39c12', ms=12, mec='white', mew=1.5, zorder=8)
barres, = ax_v.plot([], [], 'o-', color='#2ecc71', ms=5, lw=1.2)
anim.ajouter(objet, barres)
c_s, c_v, c_i = Calque(anim, ax_s), Calque(anim, ax_v), Calque(anim, ax_i)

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

radio = radio_([0.39, 0.04, 0.15, 0.17], CAS, 0, 'mouvement')
radio_r = radio_([0.55, 0.12, 0.10, 0.09], ['terrestre', 'vélo'], 0, 'référentiel')
boutons = {}
for k, (cle, txt) in enumerate([('vecteurs', 'Vecteurs vitesse : oui'), ('delta', 'Variation Δv : non')]):
    axb = fig.add_axes([0.55, 0.075 - 0.04 * k, 0.10, 0.035])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(7.5)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'cas': CAS[0], 'ref': 'terrestre', 't': 0.0, 'vecteurs': True, 'delta': False}
DT = {CAS[0]: 0.3, CAS[1]: 0.4, CAS[2]: 0.4, CAS[3]: 0.25, CAS[4]: 0.2, CAS[5]: 0.0625}
DUREE = {CAS[0]: 3.6, CAS[1]: 5.0, CAS[2]: 4.6, CAS[3]: 4.0, CAS[4]: 2.6, CAS[5]: 1.5}
KV = {CAS[0]: 0.3, CAS[1]: 0.3, CAS[2]: 0.3, CAS[3]: 0.3, CAS[4]: 0.3, CAS[5]: 0.08}   # longueur des flèches

def pos(t):
    if etat['cas'] == CAS[5]:
        return position_velo(t, etat['ref'])
    return position(etat['cas'], t, etat['ref'])

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    cas = etat['cas']
    D, pas = DUREE[cas], DT[cas]
    vitesse_anim = 0.25 if cas == CAS[5] else 1.0
    etat['t'] += dt * vitesse_anim
    if etat['t'] > D + 1.5 * vitesse_anim:
        etat['t'] = 0.0
    t = min(etat['t'], D)
    ti = np.arange(0, D + 1e-9, pas)
    X, Y = pos(ti)
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    n = int(t / pas) + 1
    x, y = pos(t)
    objet.set_data([float(x)], [float(y)])
    V = np.hypot(np.diff(X), np.diff(Y)) / pas
    kv = KV[cas]
    if cas == CAS[5]:
        V = V / K_VELO                               # retour à l'échelle réelle (roue de 35 cm)
    barres.set_data(np.arange(len(V))[:max(n - 1, 0)], V[:max(n - 1, 0)])

    c = c_s
    c.debut()
    if cas == CAS[5]:
        if etat['ref'] == 'terrestre':
            xc = 1 + 2 * np.pi * 4.0 * t
            th = np.linspace(0, 2 * np.pi, 60)
            c.ligne(xc + 4 * np.cos(th), 4.5 + 4 * np.sin(th), color='#7f8c8d', lw=2)
            c.ligne([xc], [4.5], 'o', color='#7f8c8d', ms=5)
        else:
            th = np.linspace(0, 2 * np.pi, 60)
            c.ligne(20 + 4 * np.cos(th), 9 + 4 * np.sin(th), color='#7f8c8d', lw=2)
            c.ligne([20], [9], 'o', color='#7f8c8d', ms=5)
    c.hligne(0.5 if cas == CAS[5] else 1.3, color='#555', lw=1.5)
    c.ligne(X[:n], Y[:n], 'o', color='#f1c40f', ms=5, zorder=5)
    for k in range(min(n, len(X))):
        if k < 12 or k == n - 1:
            c.texte(X[k], Y[k] - 0.9, f"M{k}", color='#aaa', fontsize=7, ha='center', va='top', clip_on=True)
    if etat['vecteurs']:
        for k in range(min(n - 1, len(X) - 1)):
            vx, vy = (X[k + 1] - X[k]) / pas, (Y[k + 1] - Y[k]) / pas
            c.fleche(X[k], Y[k], X[k] + vx * kv, Y[k] + vy * kv, color='#2ecc71', lw=1.6,
                     taille=9, zorder=6)
    if etat['delta'] and n >= 4:
        k = min(n - 3, len(X) - 3)
        v1 = np.array([X[k + 1] - X[k], Y[k + 1] - Y[k]]) / pas * kv
        v2 = np.array([X[k + 2] - X[k + 1], Y[k + 2] - Y[k + 1]]) / pas * kv
        o = np.array([X[k + 1], Y[k + 1]])
        c.fleche(o[0], o[1], o[0] + v1[0], o[1] + v1[1], color='#2ecc71', lw=1.4, taille=8, ls='--', zorder=7)
        c.fleche(o[0], o[1], o[0] + v2[0], o[1] + v2[1], color='#2ecc71', lw=1.4, taille=8, zorder=7)
        c.fleche(o[0] + v1[0], o[1] + v1[1], o[0] + v2[0], o[1] + v2[1], color='#e74c3c', lw=2.2, taille=10,
                 zorder=8)
        c.texte(o[0] + v2[0], o[1] + v2[1] + 0.6, 'Δv', color='#e74c3c', fontsize=10, fontweight='bold', zorder=8)
    c.texte(0.5, 18.3, f"Δt = {fmt(pas, 2)} s entre deux positions", color='#ccc', fontsize=9, va='top')
    c.fin()
    if len(V):
        if abs(ax_v.get_xlim()[1] - len(V)) > 0.5 or ax_v.get_ylim()[1] < V.max() * 1.05 or \
                ax_v.get_ylim()[1] > V.max() * 1.6 + 1:
            ax_v.set_xlim(-0.5, len(V) - 0.5)
            ax_v.set_ylim(0, V.max() * 1.25 + 0.5)
            anim.tout_redessiner()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    if cas in (CAS[0], CAS[1], CAS[2]):
        traj = 'RECTILIGNE'
    elif cas == CAS[3] or (cas == CAS[5] and etat['ref'] == 'vélo'):
        traj = 'CIRCULAIRE'
    else:
        traj = 'CURVILIGNE'
    if len(V) > 2:
        dv = V[-1] - V[0]
        if cas == CAS[1]:
            dv = V[min(10, len(V) - 1)] - V[0]
        nat = 'UNIFORME' if abs(dv) < 0.05 * V.max() else ('ACCÉLÉRÉ' if dv > 0 else 'RALENTI')
    else:
        nat = ''
    if cas == CAS[4]:
        nat = 'ralenti puis accéléré'
    if cas == CAS[5] and etat['ref'] == 'terrestre':
        nat = 'non uniforme'
    vm = np.sum(np.hypot(np.diff(X), np.diff(Y))) / (ti[-1] - ti[0]) / (K_VELO if cas == CAS[5] else 1)
    k = max(min(n - 2, len(V) - 1), 0)
    lignes = [
        ("Nature du mouvement", '#f1c40f', 11, 'bold', False),
        (f"trajectoire {traj}", 'white', 11, 'bold', False),
        (f"mouvement {nat}" if nat else "", 'white', 11, 'bold', False),
        (f"(dans le référentiel {etat['ref']})" if cas == CAS[5] else "(dans le référentiel terrestre)", '#aaa', 9,
         'normal', False),
        ("", None, 0, '', False),
        ("Vecteur vitesse au point M_i", '#2ecc71', 11, 'bold', False),
        (r"$v_i = \dfrac{M_i M_{i+1}}{\Delta t}$", 'white', 14, 'normal', True),
        ("direction : tangente à la trajectoire ; sens : celui du", '#ccc', 9.5, 'normal', False),
        ("mouvement ; norme : la valeur de la vitesse (flèche verte)", '#ccc', 9.5, 'normal', False),
        (f"au point M{k} : v = {fmt(V[k] if len(V) else 0, 1)} m/s" + ("  (roue réelle)" if cas == CAS[5] else ""),
         'white', 10, 'bold', False),
        ("", None, 0, '', False),
        ("Vitesse moyenne", '#f1c40f', 11, 'bold', False),
        (r"$v_{moy} = \dfrac{d}{\Delta t} = %s\ \mathrm{m/s} = %s\ \mathrm{km/h}$" % (fmt(vm), fmt(vm * 3.6, 0)),
         'white', 13, 'normal', True),
        ("", None, 0, '', False),
    ]
    if etat['delta']:
        lignes += [("Variation du vecteur vitesse", '#e74c3c', 11, 'bold', False),
                   (r"$\Delta\vec{v} = \vec{v}_{i+1} - \vec{v}_i$", 'white', 13, 'normal', True),
                   ("Δv est nul seulement pour un mouvement rectiligne uniforme.", '#ccc', 9.5, 'normal', False)]
    if cas == CAS[5]:
        lignes += [("Relativité du mouvement", '#f1c40f', 11, 'bold', False),
                   ("Pour le cycliste, la valve tourne en rond ;", '#ccc', 9.5, 'normal', False),
                   ("pour un piéton sur le trottoir, elle décrit une cycloïde !", '#ccc', 9.5, 'normal', False)]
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

def on_cas(label):
    etat['cas'] = label
    etat['t'] = 0.0

def on_ref(label):
    etat['ref'] = label
    etat['t'] = 0.0

def basculer(cle):
    etat[cle] = not etat[cle]
    nom = {'vecteurs': 'Vecteurs vitesse', 'delta': 'Variation Δv'}[cle]
    boutons[cle].label.set_text(nom + ' : ' + ('oui' if etat[cle] else 'non'))

radio.on_clicked(on_cas)
radio_r.on_clicked(on_ref)
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(k=0, ref=0, vecteurs=True, delta=False):
    radio.set_active(k)
    radio_r.set_active(ref)
    on_cas(CAS[k])
    for cle, v in (('vecteurs', vecteurs), ('delta', delta)):
        if etat[cle] != v:
            basculer(cle)

def objet_():
    x, y = pos(min(etat['t'], DUREE[etat['cas']]))
    return ax_s, float(x), float(y)

ETAPES = [
    dict(titre="1. Système et référentiel",
         texte="On étudie le mouvement d'une voiture (le système), modélisée par un point. Pour décrire un "
               "mouvement, on choisit un référentiel : ici le sol, le référentiel terrestre.",
         eq=r"$\mathrm{système} + \mathrm{référentiel} \;\rightarrow\; \mathrm{mouvement}$",
         action=lambda: regler(0, vecteurs=False), cible=objet_, duree=11),
    dict(titre="2. La chronophotographie",
         texte="On repère les positions M₀, M₁, M₂… à intervalles de temps Δt égaux. L'ensemble des positions "
               "forme la trajectoire : ici une droite, le mouvement est rectiligne.",
         eq=r"$M_0,\ M_1,\ M_2,\ \ldots\ \mathrm{tous\ les}\ \Delta t$",
         cible=lambda: (ax_s, 12, 2), duree=11),
    dict(titre="3. Uniforme, accéléré ou ralenti ?",
         texte="Les positions sont régulièrement espacées : la voiture parcourt la même distance pendant chaque Δt, "
               "le mouvement est uniforme.",
         eq=r"$M_iM_{i+1} = \mathrm{constante} \;\Rightarrow\; \mathrm{uniforme}$",
         cible=lambda: (ax_v, 0.5, 0.5, 'axes'), duree=11),
    dict(titre="4. Le vecteur vitesse",
         texte="Le vecteur vitesse au point M_i a pour direction la tangente à la trajectoire, pour sens celui du "
               "mouvement, et pour norme la valeur de la vitesse.",
         eq=r"$v_i = \dfrac{M_iM_{i+1}}{\Delta t}$",
         action=lambda: regler(0), cible=lambda: (ax_i, 0.4, 0.6, 'axes'), duree=12),
    dict(titre="5. Un mouvement ralenti",
         texte="Quand la voiture freine, les positions se resserrent et les vecteurs vitesse raccourcissent : le "
               "mouvement est rectiligne ralenti.",
         eq=r"$M_iM_{i+1}\ \searrow \;\Rightarrow\; v\ \searrow$",
         action=lambda: regler(1), cible=objet_, duree=12),
    dict(titre="6. Un mouvement circulaire uniforme",
         texte="Sur le manège, la valeur de la vitesse est constante, mais la direction du vecteur vitesse change "
               "sans cesse : le vecteur vitesse varie (flèche rouge Δv, dirigée vers le centre).",
         eq=r"$\Delta\vec{v} = \vec{v}_{i+1} - \vec{v}_i \neq \vec{0}$",
         action=lambda: regler(3, delta=True), cible=lambda: (ax_s, 20, 9), duree=14),
    dict(titre="7. Le ballon lancé",
         texte="La trajectoire est courbe (curviligne). La vitesse diminue pendant la montée, est minimale au "
               "sommet, puis augmente pendant la descente.",
         eq=r"$v\ \mathrm{minimale\ au\ sommet}$",
         action=lambda: regler(4), cible=lambda: (ax_v, 0.5, 0.3, 'axes'), duree=12),
    dict(titre="8. La relativité du mouvement",
         texte="Dans le référentiel du vélo, la valve de la roue décrit un cercle.",
         eq=r"$\mathrm{référentiel\ du\ vélo} : \mathrm{trajectoire\ circulaire}$",
         action=lambda: regler(5, ref=1), cible=lambda: (ax_s, 20, 9), duree=11),
    dict(titre="9. … et dans le référentiel terrestre",
         texte="Pour un observateur sur le trottoir, la même valve décrit une courbe en arches, une cycloïde : le "
               "mouvement dépend du référentiel choisi.",
         eq=r"$\mathrm{référentiel\ terrestre} : \mathrm{cycloïde}$",
         action=lambda: regler(5, ref=0), cible=objet_, duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Pour chaque mouvement, décrivez la trajectoire et la variation de vitesse.
# 2. Voiture qui freine : comment évoluent les distances entre deux positions ?
# 3. Manège : la vitesse est constante en norme. Le vecteur vitesse est-il
#    constant ? (Affichez Δv.)
# 4. Ballon : où la vitesse est-elle minimale ?
# 5. Vélo : comparez la trajectoire de la valve dans les deux référentiels.
