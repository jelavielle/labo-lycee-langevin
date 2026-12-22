# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Transport de l'électricité — pertes par effet Joule et transformateurs
# Niveau : Terminale STI2D (Chap. 16 : transport de l'énergie électrique)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - Puissance transportée :  P = U × I × k   →   I = P / (U × k)
# - Pertes par effet Joule dans la ligne :  P_J = R × I²
#   (doubler I multiplie les pertes par 4)
# - Élever la tension divise l'intensité, donc les pertes
#   (U × 20  →  pertes ÷ 400).
# - Transformateur idéal :  u₂ / u₁ = N₂ / N₁ = m
#   m > 1 : élévateur ; m < 1 : abaisseur ; rendement η = P₂ / P₁
# Modèle simplifié (ligne monophasée, résistance 0,05 Ω par km).
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox

U_CENTRALE = 20.0          # kV
R_KM = 0.05                # Ω/km (aller + retour)
ETA_TR = 0.99
N1 = 100
rng = np.random.default_rng(16)

def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(',', ' ').replace('.', ',')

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
titre = fig.suptitle("Transport de l'électricité : haute tension, pertes Joule et transformateurs", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.03, 0.55, 0.65, 0.36])
ax_g = fig.add_axes([0.06, 0.20, 0.30, 0.27])
ax_b = fig.add_axes([0.42, 0.20, 0.26, 0.27])
ax_i = fig.add_axes([0.71, 0.05, 0.28, 0.87])
for a in (ax_s, ax_b, ax_i):
    a.set_facecolor('#0d0d20'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_edgecolor('#333')
ax_s.set_xlim(0, 16); ax_s.set_ylim(0, 6)
ax_b.set_xlim(0, 1); ax_b.set_ylim(0, 1); ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
ax_b.set_title("bilan de puissance de la ligne", fontsize=10, color='white', pad=4)
ax_g.set_facecolor('#080818'); ax_g.tick_params(colors='#aaa', labelsize=8)
ax_g.grid(True, alpha=0.15, color='#444', which='both')
for sp in ax_g.spines.values(): sp.set_edgecolor('#333')
ax_g.set_xscale('log'); ax_g.set_yscale('log'); ax_g.set_xlim(20, 400); ax_g.set_ylim(0.1, 1000)
ax_g.set_xticks([20, 50, 100, 200, 400]); ax_g.set_xticklabels(['20', '50', '100', '200', '400'])
ax_g.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
ax_g.set_xlabel("tension de transport U (kV)", fontsize=9, color='#aaa', labelpad=1)
ax_g.set_ylabel("pertes (% de P)", fontsize=9, color='#aaa')
ax_g.set_title("pertes Joule en fonction de U", fontsize=10, color='white', pad=4)
ax_g.axhline(100, color='#e74c3c', lw=1, ls=':')
ax_g.text(22, 120, "pertes > puissance transportée : impossible", color='#e74c3c', fontsize=8)
UU = np.logspace(np.log10(20), np.log10(400), 200)
courbe, = ax_g.plot([], [], color='#f1c40f', lw=2.5)
anim.ajouter(courbe)
c_s, c_g, c_b, c_i = Calque(anim, ax_s), Calque(anim, ax_g), Calque(anim, ax_b), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def curseur(rect, nom, a, b, v0, pas, col):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)
    return s

sl_U = curseur([0.14, 0.09, 0.20, 0.022], 'tension de transport (kV)', 20, 400, 400, 5, '#f1c40f')
sl_P = curseur([0.14, 0.04, 0.20, 0.022], 'puissance P (MW)', 50, 1500, 1000, 10, '#2ecc71')
sl_L = curseur([0.50, 0.09, 0.17, 0.022], 'longueur de la ligne (km)', 20, 500, 200, 10, '#aab7b8')
sl_k = curseur([0.50, 0.04, 0.17, 0.022], 'facteur de puissance k', 0.70, 1.0, 1.0, 0.01, '#a569bd')

etat = {'s': rng.uniform(0, 1, 40)}

def pertes(U, P, L, k):
    I = P * 1e6 / (U * 1e3 * k)
    return I, R_KM * L * I ** 2

