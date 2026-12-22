# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Capteur capacitif — mesurer un niveau de liquide
# Niveau : Terminale spécialité (chapitre 14 : condensateur, circuit RC)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# Deux armatures verticales plongent dans un réservoir.
#   Condensateur plan :  C = ε0·εr·S / d
#   La partie dans l'air (εr = 1) et la partie dans le liquide (εr grand)
#   sont deux condensateurs en parallèle :
#       C = ε0·S/d × [ (1 − f) + εr·f ]     (f : fraction immergée)
#   → C augmente quand le niveau monte : c'est le principe du capteur.
#
# Comment mesurer C ? Un microcontrôleur charge le condensateur à travers
# une résistance R et mesure la durée τ pour atteindre 63 % de E :
#   uC(t) = E·(1 − e^(−t/τ))   avec   τ = R·C   →   C = τ / R
#
# Le même principe sert aux capteurs d'humidité et aux écrans tactiles
# (le doigt modifie la capacité).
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

EPS0 = 8.85e-12
H_PL, L_PL = 0.10, 0.04          # hauteur et largeur des armatures (m)
S = H_PL * L_PL
R = 2e6                          # résistance de charge (Ω)
E_GEN = 5.0                      # tension de charge (V)
LIQUIDES = {'Eau (εr = 80)': (80, '#2e86c1'), 'Éthanol (εr = 25)': (25, '#a9cce3'),
            'Huile (εr = 2,2)': (2.2, '#d4ac0d')}
T_CYCLE = 2.5                    # durée d'une mesure à l'écran (s)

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
titre = fig.suptitle("Capteur capacitif : mesurer un niveau de liquide avec un condensateur",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.02, 0.22, 0.30, 0.70])
ax_u = fig.add_axes([0.38, 0.58, 0.34, 0.33])
ax_cal = fig.add_axes([0.38, 0.17, 0.34, 0.30])
ax_i = fig.add_axes([0.76, 0.22, 0.23, 0.69])

# --- Réservoir et armatures (en cm)
ax_s.set_xlim(0, 12); ax_s.set_ylim(-1, 15); ax_s.set_aspect('equal'); ax_s.axis('off')
ax_s.set_title("Réservoir et capteur (vue en coupe)", fontsize=10, color='white', pad=4)
ax_s.plot([1, 1, 11, 11], [14, 0, 0, 14], color='#ccc', lw=3)
liquide = mpl.patches.Rectangle((1.1, 0.1), 9.8, 5, facecolor='#2e86c1', alpha=0.5, zorder=1)
ax_s.add_patch(liquide)
anim.ajouter(liquide)
X_A, X_B, Y0 = 5.2, 6.8, 1.0      # armatures (largeur dessinée : écart exagéré)
for x in (X_A, X_B):
    ax_s.add_patch(mpl.patches.Rectangle((x - 0.15, Y0), 0.3, 10, facecolor='#aab7b8',
                                         edgecolor='white', zorder=3))
ax_s.plot([X_A, X_A, 3.0], [11, 13.5, 13.5], color='#bbb', lw=1.5)
ax_s.plot([X_B, X_B, 9.0], [11, 13.5, 13.5], color='#bbb', lw=1.5)
ax_s.text(6.0, 14.2, 'vers le microcontrôleur', color='#aaa', fontsize=8.5, ha='center')
ax_s.text(6.0, 0.4, f'armatures : {H_PL * 100:.0f} cm × {L_PL * 100:.0f} cm',
          color='#aaa', fontsize=8, ha='center')
c_s = Calque(anim, ax_s)

