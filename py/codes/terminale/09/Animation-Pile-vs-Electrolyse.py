# ============================================================
# PILE ET ELECTROLYSE — Comparaison cote a cote
#
# PILE DE DANIELL :
#   Anode  (-) : Zn -> Zn2+ + 2e-    electrode Zn qui s amincit
#   Cathode(+) : Cu2+ + 2e- -> Cu    depot de Cu, electrode qui grossit
#   Reaction spontanee, produit de l electricite
#
# ELECTROLYSE de KBr (solution aqueuse) :
#   Anode  (+) : 2 Br- -> Br2 + 2e-  formation de dibrome (orange)
#   Cathode(-) : 2 H2O + 2e- -> H2 + 2 OH-  degagement H2
#   Reaction forcee par le generateur
#
# Dans les DEUX cas, dans le circuit exterieur, les electrons vont
# de l'ANODE (oxydation, qui les libere) vers la CATHODE (reduction).
#
# Niveau : Terminale, STL, BTS
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : animation fluide (blitting, temps réel) ;
#   électrolyse corrigée : générateur (+) relié à l'anode, électrons de
#   l'anode vers la cathode dans le circuit extérieur
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox
import matplotlib.gridspec as gridspec

# Couleurs
COL_ZN    = '#95a5a6'   # gris  : zinc
COL_CU    = '#c0611a'   # cuivre
COL_ZN2   = '#bdc3c7'   # ions Zn2+
COL_CU2   = '#e67e22'   # ions Cu2+
COL_BR    = '#e55039'   # ions Br- / Br2
COL_BR2   = '#ca6f1e'   # dibrome
COL_H2    = '#85c1e9'   # bulles H2
COL_ELEC  = '#f1c40f'   # electrons
COL_FIL   = '#bdc3c7'   # fil
COL_PONT  = '#6c3483'   # pont salin

DUREE_REACTION = 15.0   # secondes (à vitesse 1) pour un avancement complet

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
# FIGURE
# ============================================================

fig = plt.figure(figsize=(17, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(1, 2, figure=fig,
                       left=0.02, right=0.99,
                       top=0.90, bottom=0.35,
                       wspace=0.06)

ax_pile = fig.add_subplot(gs[0, 0])
ax_elec = fig.add_subplot(gs[0, 1])

for ax in [ax_pile, ax_elec]:
    ax.set_facecolor('#060612')
    ax.axis('off')
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

ax_sv  = fig.add_axes([0.30, 0.08, 0.22, 0.025])
ax_sv.set_facecolor('#0d0d20')
sl_v = Slider(ax_sv, 'Vitesse anim.', 0.5, 3.0,
              valinit=1.0, valstep=0.1, color='#2ecc71')
sl_v.label.set_color('white')
sl_v.valtext.set_color('white')
anim.curseur(sl_v)

ax_btn  = fig.add_axes([0.57, 0.05, 0.08, 0.07])
ax_rst  = fig.add_axes([0.67, 0.05, 0.08, 0.07])
btn     = sans_blit(Button, ax_btn,  'Pause', color='#1a1a2e', hovercolor='#2a2a4e')
btn_rst = sans_blit(Button, ax_rst,  'Reset', color='#1a1a2e', hovercolor='#2a2a4e')
btn.label.set_color('white')
btn_rst.label.set_color('white')

etat = {'t': 0.0, 'rx': 0.0, 'pause': False}

# ============================================================
# UTILITAIRES (décor fixe)
# ============================================================

def rect(ax, x, y, w, h, col, alpha=0.9, ec='white', lw=1.2, zo=3):
    ax.add_patch(patches.Rectangle((x, y), w, h, facecolor=col, edgecolor=ec,
                                   linewidth=lw, alpha=alpha, zorder=zo))

def txt(ax, x, y, s, col='white', fs=9, fw='normal', ha='center', va='center',
        bbox=None, zo=8):
    ax.text(x, y, s, color=col, fontsize=fs, fontweight=fw, ha=ha, va=va,
            bbox=bbox, zorder=zo)

def fleche(ax, x1, y1, x2, y2, col, lw=2.0, zo=7):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=col, lw=lw, mutation_scale=16),
                zorder=zo)

# Éléments animés (redessinés à chaque image) : un calque par schéma
c_pile, c_elec = Calque(anim, ax_pile), Calque(anim, ax_elec)

