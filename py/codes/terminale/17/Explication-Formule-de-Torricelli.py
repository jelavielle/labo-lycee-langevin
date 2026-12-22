# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# THEOREME DE TORRICELLI
# v = sqrt(2 * g * h)     h = hauteur d'eau AU-DESSUS de l'orifice
#
# Hypothese : section orifice << section cuve
# => vitesse surface ~ 0  (Bernoulli simplifie)
# => v_orifice = sqrt(2 * g * h)
#
# Vidange : dh/dt = -(So/S) * sqrt(2*g*h)
# Solution : h(t) = h0 * (1 - t/t_vid)^2
# avec t_vid = (S/So) * sqrt(2*h0/g)
#
# Portee du jet (cuve posee au sol, orifice a la hauteur H_ori) :
#   t_chute = sqrt(2*H_ori/g)
#   => x = sqrt(2*g*h) * sqrt(2*H_ori/g) = 2*sqrt(h * H_ori)
#
# Niveau : Terminale, STL, Prepa
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : animation fluide en temps réel ; schéma cohérent
#   (h mesurée au-dessus de l'orifice, jet qui retombe au point de portée)
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox
import matplotlib.gridspec as gridspec

G = 9.81

# Géométrie du schéma (unités du dessin)
ECH   = 7.0 / 5.0      # unités par mètre vertical (jusqu'à 5 m d'eau + orifice)
ECH_X = 0.55 * ECH     # échelle horizontale du jet (réduite pour tenir dans le cadre)
CX, CY, CW, EP = 1.5, 1.0, 3.5, 0.18   # cuve : bord gauche, sol, largeur, paroi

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
# FIGURE
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("", fontsize=11, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(1, 2, figure=fig,
                       left=0.04, right=0.95,
                       top=0.92, bottom=0.28,
                       wspace=0.28)

ax_schema = fig.add_subplot(gs[0, 0])
ax_courbe = fig.add_subplot(gs[0, 1])
ax2 = ax_courbe.twinx()                # axe v(t), créé UNE seule fois

# Sliders
ax_sh0 = fig.add_axes([0.20, 0.18, 0.22, 0.025])
ax_sH  = fig.add_axes([0.20, 0.12, 0.22, 0.025])
ax_sSo = fig.add_axes([0.20, 0.06, 0.22, 0.025])

for a in [ax_sh0, ax_sH, ax_sSo]:
    a.set_facecolor('#0d0d20')

sl_h0  = Slider(ax_sh0, 'Hauteur initiale h0 (m)', 0.2, 3.0,
                valinit=2.0, valstep=0.1, color='#3498db')
sl_H   = Slider(ax_sH,  'Hauteur orifice H_ori (m)', 0.1, 2.0,
                valinit=0.5, valstep=0.1, color='#2ecc71')
sl_So  = Slider(ax_sSo, 'Section orifice So/S (%)', 1, 15,
                valinit=5, valstep=1, color='#e74c3c')

for sl in [sl_h0, sl_H, sl_So]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

ax_btn_reset = fig.add_axes([0.55, 0.14, 0.09, 0.06])
ax_btn_play  = fig.add_axes([0.55, 0.06, 0.09, 0.06])
btn_reset = sans_blit(Button, ax_btn_reset, 'Reset', color='#1a1a2e', hovercolor='#2a2a4e')
btn_play  = sans_blit(Button, ax_btn_play,  'Pause', color='#1a1a2e', hovercolor='#2a2a4e')
btn_reset.label.set_color('white')
btn_play.label.set_color('white')

etat = {'t': 0.0, 'pause': False, 'h_cur': 2.0}

# ============================================================
# PHYSIQUE
# ============================================================

def t_vidange(h0, ratio):
    return np.sqrt(2.0 * h0 / G) / ratio

def h_de_t(t, h0, ratio):
    """h(t) = h0*(1 - t/t_vid)^2,  ratio = So/S"""
    val = 1.0 - t / t_vidange(h0, ratio)
    return h0 * val**2 if val > 0 else 0.0

def portee(h, H_ori):
    """Portee horizontale : x = 2*sqrt(h * H_ori)"""
    if h <= 0 or H_ori <= 0:
        return 0.0
    return 2.0 * np.sqrt(h * H_ori)

# ============================================================
# DÉCOR FIXE
# ============================================================

ax_schema.set_facecolor('#060612')
ax_schema.axis('off')
ax_schema.set_xlim(0, 10)
ax_schema.set_ylim(0, 10)
ax_schema.set_title("Schema de la cuve (jet : echelle horizontale reduite)", fontsize=10,
                    color='white', pad=5)
ax_schema.add_patch(patches.Rectangle((0, 0), 10, CY, facecolor='#3d3d3d', alpha=0.9))
ax_schema.text(0.15, 9.7, "Bernoulli : P0 + rho.g.h = P0 + 1/2.rho.v²   =>   v = sqrt(2.g.h)",
               ha='left', va='top', color='#f1c40f', fontsize=8.5,
               bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a1800',
                         edgecolor='#f1c40f', alpha=0.9))
