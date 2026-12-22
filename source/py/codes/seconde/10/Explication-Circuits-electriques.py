# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Circuits électriques — série, dérivation, loi d'Ohm, capteur
# Niveau : Seconde (C10 : électricité)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
#   Loi des nœuds : Σ I entrant = Σ I sortant
#   Loi des mailles : la somme des tensions dans une maille est nulle
#   (en série : U_G = U₁ + U₂ ; en dérivation : U_G = U₁ = U₂)
#   Loi d'Ohm pour un conducteur ohmique : U = R × I
#   Capteur : une thermistance (CTN) voit sa résistance diminuer quand la
#   température augmente ; on la « lit » avec un ohmmètre ou une tension.
# Les points jaunes représentent le courant (sens conventionnel : du + au −
# à l'extérieur du générateur) ; leur vitesse est proportionnelle à I.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

MODES = ['Montage en série', 'Montage en dérivation', 'Capteur : thermistance']
C_I, C_U = '#f1c40f', '#00d2ff'

def r_ctn(T):
    """Résistance d'une thermistance CTN (Ω) à la température T (°C)."""
    return 1000 * np.exp(3900 * (1 / (T + 273.15) - 1 / 298.15))

def fmt(v, n=2):
    return f"{v:.{n}f}".replace('.', ',')

def ifmt(i):
    return (f"{i * 1e3:.3g} mA" if abs(i) < 1 else f"{i:.3g} A").replace('.', ',')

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

ax_c = fig.add_axes([0.02, 0.24, 0.58, 0.68])
ax_g = fig.add_axes([0.66, 0.58, 0.32, 0.32])
ax_i = fig.add_axes([0.64, 0.05, 0.35, 0.45])
ax_c.set_facecolor('#0d0d20'); ax_c.set_xticks([]); ax_c.set_yticks([])
ax_c.set_xlim(0, 14); ax_c.set_ylim(0, 10)
for sp in ax_c.spines.values(): sp.set_edgecolor('#333')
ax_g.set_facecolor('#080818')
ax_g.tick_params(colors='#aaa', labelsize=8)
ax_g.grid(True, alpha=0.15, color='#444')
for sp in ax_g.spines.values(): sp.set_edgecolor('#333')
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
courbe, = ax_g.plot([], [], color='#e67e22', lw=2)
pt, = ax_g.plot([], [], 'o', color='white', ms=8, mec=C_I, mew=2)
anim.ajouter(courbe, pt)
c_c, c_g, c_i = Calque(anim, ax_c), Calque(anim, ax_g), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.02, 0.03, 0.16, 0.15]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, MODES, active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

def curseur(rect, nom, a, b, v0, pas, col='#bbb'):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)
    return s

sl_E = curseur([0.27, 0.16, 0.22, 0.022], 'générateur U_G (V)', 0, 12, 6, 0.5, '#e67e22')
sl_R1 = curseur([0.27, 0.12, 0.22, 0.022], 'R₁ (Ω)', 10, 500, 100, 10)
sl_R2 = curseur([0.27, 0.08, 0.22, 0.022], 'R₂ (Ω)', 10, 500, 220, 10)
sl_T = curseur([0.27, 0.04, 0.22, 0.022], 'température (°C)', 0, 80, 20, 1, '#e74c3c')

etat = {'mode': MODES[0], 's': [0.0, 0.0, 0.0]}

def le_long(ch, s):
    seg = np.diff(ch, axis=0); L = np.hypot(seg[:, 0], seg[:, 1]); d = (s % 1.0) * L.sum()
    for k in range(len(L)):
        if d <= L[k]:
            return ch[k] + seg[k] * d / L[k]
        d -= L[k]
    return ch[-1]

def resistance(c, x, y, horiz, txt, col='#bdc3c7'):
    if horiz:
        c.rectangle(x - 0.8, y - 0.28, 1.6, 0.56, facecolor='#0d0d20', edgecolor=col, lw=2, zorder=4)
        c.texte(x, y + 0.5, txt, color=col, fontsize=9.5, ha='center', fontweight='bold', zorder=5)
    else:
        c.rectangle(x - 0.28, y - 0.8, 0.56, 1.6, facecolor='#0d0d20', edgecolor=col, lw=2, zorder=4)
        c.texte(x + 0.5, y, txt, color=col, fontsize=9.5, va='center', fontweight='bold', zorder=5)

