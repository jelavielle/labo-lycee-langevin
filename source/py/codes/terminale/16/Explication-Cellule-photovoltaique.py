# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Rendement d'une cellule photovoltaïque (TP 20 virtuel)
# Niveau : Terminale spécialité (chapitre 16)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# Montage du TP : la cellule éclairée alimente un rhéostat R ;
# un voltmètre mesure U, un ampèremètre mesure I.
#   Puissance électrique :   P = U × I
#   Puissance lumineuse  :   P_lum = E × S   (E : éclairement en W/m²)
#   Rendement            :   η = P_max / P_lum
#   Conversion luxmètre  :   150 lux ↔ 10 W/m²
#
# MODÈLE (pour le professeur) : I = Icc − I0·(e^(U/a) − 1) avec
#   Icc = 0,1 mA par W/m² et a = 1,0 V (ajusté sur les valeurs du TP :
#   Icc ≈ 60 mA, Uco ≈ 5,0 V, Pmax ≈ 165 mW à E = 600 W/m²).
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox

# ============================================================
# PARAMÈTRES
# ============================================================

S = 25e-4                    # surface de la cellule (m²) = 25 cm²
A_V = 1.0                    # paramètre de la diode (V)
I0 = 60 * np.exp(-5.0)       # courant de saturation (mA)
E_INIT, R_INIT = 600, 120    # éclairement (W/m²) et résistance (Ω) initiaux
U_MAX, I_MAX, P_MAX = 6.0, 110, 330

def courbe_I(U, E):
    """Intensité (mA) débitée par la cellule sous la tension U (V)."""
    return np.maximum(0.1 * E - I0 * (np.exp(np.asarray(U) / A_V) - 1), 0)