def ion(c, x, y, label, col, r=0.115, fs=5.5, alpha=0.92, coul_txt='white'):
    """Ion (disque + étiquette) dans un calque."""
    c.polygone(np.column_stack([x + r*np.cos(CERCLE), y + r*np.sin(CERCLE)]),
               facecolor=col, edgecolor='white', lw=0.8, alpha=alpha, zorder=5)
    c.texte(x, y, label, color=coul_txt, fontsize=fs, fontweight='bold',
            ha='center', va='center', zorder=9)

CERCLE = np.linspace(0, 2*np.pi, 20)

def electrons_sur_fil(c, chemin_x, chemin_y, t, n=7):
    """Électrons répartis sur un chemin, avançant avec le temps t."""
    segs, L_tot = [], 0.0
    for i in range(len(chemin_x)-1):
        l = np.hypot(chemin_x[i+1] - chemin_x[i], chemin_y[i+1] - chemin_y[i])
        segs.append((l, chemin_x[i], chemin_y[i], chemin_x[i+1], chemin_y[i+1]))
        L_tot += l
    for i in range(n):
        pos = ((i/n + t * 0.075) % 1.0) * L_tot
        cur = 0.0
        for (l, xa, ya, xb, yb) in segs:
            if cur + l >= pos:
                f = (pos - cur) / l
                ion(c, xa + f*(xb - xa), ya + f*(yb - ya), 'e-', COL_ELEC, r=0.10,
                    alpha=0.95, coul_txt='#0a0a18')
                break
            cur += l

# ============================================================
# PILE DE DANIELL
# ============================================================

def decor_pile():
    ax = ax_pile
    txt(ax, 5, 9.65, "PILE DE DANIELL", col='#f1c40f', fs=13, fw='bold')
    txt(ax, 5, 9.15, "Reaction SPONTANEE  --  produit de l electricite", col='#aaaaaa', fs=8.5)
    ax.add_patch(patches.FancyBboxPatch((0.3, 1.4), 4.1, 3.7, boxstyle='round,pad=0.05',
                 facecolor='#0d2840', edgecolor='#5d9ec7', lw=1.5, alpha=0.6, zorder=1))
    ax.add_patch(patches.FancyBboxPatch((5.6, 1.4), 4.1, 3.7, boxstyle='round,pad=0.05',
                 facecolor='#3d1a00', edgecolor='#c0611a', lw=1.5, alpha=0.6, zorder=1))
    txt(ax, 2.35, 1.65, "Solution ZnSO4", col='#74b9ff', fs=7.5)
    txt(ax, 7.65, 1.65, "Solution CuSO4", col='#e67e22', fs=7.5)
    ax.add_patch(patches.FancyBboxPatch((3.9, 2.8), 2.2, 0.60, boxstyle='round,pad=0.05',
                 facecolor=COL_PONT, edgecolor='white', lw=1.5, alpha=0.85, zorder=3))
    txt(ax, 5.0, 3.10, "Pont salin (KCl)", col='white', fs=7.5, fw='bold')
    txt(ax, 2.0, 5.05, "ANODE", col='#aaa', fs=7.5, fw='bold')
    txt(ax, 8.0, 5.05, "CATHODE", col='#aaa', fs=7.5, fw='bold')
    txt(ax, 0.45, 5.50, "Pole —", col='#e74c3c', fs=10, fw='bold', ha='left')
    txt(ax, 9.55, 5.50, "Pole +", col='#2ecc71', fs=10, fw='bold', ha='right')
    ax.plot([2.0, 2.0, 5.0, 5.0, 8.0, 8.0], [5.15, 7.5, 7.5, 7.5, 7.5, 5.15],
            color=COL_FIL, lw=2.5, zorder=3)
    xr = np.array([3.5,3.7,3.9,4.1,4.3,4.5,4.7,4.9,5.1,5.3,5.5,5.7])
    yr = np.array([7.5,7.85,7.15,7.85,7.15,7.85,7.15,7.85,7.15,7.85,7.15,7.5])
    ax.plot(xr, yr, color='#f39c12', lw=2.5, zorder=4)
    txt(ax, 5.0, 8.10, "Recepteur (R)", col='#f39c12', fs=8)
    fleche(ax, 2.0, 5.5, 2.0, 6.5, COL_ELEC)
    fleche(ax, 3.8, 7.5, 5.5, 7.5, COL_ELEC)
    fleche(ax, 8.0, 6.5, 8.0, 5.5, COL_ELEC)
    txt(ax, 5.0, 7.80, "sens e-", col=COL_ELEC, fs=8, fw='bold')
    fleche(ax, 5.5, 7.5, 3.8, 7.5, '#e74c3c')
    txt(ax, 4.65, 7.20, "courant I", col='#e74c3c', fs=7.5)
    txt(ax, 2.0, 1.10, "Zn -> Zn2+ + 2e-  (OXYDATION)", col=COL_ZN, fs=7.5, fw='bold',
        bbox=dict(boxstyle='round,pad=0.25', facecolor='#0a0a18', edgecolor=COL_ZN, alpha=0.9))
    txt(ax, 8.0, 1.10, "Cu2+ + 2e- -> Cu  (REDUCTION)", col=COL_CU, fs=7.5, fw='bold',
        bbox=dict(boxstyle='round,pad=0.25', facecolor='#0a0a18', edgecolor=COL_CU, alpha=0.9))

