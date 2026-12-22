# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Poussée d'Archimède — flotter ou couler ?
# Niveau : Terminale spécialité (chapitre 17 : mécanique des fluides)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# Un cube (arête a = 10 cm) est lâché à la surface d'un liquide.
#
#   Poids :               P = m·g = ρ_corps·V·g
#   Poussée d'Archimède : Π = ρ_fluide·g·V_immergé   (vers le haut)
#   Elle vient de la différence de pression entre la face du bas
#   (plus profonde) et la face du haut :  ΔP = ρ_fluide·g·h
#
#   ρ_corps < ρ_fluide : le corps flotte, avec V_immergé / V = ρ_corps / ρ_fluide
#   ρ_corps > ρ_fluide : le corps coule (le fond le retient : réaction R)
#
# MODÈLE (pour le professeur) : 2e loi de Newton avec un frottement
#   fluide (proportionnel à v²) ; la montée du niveau du liquide est négligée.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

# ============================================================
# DONNÉES
# ============================================================

g = 9.81
ARETE = 0.10                     # arête du cube (m)
V = ARETE**3                     # volume du cube (m³)
H_LIQ = 0.35                     # hauteur de liquide dans la cuve (m)
H_CUVE = 0.50
P0 = 1.013e5                     # pression atmosphérique (Pa)
RALENTI = 0.5                    # le temps défile 2 fois moins vite
FLUIDES = {'Eau (1000 kg/m³)': (1000, '#2e86c1'),
           'Eau salée (1025 kg/m³)': (1025, '#1f618d'),
           'Huile (920 kg/m³)': (920, '#d4ac0d'),
           'Mercure (13 600 kg/m³)': (13600, '#a6acaf')}
