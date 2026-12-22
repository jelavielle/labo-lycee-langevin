# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Mouvements rectilignes — dérivées et primitives
# Niveau : Terminale spécialité (chapitre 6 : cinématique du point)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Un véhicule se déplace en ligne droite (axe Ox).
#   Dérivées :    v(t) = dx/dt        a(t) = dv/dt
#   Primitives :  v(t) est UNE primitive de a(t) ; la constante est fixée
#                 par la condition initiale v(0) = v0
#                 x(t) est une primitive de v(t), avec x(0) = x0
#
#   Mouvement rectiligne uniforme :            a = 0
#       v(t) = v0          x(t) = v0·t + x0
#   Mouvement rectiligne uniformément varié :  a = constante
#       v(t) = a·t + v0    x(t) = ½·a·t² + v0·t + x0
#
# Interprétation graphique :
#   - la pente de la tangente à x(t) est la vitesse v(t)
#   - la pente de la tangente à v(t) est l'accélération a(t)
#   - l'aire sous la courbe a(t) entre 0 et t vaut v(t) − v0
#   - l'aire sous la courbe v(t) entre 0 et t vaut x(t) − x0
# Freinage : quand la vitesse s'annule, le véhicule reste arrêté.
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

T_MAX = 10.0                  # durée montrée (s)
X_ROUTE = 280.0               # longueur de route dessinée (m)
C_A, C_V, C_X = '#e67e22', '#2ecc71', '#5dade2'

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
titre = fig.suptitle("Mouvements rectilignes : dérivées et primitives", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_r = fig.add_axes([0.04, 0.80, 0.54, 0.12])
ax_x = fig.add_axes([0.06, 0.55, 0.42, 0.20])
ax_v = fig.add_axes([0.06, 0.31, 0.42, 0.20])
ax_a = fig.add_axes([0.06, 0.07, 0.42, 0.20])
ax_i = fig.add_axes([0.54, 0.07, 0.44, 0.68])

ax_r.set_facecolor('#05050f'); ax_r.set_xlim(-5, X_ROUTE); ax_r.set_ylim(-1, 1.6)
ax_r.set_yticks([]); ax_r.tick_params(colors='#aaa', labelsize=8)
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
ax_r.set_title("La route (x en m) — positions toutes les secondes", fontsize=10, color='white',
               pad=4)
ax_r.axhline(-0.2, color='#777', lw=2)
for xx in range(0, int(X_ROUTE) + 1, 20):
    ax_r.plot([xx, xx + 8], [0.45, 0.45], color='#555', lw=2)

for ax, nom, unite, lim, col in ((ax_x, 'x', 'm', (0, 290), C_X), (ax_v, 'v', 'm/s', (0, 36), C_V),
                                 (ax_a, 'a', 'm/s²', (-3.5, 3.5), C_A)):
    ax.set_facecolor('#080818')
    ax.set_xlim(0, T_MAX); ax.set_ylim(*lim)
    ax.set_ylabel(f"{nom} ({unite})", fontsize=9, color=col)
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_a.axhline(0, color='#555', lw=0.8)
ax_a.set_xlabel("t (s)", fontsize=9, color='#aaa')
ax_x.tick_params(labelbottom=False); ax_v.tick_params(labelbottom=False)
ax_x.set_title("Position x(t)", fontsize=9.5, color=C_X, pad=3, loc='left')
ax_v.set_title("Vitesse v(t)", fontsize=9.5, color=C_V, pad=3, loc='left')
ax_a.set_title("Accélération a(t)", fontsize=9.5, color=C_A, pad=3, loc='left')

c_r, c_x, c_v, c_a, c_i = (Calque(anim, a) for a in (ax_r, ax_x, ax_v, ax_a, ax_i))
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')

# ============================================================
# WIDGETS
# ============================================================

axs = [fig.add_axes([0.66, y, 0.22, 0.022]) for y in (0.88, 0.84, 0.80)]
for a in axs:
    a.set_facecolor('#0d0d20')
sl_x0 = Slider(axs[0], 'x0 (m)', 0, 20, valinit=0, valstep=1, color=C_X)
sl_v0 = Slider(axs[1], 'v0 (m/s)', 0, 15, valinit=5, valstep=0.5, color=C_V)
sl_a = Slider(axs[2], 'a (m/s²)', -3, 2, valinit=1.0, valstep=0.1, color=C_A)
for sl in (sl_x0, sl_v0, sl_a):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)
ax_b1 = fig.add_axes([0.91, 0.85, 0.07, 0.05])
ax_b2 = fig.add_axes([0.91, 0.79, 0.07, 0.05])
btn_rel = sans_blit(Button, ax_b1, 'Recommencer', color='#1f4e79', hovercolor='#1f4e79')
btn_pau = sans_blit(Button, ax_b2, 'Pause', color='#333344', hovercolor='#333344')
for b in (btn_rel, btn_pau):
    b.label.set_color('white'); b.label.set_fontsize(8.5)
