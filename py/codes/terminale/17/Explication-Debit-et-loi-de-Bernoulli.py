# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# TUBE DE VENTURI — Loi de Bernoulli
# P + 1/2*rho*v² = constante  (ecoulement horizontal)
# Loi de continuite : S1*v1 = S2*v2 = S3*v3
#
# Niveau : Terminale, STL, Prepa
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : animation fluide (le tube n'est redessiné que
#   lorsqu'un curseur bouge) ; alerte quand le modèle n'est plus valable
# ============================================================
# FONCTIONNALITÉS :
#   - Écoulement animé (particules plus rapides dans la section étroite)
#   - Manomètres : hauteurs h = (P - P0)/(rho.g)
#   - Sliders v1, S1, S2, S3 ; bouton Reset
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox

G     = 9.81
P_ATM = 101325.0 # Pa
CY    = 2.8      # axe du tube (unités du schéma)
H_TOTAL = 4.0    # hauteur des colonnes manométriques (unités du schéma)
ECHELLE_FIXE = H_TOTAL / 10.0   # 1 m de hauteur physique = 0,4 unité
N_PART = 7       # particules par rangée et par section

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
# FIGURE : une seule zone de dessin + sliders
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("", fontsize=11, fontweight='bold', color='white')
anim = Animateur(fig)

ax = fig.add_axes([0.04, 0.30, 0.92, 0.62])
ax.set_facecolor('#060612')
ax.axis('off')
ax.set_xlim(0, 16)
ax.set_ylim(0, 10)
ax.set_title("Tube de Venturi  —  P + 1/2 rho v2 = cste   et   S.v = cste",
             fontsize=11, color='white', pad=6)
ax.text(15.5, 0.25, "Bleu = lent   Rouge = rapide", ha='right', va='bottom',
        color='#aaaaaa', fontsize=7.5, style='italic')

# Sliders
ax_sv  = fig.add_axes([0.20, 0.20, 0.22, 0.025])
ax_sS1 = fig.add_axes([0.20, 0.15, 0.22, 0.025])
ax_sS2 = fig.add_axes([0.20, 0.10, 0.22, 0.025])
ax_sS3 = fig.add_axes([0.20, 0.05, 0.22, 0.025])

for a in [ax_sv, ax_sS1, ax_sS2, ax_sS3]:
    a.set_facecolor('#0d0d20')

sl_v  = Slider(ax_sv,  'Vitesse v1 (m/s)',  0.5, 8.0,  valinit=2.0, valstep=0.1,  color='#3498db')
sl_S1 = Slider(ax_sS1, 'Section S1 (cm2)', 10,  40,    valinit=30,  valstep=1,    color='#2ecc71')
sl_S2 = Slider(ax_sS2, 'Section S2 (cm2)',  2,  20,    valinit=8,   valstep=1,    color='#e74c3c')
sl_S3 = Slider(ax_sS3, 'Section S3 (cm2)',  5,  35,    valinit=20,  valstep=1,    color='#f39c12')

for sl in [sl_v, sl_S1, sl_S2, sl_S3]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

ax_btn = fig.add_axes([0.55, 0.05, 0.08, 0.06])
btn = sans_blit(Button, ax_btn, 'Reset', color='#1a1a2e', hovercolor='#2a2a4e')
btn.label.set_color('white')

etat = {'temps': 0.0, 'd': None, 'segments': None}
calque = Calque(anim, ax)

# Particules : une ligne de marqueurs par section (couleur = vitesse)
particules = [ax.plot([], [], 'o', markersize=3, alpha=0.80, zorder=5,
                      linestyle='none')[0] for _ in range(3)]
anim.ajouter(*particules)

# ============================================================
# CALCUL PHYSIQUE
# ============================================================

def calculer():
    v1  = sl_v.val
    S1  = sl_S1.val * 1e-4
    S2  = sl_S2.val * 1e-4
    S3  = sl_S3.val * 1e-4
    rho = 1000.0  # eau (kg/m3)
    # Continuite
    v2 = v1 * S1 / S2
    v3 = v1 * S1 / S3
    # Bernoulli : P + 1/2 rho v² = cste, P1 = P_atm
    P1 = P_ATM
    P2 = P1 + 0.5 * rho * (v1**2 - v2**2)
    P3 = P1 + 0.5 * rho * (v1**2 - v3**2)
    # Hauteur manometrique par rapport a P_atm
    h1 = 0.0
    h2 = (P2 - P_ATM) / (rho * G)
    h3 = (P3 - P_ATM) / (rho * G)
    return dict(v1=v1, v2=v2, v3=v3, S1=S1, S2=S2, S3=S3,
                P1=P1, P2=P2, P3=P3, h1=h1, h2=h2, h3=h3, rho=rho)

def r_aff(S_m2):
    """Rayon affiché (rayon max ~1,4 pour S = 40 cm²)."""
    return 0.30 + 1.10 * np.sqrt(S_m2 * 1e4 / 40.0)

def couleur_v(v, d):
    vmax = max(d['v1'], d['v2'], d['v3'])
    f = min(v / max(vmax, 0.01), 1.0)
    return '#{:02x}{:02x}{:02x}'.format(int(20 + 200*f), int(120 - 80*f), int(220 - 180*f))

# ============================================================
# DESSIN DU TUBE ET DES MANOMETRES (seulement quand un réglage change)
# ============================================================

def dessiner(val=None):
    d = calculer()
    etat['d'] = d
    c = calque
    c.debut()
    cy = CY
    r1, r2, r3 = r_aff(d['S1']), r_aff(d['S2']), r_aff(d['S3'])
    segments = [
        (0.5,  4.5,  r1, r1, d['v1']),
        (4.5,  5.5,  r1, r2, (d['v1']+d['v2'])/2),
        (5.5,  10.5, r2, r2, d['v2']),
        (10.5, 11.5, r2, r3, (d['v2']+d['v3'])/2),
        (11.5, 15.5, r3, r3, d['v3']),
    ]
    etat['segments'] = [s for s in segments if s[1] - s[0] >= 1.0]

    def bande(x0, x1, ya0, ya1, yb0, yb1, **kw):
        c.polygone([[x0, ya0], [x1, ya1], [x1, yb1], [x0, yb0]], **kw)

    for (x0, x1, rd, rf, v) in segments:
        col = couleur_v(v, d)
        bande(x0, x1, cy-rd, cy-rf, cy+rd, cy+rf, facecolor=col, alpha=0.55, zorder=2)
        bande(x0, x1, cy+rd, cy+rf, cy+rd+0.22, cy+rf+0.22, facecolor='#7f8c8d',
              alpha=0.95, zorder=3)
        bande(x0, x1, cy-rd-0.22, cy-rf-0.22, cy-rd, cy-rf, facecolor='#5d6d7e',
              alpha=0.95, zorder=3)
        bande(x0, x1, cy+rd*0.5, cy+rf*0.5, cy+rd*0.8, cy+rf*0.8, facecolor='white',
              alpha=0.10, zorder=4)
    th = np.linspace(0, 2*np.pi, 40)
    for (xb, rb) in [(0.5, r1), (15.5, r3)]:
        c.polygone(np.column_stack([xb + 0.225*np.cos(th), cy + (rb+0.22)*np.sin(th)]),
                   facecolor='#95a5a6', alpha=0.85, zorder=4)

    # Flèches et labels vitesse + section (sous le tube)
    for (xm, v, S, r, col, num) in [(2.5, d['v1'], d['S1'], r1, '#74b9ff', '1'),
                                    (8.0, d['v2'], d['S2'], r2, '#ff7675', '2'),
                                    (13.5, d['v3'], d['S3'], r3, '#fdcb6e', '3')]:
        lf = min(v * 0.20, 1.0)
        c.fleche(xm-0.3, cy, xm+lf, cy, color=col, lw=2.0, zorder=6)
        c.texte(xm, cy - r - 0.55,
                "v" + num + "=" + f"{v:.2f}" + " m/s   S" + num + "=" + f"{S*1e4:.0f}" + " cm2",
                ha='center', va='top', color=col, fontsize=8, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.25', facecolor='#0a0a18', edgecolor=col,
                          alpha=0.90, lw=1.2))

    # Manomètres
    prises = [(2.5, d['P1'], d['h1'], r1, '#2ecc71', '1'),
              (8.0, d['P2'], d['h2'], r2, '#e74c3c', '2'),
              (13.5, d['P3'], d['h3'], r3, '#f39c12', '3')]
    y_base_tube = cy + max(r1, r2, r3) + 0.22 + 0.25
    rho = d['rho']
    y_ref = y_base_tube + H_TOTAL * 0.95      # niveau de P_atm
    cw = 0.30
    h_affs = []
    for (xc, Pc, hm, r_tube, col, num) in prises:
        h_phys = (Pc - P_ATM) / (rho * G)
        h_aff = y_ref + h_phys * ECHELLE_FIXE - y_base_tube
        h_affs.append(h_aff)
        y_top = y_base_tube + max(h_aff, 0)
        c.rectangle(xc-cw*0.5, cy + r_tube, cw, y_base_tube - cy - r_tube,
                    facecolor='#95a5a6', alpha=0.70, zorder=3)
        c.rectangle(xc-cw, y_base_tube, 2*cw, H_TOTAL+0.3, facecolor='#0d1b2a',
                    edgecolor='#aaaaaa', lw=1.5, zorder=4)
        if h_aff > 0:
            c.rectangle(xc-cw+0.04, y_base_tube, 2*cw-0.08, h_aff, facecolor=col,
                        alpha=0.75, zorder=5)
        c.ligne([xc-cw-0.12, xc+cw+0.12], [y_top, y_top], color=col, lw=2.8, zorder=6)
        c.texte(xc, y_base_tube - 0.18, "Section " + num, ha='center', va='top',
                color=col, fontsize=8, fontweight='bold')
        signe = "+" if hm >= 0 else ""
        c.texte(xc, y_top + 0.15, "h" + num + " = " + signe + f"{hm:.3f}" + " m",
                ha='center', va='bottom', color=col, fontsize=8, fontweight='bold', zorder=7)
        dP_kPa = (Pc - P_ATM) / 1000.0
        signe2 = "+" if dP_kPa >= 0 else ""
        c.texte(xc, y_top + 0.55,
                "P" + num + " = " + f"{Pc/1000:.2f}" + " kPa\n(" + signe2 + f"{dP_kPa:.3f}" + " kPa / P0)",
                ha='center', va='bottom', color=col, fontsize=7, zorder=7,
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#0a0a18', alpha=0.85))
        for hh in np.linspace(0, H_TOTAL, 6):
            c.ligne([xc+cw, xc+cw+0.15], [y_base_tube+hh, y_base_tube+hh],
                    color='#555555', lw=0.8)

    # Cotations Δh
    for (ia, ib, xcote, col, nom) in [(0, 1, (prises[0][0] + prises[1][0]) / 2, 'white', "Dh12"),
                                      (0, 2, (prises[1][0] + prises[2][0]) / 2, '#aaa', "Dh13")]:
        ya, yb = y_base_tube + max(h_affs[ib], 0), y_base_tube + max(h_affs[ia], 0)
        c.fleche(xcote, yb, xcote, ya, style='<->', color=col, lw=1.5)
        c.texte(xcote + 0.30, (ya + yb) / 2,
                nom + " = " + f"{abs(d['h' + str(ia+1)] - d['h' + str(ib+1)]):.3f} m",
                color=col, fontsize=7.5, va='center')

    # Modèle hors de son domaine de validité
    if min(d['P2'], d['P3']) <= 0:
        c.texte(8.0, 9.6, "ATTENTION : pression calculée négative = impossible !\n"
                "Le liquide se vaporise (cavitation) : le modèle n'est plus valable.",
                ha='center', va='top', color='#ff6b6b', fontsize=9, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='#2a0000',
                          edgecolor='#ff6b6b', alpha=0.95), zorder=8)
    c.fin()

    B1 = d['P1'] + 0.5*rho*d['v1']**2
    B2 = d['P2'] + 0.5*rho*d['v2']**2
    titre.set_text(
        "Tube de Venturi   |   "
        "v1=" + f"{d['v1']:.2f}" + "  v2=" + f"{d['v2']:.2f}" +
        "  v3=" + f"{d['v3']:.2f}" + " m/s   |   "
        "B1=" + f"{B1:.0f}" + "  B2=" + f"{B2:.0f}" + " Pa  (doivent etre egaux)"
    )
    for pt, (x0, x1, rd, rf, v) in zip(particules, etat['segments']):
        pt.set_color(couleur_v(v, d))

