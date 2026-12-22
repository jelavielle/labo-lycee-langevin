# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Pile et accumulateur — évolution de Qr vers K
# Niveau : Terminale spécialité (chapitre 9 : évolution spontanée)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# Pile Daniell : Zn / Zn²⁺ // Cu²⁺ / Cu
#       Cu²⁺(aq) + Zn(s) → Cu(s) + Zn²⁺(aq)      K ≈ 10³⁷
#       Qr = [Zn²⁺] / [Cu²⁺]   (les solides n'apparaissent pas)
#   - DÉCHARGE (pile) : transformation SPONTANÉE, Qr augmente vers K.
#     La pile est « usée » quand Qr = K : l'équilibre est atteint, I = 0.
#   - CHARGE (accumulateur) : un générateur FORCE la transformation inverse,
#     Qr diminue et s'éloigne de K : on reconstitue les réactifs.
#   - Capacité : Q_max = n_e × F = I × Δt  (1 Ah = 3600 C)
#
# (Pour le professeur : la tension à vide suit la loi de Nernst,
#  E = 1,10 − 0,0296 log Qr, hors programme mais réaliste : E ne chute
#  qu'à la toute fin, quand [Cu²⁺] devient infime. Ce modèle de Daniell
#  « rechargeable » illustre le principe d'un accumulateur.)
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

F = 96500.0
E0 = 1.10
LOGK = 37.2                      # K = 10^37,2
V = 0.100                        # volume de chaque solution (L)
C0 = 0.10                        # concentrations initiales (mol/L)
N0 = C0 * V                      # 0,010 mol de chaque ion
R_INT = 5.0                      # résistance interne (Ω)
I_CHARGE = 0.10                  # courant imposé par le chargeur (A)
ACCEL = 600.0                    # 1 s d'animation = 10 min
C_ZN, C_CU, C_E = '#95a5a6', '#d35400', '#f1c40f'

def num(v, n=2):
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
titre = fig.suptitle("Pile et accumulateur : la pile Daniell", fontsize=13, fontweight='bold',
                     color='white')
anim = Animateur(fig)

ax_p = fig.add_axes([0.02, 0.27, 0.55, 0.65])
ax_q = fig.add_axes([0.05, 0.05, 0.24, 0.16])
ax_c = fig.add_axes([0.34, 0.05, 0.23, 0.16])
ax_i = fig.add_axes([0.60, 0.17, 0.39, 0.75])
ax_p.set_facecolor('#0a0a18'); ax_p.set_xticks([]); ax_p.set_yticks([])
for sp in ax_p.spines.values(): sp.set_visible(False)
ax_p.set_xlim(0, 14); ax_p.set_ylim(0, 10)
for ax in (ax_q, ax_c):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=7.5)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlabel("durée (h)", fontsize=8, color='#aaa', labelpad=1)
ax_q.set_title("log Qr au cours du temps", fontsize=9, color='white', pad=3)
ax_q.set_ylim(-3, 40)
ax_q.axhline(LOGK, color='#e74c3c', ls='--', lw=1.2)
ax_q.text(0.02, LOGK - 1.5, 'log K = 37,2', color='#e74c3c', fontsize=8, va='top',
          transform=ax_q.get_yaxis_transform())
ax_c.set_title("Charge électrique débitée Q (C)", fontsize=9, color='white', pad=3)
ax_c.set_ylim(0, 2 * N0 * F * 1.12)
ax_c.axhline(2 * N0 * F, color='#2ecc71', ls='--', lw=1.2)
ax_c.text(0.02, 2 * N0 * F * 1.02, 'Q_max = n_e F', color='#2ecc71', fontsize=8,
          transform=ax_c.get_yaxis_transform())
for ax in (ax_q, ax_c):
    ax.set_xlim(0, 12)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
cq, = ax_q.plot([], [], color=C_E, lw=1.8)
cc, = ax_c.plot([], [], color='#2ecc71', lw=1.8)
anim.ajouter(cq, cc)