POS_ZN = [(0.55 + ((i * 137) % 37) / 37 * 3.3, 1.80 + ((i * 97) % 27) / 27 * 2.7)
          for i in range(12)]
POS_CU = [(5.75 + ((i * 113) % 37) / 37 * 3.2, 1.80 + ((i * 79) % 27) / 27 * 2.7)
          for i in range(11)]

def animer_pile(rx, t):
    c = c_pile
    w_zn = max(0.65 - 0.42 * rx, 0.18)              # le zinc s'amincit
    c.rectangle(2.0 - w_zn/2, 1.55, w_zn, 3.3, facecolor=COL_ZN, edgecolor='white',
                lw=1.2, alpha=0.9, zorder=4)
    c.texte(2.0, 3.20, "Zn", color='white', fontsize=11, fontweight='bold',
            ha='center', va='center', zorder=8)
    w_cu = 0.65 + 0.58 * rx                         # dépôt de cuivre
    c.rectangle(8.0 - w_cu/2, 1.55, w_cu, 3.3, facecolor=COL_CU, edgecolor='white',
                lw=1.2, alpha=0.9, zorder=4)
    c.texte(8.0, 3.20, "Cu", color='white', fontsize=11, fontweight='bold',
            ha='center', va='center', zorder=8)
    electrons_sur_fil(c, [2.0, 2.0, 8.0, 8.0], [5.15, 7.5, 7.5, 5.15], t)
    for i in range(max(int(2 + 10 * rx), 2)):        # Zn2+ apparaissent
        xi, yi = POS_ZN[i]
        ion(c, xi + 0.10 * np.sin(t * 0.3 + i), np.clip(yi, 1.75, 4.85), "Zn2+",
            COL_ZN2, r=0.13, fs=5)
    for i in range(max(int(11 - 10 * rx), 1)):       # Cu2+ disparaissent
        xi, yi = POS_CU[i]
        ion(c, xi + 0.10 * np.sin(t * 0.3 + i + 3), np.clip(yi, 1.75, 4.85), "Cu2+",
            COL_CU2, r=0.13, fs=5)

# ============================================================
# ELECTROLYSE
# ============================================================