# ============================================================
# ANIMATION : seules les particules bougent
# ============================================================

def update(dt):
    etat['temps'] += dt
    t = etat['temps']
    for pt, (x0, x1, rd, rf, v) in zip(particules, etat['segments']):
        ph = (np.arange(N_PART) / N_PART + t * v * 0.5) % 1.0   # 0,5 longueur/s par m/s
        xp = x0 + 0.3 + ph * (x1 - x0 - 0.6)
        rp = rd + (rf - rd) * ph
        xs = np.concatenate([xp, xp, xp])
        ys = np.concatenate([CY - rp*0.45, CY + 0*rp, CY + rp*0.45])
        pt.set_data(xs, ys)

def on_reset(event):
    for sl, v in ((sl_v, 2.0), (sl_S1, 30), (sl_S2, 8), (sl_S3, 20)):
        sl.eventson = False; sl.set_val(v); sl.eventson = True
    dessiner()

btn.on_clicked(on_reset)
for sl in [sl_v, sl_S1, sl_S2, sl_S3]:
    sl.on_changed(dessiner)

anim.ajouter(titre)
dessiner()
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(v=2.0, S1=30, S2=8, S3=20):
    for sl, val in ((sl_v, v), (sl_S1, S1), (sl_S2, S2), (sl_S3, S3)):
        sl.eventson = False; sl.set_val(val); sl.eventson = True
    dessiner()