# ============================================================
# TRACÉS
# ============================================================

def transfo(c_, x, y, n1, n2, txt):
    for dx, n, col in ((-0.35, n1, '#e67e22'), (0.35, n2, '#3498db')):
        nb = int(np.clip(3 + 9 * n / max(n1, n2), 3, 12))
        yy = np.linspace(y - 0.6, y + 0.6, 200)
        c_.ligne(x + dx + 0.12 * np.sin(np.linspace(0, nb * 2 * np.pi, 200)), yy, '-', color=col, lw=1.3)
    c_.rectangle(x - 0.12, y - 0.8, 0.24, 1.6, facecolor='#566573', edgecolor='#aab7b8', lw=1)
    c_.texte(x, y + 0.95, txt, color='white', fontsize=9, ha='center', va='bottom', fontweight='bold')

def update(dt):
    U, P, L, k = sl_U.val, sl_P.val, sl_L.val, sl_k.val
    I, Pj = pertes(U, P, L, k)
    frac = Pj / (P * 1e6)
    _, Pjc = pertes(UU, P, L, k)
    courbe.set_data(UU, np.clip(100 * Pjc / (P * 1e6), 0.1, 1e4))
    N2 = int(round(N1 * U / U_CENTRALE))
    # électrons sur la ligne : vitesse liée à l'intensité
    etat['s'] = (etat['s'] + dt * np.clip(I / 20000, 0.02, 1.5)) % 1
    xe = 3.2 + etat['s'] * (12.8 - 3.2)
    ye = 3.6 + 0.35 * np.sin(np.pi * ((xe - 3.2) / 3.2 % 1)) * 0 + rng.normal(0, 0.03, len(xe))

    c_s.debut()
    # centrale
    c_s.rectangle(0.3, 2.0, 1.6, 1.4, facecolor='#2c3e50', edgecolor='#aab7b8', lw=1.2)
    c_s.rectangle(0.55, 3.4, 0.35, 1.0, facecolor='#566573', edgecolor='#aab7b8', lw=1)
    c_s.texte(1.1, 1.85, f"centrale\n{fmt(U_CENTRALE, 0)} kV", color='#ccc', fontsize=9, ha='center', va='top')
    transfo(c_s, 2.7, 3.4, N1, N2, "élévateur" if N2 > N1 else ("abaisseur" if N2 < N1 else "isolement"))
    c_s.texte(2.7, 2.35, f"N₁ = {N1}   N₂ = {N2}", color='#ccc', fontsize=8.5, ha='center', va='top')
    # ligne : couleur selon les pertes
    chaud = float(np.clip(frac * 4, 0, 1))
    col = (0.7 + 0.3 * chaud, 0.7 * (1 - chaud) + 0.15, 0.7 * (1 - chaud) + 0.1)
    for xp in (4.6, 8.0, 11.4):
        c_s.ligne([xp - 0.4, xp, xp + 0.4], [1.2, 4.3, 1.2], '-', color='#7f8c8d', lw=2)
        c_s.ligne([xp - 0.6, xp + 0.6], [3.6, 3.6], '-', color='#7f8c8d', lw=2)
    c_s.ligne([3.2, 12.8], [3.6, 3.6], '-', color=col, lw=2 + 6 * chaud)
    c_s.ligne(xe, ye, 'o', color='#5dade2', ms=5, mec='white', mew=0.4)
    c_s.texte(8.0, 4.6, f"ligne {fmt(U, 0)} kV — {fmt(L, 0)} km — R = {fmt(R_KM * L, 1)} Ω", color='white',
              fontsize=10, ha='center', fontweight='bold')
    c_s.texte(8.0, 2.95, f"I = {fmt(I, 0)} A", color='#5dade2', fontsize=11, ha='center', va='top', fontweight='bold')
    c_s.texte(8.0, 0.75, f"pertes Joule : {fmt(Pj / 1e6, 1)} MW ({fmt(100 * frac, 1)} %)" if frac < 1 else
              "pertes supérieures à la puissance : transport impossible !", color='#e74c3c', fontsize=10.5,
              ha='center', fontweight='bold')
    transfo(c_s, 13.4, 3.4, N2, int(round(N1 * 0.23 / U_CENTRALE)) + 1, "abaisseur")
    # ville
    for xb, hb in ((14.4, 1.2), (14.9, 1.8), (15.4, 1.0)):
        c_s.rectangle(xb, 2.0, 0.4, hb, facecolor='#1f618d', edgecolor='#aed6f1', lw=0.8)
    c_s.texte(14.9, 1.85, "ville\n230 V", color='#ccc', fontsize=9, ha='center', va='top')
    c_s.fin()

    c_g.debut()
    c_g.ligne([U], [np.clip(100 * frac, 0.1, 1e4)], 'o', color='white', ms=9)
    c_g.fin()

    Parr = max(P * 1e6 - Pj, 0)
    c_b.debut()
    c_b.rectangle(0.08, 0.15, 0.25, 0.7, facecolor='#2ecc71')
    hp = 0.7 * min(frac, 1)
    c_b.rectangle(0.42, 0.15, 0.25, 0.7 - hp, facecolor='#2ecc71', alpha=0.8)
    c_b.rectangle(0.42, 0.85 - hp, 0.25, hp, facecolor='#e74c3c')
    c_b.texte(0.205, 0.05, "départ", color='#2ecc71', fontsize=9, ha='center')
    c_b.texte(0.545, 0.05, "arrivée + pertes", color='#ccc', fontsize=9, ha='center')
    c_b.texte(0.205, 0.88, f"{fmt(P, 0)} MW", color='white', fontsize=9, ha='center')
    c_b.texte(0.70, 0.5, f"η ligne\n{fmt(100 * Parr / (P * 1e6), 1)} %", color='white', fontsize=10, va='center',
              fontweight='bold')
    c_b.fin()

    # --- Panneau
    c_i.debut()
    T = ax_i.transAxes
    lignes = [
        ("Intensité dans la ligne", '#f1c40f', 11, 'bold', False),
        (r"$I = \dfrac{P}{U \times k} = \dfrac{%s \times 10^6}{%s \times 10^3 \times %s} = %s\ \mathrm{A}$" % (
            fmt(P, 0), fmt(U, 0), fmt(k, 2), fmt(I, 0)), 'white', 12, 'normal', True),
        ("", None, 0, '', False),
        ("Pertes par effet Joule", '#f1c40f', 11, 'bold', False),
        (r"$P_J = R \times I^2 = %s \times %s^2 = %s\ \mathrm{MW}$" % (fmt(R_KM * L, 1), fmt(I, 0), fmt(Pj / 1e6, 1)),
         '#e74c3c', 12, 'normal', True),
        ("Les pertes sont proportionnelles à I² : doubler", '#ccc', 9.5, 'normal', False),
        ("l'intensité multiplie les pertes par 4.", '#ccc', 9.5, 'normal', False),
        ("Élever U de 20 kV à 400 kV divise I par 20,", '#ccc', 9.5, 'normal', False),
        ("donc les pertes par 400 !", '#ccc', 9.5, 'normal', False),
        ("Un facteur de puissance faible augmente I", '#a569bd', 9.5, 'normal', False),
        ("et donc les pertes.", '#a569bd', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Le transformateur", '#f1c40f', 11, 'bold', False),
        (r"$m = \dfrac{u_2}{u_1} = \dfrac{N_2}{N_1} = \dfrac{%s}{%s} = %s$" % (N2, N1, fmt(N2 / N1, 1)), 'white', 13,
         'normal', True),
        (("élévateur de tension (m > 1)" if N2 > N1 else "pas d'élévation (m = 1)"), '#3498db', 9.5, 'normal',
         False),
        ("Il ne fonctionne qu'en courant alternatif.", '#ccc', 9.5, 'normal', False),
        (r"$\eta = \dfrac{P_2}{P_1} \approx 0{,}99$", 'white', 12, 'normal', True),
    ]
    y = 0.97
    for txt, cl, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.04, y, txt, transform=T, color=cl, fontsize=taille, fontweight=poids, va='top')
        y -= 0.08 if maths else 0.044
    c_i.fin()

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(U=400, P=1000, L=200, k=1.0):
    for s, v in ((sl_U, U), (sl_P, P), (sl_L, L), (sl_k, k)):
        if s.val != v:
            s.set_val(v)

