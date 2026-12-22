# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Les étapes d'une synthèse organique et son rendement
# Niveau : Première spécialité (Chap. 14 : synthèse organique)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Synthèse de l'aspirine :
#   acide salicylique + anhydride acétique → aspirine + acide acétique
#   C₇H₆O₃ + C₄H₆O₃ → C₉H₈O₄ + C₂H₄O₂
# Étapes : 1. transformation (chauffage à reflux : on accélère la réaction
#          sans perdre d'espèces volatiles) ; 2. isolement (cristallisation
#          dans l'eau froide, filtration sur Büchner) ; 3. purification
#          (recristallisation, séchage) ; 4. analyse (CCM, température de
#          fusion).
# Rendement : η = n_obtenue / n_max   (n_max calculée avec le réactif
#             limitant, ici l'acide salicylique)
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

ETAPES_S = ['1. Transformation (reflux)', '2. Isolement (Büchner)', '3. Purification', '4. Analyse (CCM)']
M_AS, M_ASP = 138.0, 180.0
rng = np.random.default_rng(6)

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
titre = fig.suptitle("Synthèse de l'aspirine : étapes et rendement", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax = fig.add_axes([0.02, 0.22, 0.50, 0.70])
ax_i = fig.add_axes([0.55, 0.05, 0.44, 0.87])
ax.set_facecolor('#0d0d20'); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax.set_xlim(0, 10); ax.set_ylim(0, 12)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
c, c_i = Calque(anim, ax), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.02, 0.03, 0.17, 0.15]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, ETAPES_S, active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
a1 = fig.add_axes([0.30, 0.13, 0.20, 0.022]); a1.set_facecolor('#0d0d20')
sl_a = Slider(a1, 'acide salicylique (g)', 1, 10, valinit=5.0, valstep=0.1, color='#3498db')
a2 = fig.add_axes([0.30, 0.08, 0.20, 0.022]); a2.set_facecolor('#0d0d20')
sl_o = Slider(a2, 'aspirine obtenue (g)', 0.5, 13, valinit=4.6, valstep=0.1, color='#2ecc71')
for s in (sl_a, sl_o):
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)

etat = {'etape': 0, 't': 0.0}

# ============================================================
# DESSINS DES ÉTAPES
# ============================================================

def reflux(t):
    c.rectangle(3.0, 0.5, 4.0, 1.6, facecolor='#566573', edgecolor='#aab7b8')        # chauffe-ballon
    c.texte(5.0, 1.0, 'chauffe-ballon', color='#ddd', fontsize=8.5, ha='center')
    th = np.linspace(0, 2 * np.pi, 60)
    c.polygone(np.column_stack([5 + 1.3 * np.cos(th), 3.2 + 1.3 * np.sin(th)]), facecolor='#d6eaf8', alpha=0.25,
               edgecolor='#d5dbdb', lw=1.5)
    c.polygone(np.column_stack([5 + 1.25 * np.cos(th), 3.2 + 1.25 * np.minimum(np.sin(th), 0.1)]),
               facecolor='#f9e79f', alpha=0.6)
    # bulles d'ébullition
    for k in range(8):
        y = 2.2 + ((t * 0.8 + k * 0.13) % 1.0) * 1.0
        c.ligne([4.2 + 0.2 * k], [y], 'o', color='white', ms=3, alpha=0.7)
    c.rectangle(4.75, 4.4, 0.5, 6.0, facecolor='none', edgecolor='#d5dbdb', lw=1.5)    # réfrigérant
    c.rectangle(4.55, 5.0, 0.9, 4.8, facecolor='#5dade2', alpha=0.25, edgecolor='#85c1e9')
    c.texte(5.8, 9.4, 'sortie d\'eau', color='#85c1e9', fontsize=8.5)
    c.texte(5.8, 5.2, 'entrée d\'eau', color='#85c1e9', fontsize=8.5)
    c.fleche(6.6, 5.0, 5.5, 5.0, color='#85c1e9', lw=1.5, taille=10)
    c.fleche(5.5, 9.6, 6.6, 9.6, color='#85c1e9', lw=1.5, taille=10)
    # vapeurs qui montent, gouttes qui retombent
    for k in range(5):
        u = (t * 0.5 + k * 0.2) % 1.0
        c.ligne([4.95], [4.5 + u * 3.0], 'o', color='#f5f5f5', ms=4, alpha=0.6)
        c.ligne([5.05], [7.5 - u * 3.0], 'o', color='#f9e79f', ms=4)
    c.texte(5.0, 11.4, "Chauffage à reflux", color='#f1c40f', fontsize=12, ha='center', fontweight='bold')
    c.texte(5.0, 10.8, "les vapeurs se condensent et retombent : rien ne s'échappe", color='#ccc', fontsize=9,
            ha='center')