# Décor fixe : béchers, pont salin, fils
for x0, nom in ((1.0, 'ZnSO₄ (aq)'), (8.6, 'CuSO₄ (aq)')):
    ax_p.plot([x0, x0, x0 + 4.4, x0 + 4.4], [5.0, 0.4, 0.4, 5.0], color='#bdc3c7', lw=2.5, zorder=6)
    ax_p.text(x0 + 2.2, 0.0, nom, color='#ccc', fontsize=9, ha='center', va='top')
ax_p.plot([4.4, 4.4, 9.6, 9.6], [2.0, 5.9, 5.9, 2.0], color='#7f8c8d', lw=14, alpha=0.35,
          solid_capstyle='round', solid_joinstyle='round', zorder=2)
ax_p.text(7.0, 6.25, 'pont salin (K⁺, NO₃⁻)', color='#aaa', fontsize=8.5, ha='center')
CHEMIN = np.array([[2.9, 6.2], [2.9, 9.0], [11.1, 9.0], [11.1, 6.2]])   # fil : Zn → Cu
ax_p.plot(CHEMIN[:, 0], CHEMIN[:, 1], color='#ddd', lw=2, zorder=3)
c_p, c_q, c_c, c_i = (Calque(anim, a) for a in (ax_p, ax_q, ax_c, ax_i))

# ============================================================
# WIDGETS
# ============================================================

boutons = {}
for k, (cle, txt) in enumerate([('decharge', 'Décharge (pile)'), ('ouvert', 'Circuit ouvert'),
                                ('charge', 'Recharge (accumulateur)'), ('neuf', 'Pile neuve'),
                                ('pause', 'Pause')]):
    axb = fig.add_axes([0.60 + 0.079 * k, 0.05, 0.074, 0.05])
    b = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
    b.label.set_color('white'); b.label.set_fontsize(8)
    boutons[cle] = b
    anim.ajouter(b.label, lent=True)
ax_s = fig.add_axes([0.66, 0.115, 0.25, 0.022])
ax_s.set_facecolor('#0d0d20')
sl_R = Slider(ax_s, 'résistance R (Ω)', 5, 100, valinit=10, valstep=1, color='#3498db')
sl_R.label.set_color('white'); sl_R.valtext.set_color('white')
anim.curseur(sl_R)

rng = np.random.default_rng(5)
POS_ZN = np.column_stack([rng.uniform(1.3, 5.1, 60), rng.uniform(0.7, 4.4, 60)])
POS_CU = np.column_stack([rng.uniform(8.9, 12.7, 60), rng.uniform(0.7, 4.4, 60)])
ZONE_ELEC = lambda p, xe: np.abs(p[:, 0] - xe) > 0.7
POS_ZN = POS_ZN[ZONE_ELEC(POS_ZN, 2.9)]
POS_CU = POS_CU[ZONE_ELEC(POS_CU, 11.1)]

etat = {}

def neuf(event=None):
    etat.update(x=0.0, t=0.0, Q=0.0, mode='decharge', pause=etat.get('pause', False),
                phase=0.0, hist_t=[0.0], hist_q=[0.0], hist_c=[0.0], usee=False)

# ============================================================
# MODÈLE
# ============================================================

def concentrations():
    x = etat['x']
    return (N0 - x) / V, (N0 + x) / V            # [Cu²⁺], [Zn²⁺]

def log_qr():
    cu, zn = concentrations()
    if etat['usee']:
        return LOGK
    return np.log10(max(zn, 1e-30) / max(cu, 1e-30))

def fem():
    return max(0.0, 0.0296 * (LOGK - log_qr()))     # E = 1,10 − 0,0296 log Qr

def courant():
    """Intensité (A), positive en décharge, négative en charge."""
    if etat['mode'] == 'decharge':
        return 0.0 if etat['usee'] else fem() / (sl_R.val + R_INT)
    if etat['mode'] == 'charge':
        return -I_CHARGE if etat['x'] > 1e-6 else 0.0
    return 0.0

def evoluer(dt_reel):
    reste = dt_reel
    while reste > 0:
        h = min(reste, 30.0)
        I = courant()
        dx = I * h / (2 * F)
        if etat['mode'] == 'decharge' and etat['x'] + dx >= N0 * (1 - 1e-7):
            etat['x'] = N0 * (1 - 1e-7)
            etat['usee'] = True                      # [Cu²⁺] infime : Qr = K
            I = 0.0
        elif etat['mode'] == 'charge' and etat['x'] + dx <= 0:
            etat['x'] = 0.0
        else:
            etat['x'] += dx
            if dx < 0:
                etat['usee'] = False
        etat['Q'] = 2 * etat['x'] * F
        etat['t'] += h
        reste -= h

