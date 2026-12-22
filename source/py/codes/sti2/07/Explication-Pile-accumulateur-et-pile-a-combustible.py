# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Pile, accumulateur et pile à combustible — oxydoréduction
# Niveau : Terminale STI2D (Chap. 7 : oxydoréduction)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - À l'ANODE : oxydation (le réducteur perd des électrons)
# - À la CATHODE : réduction (l'oxydant gagne des électrons)
# - Les électrons circulent dans le circuit extérieur, les ions dans
#   la solution (pont salin, électrolyte ou membrane).
# - Bilan de matière : quantité d'électrons échangés
#     Q = I × Δt   et   n(e⁻) = Q / F   (F = 96 500 C/mol)
# Le temps de l'animation est accéléré.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

F_ = 96500
ACC = 600                      # 1 s d'animation = 10 min de fonctionnement
rng = np.random.default_rng(7)

# Pour chaque dispositif : espèces suivies (nom, quantité initiale, coefficient par mole d'électrons)
MODES = {
    'Pile Daniell': dict(
        gauche=('Zn', '#95a5a6', 'Zn²⁺'), droite=('Cu', '#d35400', 'Cu²⁺'), sep='pont salin', sens=1,
        anode="gauche", appareil='lampe',
        demi=[r"$\mathrm{Anode\ (-) : Zn \rightarrow Zn^{2+} + 2e^-}$",
              r"$\mathrm{Cathode\ (+) : Cu^{2+} + 2e^- \rightarrow Cu}$",
              r"$\mathrm{Bilan : Zn + Cu^{2+} \rightarrow Zn^{2+} + Cu}$"],
        especes=[('Zn', 'zinc', -0.5), ('Cu2+', 'Cu²⁺', -0.5), ('Zn2+', 'Zn²⁺', 0.5), ('Cu', 'cuivre', 0.5)]),
    'Accumulateur (décharge)': dict(
        gauche=('Pb', '#7f8c8d', ''), droite=('PbO₂', '#5d4037', ''), sep='séparateur', sens=1,
        anode="gauche", appareil='lampe',
        demi=[r"$\mathrm{Anode\ (-) : Pb + SO_4^{2-} \rightarrow PbSO_4 + 2e^-}$",
              r"$\mathrm{Cathode\ (+) : PbO_2 + 4H^+ + SO_4^{2-} + 2e^- \rightarrow PbSO_4 + 2H_2O}$",
              r"$\mathrm{Pb + PbO_2 + 4H^+ + 2SO_4^{2-} \rightarrow 2PbSO_4 + 2H_2O}$"],
        especes=[('Pb', 'Pb', -0.5), ('PbO2', 'PbO₂', -0.5), ('H+', 'H⁺', -2.0), ('PbSO4', 'PbSO₄', 1.0)]),
    'Accumulateur (charge)': dict(
        gauche=('Pb', '#7f8c8d', ''), droite=('PbO₂', '#5d4037', ''), sep='séparateur', sens=-1,
        anode="droite", appareil='chargeur',
        demi=[r"$\mathrm{Cathode\ (-) : PbSO_4 + 2e^- \rightarrow Pb + SO_4^{2-}}$",
              r"$\mathrm{Anode\ (+) : PbSO_4 + 2H_2O \rightarrow PbO_2 + 4H^+ + SO_4^{2-} + 2e^-}$",
              r"$\mathrm{2PbSO_4 + 2H_2O \rightarrow Pb + PbO_2 + 4H^+ + 2SO_4^{2-}}$"],
        especes=[('Pb', 'Pb', 0.5), ('PbO2', 'PbO₂', 0.5), ('H+', 'H⁺', 2.0), ('PbSO4', 'PbSO₄', -1.0)]),
    'Pile à combustible': dict(
        gauche=('anode', '#566573', 'H₂'), droite=('cathode', '#566573', 'O₂'), sep='membrane', sens=1,
        anode="gauche", appareil='moteur',
        demi=[r"$\mathrm{Anode\ (-) : H_2 \rightarrow 2H^+ + 2e^-}$",
              r"$\mathrm{Cathode\ (+) : O_2 + 4H^+ + 4e^- \rightarrow 2H_2O}$",
              r"$\mathrm{Bilan : 2H_2 + O_2 \rightarrow 2H_2O}$"],
        especes=[('H2', 'H₂', -0.5), ('O2', 'O₂', -0.25), ('H2O', 'H₂O', 0.5)]),
}
INIT = {'Zn': 0.20, 'Cu2+': 0.10, 'Zn2+': 0.10, 'Cu': 0.20,
        'Pb': 0.50, 'PbO2': 0.50, 'H+': 2.0, 'PbSO4': 0.0,
        'H2': 1.0, 'O2': 0.5, 'H2O': 0.0}