MATERIAUX = [('Liège', 240), ('Bois', 600), ('Glace', 917), ('PVC', 1380),
             ('Aluminium', 2700), ('Fer', 7870)]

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
titre = fig.suptitle("Poussée d'Archimède : pourquoi certains objets flottent",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_c = fig.add_axes([0.02, 0.24, 0.40, 0.68])
ax_f = fig.add_axes([0.48, 0.62, 0.24, 0.29])
ax_z = fig.add_axes([0.48, 0.24, 0.24, 0.29])
ax_i = fig.add_axes([0.76, 0.24, 0.23, 0.67])

# --- Cuve (en cm)
ax_c.set_xlim(-30, 30); ax_c.set_ylim(-11, 55)       # (dessous : place pour les flèches)
ax_c.set_aspect('equal'); ax_c.axis('off')
ax_c.plot([-25, -25, 25, 25], [H_CUVE * 100, 0, 0, H_CUVE * 100], color='#ccc', lw=3)
liquide = mpl.patches.Rectangle((-25, 0), 50, H_LIQ * 100, facecolor='#2e86c1', alpha=0.45,
                                zorder=1)
ax_c.add_patch(liquide)
ax_c.text(-24, H_LIQ * 100 + 0.8, 'surface libre (P0)', color='#aed6f1', fontsize=8.5)
anim.ajouter(liquide, lent=True)                 # sa couleur change avec le fluide
c_c = Calque(anim, ax_c)

# --- Forces (barres)
ax_f.set_facecolor('#080818')
ax_f.set_title("Forces sur le cube (N)", fontsize=10, color='white', pad=4)
ax_f.set_xlim(0, 3.0); ax_f.set_ylim(0, 1.25); ax_f.set_yticks([])
ax_f.set_xticks([0.5, 1.5, 2.5])
ax_f.set_xticklabels(['Poids P', 'Poussée Π', 'Réaction\ndu fond R'], color='white',
                     fontsize=8.5)
ax_f.tick_params(colors='#aaa', labelsize=8)
ax_f.grid(True, axis='y', alpha=0.15, color='#444')
for sp in ax_f.spines.values(): sp.set_edgecolor('#333')
c_f = Calque(anim, ax_f)

# --- Fraction immergée au cours du temps
ax_z.set_facecolor('#080818')
ax_z.set_title("Fraction immergée V_immergé / V", fontsize=10, color='white', pad=4)
ax_z.set_xlim(0, 4); ax_z.set_ylim(0, 1.1)
ax_z.set_xlabel("t (s)", fontsize=9, color='#aaa')
ax_z.tick_params(colors='#aaa', labelsize=8)
ax_z.grid(True, alpha=0.15, color='#444')
for sp in ax_z.spines.values(): sp.set_edgecolor('#333')
courbe_z, = ax_z.plot([], [], color='#2ecc71', lw=2.2)
anim.ajouter(courbe_z)
c_z = Calque(anim, ax_z)

ax_i.set_facecolor('#0d0d20')
ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
c_i = Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_s = fig.add_axes([0.13, 0.15, 0.27, 0.025])
ax_s.set_facecolor('#0d0d20')
sl_rho = Slider(ax_s, 'ρ du cube (kg/m³)', 100, 8000, valinit=600, valstep=10, color='#e67e22')
sl_rho.label.set_color('white'); sl_rho.valtext.set_color('white')
anim.curseur(sl_rho)
fig.text(0.03, 0.10, "Matériaux : " + " · ".join(f"{n} {r}" for n, r in MATERIAUX),
         color='#999', fontsize=8.5)

ax_r = fig.add_axes([0.45, 0.04, 0.17, 0.14])
ax_r.set_facecolor('#0d0d20')
ax_r.set_title("Liquide", fontsize=9, color='white', pad=3, loc='left')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(FLUIDES), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(8.5)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

ax_b = fig.add_axes([0.65, 0.09, 0.10, 0.06])
btn = sans_blit(Button, ax_b, 'Lâcher', color='#1f4e79', hovercolor='#2e6da4')
btn.label.set_color('white')

# ============================================================
# MÉCANIQUE
# ============================================================

etat = {'fluide': list(FLUIDES)[0], 'z': H_LIQ + 0.03, 'v': 0.0, 't': 0.0,
        'tt': [], 'ff': []}

def rho_f():
    return FLUIDES[etat['fluide']][0]

def immerge(z):
    """Hauteur immergée du cube dont la face du bas est à l'altitude z."""
    return float(np.clip(H_LIQ - z, 0, ARETE))

def forces(z, v):
    m = sl_rho.val * V
    hi = immerge(z)
    P = m * g
    Pi = rho_f() * g * ARETE**2 * hi
    frott = -0.5 * rho_f() * 1.05 * ARETE**2 * v * abs(v) * (hi / ARETE)
    frott -= 2 * 0.08 * np.sqrt(rho_f() * g * ARETE**2 * m) * v * (hi > 0)
    return m, P, Pi, frott

def lacher(event=None):
    etat.update(z=H_LIQ + 0.03, v=0.0, t=0.0, tt=[], ff=[])

def avancer(dt):
    n = 40
    h = dt / n
    for _ in range(n):
        m, P, Pi, fr = forces(etat['z'], etat['v'])
        a = (Pi - P + fr) / m
        etat['v'] += a * h
        etat['z'] += etat['v'] * h
        if etat['z'] <= 0:                       # le cube touche le fond
            etat['z'], etat['v'] = 0.0, max(etat['v'], 0.0)
    etat['t'] += dt

# ============================================================
# TRACÉS
# ============================================================

def fleche_force(c, x, y, valeur, echelle, coul, nom, dx=0.0):
    if abs(valeur) < 1e-6:
        return
    L = valeur * echelle
    c.fleche(x + dx, y, x + dx, y + L, color=coul, lw=3, taille=16, zorder=8)
    c.texte(x + dx + 1.0, y + L * 0.6, nom, color=coul, fontsize=11, fontweight='bold',
            zorder=9)

def update(dt):
    avancer(dt * RALENTI)
    z, rf = etat['z'], rho_f()
    m, P, Pi, fr = forces(z, 0.0)
    R = max(P - Pi, 0.0) if z <= 1e-6 else 0.0
    hi = immerge(z)
    t = etat['t']
    if t <= 4:
        etat['tt'].append(t); etat['ff'].append(hi / ARETE)
    courbe_z.set_data(etat['tt'], etat['ff'])

    # --- Cuve, cube, pressions et forces
    c = c_c
    c.debut()
    a = ARETE * 100
    zc = z * 100
    c.rectangle(-a / 2, zc, a, a, facecolor='#a04000' if sl_rho.val < 1500 else '#7f8c8d',
                edgecolor='white', lw=1.5, zorder=4)
    if hi > 0:
        c.rectangle(-a / 2, zc, a, hi * 100, facecolor='#2e86c1', alpha=0.25, zorder=5)
    # Pressions sur les faces haute et basse (pression due au liquide : ρ·g·profondeur)
    p_bas = rf * g * max(H_LIQ - z, 0)
    p_haut = rf * g * max(H_LIQ - z - ARETE, 0)
    ech_p = 6.0 / max(rf * g * H_LIQ, 1)                     # cm par Pa
    for xx in np.linspace(-a / 2 + 1.5, a / 2 - 1.5, 4):
        if p_bas > 0:
            c.fleche(xx, zc - p_bas * ech_p - 0.3, xx, zc - 0.3, color='#aed6f1', lw=1.3,
                     taille=8, zorder=6)
        if p_haut > 0:
            c.fleche(xx, zc + a + p_haut * ech_p + 0.3, xx, zc + a + 0.3, color='#aed6f1',
                     lw=1.3, taille=8, zorder=6)
    if p_bas > 0:
        c.texte(a / 2 + 1, zc - 1.2, f'P_bas = P0 + {p_bas:.0f} Pa', color='#aed6f1',
                fontsize=8)
    if p_haut > 0:
        c.texte(a / 2 + 1, zc + a + 0.6, f'P_haut = P0 + {p_haut:.0f} Pa', color='#aed6f1',
                fontsize=8)
    ech = 12.0 / max(P, Pi, 1)                                # cm par N
    xg, yg = 0.0, zc + a / 2
    fleche_force(c, xg, yg, -P, ech, '#e74c3c', 'P', dx=-1.2)
    fleche_force(c, xg, zc + hi * 50, Pi, ech, '#2ecc71', 'Π', dx=1.2)
    if R > 0:
        fleche_force(c, xg - 3.5, zc, R, ech, '#bbb', 'R')
    if hi > 0 and hi < ARETE:
        c.fleche(a / 2 + 9, H_LIQ * 100, a / 2 + 9, zc, style='<->', color='#f1c40f', lw=1.2,
                 taille=8)
        c.texte(a / 2 + 9.6, (H_LIQ * 100 + zc) / 2, f'{hi * 100:.1f} cm\nimmergé',
                color='#f1c40f', fontsize=8, va='center')
    c.fin()

    # --- Barres des forces
    c = c_f
    c.debut()
    vmax = max(P, Pi, R, 1e-3)
    for k, (val, col) in enumerate(((P, '#e74c3c'), (Pi, '#2ecc71'), (R, '#bbb'))):
        c.rectangle(k + 0.2, 0, 0.6, val / vmax, facecolor=col, alpha=0.85)
        c.texte(k + 0.5, val / vmax + 0.04, f'{val:.2f} N', color='white', fontsize=9,
                ha='center')
    c.fin()

    # --- Fraction immergée attendue
    c = c_z
    c.debut()
    attendu = min(sl_rho.val / rf, 1.0)
    c.hligne(attendu, color='#f1c40f', lw=1.2, ls='--')
    c.texte(3.95, attendu + 0.03, ('ρ_corps / ρ_fluide = ' + f'{sl_rho.val / rf:.2f}')
            if sl_rho.val < rf else 'entièrement immergé (coule)', color='#f1c40f',
            fontsize=8.5, ha='right')
    c.fin()

    # --- Informations
    c = c_i
    c.debut()
    T = ax_i.transAxes
    flotte = sl_rho.val < rf
    lignes = [
        ("Données", '#f1c40f', 10.5, 'bold'),
        (f"cube : a = 10 cm, V = {V * 1e3:.1f} L", 'white', 9.5, 'normal'),
        (f"ρ_corps = {sl_rho.val:.0f} kg/m³ → m = {m:.2f} kg", 'white', 9.5, 'normal'),
        (f"ρ_fluide = {rf:.0f} kg/m³", 'white', 9.5, 'normal'),
        ("", None, 0, ''),
        ("Forces", '#f1c40f', 10.5, 'bold'),
        (f"P = m·g = {P:.2f} N", '#e74c3c', 9.5, 'normal'),
        (f"Π = ρ_fluide·g·V_imm = {Pi:.2f} N", '#2ecc71', 9.5, 'normal'),
        (f"V_imm = {ARETE**2 * hi * 1e3:.2f} L", '#2ecc71', 9.5, 'normal'),
        ("", None, 0, ''),
        ("D'où vient Π ?", '#f1c40f', 10.5, 'bold'),
        ("La face du bas est plus profonde :", '#ccc', 9, 'normal'),
        ("elle est plus poussée que celle du haut.", '#ccc', 9, 'normal'),
        (f"(P_bas − P_haut) × S = {(p_bas - p_haut) * ARETE**2:.2f} N = Π", '#aed6f1', 9.5,
         'normal'),
        ("", None, 0, ''),
        ("Conclusion", '#f1c40f', 10.5, 'bold'),
        ("ρ_corps < ρ_fluide : le cube FLOTTE" if flotte else
         "ρ_corps > ρ_fluide : le cube COULE", '#2ecc71' if flotte else '#e74c3c', 10, 'bold'),
        ((f"à l'équilibre : P = Π  →  V_imm / V = {sl_rho.val / rf:.2f}") if flotte else
         "au fond : P = Π + R", 'white', 9.5, 'normal'),
    ]
    y = 0.97
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.025
            continue
        c.texte(0.05, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.052
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_fluide(label):
    etat['fluide'] = label
    liquide.set_facecolor(FLUIDES[label][1])
    lacher()
    anim.tout_redessiner()          # la couleur du liquide fait partie du décor

def on_rho(val):
    lacher()

radio.on_clicked(on_fluide)
sl_rho.on_changed(on_rho)
btn.on_clicked(lacher)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(rho=600, fluide=0):
    radio.set_active(fluide)
    sl_rho.set_val(rho)             # (relâche le cube)
    lacher()

def centre_cube():
    return ax_c, 0.0, etat['z'] * 100 + 5.0

ETAPES = [
    dict(titre="1. La pression augmente avec la profondeur",
         texte="Dans un liquide au repos, la pression augmente quand on descend : c'est la loi de la "
               "statique des fluides. La face du bas du cube, plus profonde, est donc plus poussée que "
               "la face du haut (flèches bleues).",
         eq=r"$\Delta P = \rho\,g\,h$",
         action=lambda: regler(rho=2700), cible=lambda: (ax_c, 0.0, -1.5), duree=14),
    dict(titre="2. La poussée d'Archimède",
         texte="La résultante de ces forces pressantes est une force verticale vers le haut : la poussée "
               "d'Archimède. Elle est égale au poids du liquide déplacé.",
         eq=r"$\Pi = \rho_{\mathrm{fluide}}\;g\;V_{\mathrm{immergé}}$",
         cible=centre_cube, duree=14),
    dict(titre="3. Un objet qui coule",
         texte="L'aluminium (2700 kg/m³) est plus dense que l'eau : son poids est plus grand que la "
               "poussée d'Archimède, il coule. Au fond, la réaction du fond compense la différence.",
         eq=r"$P = \Pi + R$",
         cible=lambda: (ax_f, 2.5, 0.7), duree=13),
    dict(titre="4. Un objet qui flotte",
         texte="Le bois (600 kg/m³) est moins dense que l'eau : il remonte et oscille avant de s'arrêter. "
               "À l'équilibre, la poussée compense exactement le poids.",
         eq=r"$P = \Pi$",
         action=lambda: regler(rho=600), cible=centre_cube, duree=14),
    dict(titre="5. La fraction immergée",
         texte="De P = Π on tire : ρ_corps·V·g = ρ_fluide·V_imm·g. La fraction immergée est le rapport "
               "des masses volumiques : 60 % pour le bois dans l'eau.",
         eq=r"$\dfrac{V_{\mathrm{imm}}}{V} = \dfrac{\rho_{\mathrm{corps}}}{\rho_{\mathrm{fluide}}}$",
         cible=lambda: (ax_z, 3.5, 0.6), duree=14),
    dict(titre="6. La partie émergée de l'iceberg",
         texte="La glace (917 kg/m³) flotte avec 92 % de son volume sous l'eau : seuls 8 % dépassent. "
               "Dans l'eau de mer, un peu plus dépasse (ρ = 1025 kg/m³).",
         eq=r"$\dfrac{917}{1000} \approx 92\ \%$",
         action=lambda: regler(rho=920), cible=lambda: (ax_z, 3.5, 0.92), duree=14),
    dict(titre="7. Tout dépend du liquide",
         texte="Dans le mercure (13 600 kg/m³), même l'aluminium et le fer flottent ! Ce n'est pas le "
               "matériau seul qui compte, mais la comparaison des masses volumiques.",
         eq=r"$\rho_{\mathrm{corps}} < \rho_{\mathrm{fluide}} \;\Rightarrow\;$ flotte",
         action=lambda: regler(rho=2700, fluide=3), cible=centre_cube, duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Bois (600 kg/m³) dans l'eau : quelle fraction est immergée ?
#    Vérifiez que V_immergé / V = ρ_corps / ρ_fluide = 0,60.
# 2. Glace (917 kg/m³) : seulement 8 % émerge (« la partie émergée de
#    l'iceberg »). Et dans l'eau salée ?
# 3. Aluminium (2700 kg/m³) : il coule. Au fond, P = Π + R.
#    Mettez le liquide « Mercure » : l'aluminium et même le fer flottent !
# 4. Comparez les flèches de pression sur les faces haute et basse :
#    leur différence explique la poussée d'Archimède.