# ============================================================
# TRACÉS
# ============================================================

def chemin(s):
    """Point du fil à l'abscisse curviligne s ∈ [0, 1] (de Zn vers Cu)."""
    seg = np.diff(CHEMIN, axis=0)
    L = np.hypot(seg[:, 0], seg[:, 1])
    d = s * L.sum()
    for k in range(len(L)):
        if d <= L[k]:
            return CHEMIN[k] + seg[k] * d / L[k]
        d -= L[k]
    return CHEMIN[-1]

def update(dt):
    if not etat['pause']:
        evoluer(dt * ACCEL)
        etat['hist_t'].append(etat['t'] / 3600)
        etat['hist_q'].append(log_qr())
        etat['hist_c'].append(etat['Q'])
        if etat['t'] / 3600 > ax_q.get_xlim()[1]:
            for ax in (ax_q, ax_c):
                ax.set_xlim(0, ax.get_xlim()[1] * 1.5)
            anim.tout_redessiner()
    I = courant()
    E = fem()
    cu, zn = concentrations()
    mode = etat['mode']
    etat['phase'] = (etat['phase'] + dt * I * 6) % 1.0
    cq.set_data(etat['hist_t'], etat['hist_q'])
    cc.set_data(etat['hist_t'], etat['hist_c'])

    c = c_p
    c.debut()
    # solutions (le bleu de Cu²⁺ pâlit quand [Cu²⁺] diminue)
    c.rectangle(1.0, 0.4, 4.4, 4.2, facecolor='#5d6d7e', alpha=0.35, zorder=1)
    c.rectangle(8.6, 0.4, 4.4, 4.2, facecolor='#2e86c1', alpha=0.08 + 0.6 * cu / (2 * C0), zorder=1)
    # électrodes : le zinc s'amincit, le cuivre s'épaissit
    wz = 0.9 * (1 - 0.35 * etat['x'] / N0)
    wc = 0.9 * (1 + 0.35 * etat['x'] / N0)
    c.rectangle(2.9 - wz / 2, 1.2, wz, 5.0, facecolor=C_ZN, edgecolor='white', lw=1, zorder=4)
    c.rectangle(11.1 - wc / 2, 1.2, wc, 5.0, facecolor=C_CU, edgecolor='white', lw=1, zorder=4)
    # ions en solution
    n_zn = int(round(len(POS_ZN) * zn / (2 * C0)))
    n_cu = int(round(len(POS_CU) * cu / (2 * C0)))
    j = 0.05 * np.sin(etat['t'] / 300 + np.arange(60))[:, None]
    c.ligne(POS_ZN[:n_zn, 0] + j[:n_zn, 0], POS_ZN[:n_zn, 1], 'o', color='#ecf0f1', ms=5,
            mec='#7f8c8d', zorder=3)
    c.ligne(POS_CU[:n_cu, 0] + j[:n_cu, 0], POS_CU[:n_cu, 1], 'o', color='#3498db', ms=5,
            mec='white', mew=0.5, zorder=3)
    # électrons dans le fil, ions dans le pont salin
    if abs(I) > 1e-6:
        sgn = 1 if I > 0 else -1
        pts = np.array([chemin(((k / 14) + sgn * etat['phase']) % 1.0) for k in range(14)])
        c.ligne(pts[:, 0], pts[:, 1], 'o', color=C_E, ms=6, mec='#7e5109', zorder=5)
        for k in range(6):
            s = ((k / 6) + sgn * etat['phase']) % 1.0
            xk = 4.4 + s * 5.2
            c.ligne([xk], [5.9 + 0.12], 'o', color='#e74c3c', ms=5, zorder=3)        # K⁺ → cathode
            c.ligne([13.0 - xk + 1.0], [5.9 - 0.12], 'o', color='#9b59b6', ms=5, zorder=3)
    # appareil : ampèremètre + résistance, ou chargeur
    c.ligne([5.3], [9.0], 'o', color='#0a0a18', ms=26, mec='white', mew=1.5, zorder=6)
    c.texte(5.3, 9.0, 'A', color='white', fontsize=11, ha='center', va='center', zorder=7)
    if mode == 'charge':
        c.rectangle(7.8, 8.55, 1.8, 0.9, facecolor='#1e8449', edgecolor='white', lw=1.5, zorder=6)
        c.texte(8.7, 9.0, 'chargeur', color='white', fontsize=9, ha='center', va='center', zorder=7)
        c.texte(9.9, 9.35, '+', color='#e74c3c', fontsize=12, fontweight='bold', zorder=7)
        c.texte(7.4, 9.35, '−', color='#3498db', fontsize=12, fontweight='bold', zorder=7)
    elif mode == 'decharge':
        c.rectangle(8.1, 8.75, 1.3, 0.5, facecolor='white', edgecolor='white', zorder=6)
        c.texte(8.75, 9.45, 'R', color='white', fontsize=10, ha='center', zorder=7)
    else:
        c.ligne([7.9, 8.6], [9.0, 9.5], color='#ddd', lw=2, zorder=6)
        c.rectangle(7.5, 8.9, 1.5, 0.2, facecolor='#0a0a18', zorder=5)
        c.texte(8.4, 9.6, 'interrupteur ouvert', color='#aaa', fontsize=8.5, ha='center', zorder=7)
    c.texte(5.3, 8.2, f"I = {num(abs(I) * 1000, 1)} mA", color='white', fontsize=9.5, ha='center',
            fontweight='bold', zorder=7)
    c.texte(2.1, 6.3, '−', color='#3498db', fontsize=22, fontweight='bold', ha='center', zorder=7)
    c.texte(12.1, 6.3, '+', color='#e74c3c', fontsize=22, fontweight='bold', ha='center', zorder=7)
    # demi-équations aux électrodes
    if mode == 'charge' and abs(I) > 0:
        dz, dc = ('CATHODE (réduction)\nZn²⁺ + 2e⁻ → Zn', 'ANODE (oxydation)\nCu → Cu²⁺ + 2e⁻')
    else:
        dz, dc = ('ANODE (oxydation)\nZn → Zn²⁺ + 2e⁻', 'CATHODE (réduction)\nCu²⁺ + 2e⁻ → Cu')
    c.texte(2.6, 7.4, dz, color='#ccc' if abs(I) > 0 else '#555', fontsize=9, ha='right', zorder=7)
    c.texte(11.4, 7.4, dc, color='#ccc' if abs(I) > 0 else '#555', fontsize=9, ha='left', zorder=7)
    if abs(I) > 0:
        fl = '→' if I > 0 else '←'
        c.texte(7.0, 9.35, f"électrons {fl}", color=C_E, fontsize=9.5, ha='center',
                fontweight='bold', zorder=7)
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    lq = log_qr()
    if mode == 'decharge':
        statut = (("PILE USÉE : Qr = K, l'équilibre est atteint, I = 0", '#e74c3c') if etat['usee']
                  else ("DÉCHARGE : transformation spontanée, Qr augmente vers K", '#2ecc71'))
    elif mode == 'charge':
        statut = (("RECHARGE : transformation forcée par le chargeur, Qr s'éloigne de K", '#f1c40f')
                  if abs(I) > 0 else ("Accumulateur rechargé : retour à l'état initial", '#2ecc71'))
    else:
        statut = ("Circuit ouvert : pas de courant, pas d'évolution. On mesure E.", '#aaa')
    lignes = [
        (r"$\mathrm{Cu^{2+}(aq) + Zn(s) \rightleftharpoons Cu(s) + Zn^{2+}(aq)}\qquad K = 10^{37,2}$",
         'white', 13, 'normal', True),
        (r"$Q_r = \dfrac{[\mathrm{Zn^{2+}}]}{[\mathrm{Cu^{2+}}]}\qquad"
         r"\mathrm{(les\ solides\ n'apparaissent\ pas)}$", 'white', 13, 'normal', True),
        (statut[0], statut[1], 10, 'bold', False),
        ("", None, 0, '', False),
        (f"[Cu²⁺] = {num(cu, 4)} mol/L     [Zn²⁺] = {num(zn, 4)} mol/L", '#ccc', 10, 'normal', False),
        (f"log Qr = {num(lq, 1)}      (log K = 37,2)", C_E, 10, 'bold', False),
        ("→ " +
         (("Qr < K, mais le chargeur impose le sens inverse" if mode == 'charge' and abs(I) > 0 else
          "Qr < K : évolution spontanée dans le sens direct") if lq < LOGK - 0.05 else
         "Qr = K : équilibre"),
         C_E, 10, 'bold', False),
        (f"f.é.m. E = {num(E, 3)} V      I = {num(abs(I) * 1000, 1)} mA", '#ccc', 10, 'normal', False),
        ("", None, 0, '', False),
        ("Capacité de la pile", '#f1c40f', 10.5, 'bold', False),
        (r"$Q_{max} = n_e\,F = 2\,n(\mathrm{Cu^{2+}})_i\,F = 2 \times 0{,}010 \times 96\,500 = "
         r"1\,930\ \mathrm{C} = 0{,}54\ \mathrm{Ah}$", 'white', 12, 'normal', True),
        (f"charge débitée : Q = {num(etat['Q'], 0)} C = {num(etat['Q'] / 3600, 3)} Ah   "
         f"(durée simulée : {num(etat['t'] / 3600, 1)} h)", '#ccc', 10, 'normal', False),
        ("", None, 0, '', False),
        ("Pile ou accumulateur ?", '#f1c40f', 10.5, 'bold', False),
        ("Une pile s'use : quand Qr = K, elle ne débite plus. Un accumulateur peut être", '#ccc', 9.5,
         'normal', False),
        ("rechargé : un générateur impose le sens inverse (électrolyse), l'anode et la", '#ccc', 9.5,
         'normal', False),
        ("cathode s'échangent mais les pôles + et − restent les mêmes.", '#ccc', 9.5, 'normal', False),
        ("Exemples : batterie Li-ion d'un téléphone (3,7 V ; 4 000 mAh = 14 400 C),", '#888', 9,
         'normal', False),
        ("batterie au plomb d'une voiture (12 V ; 60 Ah).", '#888', 9, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.015
            continue
        c.texte(0.03, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.075 if maths else 0.043
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def basculer(cle):
    if cle == 'pause':
        etat['pause'] = not etat['pause']
        boutons['pause'].label.set_text('Reprendre' if etat['pause'] else 'Pause')
    elif cle == 'neuf':
        neuf()
        for ax in (ax_q, ax_c):
            ax.set_xlim(0, 12)
        anim.tout_redessiner()
    else:
        etat['mode'] = cle

neuf()
for cle, b in boutons.items():
    b.on_clicked(lambda e, cle=cle: basculer(cle))

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(mode='decharge', neuve=False, x=None, R=10, accel=600):
    global ACCEL
    ACCEL = accel                       # 1 s d'animation = ACCEL secondes
    if neuve:
        basculer('neuf')
    if x is not None:
        etat['x'] = x * N0
        etat['Q'] = 2 * etat['x'] * F
        etat['usee'] = False
    if sl_R.val != R:
        sl_R.set_val(R)
    etat['mode'] = mode
    if etat['pause']:
        basculer('pause')

ETAPES = [
    dict(titre="1. La pile Daniell",
         texte="Une lame de zinc plonge dans une solution d'ions Zn²⁺, une lame de cuivre dans une solution "
               "d'ions Cu²⁺ (bleue). Le pont salin relie les deux solutions. En circuit ouvert, rien ne se passe ; "
               "on mesure la force électromotrice E ≈ 1,10 V.",
         eq=r"$\mathrm{Zn\,/\,Zn^{2+}\ /\!/\ Cu^{2+}\,/\,Cu}$",
         action=lambda: regler('ouvert', neuve=True), cible=lambda: (ax_p, 7.0, 5.9), duree=12),
    dict(titre="2. Le quotient de réaction",
         texte="Au départ, [Zn²⁺] = [Cu²⁺] = 0,10 mol/L : Qr = 1, bien inférieur à K = 10³⁷. Le système va "
               "évoluer spontanément dans le sens direct dès qu'on ferme le circuit.",
         eq=r"$Q_{r,i} = \dfrac{[\mathrm{Zn^{2+}}]_i}{[\mathrm{Cu^{2+}}]_i} = 1 < K \;\Rightarrow\; \mathrm{sens\ direct}$",
         cible=lambda: (ax_i, 0.3, 0.85, 'axes'), duree=12),
    dict(titre="3. La pile débite",
         texte="On ferme le circuit sur une résistance. Le zinc est oxydé (anode, pôle −), les ions Cu²⁺ sont "
               "réduits (cathode, pôle +). Les électrons circulent dans les fils du zinc vers le cuivre ; dans le "
               "pont salin, ce sont des ions qui se déplacent.",
         eq=r"$\mathrm{Zn \rightarrow Zn^{2+} + 2e^-} \qquad \mathrm{Cu^{2+} + 2e^- \rightarrow Cu}$",
         action=lambda: regler('decharge'), cible=lambda: (ax_p, 7.0, 9.0), duree=13),
    dict(titre="4. Qr augmente vers K",
         texte="[Cu²⁺] diminue (la solution se décolore), [Zn²⁺] augmente : Qr augmente. Le zinc s'amincit, du "
               "cuivre se dépose. La transformation est spontanée.",
         eq=r"$Q_r \nearrow \;\rightarrow\; K$",
         cible=lambda: (ax_q, 0.5, 0.3, 'axes'), duree=12),
    dict(titre="5. La pile est usée",
         texte="Quand les ions Cu²⁺ sont presque tous consommés, Qr atteint K : le système est à l'équilibre, la "
               "pile ne débite plus (I = 0). Une pile usée est un système à l'équilibre.",
         eq=r"$Q_r = K \;\Rightarrow\; I = 0$",
         action=lambda: regler('decharge', R=5, accel=2400), cible=lambda: (ax_q, 0.7, 0.9, 'axes'), duree=14),
    dict(titre="6. La capacité",
         texte="La capacité est la charge totale débitée : elle dépend de la quantité de réactif limitant "
               "(0,010 mol de Cu²⁺, 2 électrons chacun), pas de la résistance.",
         eq=r"$Q_{max} = n_e\,F = 2 \times 0{,}010 \times 96\,500 = 1\,930\ \mathrm{C}$",
         cible=lambda: (ax_c, 0.5, 0.85, 'axes'), duree=13),
    dict(titre="7. Recharger : un accumulateur",
         texte="Un chargeur impose un courant dans l'autre sens : la transformation est forcée, Qr diminue et "
               "s'éloigne de K. Le cuivre est maintenant oxydé (anode) et le zinc se reforme (cathode), mais les "
               "pôles + et − ne changent pas.",
         eq=r"$\mathrm{Cu + Zn^{2+} \rightarrow Cu^{2+} + Zn}\qquad Q_r \searrow$",
         action=lambda: regler('charge', accel=2400), cible=lambda: (ax_p, 8.7, 9.0), duree=14),
    dict(titre="8. Dans la vie courante",
         texte="Une pile « jetable » ne se recharge pas. Une batterie de téléphone (Li-ion) ou de voiture (plomb) "
               "est un accumulateur : elle fonctionne en pile pendant l'utilisation et subit une électrolyse "
               "pendant la recharge.",
         eq=r"$4\,000\ \mathrm{mAh} = 4{,}0 \times 3\,600 = 14\,400\ \mathrm{C}$",
         cible=lambda: (ax_i, 0.4, 0.15, 'axes'), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Pendant la décharge, comment évoluent [Cu²⁺], [Zn²⁺] et Qr ? Vers
#    quelle valeur tend Qr ?
# 2. Pourquoi la solution de sulfate de cuivre se décolore-t-elle ?
# 3. Vérifiez Q_max = n_e F : quelle charge la pile a-t-elle débitée quand
#    elle est usée ?
# 4. Diminuez R : la pile s'use-t-elle plus vite ? Sa capacité change-t-elle ?
# 5. Pendant la recharge, quelle électrode est l'anode ? Le sens des
#    électrons a-t-il changé ? Et les pôles + et − ?
# 6. En circuit ouvert, le système évolue-t-il ?
