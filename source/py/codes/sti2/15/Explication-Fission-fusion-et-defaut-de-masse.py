# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Fission en chaîne et fusion — défaut de masse et E = Δm c²
# Niveau : Terminale STI2D (Chap. 15 : énergie nucléaire)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - Fission : un noyau lourd, frappé par un neutron, se divise en deux
#   noyaux plus légers et libère 2 ou 3 neutrons → réaction en chaîne,
#   contrôlée dans un réacteur par des barres qui absorbent des neutrons.
#     ²³⁵U + n → ⁹⁴Sr + ¹⁴⁰Xe + 2 n
# - Fusion : deux noyaux légers s'assemblent (il faut des millions de
#   degrés pour vaincre leur répulsion électrique).
#     ²H + ³H → ⁴He + n
# - Défaut de masse : Δm = m_réactifs − m_produits > 0
#   Énergie libérée :  ΔE = Δm × c²    (1 u = 1,6605 × 10⁻²⁷ kg)
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

U_KG, C, MEV = 1.6605e-27, 3.0e8, 1.602e-13
M = {'U235': 235.0439, 'n': 1.008665, 'Sr94': 93.9154, 'Xe140': 139.9216, 'H2': 2.01410, 'H3': 3.01605,
     'He4': 4.00260}
DM_FIS = M['U235'] + M['n'] - (M['Sr94'] + M['Xe140'] + 2 * M['n'])
DM_FUS = M['H2'] + M['H3'] - (M['He4'] + M['n'])
E_FIS = DM_FIS * U_KG * C ** 2 / MEV
E_FUS = DM_FUS * U_KG * C ** 2 / MEV
LX, LY = 10.0, 7.0
N_U, N_DT = 70, 22
rng = np.random.default_rng(15)

def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(',', ' ').replace('.', ',')

def sci(v, n=2):
    e = int(np.floor(np.log10(abs(v))))
    return r"%s \times 10^{%d}" % (fmt(v / 10 ** e, n), e)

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
titre = fig.suptitle("Énergie nucléaire : fission en chaîne, fusion et E = Δm c²", fontsize=13, fontweight='bold',
                     color='white')
anim = Animateur(fig)

ax = fig.add_axes([0.03, 0.30, 0.42, 0.62])
ax_e = fig.add_axes([0.50, 0.30, 0.18, 0.62])
ax_i = fig.add_axes([0.71, 0.05, 0.28, 0.87])
for a in (ax, ax_i):
    a.set_facecolor('#0d0d20'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_edgecolor('#333')
ax.set_xlim(0, LX); ax.set_ylim(0, LY); ax.set_aspect('equal', adjustable='box')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
ax_e.set_facecolor('#080818'); ax_e.tick_params(colors='#aaa', labelsize=8)
ax_e.grid(True, alpha=0.15, color='#444')
for sp in ax_e.spines.values(): sp.set_edgecolor('#333')
ax_e.set_xlim(0, 20)
ax_e.set_xlabel("t (s)", fontsize=9, color='#aaa', labelpad=1)
ax_e.set_title("nombre de réactions", fontsize=10, color='white', pad=4)
gros, = ax.plot([], [], 'o', color='#27ae60', ms=13, mec='white', mew=0.6, ls='none')
legers, = ax.plot([], [], 'o', color='#e74c3c', ms=8, mec='white', mew=0.4, ls='none')
legers2, = ax.plot([], [], 'o', color='#3498db', ms=8, mec='white', mew=0.4, ls='none')
neutrons, = ax.plot([], [], 'o', color='#d5dbdb', ms=4, ls='none')
frag, = ax.plot([], [], 'o', color='#f39c12', ms=9, ls='none', alpha=0.8)
flash, = ax.plot([], [], '*', color='#f9e79f', ms=22, ls='none')
courbe, = ax_e.plot([], [], color='#f1c40f', lw=2)
anim.ajouter(gros, legers, legers2, neutrons, frag, flash, courbe)
c, c_e, c_i = Calque(anim, ax), Calque(anim, ax_e), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.03, 0.06, 0.14, 0.14]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, ['fission (uranium 235)', 'fusion (deutérium-tritium)'], active=0,
                  activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(10)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

def curseur(rect, nom, a, b, v0, pas, col):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)
    return s