def decor_electrolyse():
    ax = ax_elec
    txt(ax, 5, 9.65, "ELECTROLYSE DE KBr", col='#74b9ff', fs=13, fw='bold')
    txt(ax, 5, 9.15, "Reaction FORCEE  --  consomme de l electricite", col='#aaaaaa', fs=8.5)
    ax.add_patch(patches.FancyBboxPatch((0.5, 1.4), 9.0, 3.7, boxstyle='round,pad=0.05',
                 facecolor='#1a1a40', edgecolor='#7fb3d3', lw=1.5, alpha=0.55, zorder=1))
    txt(ax, 5.0, 1.65, "Solution KBr   (K+  +  Br-)", col='#7fb3d3', fs=8)
    rect(ax, 1.65, 1.55, 0.50, 3.3, '#555555', zo=4)
    txt(ax, 1.90, 3.20, "C", col='white', fs=11, fw='bold')
    rect(ax, 7.85, 1.55, 0.50, 3.3, COL_CU, zo=4)
    txt(ax, 8.10, 3.20, "Cu", col='white', fs=11, fw='bold')
    txt(ax, 1.90, 5.05, "ANODE", col='#aaa', fs=7.5, fw='bold')
    txt(ax, 8.10, 5.05, "CATHODE", col='#aaa', fs=7.5, fw='bold')
    txt(ax, 0.45, 5.50, "Pole +", col='#e74c3c', fs=10, fw='bold', ha='left')
    txt(ax, 9.55, 5.50, "Pole —", col='#2ecc71', fs=10, fw='bold', ha='right')
    ax.plot([1.90, 1.90, 5.0, 5.0, 8.10, 8.10], [5.15, 7.5, 7.5, 7.5, 7.5, 5.15],
            color=COL_FIL, lw=2.5, zorder=3)
    ax.add_patch(patches.Circle((5.0, 7.5), 0.52, facecolor='#0d0d30', edgecolor='#74b9ff',
                                linewidth=2.0, zorder=4))
    txt(ax, 5.0, 7.5, "G", col='#74b9ff', fs=12, fw='bold')
    # Le pôle + du générateur est relié à l'ANODE (à gauche)
    txt(ax, 4.35, 7.5, "+", col='#e74c3c', fs=16, fw='bold')
    txt(ax, 5.65, 7.5, "—", col='#2ecc71', fs=14, fw='bold')
    txt(ax, 5.0, 8.15, "Generateur", col='#74b9ff', fs=8)
    # Électrons : anode -> pôle + du générateur ; pôle - -> cathode
    fleche(ax, 1.90, 5.5, 1.90, 6.5, COL_ELEC)
    fleche(ax, 3.2, 7.5, 4.45, 7.5, COL_ELEC)
    fleche(ax, 5.55, 7.5, 6.8, 7.5, COL_ELEC)
    fleche(ax, 8.10, 6.5, 8.10, 5.5, COL_ELEC)
    txt(ax, 6.9, 7.80, "sens e-", col=COL_ELEC, fs=8, fw='bold')
    # Courant (sens conventionnel) : du pôle + vers l'anode
    fleche(ax, 4.45, 7.2, 3.2, 7.2, '#e74c3c')
    txt(ax, 3.85, 6.95, "courant I", col='#e74c3c', fs=7.5)
    txt(ax, 1.90, 1.10, "2 Br- -> Br2 + 2e-  (OXYDATION)", col=COL_BR, fs=7.5, fw='bold',
        bbox=dict(boxstyle='round,pad=0.25', facecolor='#0a0a18', edgecolor=COL_BR, alpha=0.9))
    txt(ax, 8.10, 1.10, "2H2O + 2e- -> H2 + 2OH-  (REDUCTION)", col=COL_H2, fs=7.5, fw='bold',
        bbox=dict(boxstyle='round,pad=0.25', facecolor='#0a0a18', edgecolor=COL_H2, alpha=0.9))

POS_BR = [(9.2 - ((i * 113) % 70) / 70 * 7.5, 1.80 + ((i * 97) % 30) / 30 * 2.7)
          for i in range(11)]
POS_K  = [(1.0 + ((i * 79) % 60) / 60 * 7.5, 1.85 + ((i * 61) % 28) / 28 * 2.7)
          for i in range(7)]

def animer_electrolyse(rx, t):
    c = c_elec
    if rx > 0.05:                                    # coloration orange (Br2)
        c.rectangle(0.5, 1.4, min(3.5 * rx + 0.5, 4.5), 3.7, facecolor=COL_BR2,
                    alpha=0.20 * rx, zorder=2)
    electrons_sur_fil(c, [1.90, 1.90, 4.48, 5.52, 8.10, 8.10],
                      [5.15, 7.50, 7.50, 7.50, 7.50, 5.15], t)
    for i in range(max(int(11 - 10 * rx), 1)):       # Br- migrent vers l'anode
        xi, yi = POS_BR[i]
        ion(c, np.clip(xi - rx * 2.5, 1.90, 9.20), np.clip(yi, 1.75, 4.85), "Br-", COL_BR)
    for i in range(7):                               # K+ migrent vers la cathode
        xi, yi = POS_K[i]
        ion(c, np.clip(xi + rx * 2.5, 1.0, 9.2), np.clip(yi, 1.75, 4.85), "K+",
            '#f39c12', r=0.105)
    n_br2 = int(rx * 9)                              # Br2 à l'anode
    for i in range(n_br2):
        ph = (i / max(n_br2, 1) + t * 0.0625) % 1.0
        ion(c, 1.55 + 0.45 * np.sin(i * 2.1), 1.55 + ph * 3.0, "Br2", COL_BR2, r=0.13,
            fs=4.5, alpha=max(0.3, 1.0 - ph * 0.7))
    n_h2 = int(rx * 8)                               # bulles de H2 à la cathode
    for i in range(n_h2):
        ph = (i / max(n_h2, 1) + t * 0.069) % 1.0
        ion(c, 8.45 + 0.40 * np.sin(i * 1.7), 1.55 + ph * 3.0, "H2", COL_H2, r=0.11,
            fs=4.5, alpha=max(0.3, 1.0 - ph * 0.7), coul_txt='#0a0a18')
    n_oh = int(rx * 7)                               # OH- formés à la cathode
    for i in range(n_oh):
        ph = (i / max(n_oh, 1) + t * 0.0375) % 1.0
        ion(c, 8.8 + 0.5 * np.sin(i * 1.3 + ph * 2),
            np.clip(1.80 + ((i * 83) % 27) / 27 * 2.8, 1.75, 4.85), "OH-", '#27ae60', fs=5)

