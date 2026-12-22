# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Transformation chimique — équation ajustée et réactif limitant
# Niveau : Seconde (C7 : compter et transformer la matière)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# On mélange des molécules de réactifs ; elles réagissent par « paquets »
# fixés par les nombres stœchiométriques de l'équation ajustée :
#       CH₄ + 2 O₂ → CO₂ + 2 H₂O
# La transformation s'arrête quand un réactif est épuisé : c'est le
# RÉACTIF LIMITANT. L'autre est en excès.
# Conservation : les atomes ne disparaissent pas, ils se réarrangent.
# Compter la matière : une quantité de matière n (mol) contient
#       N = n × N_A entités  (N_A = 6,02 × 10²³ mol⁻¹)
# Ici, chaque molécule dessinée représente 1 mmol de molécules.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

# Gabarits des molécules : liste de (atome, dx, dy)
FORMES = {
    'CH₄': [('C', 0, 0), ('H', 0.32, 0.32), ('H', -0.32, 0.32), ('H', 0.32, -0.32), ('H', -0.32, -0.32)],
    'O₂': [('O', -0.22, 0), ('O', 0.22, 0)],
    'CO₂': [('C', 0, 0), ('O', -0.42, 0), ('O', 0.42, 0)],
    'H₂O': [('O', 0, 0), ('H', -0.3, -0.25), ('H', 0.3, -0.25)],
    'H₂': [('H', -0.17, 0), ('H', 0.17, 0)],
    'C': [('C', 0, 0)],
    'Fe': [('Fe', 0, 0)],
    'Fe₂O₃': [('Fe', -0.25, 0), ('Fe', 0.25, 0), ('O', 0, 0.38), ('O', -0.45, -0.3), ('O', 0.45, -0.3)],
}
REACTIONS = {
    'Combustion du méthane': ([('CH₄', 1), ('O₂', 2)], [('CO₂', 1), ('H₂O', 2)]),
    "Synthèse de l'eau": ([('H₂', 2), ('O₂', 1)], [('H₂O', 2)]),
    'Combustion du carbone': ([('C', 1), ('O₂', 1)], [('CO₂', 1)]),
    'Oxydation du fer': ([('Fe', 4), ('O₂', 3)], [('Fe₂O₃', 2)]),
}
COUL = {'C': '#555555', 'H': '#f4f6f7', 'O': '#e74c3c', 'Fe': '#b9770e'}
TAILLE = {'C': 11, 'H': 7, 'O': 11, 'Fe': 13}
COUL_ESP = ['#3498db', '#e67e22', '#2ecc71', '#9b59b6']
L, H_ = 14.0, 9.0
N_A = 6.02e23
rng = np.random.default_rng(2)

def fmt(v, n=1):
    return f"{v:.{n}f}".replace('.', ',')