def point_fonctionnement(R, E):
    """Tension et intensité quand la cellule débite dans R : I(U) = U / R."""
    if R <= 0:
        return 0.0, 0.1 * E
    bas, haut = 0.0, A_V * np.log(0.1 * E / I0 + 1)          # entre 0 et Uco
    for _ in range(60):
        U = (bas + haut) / 2
        if courbe_I(U, E) > 1000 * U / R:                     # I(U) > U/R (en mA)
            bas = U
        else:
            haut = U
    U = (bas + haut) / 2
    return U, float(courbe_I(U, E))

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
titre = fig.suptitle("TP virtuel : rendement d'une cellule photovoltaïque",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_c = fig.add_axes([0.02, 0.30, 0.36, 0.62])
ax_I = fig.add_axes([0.44, 0.62, 0.30, 0.29])
ax_P = fig.add_axes([0.44, 0.24, 0.30, 0.29])
ax_tab = fig.add_axes([0.78, 0.24, 0.21, 0.67])

# --- Circuit (décor fixe)
ax_c.set_xlim(0, 10); ax_c.set_ylim(0, 8.6); ax_c.axis('off')
ax_c.set_title("Montage", fontsize=10, color='white', pad=4)
FIL = dict(color='#bbb', lw=2, zorder=1)
BOUCLE = np.array([(3.0, 4.85), (9, 4.85), (9, 1), (1, 1), (1, 4.85), (1.0, 4.85)])
ax_c.plot(*zip(*[(3.0, 4.85), (9, 4.85), (9, 1), (1, 1), (1, 4.85)]), **FIL)
ax_c.plot([3, 3, 2.45], [4.85, 2.6, 2.6], **FIL)               # branche du voltmètre
ax_c.plot([1, 1.55], [2.6, 2.6], **FIL)
ax_c.add_patch(mpl.patches.Rectangle((1.0, 4.6), 2.0, 0.5, facecolor='#1b2a4a',
                                     edgecolor='#5dade2', lw=2, zorder=3))
for xg in np.arange(1.15, 3.0, 0.25):
    ax_c.plot([xg, xg], [4.62, 5.08], color='#3d5a8a', lw=1, zorder=4)
ax_c.text(2.0, 4.25, "cellule PV (S = 25 cm²)", color='#5dade2', fontsize=8.5, ha='center',
          va='top', zorder=5)
ax_c.text(0.75, 4.85, '−', color='white', fontsize=12, ha='center', va='center')
ax_c.text(3.25, 5.1, '+', color='white', fontsize=12, ha='center', va='center')
for (x, y, nom) in ((2.0, 2.6, 'V'), (5.5, 4.85, 'A')):
    ax_c.add_patch(mpl.patches.Circle((x, y), 0.45, facecolor='#0a0a18', edgecolor='white',
                                      lw=2, zorder=3))
    ax_c.text(x, y, nom, color='white', fontsize=12, fontweight='bold', ha='center',
              va='center', zorder=4)
ax_c.add_patch(mpl.patches.Rectangle((8.7, 2.1), 0.6, 1.8, facecolor='#2c2c3a',
                                     edgecolor='white', lw=2, zorder=3))
ax_c.annotate('', xy=(9.7, 3.9), xytext=(8.3, 2.1),
              arrowprops=dict(arrowstyle='->', color='white', lw=1.5), zorder=4)
ax_c.text(9.75, 2.0, 'rhéostat R', color='#ccc', fontsize=8.5, ha='right', va='top')
ax_c.add_patch(mpl.patches.Circle((2.0, 7.7), 0.45, facecolor='#f9e79f', edgecolor='#aaa',
                                  lw=1.5, zorder=3))
ax_c.text(2.7, 7.7, 'lampe', color='#ccc', fontsize=8.5, va='center')
c_c = Calque(anim, ax_c)
porteurs, = ax_c.plot([], [], 'o', color='#f1c40f', ms=5, zorder=6)
anim.ajouter(porteurs)

# --- Caractéristique I(U) et puissance P(U)
for ax, t, yl, ym in ((ax_I, "Caractéristique I = f(U) de la cellule", "I (mA)", I_MAX),
                      (ax_P, "Puissance électrique P = U × I", "P (mW)", P_MAX)):
    ax.set_facecolor('#080818')
    ax.set_title(t, fontsize=10, color='white', pad=4)
    ax.set_xlim(0, U_MAX); ax.set_ylim(0, ym)
    ax.set_ylabel(yl, fontsize=9, color='#aaa')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_P.set_xlabel("U (V)", fontsize=9, color='#aaa')
ax_I.tick_params(labelbottom=False)
lig_I, = ax_I.plot([], [], color='#5dade2', lw=2.2)
lig_P, = ax_P.plot([], [], color='#e67e22', lw=2.2)
mes_I, = ax_I.plot([], [], 'x', color='white', ms=8, mew=2)
mes_P, = ax_P.plot([], [], 'x', color='white', ms=8, mew=2)
anim.ajouter(lig_I, lig_P, mes_I, mes_P)
c_I, c_P = Calque(anim, ax_I), Calque(anim, ax_P)

# --- Tableau de mesures et résultats
ax_tab.set_facecolor('#0d0d20')
ax_tab.set_xticks([]); ax_tab.set_yticks([])
for sp in ax_tab.spines.values(): sp.set_edgecolor('#333')
c_tab = Calque(anim, ax_tab)

# ============================================================
# WIDGETS
# ============================================================

ax_sR = fig.add_axes([0.11, 0.19, 0.25, 0.025])
ax_sE = fig.add_axes([0.11, 0.14, 0.25, 0.025])
for a in (ax_sR, ax_sE):
    a.set_facecolor('#0d0d20')
sl_R = Slider(ax_sR, 'Rhéostat R (Ω)', 0, 400, valinit=R_INIT, valstep=2, color='#9b59b6')
sl_E = Slider(ax_sE, 'Éclairement E (W/m²)', 100, 1000, valinit=E_INIT, valstep=50,
              color='#f1c40f')
for sl in (sl_R, sl_E):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

ax_b1 = fig.add_axes([0.44, 0.08, 0.13, 0.06])
ax_b2 = fig.add_axes([0.59, 0.08, 0.13, 0.06])
ax_b3 = fig.add_axes([0.78, 0.08, 0.10, 0.06])
btn_mes = sans_blit(Button, ax_b1, 'Relever la mesure', color='#1f4e79', hovercolor='#2e6da4')
btn_eff = sans_blit(Button, ax_b2, 'Effacer les mesures', color='#333344', hovercolor='#444466')
btn_max = sans_blit(Button, ax_b3, 'Montrer Pmax', color='#333344', hovercolor='#444466')
for b in (btn_mes, btn_eff, btn_max):
    b.label.set_color('white')
anim.ajouter(btn_max.label, lent=True)
fig.text(0.02, 0.06, "Comme en TP : faites varier R, relevez au moins 10 couples (U, I), "
         "puis lisez Pmax sur la courbe P = f(U).", color='#888', fontsize=9)

etat = {'mesures': [], 'montrer': False, 's': 0.0}

# ============================================================
# TRACÉS
# ============================================================

longueurs = np.r_[0, np.cumsum(np.hypot(*np.diff(BOUCLE, axis=0).T))]

def sur_boucle(s):
    """Point situé à l'abscisse curviligne s le long de la boucle du circuit."""
    s = np.mod(s, longueurs[-1])
    k = np.searchsorted(longueurs, s, side='right') - 1
    k = np.clip(k, 0, len(BOUCLE) - 2)
    f = (s - longueurs[k]) / np.maximum(longueurs[k + 1] - longueurs[k], 1e-9)
    return BOUCLE[k] + (BOUCLE[k + 1] - BOUCLE[k]) * f[:, None]

def update(dt):
    E, R = sl_E.val, sl_R.val
    U, I = point_fonctionnement(R, E)
    P = U * I                                                  # mW
    Plum = E * S * 1000                                        # mW
    Us = np.linspace(0, U_MAX, 300)
    Is = courbe_I(Us, E)
    lig_I.set_data(Us, Is)
    lig_P.set_data(Us, Us * Is)
    k = np.argmax(Us * Is)
    Umax, Pmax = Us[k], Us[k] * Is[k]

    # Charges en mouvement (vitesse proportionnelle à I)
    etat['s'] += dt * 2.5 * I / 60
    pts = sur_boucle(etat['s'] + np.arange(0, longueurs[-1], 0.9))
    porteurs.set_data(pts[:, 0], pts[:, 1])

    # Circuit : lumière, afficheurs
    c = c_c
    c.debut()
    for dx in (-0.6, 0, 0.6):
        c.fleche(2.0 + dx * 0.6, 7.15, 2.0 + dx, 5.25, color='#f4d03f', lw=1.5 + E / 400,
                 alpha=0.25 + 0.7 * E / 1000, taille=10)
    c.texte(4.0, 7.95, f'luxmètre : {E * 15:.0f} lux', color='#f4d03f', fontsize=9)
    c.texte(4.0, 7.45, f'→ E = {E:.0f} W/m²', color='#f4d03f', fontsize=9)
    afficheurs = [(2.0, 1.75, f'U = {U:.2f} V'), (5.5, 5.55, f'I = {I:.1f} mA'),
                  (7.6, 3.0, f'R = {R:.0f} Ω')]
    for x, y, txt in afficheurs:
        c.texte(x, y, txt, color='#2ecc71', fontsize=10, ha='center', va='center',
                family='monospace', fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='black', edgecolor='#2ecc71'))
    c.fleche(6.6, 5.25, 7.6, 5.25, color='#f1c40f', lw=1.5, taille=10)
    c.texte(7.1, 5.4, 'I', color='#f1c40f', fontsize=10, ha='center')
    c.fin()

    # Graphiques : point de fonctionnement, droite I = U/R
    c_I.debut()
    if R > 0:
        c_I.ligne([0, U_MAX], [0, 1000 * U_MAX / R], color='#9b59b6', lw=1.2, ls='--')
        u_fin = min(U_MAX, I_MAX * R / 1000) * 0.92            # bout visible de la droite
        c_I.texte(u_fin, 1000 * u_fin / R, 'I = U / R  ', color='#9b59b6', fontsize=8.5,
                  ha='right', va='bottom')
    c_I.ligne([U], [I], 'o', color='#f1c40f', ms=10, mec='white', zorder=6)
    c_I.texte(0.1, 0.1 * E + 3, f'Icc = {0.1 * E:.0f} mA', color='#5dade2', fontsize=8.5)
    Uco = A_V * np.log(0.1 * E / I0 + 1)
    c_I.texte(Uco, 4, f' Uco = {Uco:.2f} V', color='#5dade2', fontsize=8.5)
    c_I.fin()
    c_P.debut()
    c_P.ligne([U], [P], 'o', color='#f1c40f', ms=10, mec='white', zorder=6)
    if etat['montrer']:
        c_P.ligne([Umax, Umax, 0], [0, Pmax, Pmax], color='#e74c3c', lw=1.2, ls=':')
        c_P.texte(Umax + 0.08, Pmax + 8, f'Pmax = {Pmax:.0f} mW  (U = {Umax:.2f} V)',
                  color='#e74c3c', fontsize=9, fontweight='bold')
    c_P.fin()
    tracer_tableau(U, I, P, Plum, Pmax)