def fmt(v, n=2):
    return f"{v:,.{n}f}".replace(',', ' ').replace('.', ',')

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
titre = fig.suptitle("Oxydoréduction : pile, accumulateur et pile à combustible", fontsize=13, fontweight='bold',
                     color='white')
anim = Animateur(fig)

ax = fig.add_axes([0.03, 0.30, 0.42, 0.62])
ax_b = fig.add_axes([0.48, 0.30, 0.20, 0.62])
ax_i = fig.add_axes([0.71, 0.05, 0.28, 0.87])
for a in (ax, ax_b, ax_i):
    a.set_facecolor('#0d0d20'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_edgecolor('#333')
ax.set_xlim(0, 10); ax.set_ylim(0, 7.5)
ax_b.set_xlim(0, 1); ax_b.set_ylim(0, 1); ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
ax_b.set_title("bilan de matière (mol)", fontsize=10, color='white', pad=4)
N_E, N_I = 14, 10
elec, = ax.plot([], [], 'o', color='#f1c40f', ms=6, ls='none')
cat, = ax.plot([], [], 'o', color='#e74c3c', ms=6, ls='none')
ani, = ax.plot([], [], 'o', color='#3498db', ms=6, ls='none')
anim.ajouter(elec, cat, ani)
c, c_b, c_i = Calque(anim, ax), Calque(anim, ax_b), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.03, 0.04, 0.20, 0.20]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
ax_r.set_title('dispositif', fontsize=9, color='white', pad=2)
radio = sans_blit(RadioButtons, ax_r, list(MODES), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(10)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
a1 = fig.add_axes([0.33, 0.17, 0.20, 0.025]); a1.set_facecolor('#0d0d20')
sl_I = Slider(a1, 'intensité I (A)', 0.1, 5, valinit=1.0, valstep=0.1, color='#f1c40f')
sl_I.label.set_color('white'); sl_I.valtext.set_color('white'); sl_I.label.set_fontsize(9)
anim.curseur(sl_I)
ax_bt = fig.add_axes([0.33, 0.07, 0.12, 0.05])
b_re = sans_blit(Button, ax_bt, 'état initial', color='#2c3e50', hovercolor='#34495e')
b_re.label.set_color('white'); b_re.label.set_fontsize(9)

etat = {'mode': list(MODES)[0], 'n': dict(INIT), 't': 0.0, 'Q': 0.0,
        'se': rng.uniform(0, 1, N_E), 'si': rng.uniform(0, 1, N_I), 'sa': rng.uniform(0, 1, N_I),
        'yi': rng.uniform(0.8, 4.2, N_I), 'ya': rng.uniform(0.8, 4.2, N_I)}

def reinit(ev=None):
    etat['n'] = dict(INIT)
    etat['t'] = 0.0; etat['Q'] = 0.0

def on_mode(label):
    etat['mode'] = label
    etat['t'] = 0.0; etat['Q'] = 0.0
    if label == 'Pile Daniell' or label == 'Pile à combustible':
        for k in ('Zn', 'Cu2+', 'Zn2+', 'Cu', 'H2', 'O2', 'H2O'):
            etat['n'][k] = INIT[k]

radio.on_clicked(on_mode)
b_re.on_clicked(reinit)

def chemin(s):
    pts = np.array([(1.25, 5.0), (1.25, 6.6), (8.75, 6.6), (8.75, 5.0)])
    s = s % 1.0
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    d = s * L[-1]
    k = min(np.searchsorted(L, d, side='right') - 1, 2)
    t = (d - L[k]) / (L[k + 1] - L[k])
    return pts[k] + t * (pts[k + 1] - pts[k])

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    md = MODES[etat['mode']]
    I = sl_I.val
    n = etat['n']
    # --- Avancement : électrons échangés pendant dt × ACC
    dne = I * dt * ACC / F_
    lim = min((n[k] / -co for k, _, co in md['especes'] if co < 0), default=np.inf)
    dne = min(dne, lim)
    actif = dne > 1e-12
    for k, _, co in md['especes']:
        n[k] = max(0.0, n[k] + co * dne)
    etat['t'] += dt * ACC if actif else 0
    etat['Q'] += dne * F_
    v = (0.10 * I / 2) if actif else 0.0

    # --- Électrons et ions
    sens = md['sens']
    etat['se'] = (etat['se'] + sens * v * dt) % 1
    pts = np.array([chemin(s) for s in etat['se']])
    elec.set_data(pts[:, 0], pts[:, 1])
    cath_droite = md['anode'] == 'gauche'
    etat['si'] = (etat['si'] + v * 1.5 * dt) % 1
    etat['sa'] = (etat['sa'] + v * 1.5 * dt) % 1
    xa, xb = 1.7, 8.3
    xc = xa + etat['si'] * (xb - xa) if cath_droite else xb - etat['si'] * (xb - xa)
    xn = xb - etat['sa'] * (xb - xa) if cath_droite else xa + etat['sa'] * (xb - xa)
    pac = etat['mode'] == 'Pile à combustible'
    cat.set_data(xc, etat['yi'])
    ani.set_data(np.full(N_I, np.nan) if pac else xn, etat['ya'])

    # --- Schéma
    (ng, colg, ig), (nd, cold, idr) = md['gauche'], md['droite']
    c.debut()
    if etat['mode'] == 'Pile Daniell':
        bleu = 0.15 + 0.6 * n['Cu2+'] / INIT['Cu2+']
        c.rectangle(1.5, 0.5, 3.0, 4.0, facecolor='#d6eaf8', alpha=0.25, edgecolor='#aab7b8', lw=1.5)
        c.rectangle(5.5, 0.5, 3.0, 4.0, facecolor='#2e86c1', alpha=bleu, edgecolor='#aab7b8', lw=1.5)
        c.rectangle(4.5, 3.0, 1.0, 0.8, facecolor='#bdc3c7', alpha=0.5)
        lz = 0.5 * max(n['Zn'], 0.005) / INIT['Zn']
        c.rectangle(1.25 - lz / 2, 1.0, lz, 4.0, facecolor=colg, edgecolor='white', lw=1)
        lc = 0.5 * n['Cu'] / INIT['Cu']
        c.rectangle(8.75 - lc / 2, 1.0, lc, 4.0, facecolor=cold, edgecolor='white', lw=1)
    else:
        c.rectangle(1.5, 0.5, 7.0, 4.0, facecolor='#5dade2' if not pac else '#1b2631', alpha=0.25,
                    edgecolor='#aab7b8', lw=1.5)
        c.rectangle(4.75, 0.5, 0.5, 4.0, facecolor='#bdc3c7', alpha=0.5)
        c.rectangle(1.0, 1.0, 0.5, 4.0, facecolor=colg, edgecolor='white', lw=1)
        c.rectangle(8.5, 1.0, 0.5, 4.0, facecolor=cold, edgecolor='white', lw=1)
    c.texte(5.0, 0.15, md['sep'], color='#bdc3c7', fontsize=9, ha='center')
    c.texte(1.25, 0.15, ng, color='white', fontsize=11, ha='center', fontweight='bold')
    c.texte(8.75, 0.15, nd, color='white', fontsize=11, ha='center', fontweight='bold')
    # polarités et rôles
    g_anode = md['anode'] == 'gauche'
    c.texte(0.5, 5.4, "−", color='#3498db', fontsize=18, ha='center', fontweight='bold')
    c.texte(9.5, 5.4, "+", color='#e74c3c', fontsize=18, ha='center', fontweight='bold')
    c.texte(1.7, 5.45, "ANODE : oxydation" if g_anode else "CATHODE : réduction", color='#f39c12', fontsize=9,
            ha='left', fontweight='bold')
    c.texte(8.3, 5.45, "CATHODE : réduction" if g_anode else "ANODE : oxydation", color='#f39c12', fontsize=9,
            ha='right', fontweight='bold')
    # appareil du circuit extérieur
    if md['appareil'] == 'chargeur':
        c.rectangle(4.2, 6.2, 1.6, 0.8, facecolor='#1e8449', edgecolor='white', lw=1.2)
        c.texte(5.0, 6.6, "chargeur", color='white', fontsize=9, ha='center', va='center')
    else:
        lum = '#f9e79f' if actif else '#555'
        c.ligne([5.0], [6.6], 'o', color=lum, ms=24, mec='white', mew=1.2)
        c.texte(5.0, 6.6, "M" if md['appareil'] == 'moteur' else "", color='#17202a', fontsize=12, ha='center',
                va='center', fontweight='bold')
    c.texte(3.0, 7.0, "e⁻", color='#f1c40f', fontsize=12, ha='center', fontweight='bold')
    c.fleche(2.4, 7.15, 3.6, 7.15, color='#f1c40f', lw=1.5, taille=10) if sens > 0 else \
        c.fleche(3.6, 7.15, 2.4, 7.15, color='#f1c40f', lw=1.5, taille=10)
    if pac:
        c.fleche(-0.3, 2.0, 0.9, 2.0, color='#5dade2', lw=2.5, taille=12)
        c.texte(0.05, 2.25, "H₂", color='#5dade2', fontsize=11, fontweight='bold')
        c.fleche(10.3, 2.0, 9.1, 2.0, color='#e74c3c', lw=2.5, taille=12)
        c.texte(9.95, 2.25, "O₂", color='#e74c3c', fontsize=11, ha='right', fontweight='bold')
        c.fleche(9.1, 3.8, 10.3, 3.8, color='#aed6f1', lw=2.5, taille=12)
        c.texte(9.95, 4.05, "H₂O", color='#aed6f1', fontsize=10, ha='right')
        c.texte(5.0, 4.85, "H⁺ traverse la membrane", color='#e74c3c', fontsize=9, ha='center')
    else:
        c.texte(3.0, 4.85, "cations (rouges) → cathode", color='#e74c3c', fontsize=8.5, ha='center')
        c.texte(7.0, 4.85, "anions (bleus) → anode", color='#3498db', fontsize=8.5, ha='center')
    if not actif:
        c.texte(5.0, 5.95, "accumulateur complètement chargé" if md['appareil'] == 'chargeur' else "réactif épuisé : plus de courant !", color='#e74c3c', fontsize=11, ha='center',
                fontweight='bold')
    c.fin()

    # --- Barres du bilan de matière
    esp = md['especes']
    c_b.debut()
    for j, (k, nom, co) in enumerate(esp):
        xb_ = 0.06 + j * (0.92 / len(esp))
        w = 0.92 / len(esp) * 0.7
        h = 0.80 * min(n[k] / (1.5 * max(INIT[q] for q, _, _ in esp)), 1.0)
        col = '#e74c3c' if co < 0 else '#2ecc71'
        c_b.rectangle(xb_, 0.10, w, h, facecolor=col, alpha=0.85)
        c_b.texte(xb_ + w / 2, 0.04, nom, color=col, fontsize=9.5, ha='center', fontweight='bold')
        c_b.texte(xb_ + w / 2, 0.12 + h, fmt(n[k], 3), color='white', fontsize=8.5, ha='center')
    c_b.texte(0.5, 0.97, "rouge : consommé  vert : formé", color='#ccc', fontsize=8.5, ha='center', va='top')
    c_b.fin()

    # --- Panneau
    c_i.debut()
    T = ax_i.transAxes
    ne_tot = etat['Q'] / F_
    th = etat['t'] / 3600
    lignes = [(etat['mode'], '#f1c40f', 12, 'bold', False)]
    for d_ in md['demi'][:2]:
        lignes.append((d_, 'white', 10.5, 'normal', True))
    lignes += [
        ("Équation bilan :", '#ccc', 9.5, 'normal', False),
        (md['demi'][2].replace('Bilan : ', ''), '#2ecc71', 10.5, 'normal', True),
        ("Les électrons n'apparaissent pas dans le bilan :", '#ccc', 9.5, 'normal', False),
        ("ils passent par le circuit extérieur.", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Bilan de matière", '#f1c40f', 11, 'bold', False),
        (r"$Q = I \times \Delta t \qquad n(e^-) = \dfrac{Q}{F}$", 'white', 13, 'normal', True),
        (f"Δt = {fmt(th, 2)} h   I = {fmt(I, 1)} A", '#ccc', 10, 'normal', False),
        (f"Q = {fmt(etat['Q'], 0)} C = {fmt(etat['Q'] / 3600, 2)} A·h", 'white', 10, 'normal', False),
        (f"n(e⁻) = {fmt(etat['Q'], 0)} / 96 500 = {fmt(ne_tot, 4)} mol", 'white', 10, 'normal', False),
    ]
    if etat['mode'].startswith('Accu'):
        lignes.append((f"capacité restante : {fmt(2 * n['Pb'] * F_ / 3600, 1)} A·h", '#2ecc71', 10, 'bold', False))
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.03, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.062 if maths else 0.045
    c_i.fin()

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(mode=0, I=1.0, re=False):
    if list(MODES).index(etat['mode']) != mode:
        radio.set_active(mode)
    if sl_I.val != I:
        sl_I.set_val(I)
    if re:
        reinit()

ETAPES = [
    dict(titre="1. La pile Daniell",
         texte="Une lame de zinc plonge dans une solution de Zn²⁺, une lame de cuivre dans une solution de Cu²⁺. "
               "Reliées par un circuit, elles font circuler des électrons du zinc vers le cuivre.",
         eq=r"$\mathrm{Zn\ (-)} \longrightarrow e^- \longrightarrow \mathrm{Cu\ (+)}$",
         action=lambda: regler(0, re=True), cible=lambda: (ax, 3.0, 6.6), duree=12),
    dict(titre="2. L'oxydation à l'anode",
         texte="Le zinc perd des électrons : il est oxydé. La lame de zinc s'use et des ions Zn²⁺ passent en "
               "solution.",
         eq=r"$\mathrm{Zn \rightarrow Zn^{2+} + 2e^-}$",
         cible=lambda: (ax, 1.25, 3.0), duree=11),
    dict(titre="3. La réduction à la cathode",
         texte="Les ions Cu²⁺ captent les électrons : ils sont réduits et du cuivre se dépose. La solution bleue se "
               "décolore peu à peu.",
         eq=r"$\mathrm{Cu^{2+} + 2e^- \rightarrow Cu}$",
         action=lambda: regler(0, I=1.5), cible=lambda: (ax, 8.75, 3.0), duree=12),
    dict(titre="4. L'équation bilan",
         texte="On additionne les deux demi-équations : les électrons échangés ne figurent pas dans le bilan, ils "
               "circulent dans le circuit extérieur. Les ions circulent dans le pont salin.",
         eq=r"$\mathrm{Zn + Cu^{2+} \rightarrow Zn^{2+} + Cu}$",
         cible=lambda: (ax_i, 0.4, 0.66, 'axes'), duree=12),
    dict(titre="5. Le bilan de matière",
         texte="La charge électrique débitée donne la quantité d'électrons échangés. Il faut 2 électrons pour "
               "consommer un ion Cu²⁺.",
         eq=r"$n(e^-) = \dfrac{I \times \Delta t}{F} \qquad n(\mathrm{Cu^{2+}})_{consommé} = \dfrac{n(e^-)}{2}$",
         action=lambda: regler(0, I=1.0, re=True), cible=lambda: (ax_i, 0.5, 0.33, 'axes'), duree=13),
    dict(titre="6. L'accumulateur au plomb : décharge",
         texte="En décharge, l'accumulateur fonctionne comme une pile : le plomb et le dioxyde de plomb sont "
               "consommés, du sulfate de plomb se forme sur les deux électrodes.",
         eq=r"$\mathrm{Pb + PbO_2 + 4H^+ + 2SO_4^{2-} \rightarrow 2PbSO_4 + 2H_2O}$",
         action=lambda: regler(1, I=5.0, re=True), cible=lambda: (ax_b, 0.5, 0.4, 'axes'), duree=13),
    dict(titre="7. L'accumulateur au plomb : charge",
         texte="Un chargeur impose le sens du courant : les électrons circulent en sens inverse et la réaction est "
               "inversée. Les réactifs sont régénérés.",
         eq=r"$\mathrm{2PbSO_4 + 2H_2O \rightarrow Pb + PbO_2 + 4H^+ + 2SO_4^{2-}}$",
         action=lambda: regler(2, I=5.0), cible=lambda: (ax, 3.0, 7.0), duree=13),
    dict(titre="8. La pile à combustible",
         texte="Le dihydrogène est oxydé à l'anode, le dioxygène réduit à la cathode. Les ions H⁺ traversent la "
               "membrane. Seule de l'eau est produite, tant qu'on apporte les réactifs.",
         eq=r"$\mathrm{2H_2 + O_2 \rightarrow 2H_2O} \qquad 1\ \mathrm{mol\ H_2O} : 1\ \mathrm{mol\ H_2}, 2\ \mathrm{mol}\ e^-$",
         action=lambda: regler(3, I=3.0), cible=lambda: (ax, 5.0, 2.5), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Pile Daniell : où a lieu l'oxydation ? Dans quel sens vont les électrons ?
# 2. Pourquoi la solution de sulfate de cuivre se décolore-t-elle ?
# 3. Déchargez puis rechargez l'accumulateur : que deviennent les électrodes ?
# 4. Pile à combustible : quelle quantité de H₂ pour produire 1 mol d'eau ?
