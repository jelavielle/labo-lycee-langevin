# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Dissolution d'un solide ionique dans l'eau
# Niveau : Première spécialité (Chap. 13 : cohésion et solubilité)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Cohésion d'un solide ionique : interactions électrostatiques entre ions
# de signes opposés (cristal). L'eau est un solvant POLAIRE (O porte δ−,
# H porte δ+). La dissolution se fait en trois étapes :
#   1. dissociation : les molécules d'eau arrachent les ions du cristal ;
#   2. solvatation : chaque ion s'entoure de molécules d'eau orientées
#      (O vers les cations, H vers les anions) ;
#   3. dispersion : les ions solvatés se répartissent dans la solution.
# Équation de dissolution (ex.) :  CaCl₂(s) → Ca²⁺(aq) + 2 Cl⁻(aq)
# Concentrations : [Ca²⁺] = C  et  [Cl⁻] = 2 C
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

SELS = {   # (cation, anion, nb d'anions par cation, couleur cation, couleur anion, équation)
    'chlorure de sodium NaCl': ('Na⁺', 'Cl⁻', 1, '#9b59b6', '#2ecc71',
                                r"$\mathrm{NaCl(s) \rightarrow Na^+(aq) + Cl^-(aq)}$"),
    'chlorure de calcium CaCl₂': ('Ca²⁺', 'Cl⁻', 2, '#e67e22', '#2ecc71',
                                  r"$\mathrm{CaCl_2(s) \rightarrow Ca^{2+}(aq) + 2\,Cl^-(aq)}$"),
    'fluorure de potassium KF': ('K⁺', 'F⁻', 1, '#c0392b', '#f1c40f',
                                 r"$\mathrm{KF(s) \rightarrow K^+(aq) + F^-(aq)}$"),
}
L, H_ = 14.0, 9.0
N_EAU = 70
rng = np.random.default_rng(4)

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
titre = fig.suptitle("Dissolution d'un solide ionique dans l'eau", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax = fig.add_axes([0.02, 0.22, 0.60, 0.70])
ax_i = fig.add_axes([0.65, 0.05, 0.34, 0.87])
ax.set_facecolor('#0b1a2a'); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_edgecolor('#566573')
ax.set_xlim(0, L); ax.set_ylim(0, H_); ax.set_aspect('equal')
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
eau_O, = ax.plot([], [], 'o', color='#e74c3c', ms=7, ls='none', zorder=3)
eau_H, = ax.plot([], [], 'o', color='#ecf0f1', ms=4, ls='none', zorder=3)
cat, = ax.plot([], [], 'o', ms=17, mec='white', mew=1, ls='none', zorder=4)
ani, = ax.plot([], [], 'o', ms=21, mec='white', mew=1, ls='none', zorder=4)
anim.ajouter(eau_O, eau_H, cat, ani)
c, c_i = Calque(anim, ax), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.02, 0.04, 0.18, 0.14]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(SELS), active=1, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
a1 = fig.add_axes([0.30, 0.13, 0.22, 0.022]); a1.set_facecolor('#0d0d20')
sl_c = Slider(a1, 'C apportée (mol/L)', 0.01, 1.0, valinit=0.10, valstep=0.01, color='#3498db')
sl_c.label.set_color('white'); sl_c.valtext.set_color('white'); sl_c.label.set_fontsize(9)
anim.curseur(sl_c)
axb = fig.add_axes([0.30, 0.04, 0.10, 0.05])
btn = sans_blit(Button, axb, 'Recommencer', color='#1f4e79', hovercolor='#1f4e79')
btn.label.set_color('white')

etat = {}