def tracer_tableau(U, I, P, Plum, Pmax):
    c = c_tab
    c.debut()
    T = ax_tab.transAxes
    y = 0.97
    c.texte(0.05, y, "Mesures relevées", transform=T, color='#f1c40f', fontsize=10.5,
            fontweight='bold', va='top')
    y -= 0.05
    c.texte(0.05, y, "  U (V)    I (mA)    P (mW)", transform=T, color='#aaa', fontsize=9,
            family='monospace', va='top')
    y -= 0.04
    for (u, i) in sorted(etat['mesures'])[-12:]:
        c.texte(0.05, y, f"{u:6.2f}   {i:7.1f}   {u * i:7.0f}", transform=T, color='white',
                fontsize=9, family='monospace', va='top')
        y -= 0.034
    if not etat['mesures']:
        c.texte(0.05, y, "(aucune mesure)", transform=T, color='#777', fontsize=9, va='top')
    y = 0.38
    lignes = [("Point de fonctionnement", '#f1c40f', 10.5, 'bold'),
              (f"P = U × I = {P:.0f} mW", 'white', 10, 'normal'),
              (f"P_lum = E × S = {Plum:.0f} mW", 'white', 10, 'normal'),
              (f"η = P / P_lum = {100 * P / Plum:.1f} %", '#2ecc71', 11, 'bold')]
    if etat['montrer']:
        lignes.append((f"η max = Pmax / P_lum = {100 * Pmax / Plum:.1f} %", '#e74c3c', 11,
                       'bold'))
    for txt, col, taille, poids in lignes:
        c.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.065
    c.fin()
    us = [u for u, i in etat['mesures']]
    mes_I.set_data(us, [i for u, i in etat['mesures']])
    mes_P.set_data(us, [u * i for u, i in etat['mesures']])

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def relever(event):
    U, I = point_fonctionnement(sl_R.val, sl_E.val)
    etat['mesures'].append((round(U, 2), round(I, 1)))