c_schema = Calque(anim, ax_schema)
c_courbe, c_v = Calque(anim, ax_courbe), Calque(anim, ax2)

def construire(val=None):
    """Courbes h(t) et v(t) (quand un réglage change)."""
    h0, ratio = sl_h0.val, sl_So.val / 100.0
    t_vid = t_vidange(h0, ratio)
    for ax in (ax_courbe, ax2):
        ax.cla()
    for liste in list(c_courbe.res.values()) + list(c_v.res.values()):
        anim.retirer(*liste); liste.clear()
    ax_courbe.set_facecolor('#080818')
    ax_courbe.tick_params(colors='#aaa', labelsize=8)
    ax_courbe.grid(True, alpha=0.15, color='#333')
    for sp in ax_courbe.spines.values():
        sp.set_edgecolor('#333')
    ax_courbe.set_xlabel("Temps t (s)", fontsize=9, color='#aaa')
    ax_courbe.set_ylabel("h (m)", fontsize=9, color='#3498db')
    ax_courbe.tick_params(axis='y', colors='#3498db')
    ax_courbe.set_title("Evolution h(t) et v(t) = sqrt(2gh)", fontsize=9, color='white', pad=4)
    t_arr = np.linspace(0, t_vid * 1.05, 400)
    h_arr = np.array([h_de_t(t, h0, ratio) for t in t_arr])
    ax_courbe.set_xlim(0, t_vid * 1.10)
    ax_courbe.set_ylim(0, h0 * 1.20)
    ax_courbe.plot(t_arr, h_arr, color='#3498db', lw=2.2, label="h(t) (m)")
    pente0 = -ratio * np.sqrt(2.0 * G * h0)
    t_tang = np.linspace(0, min(-h0/pente0, t_vid), 100)
    ax_courbe.plot(t_tang, np.maximum(h0 + pente0 * t_tang, 0), color='#f1c40f', lw=1.5,
                   linestyle='-.', alpha=0.85,
                   label="Tangente t=0  (pente=" + f"{pente0:.3f}" + " m/s)")
    ax2.set_ylim(0, np.sqrt(2.0 * G * h0) * 1.20)
    ax2.tick_params(colors='#e74c3c', labelsize=8)
    ax2.set_ylabel("v (m/s)", fontsize=9, color='#e74c3c')
    ax2.yaxis.tick_right(); ax2.yaxis.set_label_position('right')
    ax2.patch.set_visible(False)
    ax2.plot(t_arr, np.sqrt(2.0 * G * h_arr), color='#e74c3c', lw=2.2, linestyle='--',
             label="v(t) = sqrt(2gh) (m/s)")
    ax_courbe.axvline(x=t_vid, color='#f39c12', lw=1.5, linestyle=':', alpha=0.8)
    ax_courbe.text(t_vid * 0.97, h0 * 0.08, "t_vid=" + f"{t_vid:.1f}" + " s", ha='right',
                   color='#f39c12', fontsize=8)
    l1, n1 = ax_courbe.get_legend_handles_labels()
    l2, n2 = ax2.get_legend_handles_labels()
    ax_courbe.legend(l1 + l2, n1 + n2, fontsize=7.5, facecolor='#0d0d20',
                     labelcolor='white', edgecolor='#333', loc='upper right')
    anim.tout_redessiner()

# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    h0, H_ori, ratio = sl_h0.val, sl_H.val, sl_So.val / 100.0
    if not etat['pause']:
        etat['t'] += dt                     # temps réel
        etat['h_cur'] = h_de_t(etat['t'], h0, ratio)
    h_cur, t_cur = etat['h_cur'], etat['t']
    v_jet = np.sqrt(2.0 * G * max(h_cur, 0))

    c = c_schema
    c.debut()
    y_ori = CY + H_ori * ECH                        # hauteur de l'orifice
    y_surf = y_ori + max(h_cur, 0) * ECH            # surface de l'eau
    ch = (H_ori + h0) * 1.15 * ECH                  # hauteur de la cuve
    # Parois et fond
    c.rectangle(CX - EP, CY, EP, ch, facecolor='#7f8c8d', alpha=0.9, zorder=3)
    c.rectangle(CX + CW, y_ori + 0.15, EP, ch - (y_ori - CY) - 0.15, facecolor='#7f8c8d',
                alpha=0.9, zorder=3)
    c.rectangle(CX + CW, CY, EP, y_ori - CY - 0.15, facecolor='#7f8c8d', alpha=0.9, zorder=3)
    # Eau (jusqu'à l'orifice + h au-dessus)
    c.rectangle(CX, CY, CW, y_surf - CY, facecolor='#2980b9', alpha=0.45, zorder=2)
    if h_cur > 0.01:
        xs = np.linspace(CX, CX + CW, 60)
        c.ligne(xs, y_surf + 0.05 * np.sin(xs * 5 + t_cur * 6), color='#74b9ff', lw=1.8,
                alpha=0.9, zorder=4)
        # Cote h (de l'orifice à la surface)
        c.fleche(CX - 0.7, y_ori, CX - 0.7, y_surf, style='<->', color='#3498db', lw=2.0)
        c.texte(CX - 1.2, (y_ori + y_surf) / 2, "h=" + f"{h_cur:.2f}" + "m", ha='center',
                va='center', color='#3498db', fontsize=9, fontweight='bold', rotation=90)
    c.ligne([CX - 0.9, CX], [y_ori, y_ori], color='#3498db', lw=0.8, ls=':')
    # Cote H_ori
    c.fleche(CX + CW + EP + 0.6, CY, CX + CW + EP + 0.6, y_ori, style='<->', color='#2ecc71', lw=1.8)
    c.texte(CX + CW + EP + 1.1, (CY + y_ori) / 2, "H=" + f"{H_ori:.1f}" + "m", ha='center',
            va='center', color='#2ecc71', fontsize=8.5, rotation=90)
    # Orifice
    x_ori = CX + CW + EP
    th = np.linspace(0, 2*np.pi, 16)
    c.polygone(np.column_stack([x_ori + 0.15*np.cos(th), y_ori + 0.15*np.sin(th)]),
               facecolor='#f39c12', zorder=5)
    # Jet parabolique
    if h_cur > 0.02 and v_jet > 0.05:
        t_chute = np.sqrt(2.0 * H_ori / G)
        tj = np.linspace(0, t_chute, 60)
        xj = x_ori + v_jet * tj * ECH_X
        yj = y_ori - 0.5 * G * tj**2 * ECH
        m = xj < 9.8
        frac = min(v_jet / 8.0, 1.0)
        col_j = '#{:02x}{:02x}{:02x}'.format(int(30+180*frac), int(120-80*frac),
                                             int(220-160*frac))
        c.ligne(xj[m], yj[m], color=col_j, lw=2.5, alpha=0.85, zorder=4)
        x_imp = x_ori + portee(h_cur, H_ori) * ECH_X
        if x_imp < 9.6:
            c.ligne(x_imp, CY, 'v', color='#2ecc71', ms=10, zorder=6)
            c.fleche(x_ori, CY - 0.25, x_imp, CY - 0.25, style='<->', color='#2ecc71', lw=1.5)
            c.texte((x_ori + x_imp) / 2, CY - 0.7, "x=" + f"{portee(h_cur, H_ori):.2f}" + " m",
                    ha='center', color='#2ecc71', fontsize=8.5, fontweight='bold')
        c.fleche(x_ori, y_ori, x_ori + min(v_jet * 0.08, 0.8), y_ori, color='#e74c3c', lw=2.2,
                 zorder=6)
        c.texte(x_ori + 0.2, y_ori + 0.35, "v = sqrt(2gh) = " + f"{v_jet:.2f}" + " m/s",
                ha='left', va='bottom', color='#e74c3c', fontsize=8.5, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.25', facecolor='#0a0a18', edgecolor='#e74c3c',
                          alpha=0.9))
    c.texte(0.15, 0.25, "t=" + f"{t_cur:.1f}" + " s   h=" + f"{h_cur:.3f}" + " m   v=" +
            f"{v_jet:.3f}" + " m/s   t_vid=" + f"{t_vidange(h0, ratio):.1f}" + " s",
            ha='left', va='bottom', color='white', fontsize=8.5,
            bbox=dict(boxstyle='round,pad=0.25', facecolor='#0d1b2a', edgecolor='#555',
                      alpha=0.9))
    c.fin()

    # Points courants sur les courbes
    c_courbe.debut(); c_v.debut()
    c_courbe.ligne(t_cur, h_cur, 'o', color='#3498db', ms=10, zorder=6)
    c_v.ligne(t_cur, v_jet, 's', color='#e74c3c', ms=8, zorder=6)
    c_courbe.fin(); c_v.fin()

    titre.set_text("Torricelli  v = sqrt(2gh)   |   h=" + f"{h_cur:.3f}" + " m   v=" +
                   f"{v_jet:.3f}" + " m/s   t=" + f"{t_cur:.1f}" + " s")