sl_b = curseur([0.33, 0.14, 0.12, 0.022], 'barres de contrôle', 0, 3, 0.8, 0.1, '#7f8c8d')
sl_T = curseur([0.33, 0.09, 0.12, 0.022], 'T plasma (millions K)', 5, 300, 150, 5, '#e74c3c')
ax_bt = fig.add_axes([0.50, 0.15, 0.10, 0.06])
b_go = sans_blit(Button, ax_bt, 'envoyer\nun neutron', color='#2c3e50', hovercolor='#34495e')
b_go.label.set_color('white'); b_go.label.set_fontsize(9)
ax_b2 = fig.add_axes([0.50, 0.06, 0.10, 0.06])
b_re = sans_blit(Button, ax_b2, 'recommencer', color='#2c3e50', hovercolor='#34495e')
b_re.label.set_color('white'); b_re.label.set_fontsize(9)

etat = {}

def fission():
    return radio.value_selected.startswith('fission')

def reinit(ev=None):
    gx = np.array([(0.8 + 1.2 * (k % 8) + rng.uniform(-0.2, 0.2), 0.7 + 0.75 * (k // 8) + rng.uniform(-0.15, 0.15))
                   for k in range(N_U)])
    etat.update(t=0.0, nU=gx, vivant=np.ones(N_U, bool), neu=np.zeros((0, 4)), fr=np.zeros((0, 5)),
                fl=np.zeros((0, 3)), nreac=0, ht=[0.0], hn=[0],
                d=np.column_stack([rng.uniform(0.3, LX - 0.3, N_DT), rng.uniform(0.3, LY - 0.3, N_DT),
                                   rng.normal(0, 1, (N_DT, 2))]),
                tr=np.column_stack([rng.uniform(0.3, LX - 0.3, N_DT), rng.uniform(0.3, LY - 0.3, N_DT),
                                    rng.normal(0, 1, (N_DT, 2))]))
    if fission():
        envoyer()
    courbe.set_data([], [])
    ax_e.set_ylim(0, N_U * 1.1 if fission() else 60)
    ax_e.set_ylabel("fissions" if fission() else "fusions", fontsize=9, color='#aaa')
    ax.set_title("vert : ²³⁵U   blanc : neutrons   orange : produits de fission   gris : barres de contrôle"
                 if fission() else "rouge : deutérium ²H   bleu : tritium ³H   orange : hélium   blanc : neutrons",
                 fontsize=9.5, color='#ccc', pad=4)
    anim.tout_redessiner()

def envoyer(ev=None):
    etat['neu'] = np.vstack([etat['neu'], [[0.05, LY / 2 + rng.uniform(-0.5, 0.5), 2.5, rng.uniform(-0.3, 0.3)]]])

def eclat(x, y, cols=2):
    a = rng.uniform(0, 2 * np.pi)
    v = np.array([[np.cos(a), np.sin(a)], [-np.cos(a), -np.sin(a)]]) * 1.2
    etat['fr'] = np.vstack([etat['fr'], [[x, y, v[0, 0], v[0, 1], 1.0], [x, y, v[1, 0], v[1, 1], 1.0]][:cols]])
    etat['fl'] = np.vstack([etat['fl'], [[x, y, 0.35]]])

radio.on_clicked(lambda l: reinit())
b_go.on_clicked(envoyer)
b_re.on_clicked(reinit)
reinit()

# ============================================================
# TRACÉS
# ============================================================

def pas_fission(dt):
    nu = etat['neu']
    if len(nu):
        nu[:, :2] += nu[:, 2:] * dt
        garde = (nu[:, 0] > 0) & (nu[:, 0] < LX) & (nu[:, 1] > 0) & (nu[:, 1] < LY)
        garde &= rng.random(len(nu)) > sl_b.val * dt          # absorption par les barres de contrôle
        nu = nu[garde]
        nouveaux = []
        reste = np.ones(len(nu), bool)
        for j in range(len(nu)):
            d2 = np.sum((etat['nU'] - nu[j, :2]) ** 2, axis=1)
            d2[~etat['vivant']] = 99
            k = int(np.argmin(d2))
            if d2[k] < 0.42 ** 2:
                etat['vivant'][k] = False
                etat['nreac'] += 1
                reste[j] = False
                x, y = etat['nU'][k]
                eclat(x, y)
                for _ in range(rng.choice([2, 3])):
                    a = rng.uniform(0, 2 * np.pi)
                    nouveaux.append([x, y, 2.0 * np.cos(a), 2.0 * np.sin(a)])
        nu = nu[reste]
        if nouveaux:
            nu = np.vstack([nu, nouveaux])
        etat['neu'] = nu[:250]

def pas_fusion(dt):
    T = sl_T.val
    vit = 0.25 * np.sqrt(T / 10)
    for P in (etat['d'], etat['tr']):
        P[:, :2] += P[:, 2:] * vit * dt
        for k, L in ((0, LX), (1, LY)):
            sort = (P[:, k] < 0.15) | (P[:, k] > L - 0.15)
            P[sort, 2 + k] *= -1
            P[:, k] = np.clip(P[:, k], 0.15, L - 0.15)
    D, Tr = etat['d'], etat['tr']
    dist = np.sqrt((D[:, 0:1] - Tr[:, 0]) ** 2 + (D[:, 1:2] - Tr[:, 1]) ** 2)
    pf = np.exp(-150 / T) * 0.5
    for i, j in zip(*np.nonzero(dist < 0.35)):
        if rng.random() < pf:
            x, y = (D[i, :2] + Tr[j, :2]) / 2
            etat['nreac'] += 1
            eclat(x, y, cols=1)
            a = rng.uniform(0, 2 * np.pi)
            etat['neu'] = np.vstack([etat['neu'], [[x, y, 5 * np.cos(a), 5 * np.sin(a)]]])
            for P, q in ((D, i), (Tr, j)):          # nouveau combustible injecté
                P[q, :2] = [rng.uniform(0.3, LX - 0.3), rng.choice([0.3, LY - 0.3])]
    nu = etat['neu']
    if len(nu):
        nu[:, :2] += nu[:, 2:] * dt
        etat['neu'] = nu[(nu[:, 0] > 0) & (nu[:, 0] < LX) & (nu[:, 1] > 0) & (nu[:, 1] < LY)]

def update(dt):
    fis = fission()
    etat['t'] += dt
    if fis:
        pas_fission(dt)
        if len(etat['neu']) == 0 and etat['t'] > 1 and (etat['t'] - etat['ht'][-1]) > 0:
            etat['attente'] = etat.get('attente', 0) + dt
            if etat['attente'] > 3:
                etat['attente'] = 0
                reinit()
        else:
            etat['attente'] = 0
    else:
        pas_fusion(dt)
    if etat['t'] > 20:
        reinit()
    fr = etat['fr']
    if len(fr):
        fr[:, :2] += fr[:, 2:4] * dt
        fr[:, 4] -= dt * 0.8
        etat['fr'] = fr[fr[:, 4] > 0]
    fl = etat['fl']
    if len(fl):
        fl[:, 2] -= dt
        etat['fl'] = fl[fl[:, 2] > 0]
    etat['ht'].append(etat['t']); etat['hn'].append(etat['nreac'])
    courbe.set_data(etat['ht'], etat['hn'])

    if fis:
        nU, viv = etat['nU'], etat['vivant']
        gros.set_data(np.where(viv, nU[:, 0], np.nan), nU[:, 1])
        legers.set_data([], []); legers2.set_data([], [])
    else:
        gros.set_data([], [])
        legers.set_data(etat['d'][:, 0], etat['d'][:, 1])
        legers2.set_data(etat['tr'][:, 0], etat['tr'][:, 1])
    nu = etat['neu']
    neutrons.set_data(nu[:, 0] if len(nu) else [], nu[:, 1] if len(nu) else [])
    frag.set_data(etat['fr'][:, 0] if len(etat['fr']) else [], etat['fr'][:, 1] if len(etat['fr']) else [])
    flash.set_data(etat['fl'][:, 0] if len(etat['fl']) else [], etat['fl'][:, 1] if len(etat['fl']) else [])

    E1 = E_FIS if fis else E_FUS
    Etot = etat['nreac'] * E1
    c.debut()
    if fis:
        for xb in (2.6, 5.0, 7.4):
            c.rectangle(xb - 0.06, LY - 0.25 - 1.5 * sl_b.val / 3 * 2, 0.12, 1.5 * sl_b.val / 3 * 2 + 0.25,
                        facecolor='#7f8c8d', edgecolor='#bdc3c7', lw=0.8)

    c.texte(LX - 0.1, 0.1, f"{etat['nreac']} réactions : {fmt(Etot, 0)} MeV", color='#f1c40f', fontsize=11,
            ha='right', va='bottom', fontweight='bold')
    if fis:
        c.texte(0.1, 0.1, f"neutrons libres : {len(etat['neu'])}", color='#d5dbdb', fontsize=10, va='bottom')
    c.fin()
    c_e.debut()
    c_e.fin()

    # --- Panneau
    c_i.debut()
    T = ax_i.transAxes
    if fis:
        dm = DM_FIS
        lignes = [
            ("Fission de l'uranium 235", '#f1c40f', 11, 'bold', False),
            (r"$\mathrm{^{235}_{\ 92}U +\ ^1_0n \rightarrow\ ^{94}_{38}Sr +\ ^{140}_{\ 54}Xe + 2\,^1_0n}$", 'white', 13,
             'normal', True),
            ("Un noyau lourd se divise : le plus gros noyau des", '#ccc', 9.5, 'normal', False),
            ("produits est plus léger que celui des réactifs.", '#ccc', 9.5, 'normal', False),
            ("Chaque fission libère 2 ou 3 neutrons : réaction en", '#ccc', 9.5, 'normal', False),
            ("chaîne. Les barres de contrôle absorbent des", '#ccc', 9.5, 'normal', False),
            ("neutrons pour la maîtriser.", '#ccc', 9.5, 'normal', False),
        ]
        ex = ("m_réactifs = 235,0439 + 1,0087 = 236,0526 u",
              "m_produits = 93,9154 + 139,9216 + 2,0173 = 235,8544 u")
    else:
        dm = DM_FUS
        lignes = [
            ("Fusion deutérium-tritium", '#f1c40f', 11, 'bold', False),
            (r"$\mathrm{^2_1H +\ ^3_1H \rightarrow\ ^4_2He +\ ^1_0n}$", 'white', 14, 'normal', True),
            ("Deux noyaux légers s'assemblent en un noyau plus", '#ccc', 9.5, 'normal', False),
            ("lourd. Il faut une température de l'ordre de", '#ccc', 9.5, 'normal', False),
            ("100 millions de degrés pour vaincre la répulsion", '#ccc', 9.5, 'normal', False),
            ("électrique : c'est l'objectif du réacteur ITER.", '#ccc', 9.5, 'normal', False),
            (f"T = {fmt(sl_T.val, 0)} millions K", '#e74c3c', 10, 'bold', False),
        ]
        ex = ("m_réactifs = 2,0141 + 3,0161 = 5,0302 u", "m_produits = 4,0026 + 1,0087 = 5,0113 u")
    dE = dm * U_KG * C ** 2
    lignes += [
        ("", None, 0, '', False),
        ("Défaut de masse et énergie libérée", '#f1c40f', 11, 'bold', False),
        (ex[0], '#ccc', 9, 'normal', False),
        (ex[1], '#ccc', 9, 'normal', False),
        (r"$\Delta m = m_{réactifs} - m_{produits} = %s\ \mathrm{u}$" % fmt(dm, 4), 'white', 12, 'normal', True),
        (r"$\Delta m = %s\ \mathrm{kg}$" % sci(dm * U_KG, 3), '#ccc', 12, 'normal', True),
        (r"$\Delta E = \Delta m\,c^2 = %s\ \mathrm{J} = %s\ \mathrm{MeV}$" % (sci(dE, 2), fmt(dE / MEV, 1)),
         '#2ecc71', 13, 'normal', True),
        ("", None, 0, '', False),
        (("1 g d'uranium 235 → 8 × 10¹⁰ J, autant que la" if fis else
          "1 g de mélange D-T → 3 × 10¹¹ J, quatre fois plus"), '#ccc', 9.5, 'normal', False),
        (("combustion d'environ 2 tonnes de pétrole." if fis else
          "que la fission d'1 g d'uranium."), '#ccc', 9.5, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.075 if maths else 0.044
    c_i.fin()

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(fis=True, b=0.8, T=150, re=True):
    for s, v in ((sl_b, b), (sl_T, T)):
        if s.val != v:
            s.set_val(v)
    if fission() != fis:
        radio.set_active(0 if fis else 1)
    elif re:
        reinit()

ETAPES = [
    dict(titre="1. La fission d'un noyau lourd",
         texte="Un neutron frappe un noyau d'uranium 235 : le noyau lourd se casse en deux noyaux plus légers et "
               "libère 2 ou 3 neutrons, ainsi qu'une grande énergie.",
         eq=r"$\mathrm{^{235}_{\ 92}U +\ ^1_0n \rightarrow\ ^{94}_{38}Sr +\ ^{140}_{\ 54}Xe + 2\,^1_0n}$",
         action=lambda: regler(b=0.8), cible=lambda: (ax, 1.0, 3.5), duree=13),
    dict(titre="2. La réaction en chaîne",
         texte="Les neutrons libérés provoquent de nouvelles fissions, qui libèrent de nouveaux neutrons… Sans "
               "contrôle, le nombre de fissions s'emballe.",
         eq=r"$1 \rightarrow 2 \rightarrow 4 \rightarrow 8 \rightarrow \ldots$",
         action=lambda: regler(b=0.0), cible=lambda: (ax_e, 3, 30), duree=12),
    dict(titre="3. Contrôler la réaction",
         texte="Dans un réacteur, des barres de contrôle absorbent une partie des neutrons. Plus elles sont "
               "enfoncées, moins il y a de fissions : on les règle pour que la réaction se maintienne sans s'emballer.",
         eq=r"$\mathrm{1\ fission} \rightarrow \mathrm{1\ fission}$",
         action=lambda: regler(b=0.6), cible=lambda: (ax, 5.0, 6.5), duree=13),
    dict(titre="4. Le défaut de masse",
         texte="Les produits de la fission sont un peu plus légers que les réactifs : une partie de la masse a "
               "disparu.",
         eq=r"$\Delta m = 0{,}1982\ \mathrm{u} = 3{,}29 \times 10^{-28}\ \mathrm{kg}$",
         cible=lambda: (ax_i, 0.5, 0.47, 'axes'), duree=13),
    dict(titre="5. L'équivalence masse-énergie",
         texte="Cette masse disparue est convertie en énergie selon la relation d'Einstein. Comme c² est immense, une "
               "masse infime libère une énergie considérable.",
         eq=r"$\Delta E = \Delta m\,c^2 = 2{,}96 \times 10^{-11}\ \mathrm{J} \approx 185\ \mathrm{MeV}$",
         cible=lambda: (ax_i, 0.5, 0.32, 'axes'), duree=14),
    dict(titre="6. La fusion",
         texte="Deux noyaux légers d'hydrogène, le deutérium et le tritium, s'assemblent en un noyau d'hélium et "
               "libèrent un neutron. C'est la réaction qui fait briller les étoiles.",
         eq=r"$\mathrm{^2_1H +\ ^3_1H \rightarrow\ ^4_2He +\ ^1_0n}$",
         action=lambda: regler(fis=False), cible=lambda: (ax, 5.0, 3.5), duree=13),
    dict(titre="7. Une température extrême",
         texte="Les noyaux, chargés positivement, se repoussent. À trop basse température, ils ne s'approchent pas "
               "assez : les fusions deviennent très rares.",
         eq=r"$T \approx 10^8\ \mathrm{K}\ \mathrm{nécessaire}$",
         action=lambda: regler(fis=False, T=30), cible=lambda: (ax_e, 10, 5), duree=12),
    dict(titre="8. L'énergie de fusion",
         texte="Chaque fusion libère 17,6 MeV : moins qu'une fission, mais rapporté à la masse de combustible, la "
               "fusion est environ quatre fois plus énergétique.",
         eq=r"$\Delta m = 0{,}0189\ \mathrm{u} \Rightarrow \Delta E = 17{,}6\ \mathrm{MeV}$",
         action=lambda: regler(fis=False, T=200), cible=lambda: (ax_i, 0.5, 0.32, 'axes'), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Comment reconnaître une fission d'une fusion à partir de l'équation ?
# 2. Retirez les barres de contrôle : que devient la réaction en chaîne ?
# 3. Calculez le défaut de masse de la fusion D-T, puis l'énergie libérée.
# 4. Pourquoi la fusion nécessite-t-elle une température si élevée ?