# --- Charge du condensateur
ax_u.set_facecolor('#080818')
ax_u.set_title("Mesure : charge à travers R = 2 MΩ", fontsize=10, color='white', pad=4)
ax_u.set_xlim(0, 8); ax_u.set_ylim(0, 5.5)
ax_u.set_xlabel("t (ms)", fontsize=9, color='#aaa')
ax_u.set_ylabel("uC (V)", fontsize=9, color='#aaa')
ax_u.tick_params(colors='#aaa', labelsize=8)
ax_u.grid(True, alpha=0.15, color='#444')
for sp in ax_u.spines.values(): sp.set_edgecolor('#333')
ax_u.axhline(0.63 * E_GEN, color='#888', lw=0.8, ls=':')
ax_u.text(7.9, 0.63 * E_GEN + 0.12, '63 % de E', color='#888', fontsize=8, ha='right')
courbe_u, = ax_u.plot([], [], color='#f1c40f', lw=2.4)
anim.ajouter(courbe_u)
c_u = Calque(anim, ax_u)

# --- Étalonnage C = f(niveau)
ax_cal.set_facecolor('#080818')
ax_cal.set_title("Étalonnage du capteur : C en fonction du niveau", fontsize=10,
                 color='white', pad=4)
ax_cal.set_xlim(0, 100); ax_cal.set_ylim(0, 1500)
ax_cal.set_xlabel("niveau du liquide sur les armatures (%)", fontsize=9, color='#aaa')
ax_cal.set_ylabel("C (pF)", fontsize=9, color='#aaa')
ax_cal.tick_params(colors='#aaa', labelsize=8)
ax_cal.grid(True, alpha=0.15, color='#444')
for sp in ax_cal.spines.values(): sp.set_edgecolor('#333')
c_cal = Calque(anim, ax_cal)

ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
c_i = Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

axs = [fig.add_axes([0.12, y, 0.20, 0.022]) for y in (0.14, 0.10)]
for a in axs:
    a.set_facecolor('#0d0d20')
sl_h = Slider(axs[0], 'Niveau (%)', 0, 100, valinit=40, valstep=1, color='#5dade2')
sl_d = Slider(axs[1], 'Écart d (mm)', 2, 10, valinit=4, valstep=0.5, color='#aaa')
for sl in (sl_h, sl_d):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

ax_r = fig.add_axes([0.76, 0.05, 0.16, 0.12])
ax_r.set_facecolor('#0d0d20')
ax_r.set_title("Liquide", fontsize=9, color='white', pad=3, loc='left')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(LIQUIDES), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

etat = {'liquide': list(LIQUIDES)[0], 't': 0.0}

