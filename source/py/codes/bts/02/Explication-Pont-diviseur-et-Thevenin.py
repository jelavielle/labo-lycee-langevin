# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Régime continu — générateur de Thévenin et pont diviseur
# Niveau : BTS CIEL (C2 : systèmes électriques en régime continu)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Une batterie (modèle de Thévenin : E, r) alimente un pont diviseur
# R1 – R2, éventuellement chargé par une résistance R_L.
#   Loi d'Ohm (convention récepteur) : U = R I
#   Générateur (convention générateur) : U_PN = E − r I
#   Loi des nœuds : I = I_2 + I_L        Loi des mailles : U_PN = U_1 + U_2
#   Pont diviseur à vide : U_2 = U_PN × R2 / (R1 + R2)
#   Résistance équivalente : série R1 + R2 ; dérivation R2 R_L / (R2 + R_L)
#   Puissance : P = U × I ;  capacité de la batterie : Q = I × Δt
# Les points jaunes représentent le courant (sens conventionnel),
# d'autant plus rapides que l'intensité est grande.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox

C_I, C_U = '#f1c40f', '#00d2ff'
CAPA = 2.0                    # capacité de la batterie (Ah)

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
titre = fig.suptitle("Régime continu : générateur de Thévenin, pont diviseur, lois de Kirchhoff",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_c = fig.add_axes([0.02, 0.28, 0.58, 0.64])
ax_g = fig.add_axes([0.66, 0.60, 0.32, 0.30])
ax_i = fig.add_axes([0.64, 0.05, 0.35, 0.48])
ax_c.set_facecolor('#0d0d20'); ax_c.set_xticks([]); ax_c.set_yticks([])
ax_c.set_xlim(0, 14); ax_c.set_ylim(0, 9)
for sp in ax_c.spines.values(): sp.set_edgecolor('#333')
ax_g.set_facecolor('#080818')
ax_g.tick_params(colors='#aaa', labelsize=8)
ax_g.grid(True, alpha=0.15, color='#444')
for sp in ax_g.spines.values(): sp.set_edgecolor('#333')
ax_g.set_xlabel("I (mA)", fontsize=8.5, color='#aaa', labelpad=1)
ax_g.set_ylabel("U_PN (V)", fontsize=8.5, color='#aaa')
ax_g.set_title("Caractéristique du générateur et point de fonctionnement", fontsize=9, color='white', pad=3)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
lgen, = ax_g.plot([], [], color='#e67e22', lw=2, label='générateur U = E − rI')
lcha, = ax_g.plot([], [], color=C_U, lw=1.5, ls='--', label='charge U = R_eq I')
pf, = ax_g.plot([], [], 'o', color='white', ms=9, mec=C_I, mew=2, zorder=5)
ax_g.legend(fontsize=7.5, loc='upper right', facecolor='#0d0d20', labelcolor='white', edgecolor='#333')
anim.ajouter(pf)
c_c, c_g, c_i = Calque(anim, ax_c), Calque(anim, ax_g), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def curseur(rect, nom, a, b, v0, pas, col='#bbb'):
    ax = fig.add_axes(rect); ax.set_facecolor('#0d0d20')
    s = Slider(ax, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white')
    anim.curseur(s)
    return s

sl_E = curseur([0.07, 0.18, 0.18, 0.022], 'E (V)', 1, 24, 12, 0.5, '#e67e22')
sl_r = curseur([0.07, 0.14, 0.18, 0.022], 'r (Ω)', 0, 20, 2, 0.5, '#e67e22')
sl_R1 = curseur([0.07, 0.10, 0.18, 0.022], 'R1 (Ω)', 10, 1000, 100, 10)
sl_R2 = curseur([0.37, 0.18, 0.18, 0.022], 'R2 (Ω)', 10, 1000, 220, 10)
sl_RL = curseur([0.37, 0.14, 0.18, 0.022], 'R_L (Ω)', 10, 2000, 220, 10, C_U)
boutons = {}
for k, (cle, txt) in enumerate([('charge', 'Charge R_L : branchée'), ('pause', 'Pause')]):
    axb = fig.add_axes([0.37 + 0.11 * k, 0.07, 0.10, 0.045])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8.5)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)