anim.ajouter(btn_pau.label, lent=True)

etat = {'t': 0.0, 'pause': False, 'aires': True, 'tangentes': True}

# ============================================================
# MOUVEMENT (avec arrêt éventuel en fin de freinage)
# ============================================================

def mouvement(t):
    """a, v, x à la date t (tableaux numpy acceptés)."""
    t = np.asarray(t, dtype=float)
    a, v0, x0 = sl_a.val, sl_v0.val, sl_x0.val
    if a < 0 and v0 > 0:
        t_arret = -v0 / a
    elif a < 0:
        t_arret = 0.0
    else:
        t_arret = np.inf
    tt = np.minimum(t, t_arret)
    v = a * tt + v0
    x = 0.5 * a * tt**2 + v0 * tt + x0
    acc = np.where(t < t_arret, a, 0.0)
    return acc, v, x, t_arret

def recommencer(event=None):
    etat['t'] = 0.0

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    if not etat['pause']:
        etat['t'] = min(etat['t'] + dt, T_MAX)
    t = etat['t']
    ts = np.linspace(0, T_MAX, 400)
    A, V, X, t_arret = mouvement(ts)
    a_t, v_t, x_t = (float(q) for q in mouvement(t)[:3])
    m = ts <= t

    # --- Route : véhicule et chronophotographie
    c = c_r
    c.debut()
    for k in range(int(t) + 1):
        xk = float(mouvement(k)[2])
        c.ligne([xk], [0.05], '|', color='#f1c40f', ms=14, mew=2)
        c.texte(xk, -0.85, f'{k}s', color='#aaa', fontsize=7, ha='center')
    c.rectangle(x_t - 6, 0.05, 12, 0.6, facecolor='#e74c3c', edgecolor='white', lw=1, zorder=5)
    for dx in (-3.5, 3.5):
        c.ligne([x_t + dx], [0.05], 'o', color='#222', ms=7, mec='#aaa', zorder=6)
    lf = min(v_t * 2.0, 60)
    if lf > 1:
        c.fleche(x_t, 1.1, x_t + lf, 1.1, color=C_V, lw=2.2, taille=12, zorder=6)
        c.texte(x_t + lf + 2, 1.1, f'v = {v_t:.1f} m/s', color=C_V, fontsize=8.5, va='center')
    c.fin()

    # --- x(t) : courbe, tangente (pente = v), aire sous v
    c = c_x
    c.debut()
    c.ligne(ts, X, color=C_X, lw=1, alpha=0.3)
    c.ligne(ts[m], X[m], color=C_X, lw=2.4)
    c.ligne([t], [x_t], 'o', color='white', ms=8, zorder=6)
    if etat['tangentes']:
        h = 1.5
        c.ligne([t - h, t + h], [x_t - v_t * h, x_t + v_t * h], color='#f1c40f', lw=1.4, ls='--')
        c.texte(min(t + h, T_MAX - 0.1), x_t + v_t * h, f' pente = v = {v_t:.1f}', color='#f1c40f',
                fontsize=8, va='center', ha='left' if t < 7 else 'right')
    c.fin()

    # --- v(t) : courbe, aire (= x − x0), tangente (pente = a)
    c = c_v
    c.debut()
    c.ligne(ts, V, color=C_V, lw=1, alpha=0.3)
    if etat['aires'] and m.sum() > 1:
        c.polygone(np.column_stack([np.r_[ts[m], t, 0], np.r_[V[m], 0, 0]]), facecolor=C_X,
                   alpha=0.25)
        c.texte(t / 2, max(V[m].max() * 0.35, 1.5), f'aire = x − x0\n= {x_t - sl_x0.val:.1f} m',
                color=C_X, fontsize=8, ha='center')
    c.ligne(ts[m], V[m], color=C_V, lw=2.4)
    c.ligne([t], [v_t], 'o', color='white', ms=8, zorder=6)
    if etat['tangentes']:
        h = 1.5
        c.ligne([t - h, t + h], [v_t - a_t * h, v_t + a_t * h], color='#f1c40f', lw=1.4, ls='--')
    c.fin()

    # --- a(t) : aire (= v − v0)
    c = c_a
    c.debut()
    c.ligne(ts, A, color=C_A, lw=1, alpha=0.3)
    if etat['aires'] and m.sum() > 1:
        c.polygone(np.column_stack([np.r_[ts[m], t, 0], np.r_[A[m], 0, 0]]), facecolor=C_V,
                   alpha=0.25)
        if abs(sl_a.val) > 0.05:
            c.texte(t / 2 if t > 0.5 else 0.5, 1.6 if sl_a.val > 0 else -1.6,
                    f'aire = v − v0 = {v_t - sl_v0.val:+.1f} m/s', color=C_V, fontsize=8,
                    ha='center')
    c.ligne(ts[m], A[m], color=C_A, lw=2.4)
    c.ligne([t], [a_t], 'o', color='white', ms=8, zorder=6)
    c.fin()

    # --- Équations
    c = c_i
    c.debut()
    T = ax_i.transAxes
    a, v0, x0 = sl_a.val, sl_v0.val, sl_x0.val
    if abs(a) < 1e-9:
        nature = "Mouvement rectiligne UNIFORME (a = 0)"
    elif a > 0:
        nature = "Mouvement rectiligne uniformément ACCÉLÉRÉ (a > 0)"
    else:
        nature = "Mouvement rectiligne uniformément RALENTI (freinage, a < 0)"
    lignes = [
        (nature, '#f1c40f', 11, 'bold', False),
        ("", None, 0, '', False),
        ("Des dérivées...", '#f1c40f', 10.5, 'bold', False),
        (r"$v(t) = \dfrac{dx}{dt} \qquad a(t) = \dfrac{dv}{dt}$", 'white', 14, 'normal', True),
        ("", None, 0, '', False),
        ("... aux primitives (conditions initiales v0 et x0)", '#f1c40f', 10.5, 'bold', False),
        (r"$a(t) = %s$" % f"{a:g}", C_A, 13, 'normal', True),
        (r"$v(t) = a\,t + v_0 = %s\,t + %s$" % (f"{a:g}", f"{v0:g}"), C_V, 13, 'normal', True),
        (r"$x(t) = \dfrac{1}{2}a\,t^2 + v_0\,t + x_0 = %s\,t^2 + %s\,t + %s$"
         % (f"{a / 2:g}", f"{v0:g}", f"{x0:g}"), C_X, 13, 'normal', True),
        ("", None, 0, '', False),
        (f"à t = {t:.1f} s :   a = {a_t:.2f} m/s²    v = {v_t:.2f} m/s    x = {x_t:.1f} m",
         'white', 10.5, 'bold', False),
    ]
    if np.isfinite(t_arret) and t_arret <= T_MAX:
        lignes.append((f"Le véhicule s'arrête à t = {t_arret:.1f} s (v = 0), "
                       f"après {float(mouvement(t_arret)[2]) - x0:.1f} m de freinage", '#e74c3c', 10,
                       'bold', False))
    lignes += [("", None, 0, '', False),
               ("Lecture graphique", '#f1c40f', 10.5, 'bold', False),
               ("• tangente à x(t) : sa pente est la vitesse", '#ccc', 9.5, 'normal', False),
               ("• tangente à v(t) : sa pente est l'accélération", '#ccc', 9.5, 'normal', False),
               ("• aire sous a(t) : variation de vitesse  v − v0", '#ccc', 9.5, 'normal', False),
               ("• aire sous v(t) : distance parcourue  x − x0", '#ccc', 9.5, 'normal', False)]
    y = 0.96
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.085 if maths else 0.055
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def pause(event=None):
    etat['pause'] = not etat['pause']
    btn_pau.label.set_text('Reprendre' if etat['pause'] else 'Pause')

