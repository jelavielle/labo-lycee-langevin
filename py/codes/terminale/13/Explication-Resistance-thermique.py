# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Résistance thermique — isoler un mur et une fenêtre
# Niveau : Terminale spécialité (chapitre 13)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
#   Flux thermique :        Φ = ΔT / R_th            (W)
#   Paroi plane :           R_th = e / (λ × S)        (K/W)
#   Couches en SÉRIE (même flux) :          R_tot = R1 + R2 + ...
#   Parois en DÉRIVATION (même ΔT) :        1/R_tot = 1/R1 + 1/R2 + ...
#   Analogie électrique : T ↔ potentiel, Φ ↔ intensité, ΔT = R_th·Φ ↔ U = R·I
#
# Dans chaque couche, la température chute de ΔT_couche = R_couche × Φ :
# la chute est la plus forte dans la couche la plus résistante (l'isolant).
#
# MODÈLE (pour le professeur) : on ajoute les résistances de surface
#   (couche d'air immobile contre chaque face : 0,13 et 0,04 m²·K/W),
#   indispensables pour obtenir des valeurs réalistes (vitrages).
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons
from matplotlib.transforms import Bbox

# ============================================================
# DONNÉES
# ============================================================

S_MUR, S_FEN = 10.0, 2.0             # surfaces (m²)
R_SI, R_SE = 0.13, 0.04              # résistances de surface (m²·K/W)
LAMBDA = {'béton': 1.75, 'laine de verre': 0.035, 'plâtre': 0.25, 'verre': 1.0,
          'lame d\'air': 0.06}
COUL = {'air int.': '#5b2c2c', 'plâtre': '#d5d8dc', 'laine de verre': '#f7dc6f',
        'béton': '#909497', 'air ext.': '#1b3a5b', 'verre': '#aed6f1', 'lame d\'air': '#21618c'}
FENETRES = {'Pas de fenêtre': None,
            'Simple vitrage (4 mm)': [('verre', 0.004)],
            'Double vitrage (4/16/4)': [('verre', 0.004), ('lame d\'air', 0.016), ('verre', 0.004)]}
