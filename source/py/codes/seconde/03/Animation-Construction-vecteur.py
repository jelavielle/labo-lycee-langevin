# ============================================================
# VECTEURS ET VARIATION DE VITESSE Delta v
# Methode chronophotographique — programme lycee
#
# Principe (programme officiel) :
#   On dispose de N positions M0, M1, M2 ... Mn (chronophoto)
#   separees d un intervalle de temps T constant.
#
#   Vecteur vitesse en Mi (approche) :
#     v_i = M(i-1)M(i+1) / (2T)
#     -> segment allant de M(i-1) a M(i+1), divise par 2T
#
#   Variation de vitesse :
#     Delta v_i = v(i+1) - v(i)
#     -> construction : placer v(i) et v(i+1) a la meme origine
#        Delta v relie le bout de v(i) au bout de v(i+1)
#
# Mouvements : rectiligne uniforme, accelere, decelere,
#              circulaire uniforme, parabolique
#
# Niveau : Seconde, Premiere, Terminale, STI2D
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : la figure n'est redessinée que lorsqu'on agit
#   sur un curseur ou un bouton (plus de calcul inutile 10 fois par seconde)
# ============================================================

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.widgets import Slider, Button, RadioButtons
import matplotlib.gridspec as gridspec

# ============================================================
# TRAJECTOIRES
# ============================================================

def traj_rectiligne_uniforme(t):
    return 2.0*t, np.zeros_like(t), 2.0*np.ones_like(t), np.zeros_like(t)

def traj_rectiligne_accelere(t):
    a = 0.6
    return 0.5*a*t**2, np.zeros_like(t), np.maximum(a*t, 0.2), np.zeros_like(t)

def traj_rectiligne_decelere(t):
    v0=4.0; a=-0.6
    vx = np.maximum(v0+a*t, 0.1)
    return v0*t+0.5*a*t**2, np.zeros_like(t), vx, np.zeros_like(t)

def traj_circulaire_uniforme(t):
    R=3.0; w=0.7
    return R*np.cos(w*t), R*np.sin(w*t), -R*w*np.sin(w*t), R*w*np.cos(w*t)

def traj_parabolique(t):
    v0x=3.0; v0y=5.0; g=4.0
    return v0x*t, v0y*t-0.5*g*t**2, v0x*np.ones_like(t), v0y-g*t

MOUVEMENTS = {
    'Rectiligne uniforme'  : {'fn': traj_rectiligne_uniforme,  't_max': 5.0,
                               'col': '#3498db', 'T': 0.40,
                               'info': 'v constant => Delta v = 0 => pas de force'},
    'Rectiligne accelere'  : {'fn': traj_rectiligne_accelere,  't_max': 5.0,
                               'col': '#2ecc71', 'T': 0.45,
                               'info': 'Delta v dans le sens du mouvement => acceleration'},
    'Rectiligne decelere'  : {'fn': traj_rectiligne_decelere,  't_max': 5.0,
                               'col': '#e67e22', 'T': 0.40,
                               'info': 'Delta v oppose au mouvement => deceleration'},
    'Circulaire uniforme'  : {'fn': traj_circulaire_uniforme,  't_max': 8.0,
                               'col': '#9b59b6', 'T': 0.50,
                               'info': 'Delta v vers le centre => force centripete'},
    'Parabolique'          : {'fn': traj_parabolique,           't_max': 2.4,
                               'col': '#e74c3c', 'T': 0.22,
                               'info': 'Delta v vertical vers le bas => seule la pesanteur'},
}

INIT = 'Circulaire uniforme'

# ============================================================
# FIGURE
# ============================================================

fig = plt.figure(figsize=(17, 9))
fig.patch.set_facecolor('#0a0a18')
titre_fig = fig.suptitle("", fontsize=12, fontweight='bold', color='white')

gs = gridspec.GridSpec(1, 2, figure=fig,
                       left=0.03, right=0.99,
                       top=0.91, bottom=0.22,
                       wspace=0.08)

ax_traj  = fig.add_subplot(gs[0, 0])
ax_expli = fig.add_subplot(gs[0, 1])
for ax in [ax_traj, ax_expli]:
    ax.set_facecolor('#080818')

# Sliders
ax_si = fig.add_axes([0.08, 0.13, 0.25, 0.025])
ax_sT = fig.add_axes([0.08, 0.08, 0.25, 0.025])
ax_sk = fig.add_axes([0.08, 0.03, 0.25, 0.025])
for a in [ax_si, ax_sT, ax_sk]:
    a.set_facecolor('#0d0d20')