def on_reset(event):
    etat['t']     = 0.0
    etat['h_cur'] = sl_h0.val

def on_play(event):
    etat['pause'] = not etat['pause']
    btn_play.label.set_text('Play' if etat['pause'] else 'Pause')
    anim.tout_redessiner()

def on_slider(val):
    on_reset(None)
    construire()

btn_reset.on_clicked(on_reset)
btn_play.on_clicked(on_play)
for sl in [sl_h0, sl_H, sl_So]:
    sl.on_changed(on_slider)

on_reset(None)
construire()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(h0=2.0, H=1.0, So=5):
    for sl, val in ((sl_h0, h0), (sl_H, H), (sl_So, So)):
        if sl.val != val:
            sl.set_val(val)
    on_reset(None)
    etat['pause'] = False

def orifice():
    return ax_schema, CX + CW + EP, CY + sl_H.val * ECH

def surface():
    return ax_schema, CX + CW / 2, CY + (sl_H.val + etat['h_cur']) * ECH

ETAPES = [
    dict(titre="1. Un réservoir qui se vide",
         texte="Un réservoir ouvert est percé d'un petit orifice. L'eau s'échappe en formant un jet. La surface "
               "libre et la sortie du jet sont toutes les deux à la pression atmosphérique P0.",
         eq=r"$P_A = P_B = P_0$",
         action=lambda: regler(), cible=orifice, duree=12),
    dict(titre="2. Bernoulli entre la surface et l'orifice",
         texte="On applique le théorème de Bernoulli entre un point A de la surface libre (vitesse presque "
               "nulle, car la surface descend lentement) et un point B à la sortie de l'orifice, h plus bas.",
         eq=r"$P_0 + \rho g z_A + 0 = P_0 + \rho g z_B + \dfrac{1}{2}\rho v^2$",
         cible=surface, duree=14),
    dict(titre="3. La formule de Torricelli",
         texte="Les pressions s'éliminent : la vitesse du jet ne dépend que de la hauteur d'eau h au-dessus "
               "de l'orifice. C'est la vitesse qu'aurait un objet en chute libre de hauteur h.",
         eq=r"$v = \sqrt{2\,g\,h}$",
         cible=orifice, duree=14),
    dict(titre="4. Le jet ralentit",
         texte="Au cours de la vidange, h diminue : la vitesse du jet diminue aussi, et le jet retombe de "
               "plus en plus près du réservoir.",
         eq=r"$h \searrow \;\Rightarrow\; v \searrow$",
         cible=lambda: (ax_courbe, etat['t'], etat['h_cur']), duree=14),
    dict(titre="5. La conservation du débit",
         texte="Le débit qui sort par l'orifice est égal au débit avec lequel la surface descend : la surface "
               "descend d'autant plus lentement que l'orifice est petit devant la section du réservoir.",
         eq=r"$S \times v_{\mathrm{surface}} = s \times v_{\mathrm{jet}}$",
         cible=surface, duree=14),
    dict(titre="6. Un orifice plus grand",
         texte="Avec un orifice trois fois plus grand, la vitesse du jet est la même au départ (elle ne dépend "
               "que de h), mais le réservoir se vide trois fois plus vite.",
         eq=r"$t_{\mathrm{vidange}} \propto \dfrac{S}{s}$",
         action=lambda: regler(So=15), cible=lambda: (ax_courbe, ax_courbe.get_xlim()[1] * 0.9,
                                                       0.2), duree=15),
    dict(titre="7. Plus d'eau au départ",
         texte="Avec 3 m d'eau, le jet part plus vite (v0 = √(2 g h0) ≈ 7,7 m/s) et va plus loin.",
         eq=r"$v_0 = \sqrt{2 \times 9{,}81 \times 3} \approx 7{,}7\ \mathrm{m\,s^{-1}}$",
         action=lambda: regler(h0=3.0), cible=orifice, duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Comment varie la vitesse du jet au cours de la vidange ? Pourquoi ?
# 2. Doublez h0 : la vitesse initiale est-elle doublée ? (v ∝ racine de h)
# 3. Doublez la section de l'orifice : la durée de vidange est-elle divisée par 2 ?
# 4. La portée x = 2 racine(h.H_ori) : vérifiez avec h = 2,0 m et H_ori = 0,5 m.
#    x = 2 racine(2,0 x 0,5) = 2,0 m
# 5. Vérification à la main : h = 2,0 m  ->  v = racine(2 x 9,81 x 2,0) = 6,3 m/s
