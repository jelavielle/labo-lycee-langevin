# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Interférences de deux ondes — la cuve à ondes
# Niveau : Terminale spécialité (chapitre 11)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# Deux sources S1 et S2, synchrones (même fréquence) et en phase, créent
# des ondes circulaires à la surface de l'eau. En chaque point M :
#
#   différence de marche :  δ = S2M − S1M
#   interférences CONSTRUCTIVES (amplitude maximale) si  δ = k·λ
#   interférences DESTRUCTIVES  (eau immobile)        si  δ = (k + ½)·λ
#   (k entier relatif)
#
# CLIQUEZ dans la cuve pour placer le point M.
#
# MODÈLE (pour le professeur) : s = Σ A/√r · sin(ωt − 2πr/λ + φ) ;
#   l'amplitude décroît en 1/√r (onde circulaire à la surface).
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.widgets import Slider, RadioButtons
from matplotlib.transforms import Bbox

# ============================================================
# PARAMÈTRES (longueurs en cm)
# ============================================================

LARG, HAUT = 30.0, 20.0          # dimensions de la cuve montrée
NX, NY = 360, 240                # points de calcul
LAM_INIT, A_INIT = 2.0, 6.0      # longueur d'onde et distance S1S2 (cm)
F = 1.0                          # fréquence montrée (Hz, ralenti)
M_INIT = (20.0, 8.0)             # position initiale du point M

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
# IMAGE RAPIDE : pixels fabriqués directement (imshow est trop lent)
# ============================================================

class ImageRapide(mpl.artist.Artist):
    def __init__(self, ax, cmap):
        super().__init__()
        self.ax, self.v = ax, None
        self.table = (cmap(np.linspace(0, 1, 256)) * 255).astype(np.uint8)
        ax.add_artist(self)

    def regler(self, v):
        """v : tableau 2D entre 0 et 1 (ligne 0 = bas)."""
        self.v = np.clip(v * 255 + 0.5, 0, 255).astype(np.uint8)
        self.stale = True

    def get_window_extent(self, renderer=None):
        return self.ax.bbox

    def draw(self, renderer):
        if self.v is None or not self.get_visible():
            return
        b = self.ax.bbox
        x0, y0 = int(round(b.x0)), int(round(b.y0))
        w, h = int(round(b.x1)) - x0, int(round(b.y1)) - y0
        ny, nx = self.v.shape
        ix = ((np.arange(w) + 0.5) * nx / w).astype(int)
        iy = ((np.arange(h) + 0.5) * ny / h).astype(int)
        gc = renderer.new_gc()
        renderer.draw_image(gc, x0, y0, self.table[self.v[np.ix_(iy, ix)]])
        gc.restore()
        self.stale = False