ETAPES = [
    dict(titre="1. Du producteur au consommateur",
         texte="La centrale produit l'électricité sous 20 kV. Un transformateur élève la tension pour le transport "
               "sur des centaines de kilomètres, puis d'autres l'abaissent jusqu'à 230 V.",
         eq=r"$20\ \mathrm{kV} \rightarrow 400\ \mathrm{kV} \rightarrow 230\ \mathrm{V}$",
         action=lambda: regler(), cible=lambda: (ax_s, 8.0, 4.7), duree=13),
    dict(titre="2. L'intensité dans la ligne",
         texte="Pour transporter 1 000 MW sous 400 kV, la ligne est parcourue par un courant de 2 500 A.",
         eq=r"$I = \dfrac{P}{U \times k} = \dfrac{1\,000 \times 10^6}{400 \times 10^3 \times 1} = 2\,500\ \mathrm{A}$",
         cible=lambda: (ax_i, 0.5, 0.90, 'axes'), duree=12),
    dict(titre="3. Les pertes par effet Joule",
         texte="La ligne de 200 km a une résistance de 10 Ω : elle chauffe et dissipe une partie de la puissance "
               "transportée.",
         eq=r"$P_J = R \times I^2 = 10 \times 2\,500^2 = 62{,}5\ \mathrm{MW}\ (6\ \%)$",
         cible=lambda: (ax_i, 0.5, 0.77, 'axes'), duree=12),
    dict(titre="4. Et sans élever la tension ?",
         texte="Sous 20 kV, il faudrait 50 000 A : les pertes dépasseraient la puissance transportée. Le transport "
               "serait impossible.",
         eq=r"$P_J = 10 \times 50\,000^2 = 25\,000\ \mathrm{MW}\ !$",
         action=lambda: regler(U=20), cible=lambda: (ax_s, 8.0, 0.9), duree=12),
    dict(titre="5. Les pertes varient comme 1/U²",
         texte="Diviser la tension par 4 multiplie l'intensité par 4 et les pertes par 16 : à 100 kV, toute la "
               "puissance serait perdue.",
         eq=r"$P_J = R\,\dfrac{P^2}{U^2\,k^2}$",
         action=lambda: regler(U=100), cible=lambda: (ax_g, 100, 100), duree=12),
    dict(titre="6. Le transformateur",
         texte="Le transformateur élévateur possède 20 fois plus de spires au secondaire qu'au primaire : la tension "
               "est multipliée par 20. Il ne fonctionne qu'en alternatif.",
         eq=r"$m = \dfrac{u_2}{u_1} = \dfrac{N_2}{N_1} = \dfrac{400}{20} = 20$",
         action=lambda: regler(), cible=lambda: (ax_s, 2.7, 3.4), duree=13),
    dict(titre="7. Une ligne plus longue",
         texte="La résistance d'une ligne est proportionnelle à sa longueur : une ligne deux fois plus longue perd "
               "deux fois plus de puissance.",
         eq=r"$R = 0{,}05 \times 400 = 20\ \Omega \Rightarrow P_J = 125\ \mathrm{MW}$",
         action=lambda: regler(L=400), cible=lambda: (ax_b, 0.55, 0.8, 'axes'), duree=12),
    dict(titre="8. Le rôle du facteur de puissance",
         texte="Avec k = 0,8, il faut un courant plus fort pour la même puissance active : les pertes augmentent de "
               "56 %. Les fournisseurs imposent k ≥ 0,93.",
         eq=r"$I = \dfrac{1\,000 \times 10^6}{400 \times 10^3 \times 0{,}8} = 3\,125\ \mathrm{A}$",
         action=lambda: regler(k=0.8), cible=lambda: (ax_i, 0.5, 0.90, 'axes'), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Calculez l'intensité dans une ligne 400 kV transportant 1 000 MW.
# 2. Comparez les pertes à 20 kV et à 400 kV.
# 3. Que deviennent les pertes si la ligne est deux fois plus longue ?
# 4. Pourquoi le fournisseur impose-t-il un facteur de puissance proche de 1 ?