sl_i  = Slider(ax_si, 'Point etudie i', 1, 8, valinit=4, valstep=1,   color='#f1c40f')
sl_T  = Slider(ax_sT, 'Periode T (s)',  0.1, 1.0, valinit=0.5, valstep=0.05, color='#74b9ff')
sl_k  = Slider(ax_sk, 'Echelle vect.',  0.3, 3.0, valinit=1.0, valstep=0.1,  color='#2ecc71')
for sl in [sl_i, sl_T, sl_k]:
    sl.label.set_color('white'); sl.valtext.set_color('white')

# Radio mouvement
ax_radio = fig.add_axes([0.37, 0.01, 0.20, 0.18])
ax_radio.set_facecolor('#0d0d20')
ax_radio.set_title("Mouvement", fontsize=8, color='white')
radio = RadioButtons(ax_radio, list(MOUVEMENTS.keys()), active=list(MOUVEMENTS.keys()).index(INIT), activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_fontsize(8.5); lbl.set_color('white')

# Boutons etapes
ax_b0 = fig.add_axes([0.61, 0.13, 0.09, 0.05])
ax_b1 = fig.add_axes([0.71, 0.13, 0.09, 0.05])
ax_b2 = fig.add_axes([0.81, 0.13, 0.09, 0.05])
ax_b3 = fig.add_axes([0.91, 0.13, 0.08, 0.05])
ax_b4 = fig.add_axes([0.61, 0.07, 0.09, 0.05])
ax_b5 = fig.add_axes([0.71, 0.07, 0.09, 0.05])
ax_b6 = fig.add_axes([0.81, 0.07, 0.09, 0.05])
ax_rst= fig.add_axes([0.91, 0.03, 0.08, 0.05])

btn0 = Button(ax_b0, '0-Points',   color='#0d1a2d', hovercolor='#1a3a5a')
btn1 = Button(ax_b1, '1-v(i)',     color='#1a1a00', hovercolor='#3a3a00')
btn2 = Button(ax_b2, '2-v(i+1)',   color='#1a0000', hovercolor='#3a0000')
btn3 = Button(ax_b3, '3-Translat.',color='#0d001a', hovercolor='#1a003a')
btn4 = Button(ax_b4, '4-Tracer-vi',color='#1a0800', hovercolor='#3a1500')
btn5 = Button(ax_b5, '5-Delta v',   color='#001a00', hovercolor='#003a00')
btn6 = Button(ax_b6, '6-Force F',   color='#2d0020', hovercolor='#5a0040')
btn_rst = Button(ax_rst, 'Reset',   color='#1a1a1a', hovercolor='#3a3a3a')

for b,c in [(btn0,'#74b9ff'),(btn1,'#f1c40f'),(btn2,'#e74c3c'),
             (btn3,'#ff9999'),(btn4,'#f39c12'),(btn5,'#2ecc71'),
             (btn6,'#fd79a8'),(btn_rst,'white')]:
    b.label.set_color(c)

etat = {'mouvement': INIT, 'etape': 0}

# ============================================================
# UTILITAIRES VECTEURS
# ============================================================

def fleche(ax, x0, y0, dx, dy, col, lw=2.5, label='', loff=(0.15,0.15),
           alpha=1.0, ls='-', ms=16, zorder=6):
    if abs(dx)+abs(dy) < 1e-6: return
    ax.annotate("", xy=(x0+dx, y0+dy), xytext=(x0, y0),
                arrowprops=dict(arrowstyle='->', color=col, lw=lw,
                                linestyle=ls, mutation_scale=ms),
                alpha=alpha, zorder=zorder)
    if label:
        ax.text(x0+dx+loff[0], y0+dy+loff[1], label,
                color=col, fontsize=10, fontweight='bold',
                ha='center', va='center', zorder=zorder+1)

# ============================================================
# CALCUL DES POINTS CHRONOPHOTOGRAPHIQUES
# ============================================================

def get_points(mouvement, T, n_pts=11):
    """Retourne les N positions chronophotographiques."""
    mv = MOUVEMENTS[mouvement]
    fn = mv['fn']
    t_max = mv['t_max']
    # On centre les points sur la trajectoire
    t_start = t_max * 0.05
    t_vals  = np.array([t_start + k*T for k in range(n_pts)])
    t_vals  = t_vals[t_vals <= t_max * 0.95]
    xs, ys, vxs, vys = fn(t_vals)
    return xs, ys, t_vals


def vitesse_chrono(xs, ys, i, T):
    """
    Vecteur vitesse au point i par la methode des milieux :
    v_i = (M(i+1) - M(i-1)) / (2T)
    Retourne (dvx, dvy) = le vecteur deplacement M(i-1)->M(i+1)
    (non divise par 2T pour l affichage — on utilise l echelle)
    """
    if i <= 0 or i >= len(xs)-1:
        return None
    dvx = xs[i+1] - xs[i-1]
    dvy = ys[i+1] - ys[i-1]
    return dvx, dvy   # proportionnel a v_i * 2T


# ============================================================
# DESSIN PRINCIPAL
# ============================================================

# ============================================================
# TEXTES PEDAGOGIQUES PAR ETAPE
# ============================================================

# ============================================================
# ETAPES PEDAGOGIQUES (7 etapes)
# ============================================================
# Construction de Delta v = v(i+1) - v(i)
# Methode papier : tout se construit EN M(i), bout a bout
#
# Etape 0 : chronophoto
# Etape 1 : v(i) en M(i)
# Etape 2 : v(i+1) en M(i+1)
# Etape 3 : recopier v(i+1) en M(i)  [pointille]
# Etape 4 : au bout de v(i+1) recopie, tracer -v(i)
# Etape 5 : Delta v = de M(i) au bout de -v(i)
# Etape 6 : conclusion / direction de F

ETAPES = [
    ('0 -- Chronophotographie',   '#74b9ff',
     ["Points equidistants en temps (periode T).",
      "M(i-1) [bleu]  M(i) [jaune]",
      "M(i+1) [rouge]  M(i+2) [violet]",
      "",
      "Ces 4 points servent a calculer",
      "les vecteurs vitesse v(i) et v(i+1)."]),
    ('1 -- v(i) en M(i)',          '#f1c40f',
     ["Methode des milieux :",
      "",
      "  v(i) = M(i-1)M(i+1) / (2T)",
      "",
      "Tracer v(i) depuis M(i).",
      "Direction : de M(i-1) vers M(i+1).",
      "Le pointille montre la construction."]),
    ('2 -- v(i+1) en M(i+1)',      '#e74c3c',
     ["Methode des milieux :",
      "",
      "  v(i+1) = M(i)M(i+2) / (2T)",
      "",
      "Tracer v(i+1) depuis M(i+1).",
      "",
      "On a maintenant v(i) et v(i+1)",
      "sur la trajectoire."]),
    ('3 -- Translation de v(i+1)',   '#ff9999',
     ["RECOPIER v(i+1) depuis M(i) :",
      "meme direction, meme sens,",
      "meme longueur. [pointille rouge]",
      "",
      "v(i+1) recopie part de M(i).",
      "Son extremite est le point A."]),
    ('4 -- Tracer -v(i)',            '#f39c12',
     ["Depuis le point A (extremite de",
      "v(i+1) recopie), tracer -v(i) :",
      "",
      "  -v(i) : meme longueur, sens OPPOSE",
      "",
      "Son extremite est le point B.",
      "On obtient : M(i)->A->B"]),
    ('5 -- Delta v = M(i) vers B',  '#2ecc71',
     ["Delta v va de M(i) vers B.",
      "",
      "  Delta v = v(i+1) + (-v(i))",
      "           = v(i+1) - v(i)",
      "",
      "C est le vecteur fermeture",
      "du chemin M(i) -> A -> B."]),
    ('6 -- Direction de la force',  '#fd79a8',
     ["La direction de Delta v",
      "est celle de la force F.",
      "",
      "  F = m * Delta v / T",
      "",
      "  - Delta v = 0  => MRU, pas de force",
      "  - Delta v // v => acceleration",
      "  - Delta v perp. v => force centripete"]),
]


def dessiner_tout(mouvement, i_etude, T, k_scale, etape):
    ax = ax_traj
    ax.cla(); ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.12, color='#333')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlabel("x (m)", fontsize=9, color='#aaa')
    ax.set_ylabel("y (m)", fontsize=9, color='#aaa')
    ax.set_title("Chronophotographie  --  construction de Delta v",
                  fontsize=9, color='white', pad=4)

    mv  = MOUVEMENTS[mouvement]
    col = mv['col']; fn = mv['fn']

    t_full = np.linspace(0, mv['t_max'], 500)
    xf, yf, _, _ = fn(t_full)
    ax.plot(xf, yf, color=col, lw=1.2, alpha=0.18, zorder=1)

    xs, ys, _ = get_points(mouvement, T)
    n = len(xs)
    i = max(min(int(i_etude), n-3), 1)

    traj_w = xf.max()-xf.min(); traj_h = yf.max()-yf.min()
    mg = max(traj_w, traj_h)*0.20 + 0.6
    ax.set_xlim(xf.min()-mg, xf.max()+mg)
    ax.set_ylim(yf.min()-mg, yf.max()+mg)
    ax.set_aspect('equal', adjustable='box')

    seg_ref = max(np.sqrt((xs[i+1]-xs[i-1])**2+(ys[i+1]-ys[i-1])**2), 1e-6)
    taille  = max(traj_w, traj_h, 0.1)
    scale   = k_scale * taille * 0.22 / seg_ref

    vi  = vitesse_chrono(xs, ys, i,   T) if i >= 1 else None
    vip = vitesse_chrono(xs, ys, i+1, T) if i+2 < n else None

    if vi:  dvx,  dvy  = vi[0]*scale,  vi[1]*scale
    if vip: dvx2, dvy2 = vip[0]*scale, vip[1]*scale

    # ---- Points ----
    ax.plot(xs, ys, '-', color='#444', lw=0.8, alpha=0.45, zorder=2)
    cpts = {i-1:'#74b9ff', i:'#f1c40f', i+1:'#e74c3c', i+2:'#b388ff'}
    lbls = {i-1:'M(i-1)', i:'M(i)', i+1:'M(i+1)', i+2:'M(i+2)'}
    for k in range(n):
        cp = cpts.get(k, '#555')
        ms = 12 if k in cpts else 7
        ax.plot(xs[k], ys[k], 'o', color=cp, markersize=ms, zorder=4,
                markeredgecolor='white', markeredgewidth=1.0 if k in cpts else 0)
        if 0 < k < n-1:
            dxt = xs[min(k+1,n-1)]-xs[max(k-1,0)]
            dyt = ys[min(k+1,n-1)]-ys[max(k-1,0)]
            nrm = max(np.sqrt(dxt**2+dyt**2), 1e-6)
            # Label perpendiculaire, toujours du cote "exterieur" de la traj
            px = -dyt/nrm*0.38; py = dxt/nrm*0.38
        else:
            px=0.12; py=0.20
        ax.text(xs[k]+px, ys[k]+py, lbls.get(k, 'M'+str(k)),
                color=cp if k in cpts else '#444',
                fontsize=8.5 if k in cpts else 6.0,
                fontweight='bold' if k in cpts else 'normal', zorder=9)

    def lp(dx, dy, d=0.45):
        """Offset perpendiculaire gauche du vecteur."""
        nrm = max(np.sqrt(dx**2+dy**2), 1e-6)
        return (-dy/nrm*d, dx/nrm*d)

    def label_vecteur(ax, x0, y0, dx, dy, col, txt, fs=9.5, fw='bold', bg=True,
                      position='auto', dist=0.55):
        """
        Place le label au milieu du vecteur.
        position='dessus'  : decale vers le haut  (y absolu croissant)
        position='dessous' : decale vers le bas   (y absolu decroissant)
        position='auto'    : cote perpendiculaire gauche standard
        dist : ecartement lateral
        """
        xm = x0 + dx * 0.5
        ym = y0 + dy * 0.5
        if position == 'dessus':
            # Toujours vers le haut : offset (0, +dist)
            offx, offy = 0.0, dist
        elif position == 'dessous':
            # Toujours vers le bas : offset (0, -dist)
            offx, offy = 0.0, -dist
        else:
            # Perpendiculaire gauche standard
            nrm = max(np.sqrt(dx**2+dy**2), 1e-6)
            offx = -dy/nrm * dist
            offy =  dx/nrm * dist
        kw = dict(color=col, fontsize=fs, fontweight=fw,
                  ha='center', va='center', zorder=11)
        if bg:
            kw['bbox'] = dict(boxstyle='round,pad=0.18', facecolor='#080818',
                              edgecolor=col, alpha=0.92, lw=1.2)
        ax.text(xm + offx, ym + offy, txt, **kw)

    def label_point(ax, x, y, txt, col):
        """Label d un point geometrique (A, B) avec fond."""
        ax.plot(x, y, 'o', color='white', markersize=7, zorder=8,
                markeredgecolor=col, markeredgewidth=1.8)
        ax.text(x+0.18, y+0.18, txt, color='white', fontsize=9.5,
                fontweight='bold', zorder=11,
                bbox=dict(boxstyle='round,pad=0.15', facecolor='#080818',
                          edgecolor=col, alpha=0.88, lw=1.0))

    # ---- Etape 1 : v(i) en M(i) ----
    if etape >= 1 and vi:
        ax.annotate("", xy=(xs[i]+dvx, ys[i]+dvy), xytext=(xs[i], ys[i]),
                    arrowprops=dict(arrowstyle='->', color='#f1c40f', lw=2.8,
                                    mutation_scale=18), zorder=6)
        label_vecteur(ax, xs[i], ys[i], dvx, dvy, '#f1c40f', 'v(i)', position='dessus')
        # Pointille construction
        ax.annotate("", xy=(xs[i+1],ys[i+1]), xytext=(xs[i-1],ys[i-1]),
                    arrowprops=dict(arrowstyle='->', color='#f1c40f',
                                    lw=1.0, linestyle='dashed', mutation_scale=10),
                    alpha=0.32, zorder=3)

    # ---- Etape 2 : v(i+1) en M(i+1) ----
    if etape >= 2 and vip and i+2 < n:
        ax.annotate("", xy=(xs[i+1]+dvx2, ys[i+1]+dvy2),
                    xytext=(xs[i+1], ys[i+1]),
                    arrowprops=dict(arrowstyle='->', color='#e74c3c', lw=2.8,
                                    mutation_scale=18), zorder=6)
        label_vecteur(ax, xs[i+1], ys[i+1], dvx2, dvy2, '#e74c3c', 'v(i+1)', position='dessus')
        ax.annotate("", xy=(xs[i+2],ys[i+2]), xytext=(xs[i],ys[i]),
                    arrowprops=dict(arrowstyle='->', color='#e74c3c',
                                    lw=1.0, linestyle='dashed', mutation_scale=10),
                    alpha=0.32, zorder=3)

    # ---- Etape 3 : v(i+1) recopie depuis M(i) -> point A ----
    if etape >= 3 and vi and vip:
        Ax = xs[i]+dvx2; Ay = ys[i]+dvy2
        ax.annotate("", xy=(Ax, Ay), xytext=(xs[i], ys[i]),
                    arrowprops=dict(arrowstyle='->', color='#ff9999', lw=2.2,
                                    linestyle='dashed', mutation_scale=16),
                    alpha=0.92, zorder=5)
        label_vecteur(ax, xs[i], ys[i], dvx2, dvy2, '#ff9999', 'v(i+1)', position='dessus')
        label_point(ax, Ax, Ay, 'A', '#ff9999')

    # ---- Etape 4 : -v(i) depuis A -> point B ----
    if etape >= 4 and vi and vip:
        Ax = xs[i]+dvx2; Ay = ys[i]+dvy2
        Bx = Ax-dvx;     By = Ay-dvy
        ax.annotate("", xy=(Bx, By), xytext=(Ax, Ay),
                    arrowprops=dict(arrowstyle='->', color='#f39c12', lw=2.5,
                                    mutation_scale=18), zorder=6)
        label_vecteur(ax, Ax, Ay, Bx-Ax, By-Ay, '#f39c12', '-v(i)', position='dessous')
        label_point(ax, Bx, By, 'B', '#f39c12')

    # ---- Etape 5 : Delta v de M(i) vers B ----
    if etape >= 5 and vi and vip:
        Ax = xs[i]+dvx2; Ay = ys[i]+dvy2
        Bx = Ax-dvx;     By = Ay-dvy
        ddx = Bx-xs[i];  ddy = By-ys[i]
        ax.annotate("", xy=(Bx, By), xytext=(xs[i], ys[i]),
                    arrowprops=dict(arrowstyle='->', color='#2ecc71', lw=3.5,
                                    mutation_scale=20), zorder=7)
        label_vecteur(ax, xs[i], ys[i], ddx, ddy, '#2ecc71', 'Delta v', fs=10, position='dessus')

    # ---- Etape 6 : direction F ----
    if etape >= 6 and vi and vip:
        Ax = xs[i]+dvx2; Ay = ys[i]+dvy2
        Bx = Ax-dvx;     By = Ay-dvy
        ddx = Bx-xs[i];  ddy = By-ys[i]
        nrm = max(np.sqrt(ddx**2+ddy**2), 1e-6)
        # Prolongement au dela de B
        ext = 0.55
        ax.annotate("", xy=(Bx+ddx/nrm*ext, By+ddy/nrm*ext), xytext=(Bx, By),
                    arrowprops=dict(arrowstyle='->', color='#fd79a8', lw=2.5,
                                    mutation_scale=16), zorder=8)
        ax.text(Bx+ddx/nrm*ext+0.22, By+ddy/nrm*ext+0.10, "F",
                color='#fd79a8', fontsize=14, fontweight='bold', zorder=11,
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#1a0010',
                          edgecolor='#fd79a8', alpha=0.9))

    # Info mouvement
    xlims = ax.get_xlim(); ylims = ax.get_ylim()
    ax.text((xlims[0]+xlims[1])/2, ylims[0]+mg*0.25, mv['info'],
            ha='center', color='#aaa', fontsize=8.5,
            bbox=dict(boxstyle='round,pad=0.2', facecolor='#0d0d20',
                      edgecolor='#555', alpha=0.85))

    _dessiner_explication(etape, mouvement, i, n, vi, vip)