def haut_manometre(i):
    """Haut de la colonne du manomètre i (0, 1, 2)."""
    d = etat['d']
    r = max(r_aff(d['S1']), r_aff(d['S2']), r_aff(d['S3']))
    y_base = CY + r + 0.22 + 0.25
    h = (d['P' + str(i + 1)] - P_ATM) / (d['rho'] * G)
    return ax, (2.5, 8.0, 13.5)[i], y_base + max(H_TOTAL * 0.95 + h * ECHELLE_FIXE, 0)

ETAPES = [
    dict(titre="1. Un fluide en écoulement dans une conduite",
         texte="De l'eau (fluide incompressible) s'écoule de gauche à droite dans une conduite dont la section "
               "change : large (S1), étroite (S2), moyenne (S3). Les petits points montrent le mouvement de "
               "l'eau.",
         eq=r"$\rho_{\mathrm{eau}} = 1000\ \mathrm{kg\,m^{-3}}$ (incompressible)",
         action=lambda: regler(), cible=lambda: (ax, 2.5, CY), duree=12),
    dict(titre="2. Le débit volumique",
         texte="Le débit volumique Qv est le volume de fluide qui traverse une section par seconde. Il est "
               "égal au produit de la section par la vitesse du fluide.",
         eq=r"$Q_v = S \times v \quad (\mathrm{m^3\,s^{-1}})$",
         cible=lambda: (ax, 2.5, CY - r_aff(etat['d']['S1']) - 0.75), duree=13),
    dict(titre="3. La conservation du débit",
         texte="Rien ne se perd ni ne s'accumule dans la conduite : le même volume d'eau traverse chaque "
               "section par seconde. Le débit se conserve : là où la conduite est étroite, l'eau va plus vite.",
         eq=r"$Q_v = S_1 v_1 = S_2 v_2 = S_3 v_3$",
         cible=lambda: (ax, 8.0, CY), duree=14),
    dict(titre="4. Vérification",
         texte="La section 2 est presque 4 fois plus petite que la section 1 : la vitesse y est presque 4 fois "
               "plus grande (lisez les étiquettes sous la conduite).",
         eq=r"$v_2 = v_1 \times \dfrac{S_1}{S_2} = 2{,}0 \times \dfrac{30}{8} = 7{,}5\ \mathrm{m\,s^{-1}}$",
         cible=lambda: (ax, 8.0, CY - r_aff(etat['d']['S2']) - 0.75), duree=14),
    dict(titre="5. Le théorème de Bernoulli",
         texte="Pour un fluide parfait, incompressible, en écoulement permanent, cette grandeur se conserve "
               "le long d'une ligne de courant. Ici la conduite est horizontale : le terme ρgz est le même "
               "partout.",
         eq=r"$P + \dfrac{1}{2}\rho v^2 + \rho g z = \mathrm{constante}$",
         cible=lambda: (ax, 8.0, CY + 2.0), duree=14),
    dict(titre="6. L'effet Venturi",
         texte="Là où la vitesse augmente, la pression diminue : dans l'étranglement, la colonne d'eau du "
               "manomètre est plus basse. C'est l'effet Venturi.",
         eq=r"$v \nearrow \;\Rightarrow\; P \searrow$",
         cible=lambda: haut_manometre(1), duree=14),
    dict(titre="7. Mesurer un débit (débitmètre de Venturi)",
         texte="La différence de hauteur Δh entre les manomètres donne la différence de pression, d'où la "
               "vitesse v1 et le débit (exercice du cours).",
         eq=r"$P_1 - P_2 = \rho g \Delta h = \dfrac{1}{2}\rho\,(v_2^2 - v_1^2)$",
         cible=lambda: (ax, 5.25, (haut_manometre(0)[2] + haut_manometre(1)[2]) / 2), duree=15),
    dict(titre="8. Les limites du modèle",
         texte="Avec une vitesse plus grande, la pression calculée dans l'étranglement devient négative : "
               "c'est impossible. L'eau se vaporise (cavitation) et le modèle du fluide parfait ne "
               "s'applique plus.",
         eq=r"$P < 0$ : impossible",
         action=lambda: regler(v=4.0, S2=4), cible=lambda: (ax, 8.0, 9.0), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D EXPLORATION
# ============================================================
# 1. Reduire S2 au minimum :
#    v2 est tres grande, P2 chute fortement, sa colonne descend.
#    C est l effet Venturi (carburateurs, venturis de mesure).
#
# 2. Egaliser S1=S2=S3 :
#    Toutes les colonnes au meme niveau, ecoulement uniforme.
#
# 3. Augmenter v1 :
#    Toutes les differences de hauteur augmentent en v1² :
#    Dh12 = (v2² - v1²)/(2g) = v1² ((S1/S2)² - 1)/(2g).
#
# 4. Verifier Bernoulli :
#    Le titre affiche B1 et B2, ils doivent etre identiques.
#    L ecart est nul par construction (fluide parfait, incompressible).
#
# 5. A noter :
#    h = (P - P0) / (rho * g)
#    Si P < P0, h est negatif : depression dans la section etroite.
#    Si la pression calculee devient negative, le modele ne s'applique plus.
#
# 6. Verification a la main : v1 = 2,0 m/s, S1 = 30 cm², S2 = 8 cm²
#    v2 = v1.S1/S2 = 2,0 x 30/8 = 7,5 m/s
#    P2 - P1 = 1/2 x 1000 x (2,0² - 7,5²) = -26 kPa  ->  h2 = -2,66 m