etat = {'charge': True, 'pause': False, 's1': 0.0, 's2': 0.0, 's3': 0.0}

def circuit():
    E, r, R1, R2, RL = sl_E.val, sl_r.val, sl_R1.val, sl_R2.val, sl_RL.val
    Rp = R2 * RL / (R2 + RL) if etat['charge'] else R2
    Req = R1 + Rp
    I = E / (Req + r)
    U = E - r * I
    U2 = Rp * I
    I2 = U2 / R2
    IL = U2 / RL if etat['charge'] else 0.0
    return dict(E=E, r=r, R1=R1, R2=R2, RL=RL, Rp=Rp, Req=Req, I=I, U=U, U1=R1 * I, U2=U2, I2=I2, IL=IL)

# Trajets des courants (sens conventionnel : sortie par la borne +)
CH_PRINC = np.array([[2.0, 6.0], [2.0, 8.0], [8.0, 8.0], [8.0, 6.6]])    # P → R1 → nœud A
CH_R2 = np.array([[8.0, 6.6], [8.0, 1.0], [2.0, 1.0], [2.0, 3.0]])       # A → R2 → retour N
CH_RL = np.array([[8.0, 6.6], [11.5, 6.6], [11.5, 1.0], [8.0, 1.0]])    # A → R_L → masse

def le_long(ch, s):
    seg = np.diff(ch, axis=0); L = np.hypot(seg[:, 0], seg[:, 1]); d = (s % 1.0) * L.sum()
    for k in range(len(L)):
        if d <= L[k]:
            return ch[k] + seg[k] * d / L[k]
        d -= L[k]
    return ch[-1]