def _dessiner_explication(etape, mouvement, i, n_pts, vi, vip):
    ax = ax_expli
    ax.cla(); ax.set_facecolor('#080818'); ax.axis('off')
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)

    e_titre, e_col, e_lignes = ETAPES[etape]
    n_etapes = len(ETAPES) - 1

    # Titre
    ax.add_patch(mpatches.FancyBboxPatch(
        (0.15, 8.55), 9.7, 1.30, boxstyle='round,pad=0.12',
        facecolor='#0d0d25', edgecolor=e_col, lw=2.2))
    ax.text(5, 9.25, e_titre, ha='center', va='center',
            color=e_col, fontsize=12, fontweight='bold')
    ax.text(5, 8.73, "Etape " + str(etape) + " / " + str(n_etapes),
            ha='center', va='center', color='#aaa', fontsize=8)

    # Texte
    y = 7.90; pas = 0.75
    for ligne in e_lignes:
        if ligne == "":
            y -= pas*0.35; continue
        fw = 'bold' if any(k in ligne for k in ['v(i','Delta v','  -v','  v(','F =','=>']) else 'normal'
        cl = e_col if fw == 'bold' else 'white'
        ax.text(0.5, y, ligne, color=cl, fontsize=9.5 if fw=='bold' else 9,
                va='center', ha='left', fontweight=fw)
        y -= pas

    # Mini schema
    y_zone = max(y - 0.3, 1.8)
    if y_zone > 2.2 and vi and vip:
        ax.text(5, y_zone + 0.1, "Schema :",
                ha='center', color='#aaa', fontsize=8, va='bottom')
        dvx, dvy   = vi
        dvx2, dvy2 = vip
        v_ref = max(np.sqrt(dvx**2+dvy**2), np.sqrt(dvx2**2+dvy2**2), 0.01)
        sch_h = y_zone - 1.15
        sc = min(sch_h * 0.35 / v_ref, 1.8)
        ox = 5.0; oy = y_zone - sch_h*0.55

        if etape >= 1:
            _mfleche(ax, ox, oy, dvx*sc, dvy*sc, '#f1c40f', 'v(i)')
        if etape >= 2:
            _mfleche(ax, ox, oy, dvx2*sc, dvy2*sc, '#e74c3c', 'v(i+1)')

        if etape >= 3:
            # v(i+1) recopie depuis ox,oy
            Ax = ox + dvx2*sc; Ay = oy + dvy2*sc
            _mfleche(ax, ox, oy, dvx2*sc, dvy2*sc, '#ff9999', '', dashed=True)
            ax.plot(Ax, Ay, 'o', color='white', markersize=5,
                    markeredgecolor='#ff9999', zorder=6)
            ax.text(Ax+0.12, Ay+0.12, "A", color='white', fontsize=7.5, zorder=7)

        if etape >= 4:
            Ax = ox + dvx2*sc; Ay = oy + dvy2*sc
            Bx = Ax - dvx*sc;  By = Ay - dvy*sc
            _mfleche(ax, Ax, Ay, -dvx*sc, -dvy*sc, '#f39c12', '-v(i)')
            ax.plot(Bx, By, 'o', color='white', markersize=5,
                    markeredgecolor='#f39c12', zorder=6)
            ax.text(Bx+0.12, By+0.12, "B", color='white', fontsize=7.5, zorder=7)

        if etape >= 5:
            Ax = ox + dvx2*sc; Ay = oy + dvy2*sc
            Bx = Ax - dvx*sc;  By = Ay - dvy*sc
            _mfleche(ax, ox, oy, Bx-ox, By-oy, '#2ecc71', 'Dv', lw=2.2)

    # Barre de progression
    n_e = len(ETAPES)
    bw = 9.0/n_e - 0.08
    for k in range(n_e):
        ck = ETAPES[k][1] if k <= etape else '#1a1a1a'
        ax.add_patch(mpatches.FancyBboxPatch(
            (0.4 + k*(bw+0.08), 0.20), bw, 0.48,
            boxstyle='round,pad=0.04',
            facecolor=ck, alpha=0.90 if k<=etape else 0.22,
            edgecolor='white' if k==etape else '#333',
            lw=1.8 if k==etape else 0.7))
        ax.text(0.4 + k*(bw+0.08) + bw/2, 0.44,
                str(k), ha='center', va='center',
                color='white', fontsize=8.5, fontweight='bold')

    # Formule bas
    ax.add_patch(mpatches.FancyBboxPatch(
        (0.2, -0.15), 9.6, 0.55, boxstyle='round,pad=0.05',
        facecolor='#1a1500', edgecolor='#f1c40f', lw=1.2, alpha=0.88))
    ax.text(5, 0.12,
            "v(i)=M(i-1)M(i+1)/(2T)      Delta v = v(i+1) - v(i)",
            ha='center', va='center', color='#f1c40f',
            fontsize=8.5, fontweight='bold', family='monospace')


