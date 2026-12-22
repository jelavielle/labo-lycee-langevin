# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Impédance complexe des dipôles R, L, C et de leurs associations
# Niveau : BTS CIEL (C6 : impédance complexe)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# En régime sinusoïdal forcé, u = Z × i en notation complexe :
#   Z_R = R          Z_L = jLω          Z_C = 1/(jCω) = −j/(Cω)
#   association en série : Z = Z_1 + Z_2 + ...
#   forme algébrique Z = R + jX ; module |Z| = √(R² + X²) ;
#   argument φ = arg Z : déphasage de u par rapport à i.
# Les vecteurs tournants (représentation de Fresnel) de u et de i
# tournent à la pulsation ω ; leurs projections donnent u(t) et i(t).
# Comportements limites : bobine = fil à BF, interrupteur ouvert à HF ;
# condensateur = interrupteur ouvert à BF, fil à HF.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

DIPOLES = ['R seul', 'L seule', 'C seul', 'R et L en série', 'R et C en série', 'R, L, C en série']
U_M = 5.0                                       # amplitude de la tension (V)
C_U, C_I, C_Z = '#f1c40f', '#00d2ff', '#ff6b81'

def impedance(nom, w, R, L, C):
    zr, zl, zc = R + 0j, 1j * L * w, 1 / (1j * C * w)
    return {'R seul': zr, 'L seule': zl, 'C seul': zc, 'R et L en série': zr + zl,
            'R et C en série': zr + zc, 'R, L, C en série': zr + zl + zc}[nom] + 0 * w   # tableau si w l'est

def sci(v, u):
    for k, p in ((1e6, 'M'), (1e3, 'k'), (1, ''), (1e-3, 'm'), (1e-6, 'µ'), (1e-9, 'n')):
        if abs(v) >= k * 0.999:
            return f"{v / k:.3g} {p}{u}".replace('.', ',')
    return f"{v:.3g} {u}".replace('.', ',')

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
titre = fig.suptitle("Impédance complexe : vecteurs tournants, déphasage, |Z|(f)", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_f = fig.add_axes([0.02, 0.50, 0.27, 0.42])        # vecteurs de Fresnel
ax_t = fig.add_axes([0.33, 0.55, 0.33, 0.35])        # u(t), i(t)
ax_z = fig.add_axes([0.06, 0.20, 0.27, 0.25])        # plan complexe de Z
ax_m = fig.add_axes([0.39, 0.20, 0.27, 0.25])        # |Z|(f)
ax_i = fig.add_axes([0.70, 0.05, 0.29, 0.86])
ax_f.set_facecolor('#080818'); ax_f.set_xticks([]); ax_f.set_yticks([])
ax_f.set_xlim(-1.3, 1.3); ax_f.set_ylim(-1.3, 1.3); ax_f.set_aspect('equal')
for sp in ax_f.spines.values(): sp.set_edgecolor('#333')
ax_f.set_title("Vecteurs tournants (Fresnel)", fontsize=10, color='white', pad=4)
th = np.linspace(0, 2 * np.pi, 100)
ax_f.plot(np.cos(th), np.sin(th), color='#333', lw=1)
ax_f.axhline(0, color='#444', lw=0.8); ax_f.axvline(0, color='#444', lw=0.8)
for ax in (ax_t, ax_z, ax_m):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444', which='both')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
ax_t.set_xlim(0, 2); ax_t.set_ylim(-1.25, 1.25)
ax_t.set_xlabel("t / T", fontsize=8.5, color='#aaa', labelpad=1)
ax_t.set_title("u(t) en jaune, i(t) en bleu (normalisées)", fontsize=10, color='white', pad=4)
ax_z.set_title("Z dans le plan complexe", fontsize=9.5, color='white', pad=3)
ax_z.set_xlabel("Re(Z) = R (Ω)", fontsize=8.5, color='#aaa', labelpad=1)
ax_z.set_ylabel("Im(Z) = X (Ω)", fontsize=8.5, color='#aaa')
ax_m.set_xscale('log'); ax_m.set_yscale('log')
ax_m.set_title("|Z| en fonction de f", fontsize=9.5, color='white', pad=3)
ax_m.set_xlabel("f (Hz)", fontsize=8.5, color='#aaa', labelpad=1)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)

lu, = ax_t.plot([], [], color=C_U, lw=2.2)
li, = ax_t.plot([], [], color=C_I, lw=2.2)
lz, = ax_m.plot([], [], color=C_Z, lw=2)
pm, = ax_m.plot([], [], 'o', color='white', ms=8, mec=C_Z, mew=2, zorder=5)
anim.ajouter(lu, li, pm)
c_f, c_t, c_z, c_m, c_i = (Calque(anim, a) for a in (ax_f, ax_t, ax_z, ax_m, ax_i))

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.02, 0.02, 0.14, 0.14]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, DIPOLES, active=5, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(8.5)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

