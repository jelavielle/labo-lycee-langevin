# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : La mole — déterminer une quantité de matière
# Niveau : Première spécialité (Chap. 1 : la mole)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Une mole = un paquet de N_A = 6,02 × 10²³ entités :   n = N / N_A
#   - solide (masse m)        :  n = m / M
#   - liquide (volume V)      :  n = ρ × V / M
#   - gaz (volume V)          :  n = V / V_m   (V_m = 24,0 L/mol à 20 °C)
# En dissolvant cette quantité dans une fiole de volume V_sol :
#       C = n / V_sol (mol/L)      C_m = C × M (g/L)
# Les « sacs » dessinés représentent la quantité de matière : un sac
# entier = 0,1 mol, soit 6,02 × 10²² entités.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

N_A = 6.02e23
V_M = 24.0
ESPECES = {
    'solide': [('sel NaCl', 58.5), ('sucre C₁₂H₂₂O₁₁', 342.0), ('fer Fe', 55.8), ('sulfate de cuivre CuSO₄', 159.6)],
    'liquide': [('eau H₂O', 18.0, 1.00), ('éthanol C₂H₆O', 46.0, 0.78), ('cyclohexane C₆H₁₂', 84.0, 0.78)],
    'gaz': [('butane C₄H₁₀', 58.0), ('dioxygène O₂', 32.0), ('dioxyde de carbone CO₂', 44.0)],
}
SAC = 0.1                         # mol par sac

def fmt(v, n=2):
    return f"{v:.{n}f}".replace('.', ',')

