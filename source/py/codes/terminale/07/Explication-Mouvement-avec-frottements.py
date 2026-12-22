# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Mouvement d'un projectile AVEC frottements de l'air
# Niveau : Terminale spécialité (chapitre 7 : mouvement dans un champ uniforme)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Avec les frottements, la 2e loi de Newton s'écrit :
#       m a = m g + f
#   - modèle linéaire     : f = −λ v          (faibles vitesses)
#   - modèle quadratique  : f = −k v × v     (ballons, balles : k = ½ ρ Cx S)
# On ne sait plus trouver les primitives « à la main » : on résout
# numériquement avec la MÉTHODE D'EULER (pas de temps Δt) :
#       a_n = g + f_n / m
#       v_{n+1} = v_n + a_n Δt
#       OM_{n+1} = OM_n + v_n Δt
# Vitesse limite (quand f compense le poids) :
#       linéaire : v_lim = m g / λ        quadratique : v_lim = √(m g / k)
# L'énergie mécanique n'est plus conservée : elle diminue (travail
# résistant des frottements).
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

G = 9.81
RHO = 1.2                                   # masse volumique de l'air (kg/m³)
OBJETS = {   # masse (kg), rayon (m), Cx, v0 (m/s), α (°)
    'Balle de tennis': dict(m=0.058, r=0.033, cx=0.55, v0=25, a=30),
    'Ballon de football': dict(m=0.43, r=0.11, cx=0.25, v0=25, a=35),
    'Balle de ping-pong': dict(m=0.0027, r=0.020, cx=0.50, v0=15, a=40),
    'Volant de badminton': dict(m=0.0050, r=0.033, cx=0.60, v0=30, a=45),
    'Boule de pétanque': dict(m=0.70, r=0.038, cx=0.47, v0=10, a=45),
}
C_SF, C_AF, C_V = '#7f8c8d', '#f39c12', '#2ecc71'

def k_quad(o):
    return 0.5 * RHO * o['cx'] * np.pi * o['r']**2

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
titre = fig.suptitle("Projectile avec frottements de l'air : la méthode d'Euler", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.05, 0.47, 0.57, 0.45])
ax_v = fig.add_axes([0.05, 0.24, 0.27, 0.17])
ax_e = fig.add_axes([0.37, 0.24, 0.25, 0.17])
ax_i = fig.add_axes([0.65, 0.05, 0.34, 0.87])
for ax in (ax_s, ax_v, ax_e):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_s.set_xlabel("x (m)", fontsize=9, color='#aaa', labelpad=1)
ax_s.set_ylabel("z (m)", fontsize=9, color='#aaa')
ax_v.set_xlabel("t (s)", fontsize=9, color='#aaa', labelpad=1)
ax_v.set_title("Norme de la vitesse v(t)", fontsize=9, color='white', pad=3)
ax_e.set_xlabel("t (s)", fontsize=9, color='#aaa', labelpad=1)
ax_e.set_title("Énergie mécanique Em(t)", fontsize=9, color='white', pad=3)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)

traj_sf, = ax_s.plot([], [], color=C_SF, lw=1.3, ls='--', label='sans frottements (parabole)')
traj_af, = ax_s.plot([], [], color=C_AF, lw=1.2, alpha=0.35)
traj, = ax_s.plot([], [], color=C_AF, lw=2.2, label='avec frottements (Euler)')
pts_e, = ax_s.plot([], [], 'o', color=C_AF, ms=3, alpha=0.8, zorder=4)
balle, = ax_s.plot([], [], 'o', color='white', ms=10, mec=C_AF, mew=2, zorder=7)
fantome, = ax_s.plot([], [], 'o', color=C_SF, ms=8, alpha=0.6, zorder=6)
ax_s.legend(fontsize=8, loc='upper right', facecolor='#0d0d20', labelcolor='white', edgecolor='#333')
cv_sf, = ax_v.plot([], [], color=C_SF, lw=1.2, ls='--')
cv_af, = ax_v.plot([], [], color=C_AF, lw=2)
ce_sf, = ax_e.plot([], [], color=C_SF, lw=1.2, ls='--')
ce_af, = ax_e.plot([], [], color=C_AF, lw=2)
anim.ajouter(traj, balle, fantome, cv_af, ce_af)
c_s, c_v, c_e, c_i = (Calque(anim, a) for a in (ax_s, ax_v, ax_e, ax_i))

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.05, 0.03, 0.15, 0.16])
ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(OBJETS), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
ax_r2 = fig.add_axes([0.21, 0.03, 0.10, 0.16])
ax_r2.set_facecolor('#0d0d20')
for sp in ax_r2.spines.values(): sp.set_edgecolor('#333')
radio_mod = sans_blit(RadioButtons, ax_r2, ['f = k v²', 'f = λ v'], active=0,
                      activecolor='#f1c40f')