def curseur(rect, nom, a, b, v0, col):
    ax = fig.add_axes(rect); ax.set_facecolor('#0d0d20')
    s = Slider(ax, nom, a, b, valinit=v0, valstep=0.01, color=col)
    s.label.set_color('white'); s.valtext.set_visible(False)
    anim.curseur(s)
    return s

sl_f = curseur([0.22, 0.13, 0.18, 0.022], 'log f', 1, 6, 3.6, C_U)
sl_R = curseur([0.22, 0.09, 0.18, 0.022], 'log R', 0, 4, np.log10(100), '#bbb')
sl_L = curseur([0.22, 0.05, 0.18, 0.022], 'log L', -4, 0, np.log10(10e-3), '#e67e22')
sl_C = curseur([0.22, 0.01, 0.18, 0.022], 'log C', -9, -4, np.log10(1e-6), '#3498db')
etiq = {k: fig.text(0.405, y, '', color='white', fontsize=9, va='center')
        for k, y in (('f', 0.141), ('R', 0.101), ('L', 0.061), ('C', 0.021))}
for t_ in etiq.values():
    anim.ajouter(t_, lent=True)
axb = fig.add_axes([0.48, 0.06, 0.09, 0.045])
btn = sans_blit(Button, axb, 'Pause', color='#2c2c54', hovercolor='#2c2c54')
btn.label.set_color('white')
anim.ajouter(btn.label, lent=True)

etat = {'dip': DIPOLES[5], 'angle': 0.0, 'pause': False}

def composants():
    return 10**sl_R.val, 10**sl_L.val, 10**sl_C.val