def sci(v):
    if v <= 0:
        return '0'
    e = int(np.floor(np.log10(v)))
    return f"{v / 10**e:.2f}".replace('.', ',') + r" \times 10^{%d}" % e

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
titre = fig.suptitle("La mole : déterminer une quantité de matière", fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_m = fig.add_axes([0.02, 0.30, 0.30, 0.62])
ax_s = fig.add_axes([0.34, 0.30, 0.30, 0.62])
ax_i = fig.add_axes([0.67, 0.05, 0.32, 0.87])
for ax, t in ((ax_m, "La mesure"), (ax_s, "La quantité de matière (1 sac = 0,1 mol)")):
    ax.set_facecolor('#0d0d20'); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_title(t, fontsize=10.5, color='white', pad=4)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
c_m, c_s, c_i = Calque(anim, ax_m), Calque(anim, ax_s), Calque(anim, ax_i)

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

radio_e = radio_([0.02, 0.04, 0.08, 0.17], ['solide', 'liquide', 'gaz'], 0, 'état')
ax_r2 = fig.add_axes([0.11, 0.04, 0.17, 0.17]); ax_r2.set_facecolor('#0d0d20')
for sp in ax_r2.spines.values(): sp.set_edgecolor('#333')
ax_r2.set_title('espèce', fontsize=8.5, color='white', pad=2)
radios_esp = {}
for etat_ in ESPECES:
    r = sans_blit(RadioButtons, ax_r2, [e[0] for e in ESPECES[etat_]], active=0, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(8.5)
    radios_esp[etat_] = r
a1 = fig.add_axes([0.37, 0.16, 0.22, 0.022]); a1.set_facecolor('#0d0d20')
sl_q = Slider(a1, 'quantité mesurée', 0.05, 1.0, valinit=0.4, valstep=0.01, color='#f1c40f')
a2 = fig.add_axes([0.37, 0.11, 0.22, 0.022]); a2.set_facecolor('#0d0d20')
sl_v = Slider(a2, 'fiole V_sol (mL)', 50, 1000, valinit=500, valstep=50, color='#3498db')
for s in (sl_q, sl_v):
    s.label.set_color('white'); s.valtext.set_visible(False); s.label.set_fontsize(9)
    anim.curseur(s)
etiq = [fig.text(0.595, y, '', color='white', fontsize=9, va='center') for y in (0.171, 0.121)]
for t_ in etiq:
    anim.ajouter(t_, lent=True)

etat = {'etat': 'solide', 'esp': 0}

def montrer_radios():
    for e, r in radios_esp.items():
        vis = e == etat['etat']
        for art in r.labels:
            art.set_visible(vis)
        for art in getattr(r, '_buttons', None) and [r._buttons] or []:
            art.set_visible(vis)
        for art in getattr(r, 'circles', []):
            art.set_visible(vis)
    fig.canvas.draw_idle()

def grandeurs():
    e = etat['etat']
    sp = ESPECES[e][etat['esp']]
    q = sl_q.val
    if e == 'solide':
        m = q * 100                  # 5 à 100 g
        n = m / sp[1]
        return sp, dict(m=m), n
    if e == 'liquide':
        V = q * 250                  # 12,5 à 250 mL
        n = sp[2] * V / sp[1]
        return sp, dict(V=V), n
    V = q * 10                       # 0,5 à 10 L
    return sp, dict(V=V), V / V_M

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    sp, mes, n = grandeurs()
    e = etat['etat']
    c = c_m
    c.debut()
    if e == 'solide':
        h = 0.4 + 2.5 * mes['m'] / 100
        c.polygone([[3.0, 3.4], [7.0, 3.4], [5.0 + 1.6, 3.4 + h], [5.0 - 1.6, 3.4 + h]], facecolor='#ecf0f1',
                   edgecolor='#bbb', alpha=0.9)
        c.rectangle(1.5, 1.5, 7, 1.6, facecolor='#566573', edgecolor='#aab7b8', lw=1.5)
        c.ligne([2.0, 8.0], [3.3, 3.3], color='#d5dbdb', lw=6)
        c.rectangle(3.3, 1.75, 3.4, 1.0, facecolor='#0b3d2e', edgecolor='#1e8449')
        c.texte(5.0, 2.25, f"{fmt(mes['m'], 1)} g", color='#2ecc71', fontsize=16, ha='center', va='center',
                family='monospace', fontweight='bold')
        c.texte(5.0, 0.9, 'balance', color='#aaa', fontsize=9, ha='center')
    elif e == 'liquide':
        c.ligne([4.0, 4.0, 6.0, 6.0], [9.0, 1.2, 1.2, 9.0], color='#d5dbdb', lw=2)
        yv = 1.2 + 7.5 * mes['V'] / 250
        c.rectangle(4.05, 1.22, 1.9, yv - 1.22, facecolor='#5dade2', alpha=0.5)
        for k in range(0, 251, 50):
            y = 1.2 + 7.5 * k / 250
            c.ligne([5.6, 6.0], [y, y], color='#d5dbdb', lw=1)
            c.texte(6.15, y, f"{k}", color='#aaa', fontsize=8, va='center')
        c.texte(5.0, 0.6, f"éprouvette : V = {fmt(mes['V'], 0)} mL", color='#5dade2', fontsize=10, ha='center')
    else:
        L = 1.0 + 6.5 * mes['V'] / 10
        c.rectangle(1.0, 4.0, 7.8, 2.0, facecolor='none', edgecolor='#d5dbdb', lw=2)
        c.rectangle(1.05, 4.05, L, 1.9, facecolor='#d6eaf8', alpha=0.25)
        c.rectangle(1.0 + L, 4.0, 0.25, 2.0, facecolor='#aab7b8')
        c.ligne([1.25 + L, 9.5], [5.0, 5.0], color='#aab7b8', lw=4)
        rng = np.random.default_rng(1)
        k = int(30 * mes['V'] / 10) + 3
        c.ligne(1.2 + rng.random(k) * (L - 0.3), 4.2 + rng.random(k) * 1.6, 'o', color='#85c1e9', ms=4)
        c.texte(5.0, 3.2, f"seringue : V = {fmt(mes['V'], 2)} L", color='#85c1e9', fontsize=10, ha='center')
        c.texte(5.0, 2.5, "à 20 °C : V_m = 24,0 L/mol", color='#aaa', fontsize=9, ha='center')
    c.texte(5.0, 9.6, sp[0], color='#f1c40f', fontsize=11, ha='center', va='top', fontweight='bold')
    c.fin()

    # --- Sacs de 0,1 mol
    c = c_s
    c.debut()
    nb = n / SAC
    for k in range(int(np.ceil(nb))):
        if k >= 60:
            break
        frac = min(1.0, nb - k)
        x, y = 0.8 + (k % 6) * 1.5, 8.6 - (k // 6) * 0.85
        c.rectangle(x - 0.5, y - 0.3, 1.0, 0.6, facecolor='none', edgecolor='#e67e22', lw=1)
        c.rectangle(x - 0.5, y - 0.3, 1.0 * frac, 0.6, facecolor='#e67e22', alpha=0.8)
    if nb > 60:
        c.texte(5, 0.4, "(+ d'autres sacs…)", color='#aaa', fontsize=9, ha='center')
    c.fin()
    etiq[0].set_text(f"{fmt(mes['m'], 1)} g" if e == 'solide' else (f"{fmt(mes['V'], 0)} mL" if e == 'liquide'
                                                                   else f"{fmt(mes['V'], 2)} L"))
    etiq[1].set_text(f"{int(sl_v.val)} mL")

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    M = sp[1]
    if e == 'solide':
        calc = r"$n = \dfrac{m}{M} = \dfrac{%s}{%s} = %s\ \mathrm{mol}$" % (fmt(mes['m'], 1), fmt(M, 1), fmt(n, 3))
    elif e == 'liquide':
        calc = r"$n = \dfrac{\rho \times V}{M} = \dfrac{%s \times %s}{%s} = %s\ \mathrm{mol}$" % (
            fmt(sp[2]), fmt(mes['V'], 0), fmt(M, 1), fmt(n, 3))
    else:
        calc = r"$n = \dfrac{V}{V_m} = \dfrac{%s}{24{,}0} = %s\ \mathrm{mol}$" % (fmt(mes['V'], 2), fmt(n, 3))
    Vs = sl_v.val / 1000
    C = n / Vs
    lignes = [
        ("Quantité de matière", '#f1c40f', 11, 'bold', False),
        (f"masse molaire M = {fmt(M, 1)} g/mol", 'white', 10, 'normal', False),
        (calc, 'white', 13, 'normal', True),
        (r"$N = n \times N_A = %s\ \mathrm{entités}$" % sci(n * N_A), 'white', 13, 'normal', True),
        ("", None, 0, '', False),
        ("Préparer une solution par dissolution", '#3498db', 11, 'bold', False),
        (f"(solide ou liquide dissous dans {int(sl_v.val)} mL de solution)" if e != 'gaz' else
         "(gaz dissous : en pratique, sa solubilité est limitée)", '#aaa', 9, 'normal', False),
        (r"$C = \dfrac{n}{V_{sol}} = \dfrac{%s}{%s} = %s\ \mathrm{mol/L}$" % (fmt(n, 3), fmt(Vs, 3), fmt(C, 3)),
         'white', 13, 'normal', True),
        (r"$C_m = C \times M = %s\ \mathrm{g/L}$" % fmt(C * M, 1), 'white', 13, 'normal', True),
        ("", None, 0, '', False),
        ("Une mole = un paquet de 6,02 × 10²³ entités.", '#aaa', 9.5, 'normal', False),
        ("Attention aux unités : ρ en g/mL avec V en mL ;", '#aaa', 9.5, 'normal', False),
        ("V (gaz) en L avec V_m en L/mol.", '#aaa', 9.5, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.1 if maths else 0.05
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_etat(label):
    etat['etat'] = label
    etat['esp'] = 0
    radios_esp[label].set_active(0)
    montrer_radios()
    anim.tout_redessiner()

def on_esp_factory(e):
    def f(label):
        if etat['etat'] == e:
            etat['esp'] = [x[0] for x in ESPECES[e]].index(label)
    return f

radio_e.on_clicked(on_etat)
for e, r in radios_esp.items():
    r.on_clicked(on_esp_factory(e))

# ============================================================
# LANCEMENT
# ============================================================

montrer_radios()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(e='solide', esp=0, q=0.4, v=500):
    radio_e.set_active(['solide', 'liquide', 'gaz'].index(e))
    radios_esp[e].set_active(esp)
    for s, val in ((sl_q, q), (sl_v, v)):
        if s.val != val:
            s.set_val(val)

ETAPES = [
    dict(titre="1. Compter les entités par paquets",
         texte="Les entités chimiques (atomes, molécules, ions) sont innombrables : on les compte par paquets de "
               "N_A = 6,02 × 10²³ entités. Un paquet s'appelle une mole.",
         eq=r"$n = \dfrac{N}{N_A} \qquad N_A = 6{,}02 \times 10^{23}\ \mathrm{mol^{-1}}$",
         action=lambda: regler(), cible=lambda: (ax_i, 0.4, 0.75, 'axes'), duree=12),
    dict(titre="2. La masse molaire",
         texte="La masse molaire M est la masse d'une mole d'entités. Pour le sel NaCl : M = 23,0 + 35,5 = 58,5 g/mol.",
         eq=r"$M(\mathrm{NaCl}) = M(\mathrm{Na}) + M(\mathrm{Cl}) = 58{,}5\ \mathrm{g/mol}$",
         cible=lambda: (ax_i, 0.3, 0.92, 'axes'), duree=11),
    dict(titre="3. À partir d'une masse",
         texte="On pèse 40 g de sel. La quantité de matière est le nombre de « paquets de 58,5 g » : 0,68 mol, soit "
               "près de 7 sacs de 0,1 mol.",
         eq=r"$n = \dfrac{m}{M} = \dfrac{40}{58{,}5} = 0{,}68\ \mathrm{mol}$",
         cible=lambda: (ax_m, 5.0, 2.25), duree=12),
    dict(titre="4. À partir d'un volume de liquide",
         texte="Pour un liquide, on mesure un volume à l'éprouvette et on utilise sa masse volumique : m = ρ × V.",
         eq=r"$n = \dfrac{\rho \times V}{M} = \dfrac{0{,}78 \times 100}{46{,}0} = 1{,}7\ \mathrm{mol}$",
         action=lambda: regler('liquide', 1, 0.4), cible=lambda: (ax_m, 5.0, 4.0), duree=13),
    dict(titre="5. À partir d'un volume de gaz",
         texte="À température et pression données, une mole de n'importe quel gaz occupe le même volume : le volume "
               "molaire V_m (24,0 L/mol à 20 °C).",
         eq=r"$n = \dfrac{V}{V_m} = \dfrac{4{,}0}{24{,}0} = 0{,}17\ \mathrm{mol}$",
         action=lambda: regler('gaz', 0, 0.4), cible=lambda: (ax_m, 3.0, 5.0), duree=13),
    dict(titre="6. Le nombre d'entités",
         texte="Inversement, on retrouve le nombre d'entités à partir de la quantité de matière.",
         eq=r"$N = n \times N_A$",
         cible=lambda: (ax_i, 0.4, 0.72, 'axes'), duree=10),
    dict(titre="7. La concentration en quantité de matière",
         texte="On dissout 0,10 mol de sucre (34,2 g) dans une fiole de 500 mL : la concentration est de 0,20 mol/L.",
         eq=r"$C = \dfrac{n}{V_{sol}} = \dfrac{0{,}10}{0{,}500} = 0{,}20\ \mathrm{mol/L}$",
         action=lambda: regler('solide', 1, 0.342, 500), cible=lambda: (ax_i, 0.4, 0.45, 'axes'), duree=13),
    dict(titre="8. Concentration en masse",
         texte="La concentration en masse s'en déduit avec la masse molaire.",
         eq=r"$C_m = C \times M = 0{,}20 \times 342 = 68{,}4\ \mathrm{g/L}$",
         cible=lambda: (ax_i, 0.4, 0.35, 'axes'), duree=11),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Quelle masse de sel faut-il peser pour avoir 0,50 mol ?
# 2. 200 mL d'éthanol : combien de moles ? (ρ = 0,78 g/mL)
# 3. Quel volume occupe 1,0 mol de n'importe quel gaz à 20 °C ?
# 4. Préparez 500 mL d'une solution de sucre à 0,10 mol/L : quelle masse
#    de sucre faut-il dissoudre ?