def capacite(f, d_mm, er):
    return EPS0 * S / (d_mm / 1000) * ((1 - f) + er * f)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    etat['t'] = (etat['t'] + dt) % T_CYCLE
    er, coul = LIQUIDES[etat['liquide']]
    f = sl_h.val / 100
    d = sl_d.val
    Cap = capacite(f, d, er)
    tau = R * Cap                                       # s
    tau_ms = tau * 1000
    C_air, C_plein = capacite(0, d, er), capacite(1, d, er)

    # Échelle de temps du graphique : 4 τ montrés (au plus 8 ms)
    t_fin = min(5 * tau_ms, 8.0)
    prog = min(etat['t'] / (0.8 * T_CYCLE), 1.0)        # la courbe se trace puis reste
    ts = np.linspace(0, t_fin * prog, 200)
    courbe_u.set_data(ts, E_GEN * (1 - np.exp(-ts / tau_ms)))
    uc = E_GEN * (1 - np.exp(-t_fin * prog / tau_ms))

    # --- Réservoir : niveau et charges sur les armatures
    h_cm = Y0 + 10 * f
    liquide.set_height(h_cm - 0.1)
    liquide.set_facecolor(coul)
    c = c_s
    c.debut()
    # Charges dessinées : leur nombre est proportionnel à q = C·uC, et elles se
    # concentrent dans la partie immergée (la charge y est εr fois plus dense)
    nq = int(round(26 * (Cap * uc) / (C_plein * E_GEN)))
    z = np.linspace(0, 1, 400)
    densite = np.where(z < f, er, 1.0)
    cumul = np.cumsum(densite); cumul /= cumul[-1]
    ys = Y0 + 10 * np.interp((np.arange(nq) + 0.5) / max(nq, 1), cumul, z)
    for x, signe, col in ((X_A - 0.5, '+', '#e74c3c'), (X_B + 0.5, '−', '#3498db')):
        for y in ys:
            c.texte(x, y, signe, color=col, fontsize=10, ha='center', va='center',
                    fontweight='bold', zorder=5)
    c.texte(10.8, h_cm + 0.3, f'{sl_h.val:.0f} %', color='white', fontsize=10, ha='right',
            fontweight='bold')
    c.texte(6.0, 12.4, f'C = {Cap * 1e12:.0f} pF', color='#f1c40f', fontsize=12, ha='center',
            fontweight='bold')
    c.fin()

    # --- Courbe de charge : τ
    c = c_u
    c.debut()
    if tau_ms <= 8:
        c.vligne(tau_ms, color='#e67e22', lw=1.2, ls='--')
        c.texte(tau_ms + 0.08, 0.3, f'τ = {tau_ms:.2f} ms', color='#e67e22', fontsize=9.5,
                fontweight='bold')
    else:
        c.texte(7.9, 0.3, f'τ = {tau_ms:.1f} ms (hors du graphique)', color='#e67e22',
                fontsize=9, ha='right')
    c.fin()

    # --- Étalonnage
    c = c_cal
    c.debut()
    niv = np.linspace(0, 100, 50)
    c.ligne(niv, capacite(niv / 100, d, er) * 1e12, color=coul, lw=2)
    c.ligne([sl_h.val], [Cap * 1e12], 'o', color='white', ms=9, zorder=5)
    c.texte(2, 1420, 'droite : C est une fonction affine du niveau', color='#ccc', fontsize=8.5)
    c.fin()

    # --- Informations
    c = c_i
    c.debut()
    T = ax_i.transAxes
    niveau_lu = (Cap - C_air) / (C_plein - C_air) * 100 if C_plein > C_air else 0
    lignes = [("Capacité", '#f1c40f', 10.5, 'bold'),
              ("C = ε0·S/d × [(1 − f) + εr·f]", '#ccc', 9.5, 'normal'),
              (f"S = {S * 1e4:.0f} cm²,  d = {d:.1f} mm,  εr = {er:g}", 'white', 9.5, 'normal'),
              (f"à vide : C = {C_air * 1e12:.1f} pF", '#ccc', 9.5, 'normal'),
              (f"plein  : C = {C_plein * 1e12:.0f} pF", '#ccc', 9.5, 'normal'),
              (f"maintenant : C = {Cap * 1e12:.0f} pF", '#f1c40f', 10.5, 'bold'),
              ("", None, 0, ''),
              ("Mesure par le microcontrôleur", '#f1c40f', 10.5, 'bold'),
              ("il charge C à travers R et mesure", '#ccc', 9, 'normal'),
              ("la durée τ pour atteindre 63 % de E :", '#ccc', 9, 'normal'),
              (f"τ = R·C = {tau_ms:.3f} ms", '#e67e22', 10, 'bold'),
              (f"→ C = τ / R = {Cap * 1e12:.0f} pF", 'white', 9.5, 'normal'),
              (f"→ niveau calculé : {niveau_lu:.0f} %", '#2ecc71', 11, 'bold'),
              ("", None, 0, ''),
              ("Charges : q = C·uC", '#f1c40f', 10.5, 'bold'),
              (f"uC = {uc:.2f} V  →  q = {Cap * uc * 1e9:.2f} nC", 'white', 9.5, 'normal')]
    if er < 5:
        lignes += [("", None, 0, ''),
                   ("Huile : εr faible, C varie peu :", '#e67e22', 9, 'bold'),
                   ("capteur peu sensible !", '#e67e22', 9, 'bold')]
    y = 0.97
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.05
    c.fin()

def on_liquide(label):
    etat['liquide'] = label

radio.on_clicked(on_liquide)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(h=0, d=4, liq=0):
    radio.set_active(liq); sl_d.set_val(d); sl_h.set_val(h)