for lbl in radio_mod.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
for r in (radio, radio_mod):
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
axs = [fig.add_axes([0.38, y, 0.12, 0.022]) for y in (0.15, 0.105, 0.06)]
for a in axs:
    a.set_facecolor('#0d0d20')
sl_v0 = Slider(axs[0], 'v0 (m/s)', 2, 40, valinit=25, valstep=0.5, color=C_V)
sl_a = Slider(axs[1], 'α (°)', 5, 85, valinit=30, valstep=1, color='#f1c40f')
sl_dt = Slider(axs[2], 'Δt Euler (s)', 0.005, 0.2, valinit=0.02, valstep=0.005, color=C_AF)
for sl in (sl_v0, sl_a, sl_dt):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)
boutons = {}
for k, (cle, txt) in enumerate([('rejouer', 'Rejouer'), ('pause', 'Pause'),
                                ('points', 'Points d\'Euler : non')]):
    axb = fig.add_axes([0.53, 0.135 - 0.045 * k, 0.10, 0.038])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8.5)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'obj': 'Balle de tennis', 'quad': True, 't': 0.0, 'pause': False, 'points': False,
        'attente': 0.0}

# ============================================================
# CALCUL : MÉTHODE D'EULER
# ============================================================

def coefficients():
    o = OBJETS[etat['obj']]
    k = k_quad(o)
    v_lim = np.sqrt(o['m'] * G / k)
    lam = o['m'] * G / v_lim                   # λ choisi pour avoir la même vitesse limite
    return o, k, lam, v_lim

def euler():
    """Trajectoire calculée pas à pas (méthode d'Euler)."""
    o, k, lam, v_lim = coefficients()
    m, dt = o['m'], sl_dt.val
    al = np.radians(sl_a.val)
    x, z = 0.0, 0.0
    vx, vz = sl_v0.val * np.cos(al), sl_v0.val * np.sin(al)
    T, X, Z, VX, VZ = [0.0], [x], [z], [vx], [vz]
    n = 0
    while z >= 0 and n < 20000:
        v = np.hypot(vx, vz)
        if etat['quad']:
            fx, fz = -k * v * vx, -k * v * vz
        else:
            fx, fz = -lam * vx, -lam * vz
        ax_, az_ = fx / m, -G + fz / m           # a_n = g + f_n / m
        x, z = x + vx * dt, z + vz * dt          # OM_{n+1} = OM_n + v_n Δt
        vx, vz = vx + ax_ * dt, vz + az_ * dt    # v_{n+1} = v_n + a_n Δt
        n += 1
        T.append(n * dt); X.append(x); Z.append(z); VX.append(vx); VZ.append(vz)
    T, X, Z, VX, VZ = map(np.array, (T, X, Z, VX, VZ))
    if Z[-1] < 0 and len(Z) > 1:                 # on s'arrête exactement au sol
        f = Z[-2] / (Z[-2] - Z[-1])
        for A in (T, X, VX, VZ):
            A[-1] = A[-2] + f * (A[-1] - A[-2])
        Z[-1] = 0.0
    return T, X, Z, VX, VZ

def sans_frottements(t):
    al = np.radians(sl_a.val)
    v0 = sl_v0.val
    return v0 * np.cos(al) * t, -0.5 * G * t**2 + v0 * np.sin(al) * t, \
        v0 * np.cos(al) + 0 * t, -G * t + v0 * np.sin(al)

def recalculer():
    o, k, lam, v_lim = coefficients()
    etat['sol'] = euler()
    T, X, Z, VX, VZ = etat['sol']
    al = np.radians(sl_a.val)
    etat['tf_sf'] = 2 * sl_v0.val * np.sin(al) / G
    ts = np.linspace(0, etat['tf_sf'], 300)
    xs, zs, vxs, vzs = sans_frottements(ts)
    traj_sf.set_data(xs, zs)
    traj_af.set_data(X, Z)
    xmax = max(min(xs.max(), 2.5 * X.max()), X.max())     # on cadre surtout le vrai mouvement
    zmax = max(min(zs.max(), 2.5 * Z.max()), Z.max())
    ax_s.set_xlim(-0.02 * xmax, 1.05 * xmax)
    ax_s.set_ylim(-0.04 * zmax, 1.25 * zmax)
    tmax = max(etat['tf_sf'], T[-1])
    m = o['m']
    cv_sf.set_data(ts, np.hypot(vxs, vzs))
    ce_sf.set_data(ts, 0.5 * m * (vxs**2 + vzs**2) + m * G * zs)
    ax_v.set_xlim(0, tmax); ax_v.set_ylim(0, max(sl_v0.val, v_lim) * 1.15)
    em0 = 0.5 * m * sl_v0.val**2
    ax_e.set_xlim(0, tmax); ax_e.set_ylim(0, em0 * 1.15)
    etat['t'], etat['attente'] = 0.0, 0.0
    anim.tout_redessiner()