def appareil(c, x, y, lettre, val, col):
    c.rectangle(x - 0.42, y - 0.42, 0.84, 0.84, facecolor='#0d0d20', zorder=5)   # masque le fil
    c.ligne([x], [y], 'o', color=col, mfc='none', ms=24, mec=col, mew=2, zorder=6)
    c.texte(x, y, lettre, color=col, fontsize=11, ha='center', va='center', fontweight='bold', zorder=7)
    c.texte(x, y - 0.65, val, color=col, fontsize=9, ha='center', va='top', fontweight='bold', zorder=7)

def courants(c, chemins):
    for ch, s, n in chemins:
        pts = np.array([le_long(ch, s + j / n) for j in range(n)])
        c.ligne(pts[:, 0], pts[:, 1], 'o', color=C_I, ms=5, zorder=5)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    mode = etat['mode']
    E, R1, R2 = sl_E.val, sl_R1.val, sl_R2.val
    if mode == MODES[2]:
        R2 = r_ctn(sl_T.val)
    c = c_c
    c.debut()
    # générateur
    c.ligne([2, 2], [3.8, 6.2], color='#ddd', lw=1.6)
    c.rectangle(1.4, 4.4, 1.2, 1.2, facecolor='#0d0d20', edgecolor='#e67e22', lw=2, zorder=4)
    c.texte(2.0, 5.0, 'G', color='#e67e22', fontsize=12, ha='center', va='center', fontweight='bold', zorder=5)
    c.texte(1.2, 5.75, '+', color='#e74c3c', fontsize=13, ha='right', fontweight='bold')
    c.texte(1.2, 4.0, '−', color='#3498db', fontsize=13, ha='right', fontweight='bold')
    if mode in (MODES[0], MODES[2]):
        I = E / (R1 + R2)
        U1, U2 = R1 * I, R2 * I
        ch = np.array([[2, 6.2], [2, 8.5], [12, 8.5], [12, 1.5], [2, 1.5], [2, 3.8]])
        c.ligne(ch[:, 0], ch[:, 1], color='#ddd', lw=1.6, zorder=2)
        resistance(c, 6, 8.5, True, f"R₁ = {R1:.0f} Ω")
        resistance(c, 12, 5.0, False, ("CTN : " if mode == MODES[2] else "R₂ = ") + f"{R2:.0f} Ω",
                   '#e74c3c' if mode == MODES[2] else '#bdc3c7')
        appareil(c, 9.5, 8.5, 'A', ifmt(I), C_I)
        appareil(c, 6, 6.6, 'V', f"{fmt(U1)} V", C_U)
        c.ligne([5.0, 5.0, 7.0, 7.0], [8.5, 6.6, 6.6, 8.5], color=C_U, lw=1, ls=':')
        appareil(c, 9.6, 5.0, 'V', f"{fmt(U2)} V", C_U)
        c.ligne([12, 9.6, 9.6], [6.6, 6.6, 5.4], color=C_U, lw=1, ls=':')
        c.ligne([12, 9.6, 9.6], [3.4, 3.4, 4.6], color=C_U, lw=1, ls=':')
        etat['s'][0] += dt * I / 0.05 * 0.25
        courants(c, [(ch, etat['s'][0], 26)])
        c.texte(7.0, 0.6, f"Loi des mailles : U_G = U₁ + U₂   →   {fmt(E)} V = {fmt(U1)} V + {fmt(U2)} V", color='#2ecc71',
                fontsize=10, ha='center')
        Iop, Uop, Rg = I, U1, R1
    else:
        I1, I2 = E / R1, E / R2
        I = I1 + I2
        ch0 = np.array([[2, 6.2], [2, 8.5], [6, 8.5]])
        chA = np.array([[6, 8.5], [10, 8.5], [10, 1.5], [6, 1.5]])
        chB = np.array([[6, 8.5], [6, 1.5]])
        chR = np.array([[6, 1.5], [2, 1.5], [2, 3.8]])
        for ch in (ch0, chA, chB, chR):
            c.ligne(ch[:, 0], ch[:, 1], color='#ddd', lw=1.6, zorder=2)
        resistance(c, 6, 4.2, False, f"R₁ = {R1:.0f} Ω")
        resistance(c, 10, 4.2, False, f"R₂ = {R2:.0f} Ω")
        appareil(c, 4, 8.5, 'A', ifmt(I), C_I)
        appareil(c, 6, 6.6, 'A', ifmt(I1), C_I)
        appareil(c, 10, 6.6, 'A', ifmt(I2), C_I)
        c.ligne([6], [8.5], 'o', color='white', ms=7, zorder=6); c.texte(6.2, 8.9, 'N', color='white', fontsize=10)
        etat['s'][0] += dt * I / 0.05 * 0.25 * 0.5
        etat['s'][1] += dt * I1 / 0.05 * 0.25
        etat['s'][2] += dt * I2 / 0.05 * 0.25 * 0.6
        courants(c, [(ch0, etat['s'][0], 5), (chB, etat['s'][1], 8),
                     (chA, etat['s'][2], 14), (chR, etat['s'][0], 5)])
        c.texte(7.0, 0.6, f"Loi des nœuds en N : I = I₁ + I₂   →   {ifmt(I)} = {ifmt(I1)} + {ifmt(I2)}",
                color='#2ecc71', fontsize=10, ha='center')
        Iop, Uop, Rg = I1, E, R1
    c.fin()

    # --- Graphique
    if mode == MODES[2]:
        T = np.linspace(0, 80, 100)
        courbe.set_data(T, r_ctn(T))
        pt.set_data([sl_T.val], [R2])
    else:
        Imax = 0.15
        Ii = np.linspace(0, Imax, 50)
        courbe.set_data(Ii * 1e3, Rg * Ii)
        pt.set_data([Iop * 1e3], [Uop])

    # --- Panneau
    c = c_i
    c.debut()
    Tr = ax_i.transAxes
    if mode == MODES[0]:
        lignes = [("Montage en série", '#f1c40f', 11, 'bold'),
                  ("Une seule boucle : la même intensité partout.", 'white', 10, 'normal'),
                  (f"I = U_G / (R₁ + R₂) = {fmt(E)} / {R1 + R2:.0f} = {ifmt(I)}", 'white', 10, 'normal'),
                  ("Les tensions s'ajoutent (loi des mailles) :", 'white', 10, 'normal'),
                  (f"U₁ = R₁ × I = {fmt(U1)} V     U₂ = R₂ × I = {fmt(U2)} V", C_U, 10, 'bold'),
                  ("Loi d'Ohm : U = R × I (droite sur le graphique)", '#e67e22', 10, 'bold')]
    elif mode == MODES[1]:
        lignes = [("Montage en dérivation", '#f1c40f', 11, 'bold'),
                  ("Même tension aux bornes des deux branches : U₁ = U₂ = U_G", 'white', 10, 'normal'),
                  (f"I₁ = U_G / R₁ = {ifmt(I1)}      I₂ = U_G / R₂ = {ifmt(I2)}", 'white', 10, 'normal'),
                  ("Les intensités s'ajoutent (loi des nœuds) :", 'white', 10, 'normal'),
                  (f"I = I₁ + I₂ = {ifmt(I)}", C_I, 10, 'bold'),
                  ("La branche de plus faible résistance reçoit le plus de courant.", '#ccc', 9.5, 'normal')]
    else:
        lignes = [("Capteur : thermistance CTN", '#f1c40f', 11, 'bold'),
                  ("Sa résistance diminue quand la température augmente.", 'white', 10, 'normal'),
                  (f"à {sl_T.val:.0f} °C : R_CTN = {R2:.0f} Ω".replace('.', ','), '#e74c3c', 10.5, 'bold'),
                  (f"la tension U₂ = {fmt(U2)} V dépend de la température :", 'white', 10, 'normal'),
                  ("on en déduit T grâce à la courbe d'étalonnage R(T).", 'white', 10, 'normal'),
                  ("Utilisé dans les thermomètres électroniques, les radiateurs…", '#ccc', 9.5, 'normal')]
    y = 0.92
    for txt, col, taille, poids in lignes:
        c.texte(0.04, y, txt, transform=Tr, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.14
    c.fin()
    titre.set_text({MODES[0]: "Circuit en série : lois des mailles et loi d'Ohm",
                    MODES[1]: "Circuit en dérivation : loi des nœuds",
                    MODES[2]: "Un capteur électrique : la thermistance"}[mode])

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_mode(label):
    etat['mode'] = label
    if label == MODES[2]:
        ax_g.set_xlim(0, 80); ax_g.set_ylim(0, 3500)
        ax_g.set_xlabel("T (°C)", fontsize=8.5, color='#aaa', labelpad=1)
        ax_g.set_ylabel("R (Ω)", fontsize=8.5, color='#aaa')
        ax_g.set_title("Courbe d'étalonnage de la CTN", fontsize=9.5, color='white', pad=3)
    else:
        ax_g.set_xlim(0, 150); ax_g.set_ylim(0, 13)
        ax_g.set_xlabel("I (mA)", fontsize=8.5, color='#aaa', labelpad=1)
        ax_g.set_ylabel("U (V)", fontsize=8.5, color='#aaa')
        ax_g.set_title("Caractéristique U = f(I) de R₁", fontsize=9.5, color='white', pad=3)
    anim.tout_redessiner()

radio.on_clicked(on_mode)

# ============================================================
# LANCEMENT
# ============================================================

on_mode(etat['mode'])
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(mode=0, E=6, R1=100, R2=220, T=20):
    radio.set_active(mode)
    for s, v in ((sl_E, E), (sl_R1, R1), (sl_R2, R2), (sl_T, T)):
        if s.val != v:
            s.set_val(v)

ETAPES = [
    dict(titre="1. Un circuit en série",
         texte="Le générateur alimente deux conducteurs ohmiques placés l'un après l'autre : il n'y a qu'une seule "
               "boucle. Le courant circule de la borne + vers la borne − à l'extérieur du générateur.",
         eq=r"$\mathrm{série} : \mathrm{une\ seule\ boucle}$",
         action=lambda: regler(), cible=lambda: (ax_c, 7, 8.5), duree=12),
    dict(titre="2. L'intensité en série",
         texte="L'ampèremètre, branché en série, mesure l'intensité. Elle est la même en tout point d'un circuit en "
               "série.",
         eq=r"$I = 18{,}8\ \mathrm{mA}\ \mathrm{partout}$",
         cible=lambda: (ax_c, 9.5, 8.5), duree=10),
    dict(titre="3. La loi des mailles",
         texte="Le voltmètre, branché en dérivation, mesure une tension. En série, la tension du générateur se "
               "partage entre les dipôles.",
         eq=r"$U_G = U_1 + U_2$",
         cible=lambda: (ax_c, 7, 0.6), duree=11),
    dict(titre="4. La loi d'Ohm",
         texte="Pour un conducteur ohmique, la tension est proportionnelle à l'intensité : la caractéristique "
               "U = f(I) est une droite passant par l'origine, de coefficient directeur R.",
         eq=r"$U = R \times I \qquad 1{,}88\ \mathrm{V} = 100\ \Omega \times 0{,}0188\ \mathrm{A}$",
         cible=lambda: (ax_g, 18.8, 1.88), duree=12),
    dict(titre="5. Le point de fonctionnement",
         texte="En augmentant la tension du générateur, le point de fonctionnement se déplace sur la droite : U et I "
               "restent proportionnels.",
         eq=r"$U_G \times 2 \;\Rightarrow\; I \times 2$",
         action=lambda: regler(E=12), cible=lambda: (ax_g, 37.5, 3.75), duree=11),
    dict(titre="6. Un circuit en dérivation",
         texte="Les deux conducteurs ohmiques sont branchés en parallèle : il y a plusieurs boucles. Chaque branche "
               "est soumise à la même tension, celle du générateur.",
         eq=r"$U_1 = U_2 = U_G$",
         action=lambda: regler(mode=1), cible=lambda: (ax_c, 8, 4.2), duree=12),
    dict(titre="7. La loi des nœuds",
         texte="Au nœud N, le courant se partage : la somme des intensités qui arrivent est égale à la somme des "
               "intensités qui repartent.",
         eq=r"$\sum I_{entrant} = \sum I_{sortant} \qquad I = I_1 + I_2$",
         cible=lambda: (ax_c, 6, 8.5), duree=12),
    dict(titre="8. Un capteur : la thermistance",
         texte="La résistance d'une thermistance CTN diminue quand la température augmente. À 20 °C elle vaut "
               "environ 1 250 Ω ; à 38 °C environ 580 Ω.",
         eq=r"$T\ \nearrow \;\Rightarrow\; R_{CTN}\ \searrow$",
         action=lambda: regler(mode=2, T=38), cible=lambda: (ax_g, 38, r_ctn(38)), duree=13),
    dict(titre="9. Mesurer une température",
         texte="Dans le circuit, la tension aux bornes de la thermistance dépend de la température : grâce à la "
               "courbe d'étalonnage, on en déduit la température. C'est le principe du thermomètre électronique.",
         eq=r"$U_{CTN} \;\rightarrow\; R_{CTN} \;\rightarrow\; T$",
         cible=lambda: (ax_c, 12, 5.0), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. En série, vérifiez la loi des mailles et la loi d'Ohm pour R₁.
# 2. En dérivation, vérifiez la loi des nœuds. Quelle branche reçoit le
#    plus de courant ?
# 3. Doublez U_G : comment évolue I ? (proportionnalité)
# 4. CTN : à quelle température R = 1 000 Ω ? Que vaut R à 38 °C ?
