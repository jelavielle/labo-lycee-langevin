# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Optique — réfraction, lentille convergente, œil, dispersion
# Niveau : Seconde (C9 : optique)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# 1. Réfraction : loi de Snell-Descartes   n₁ sin i₁ = n₂ sin i₂
# 2. Lentille mince convergente : centre optique O, foyers F et F',
#    distance focale f' = OF'. Image A'B' d'un objet AB par les trois rayons
#    particuliers ; grandissement γ = A'B' / AB = OA' / OA.
# 3. Modèle réduit de l'œil : cristallin = lentille convergente, rétine =
#    écran à distance fixe ; l'œil accommode en changeant f'.
# 4. Dispersion : l'indice du verre dépend de la couleur, le prisme sépare
#    les radiations de la lumière blanche.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

MODES = ['Réfraction', 'Lentille convergente', "Modèle de l'œil", 'Dispersion (prisme)']
MILIEUX = {'eau (n = 1,33)': 1.33, 'verre (n = 1,50)': 1.50, 'diamant (n = 2,42)': 2.42}
C_RAY = '#f1c40f'

def fmt(v, n=1):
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

ax = fig.add_axes([0.02, 0.24, 0.63, 0.68])
ax_i = fig.add_axes([0.68, 0.05, 0.31, 0.87])
ax.set_facecolor('#05050f'); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax.set_xlim(-30, 30); ax.set_ylim(-14, 14); ax.set_aspect('equal')
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
c, c_i = Calque(anim, ax), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def radio_(rect, noms, actif, t):
    a = fig.add_axes(rect); a.set_facecolor('#0d0d20')
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_title(t, fontsize=8.5, color='white', pad=2)
    r = sans_blit(RadioButtons, a, noms, active=actif, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(8.5)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio = radio_([0.02, 0.03, 0.14, 0.16], MODES, 1, 'mode')
radio_n = radio_([0.17, 0.03, 0.11, 0.16], list(MILIEUX), 1, 'milieu 2')

def curseur(rect, nom, a, b, v0, pas, col):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(8.5)
    anim.curseur(s)
    return s

sl_i = curseur([0.37, 0.16, 0.22, 0.022], 'angle i₁ (°)', 0, 89, 40, 1, C_RAY)
sl_oa = curseur([0.37, 0.12, 0.22, 0.022], 'OA (cm)', -28, -2, -15, 0.5, '#2ecc71')
sl_f = curseur([0.37, 0.08, 0.22, 0.022], "f' (cm)", 2, 12, 5, 0.5, '#e67e22')
sl_d = curseur([0.37, 0.04, 0.22, 0.022], "objet vu (cm)", 25, 500, 500, 5, '#3498db')

etat = {'mode': MODES[1], 'n2': 1.50, 't': 0.0}

# ============================================================
# TRACÉS
# ============================================================

def rayon(x0, y0, x1, y1, col=C_RAY, lw=1.8, ls='-', fleche=True, alpha=1.0):
    c.ligne([x0, x1], [y0, y1], color=col, lw=lw, ls=ls, alpha=alpha)
    if fleche:
        m = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
        d = np.array([x1 - x0, y1 - y0]); d = d / (np.linalg.norm(d) + 1e-9)
        c.fleche(m[0] - d[0] * 0.6, m[1] - d[1] * 0.6, m[0] + d[0] * 0.6, m[1] + d[1] * 0.6, color=col, lw=lw,
                 taille=12, alpha=alpha)

def lentille(x, h, col='#85c1e9'):
    c.fleche(x, -h, x, h, style='<->', color=col, lw=2.5, taille=14)

def update(dt):
    etat['t'] += dt
    mode = etat['mode']
    c.debut()
    lignes = []
    if mode == 'Réfraction':
        n1, n2 = 1.00, etat['n2']
        i1 = np.radians(sl_i.val)
        s2 = n1 * np.sin(i1) / n2
        i2 = np.arcsin(s2)
        c.rectangle(-30, -14, 60, 14, facecolor='#2e86c1', alpha=0.25)
        c.ligne([0, 0], [-13, 13], color='#aaa', lw=1, ls='--')
        c.texte(0.5, 12.5, 'normale', color='#aaa', fontsize=9)
        c.texte(-29, 12.5, 'air (n₁ = 1,00)', color='#ddd', fontsize=10)
        c.texte(-29, -13, f"milieu 2 (n₂ = {fmt(n2, 2)})", color='#ddd', fontsize=10)
        L = 13
        rayon(-L * np.sin(i1), L * np.cos(i1), 0, 0)
        rayon(0, 0, L * np.sin(i2), -L * np.cos(i2))
        rayon(0, 0, L * np.sin(i1), L * np.cos(i1), alpha=0.25, lw=1.2)
        a1 = np.linspace(np.pi / 2, np.pi / 2 + i1, 30)
        c.ligne(4 * np.cos(a1), 4 * np.sin(a1), color='#e67e22', lw=1.5)
        c.texte(-2.2 * np.sin(i1 / 2) - 0.8, 5.2, 'i₁', color='#e67e22', fontsize=12)
        a2 = np.linspace(-np.pi / 2, -np.pi / 2 + i2, 30)
        c.ligne(4 * np.cos(a2), 4 * np.sin(a2), color='#2ecc71', lw=1.5)
        c.texte(1.5, -5.6, 'i₂', color='#2ecc71', fontsize=12)
        lignes = [
            ("Loi de Snell-Descartes", '#f1c40f', 11, 'bold', False),
            (r"$n_1 \sin i_1 = n_2 \sin i_2$", 'white', 15, 'normal', True),
            (f"1,00 × sin({sl_i.val:.0f}°) = {fmt(n2, 2)} × sin i₂", 'white', 10.5, 'normal', False),
            (f"→ i₂ = {np.degrees(i2):.1f}°".replace('.', ','), '#2ecc71', 12, 'bold', False),
            ("", None, 0, '', False),
            ("En passant dans un milieu plus réfringent (n plus", '#ccc', 9.5, 'normal', False),
            ("grand), le rayon se rapproche de la normale.", '#ccc', 9.5, 'normal', False),
            ("Une petite partie de la lumière est réfléchie.", '#ccc', 9.5, 'normal', False),
            ("", None, 0, '', False),
            ("Vitesse de la lumière : c = 3,00 × 10⁸ m/s dans le vide,", '#aaa', 9, 'normal', False),
            ("v = c / n dans un milieu d'indice n.", '#aaa', 9, 'normal', False),
        ]
        titre.set_text("La réfraction de la lumière")
    elif mode in ('Lentille convergente', "Modèle de l'œil"):
        oeil = mode != 'Lentille convergente'
        if oeil:
            OAp = 2.2 * 5                               # rétine à 2,2 cm (×5 à l'écran)
            D = sl_d.val
            fp = 1 / (1 / 2.2 + 1 / D) * 5             # accommodation
            OA = -min(D * 5 / 20, 28)                   # position affichée (échelle comprimée)
            AB = 3.0
            th = np.linspace(-np.pi / 2, np.pi / 2, 60)
            c.ligne(4 + 14 * np.cos(th) * 0.55, 14 * np.sin(th) * 0.8, color='#ddd', lw=1.5)
            c.rectangle(OAp - 0.15, -7, 0.3, 14, facecolor='#c0392b', alpha=0.3, zorder=1)
            c.texte(OAp + 0.5, 7.5, 'rétine', color='#e74c3c', fontsize=9.5)
            c.texte(0, 12.5, 'cristallin', color='#85c1e9', fontsize=9.5, ha='center')
            # rayons : depuis B vers le point image B' sur la rétine
            yB = AB
            yBp = -yB * 0.9 * (25 / D)**0.4               # image réduite et renversée (schématique)
            c.ligne([OA, OA], [0, yB], color='#2ecc71', lw=3)
            c.ligne([OA], [yB], '^', color='#2ecc71', ms=9)
            for yl in (yB, 0.0, -2.0):
                rayon(OA, yB, 0, yl, fleche=False)
                rayon(0, yl, OAp, yBp, fleche=False)
            c.ligne([OAp, OAp], [0, yBp], color='#f39c12', lw=4, zorder=6)
            c.texte(OAp + 0.6, yBp, 'image', color='#f39c12', fontsize=9, va='center')
            lentille(0, 6)
            lignes = [
                ("Modèle réduit de l'œil", '#f1c40f', 11, 'bold', False),
                ("cristallin → lentille convergente", 'white', 10, 'normal', False),
                ("rétine → écran (à distance fixe du cristallin)", 'white', 10, 'normal', False),
                ("", None, 0, '', False),
                (f"objet à {sl_d.val:.0f} cm", '#3498db', 10.5, 'bold', False),
                (f"distance focale du cristallin : f' = {fmt(fp / 5 * 10, 1)} mm", 'white', 10.5, 'bold', False),
                ("", None, 0, '', False),
                ("Pour voir net un objet proche, l'œil ACCOMMODE :", '#ccc', 9.5, 'normal', False),
                ("le cristallin se bombe, f' diminue, et l'image se", '#ccc', 9.5, 'normal', False),
                ("forme toujours sur la rétine.", '#ccc', 9.5, 'normal', False),
                ("L'image sur la rétine est renversée.", '#ccc', 9.5, 'normal', False),
            ]
            titre.set_text("Le modèle réduit de l'œil")
        else:
            OA, fp = sl_oa.val, sl_f.val
            AB = 3.0
            c.hligne(0, color='#555', lw=1)
            lentille(0, 10)
            c.ligne([fp, -fp], [0, 0], 'o', color='#e67e22', ms=6)
            c.texte(fp, -1.2, "F'", color='#e67e22', fontsize=11, ha='center')
            c.texte(-fp, -1.2, 'F', color='#e67e22', fontsize=11, ha='center')
            c.texte(0.4, -1.2, 'O', color='#85c1e9', fontsize=11)
            c.ligne([OA, OA], [0, AB], color='#2ecc71', lw=3)
            c.ligne([OA], [AB], '^', color='#2ecc71', ms=9)
            c.texte(OA, -1.2, 'A', color='#2ecc71', fontsize=11, ha='center')
            c.texte(OA - 0.8, AB, 'B', color='#2ecc71', fontsize=11, ha='right')
            if abs(OA + fp) < 1e-6:
                OAp = np.inf
            else:
                OAp = 1 / (1 / fp + 1 / OA)
            g = OAp / OA if np.isfinite(OAp) else np.inf
            reelle = np.isfinite(OAp) and OAp > 0
            xmax = 30
            # rayon 1 : parallèle à l'axe → passe par F'
            rayon(OA, AB, 0, AB)
            pente = -AB / fp
            rayon(0, AB, xmax, AB + pente * xmax)
            # rayon 2 : passe par O, non dévié
            rayon(OA, AB, xmax, AB - AB / OA * (xmax - OA))
            # rayon 3 : passe par F → ressort parallèle
            if abs(OA + fp) > 0.05:
                yl = AB * fp / (OA + fp)               # le rayon passe par F (x = −f')
                rayon(OA, AB, 0, yl)
                rayon(0, yl, xmax, yl)
            if np.isfinite(OAp) and abs(OAp) < 60:
                ApBp = g * AB
                if reelle:
                    c.ligne([OAp, OAp], [0, ApBp], color='#e67e22', lw=3)
                    c.ligne([OAp], [ApBp], 'v' if ApBp < 0 else '^', color='#e67e22', ms=9)
                    c.texte(OAp, 1.0 if ApBp < 0 else -1.2, "A'", color='#e67e22', fontsize=11, ha='center')
                    c.texte(OAp + 0.8, ApBp, "B'", color='#e67e22', fontsize=11)
                else:
                    c.ligne([OAp, OAp], [0, ApBp], color='#e67e22', lw=2, ls='--')
                    for (x0, y0, x1, y1) in ((0, AB, OAp, ApBp), (OA, AB, OAp, ApBp)):
                        c.ligne([x0, x1], [y0, y1], color=C_RAY, lw=1, ls=':', alpha=0.6)
                    c.texte(OAp, ApBp + 0.8, "A'B' (virtuelle)", color='#e67e22', fontsize=9.5, ha='center')
            if reelle:
                desc = f"image RÉELLE, renversée, {'agrandie' if abs(g) > 1 else 'réduite'}"
            elif np.isfinite(OAp):
                desc = "image VIRTUELLE, droite, agrandie (effet loupe)"
            else:
                desc = "objet au foyer : image à l'infini"
            lignes = [
                ("Lentille mince convergente", '#f1c40f', 11, 'bold', False),
                (f"distance focale f' = OF' = {fmt(fp)} cm", 'white', 10.5, 'normal', False),
                (f"objet : OA = {fmt(OA)} cm ; AB = 3,0 cm", '#2ecc71', 10.5, 'normal', False),
                ("", None, 0, '', False),
                ("Trois rayons particuliers issus de B :", '#f1c40f', 10.5, 'bold', False),
                ("① parallèle à l'axe → ressort par F'", '#ccc', 9.5, 'normal', False),
                ("② passant par O → n'est pas dévié", '#ccc', 9.5, 'normal', False),
                ("③ passant par F → ressort parallèle à l'axe", '#ccc', 9.5, 'normal', False),
                ("", None, 0, '', False),
                ((f"image : OA' = {fmt(OAp)} cm" if np.isfinite(OAp) else "image rejetée à l'infini"), '#e67e22',
                 11, 'bold', False),
                (r"$\gamma = \dfrac{\overline{A'B'}}{\overline{AB}} = \dfrac{\overline{OA'}}{\overline{OA}} = %s$"
                 % (fmt(g, 2) if np.isfinite(g) else r'\infty'), 'white', 14, 'normal', True),
                (desc, '#2ecc71', 10, 'bold', False),
            ]
            titre.set_text("Image d'un objet par une lentille convergente")
    else:
        # prisme
        P = np.array([[-6, -8], [6, -8], [0, 8]])
        c.polygone(P, facecolor='#85c1e9', alpha=0.25, edgecolor='#d6eaf8', lw=1.5)
        rayon(-28, -2, -3.6, -1.6, col='white', lw=3, fleche=True)
        cols = [('#e74c3c', 0.0), ('#e67e22', 0.15), ('#f1c40f', 0.3), ('#2ecc71', 0.45), ('#3498db', 0.6),
                ('#8e44ad', 0.75)]
        for col, k in cols:
            yo = 0.6 - k * 1.8
            c.ligne([-3.6, 3.0], [-1.6, yo * 0.6], color=col, lw=1.5)
            c.ligne([3.0, 28], [yo * 0.6, -6 - k * 10], color=col, lw=2.5)
        lignes = [
            ("Dispersion de la lumière blanche", '#f1c40f', 11, 'bold', False),
            ("La lumière blanche est un mélange de radiations", 'white', 10, 'normal', False),
            ("de couleurs (de longueurs d'onde) différentes.", 'white', 10, 'normal', False),
            ("", None, 0, '', False),
            ("L'indice du verre dépend de la couleur :", '#ccc', 9.5, 'normal', False),
            ("le violet est plus dévié que le rouge.", '#ccc', 9.5, 'normal', False),
            ("Le prisme sépare les couleurs : on obtient", '#ccc', 9.5, 'normal', False),
            ("un spectre continu (comme l'arc-en-ciel).", '#ccc', 9.5, 'normal', False),
            ("", None, 0, '', False),
            (r"$n_{violet} > n_{rouge}$", 'white', 14, 'normal', True),
        ]
        titre.set_text("La dispersion de la lumière par un prisme")
    c.fin()

    T = ax_i.transAxes
    c_i.debut()
    y = 0.96
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.085 if maths else 0.05
    c_i.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_mode(label):
    etat['mode'] = label

def on_n(label):
    etat['n2'] = MILIEUX[label]

radio.on_clicked(on_mode)
radio_n.on_clicked(on_n)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(mode=1, n=1, i=40, oa=-15, f=5, d=500):
    radio.set_active(mode)
    radio_n.set_active(n)
    for s, v in ((sl_i, i), (sl_oa, oa), (sl_f, f), (sl_d, d)):
        if s.val != v:
            s.set_val(v)

ETAPES = [
    dict(titre="1. La réfraction",
         texte="Quand la lumière passe de l'air au verre, elle change de direction à la surface de séparation : "
               "c'est la réfraction. On repère les angles par rapport à la normale.",
         eq=r"$i_1\ \mathrm{(incidence)} \qquad i_2\ \mathrm{(réfraction)}$",
         action=lambda: regler(mode=0), cible=lambda: (ax, 0, 0), duree=11),
    dict(titre="2. La loi de Snell-Descartes",
         texte="Les angles sont liés par les indices de réfraction des deux milieux. Pour i₁ = 40° dans le verre "
               "(n = 1,50), on trouve i₂ = 25,4° : le rayon se rapproche de la normale.",
         eq=r"$n_1 \sin i_1 = n_2 \sin i_2 \;\Rightarrow\; \sin i_2 = \dfrac{1{,}00 \times \sin 40°}{1{,}50}$",
         cible=lambda: (ax_i, 0.3, 0.85, 'axes'), duree=13),
    dict(titre="3. Un milieu plus réfringent",
         texte="Le diamant (n = 2,42) dévie encore plus la lumière : c'est ce qui le fait briller.",
         eq=r"$n_2\ \nearrow \;\Rightarrow\; i_2\ \searrow$",
         action=lambda: regler(mode=0, n=2), cible=lambda: (ax, 3, -6), duree=11),
    dict(titre="4. La lentille convergente",
         texte="Une lentille convergente (bords minces) fait converger un faisceau parallèle en son foyer image "
               "F'. La distance focale est f' = OF'.",
         eq=r"$f' = \overline{OF'} > 0$",
         action=lambda: regler(), cible=lambda: (ax, 5, 0), duree=11),
    dict(titre="5. Les trois rayons particuliers",
         texte="Issus du point B : le rayon parallèle à l'axe ressort par F' ; le rayon qui passe par O n'est pas "
               "dévié ; le rayon qui passe par F ressort parallèle à l'axe. L'image B' est à leur intersection.",
         eq=r"$\mathrm{B'} = \mathrm{intersection\ des\ rayons\ émergents}$",
         cible=lambda: (ax, 7.5, -1.5), duree=14),
    dict(titre="6. Le grandissement",
         texte="L'image est réelle (on peut la recueillir sur un écran), renversée et deux fois plus petite que "
               "l'objet.",
         eq=r"$\gamma = \dfrac{\overline{A'B'}}{\overline{AB}} = \dfrac{\overline{OA'}}{\overline{OA}} = "
            r"\dfrac{7{,}5}{-15} = -0{,}50$",
         cible=lambda: (ax_i, 0.3, 0.38, 'axes'), duree=12),
    dict(titre="7. L'effet loupe",
         texte="Si l'objet est entre le foyer F et la lentille, les rayons émergents divergent : on voit une image "
               "virtuelle, droite et agrandie. C'est le principe de la loupe.",
         eq=r"$|\overline{OA}| < f' \;\Rightarrow\; \mathrm{image\ virtuelle,\ agrandie}$",
         action=lambda: regler(oa=-3), cible=lambda: (ax, -8, 6), duree=13),
    dict(titre="8. Le modèle de l'œil",
         texte="Le cristallin se comporte comme une lentille convergente et la rétine comme un écran. Pour un objet "
               "lointain, f' ≈ 22 mm : l'image se forme sur la rétine.",
         eq=r"$\mathrm{cristallin} \leftrightarrow \mathrm{lentille} \qquad \mathrm{rétine} \leftrightarrow \mathrm{écran}$",
         action=lambda: regler(mode=2, d=500), cible=lambda: (ax, 11, 0), duree=12),
    dict(titre="9. L'accommodation",
         texte="Pour un objet proche (25 cm), le cristallin se bombe : sa distance focale diminue (20 mm), et "
               "l'image reste nette sur la rétine.",
         eq=r"$\mathrm{objet\ proche} \;\Rightarrow\; f'\ \searrow$",
         action=lambda: regler(mode=2, d=25), cible=lambda: (ax_i, 0.3, 0.7, 'axes'), duree=12),
    dict(titre="10. La dispersion",
         texte="L'indice du verre dépend de la couleur : un prisme sépare les radiations de la lumière blanche. Le "
               "violet est plus dévié que le rouge.",
         eq=r"$n_{violet} > n_{rouge}$",
         action=lambda: regler(mode=3), cible=lambda: (ax, 20, -10), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Réfraction air → eau avec i₁ = 40° : calculez i₂ et vérifiez.
# 2. Lentille f' = 5 cm, objet à OA = −15 cm : où se forme l'image ?
#    Vérifiez γ.
# 3. Rapprochez l'objet entre F et O : que devient l'image ? (loupe)
# 4. Œil : comment évolue f' du cristallin quand l'objet se rapproche ?
# 5. Prisme : quelle couleur est la plus déviée ?