def buchner(t):
    c.polygone([[3.0, 7.5], [7.0, 7.5], [6.3, 6.2], [3.7, 6.2]], facecolor='#ecf0f1', edgecolor='#aab7b8', alpha=0.9)
    c.rectangle(4.7, 4.6, 0.6, 1.6, facecolor='#ecf0f1', edgecolor='#aab7b8')
    c.polygone([[2.8, 4.6], [7.2, 4.6], [7.5, 1.0], [2.5, 1.0]], facecolor='none', edgecolor='#d5dbdb', lw=1.5)
    c.rectangle(2.6, 1.05, 4.8, 0.3 + 1.5 * min(t / 8, 1), facecolor='#d6eaf8', alpha=0.4)
    c.ligne([7.2, 9.0], [4.0, 4.0], color='#aab7b8', lw=3)
    c.texte(9.0, 4.4, 'vers la trompe\nà eau (aspiration)', color='#aaa', fontsize=8.5, ha='right')
    for k in range(30):
        x = 3.6 + (k * 0.37) % 2.8
        y = 6.35 + (k % 4) * 0.12 + 0.25 * min(t / 6, 1)
        c.ligne([x], [y], 's', color='white', ms=4)
    for k in range(4):
        y = 4.4 - ((t * 0.8 + k * 0.25) % 1.0) * 2.5
        c.ligne([5.0], [y], 'o', color='#aed6f1', ms=4)
    c.texte(5.0, 11.4, "Filtration sous vide (Büchner)", color='#f1c40f', fontsize=12, ha='center', fontweight='bold')
    c.texte(5.0, 10.8, "les cristaux d'aspirine restent sur le filtre, le filtrat passe", color='#ccc', fontsize=9,
            ha='center')

def purification(t):
    c.rectangle(3.0, 1.0, 4.0, 4.0, facecolor='none', edgecolor='#d5dbdb', lw=1.5)
    n = int(min(t / 6, 1) * 40)
    for k in range(40):
        x, y = 3.3 + (k * 0.73) % 3.4, 1.2 + (k * 0.41) % 3.0
        if k < n:
            c.ligne([x], [y], 'D', color='white', ms=6, alpha=0.9)
        else:
            c.ligne([x], [y], 'o', color='#f9e79f', ms=3, alpha=0.4)
    c.texte(5.0, 11.4, "Recristallisation", color='#f1c40f', fontsize=12, ha='center', fontweight='bold')
    c.texte(5.0, 10.8, "on dissout à chaud puis on refroidit : les impuretés restent en solution", color='#ccc',
            fontsize=9, ha='center')
    c.texte(5.0, 6.0, "puis séchage à l'étuve", color='#aaa', fontsize=9.5, ha='center')