def recommencer(event=None):
    nom = etat.get('nom', list(SELS)[1])
    k = SELS[nom][2]
    ions = []
    # cristal : grille de cations et d'anions alternés
    X0, Y0 = 5.0, 2.6
    nx, ny = 6, 6
    for i in range(nx):
        for j in range(ny):
            if k == 1:
                typ = 'c' if (i + j) % 2 == 0 else 'a'          # 1 cation pour 1 anion
            else:
                typ = 'c' if (i + j) % 3 == 0 else 'a'          # 1 cation pour 2 anions
            ions.append(dict(typ=typ, p=np.array([X0 + i * 0.62, Y0 + j * 0.62]), libre=False, t0=0.0))
    etat.update(nom=nom, ions=ions, t=0.0,
                eau=rng.uniform([0.4, 0.4], [L - 0.4, H_ - 0.4], (N_EAU, 2)), ang=rng.uniform(0, 6.3, N_EAU))

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    etat['t'] += dt
    t = etat['t']
    ions = etat['ions']
    # 1. dissociation : un ion en bordure du cristal se détache de temps en temps
    if t > 1.5 and rng.random() < dt * 1.4:
        lies = [ion for ion in ions if not ion['libre']]
        if lies:
            P = np.array([ion['p'] for ion in lies])
            ctr = P.mean(0)
            d = np.linalg.norm(P - ctr, axis=1)
            ion = lies[int(np.argmax(d + rng.uniform(0, 0.3, len(d))))]
            ion['libre'] = True
            ion['t0'] = t
            ion['v'] = (ion['p'] - ctr) / (np.linalg.norm(ion['p'] - ctr) + 1e-9) * 2.2
    # 3. dispersion : marche au hasard des ions libres
    for ion in ions:
        if ion['libre']:
            ion['v'] = ion['v'] * 0.99 + rng.normal(0, 1.2, 2) * dt * 3
            ion['p'] = ion['p'] + ion['v'] * dt
            ion['p'] = np.clip(ion['p'], [0.6, 0.6], [L - 0.6, H_ - 0.6])
    # molécules d'eau libres
    e = etat['eau']
    e += rng.normal(0, 0.8 * np.sqrt(dt), e.shape)
    np.clip(e, [0.3, 0.3], [L - 0.3, H_ - 0.3], out=e)
    etat['ang'] += rng.normal(0, 2 * np.sqrt(dt), N_EAU)
    # 2. solvatation : chaque ion libre porte 4 molécules d'eau orientées
    Ox, Oy, Hx, Hy = list(e[:, 0]), list(e[:, 1]), [], []
    for k_ in range(N_EAU):
        a = etat['ang'][k_]
        for da in (-0.9, 0.9):
            Hx.append(e[k_, 0] + 0.22 * np.cos(a + da)); Hy.append(e[k_, 1] + 0.22 * np.sin(a + da))
    for ion in ions:
        if ion['libre']:
            nb = min(4, int((t - ion['t0']) / 0.3) + 1)
            for j in range(nb):
                a = j * np.pi / 2 + 0.3 * t
                d = 0.55 if ion['typ'] == 'c' else 0.62
                ox, oy = ion['p'][0] + d * np.cos(a), ion['p'][1] + d * np.sin(a)
                Ox.append(ox); Oy.append(oy)
                # cation : O vers l'ion, H à l'extérieur ; anion : un H vers l'ion
                base = a if ion['typ'] == 'c' else a + np.pi
                for da in (-0.9, 0.9):
                    Hx.append(ox + 0.22 * np.cos(base + da)); Hy.append(oy + 0.22 * np.sin(base + da))
    eau_O.set_data(Ox, Oy)
    eau_H.set_data(Hx, Hy)
    sel = SELS[etat['nom']]
    cat.set_color(sel[3]); cat.set_markeredgecolor('white')
    ani.set_color(sel[4]); ani.set_markeredgecolor('white')
    C_ = np.array([ion['p'] for ion in ions if ion['typ'] == 'c'])
    A_ = np.array([ion['p'] for ion in ions if ion['typ'] == 'a'])
    cat.set_data(C_[:, 0], C_[:, 1])
    ani.set_data(A_[:, 0], A_[:, 1])

    nlib = sum(ion['libre'] for ion in ions)
    c.debut()
    c.texte(0.3, H_ - 0.2, f"cation {sel[0]}   anion {sel[1]}   eau : O (rouge, δ−) et H (blanc, δ+)", color='#ddd',
            fontsize=9.5, va='top')
    phase = ("1. DISSOCIATION : l'eau arrache les ions du cristal" if nlib < 6 else
             "2. SOLVATATION : chaque ion s'entoure de molécules d'eau" if nlib < 20 else
             "3. DISPERSION : les ions solvatés se répartissent")
    c.texte(L / 2, 0.3, phase, color='#f1c40f', fontsize=11, ha='center', fontweight='bold')
    c.fin()

    # --- Panneau
    k = sel[2]
    C = sl_c.val
    c_i.debut()
    T = ax_i.transAxes
    lignes = [
        ("Cohésion du solide ionique", '#f1c40f', 11, 'bold', False),
        ("Les ions de signes opposés s'attirent (interaction", '#ccc', 9.5, 'normal', False),
        ("électrostatique) : le cristal est électriquement neutre.", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("L'eau, solvant polaire", '#f1c40f', 11, 'bold', False),
        ("O porte δ− : il est attiré par les cations ;", '#ccc', 9.5, 'normal', False),
        ("H porte δ+ : ils sont attirés par les anions.", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Équation de dissolution", '#f1c40f', 11, 'bold', False),
        (sel[5], 'white', 13, 'normal', True),
        ("", None, 0, '', False),
        (f"Concentration apportée C = {fmt(C)} mol/L", '#3498db', 10.5, 'bold', False),
        (f"[{sel[0]}] = C = {fmt(C)} mol/L", 'white', 11, 'normal', False),
        (f"[{sel[1]}] = {k if k > 1 else ''}C = {fmt(k * C)} mol/L", 'white', 11, 'normal', False),
        ("", None, 0, '', False),
        ("La solution reste électriquement neutre :", '#aaa', 9.5, 'normal', False),
        ("autant de charges + que de charges −.", '#aaa', 9.5, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.085 if maths else 0.046
    c_i.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_sel(label):
    etat['nom'] = label
    recommencer()

radio.on_clicked(on_sel)
btn.on_clicked(recommencer)

# ============================================================
# LANCEMENT
# ============================================================

recommencer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(SELS)

def regler(k=1, C=0.10):
    radio.set_active(k)
    if sl_c.val != C:
        sl_c.set_val(C)

ETAPES = [
    dict(titre="1. Un solide ionique",
         texte="Le chlorure de calcium est un empilement régulier d'ions Ca²⁺ et Cl⁻. Sa cohésion est assurée par "
               "l'attraction électrostatique entre ions de signes opposés.",
         eq=r"$\mathrm{CaCl_2(s)} : \mathrm{1\ ion\ Ca^{2+}\ pour\ 2\ ions\ Cl^-}$",
         action=lambda: regler(), cible=lambda: (ax, 6.5, 4.2), duree=12),
    dict(titre="2. L'eau, un solvant polaire",
         texte="Dans la molécule d'eau, l'oxygène (rouge) porte une charge partielle δ− et les hydrogènes (blancs) "
               "une charge partielle δ+.",
         eq=r"$\mathrm{H^{\delta+}{-}O^{\delta-}{-}H^{\delta+}}$",
         cible=lambda: (ax, 1.5, 7.0), duree=11),
    dict(titre="3. La dissociation",
         texte="Les molécules d'eau attirent les ions situés en bordure du cristal et les arrachent un à un.",
         eq=r"$\mathrm{étape\ 1} : \mathrm{dissociation}$",
         cible=lambda: (ax, 6.5, 4.2), duree=12),
    dict(titre="4. La solvatation",
         texte="Chaque ion libéré s'entoure de molécules d'eau : leur oxygène se tourne vers les cations, leurs "
               "hydrogènes vers les anions. Les ions sont dits hydratés (aq).",
         eq=r"$\mathrm{étape\ 2} : \mathrm{solvatation}$",
         cible=lambda: (ax_i, 0.4, 0.78, 'axes'), duree=12),
    dict(titre="5. La dispersion",
         texte="Les ions solvatés se répartissent dans toute la solution.",
         eq=r"$\mathrm{étape\ 3} : \mathrm{dispersion}$",
         cible=lambda: (ax, 2.0, 2.0), duree=11),
    dict(titre="6. L'équation de dissolution",
         texte="On l'écrit en conservant les éléments et les charges : un CaCl₂ solide donne un ion Ca²⁺ et deux ions "
               "Cl⁻ en solution.",
         eq=r"$\mathrm{CaCl_2(s) \rightarrow Ca^{2+}(aq) + 2\,Cl^-(aq)}$",
         cible=lambda: (ax_i, 0.4, 0.5, 'axes'), duree=11),
    dict(titre="7. Concentrations des ions",
         texte="Avec une concentration apportée C = 0,10 mol/L, il y a deux fois plus d'ions chlorure que d'ions "
               "calcium.",
         eq=r"$[\mathrm{Ca^{2+}}] = C = 0{,}10\ \mathrm{mol/L} \qquad [\mathrm{Cl^-}] = 2C = 0{,}20\ \mathrm{mol/L}$",
         cible=lambda: (ax_i, 0.4, 0.3, 'axes'), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Comment les molécules d'eau s'orientent-elles autour d'un cation ?
#    autour d'un anion ?
# 2. Écrivez l'équation de dissolution de CaCl₂. Que vaut [Cl⁻] ?
# 3. Pourquoi un solvant apolaire (cyclohexane) ne dissout-il pas le sel ?