def choisir(nom):
    etat['obj'] = nom
    o = OBJETS[nom]
    for sl, v in ((sl_v0, o['v0']), (sl_a, o['a'])):
        sl.eventson = False
        sl.set_val(v)
        sl.eventson = True
    recalculer()

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    o, k, lam, v_lim = coefficients()
    T, X, Z, VX, VZ = etat['sol']
    tfin = max(T[-1], etat['tf_sf'])
    if not etat['pause']:
        if etat['t'] < tfin:
            etat['t'] = min(etat['t'] + dt, tfin)
        else:
            etat['attente'] += dt
            if etat['attente'] > 2.0:
                etat['t'], etat['attente'] = 0.0, 0.0
    t = etat['t']
    i = min(int(np.searchsorted(T, t)), len(T) - 1)
    traj.set_data(X[:i + 1], Z[:i + 1])
    balle.set_data([X[i]], [Z[i]])
    tsf = min(t, etat['tf_sf'])
    xs, zs, vxs, vzs = sans_frottements(tsf)
    fantome.set_data([xs], [zs])
    V = np.hypot(VX, VZ)
    m = o['m']
    EM = 0.5 * m * V**2 + m * G * Z
    cv_af.set_data(T[:i + 1], V[:i + 1])
    ce_af.set_data(T[:i + 1], EM[:i + 1])

    c = c_s
    c.debut()
    x0, x1 = ax_s.get_xlim(); z0, z1 = ax_s.get_ylim()
    c.rectangle(x0, z0, x1 - x0, -z0, facecolor='#1e3d2f', zorder=0)
    if etat['points']:
        c.ligne(X[:i + 1], Z[:i + 1], 'o', color=C_AF, ms=3, alpha=0.8, zorder=4)
    # forces sur la balle : poids et frottement (même échelle)
    v = V[i]
    f = k * v * v if etat['quad'] else lam * v
    ech = 0.12 * (z1 - z0) / (m * G)
    c.fleche(X[i], Z[i], X[i], Z[i] - m * G * ech, color='#3498db', lw=2, taille=12, zorder=8)
    c.texte(X[i], Z[i] - m * G * ech, ' P', color='#3498db', fontsize=9, va='top', clip_on=True)
    if v > 0.01:
        ux, uz = VX[i] / v, VZ[i] / v
        L = f * ech
        c.fleche(X[i], Z[i], X[i] - ux * L * (x1 - x0) / (z1 - z0), Z[i] - uz * L,
                 color='#e74c3c', lw=2, taille=12, zorder=8)
        c.texte(X[i] - ux * L * (x1 - x0) / (z1 - z0), Z[i] - uz * L, ' f', color='#e74c3c',
                fontsize=9, clip_on=True)
    c.fin()

    c = c_v
    c.debut()
    c.hligne(v_lim, color='#e74c3c', lw=1.2, ls=':')
    c.texte(ax_v.get_xlim()[1] * 0.98, v_lim, 'v_lim', color='#e74c3c', fontsize=8, ha='right',
            va='bottom')
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    Tr = ax_i.transAxes
    al = np.radians(sl_a.val)
    portee_sf = sl_v0.val**2 * np.sin(2 * al) / G
    W = EM[i] - EM[0]
    lignes = [
        (f"{etat['obj']} : m = {num(1000 * m, 1)} g", '#f1c40f', 10.5, 'bold', False),
        ("2e loi de Newton avec frottements :", '#f1c40f', 10, 'bold', False),
        ((r"$m\,\vec a = m\,\vec g - k\,v\,\vec v \qquad k = \dfrac{1}{2}\rho\,C_x\,S = %s\ "
          r"\mathrm{kg\,m^{-1}}$" % f"{k:.2e}".replace('.', ',')) if etat['quad'] else
         (r"$m\,\vec a = m\,\vec g - \lambda\,\vec v \qquad \lambda = %s\ \mathrm{kg\,s^{-1}}$"
          % f"{lam:.2e}".replace('.', ',')), 'white', 12.5, 'normal', True),
        ("Pas de primitive simple : méthode d'Euler (pas Δt)", '#f1c40f', 10, 'bold', False),
        (r"$\vec a_n = \vec g + \dfrac{\vec f_n}{m} \qquad \vec v_{n+1} = \vec v_n + \vec a_n\,\Delta t"
         r"\qquad \vec{OM}_{n+1} = \vec{OM}_n + \vec v_n\,\Delta t$", 'white', 11.5, 'normal', True),
        (f"Δt = {num(sl_dt.val, 3)} s   →   {len(T) - 1} pas de calcul", '#ccc', 9.5, 'normal', False),
        ("⚠ Δt trop grand devant m/(k v) : le calcul d'Euler devient faux !"
         if (k * sl_v0.val if etat['quad'] else lam) * sl_dt.val / m > 0.5 else
         "Δt petit devant le temps caractéristique : calcul fiable",
         '#e74c3c' if (k * sl_v0.val if etat['quad'] else lam) * sl_dt.val / m > 0.5 else '#2ecc71',
         9.5, 'bold', False),
        ("", None, 0, '', False),
        ("Vitesse limite (le frottement compense le poids) :", '#f1c40f', 10, 'bold', False),
        ((r"$v_{lim} = \sqrt{\dfrac{m\,g}{k}} = %s\ \mathrm{m\,s^{-1}}$" if etat['quad'] else
          r"$v_{lim} = \dfrac{m\,g}{\lambda} = %s\ \mathrm{m\,s^{-1}}$") % num(v_lim, 1), 'white', 13,
         'normal', True),
        ("", None, 0, '', False),
        (f"portée : {num(X[-1], 1)} m avec frottements, {num(portee_sf, 1)} m sans", 'white', 10,
         'bold', False),
        (f"durée du vol : {num(T[-1])} s avec,  {num(etat['tf_sf'])} s sans", '#ccc', 9.5, 'normal',
         False),
        ("La trajectoire n'est plus une parabole : elle retombe plus raide.", '#ccc', 9.5, 'normal',
         False),
        ("", None, 0, '', False),
        ("Énergie : Em diminue (travail résistant des frottements)", '#f1c40f', 10, 'bold', False),
        (r"$\Delta E_m = W(\vec f) = %s\ \mathrm{J}$" % num(W, 3), 'white', 13, 'normal', True),
        (f"à t = {num(t)} s : v = {num(v)} m/s, f = {num(f, 3)} N, P = {num(m * G, 3)} N", '#ccc',
         9.5, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.015
            continue
        c.texte(0.03, y, txt, transform=Tr, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.072 if maths else 0.042
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_modele(label):
    etat['quad'] = (label == 'f = k v²')
    recalculer()

def basculer(cle):
    if cle == 'rejouer':
        etat['t'], etat['attente'] = 0.0, 0.0
    elif cle == 'pause':
        etat['pause'] = not etat['pause']
        boutons['pause'].label.set_text('Reprendre' if etat['pause'] else 'Pause')
    else:
        etat['points'] = not etat['points']
        boutons['points'].label.set_text("Points d'Euler : " + ('oui' if etat['points'] else 'non'))

radio.on_clicked(choisir)
radio_mod.on_clicked(on_modele)
for sl in (sl_v0, sl_a, sl_dt):
    sl.on_changed(lambda v: recalculer())
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

choisir(etat['obj'])
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(OBJETS)

def regler(k, quad=True, dt=0.02, points=False, **val):
    if etat['obj'] != NOMS[k]:
        radio.set_active(k)
    if etat['quad'] != quad:
        radio_mod.set_active(0 if quad else 1)
    o = OBJETS[NOMS[k]]
    for sl, v in ((sl_v0, val.get('v0', o['v0'])), (sl_a, val.get('a', o['a'])), (sl_dt, dt)):
        if sl.val != v:
            sl.set_val(v)
    if etat['points'] != points:
        basculer('points')
    recalculer()
    if etat['pause']:
        basculer('pause')

def balle_():
    T, X, Z, _, _ = etat['sol']
    i = min(int(np.searchsorted(T, etat['t'])), len(T) - 1)
    return ax_s, X[i], Z[i]

ETAPES = [
    dict(titre="1. Une force de plus : le frottement de l'air",
         texte="Une balle de tennis lancée à 25 m/s. L'air exerce une force de frottement opposée à la vitesse "
               "(flèche rouge), dont la valeur augmente avec la vitesse. Pour une balle, f est proportionnelle à v².",
         eq=r"$\vec f = -k\,v\,\vec v \qquad k = \dfrac{1}{2}\rho\,C_x\,S$",
         action=lambda: regler(0), cible=balle_, duree=12),
    dict(titre="2. La deuxième loi de Newton",
         texte="L'accélération dépend maintenant de la vitesse : on ne sait plus trouver les primitives à la "
               "main. On va calculer le mouvement pas à pas.",
         eq=r"$m\,\vec a = m\,\vec g + \vec f \;\Rightarrow\; \vec a = \vec g - \dfrac{k}{m}\,v\,\vec v$",
         cible=lambda: (ax_i, 0.4, 0.85, 'axes'), duree=11),
    dict(titre="3. La méthode d'Euler",
         texte="On découpe le temps en petits intervalles Δt. À chaque pas, on calcule l'accélération, puis on "
               "met à jour la vitesse et la position. Chaque point orange est un pas de calcul.",
         eq=r"$\vec v_{n+1} = \vec v_n + \vec a_n\,\Delta t \qquad \vec{OM}_{n+1} = \vec{OM}_n + \vec v_n\,\Delta t$",
         action=lambda: regler(0, dt=0.05, points=True), cible=balle_, duree=13),
    dict(titre="4. La trajectoire n'est plus une parabole",
         texte="Comparée à la parabole sans frottements (pointillés), la trajectoire est plus basse, plus courte, "
               "et elle retombe plus raide : 33 m au lieu de 55 m.",
         eq=r"$x_P = 33\ \mathrm{m} < 55\ \mathrm{m}$",
         action=lambda: regler(0), cible=lambda: (ax_s, 33, 0), duree=12),
    dict(titre="5. La vitesse limite",
         texte="Quand le frottement compense le poids, l'accélération s'annule : la vitesse tend vers une "
               "vitesse limite. Pour la balle de tennis, v_lim ≈ 22 m/s.",
         eq=r"$k\,v_{lim}^2 = m\,g \;\Rightarrow\; v_{lim} = \sqrt{\dfrac{m\,g}{k}}$",
         cible=lambda: (ax_v, 0.85, 0.75, 'axes'), duree=12),
    dict(titre="6. Le volant de badminton",
         texte="Très léger et très freiné, le volant a une vitesse limite de 6 m/s seulement : lancé à 30 m/s, il "
               "ralentit très vite et retombe presque verticalement.",
         eq=r"$v_0 = 30\ \mathrm{m\,s^{-1}} \gg v_{lim} = 6{,}3\ \mathrm{m\,s^{-1}}$",
         action=lambda: regler(3), cible=balle_, duree=12),
    dict(titre="7. La boule de pétanque",
         texte="Lourde et compacte, la boule a une vitesse limite très grande devant 10 m/s : les frottements "
               "sont négligeables, la trajectoire est presque une parabole.",
         eq=r"$v_0 \ll v_{lim} \;\Rightarrow\; \mathrm{frottements\ n\acute egligeables}$".replace(r'\acute e', 'é'),
         action=lambda: regler(4), cible=balle_, duree=11),
    dict(titre="8. L'énergie mécanique diminue",
         texte="Le travail des frottements est résistant : l'énergie mécanique diminue, surtout au début, quand "
               "la vitesse est grande.",
         eq=r"$\Delta E_m = W(\vec f) < 0$",
         action=lambda: regler(0), cible=lambda: (ax_e, 0.3, 0.6, 'axes'), duree=11),
    dict(titre="9. Le choix du pas Δt",
         texte="Si Δt est trop grand devant le temps caractéristique du freinage, la méthode d'Euler donne un "
               "résultat faux. Il faut choisir Δt petit, et vérifier que le résultat ne change plus quand on le "
               "diminue.",
         eq=r"$\Delta t \ll \dfrac{m}{k\,v}$",
         action=lambda: regler(3, dt=0.15, points=True), cible=lambda: (ax_i, 0.4, 0.69, 'axes'),
         duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Comparez les portées avec et sans frottements pour chaque objet.
#    Pourquoi le volant de badminton retombe-t-il presque verticalement ?
# 2. Observez v(t) : elle tend vers la vitesse limite. Calculez v_lim pour
#    la balle de ping-pong et vérifiez sur le graphique.
# 3. Pour quel objet les frottements sont-ils négligeables ? Pourquoi ?
#    (comparer v0 et v_lim)
# 4. Augmentez Δt : la méthode d'Euler devient-elle moins précise ?
#    Activez « Points d'Euler » pour voir chaque pas de calcul.
# 5. Em(t) : à quel moment l'énergie diminue-t-elle le plus vite ?
# 6. L'angle de portée maximale est-il encore 45° avec frottements ?