def analyse(t):
    c.rectangle(3.5, 1.0, 3.0, 8.0, facecolor='#ecf0f1', edgecolor='#bdc3c7')
    c.ligne([3.5, 6.5], [2.0, 2.0], color='#7f8c8d', lw=1, ls='--')
    s = min(t / 8, 1)
    front = 2.0 + 6.0 * s
    c.rectangle(3.52, 1.02, 2.96, front - 1.02, facecolor='#aed6f1', alpha=0.35)
    pos = [('AS', 4.0, [0.60]), ('brut', 5.0, [0.60, 0.42]), ('pur', 6.0, [0.42])]
    for nom, x, rfs in pos:
        for rf in rfs:
            c.ligne([x], [2.0 + rf * (front - 2.0)], 'o', color='#8e44ad', ms=10)
        c.texte(x, 0.6, nom, color='#ddd', fontsize=9, ha='center')
    c.texte(5.0, 11.4, "Analyse par CCM", color='#f1c40f', fontsize=12, ha='center', fontweight='bold')
    c.texte(5.0, 10.8, "AS : acide salicylique ; le produit pur ne donne qu'une tache", color='#ccc', fontsize=9,
            ha='center')
    c.texte(8.2, 5.0, "T_fusion\nmesurée : 135 °C\n(aspirine : 135 °C)", color='#aaa', fontsize=9, ha='center')

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    etat['t'] += dt
    t = etat['t']
    c.debut()
    (reflux, buchner, purification, analyse)[etat['etape']](t)
    c.fin()
    m = sl_a.val
    n_max = m / M_AS
    m_max = n_max * M_ASP
    n_obt = sl_o.val / M_ASP
    eta = n_obt / n_max
    c_i.debut()
    T = ax_i.transAxes
    lignes = [
        ("Équation de la réaction", '#f1c40f', 11, 'bold', False),
        (r"$\mathrm{C_7H_6O_3 + C_4H_6O_3 \rightarrow C_9H_8O_4 + C_2H_4O_2}$", 'white', 13, 'normal', True),
        ("acide salicylique + anhydride acétique (en excès) → aspirine + acide acétique", '#ccc', 9, 'normal', False),
        ("", None, 0, '', False),
        ("Les étapes d'une synthèse", '#f1c40f', 11, 'bold', False),
    ] + [((('▶ ' if k == etat['etape'] else '   ') + e), '#2ecc71' if k == etat['etape'] else '#888', 10,
          'bold' if k == etat['etape'] else 'normal', False) for k, e in enumerate(ETAPES_S)] + [
        ("", None, 0, '', False),
        ("Rendement", '#f1c40f', 11, 'bold', False),
        (r"$n_{max} = \dfrac{m_{AS}}{M_{AS}} = \dfrac{%s}{138} = %s\ \mathrm{mol}$" % (fmt(m, 1), fmt(n_max, 4)),
         'white', 12, 'normal', True),
        (f"masse maximale d'aspirine : {fmt(m_max)} g", '#ccc', 10, 'normal', False),
        (r"$\eta = \dfrac{n_{obtenue}}{n_{max}} = \dfrac{m_{obtenue}}{m_{max}} = %s\ \%%$" % fmt(100 * eta, 0), 'white',
         13, 'normal', True),
        (("rendement impossible (> 100 %) : produit humide ou impur !" if eta > 1 else
          "pertes : réaction incomplète, transferts, filtration, recristallisation"), '#e74c3c' if eta > 1 else '#aaa',
         9.5, 'bold' if eta > 1 else 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.085 if maths else 0.046
    c_i.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_etape(label):
    etat['etape'] = ETAPES_S.index(label)
    etat['t'] = 0.0

radio.on_clicked(on_etape)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(k=0, a=5.0, o=4.6):
    radio.set_active(k)
    for s, v in ((sl_a, a), (sl_o, o)):
        if s.val != v:
            s.set_val(v)

ETAPES = [
    dict(titre="1. La transformation chimique",
         texte="On fait réagir l'acide salicylique avec l'anhydride acétique, en excès. Le chauffage accélère la "
               "réaction (facteur cinétique).",
         eq=r"$\mathrm{C_7H_6O_3 + C_4H_6O_3 \rightarrow C_9H_8O_4 + C_2H_4O_2}$",
         action=lambda: regler(0), cible=lambda: (ax_i, 0.4, 0.9, 'axes'), duree=12),
    dict(titre="2. Le chauffage à reflux",
         texte="Les vapeurs montent dans le réfrigérant, refroidi par une circulation d'eau, s'y condensent et "
               "retombent dans le ballon : on chauffe longtemps sans perdre de matière.",
         eq=r"$\mathrm{chauffer\ sans\ perte\ d'espèces\ volatiles}$",
         cible=lambda: (ax, 5.0, 7.0), duree=13),
    dict(titre="3. Isoler le produit",
         texte="On verse le mélange dans l'eau glacée : l'aspirine, peu soluble à froid, cristallise. On la récupère "
               "par filtration sous vide sur un Büchner.",
         eq=r"$\mathrm{cristallisation} + \mathrm{filtration\ sous\ vide}$",
         action=lambda: regler(1), cible=lambda: (ax, 5.0, 6.6), duree=13),
    dict(titre="4. Purifier",
         texte="Le solide brut contient des impuretés. On le recristallise : dissolution dans un minimum de solvant "
               "chaud, puis refroidissement ; les impuretés restent dissoutes. On sèche les cristaux.",
         eq=r"$\mathrm{recristallisation}$",
         action=lambda: regler(2), cible=lambda: (ax, 5.0, 3.0), duree=13),
    dict(titre="5. Analyser",
         texte="Par CCM, le produit brut montre encore la tache de l'acide salicylique ; le produit pur n'en a "
               "qu'une. La température de fusion confirme l'identité et la pureté.",
         eq=r"$T_{fusion}(\mathrm{aspirine}) = 135\ \mathrm{°C}$",
         action=lambda: regler(3), cible=lambda: (ax, 5.0, 5.0), duree=13),
    dict(titre="6. La quantité maximale",
         texte="L'anhydride étant en excès, l'acide salicylique est limitant : on peut obtenir au plus autant de "
               "moles d'aspirine que d'acide salicylique introduit.",
         eq=r"$n_{max} = \dfrac{5{,}0}{138} = 3{,}62 \times 10^{-2}\ \mathrm{mol} \quad m_{max} = 6{,}52\ \mathrm{g}$",
         cible=lambda: (ax_i, 0.4, 0.42, 'axes'), duree=12),
    dict(titre="7. Le rendement",
         texte="On obtient 4,6 g d'aspirine sèche. Le rendement est inférieur à 100 % à cause des pertes à chaque "
               "étape.",
         eq=r"$\eta = \dfrac{m_{obtenue}}{m_{max}} = \dfrac{4{,}6}{6{,}52} = 71\ \%$",
         cible=lambda: (ax_i, 0.4, 0.3, 'axes'), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Pourquoi chauffe-t-on ? Pourquoi à reflux ?
# 2. Calculez la masse maximale d'aspirine pour 5,0 g d'acide salicylique.
# 3. On obtient 4,6 g : quel est le rendement ?
# 4. Comment la CCM montre-t-elle que le produit brut est impur ?