def equation(nom):
    r, p = REACTIONS[nom]
    f = lambda lst: ' + '.join((f"{k} " if k > 1 else '') + e for e, k in lst)
    return f(r) + '  →  ' + f(p)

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
titre = fig.suptitle("Transformation chimique : équation ajustée et réactif limitant", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_r = fig.add_axes([0.02, 0.26, 0.50, 0.62])
ax_b = fig.add_axes([0.56, 0.50, 0.20, 0.38])
ax_i = fig.add_axes([0.56, 0.05, 0.43, 0.40])
ax_a = fig.add_axes([0.79, 0.50, 0.20, 0.38])
ax_r.set_facecolor('#0b1a2a'); ax_r.set_xticks([]); ax_r.set_yticks([])
ax_r.set_xlim(0, L); ax_r.set_ylim(0, H_); ax_r.set_aspect('equal')
for sp in ax_r.spines.values(): sp.set_edgecolor('#566573'); sp.set_linewidth(2)
ax_b.set_facecolor('#080818')
ax_b.tick_params(colors='#aaa', labelsize=8)
ax_b.grid(True, axis='y', alpha=0.15, color='#444')
for sp in ax_b.spines.values(): sp.set_edgecolor('#333')
ax_b.set_title("Nombre de molécules", fontsize=10, color='white', pad=4)
ax_b.set_xticks([])
for ax in (ax_i, ax_a):
    ax.set_facecolor('#0d0d20'); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
ax_a.set_title("Conservation des atomes", fontsize=10, color='white', pad=4)
atomes_l = {k: ax_r.plot([], [], 'o', color=v, ms=TAILLE[k], mec='#222', mew=0.6, ls='none', zorder=4)[0]
            for k, v in COUL.items()}
anim.ajouter(*atomes_l.values())
c_r, c_b, c_i, c_a = (Calque(anim, a) for a in (ax_r, ax_b, ax_i, ax_a))

# ============================================================
# WIDGETS
# ============================================================

ax_rr = fig.add_axes([0.02, 0.03, 0.17, 0.18]); ax_rr.set_facecolor('#0d0d20')
for sp in ax_rr.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_rr, list(REACTIONS), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
a1 = fig.add_axes([0.27, 0.16, 0.20, 0.022]); a1.set_facecolor('#0d0d20')
a2 = fig.add_axes([0.27, 0.11, 0.20, 0.022]); a2.set_facecolor('#0d0d20')
sl_1 = Slider(a1, 'réactif 1 (mmol)', 1, 16, valinit=5, valstep=1, color=COUL_ESP[0])
sl_2 = Slider(a2, 'réactif 2 (mmol)', 1, 16, valinit=8, valstep=1, color=COUL_ESP[1])
for s in (sl_1, sl_2):
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(8.5)
axb = fig.add_axes([0.27, 0.03, 0.10, 0.05])
btn = sans_blit(Button, axb, 'Mélanger', color='#1f4e79', hovercolor='#1f4e79')
btn.label.set_color('white')

etat = {'reac': 'Combustion du méthane', 'mol': [], 't': 0.0, 'n0': (5, 8)}

def melanger(event=None):
    r, p = REACTIONS[etat['reac']]
    etat['mol'] = []
    for (esp, _), n in zip(r, (int(sl_1.val), int(sl_2.val))):
        for _ in range(n):
            etat['mol'].append(dict(esp=esp, x=rng.uniform(0.8, L - 0.8), y=rng.uniform(0.8, H_ - 0.8),
                                    vx=rng.normal(0, 1.2), vy=rng.normal(0, 1.2), a=rng.uniform(0, 6)))
    etat['n0'] = (int(sl_1.val), int(sl_2.val))
    etat['t'] = 0.0
    etat['flash'] = []
    prod = max(int(sl_1.val), int(sl_2.val)) * max(k for _, k in REACTIONS[etat['reac']][1]) + 2
    ax_b.set_ylim(0, max(prod, max(etat['n0']) + 2))
    anim.tout_redessiner()

def compte():
    n = {}
    for m in etat['mol']:
        n[m['esp']] = n.get(m['esp'], 0) + 1
    return n

def reagir():
    """Un « paquet » de réaction si les réactifs sont disponibles (proportions de l'équation)."""
    r, p = REACTIONS[etat['reac']]
    n = compte()
    if any(n.get(e, 0) < k for e, k in r):
        return False
    choisis = []
    for e, k in r:
        idx = [i for i, m in enumerate(etat['mol']) if m['esp'] == e and i not in choisis]
        choisis += list(rng.choice(idx, k, replace=False))
    cx = np.mean([etat['mol'][i]['x'] for i in choisis])
    cy = np.mean([etat['mol'][i]['y'] for i in choisis])
    etat['mol'] = [m for i, m in enumerate(etat['mol']) if i not in choisis]
    for e, k in p:
        for _ in range(k):
            etat['mol'].append(dict(esp=e, x=cx + rng.normal(0, 0.4), y=cy + rng.normal(0, 0.4),
                                    vx=rng.normal(0, 1.2), vy=rng.normal(0, 1.2), a=rng.uniform(0, 6)))
    etat['flash'].append((cx, cy, etat['t']))
    return True

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    etat['t'] += dt
    if etat['t'] > 1.0 and rng.random() < dt * 2.5:
        reagir()
    for m in etat['mol']:
        m['x'] += m['vx'] * dt; m['y'] += m['vy'] * dt; m['a'] += dt
        if not 0.6 < m['x'] < L - 0.6:
            m['vx'] *= -1; m['x'] = np.clip(m['x'], 0.6, L - 0.6)
        if not 0.6 < m['y'] < H_ - 0.6:
            m['vy'] *= -1; m['y'] = np.clip(m['y'], 0.6, H_ - 0.6)
    pos = {k: ([], []) for k in COUL}
    for m in etat['mol']:
        ca, sa = np.cos(m['a']), np.sin(m['a'])
        for at, dx, dy in FORMES[m['esp']]:
            pos[at][0].append(m['x'] + ca * dx - sa * dy)
            pos[at][1].append(m['y'] + sa * dx + ca * dy)
    for k, l in atomes_l.items():
        l.set_data(*pos[k])

    c = c_r
    c.debut()
    etat['flash'] = [f for f in etat['flash'] if etat['t'] - f[2] < 0.6]
    for x, y, t0 in etat['flash']:
        c.ligne([x], [y], 'o', color='#f1c40f', ms=40 * (etat['t'] - t0) / 0.6 + 10, alpha=1 - (etat['t'] - t0) / 0.6,
                mfc='none', mew=2)
    c.texte(L / 2, H_ - 0.2, equation(etat['reac']), color='white', fontsize=13, ha='center', va='top',
            fontweight='bold')
    c.fin()

    r, p = REACTIONS[etat['reac']]
    n = compte()
    especes = [e for e, _ in r] + [e for e, _ in p]
    c = c_b
    c.debut()
    for k, e in enumerate(especes):
        c.rectangle(k - 0.35, 0, 0.7, n.get(e, 0), facecolor=COUL_ESP[k % 4], alpha=0.85)
        c.texte(k, n.get(e, 0) + 0.3, str(n.get(e, 0)), color='white', fontsize=10, ha='center')
        c.texte(k, -0.4, e, color='#ccc', fontsize=9.5, ha='center', va='top', clip_on=False)
    c.fin()

    # --- Conservation des atomes
    tot = {}
    for m in etat['mol']:
        for at, _, _ in FORMES[m['esp']]:
            tot[at] = tot.get(at, 0) + 1
    c = c_a
    c.debut()
    c.texte(0.05, 0.9, "atome   nombre total", color='#aaa', fontsize=9, va='top')
    for k, (at, nb) in enumerate(sorted(tot.items())):
        c.ligne([0.12], [0.72 - 0.15 * k], 'o', color=COUL[at], ms=TAILLE[at], mec='#222', transform=ax_a.transAxes)
        c.texte(0.25, 0.72 - 0.15 * k, f"{at} : {nb}", color='white', fontsize=11, va='center')
    c.texte(0.05, 0.1, "constant pendant toute la transformation", color='#2ecc71', fontsize=8.5)
    c.fin()

    # --- Panneau
    fini = any(n.get(e, 0) < k for e, k in r)
    lim = [e for e, k in r if n.get(e, 0) < k]
    c = c_i
    c.debut()
    T = ax_i.transAxes
    n1, n2 = etat['n0']
    (e1, k1), (e2, k2) = r
    lignes = [
        ("Équation ajustée : " + equation(etat['reac']), '#f1c40f', 11, 'bold'),
        (f"Les réactifs réagissent dans les proportions {k1} {e1} pour {k2} {e2}.", 'white', 10, 'normal'),
        (f"État initial : {n1} mmol de {e1} et {n2} mmol de {e2}", '#ccc', 10, 'normal'),
        (f"{e1} permet {n1 / k1:.1f} « paquets », {e2} en permet {n2 / k2:.1f}".replace('.', ','), '#ccc', 10, 'normal'),
        (("TRANSFORMATION TERMINÉE : réactif limitant = " + ', '.join(lim) +
          ("" if len(lim) == 2 else f" ; {[e for e in (e1, e2) if e not in lim][0]} est en excès")) if fini else
         "… la transformation est en cours", '#2ecc71' if fini else '#aaa', 11, 'bold'),
        ("", None, 0, ''),
        ("Compter la matière : N = n × N_A", '#f1c40f', 11, 'bold'),
        (f"1 mmol = 10⁻³ mol = 6,02 × 10²⁰ molécules : chaque molécule dessinée", '#ccc', 9.5, 'normal'),
        ("en représente 602 000 000 000 000 000 000 !", '#ccc', 9.5, 'normal'),
    ]
    y = 0.95
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.04
            continue
        c.texte(0.03, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.1
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_reac(label):
    etat['reac'] = label
    r, _ = REACTIONS[label]
    sl_1.label.set_text(f"{r[0][0]} (mmol)")
    sl_2.label.set_text(f"{r[1][0]} (mmol)")
    melanger()
    ax_b.set_xlim(-0.6, len(r) + len(REACTIONS[label][1]) - 0.4)
    anim.tout_redessiner()

radio.on_clicked(on_reac)
btn.on_clicked(melanger)

# ============================================================
# LANCEMENT
# ============================================================

on_reac(etat['reac'])
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(REACTIONS)

def regler(k=0, n1=5, n2=8):
    for s, v in ((sl_1, n1), (sl_2, n2)):
        if s.val != v:
            s.set_val(v)
    radio.set_active(k)
    on_reac(NOMS[k])

ETAPES = [
    dict(titre="1. Une transformation chimique",
         texte="Le méthane (gaz de ville) brûle dans le dioxygène : il se forme du dioxyde de carbone et de l'eau. "
               "Les molécules de réactifs se rencontrent et leurs atomes se réarrangent.",
         eq=r"$\mathrm{CH_4 + 2\,O_2 \rightarrow CO_2 + 2\,H_2O}$",
         action=lambda: regler(), cible=lambda: (ax_r, L / 2, H_ - 0.5), duree=13),
    dict(titre="2. Ajuster l'équation",
         texte="Les nombres stœchiométriques (le 2 devant O₂ et H₂O) assurent la conservation des atomes : autant "
               "de C, de H et de O de chaque côté de la flèche.",
         eq=r"$\mathrm{C} : 1 = 1 \qquad \mathrm{H} : 4 = 2\times 2 \qquad \mathrm{O} : 2\times 2 = 2 + 2$",
         cible=lambda: (ax_a, 0.5, 0.6, 'axes'), duree=12),
    dict(titre="3. Les proportions de la réaction",
         texte="Une molécule de CH₄ réagit avec deux molécules de O₂. Avec 5 mmol de CH₄ et 8 mmol de O₂, le "
               "dioxygène ne permet que 4 « paquets » de réaction.",
         eq=r"$\dfrac{n(\mathrm{CH_4})}{1} = 5 \qquad \dfrac{n(\mathrm{O_2})}{2} = 4$",
         cible=lambda: (ax_i, 0.4, 0.62, 'axes'), duree=13),
    dict(titre="4. Le réactif limitant",
         texte="La transformation s'arrête quand le dioxygène est épuisé : c'est le réactif limitant. Il reste "
               "1 mmol de méthane, en excès.",
         eq=r"$\mathrm{réactif\ limitant} : \mathrm{O_2}$",
         cible=lambda: (ax_b, 1, 1), duree=13),
    dict(titre="5. Le mélange stœchiométrique",
         texte="Avec 4 mmol de CH₄ pour 8 mmol de O₂, les réactifs sont dans les proportions de l'équation : ils "
               "sont entièrement consommés tous les deux.",
         eq=r"$\dfrac{n(\mathrm{CH_4})}{1} = \dfrac{n(\mathrm{O_2})}{2}$",
         action=lambda: regler(0, 4, 8), cible=lambda: (ax_b, 0.5, 1), duree=14),
    dict(titre="6. Une autre réaction",
         texte="La synthèse de l'eau : 2 molécules de dihydrogène pour 1 de dioxygène.",
         eq=r"$\mathrm{2\,H_2 + O_2 \rightarrow 2\,H_2O}$",
         action=lambda: regler(1, 10, 3), cible=lambda: (ax_i, 0.4, 0.9, 'axes'), duree=13),
    dict(titre="7. Compter des entités : la mole",
         texte="Les entités sont si nombreuses qu'on les compte par paquets : une mole contient N_A = 6,02 × 10²³ "
               "entités. Chaque molécule dessinée représente 1 mmol.",
         eq=r"$N = n \times N_A \qquad N_A = 6{,}02 \times 10^{23}\ \mathrm{mol^{-1}}$",
         cible=lambda: (ax_i, 0.4, 0.15, 'axes'), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Méthane : 5 mmol de CH₄ et 8 mmol de O₂. Quel est le réactif limitant ?
#    Prévoyez l'état final avant de lancer.
# 2. Trouvez des quantités initiales pour qu'il ne reste aucun réactif
#    (proportions stœchiométriques).
# 3. Vérifiez que le nombre de chaque atome reste constant.
# 4. Combien de molécules contient 1 mol ? 1 mmol ?