# ============================================================
# FIGURE ET AXES
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("Interférences de deux ondes à la surface de l'eau",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_cuve = fig.add_axes([0.03, 0.24, 0.58, 0.68])
ax_M = fig.add_axes([0.66, 0.66, 0.32, 0.24])
ax_info = fig.add_axes([0.66, 0.24, 0.32, 0.36])

ax_cuve.set_xlim(0, LARG); ax_cuve.set_ylim(0, HAUT)
ax_cuve.set_aspect('equal')
ax_cuve.set_xlabel("x (cm)", fontsize=9, color='#aaa')
ax_cuve.set_ylabel("y (cm)", fontsize=9, color='#aaa')
ax_cuve.tick_params(colors='#aaa', labelsize=8)
ax_cuve.set_title("Vue de dessus (clair : crête, foncé : creux) — cliquez pour placer M",
                  fontsize=10, color='white', pad=5)
eau = mcolors.LinearSegmentedColormap.from_list('eau', ['#021024', '#0b4f8a', '#7fd3ff', '#ffffff'])
image = ImageRapide(ax_cuve, eau)
anim.ajouter(image)
c_cuve = Calque(anim, ax_cuve)

ax_M.set_facecolor('#080818')
ax_M.set_title("Mouvement du point M (et d'une seule onde, pour comparer)", fontsize=10,
               color='white', pad=4)
ax_M.set_xlim(0, 4); ax_M.set_ylim(-2.3, 2.3)
ax_M.set_xlabel("t (s)", fontsize=9, color='#aaa')
ax_M.tick_params(colors='#aaa', labelsize=8)
ax_M.set_yticks([])
ax_M.grid(True, alpha=0.15, color='#444')
for sp in ax_M.spines.values(): sp.set_edgecolor('#333')
lig_M, = ax_M.plot([], [], color='#f1c40f', lw=2.2, label='s(M) : deux ondes')
lig_1, = ax_M.plot([], [], color='#888', lw=1.2, ls='--', label='une seule onde (S1)')
ax_M.legend(fontsize=8, facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
            loc='upper right')
anim.ajouter(lig_M, lig_1)

ax_info.set_facecolor('#0d0d20')
ax_info.set_xticks([]); ax_info.set_yticks([])
for sp in ax_info.spines.values(): sp.set_edgecolor('#333')
c_info = Calque(anim, ax_info)

# ============================================================
# WIDGETS
# ============================================================

ax_s1 = fig.add_axes([0.16, 0.13, 0.36, 0.025])
ax_s2 = fig.add_axes([0.16, 0.08, 0.36, 0.025])
for a in (ax_s1, ax_s2):
    a.set_facecolor('#0d0d20')
sl_lam = Slider(ax_s1, 'Longueur d\'onde λ (cm)', 0.8, 5.0, valinit=LAM_INIT, valstep=0.1,
                color='#5dade2')
sl_a = Slider(ax_s2, 'Distance S1S2 (cm)', 1.0, 12.0, valinit=A_INIT, valstep=0.5,
              color='#e67e22')
for sl in (sl_lam, sl_a):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

def creer_radio(rect, titre_r, options):
    ax = fig.add_axes(rect)
    ax.set_facecolor('#0d0d20')
    ax.set_title(titre_r, fontsize=9, color='white', pad=3, loc='left')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    r = sans_blit(RadioButtons, ax, options, active=0, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(9)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

SOURCES = ['S1 et S2 en phase', 'S2 en opposition de phase', 'S2 seule éteinte (une onde)']
radio_src = creer_radio([0.60, 0.04, 0.18, 0.13], "Sources", SOURCES)
LIGNES = ['Rien', 'Lignes δ = kλ et δ = (k+½)λ']
radio_lig = creer_radio([0.80, 0.06, 0.18, 0.10], "Afficher", LIGNES)

# ============================================================
# CALCULS
# ============================================================

xg = np.linspace(0, LARG, NX)
yg = np.linspace(0, HAUT, NY)
X, Y = np.meshgrid(xg, yg)
etat = {'M': M_INIT, 'src': SOURCES[0], 'lignes': False, 't': 0.0,
        'tt': [], 'sM': [], 's1': []}

def sources():
    a = sl_a.val
    return (LARG / 2 - a / 2, 2.0), (LARG / 2 + a / 2, 2.0)   # sur le bord bas de la cuve

def preparer():
    """Champ complexe : s(x, y, t) = Im( Z(x, y) · e^{iωt} ) — calculé une fois."""
    lam = sl_lam.val
    k = 2 * np.pi / lam
    (x1, y1), (x2, y2) = sources()
    r1 = np.hypot(X - x1, Y - y1) + 0.3
    r2 = np.hypot(X - x2, Y - y2) + 0.3
    phi2 = {SOURCES[0]: 0.0, SOURCES[1]: np.pi}.get(etat['src'], None)
    Z = np.exp(-1j * k * r1) / np.sqrt(r1)
    if phi2 is not None:
        Z = Z + np.exp(-1j * (k * r2 - phi2)) / np.sqrt(r2)
    etat['Z'] = Z
    etat['echelle'] = 0.45 / np.percentile(np.abs(Z), 90)
    etat.update(tt=[], sM=[], s1=[])

def en_M(t):
    """Élongations en M (deux ondes, puis S1 seule) à la date t."""
    lam = sl_lam.val
    k = 2 * np.pi / lam
    (x1, y1), (x2, y2) = sources()
    xm, ym = etat['M']
    r1 = np.hypot(xm - x1, ym - y1) + 0.3
    r2 = np.hypot(xm - x2, ym - y2) + 0.3
    w = 2 * np.pi * F
    e1 = np.sin(w * t - k * r1) / np.sqrt(r1)
    phi2 = {SOURCES[0]: 0.0, SOURCES[1]: np.pi}.get(etat['src'], None)
    e2 = 0.0 if phi2 is None else np.sin(w * t - k * r2 + phi2) / np.sqrt(r2)
    return 2 * (e1 + e2), 2 * e1                  # (même échelle pour les deux courbes)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    etat['t'] += dt
    t = etat['t']
    w = 2 * np.pi * F
    champ = np.imag(etat['Z'] * np.exp(1j * w * t))
    image.regler(0.5 + etat['echelle'] * champ)
    # Graphique de M (fenêtre glissante de 4 s)
    sM, s1 = en_M(t)
    etat['tt'].append(t); etat['sM'].append(sM); etat['s1'].append(s1)
    while etat['tt'] and etat['tt'][0] < t - 4:
        for cle in ('tt', 'sM', 's1'):
            etat[cle].pop(0)
    t0 = max(t - 4, 0)
    lig_M.set_data(np.array(etat['tt']) - t0, etat['sM'])
    lig_1.set_data(np.array(etat['tt']) - t0, etat['s1'])
    tracer_cuve()
    tracer_info()

def tracer_cuve():
    c = c_cuve
    c.debut()
    (x1, y1), (x2, y2) = sources()
    lam = sl_lam.val
    xm, ym = etat['M']
    if etat['lignes'] and etat['src'] != SOURCES[2]:
        # Lignes où δ est constant : hyperboles de foyers S1 et S2
        a = sl_a.val
        decal = 0.5 if etat['src'] == SOURCES[1] else 0.0   # opposition : rôles échangés
        kmax = int(a / lam)
        for k2 in range(-2 * kmax - 1, 2 * kmax + 2):
            delta = k2 * lam / 2                      # δ = kλ (k2 pair) ou (k+½)λ (impair)
            if abs(delta) >= a:
                continue
            constructive = (k2 % 2 == 0) != (decal > 0)
            # Points M tels que S2M − S1M = δ (paramétrage de l'hyperbole)
            cx = (x1 + x2) / 2
            ah = delta / 2
            bh = np.sqrt(max((a / 2)**2 - ah**2, 1e-9))
            u = np.linspace(0, 3.5, 140)
            xs = cx - ah * np.cosh(u) if delta != 0 else np.full_like(u, cx)
            ys = y1 + bh * np.sinh(u) if delta != 0 else y1 + u * 6
            c.ligne(xs, ys, color='#f1c40f' if constructive else '#e74c3c', lw=1.1,
                    ls='-' if constructive else '--', alpha=0.85)
    for (xs_, ys_), nom in (((x1, y1), 'S1'), ((x2, y2), 'S2')):
        eteinte = (nom == 'S2' and etat['src'] == SOURCES[2])
        c.ligne([xs_], [ys_], 'o', color='#555' if eteinte else '#e74c3c', ms=10, mec='white')
        c.texte(xs_, ys_ - 1.3, nom, color='white', fontsize=9, ha='center', fontweight='bold')
    c.ligne([x1, xm], [y1, ym], color='white', lw=0.8, ls=':', alpha=0.7)
    if etat['src'] != SOURCES[2]:
        c.ligne([x2, xm], [y2, ym], color='white', lw=0.8, ls=':', alpha=0.7)
    c.ligne([xm], [ym], 'o', color='#f1c40f', ms=11, mec='black', mew=1.5, zorder=6)
    c.texte(xm + 0.4, ym + 0.4, 'M', color='#f1c40f', fontsize=11, fontweight='bold')
    c.fin()

def tracer_info():
    c = c_info
    c.debut()
    T = ax_info.transAxes
    (x1, y1), (x2, y2) = sources()
    xm, ym = etat['M']
    d1, d2 = np.hypot(xm - x1, ym - y1), np.hypot(xm - x2, ym - y2)
    lam = sl_lam.val
    delta = d2 - d1
    r = delta / lam
    frac = r - np.floor(r)
    lignes = [(f"S1M = {d1:.2f} cm      S2M = {d2:.2f} cm", 'white', 10.5, 'normal'),
              (f"δ = S2M − S1M = {delta:+.2f} cm", '#f1c40f', 11, 'bold'),
              (f"δ / λ = {delta:+.2f} / {lam:.1f} = {r:+.2f}", 'white', 10.5, 'normal')]
    if etat['src'] == SOURCES[2]:
        lignes.append(("Une seule source : pas d'interférences.", '#aaa', 10.5, 'bold'))
    else:
        oppose = etat['src'] == SOURCES[1]
        if min(frac, 1 - frac) < 0.08:
            k = int(round(r))
            txt = (f"δ = {k}·λ : interférences " +
                   ("DESTRUCTIVES" if oppose else "CONSTRUCTIVES"))
            col = '#e74c3c' if oppose else '#2ecc71'
        elif abs(frac - 0.5) < 0.08:
            txt = (f"δ = ({int(np.floor(r))} + ½)·λ : interférences " +
                   ("CONSTRUCTIVES" if oppose else "DESTRUCTIVES"))
            col = '#2ecc71' if oppose else '#e74c3c'
        else:
            txt, col = "ni constructives, ni destructives", '#aaa'
        lignes.append((txt, col, 11, 'bold'))
        if oppose:
            lignes.append(("(sources en opposition : les conditions", '#999', 9, 'normal'))
            lignes.append((" sont inversées)", '#999', 9, 'normal'))
    lignes += [("", None, 0, ''),
               ("Sources en phase :", '#f1c40f', 10, 'bold'),
               ("  δ = k·λ        → amplitude maximale", '#2ecc71', 10, 'normal'),
               ("  δ = (k + ½)·λ  → eau immobile", '#e74c3c', 10, 'normal')]
    y = 0.95
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.04
            continue
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids,
                va='top', family='monospace' if txt.startswith('  δ') else 'sans-serif')
        y -= 0.095
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_clic(event):
    if event.inaxes is ax_cuve and event.xdata is not None:
        etat['M'] = (event.xdata, event.ydata)
        etat.update(tt=[], sM=[], s1=[])

def on_reglage(val):
    preparer()

def on_src(label):
    etat['src'] = label
    preparer()

def on_lig(label):
    etat['lignes'] = (label == LIGNES[1])

fig.canvas.mpl_connect('button_press_event', on_clic)
sl_lam.on_changed(on_reglage)
sl_a.on_changed(on_reglage)
radio_src.on_clicked(on_src)
radio_lig.on_clicked(on_lig)

# ============================================================
# LANCEMENT
# ============================================================

preparer()
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def placer_M(x, y):
    etat['M'] = (x, y)
    etat.update(tt=[], sM=[], s1=[])

def point_delta(delta, y=12.0):
    """Point M (à l'ordonnée y) tel que S2M − S1M = delta (dichotomie sur x)."""
    (x1, y1), (x2, y2) = sources()
    f = lambda x: np.hypot(x - x2, y - y2) - np.hypot(x - x1, y - y1) - delta
    bas, haut = 0.0, LARG / 2                   # δ > 0 : M plus proche de S1 (à gauche)
    for _ in range(60):
        m = (bas + haut) / 2
        if f(bas) * f(m) <= 0:
            haut = m
        else:
            bas = m
    return (bas + haut) / 2, y

def regler(lam=2.0, a=6.0, src=0, lig=0, M=(20.0, 8.0)):
    sl_lam.set_val(lam); sl_a.set_val(a)
    radio_src.set_active(src); radio_lig.set_active(lig)
    placer_M(*M)

sur_M = lambda: (ax_cuve, etat['M'][0], etat['M'][1])

ETAPES = [
    dict(titre="1. Deux sources synchrones",
         texte="Deux pointes S1 et S2 frappent la surface de l'eau à la même fréquence et en même temps : "
               "les sources sont synchrones et en phase. Chacune crée une onde circulaire de longueur "
               "d'onde λ.",
         eq=r"$f_1 = f_2 \qquad \lambda_1 = \lambda_2$",
         action=lambda: regler(), cible=lambda: (ax_cuve, 15.0, 2.0), duree=12),
    dict(titre="2. Les ondes se superposent",
         texte="En chaque point M, les deux ondes s'ajoutent : l'élongation est la somme des élongations "
               "dues à chaque source. Selon l'endroit, elles se renforcent ou se détruisent.",
         eq=r"$s(M,t) = s_1(M,t) + s_2(M,t)$",
         action=lambda: regler(), cible=sur_M, duree=12),
    dict(titre="3. La différence de marche",
         texte="Ce qui compte, c'est la différence des distances parcourues par les deux ondes pour "
               "arriver en M : la différence de marche δ. Elle est affichée à droite pour le point M.",
         eq=r"$\delta = S_2M - S_1M$",
         action=lambda: regler(), cible=sur_M, duree=12),
    dict(titre="4. Interférences constructives",
         texte="M est placé sur la médiatrice de S1S2 : δ = 0. Les deux ondes arrivent en phase, elles se "
               "renforcent : l'amplitude est maximale (comparez à une seule onde, en pointillés). C'est "
               "le cas chaque fois que δ est un multiple entier de λ.",
         eq=r"$\delta = k\,\lambda$",
         action=lambda: placer_M(15.0, 12.0), cible=sur_M, duree=14),
    dict(titre="5. Interférences destructives",
         texte="M est maintenant placé là où δ = λ / 2 : les deux ondes arrivent en opposition de phase "
               "et s'annulent. L'eau reste presque immobile : c'est une frange « sombre ».",
         eq=r"$\delta = \left(k + \dfrac{1}{2}\right)\lambda$",
         action=lambda: placer_M(*point_delta(sl_lam.val / 2)), cible=sur_M, duree=14),
    dict(titre="6. Les franges d'interférences",
         texte="Les points où δ est constant forment des courbes (des hyperboles) : en jaune les zones "
               "très agitées (δ = kλ), en rouge les zones calmes (δ = (k + ½)λ). Cliquez dans la cuve "
               "pour déplacer M.",
         eq=r"$\delta = k\lambda \quad \mathrm{ou} \quad \delta = (k+\frac{1}{2})\lambda$",
         action=lambda: radio_lig.set_active(1), cible=sur_M, duree=14),
    dict(titre="7. Influence de la longueur d'onde",
         texte="Avec une longueur d'onde plus petite, les franges sont plus serrées : il faut une plus "
               "petite variation de δ pour passer d'une zone agitée à une zone calme.",
         eq=r"$\lambda \searrow \;\Rightarrow\;$ franges plus serrées",
         action=lambda: regler(lam=1.2, lig=1, M=(15.0, 12.0)), cible=sur_M, duree=13),
    dict(titre="8. Sources en opposition de phase",
         texte="Si S2 vibre en opposition de phase avec S1, les conditions s'inversent : la médiatrice "
               "(δ = 0) devient une zone calme, et les zones agitées sont celles où δ = (k + ½)λ.",
         eq=r"$\delta = 0 \;\Rightarrow\;$ destructives",
         action=lambda: regler(src=1, lig=1, M=(15.0, 12.0)), cible=sur_M, duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Placez M sur une zone où l'eau reste immobile. Calculez δ / λ :
#    c'est un demi-entier (δ = (k + ½)λ) → interférences destructives.
# 2. Placez M sur une zone très agitée : δ / λ est entier → constructives.
#    Comparez l'amplitude en M à celle d'une seule onde (pointillés gris).
# 3. Affichez les lignes : les zones calmes et agitées sont des hyperboles.
# 4. Diminuez λ : les franges se resserrent. Écartez S1 et S2 : idem.
# 5. Mettez S2 en opposition de phase : les zones calmes et agitées
#    s'échangent (la médiatrice de S1S2 devient une zone calme).