PRIX = 0.25                          # €/kWh
JOURS = 150                          # durée de l'hiver (jours)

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
titre = fig.suptitle("Résistance thermique : comment isoler une maison ?", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_m = fig.add_axes([0.05, 0.57, 0.44, 0.33])
ax_f = fig.add_axes([0.05, 0.25, 0.20, 0.24])
ax_e = fig.add_axes([0.28, 0.25, 0.21, 0.24])
ax_b = fig.add_axes([0.56, 0.60, 0.17, 0.30])
ax_i = fig.add_axes([0.76, 0.25, 0.23, 0.65])
ax_c = fig.add_axes([0.56, 0.25, 0.17, 0.26])

def habiller(ax, t):
    ax.set_facecolor('#080818')
    ax.set_title(t, fontsize=10, color='white', pad=4)
    ax.tick_params(colors='#aaa', labelsize=8)
    for sp in ax.spines.values(): sp.set_edgecolor('#333')

habiller(ax_m, f"Le mur ({S_MUR:.0f} m²) en coupe : température à travers les couches")
ax_m.set_xlim(0, 70); ax_m.set_ylim(-15, 30)
ax_m.set_xlabel("épaisseur traversée (cm) — intérieur à gauche, extérieur à droite",
                fontsize=9, color='#aaa')
ax_m.set_ylabel("T (°C)", fontsize=9, color='#aaa')
habiller(ax_f, f"La fenêtre ({S_FEN:.0f} m²)")
ax_f.set_xlim(0, 10); ax_f.set_ylim(-15, 30)
ax_f.set_xticks([])
ax_f.set_ylabel("T (°C)", fontsize=9, color='#aaa')
habiller(ax_e, "Analogie électrique")
ax_e.set_xlim(0, 10); ax_e.set_ylim(0, 10); ax_e.set_xticks([]); ax_e.set_yticks([])
habiller(ax_b, "Flux thermique Φ (W)")
ax_b.set_xlim(0, 3); ax_b.set_ylim(0, 1000)
ax_b.set_xticks([0.5, 1.5, 2.5]); ax_b.set_xticklabels(['mur', 'fenêtre', 'total'],
                                                       color='white', fontsize=9)
habiller(ax_c, "Où part la chaleur ?")
ax_c.set_xlim(-1.2, 1.2); ax_c.set_ylim(-1.2, 1.2); ax_c.set_aspect('equal')
ax_c.set_xticks([]); ax_c.set_yticks([])
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')

c_m, c_f, c_e, c_b, c_c, c_i = (Calque(anim, a) for a in (ax_m, ax_f, ax_e, ax_b, ax_c, ax_i))
paquets_m, = ax_m.plot([], [], 'o', color='#ff7043', ms=4, zorder=6)
paquets_f, = ax_f.plot([], [], 'o', color='#ff7043', ms=4, zorder=6)
anim.ajouter(paquets_m, paquets_f)

# ============================================================
# WIDGETS
# ============================================================

axs = [fig.add_axes([0.16, y, 0.30, 0.022]) for y in (0.16, 0.12, 0.08, 0.04)]
for a in axs:
    a.set_facecolor('#0d0d20')
sl_beton = Slider(axs[0], 'Béton (cm)', 5, 30, valinit=20, valstep=1, color=COUL['béton'])
sl_iso = Slider(axs[1], 'Laine de verre (cm)', 0, 30, valinit=10, valstep=1,
                color=COUL['laine de verre'])
sl_Tin = Slider(axs[2], 'T intérieure (°C)', 15, 25, valinit=20, valstep=0.5, color='#e74c3c')
sl_Tex = Slider(axs[3], 'T extérieure (°C)', -10, 15, valinit=0, valstep=0.5, color='#3498db')
for sl in (sl_beton, sl_iso, sl_Tin, sl_Tex):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

ax_r = fig.add_axes([0.56, 0.04, 0.20, 0.13])
ax_r.set_facecolor('#0d0d20')
ax_r.set_title("Fenêtre", fontsize=9, color='white', pad=3, loc='left')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(FENETRES), active=2, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

etat = {'fenetre': 'Double vitrage (4/16/4)', 'phase': 0.0}

# ============================================================
# CALCULS
# ============================================================

def couches_mur():
    """Liste (nom, épaisseur en m, résistance surfacique en m²·K/W)."""
    c = [('air int.', 0.02, R_SI), ('plâtre', 0.013, 0.013 / LAMBDA['plâtre'])]
    if sl_iso.val > 0:
        c.append(('laine de verre', sl_iso.val / 100, sl_iso.val / 100 / LAMBDA['laine de verre']))
    c += [('béton', sl_beton.val / 100, sl_beton.val / 100 / LAMBDA['béton']),
          ('air ext.', 0.02, R_SE)]
    return c

def couches_fenetre():
    v = FENETRES[etat['fenetre']]
    if v is None:
        return None
    return ([('air int.', 0.02, R_SI)] + [(n, e, e / LAMBDA[n]) for n, e in v] +
            [('air ext.', 0.02, R_SE)])

def profil(couches, larg, Tin, Tex):
    """Bornes des couches (en cm) et températures aux interfaces."""
    r_tot = sum(r for _, _, r in couches)
    x, T, xs, Ts = 0.0, Tin, [0.0], [Tin]
    for nom, e, r in couches:
        x += larg(nom, e)
        T -= (Tin - Tex) * r / r_tot
        xs.append(x); Ts.append(T)
    return np.array(xs), np.array(Ts), r_tot

# ============================================================
# TRACÉS
# ============================================================

def dessiner_coupe(c, ax, couches, larg, Tin, Tex, flux_m2, paquets, phase):
    xs, Ts, r_tot = profil(couches, larg, Tin, Tex)
    c.debut()
    for k, (nom, e, r) in enumerate(couches):
        c.rectangle(xs[k], -15, xs[k + 1] - xs[k], 45, facecolor=COUL[nom], alpha=0.55,
                    zorder=1)
        if ax is ax_m and nom not in ('air int.', 'air ext.'):
            c.texte((xs[k] + xs[k + 1]) / 2, 27.5, nom, color='white', fontsize=8,
                    ha='center', va='top', rotation=90 if xs[k + 1] - xs[k] < 5 else 0)
        if ax is ax_m:
            dT = Ts[k] - Ts[k + 1]
            c.texte((xs[k] + xs[k + 1]) / 2, -13.5, f'ΔT={dT:.1f}', color='#ddd', fontsize=7.5,
                    ha='center', rotation=90 if xs[k + 1] - xs[k] < 6 else 0)
    c.ligne(xs, Ts, color='white', lw=2.5, zorder=4)
    c.ligne(xs, Ts, 'o', color='white', ms=4, zorder=5)
    c.fin()
    # Paquets d'énergie : leur nombre est proportionnel à la densité de flux
    n = int(min(flux_m2, 400) / 6) + 1
    p = (phase + np.arange(n) / n) % 1.0
    xp = p * xs[-1]
    yp = np.interp(xp, xs, Ts) + ((np.arange(n) * 7.3) % 1 - 0.5) * 6
    paquets.set_data(xp, yp)

def mise_a_jour(dt):
    Tin, Tex = sl_Tin.val, sl_Tex.val
    dT = Tin - Tex
    cm = couches_mur()
    R_mur = sum(r for _, _, r in cm) / S_MUR                 # K/W
    Phi_m = dT / R_mur
    cf = couches_fenetre()
    if cf:
        R_fen = sum(r for _, _, r in cf) / S_FEN
        Phi_f = dT / R_fen
        R_tot = 1 / (1 / R_mur + 1 / R_fen)
    else:
        R_fen, Phi_f, R_tot = None, 0.0, R_mur
    Phi = dT / R_tot
    etat['phase'] = (etat['phase'] + dt * 0.25) % 1.0

    dessiner_coupe(c_m, ax_m, cm, lambda n, e: e * 100 if 'air' not in n else 2,
                   Tin, Tex, Phi_m / S_MUR, paquets_m, etat['phase'])
    if cf:
        dessiner_coupe(c_f, ax_f, cf, lambda n, e: 2.0 if 'air' in n else
                       (1.0 if n == 'verre' else 3.0), Tin, Tex, Phi_f / S_FEN, paquets_f,
                       etat['phase'])
    else:
        c_f.debut()
        c_f.texte(5, 7, 'pas de\nfenêtre', color='#888', fontsize=11, ha='center',
                  va='center')
        c_f.fin()
        paquets_f.set_data([], [])

    # --- Analogie électrique
    c = c_e
    c.debut()
    c.texte(0.3, 8.8, 'T int', color='#e74c3c', fontsize=9, fontweight='bold')
    c.texte(8.4, 8.8, 'T ext', color='#3498db', fontsize=9, fontweight='bold')
    c.ligne([0.8, 0.8, 9.2, 9.2], [8.3, 6.8, 6.8, 8.3], color='#aaa', lw=1.2)
    c.rectangle(3.2, 6.3, 3.6, 1.0, facecolor='#0a0a18', edgecolor='white', lw=1.5, zorder=3)
    c.texte(5.0, 6.8, f'R_mur = {R_mur:.4f} K/W', color='white', fontsize=8.5, ha='center',
            va='center', zorder=4)
    if cf:
        c.ligne([0.8, 0.8, 9.2, 9.2], [6.8, 3.5, 3.5, 6.8], color='#aaa', lw=1.2)
        c.rectangle(3.2, 3.0, 3.6, 1.0, facecolor='#0a0a18', edgecolor='white', lw=1.5, zorder=3)
        c.texte(5.0, 3.5, f'R_fen = {R_fen:.4f} K/W', color='white', fontsize=8.5, ha='center',
                va='center', zorder=4)
        c.texte(5.0, 1.4, 'en DÉRIVATION :\n1/R_tot = 1/R_mur + 1/R_fen', color='#f1c40f',
                fontsize=8.5, ha='center', va='center')
    else:
        c.texte(5.0, 3.5, 'R_tot = R_mur', color='#f1c40f', fontsize=9, ha='center')
    c.texte(5.0, 9.2, 'mur : couches en SÉRIE', color='#ccc', fontsize=8, ha='center')
    c.fin()

    # --- Barres de flux
    c = c_b
    c.debut()
    for k, (v, col) in enumerate(((Phi_m, '#909497'), (Phi_f, '#aed6f1'), (Phi, '#ff7043'))):
        h = min(v, 1000)
        c.rectangle(k + 0.2, 0, 0.6, h, facecolor=col, alpha=0.9)
        c.texte(k + 0.5, h + 15 if h < 930 else h - 60, f'{v:.0f} W', color='white',
                fontsize=9, ha='center')
    c.fin()

    # --- Camembert : part de la fenêtre
    c = c_c
    c.debut()
    part = Phi_f / Phi if Phi > 0 else 0
    th = np.linspace(np.pi / 2, np.pi / 2 - 2 * np.pi * part, 60)
    if part > 0.001:
        c.polygone(np.column_stack([np.r_[0, np.cos(th)], np.r_[0, np.sin(th)]]),
                   facecolor='#aed6f1')
    th2 = np.linspace(np.pi / 2 - 2 * np.pi * part, np.pi / 2 - 2 * np.pi, 60)
    c.polygone(np.column_stack([np.r_[0, np.cos(th2)], np.r_[0, np.sin(th2)]]),
               facecolor='#909497')
    c.texte(0, -1.15, f'fenêtre : {100 * part:.0f} %  (pour {100 * S_FEN / (S_FEN + S_MUR):.0f} %'
            ' de la surface)', color='#aed6f1', fontsize=8, ha='center', va='top')
    c.fin()

    # --- Informations
    c = c_i
    c.debut()
    T = ax_i.transAxes
    E_jour = Phi * 24 / 1000
    lignes = [("Résistances (R = e / (λ·S))", '#f1c40f', 10.5, 'bold')]
    for nom, e, r in cm:
        if 'air' in nom:
            continue
        lignes.append((f"{nom} : e = {e * 100:.1f} cm, λ = {LAMBDA[nom]}", '#ccc', 8.5, 'normal'))
        lignes.append((f"   R = {r / S_MUR:.4f} K/W", 'white', 9, 'normal'))
    lignes += [(f"+ air contre les faces : {(R_SI + R_SE) / S_MUR:.4f} K/W", '#999', 8.5,
                'normal'),
               (f"R_mur = somme = {R_mur:.4f} K/W", 'white', 10, 'bold'),
               ("", None, 0, ''),
               ("Flux", '#f1c40f', 10.5, 'bold'),
               (f"ΔT = {dT:.1f} K", 'white', 9.5, 'normal'),
               (f"Φ_mur = ΔT / R_mur = {Phi_m:.0f} W", '#909497', 9.5, 'normal'),
               (f"Φ_fenêtre = {Phi_f:.0f} W", '#aed6f1', 9.5, 'normal'),
               (f"Φ total = ΔT / R_tot = {Phi:.0f} W", '#ff7043', 10.5, 'bold'),
               ("", None, 0, ''),
               ("Coût du chauffage", '#f1c40f', 10.5, 'bold'),
               (f"{E_jour:.1f} kWh par jour", 'white', 9.5, 'normal'),
               (f"≈ {E_jour * JOURS * PRIX:.0f} € pour {JOURS} jours d'hiver", '#2ecc71', 10,
                'bold'),
               (f"(à {PRIX:.2f} €/kWh, pour ce seul mur)", '#999', 8.5, 'normal')]
    y = 0.97
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.043
    c.fin()

def on_fenetre(label):
    etat['fenetre'] = label

radio.on_clicked(on_fenetre)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(beton=20, iso=0, Tin=20, Tex=0, fen=0):
    sl_beton.set_val(beton); sl_iso.set_val(iso)
    sl_Tin.set_val(Tin); sl_Tex.set_val(Tex)
    radio.set_active(fen)

ETAPES = [
    dict(titre="1. Le flux thermique à travers une paroi",
         texte="Il fait 20 °C dedans et 0 °C dehors. Un transfert thermique a lieu par conduction à travers "
               "le mur, toujours du chaud vers le froid. Le flux thermique Φ est l'énergie transférée par "
               "seconde (en watts).",
         eq=r"$\Phi = \dfrac{Q}{\Delta t}$",
         action=lambda: regler(), cible=lambda: (ax_m, 15.0, 10.0), duree=12),
    dict(titre="2. La résistance thermique",
         texte="Plus la résistance thermique de la paroi est grande, plus le flux est faible pour un même "
               "écart de température : c'est l'analogue de la loi d'Ohm (ΔT ↔ U, Φ ↔ I).",
         eq=r"$\Phi = \dfrac{\Delta T}{R_{th}}$",
         cible=lambda: (ax_b, 2.5, 300.0), duree=13),
    dict(titre="3. Ce qui fait la résistance d'une couche",
         texte="Une couche est d'autant plus résistante qu'elle est épaisse et que sa conductivité "
               "thermique λ est faible. Le béton conduit bien la chaleur (λ = 1,75 W·m⁻¹·K⁻¹), la laine "
               "de verre très mal (λ = 0,035) : c'est un isolant.",
         eq=r"$R_{th} = \dfrac{e}{\lambda\,S}$",
         cible=lambda: (ax_i, 0.5, 0.82), duree=14),
    dict(titre="4. On ajoute 10 cm de laine de verre",
         texte="Les couches sont traversées par le même flux : elles sont en SÉRIE, leurs résistances "
               "s'ajoutent. Avec 10 cm d'isolant, le flux est divisé par 10 environ !",
         eq=r"$R_{\mathrm{mur}} = R_1 + R_2 + R_3 + \ldots$",
         action=lambda: regler(iso=10), cible=lambda: (ax_b, 0.5, 90.0), duree=14),
    dict(titre="5. Le profil de température",
         texte="Dans chaque couche, la température chute de ΔT = R × Φ : la chute est la plus forte dans "
               "la couche la plus résistante. Presque toute la différence de température se fait dans "
               "l'isolant.",
         eq=r"$\Delta T_i = R_i\,\Phi$",
         cible=lambda: (ax_m, 8.0, 10.0), duree=14),
    dict(titre="6. Une fenêtre en simple vitrage",
         texte="Le mur et la fenêtre sont soumis au même écart de température : ils sont en DÉRIVATION. "
               "Ce sont les inverses des résistances qui s'ajoutent. La fenêtre ne fait que 17 % de la "
               "surface, mais laisse passer l'essentiel de la chaleur !",
         eq=r"$\dfrac{1}{R_{tot}} = \dfrac{1}{R_{\mathrm{mur}}} + \dfrac{1}{R_{\mathrm{fen}}}$",
         action=lambda: regler(iso=10, fen=1), cible=lambda: (ax_c, 0.4, 0.4), duree=15),
    dict(titre="7. Le double vitrage",
         texte="La lame d'air (très mauvaise conductrice) entre les deux vitres augmente fortement la "
               "résistance de la fenêtre : les pertes diminuent beaucoup. Le coût du chauffage aussi.",
         eq=r"$E = \Phi \times \Delta t$",
         action=lambda: regler(iso=10, fen=2), cible=lambda: (ax_i, 0.5, 0.18), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(mise_a_jour)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Sans laine de verre (0 cm), puis avec 10 cm : de combien le flux à
#    travers le mur diminue-t-il ? Où la température chute-t-elle le plus ?
# 2. Doublez l'épaisseur de béton : est-ce aussi efficace que 2 cm d'isolant ?
#    (comparez λ : 1,75 contre 0,035 W·m⁻¹·K⁻¹)
# 3. Simple vitrage : la fenêtre ne fait que 17 % de la surface mais laisse
#    passer la majorité de la chaleur ! Passez en double vitrage.
# 4. Pourquoi les résistances du mur s'ajoutent-elles, alors que pour le mur
#    et la fenêtre ce sont les inverses (1/R) qui s'ajoutent ?