def resistance(c, x0, y0, x1, y1, txt, col='#bdc3c7'):
    m = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    if abs(x1 - x0) > abs(y1 - y0):
        c.rectangle(m[0] - 0.7, m[1] - 0.25, 1.4, 0.5, facecolor='#0d0d20', edgecolor=col, lw=2, zorder=4)
        c.texte(m[0], m[1] - 0.4, txt, color=col, fontsize=9.5, ha='center', va='top', fontweight='bold',
                zorder=5)
    else:
        c.rectangle(m[0] - 0.25, m[1] - 0.7, 0.5, 1.4, facecolor='#0d0d20', edgecolor=col, lw=2, zorder=4)
        c.texte(m[0] + 0.45, m[1], txt, color=col, fontsize=9.5, va='center', fontweight='bold', zorder=5)

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    k = circuit()
    if not etat['pause']:
        v = 2.5                               # vitesse d'animation pour 100 mA
        etat['s1'] += dt * v * k['I'] / 0.1 / 15
        etat['s2'] += dt * v * k['I2'] / 0.1 / 15
        etat['s3'] += dt * v * k['IL'] / 0.1 / 15

    c = c_c
    c.debut()
    # fils
    for ch in (CH_PRINC, CH_R2):
        c.ligne(ch[:, 0], ch[:, 1], color='#ddd', lw=1.6, zorder=2)
    c.ligne([2.0, 2.0], [3.0, 6.0], color='#ddd', lw=1.6, zorder=1)
    if etat['charge']:
        c.ligne(CH_RL[:, 0], CH_RL[:, 1], color='#ddd', lw=1.6, zorder=2)
    else:
        c.ligne([8.0, 10.6], [6.6, 6.6], color='#ddd', lw=1.6, zorder=2)
        c.ligne([10.6, 11.3], [6.6, 7.1], color='#ddd', lw=1.6, zorder=2)
        c.ligne([11.5, 11.5, 8.0], [6.6, 1.0, 1.0], color='#555', lw=1.2, ls=':', zorder=2)
    # générateur de Thévenin : source E + résistance r
    c.rectangle(1.2, 3.0, 1.6, 3.0, facecolor='none', edgecolor='#e67e22', lw=1, zorder=1)
    c.texte(2.0, 2.2, 'batterie (Thévenin)', color='#e67e22', fontsize=8.5, ha='center', va='top')
    c.ligne([2.0], [3.8], 'o', color='#0d0d20', ms=26, mec='#e67e22', mew=2, zorder=4)
    c.texte(2.0, 3.8, 'E', color='#e67e22', fontsize=11, ha='center', va='center', fontweight='bold', zorder=5)
    resistance(c, 2.0, 4.6, 2.0, 5.9, 'r', '#e67e22')
    c.texte(2.3, 6.2, 'P (+)', color='white', fontsize=9, ha='left', va='center', zorder=5)
    c.texte(2.3, 2.9, 'N (−)', color='white', fontsize=9, ha='left', va='center', zorder=5)
    resistance(c, 4.0, 8.0, 6.4, 8.0, f"R1 = {k['R1']:.0f} Ω")
    resistance(c, 8.0, 3.0, 8.0, 5.2, f"R2 = {k['R2']:.0f} Ω")
    if etat['charge']:
        resistance(c, 11.5, 3.0, 11.5, 5.2, f"R_L = {k['RL']:.0f} Ω", C_U)
    c.ligne([8.0], [6.6], 'o', color='white', ms=6, zorder=5)
    c.texte(7.7, 6.9, 'A', color='white', fontsize=10, ha='right', zorder=5)
    # courants (points) : nombre fixe par branche
    for ch, s, n in ((CH_PRINC, etat['s1'], 12), (CH_R2, etat['s2'], 12), (CH_RL, etat['s3'], 10)):
        if ch is CH_RL and not etat['charge']:
            continue
        pts = np.array([le_long(ch, s + j / n) for j in range(n)])
        c.ligne(pts[:, 0], pts[:, 1], 'o', color=C_I, ms=5, zorder=6)
    # tensions (flèches) et intensités
    c.fleche(0.9, 1.3, 0.9, 7.7, color=C_U, lw=1.5, taille=11, zorder=3)
    c.texte(0.55, 4.5, f"U_PN = {fmt(k['U'])} V", color=C_U, fontsize=9, rotation=90, ha='center',
            va='center', zorder=5)
    c.fleche(6.6, 8.6, 3.8, 8.6, color=C_U, lw=1.5, taille=11, zorder=3)
    c.texte(5.2, 8.68, f"U_1 = {fmt(k['U1'])} V", color=C_U, fontsize=9, ha='center', zorder=5)
    c.fleche(9.0, 2.8, 9.0, 5.4, color=C_U, lw=1.5, taille=11, zorder=3)
    c.texte(9.15, 2.4, f"U_2 = {fmt(k['U2'])} V", color=C_U, fontsize=9, zorder=5)
    c.texte(2.3, 8.2, f"I = {ifmt(k['I'])}", color=C_I, fontsize=9.5, fontweight='bold', zorder=5)
    c.texte(7.0, 5.8, f"I_2 = {ifmt(k['I2'])}", color=C_I, fontsize=9, ha='right', zorder=5)
    if etat['charge']:
        c.texte(11.9, 5.8, f"I_L = {ifmt(k['IL'])}", color=C_I, fontsize=9, zorder=5)
    c.texte(7.0, 0.4, f"Loi des nœuds en A : I = I_2 + I_L   →   {ifmt(k['I'])} = {ifmt(k['I2'])} + "
            f"{ifmt(k['IL'])}", color='#2ecc71', fontsize=9.5, ha='center', zorder=5)
    c.fin()

    # --- Caractéristique
    E, r = k['E'], k['r']
    Icc = E / max(r, 1e-3)
    Imax = min(Icc, 2.5 * k['I']) if r > 0 else 2.5 * k['I']
    I = np.linspace(0, Imax, 50)
    lgen.set_data(I * 1e3, E - r * I)
    lcha.set_data(I * 1e3, k['Req'] * I)
    pf.set_data([k['I'] * 1e3], [k['U']])
    lim = (Imax * 1e3, E * 1.15)
    if abs(ax_g.get_xlim()[1] - lim[0]) > 1e-6 or abs(ax_g.get_ylim()[1] - lim[1]) > 1e-6:
        ax_g.set_xlim(0, lim[0]); ax_g.set_ylim(0, lim[1])
        anim.tout_redessiner()
    c = c_g
    c.debut()
    c.texte(k['I'] * 1e3, k['U'], f"  ({fmt(k['I'] * 1e3, 0)} mA ; {fmt(k['U'])} V)", color='white',
            fontsize=8.5, va='bottom')
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    U2v = k['U'] * k['R2'] / (k['R1'] + k['R2'])
    P = k['U'] * k['I']
    lignes = [
        ("Lois et résultats", '#f1c40f', 11, 'bold', False),
        (r"$U_{PN} = E - r\,I \qquad I = \dfrac{E}{r + R_{eq}}$", 'white', 12.5, 'normal', True),
        (f"R_eq = R1 + (R2 // R_L) = {fmt(k['Req'], 1)} Ω" if etat['charge'] else
         f"R_eq = R1 + R2 = {fmt(k['Req'], 1)} Ω", 'white', 10, 'normal', False),
        (f"Loi des mailles : U_PN = U_1 + U_2 = {fmt(k['U1'])} + {fmt(k['U2'])} = {fmt(k['U'])} V", '#2ecc71', 9.5,
         'normal', False),
        (r"$U_{2,\,vide} = U_{PN} \times \dfrac{R_2}{R_1 + R_2} = %s\ \mathrm{V}$" % fmt(U2v), 'white', 12.5,
         'normal', True),
        ((f"en charge : U_2 = {fmt(k['U2'])} V  (chute de {fmt(100 * (1 - k['U2'] / U2v), 0)} %)")
         if etat['charge'] else "à vide : pas de courant dans R_L", C_U, 10, 'bold', False),
        (f"Puissance fournie au circuit : P = U_PN × I = {fmt(P, 3)} W", 'white', 10, 'normal', False),
        (f"Pertes dans la batterie : r I² = {fmt(r * k['I']**2, 3)} W", '#ccc', 9.5, 'normal', False),
        (f"Batterie de {fmt(CAPA, 1)} Ah : autonomie Δt = Q / I = {fmt(CAPA / k['I'], 1)} h", '#e67e22', 10, 'bold',
         False),
    ]
    y = 0.95
    for txt, col, taille, poids, maths in lignes:
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.15 if maths else 0.09
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def basculer(cle):
    etat[cle] = not etat[cle]
    if cle == 'charge':
        boutons['charge'].label.set_text('Charge R_L : ' + ('branchée' if etat['charge'] else 'débranchée'))
    else:
        boutons['pause'].label.set_text('Reprendre' if etat['pause'] else 'Pause')