# ============================================================
# TABLEAU COMPARATIF
# ============================================================

def dessiner_tableau():
    fig.add_artist(plt.Line2D([0.502, 0.502], [0.135, 0.93], transform=fig.transFigure,
                              color='#444', lw=2, linestyle='--'))
    comparaison = [
        ("Energie",     "Produit de l electricite",     "Consomme de l electricite"),
        ("Reaction",    "Spontanee",                     "Forcee par le generateur"),
        ("Anode",       "Pole (-)   Zn -> Zn2+ + 2e-",  "Pole (+)   2Br- -> Br2 + 2e-"),
        ("Cathode",     "Pole (+)   Cu2+ + 2e- -> Cu",   "Pole (-)   2H2O+2e- -> H2+2OH-"),
        ("Sens e-",     "Anode (-) -> Cathode (+)",      "Anode (+) -> generateur -> Cathode (-)"),
    ]
    y0, dy = 0.135, 0.030
    fig.text(0.25, y0 + len(comparaison)*dy + 0.008, "PILE", ha='center', color='#f1c40f',
             fontsize=10, fontweight='bold')
    fig.text(0.75, y0 + len(comparaison)*dy + 0.008, "ELECTROLYSE", ha='center',
             color='#74b9ff', fontsize=10, fontweight='bold')
    for i, (prop, txt_p, txt_e) in enumerate(reversed(comparaison)):
        y = y0 + i * dy
        fig.text(0.01, y + dy/2, prop + " :", ha='left', va='center', color='#aaa',
                 fontsize=8, fontweight='bold')
        fig.text(0.25, y + dy/2, txt_p, ha='center', va='center', color='#f1c40f', fontsize=8)
        fig.text(0.75, y + dy/2, txt_e, ha='center', va='center', color='#74b9ff', fontsize=8)
        fig.add_artist(plt.Line2D([0.01, 0.99], [y, y], transform=fig.transFigure,
                                  color='#222', lw=0.8))

decor_pile()
decor_electrolyse()
dessiner_tableau()

# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    if not etat['pause']:
        etat['t'] += dt * sl_v.val
        etat['rx'] = min(etat['t'] / DUREE_REACTION, 1.0)
    for c in (c_pile, c_elec):
        c.debut()
    animer_pile(etat['rx'], etat['t'])
    animer_electrolyse(etat['rx'], etat['t'])
    for c in (c_pile, c_elec):
        c.fin()
    titre.set_text("Pile de Daniell  vs  Electrolyse de KBr   —   "
                   "Avancement : " + f"{etat['rx']:.0%}")

def on_btn(event):
    etat['pause'] = not etat['pause']
    btn.label.set_text('Play' if etat['pause'] else 'Pause')
    anim.tout_redessiner()

def on_reset(event):
    etat['t']  = 0.0
    etat['rx'] = 0.0

btn.on_clicked(on_btn)
btn_rst.on_clicked(on_reset)

anim.ajouter(titre)
update(0.0)
anim.lancer(update)

# ============================================================
# PISTES D EXPLORATION
# ============================================================
# 1. PILE : regarder le zinc s amincir progressivement
#    et le depot de cuivre s epaissir sur la cathode.
#    Les ions Cu2+ disparaissent de la solution au fil du temps.
#    Les ions Zn2+ s accumulent dans la solution gauche.
#
# 2. ELECTROLYSE : les ions Br- migrent vers l anode (+)
#    et se transforment en Br2 (coloration orange de la solution).
#    Les ions K+ migrent vers la cathode (-).
#    H2 se degage a la cathode (bulles bleues).
#
# 3. Dans les deux cas : ANODE = OXYDATION, CATHODE = REDUCTION
#    et les electrons vont de l'anode vers la cathode dans le circuit
#    exterieur. Mais la polarite est inversee !
#    Pile : anode = pole -  /  Electrolyse : anode = pole +
#
# 4. Pile : un courant I = 0,10 A pendant 1 h fait circuler
#    Q = I.Δt = 0,10 x 3600 = 360 C, soit n(e-) = Q/F = 360/96500 = 3,7e-3 mol
#    -> masse de Cu deposee = n(e-)/2 x 63,5 = 0,12 g