def recalculer(v=None):
    R, L, C = composants()
    f = np.logspace(1, 6, 400)
    Z = np.abs(impedance(etat['dip'], 2 * np.pi * f, R, L, C))
    lz.set_data(f, Z)
    ax_m.set_xlim(10, 1e6); ax_m.set_ylim(Z.min() / 3, Z.max() * 3)
    Zf = impedance(etat['dip'], 2 * np.pi * 10**sl_f.val, R, L, C)
    lim = max(abs(Zf.real), abs(Zf.imag), 1) * 1.3
    ax_z.set_xlim(-lim * 0.1, lim); ax_z.set_ylim(-lim, lim)
    anim.tout_redessiner()

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    R, L, C = composants()
    f = 10**sl_f.val
    w = 2 * np.pi * f
    Z = impedance(etat['dip'], w, R, L, C)
    phi = np.angle(Z)
    if not etat['pause']:
        etat['angle'] = (etat['angle'] + dt * 2 * np.pi * 0.25) % (2 * np.pi)   # 1 tour en 4 s (ralenti)
    a = etat['angle']
    x = np.linspace(0, 2, 300)
    lu.set_data(x, np.cos(2 * np.pi * x + a))
    li.set_data(x, 0.8 * np.cos(2 * np.pi * x + a - phi))
    pm.set_data([f], [abs(Z)])

    # --- Fresnel : u (référence), i en retard de φ sur u
    c = c_f
    c.debut()
    c.fleche(0, 0, np.cos(a), np.sin(a), color=C_U, lw=2.6, taille=16)
    c.fleche(0, 0, 0.8 * np.cos(a - phi), 0.8 * np.sin(a - phi), color=C_I, lw=2.6, taille=16)
    c.texte(1.1 * np.cos(a), 1.1 * np.sin(a), 'U', color=C_U, fontsize=11, ha='center', va='center',
            fontweight='bold')
    c.texte(0.92 * np.cos(a - phi), 0.92 * np.sin(a - phi), 'I', color=C_I, fontsize=11, ha='center',
            va='center', fontweight='bold')
    arc = np.linspace(a - phi, a, 30) if phi > 0 else np.linspace(a, a - phi, 30)
    c.ligne(0.35 * np.cos(arc), 0.35 * np.sin(arc), color=C_Z, lw=1.8)
    c.texte(0.5 * np.cos(a - phi / 2), 0.5 * np.sin(a - phi / 2), 'φ', color=C_Z, fontsize=11,
            ha='center', va='center')
    c.ligne([np.cos(a), np.cos(a)], [np.sin(a), 0], color=C_U, lw=0.8, ls=':')
    c.fin()

    # --- Plan complexe de Z
    c = c_z
    c.debut()
    lim = max(abs(Z.real), abs(Z.imag), 1) * 1.3
    c.ligne([-lim * 0.1, lim], [0, 0], color='#555', lw=0.8)
    c.ligne([0, 0], [-lim, lim], color='#555', lw=0.8)
    c.fleche(0, 0, Z.real, Z.imag, color=C_Z, lw=2.4, taille=14)
    c.ligne([Z.real, Z.real], [0, Z.imag], color='#aaa', lw=0.8, ls=':')
    c.texte(Z.real, Z.imag, '  Z', color=C_Z, fontsize=10, va='center', fontweight='bold')
    c.fin()

    etiq['f'].set_text(sci(f, 'Hz'))
    etiq['R'].set_text(sci(R, 'Ω'))
    etiq['L'].set_text(sci(L, 'H'))
    etiq['C'].set_text(sci(C, 'F'))

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    d = etat['dip']
    expr = {'R seul': r"$\underline{Z} = R$", 'L seule': r"$\underline{Z} = jL\omega$",
            'C seul': r"$\underline{Z} = \dfrac{1}{jC\omega} = -\dfrac{j}{C\omega}$",
            'R et L en série': r"$\underline{Z} = R + jL\omega$",
            'R et C en série': r"$\underline{Z} = R - \dfrac{j}{C\omega}$",
            'R, L, C en série': r"$\underline{Z} = R + j\left(L\omega - \dfrac{1}{C\omega}\right)$"}[d]
    I_m = U_M / abs(Z)
    if abs(phi) < np.radians(1):
        nat = "u et i en phase : comportement résistif"
    elif phi > 0:
        nat = "u en avance sur i : comportement inductif"
    else:
        nat = "u en retard sur i : comportement capacitif"
    lignes = [
        ("Impédance complexe", C_Z, 11, 'bold', False),
        (r"$\underline{U} = \underline{Z} \times \underline{I}$", 'white', 13, 'normal', True),
        (expr, 'white', 13, 'normal', True),
        ("", None, 0, '', False),
        ("Forme algébrique à f = " + sci(f, 'Hz'), C_Z, 10.5, 'bold', False),
        (f"Z = {sci(Z.real, 'Ω')} + j × ({sci(Z.imag, 'Ω')})", 'white', 10, 'normal', False),
        (r"$|\underline{Z}| = \sqrt{R^2 + X^2} = %s$" % sci(abs(Z), r'\Omega').replace('µ', r'\mu '), 'white',
         13, 'normal', True),
        (f"φ = arg Z = {np.degrees(phi):+.1f}°".replace('.', ','), 'white', 10.5, 'bold', False),
        (nat, '#e67e22' if phi > np.radians(1) else '#3498db' if phi < -np.radians(1) else '#2ecc71', 10,
         'bold', False),
        ("", None, 0, '', False),
        (f"Avec U_m = 5 V : I_m = U_m / |Z| = {sci(I_m, 'A')}", C_I, 10, 'normal', False),
        ("", None, 0, '', False),
        ("Comportements limites", C_Z, 10.5, 'bold', False),
        ("bobine : |Z_L| → 0 à BF (fil), → ∞ à HF (ouvert)", '#ccc', 9, 'normal', False),
        ("condensateur : |Z_C| → ∞ à BF (ouvert), → 0 à HF (fil)", '#ccc', 9, 'normal', False),
    ]
    if d == 'R, L, C en série':
        f0 = 1 / (2 * np.pi * np.sqrt(L * C))
        lignes.append((f"résonance (X = 0) : f_0 = 1/(2π√(LC)) = {sci(f0, 'Hz')}, |Z| = R", '#2ecc71',
                       9, 'bold', False))
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.015
            continue
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.075 if maths else 0.045
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_dip(label):
    etat['dip'] = label
    recalculer()

def pause(event=None):
    etat['pause'] = not etat['pause']
    btn.label.set_text('Reprendre' if etat['pause'] else 'Pause')

radio.on_clicked(on_dip)
for s in (sl_f, sl_R, sl_L, sl_C):
    s.on_changed(recalculer)
btn.on_clicked(pause)

# ============================================================
# LANCEMENT
# ============================================================

recalculer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(dip=5, f=3.6, R=100, L=10e-3, C=1e-6):
    if etat['dip'] != DIPOLES[dip]:
        radio.set_active(dip)
    for s, v in ((sl_R, np.log10(R)), (sl_L, np.log10(L)), (sl_C, np.log10(C)), (sl_f, f)):
        if abs(s.val - v) > 1e-6:
            s.set_val(round(v, 2))