def effacer(event=None):
    etat['mesures'] = []

def montrer(event):
    etat['montrer'] = not etat['montrer']
    btn_max.label.set_text('Cacher Pmax' if etat['montrer'] else 'Montrer Pmax')

def on_E(val):
    effacer()                       # autre éclairement : nouvelle série de mesures

btn_mes.on_clicked(relever)
btn_eff.on_clicked(effacer)
btn_max.on_clicked(montrer)
sl_E.on_changed(on_E)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(R=120, E=600, pmax=False):
    sl_E.set_val(E)                 # (efface les mesures)
    sl_R.set_val(R)
    if etat['montrer'] != pmax:
        montrer(None)

def serie_de_mesures():
    regler()
    for r in (0, 20, 40, 60, 74, 90, 120, 160, 220, 320, 400):
        sl_R.set_val(r)
        relever(None)
    sl_R.set_val(74)

def point_P():
    U, I = point_fonctionnement(sl_R.val, sl_E.val)
    return ax_P, U, U * I

ETAPES = [
    dict(titre="1. Le montage du TP",
         texte="La cellule éclairée se comporte comme un générateur. Elle alimente un rhéostat R ; un "
               "voltmètre mesure la tension U à ses bornes, un ampèremètre l'intensité I. La puissance "
               "électrique fournie vaut P = U × I.",
         eq=r"$P = U \times I$",
         action=lambda: regler(), cible=lambda: (ax_c, 5.5, 4.85), duree=13),
    dict(titre="2. En court-circuit",
         texte="Avec R = 0, la cellule débite son courant maximal (courant de court-circuit Icc) mais la "
               "tension est nulle : la puissance fournie est nulle.",
         eq=r"$U = 0 \;\Rightarrow\; P = 0$",
         action=lambda: regler(R=0), cible=point_P, duree=12),
    dict(titre="3. En circuit ouvert",
         texte="Avec une très grande résistance, la tension est maximale (tension à vide Uco) mais le "
               "courant est presque nul : la puissance est presque nulle aussi.",
         eq=r"$I \approx 0 \;\Rightarrow\; P \approx 0$",
         action=lambda: regler(R=400), cible=point_P, duree=12),
    dict(titre="4. Le relevé point par point",
         texte="Comme en TP, on fait varier R et on relève les couples (U, I) : ils décrivent la "
               "caractéristique de la cellule. La courbe P = f(U) passe par un maximum.",
         eq=r"$P = f(U)$",
         action=serie_de_mesures, cible=lambda: (ax_I, 3.5, 47.0), duree=14),
    dict(titre="5. La puissance maximale",
         texte="Le maximum de puissance, Pmax ≈ 165 mW, est atteint pour U ≈ 3,5 V (R ≈ 74 Ω) : c'est le "
               "point de fonctionnement à rechercher (les onduleurs des panneaux s'y placent "
               "automatiquement).",
         eq=r"$P_{max} \approx 165\ \mathrm{mW}$",
         action=lambda: (serie_de_mesures(), montrer(None) if not etat['montrer'] else None),
         cible=point_P, duree=14),
    dict(titre="6. Le rendement",
         texte="La cellule de 25 cm² reçoit E × S = 600 × 25·10⁻⁴ = 1,5 W de lumière. Elle n'en convertit "
               "qu'environ 11 % en puissance électrique : c'est son rendement.",
         eq=r"$\eta = \dfrac{P_{max}}{E \times S} = \dfrac{0{,}165}{1{,}5} \approx 11\ \%$",
         cible=lambda: (ax_tab, 0.5, 0.15), duree=14),
    dict(titre="7. Avec plus de lumière",
         texte="À 1000 W/m², le courant de court-circuit est proportionnel à l'éclairement, la tension à "
               "vide augmente un peu : la puissance maximale augmente presque proportionnellement.",
         eq=r"$I_{cc} \propto E$",
         action=lambda: regler(R=74, E=1000, pmax=True), cible=lambda: (ax_I, 0.3, 100.0), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Comme en TP : faites varier R de 0 à 400 Ω et relevez au moins
#    10 points. Où se trouve le maximum de puissance ?
# 2. R = 0 : la tension est nulle (court-circuit) → P = 0.
#    R très grand : le courant est presque nul (circuit ouvert) → P ≈ 0.
#    La puissance est maximale entre les deux.
# 3. Calculez le rendement η = Pmax / (E × S) à E = 600 W/m².
#    (environ 11 % : valeur du TP)
# 4. Doublez l'éclairement : Icc double, Uco augmente un peu, Pmax double
#    presque. Le rendement change-t-il beaucoup ?