for sl in (sl_x0, sl_v0, sl_a):
    sl.on_changed(lambda v: recommencer())
btn_rel.on_clicked(recommencer)
btn_pau.on_clicked(pause)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(x0=0, v0=5, a=0.0):
    for sl, val in ((sl_x0, x0), (sl_v0, v0), (sl_a, a)):
        if sl.val != val:
            sl.set_val(val)
    recommencer()
    if etat['pause']:
        pause()

def point(ax):
    a_t, v_t, x_t, _ = mouvement(etat['t'])
    return ax, etat['t'], {ax_x: float(x_t), ax_v: float(v_t), ax_a: float(a_t)}[ax]

def milieu_aire(ax):
    a_t, v_t, x_t, _ = mouvement(etat['t'] / 2)
    return ax, etat['t'] / 2, float(v_t if ax is ax_v else a_t) / 2

ETAPES = [
    dict(titre="1. Le mouvement rectiligne uniforme",
         texte="Le véhicule roule à vitesse constante v0 = 5 m/s : sur la route, les positions relevées "
               "toutes les secondes sont régulièrement espacées. x(t) est une droite et v(t) est constante.",
         eq=r"$a = 0 \qquad v(t) = v_0 \qquad x(t) = v_0\,t + x_0$",
         action=lambda: regler(a=0.0), cible=lambda: point(ax_x), duree=12),
    dict(titre="2. La vitesse est la dérivée de la position",
         texte="La vitesse est la dérivée de x par rapport au temps : c'est le coefficient directeur (la pente) "
               "de la tangente à la courbe x(t), tracée en pointillés.",
         eq=r"$v(t) = \dfrac{dx}{dt}$",
         cible=lambda: point(ax_x), duree=10),
    dict(titre="3. Le mouvement uniformément accéléré",
         texte="Avec une accélération constante a = 1 m/s², la vitesse augmente de 1 m/s chaque seconde : "
               "v(t) est une droite dont la pente est a. Les positions s'écartent de plus en plus.",
         eq=r"$a(t) = \dfrac{dv}{dt} = \mathrm{constante}$",
         action=lambda: regler(a=1.0), cible=lambda: point(ax_v), duree=12),
    dict(titre="4. Remonter de a à v : une primitive",
         texte="On connaît a et on cherche v : v est une primitive de a. Une primitive de la constante a est "
               "a t + C. La constante C se trouve avec la condition initiale : à t = 0, v = v0, donc C = v0.",
         eq=r"$\dfrac{dv}{dt} = a \;\Rightarrow\; v(t) = a\,t + C \quad\mathrm{et}\quad v(0) = v_0 "
            r"\;\Rightarrow\; v(t) = a\,t + v_0$",
         cible=lambda: (ax_i, 0.3, 0.6, 'axes'), duree=14),
    dict(titre="5. Remonter de v à x : encore une primitive",
         texte="x est une primitive de v. Une primitive de a t + v0 est ½ a t² + v0 t + C', et la condition "
               "initiale x(0) = x0 donne C' = x0. La position est un polynôme du second degré : une parabole.",
         eq=r"$\dfrac{dx}{dt} = a\,t + v_0 \;\Rightarrow\; x(t) = \dfrac{1}{2}a\,t^2 + v_0\,t + x_0$",
         cible=lambda: (ax_i, 0.4, 0.45, 'axes'), duree=14),
    dict(titre="6. Interprétation graphique : l'aire sous v(t)",
         texte="L'aire colorée sous la courbe v(t), entre 0 et t, est égale à la distance parcourue x − x0. "
               "Calculer une primitive revient à calculer cette aire.",
         eq=r"$x(t) - x_0 = \mathrm{aire\ sous\ } v(t) = \int_0^t v(t')\,dt'$",
         cible=lambda: milieu_aire(ax_v), duree=12),
    dict(titre="7. L'aire sous a(t)",
         texte="De même, l'aire sous la courbe a(t) est la variation de vitesse v − v0. Ici c'est un "
               "rectangle : a × t.",
         eq=r"$v(t) - v_0 = \mathrm{aire\ sous\ } a(t) = a \times t$",
         cible=lambda: milieu_aire(ax_a), duree=11),
    dict(titre="8. Un freinage",
         texte="Une voiture roule à 12 m/s et freine avec a = −2 m/s². Elle s'arrête quand v = 0, c'est-à-dire "
               "à t = 6 s, après une distance de freinage de 36 m.",
         eq=r"$v = -2\,t + 12 = 0 \Rightarrow t = 6\ \mathrm{s} \qquad "
            r"x - x_0 = -6^2 + 12 \times 6 = 36\ \mathrm{m}$",
         action=lambda: regler(v0=12, a=-2.0), cible=lambda: point(ax_v), duree=14),
    dict(titre="9. Le rôle des conditions initiales",
         texte="Même accélération, mais départ arrêté (v0 = 0) à x0 = 10 m : les courbes sont décalées. "
               "Les constantes des primitives sont fixées par les conditions initiales.",
         eq=r"$v(t) = 1{,}5\,t \qquad x(t) = 0{,}75\,t^2 + 10$",
         action=lambda: regler(x0=10, v0=0, a=1.5), cible=lambda: point(ax_x), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. a = 0 : la vitesse est constante et x(t) est une droite (uniforme).
#    Sur la route, les positions sont régulièrement espacées.
# 2. a = 1 m/s² : v(t) est une droite de pente a, x(t) une parabole. Les
#    positions s'écartent de plus en plus.
# 3. Vérifiez que l'aire colorée sous a(t) vaut v − v0, et que l'aire sous
#    v(t) vaut la distance parcourue x − x0.
# 4. Freinage : v0 = 15 m/s et a = −3 m/s². Au bout de combien de temps le
#    véhicule s'arrête-t-il ? Quelle distance de freinage ? (5 s ; 37,5 m)