ETAPES = [
    dict(titre="1. Un condensateur plan",
         texte="Deux armatures métalliques parallèles, séparées par un isolant (ici l'air ou le liquide), "
               "forment un condensateur. Sa capacité dépend de sa géométrie (surface S, écart d) et de "
               "l'isolant, caractérisé par sa permittivité relative εr.",
         eq=r"$C = \dfrac{\varepsilon_0\,\varepsilon_r\,S}{d}$",
         action=lambda: regler(), cible=lambda: (ax_s, 6.0, 6.0), duree=13),
    dict(titre="2. Le liquide fait augmenter la capacité",
         texte="On remplit le réservoir d'eau (εr = 80) jusqu'à 60 % des armatures : la partie immergée "
               "est 80 fois plus « capacitive » que la partie dans l'air. Les deux parties sont en "
               "parallèle.",
         eq=r"$C = \dfrac{\varepsilon_0 S}{d}\,[\,(1-f) + \varepsilon_r f\,]$",
         action=lambda: regler(h=60), cible=lambda: (ax_cal, 60.0, 600.0), duree=14),
    dict(titre="3. Mesurer C : la charge à travers une résistance",
         texte="Le microcontrôleur charge le condensateur à travers une résistance R et suit la tension "
               "uC(t) : c'est la charge d'un circuit RC.",
         eq=r"$u_C(t) = E\,(1 - e^{-t/\tau})$",
         cible=lambda: (ax_u, 1.0, 3.2), duree=13),
    dict(titre="4. La constante de temps",
         texte="Il mesure la durée τ pour atteindre 63 % de E. Comme τ = RC, il en déduit C, puis le "
               "niveau du liquide grâce à l'étalonnage (droite C = f(niveau)).",
         eq=r"$\tau = R\,C \;\Rightarrow\; C = \dfrac{\tau}{R}$",
         cible=lambda: (ax_u, R * capacite(sl_h.val / 100, sl_d.val,
                                            LIQUIDES[etat['liquide']][0]) * 1000, 3.15), duree=14),
    dict(titre="5. Charge et tension",
         texte="La charge des armatures est proportionnelle à la tension : q = C·uC. Avec un plus grand C, "
               "il faut plus de charges pour une même tension, donc plus de temps pour charger.",
         eq=r"$q = C\,u_C$",
         action=lambda: regler(h=95), cible=lambda: (ax_s, 4.7, 6.0), duree=13),
    dict(titre="6. Un liquide peu polaire",
         texte="Avec de l'huile (εr = 2,2), la capacité varie très peu avec le niveau : le capteur est peu "
               "sensible. Ce type de capteur fonctionne bien avec l'eau.",
         eq=r"$\varepsilon_r = 2{,}2 \;\Rightarrow\;$ C varie peu",
         action=lambda: regler(h=60, liq=2), cible=lambda: (ax_cal, 60.0, 40.0), duree=13),
    dict(titre="7. Les autres capteurs capacitifs",
         texte="Même principe pour les capteurs d'humidité (l'eau absorbée change εr) et pour les écrans "
               "tactiles (le doigt modifie la capacité). On rapproche ici les armatures : C augmente.",
         eq=r"$C \propto \dfrac{1}{d}$",
         action=lambda: regler(h=60, d=2), cible=lambda: (ax_cal, 60.0, 860.0), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Faites monter le niveau d'eau : C augmente, la charge est plus lente
#    (τ = RC plus grand). Le microcontrôleur en déduit le niveau.
# 2. Pourquoi le capteur est-il beaucoup plus sensible avec de l'eau
#    qu'avec de l'huile ? (εr = 80 contre 2,2)
# 3. Rapprochez les armatures (d plus petit) : C augmente (C ∝ 1/d).
# 4. Calculez à la main C à vide : ε0·S/d = 8,85e-12 × 4e-3 / 4e-3 = 8,9 pF.
