# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Fluides au repos — pression, loi de Mariotte, statique des fluides
# Niveau : Première spécialité (Chap. 17 : fluides au repos)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - Modèle microscopique : les particules d'un gaz sont en mouvement
#   désordonné et frappent les parois → force pressante F = P × S.
# - Loi de Mariotte (température et quantité de gaz constantes) :
#       P × V = constante
# - Loi fondamentale de la statique des fluides (liquide incompressible) :
#       P_B − P_A = ρ × g × (z_A − z_B)
#   à la profondeur h sous la surface : P = P_atm + ρ g h
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

G = 9.81
P_ATM = 1.013e5
FLUIDES = {'eau douce': 1000, 'eau de mer': 1025, 'huile': 920, 'mercure': 13600}
N = 80
rng = np.random.default_rng(3)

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
titre = fig.suptitle("", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax = fig.add_axes([0.02, 0.22, 0.45, 0.70])
ax_g = fig.add_axes([0.52, 0.55, 0.20, 0.35])
ax_i = fig.add_axes([0.50, 0.05, 0.49, 0.42])
ax.set_facecolor('#0d0d20'); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax.set_xlim(0, 10); ax.set_ylim(0, 10)
ax_g.set_facecolor('#080818'); ax_g.tick_params(colors='#aaa', labelsize=8)
ax_g.grid(True, alpha=0.15, color='#444')
for sp in ax_g.spines.values(): sp.set_edgecolor('#333')
ax_m = fig.add_axes([0.76, 0.55, 0.22, 0.35])
ax_m.set_facecolor('#0d0d20'); ax_m.set_xticks([]); ax_m.set_yticks([])
for sp in ax_m.spines.values(): sp.set_edgecolor('#333')
ax_m.set_xlim(-1.2, 1.2); ax_m.set_ylim(-1.2, 1.2); ax_m.set_aspect('equal')
ax_m.set_title("Manomètre", fontsize=9.5, color='white', pad=3)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
part, = ax.plot([], [], 'o', color='#85c1e9', ms=5, ls='none', zorder=4)
courbe, = ax_g.plot([], [], color='#e67e22', lw=2)
pt, = ax_g.plot([], [], 'o', color='white', ms=8, mec='#f1c40f', mew=2)
anim.ajouter(part, courbe, pt)
c, c_m, c_i = Calque(anim, ax), Calque(anim, ax_m), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def radio_(rect, noms, actif, t):
    a = fig.add_axes(rect); a.set_facecolor('#0d0d20')
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_title(t, fontsize=8.5, color='white', pad=2)
    r = sans_blit(RadioButtons, a, noms, active=actif, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(9)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio = radio_([0.02, 0.03, 0.15, 0.14], ['Gaz : Mariotte', 'Liquide : statique'], 0, 'mode')
radio_f = radio_([0.18, 0.03, 0.08, 0.14], list(FLUIDES), 0, 'liquide')
a1 = fig.add_axes([0.35, 0.13, 0.11, 0.022]); a1.set_facecolor('#0d0d20')
sl_V = Slider(a1, 'volume V (mL)', 10, 60, valinit=40, valstep=1, color='#3498db')
a2 = fig.add_axes([0.35, 0.07, 0.11, 0.022]); a2.set_facecolor('#0d0d20')
sl_h = Slider(a2, 'profondeur h (m)', 0, 40, valinit=10, valstep=0.5, color='#2ecc71')
for s in (sl_V, sl_h):
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)

etat = {'mode': 'gaz', 'fluide': 'eau douce', 'P': rng.uniform([0.6, 2.1], [7.0, 7.9], (N, 2)),
        'V': rng.normal(0, 3, (N, 2)), 'chocs': [], 't': 0.0}
PV0 = 1.0e5 * 40e-6               # P × V : 1,0 bar pour 40 mL

def recadrer(v=None):
    if etat['mode'] == 'gaz':
        V = np.linspace(10, 60, 100)
        courbe.set_data(1 / V, PV0 / (V * 1e-6) / 1e5)
        ax_g.set_xlim(0, 0.11); ax_g.set_ylim(0, 4.5)
        ax_g.set_xlabel("1/V (mL⁻¹)", fontsize=8.5, color='#aaa', labelpad=1)
        ax_g.set_ylabel("P (bar)", fontsize=8.5, color='#aaa')
        ax_g.set_title("P en fonction de 1/V", fontsize=9.5, color='white', pad=3)
    else:
        rho = FLUIDES[etat['fluide']]
        h = np.linspace(0, 40, 50)
        courbe.set_data(h, (P_ATM + rho * G * h) / 1e5)
        ax_g.set_xlim(0, 40); ax_g.set_ylim(0, (P_ATM + rho * G * 40) / 1e5 * 1.1)
        ax_g.set_xlabel("h (m)", fontsize=8.5, color='#aaa', labelpad=1)
        ax_g.set_ylabel("P (bar)", fontsize=8.5, color='#aaa')
        ax_g.set_title("P en fonction de la profondeur", fontsize=9.5, color='white', pad=3)
    anim.tout_redessiner()

# ============================================================
# TRACÉS
# ============================================================

def manometre(P_bar, Pmax):
    c_m.debut()
    th = np.linspace(np.radians(220), np.radians(-40), 60)
    c_m.ligne(np.cos(th), np.sin(th), color='#aab7b8', lw=3)
    for k in range(6):
        a = np.radians(220 - 260 * k / 5)
        c_m.ligne([0.85 * np.cos(a), np.cos(a)], [0.85 * np.sin(a), np.sin(a)], color='#aab7b8', lw=1.5)
        c_m.texte(0.65 * np.cos(a), 0.65 * np.sin(a), fmt(Pmax * k / 5, 1), color='#aaa', fontsize=7.5, ha='center',
                  va='center')
    a = np.radians(220 - 260 * min(P_bar / Pmax, 1))
    c_m.fleche(0, 0, 0.8 * np.cos(a), 0.8 * np.sin(a), color='#e74c3c', lw=2.5, taille=12)
    c_m.texte(0, -0.75, f"{fmt(P_bar, 2)} bar", color='white', fontsize=11, ha='center', fontweight='bold')
    c_m.fin()

def update(dt):
    etat['t'] += dt
    c.debut()
    if etat['mode'] == 'gaz':
        part.set_visible(True)
        V = sl_V.val
        xp = 0.5 + 7.5 * V / 60                          # position du piston
        P, Vv = etat['P'], etat['V']
        P += Vv * dt
        nchoc = 0
        for k in (0, 1):
            lo, hi = (0.6, xp - 0.1) if k == 0 else (2.1, 7.9)
            m1 = P[:, k] < lo; m2 = P[:, k] > hi
            Vv[m1 | m2, k] *= -1
            nchoc += int(m2.sum()) if k == 0 else 0
            P[:, k] = np.clip(P[:, k], lo, hi)
        part.set_data(P[:, 0], P[:, 1])
        Pbar = PV0 / (V * 1e-6) / 1e5
        c.rectangle(0.5, 2.0, 7.6, 6.0, facecolor='none', edgecolor='#d5dbdb', lw=2)
        c.rectangle(xp, 2.05, 0.3, 5.9, facecolor='#7f8c8d', edgecolor='white', lw=1)
        c.rectangle(xp + 0.3, 4.7, 1.8, 0.6, facecolor='#7f8c8d')
        c.fleche(xp + 2.8, 5.0, xp + 2.2, 5.0, color='#f1c40f', lw=2.5, taille=14)
        c.texte(xp + 2.9, 5.6, 'F', color='#f1c40f', fontsize=12, fontweight='bold')
        c.texte(4.0, 1.2, f"V = {V:.0f} mL   →   P = {fmt(Pbar)} bar", color='white', fontsize=11, ha='center',
                fontweight='bold')
        c.texte(4.0, 8.6, "les chocs des particules sur la paroi créent la force pressante", color='#ccc', fontsize=9,
                ha='center')
        pt.set_data([1 / V], [Pbar])
        manometre(Pbar, 4.0)
        lignes = [
            ("Modèle microscopique d'un gaz", '#f1c40f', 11, 'bold', False),
            ("Les particules sont en mouvement incessant et désordonné ; leurs chocs sur les parois exercent une "
             "force pressante.", '#ccc', 9.5, 'normal', False),
            (r"$F = P \times S \qquad (P\ \mathrm{en\ Pa},\ S\ \mathrm{en\ m^2})$", 'white', 13, 'normal', True),
            ("Loi de Mariotte (T et quantité de gaz constantes)", '#f1c40f', 11, 'bold', False),
            (r"$P \times V = \mathrm{constante} = %s \times %d = %s\ \mathrm{bar \cdot mL}$" % (fmt(Pbar), V,
                                                                                             fmt(Pbar * V, 0)),
             'white', 13, 'normal', True),
            ("Si l'on divise le volume par deux, la pression double : P est proportionnelle à 1/V.", '#ccc', 9.5,
             'normal', False),
        ]
        titre.set_text("Pression d'un gaz : loi de Mariotte")
    else:
        part.set_visible(False)
        rho = FLUIDES[etat['fluide']]
        h = sl_h.val
        P = P_ATM + rho * G * h
        c.rectangle(0.3, 0.3, 9.4, 8.2, facecolor='#1f618d' if etat['fluide'] != 'mercure' else '#7f8c8d', alpha=0.6)
        c.ligne([0.3, 9.7], [8.5, 8.5], color='#aed6f1', lw=2)
        c.texte(0.5, 8.8, 'surface : P_atm = 1,013 bar', color='#ddd', fontsize=9)
        y = 8.5 - 8.0 * h / 40
        c.ligne([5.0], [y], 'o', color='#f39c12', ms=18, mec='white', zorder=6)
        c.texte(5.6, y, 'plongeur', color='#f39c12', fontsize=10, va='center')
        c.fleche(3.8, 8.5, 3.8, y, style='<->', color='white', lw=1.4, taille=10)
        c.texte(3.6, (8.5 + y) / 2, f"h = {fmt(h, 1)} m", color='white', fontsize=10, ha='right', va='center')
        for k in range(1, 5):
            yy = 8.5 - 8.0 * k * 10 / 40
            c.ligne([0.3, 0.8], [yy, yy], color='#aaa', lw=1)
            c.texte(0.9, yy, f"{k * 10} m", color='#aaa', fontsize=8, va='center')
        pt.set_data([h], [P / 1e5])
        manometre(P / 1e5, 6.0 if etat['fluide'] != 'mercure' else 60.0)
        lignes = [
            ("Loi fondamentale de la statique des fluides", '#f1c40f', 11, 'bold', False),
            (r"$P_B - P_A = \rho\,g\,(z_A - z_B) \qquad P = P_{atm} + \rho\,g\,h$", 'white', 13, 'normal', True),
            (f"{etat['fluide']} : ρ = {rho} kg/m³", '#ccc', 10, 'normal', False),
            (r"$P = 1{,}013\times 10^5 + %d \times 9{,}81 \times %s = %s\ \mathrm{bar}$" % (rho, fmt(h, 1),
                                                                                         fmt(P / 1e5)),
             'white', 13, 'normal', True),
            ("Dans l'eau, la pression augmente d'environ 1 bar tous les 10 m.", '#ccc', 9.5, 'normal', False),
            ("La pression ne dépend que de la profondeur, pas de la forme du récipient.", '#aaa', 9.5, 'normal',
             False),
        ]
        titre.set_text("Pression dans un liquide : loi de la statique des fluides")
    c.fin()

    c_i.debut()
    T = ax_i.transAxes
    y = 0.94
    for txt, col, taille, poids, maths in lignes:
        c_i.texte(0.03, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top', wrap=True)
        y -= 0.19 if maths else 0.12
    c_i.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_mode(label):
    etat['mode'] = 'gaz' if label.startswith('Gaz') else 'liquide'
    recadrer()

def on_fluide(label):
    etat['fluide'] = label
    recadrer()

radio.on_clicked(on_mode)
radio_f.on_clicked(on_fluide)

# ============================================================
# LANCEMENT
# ============================================================

recadrer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(mode=0, V=40, h=10, fluide=0):
    radio.set_active(mode)
    radio_f.set_active(fluide)
    for s, v in ((sl_V, V), (sl_h, h)):
        if s.val != v:
            s.set_val(v)

ETAPES = [
    dict(titre="1. Le modèle microscopique d'un gaz",
         texte="Un gaz est constitué de particules très espacées, en mouvement incessant et désordonné. Elles "
               "frappent sans cesse les parois du récipient.",
         eq=r"$\mathrm{gaz} : \mathrm{particules\ en\ agitation}$",
         action=lambda: regler(), cible=lambda: (ax, 3.0, 5.0), duree=11),
    dict(titre="2. La force pressante",
         texte="Les chocs des particules exercent sur une paroi de surface S une force pressante perpendiculaire à "
               "la paroi. La pression est la force par unité de surface.",
         eq=r"$P = \dfrac{F}{S} \qquad 1\ \mathrm{bar} = 10^5\ \mathrm{Pa}$",
         cible=lambda: (ax, 5.9, 5.0), duree=12),
    dict(titre="3. La loi de Mariotte",
         texte="On comprime le gaz de 40 mL à 20 mL à température constante : les particules frappent plus souvent "
               "les parois, la pression double.",
         eq=r"$P \times V = \mathrm{constante} \qquad 1{,}0 \times 40 = 2{,}0 \times 20$",
         action=lambda: regler(V=20), cible=lambda: (ax_m, 0, 0), duree=13),
    dict(titre="4. P proportionnelle à 1/V",
         texte="Le graphique de P en fonction de 1/V est une droite passant par l'origine : la pression est "
               "inversement proportionnelle au volume.",
         eq=r"$P = \dfrac{\mathrm{cste}}{V}$",
         cible=lambda: (ax_g, 0.05, 2.0), duree=11),
    dict(titre="5. La pression dans un liquide",
         texte="Dans un liquide au repos, la pression augmente avec la profondeur : le poids de la colonne de "
               "liquide au-dessus s'ajoute à la pression atmosphérique.",
         eq=r"$P = P_{atm} + \rho\,g\,h$",
         action=lambda: regler(mode=1, h=10), cible=lambda: (ax, 5.0, 6.5), duree=12),
    dict(titre="6. La loi fondamentale de la statique des fluides",
         texte="Entre deux points A et B d'un même liquide, l'écart de pression ne dépend que de la différence "
               "d'altitude. À 10 m sous l'eau, la pression a doublé.",
         eq=r"$P_B - P_A = \rho\,g\,(z_A - z_B) \qquad P(10\ \mathrm{m}) \approx 2\ \mathrm{bar}$",
         cible=lambda: (ax_i, 0.4, 0.6, 'axes'), duree=13),
    dict(titre="7. Plus profond",
         texte="À 30 m, la pression atteint 4 bar : le plongeur doit respirer un air à cette pression pour pouvoir "
               "gonfler ses poumons.",
         eq=r"$P(30\ \mathrm{m}) = 1{,}013 + 2{,}94 \approx 4{,}0\ \mathrm{bar}$",
         action=lambda: regler(mode=1, h=30), cible=lambda: (ax_m, 0, 0), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Divisez le volume par deux : que devient la pression ?
# 2. Le graphique P = f(1/V) est-il une droite passant par l'origine ?
# 3. À quelle profondeur la pression vaut-elle 2 bar dans l'eau ?
# 4. Comparez eau douce et eau de mer à 30 m.