def _mfleche(ax, x0, y0, dx, dy, col, label, lw=1.8, dashed=False):
    if abs(dx)+abs(dy) < 1e-9: return
    ls = 'dashed' if dashed else 'solid'
    ax.annotate("", xy=(x0+dx, y0+dy), xytext=(x0, y0),
                arrowprops=dict(arrowstyle='->', color=col, lw=lw,
                                linestyle=ls, mutation_scale=12), zorder=6)
    if label:
        nrm = max(np.sqrt(dx**2+dy**2), 1e-9)
        lx = -dy/nrm*0.30; ly = dx/nrm*0.30
        ax.text(x0+dx+lx, y0+dy+ly, label,
                color=col, fontsize=7.5, fontweight='bold', zorder=7)

def rafraichir(*args):
    """Redessine la figure (appelé seulement quand un réglage change)."""
    xs, ys, _ = get_points(etat['mouvement'], sl_T.val)
    n = len(xs); i = min(int(sl_i.val), n-3); i = max(i, 1)
    dessiner_tout(etat['mouvement'], i, sl_T.val, sl_k.val, etat['etape'])
    titre_fig.set_text(
        "Vecteurs et Delta v  |  " + etat['mouvement'] +
        "  |  Point M" + str(i) +
        "  |  Etape " + str(etat['etape']) + "/" + str(len(ETAPES) - 1)
    )
    fig.canvas.draw_idle()


def on_radio(label):
    etat['mouvement'] = label; etat['etape'] = 0
    rafraichir()

def on_b(n):
    def choisir(e):
        etat['etape'] = n
        rafraichir()
    return choisir

def on_rst(e):
    etat['etape'] = 0
    for sl, v in ((sl_i, 4), (sl_T, 0.5), (sl_k, 1.0)):
        sl.eventson = False; sl.set_val(v); sl.eventson = True
    rafraichir()

for sl in (sl_i, sl_T, sl_k):
    sl.on_changed(rafraichir)

btn0.on_clicked(on_b(0)); btn1.on_clicked(on_b(1)); btn2.on_clicked(on_b(2))
btn3.on_clicked(on_b(3)); btn4.on_clicked(on_b(4)); btn5.on_clicked(on_b(5))
btn6.on_clicked(on_b(6))
btn_rst.on_clicked(on_rst)
radio.on_clicked(on_radio)

rafraichir()

# Credit
fig.text(0.99, 0.005,
         "Ressource pedagogique — Physique-Chimie Lycee  |  Thonny / EduPython",
         ha='right', va='bottom', color='#444', fontsize=7, style='italic')

plt.show()