for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(E=12, r=2, R1=100, R2=220, RL=220, charge=True):
    for s, v in ((sl_E, E), (sl_r, r), (sl_R1, R1), (sl_R2, R2), (sl_RL, RL)):
        if s.val != v:
            s.set_val(v)
    if etat['charge'] != charge:
        basculer('charge')

def point_f():
    k = circuit()
    return ax_g, k['I'] * 1e3, k['U']

ETAPES = [
    dict(titre="1. Le circuit",
         texte="Une batterie alimente un pont diviseur R1 – R2. Les points jaunes représentent le courant "
               "électrique, dans le sens conventionnel : il sort par la borne + du générateur.",
         eq=r"$I = \dfrac{\Delta q}{\Delta t}$",
         action=lambda: regler(charge=False), cible=lambda: (ax_c, 5.0, 8.0), duree=12),
    dict(titre="2. Le modèle de Thévenin",
         texte="Une batterie réelle se modélise par une source idéale E en série avec une résistance interne r. "
               "La tension à ses bornes diminue quand elle débite (convention générateur).",
         eq=r"$U_{PN} = E - r\,I$",
         cible=lambda: (ax_c, 2.0, 4.5), duree=12),
    dict(titre="3. Résistance équivalente et loi d'Ohm",
         texte="R1 et R2 sont en série : elles équivalent à R1 + R2. L'intensité se calcule avec la loi d'Ohm "
               "appliquée à tout le circuit.",
         eq=r"$R_{eq} = R_1 + R_2 \qquad I = \dfrac{E}{r + R_{eq}}$",
         cible=lambda: (ax_i, 0.4, 0.85, 'axes'), duree=12),
    dict(titre="4. La loi des mailles",
         texte="Dans la maille, la tension du générateur se partage entre R1 et R2 (convention récepteur : "
               "flèche de tension opposée au courant).",
         eq=r"$U_{PN} = U_1 + U_2 \qquad U = R\,I$",
         cible=lambda: (ax_c, 5.2, 8.6), duree=12),
    dict(titre="5. Le pont diviseur à vide",
         texte="Sans charge, le même courant traverse R1 et R2 : la tension de sortie est une fraction de U_PN.",
         eq=r"$U_2 = U_{PN} \times \dfrac{R_2}{R_1 + R_2}$",
         cible=lambda: (ax_c, 9.0, 4.0), duree=12),
    dict(titre="6. On branche une charge",
         texte="La charge R_L se met en dérivation sur R2 : la résistance équivalente diminue. Au nœud A, le "
               "courant se partage : c'est la loi des nœuds.",
         eq=r"$I = I_2 + I_L \qquad R_2 /\!/ R_L = \dfrac{R_2 R_L}{R_2 + R_L}$",
         action=lambda: regler(charge=True), cible=lambda: (ax_c, 8.0, 6.6), duree=13),
    dict(titre="7. Le pont diviseur chargé",
         texte="Avec la charge, U_2 baisse : la formule du pont diviseur à vide ne s'applique plus. Plus R_L est "
               "petite, plus la chute est forte.",
         eq=r"$U_2 = U_{PN} \times \dfrac{R_2 /\!/ R_L}{R_1 + R_2 /\!/ R_L}$",
         action=lambda: regler(RL=60), cible=lambda: (ax_i, 0.4, 0.42, 'axes'), duree=13),
    dict(titre="8. Le point de fonctionnement",
         texte="La caractéristique du générateur et celle de la charge se coupent au point de fonctionnement : "
               "c'est le couple (I ; U_PN) réellement obtenu.",
         eq=r"$E - r\,I = R_{eq}\,I$",
         action=lambda: regler(r=15, RL=220), cible=point_f, duree=13),
    dict(titre="9. Puissance et autonomie",
         texte="La puissance fournie vaut U_PN × I. La capacité d'une batterie (en Ah) est la charge qu'elle peut "
               "débiter : l'autonomie est Q / I.",
         eq=r"$P = U \times I \qquad \Delta t = \dfrac{Q}{I}$",
         action=lambda: regler(), cible=lambda: (ax_i, 0.4, 0.12, 'axes'), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Vérifiez la loi des nœuds en A et la loi des mailles.
# 2. Débranchez R_L : retrouvez la formule du pont diviseur à vide.
# 3. Diminuez R_L : pourquoi U_2 baisse-t-elle ? (pont diviseur chargé)
# 4. Augmentez r : que devient U_PN ? Où se situe le point de fonctionnement ?
# 5. Quelle est l'autonomie de la batterie avec ces réglages ?