def point_z():
    R, L, C = composants()
    Z = impedance(etat['dip'], 2 * np.pi * 10**sl_f.val, R, L, C)
    return ax_z, Z.real, Z.imag

def point_m():
    R, L, C = composants()
    f = 10**sl_f.val
    return ax_m, f, abs(impedance(etat['dip'], 2 * np.pi * f, R, L, C))

ETAPES = [
    dict(titre="1. La notation complexe",
         texte="En régime sinusoïdal forcé, on associe à u(t) et i(t) des nombres complexes, représentés par des "
               "vecteurs tournants (Fresnel). Leur projection sur l'axe horizontal redonne u(t) et i(t).",
         eq=r"$u(t) = U_m\cos(\omega t + \varphi_u) \;\leftrightarrow\; \underline{u} = U_m\,e^{j(\omega t + \varphi_u)}$",
         action=lambda: regler(dip=0), cible=lambda: (ax_f, 0.5, 0.75, 'axes'), duree=13),
    dict(titre="2. L'impédance complexe",
         texte="L'impédance Z relie la tension et l'intensité, comme la loi d'Ohm. Son module est le rapport des "
               "amplitudes, son argument est le déphasage de u par rapport à i.",
         eq=r"$\underline{U} = \underline{Z} \times \underline{I} \qquad |\underline{Z}| = \dfrac{U_m}{I_m} "
            r"\qquad \varphi = \arg\,\underline{Z}$",
         cible=lambda: (ax_i, 0.3, 0.88, 'axes'), duree=12),
    dict(titre="3. Le conducteur ohmique",
         texte="Pour une résistance, Z = R est réel : u et i sont en phase, et |Z| ne dépend pas de la fréquence.",
         eq=r"$\underline{Z}_R = R \qquad \varphi = 0$",
         action=lambda: regler(dip=0), cible=point_z, duree=11),
    dict(titre="4. La bobine idéale",
         texte="Pour une bobine, Z = jLω est imaginaire pur : u est en avance de π/2 sur i (quadrature). |Z| "
               "augmente avec la fréquence : fil à basse fréquence, interrupteur ouvert à haute fréquence.",
         eq=r"$\underline{Z}_L = jL\omega \qquad \varphi = +\dfrac{\pi}{2}$",
         action=lambda: regler(dip=1), cible=point_m, duree=13),
    dict(titre="5. Le condensateur idéal",
         texte="Pour un condensateur, u est en retard de π/2 sur i. |Z| diminue quand la fréquence augmente : "
               "interrupteur ouvert à basse fréquence, fil à haute fréquence.",
         eq=r"$\underline{Z}_C = \dfrac{1}{jC\omega} = -\dfrac{j}{C\omega} \qquad \varphi = -\dfrac{\pi}{2}$",
         action=lambda: regler(dip=2), cible=point_m, duree=13),
    dict(titre="6. Association en série",
         texte="En série, les impédances s'additionnent. Pour R et C en série, Z a une partie réelle R et une "
               "partie imaginaire négative : le comportement est capacitif.",
         eq=r"$\underline{Z} = R - \dfrac{j}{C\omega} \qquad |\underline{Z}| = \sqrt{R^2 + \dfrac{1}{(C\omega)^2}}$",
         action=lambda: regler(dip=4, f=3.0), cible=point_z, duree=13),
    dict(titre="7. Forme algébrique, module et argument",
         texte="On écrit Z = R + jX. Le module se calcule avec Pythagore, l'argument donne le déphasage. Dans le "
               "plan complexe, Z est un vecteur.",
         eq=r"$|\underline{Z}| = \sqrt{R^2 + X^2} \qquad \tan\varphi = \dfrac{X}{R}$",
         cible=point_z, duree=12),
    dict(titre="8. Le circuit RLC série et la résonance",
         texte="Pour R, L et C en série, X = Lω − 1/(Cω) s'annule à la fréquence f_0 : |Z| est minimal et vaut R, "
               "u et i sont en phase. C'est la résonance d'intensité.",
         eq=r"$L\omega_0 = \dfrac{1}{C\omega_0} \;\Rightarrow\; f_0 = \dfrac{1}{2\pi\sqrt{LC}}$",
         action=lambda: regler(dip=5, f=np.log10(1591.5)), cible=point_m, duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Bobine seule : quel est le déphasage de u par rapport à i ? Et pour le
#    condensateur ?
# 2. Comment |Z_L| et |Z_C| évoluent-ils avec la fréquence ? Pentes sur le
#    graphique log-log ?
# 3. R et C en série : à quelle fréquence |Z| ≈ R ? Et le déphasage ?
# 4. RLC série : trouvez la fréquence où u et i sont en phase. Que vaut |Z| ?
