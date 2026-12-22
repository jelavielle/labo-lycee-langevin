# Créé par lavie, le 28/04/2026 en Python 3.7
# ============================================================
# SUPERPOSITION DE N ONDES — Terminale / CPGE
#
# Pour chaque onde i :
#   u_i(x,t) = A_i * cos(2*pi*x/lambda_i - 2*pi*f_i*t + phi_i)
#
# Graphiques :
#   1. Evolution spatiale a t fixe   u(x, t=0)
#   2. Evolution temporelle a x fixe u(x=0, t)
#   3. Spectre d amplitude (FFT)     |U(f)|
#   4. Tableau des parametres        A, lambda, f, phi
#
# Sliders : jusqu a 5 ondes configurables individuellement
# Niveau : Terminale, CPGE, Licence
# ============================================================

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.animation import FuncAnimation

# ============================================================
# PARAMETRES
# ============================================================

N_MAX = 5   # nombre max d ondes

# Parametres initiaux de chaque onde
INIT = [
    {'A': 1.0, 'lam': 0.020, 'f': 2.0, 'phi': 0.0,       'actif': True},
    {'A': 1.0, 'lam': 0.020, 'f': 2.0, 'phi': np.pi,     'actif': True},
    {'A': 0.5, 'lam': 0.015, 'f': 3.0, 'phi': 0.0,       'actif': False},
    {'A': 0.5, 'lam': 0.010, 'f': 4.0, 'phi': np.pi/2,   'actif': False},
    {'A': 0.3, 'lam': 0.008, 'f': 5.0, 'phi': np.pi/4,   'actif': False},
]

COULEURS = ['#3498db','#e74c3c','#2ecc71','#f39c12','#9b59b6']
NOMS     = ['Onde 1','Onde 2','Onde 3','Onde 4','Onde 5']

# Grilles
x = np.linspace(-0.20, 0.20, 4000)
t = np.linspace(-10.0, 10.0, 4000)

etat = {
    'ondes' : [dict(d) for d in INIT],
    'i_sel' : 0,          # indice de l onde selectionnee
    'anim'  : False,
    't_val' : 0.0,
    'x_val' : 0.0,
}

# ============================================================
# CALCUL
# ============================================================

def onde_i(idx, x_arr, t_val):
    """u_i(x, t_val)."""
    p = etat['ondes'][idx]
    if not p['actif']: return np.zeros_like(x_arr)
    k = 2*np.pi / max(p['lam'], 1e-6)
    w = 2*np.pi * p['f']
    return p['A'] * np.cos(k*x_arr - w*t_val + p['phi'])

def onde_i_t(idx, t_arr, x_val):
    """u_i(x_val, t)."""
    p = etat['ondes'][idx]
    if not p['actif']: return np.zeros_like(t_arr)
    k = 2*np.pi / max(p['lam'], 1e-6)
    w = 2*np.pi * p['f']
    return p['A'] * np.cos(k*x_val - w*t_arr + p['phi'])

def superposition_x(t_val):
    return sum(onde_i(i, x, t_val) for i in range(N_MAX))

def superposition_t(x_val):
    return sum(onde_i_t(i, t, x_val) for i in range(N_MAX))

def spectre_fft(x_val=0.0):
    """FFT de u(x=x_val, t) pour voir le contenu frequentiel."""
    u = superposition_t(x_val)
    dt = t[1] - t[0]
    N  = len(u)
    U  = np.abs(np.fft.rfft(u)) * 2 / N
    f_fft = np.fft.rfftfreq(N, d=dt)
    return f_fft, U

# ============================================================
# FIGURE
# ============================================================

fig = plt.figure(figsize=(18, 10))
fig.patch.set_facecolor('#0a0a18')
titre_fig = fig.suptitle("Superposition d ondes — Terminale",
                          fontsize=13, fontweight='bold', color='white')

gs = gridspec.GridSpec(2, 3, figure=fig,
                       left=0.04, right=0.99,
                       top=0.92, bottom=0.30,
                       wspace=0.30, hspace=0.42)

ax_x   = fig.add_subplot(gs[0, 0:2])  # evolution spatiale
ax_t   = fig.add_subplot(gs[1, 0:2])  # evolution temporelle
ax_fft = fig.add_subplot(gs[0, 2])    # spectre FFT
ax_tab = fig.add_subplot(gs[1, 2])    # tableau parametres

for ax in [ax_x, ax_t, ax_fft, ax_tab]:
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.14, color='#333')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')

ax_tab.grid(False)

# ============================================================
# SLIDERS — zone en bas
# ============================================================

# Selection onde
ax_rsel = fig.add_axes([0.04, 0.20, 0.12, 0.08])
ax_rsel.set_facecolor('#0d0d20')
ax_rsel.set_title("Onde active", fontsize=8, color='white')
radio_sel = RadioButtons(ax_rsel, NOMS[:N_MAX],
                          active=0, activecolor='#f1c40f')
for lbl in radio_sel.labels:
    lbl.set_fontsize(7.5); lbl.set_color('white')

# Activation onde
ax_ract = fig.add_axes([0.04, 0.10, 0.12, 0.08])
ax_ract.set_facecolor('#0d0d20')
ax_ract.set_title("Activation", fontsize=8, color='white')
radio_act = RadioButtons(ax_ract, ['ON', 'OFF'],
                          active=0, activecolor='#2ecc71')
for lbl in radio_act.labels:
    lbl.set_fontsize(8); lbl.set_color('white')

# Sliders parametres de l onde selectionnee
def make_sl(pos, label, vmin, vmax, vinit, col, step=None):
    ax_s = fig.add_axes(pos)
    ax_s.set_facecolor('#0d0d20')
    kw = dict(valinit=vinit, color=col)
    if step: kw['valstep'] = step
    sl = Slider(ax_s, label, vmin, vmax, **kw)
    sl.label.set_color('white'); sl.valtext.set_color('white')
    sl.label.set_fontsize(8);   sl.valtext.set_fontsize(8)
    return sl

SL_Y = [0.235, 0.195, 0.155, 0.115, 0.075]
SL_X = 0.20; SL_W = 0.14; SL_H = 0.025

sl_A   = make_sl([SL_X, SL_Y[0], SL_W, SL_H], 'Amplitude A',   0.0, 2.0, 1.0, '#f1c40f')
sl_lam = make_sl([SL_X, SL_Y[1], SL_W, SL_H], 'lambda (m)',   0.005,0.04,0.020,'#3498db')
sl_f   = make_sl([SL_X, SL_Y[2], SL_W, SL_H], 'freq f (Hz)',  0.5, 10.0, 2.0, '#e74c3c')
sl_phi = make_sl([SL_X, SL_Y[3], SL_W, SL_H], 'phase phi/pi',-1.0,  1.0, 0.0, '#2ecc71')
sl_t   = make_sl([SL_X, SL_Y[4], SL_W, SL_H], 't fixe (s)',   t[0], t[-1],0.0,'#aaa', 0.1)

# Sliders globaux
ax_sl_x = fig.add_axes([0.38, 0.155, 0.14, 0.025])
ax_sl_x.set_facecolor('#0d0d20')
sl_xfix = Slider(ax_sl_x, 'x fixe (m)', x[0], x[-1], 0.0, valstep=0.005, color='#aaa')
sl_xfix.label.set_color('white'); sl_xfix.valtext.set_color('white')
sl_xfix.label.set_fontsize(8);   sl_xfix.valtext.set_fontsize(8)

# Boutons
ax_banim = fig.add_axes([0.38, 0.08, 0.09, 0.05])
ax_brst  = fig.add_axes([0.50, 0.08, 0.09, 0.05])
btn_anim = Button(ax_banim, 'Anim. ON', color='#1a1a2e', hovercolor='#2a2a4e')
btn_rst  = Button(ax_brst,  'Reset',    color='#1a1a2e', hovercolor='#2a2a4e')
btn_anim.label.set_color('#f1c40f')
btn_rst.label.set_color('white')

# ============================================================
# DESSIN
# ============================================================

def dessiner_tout(t_val=None, x_val=None):
    if t_val is None: t_val = sl_t.val
    if x_val is None: x_val = sl_xfix.val
    etat['t_val'] = t_val
    etat['x_val'] = x_val

    # ---- Graphe spatial u(x, t_val) ----
    ax_x.cla()
    ax_x.set_facecolor('#080818')
    ax_x.tick_params(colors='#aaa', labelsize=8)
    ax_x.grid(True, alpha=0.14, color='#333')
    for sp in ax_x.spines.values(): sp.set_edgecolor('#333')
    ax_x.set_xlabel("x (m)", fontsize=9, color='#aaa')
    ax_x.set_ylabel("Amplitude", fontsize=9, color='#aaa')
    ax_x.set_title("Evolution spatiale  u(x, t=" + f"{t_val:.2f}" + " s)",
                    fontsize=9, color='white', pad=3)
    ax_x.set_xlim(x[0], x[-1])

    u_sum_x = np.zeros_like(x)
    for i in range(N_MAX):
        if etat['ondes'][i]['actif']:
            ui = onde_i(i, x, t_val)
            ax_x.plot(x, ui, color=COULEURS[i], lw=1.5, alpha=0.65,
                      linestyle='--', label=NOMS[i])
            u_sum_x += ui

    ax_x.plot(x, u_sum_x, color='white', lw=2.8, label='Superposition', zorder=5)
    # Marqueur x fixe
    ax_x.axvline(x=x_val, color='#f39c12', lw=1.5, linestyle=':', alpha=0.8)
    ax_x.text(x_val + (x[-1]-x[0])*0.01, ax_x.get_ylim()[1]*0.90,
              "x=" + f"{x_val:.3f}",
              color='#f39c12', fontsize=7.5)
    amp_max = max(np.max(np.abs(u_sum_x)), 0.5)
    ax_x.set_ylim(-amp_max*1.25, amp_max*1.25)
    ax_x.legend(fontsize=7.5, facecolor='#0d0d20', labelcolor='white',
                edgecolor='#333', loc='upper right', ncol=2)

    # ---- Graphe temporel u(x_val, t) ----
    ax_t.cla()
    ax_t.set_facecolor('#080818')
    ax_t.tick_params(colors='#aaa', labelsize=8)
    ax_t.grid(True, alpha=0.14, color='#333')
    for sp in ax_t.spines.values(): sp.set_edgecolor('#333')
    ax_t.set_xlabel("t (s)", fontsize=9, color='#aaa')
    ax_t.set_ylabel("Amplitude", fontsize=9, color='#aaa')
    ax_t.set_title("Evolution temporelle  u(x=" + f"{x_val:.3f}" + " m, t)",
                    fontsize=9, color='white', pad=3)
    ax_t.set_xlim(t[0], t[-1])

    u_sum_t = np.zeros_like(t)
    for i in range(N_MAX):
        if etat['ondes'][i]['actif']:
            ui = onde_i_t(i, t, x_val)
            ax_t.plot(t, ui, color=COULEURS[i], lw=1.5, alpha=0.65,
                      linestyle='--', label=NOMS[i])
            u_sum_t += ui

    ax_t.plot(t, u_sum_t, color='white', lw=2.8, label='Superposition', zorder=5)
    # Marqueur t fixe
    ax_t.axvline(x=t_val, color='#f39c12', lw=1.5, linestyle=':', alpha=0.8)
    ax_t.text(t_val + (t[-1]-t[0])*0.01, ax_t.get_ylim()[1]*0.90,
              "t=" + f"{t_val:.2f}",
              color='#f39c12', fontsize=7.5)
    amp_max2 = max(np.max(np.abs(u_sum_t)), 0.5)
    ax_t.set_ylim(-amp_max2*1.25, amp_max2*1.25)
    ax_t.legend(fontsize=7.5, facecolor='#0d0d20', labelcolor='white',
                edgecolor='#333', loc='upper right', ncol=2)

    # ---- Spectre FFT ----
    ax_fft.cla()
    ax_fft.set_facecolor('#080818')
    ax_fft.tick_params(colors='#aaa', labelsize=8)
    ax_fft.grid(True, alpha=0.14, color='#333')
    for sp in ax_fft.spines.values(): sp.set_edgecolor('#333')
    ax_fft.set_xlabel("Frequence (Hz)", fontsize=9, color='#aaa')
    ax_fft.set_ylabel("|U(f)|", fontsize=9, color='#aaa')
    ax_fft.set_title("Spectre d amplitude (FFT)", fontsize=9, color='white', pad=3)

    f_fft, U_fft = spectre_fft(x_val)
    # Limiter a f < 15 Hz pour lisibilite
    mask = f_fft <= 15
    ax_fft.fill_between(f_fft[mask], U_fft[mask],
                         color='#74b9ff', alpha=0.40)
    ax_fft.plot(f_fft[mask], U_fft[mask],
                color='#74b9ff', lw=2.0)

    # Marquer les frequences de chaque onde active
    for i in range(N_MAX):
        p = etat['ondes'][i]
        if p['actif'] and p['f'] <= 15:
            ax_fft.axvline(x=p['f'], color=COULEURS[i],
                           lw=1.8, linestyle='--', alpha=0.85)
            ax_fft.text(p['f'] + 0.1, ax_fft.get_ylim()[1]*0.85,
                        f"f{i+1}={p['f']:.1f}",
                        color=COULEURS[i], fontsize=7.5, fontweight='bold')

    ax_fft.set_xlim(0, 15)

    # ---- Tableau parametres ----
    ax_tab.cla()
    ax_tab.set_facecolor('#080818')
    ax_tab.axis('off')
    ax_tab.set_xlim(0, 10); ax_tab.set_ylim(0, 10)
    ax_tab.set_title("Parametres des ondes", fontsize=9, color='white', pad=3)

    # En-tetes
    xs_col = [0.2, 1.8, 3.5, 5.2, 7.0, 8.8]
    hdrs   = ["",   "A",    "lambda","f(Hz)","phi/pi","ON"]
    for xc, h in zip(xs_col, hdrs):
        ax_tab.text(xc, 9.4, h, color='#aaa', fontsize=8.5,
                    fontweight='bold', va='center', ha='left')

    y = 8.5; pas = 1.4
    for i in range(N_MAX):
        p = etat['ondes'][i]
        est_sel = (i == etat['i_sel'])
        col_l   = COULEURS[i]
        bg_col  = '#1a1a30' if est_sel else 'none'

        if est_sel:
            ax_tab.add_patch(mpatches.FancyBboxPatch(
                (0.0, y-0.55), 9.9, 1.0,
                boxstyle='round,pad=0.05',
                facecolor='#1a1a30', edgecolor=COULEURS[i],
                lw=1.8, alpha=0.9))

        vals = [
            NOMS[i],
            f"{p['A']:.2f}",
            f"{p['lam']*1000:.1f}mm",
            f"{p['f']:.1f}",
            f"{p['phi']/np.pi:.2f}",
            "ON" if p['actif'] else "OFF",
        ]
        cols_v = [col_l,'white','white','white','white',
                  '#2ecc71' if p['actif'] else '#e74c3c']
        for xc, v, cv in zip(xs_col, vals, cols_v):
            ax_tab.text(xc, y, v, color=cv, fontsize=8.5,
                        va='center', ha='left',
                        fontweight='bold' if est_sel else 'normal')
        y -= pas

    # Titre de l onde selectionnee
    i_s = etat['i_sel']
    ax_tab.text(5, 0.8,
                "Modifier : " + NOMS[i_s],
                ha='center', color=COULEURS[i_s],
                fontsize=9, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.25',
                          facecolor='#0d0d20',
                          edgecolor=COULEURS[i_s], alpha=0.9))

    # Formule
    ax_tab.text(5, 0.2,
                "u_i = A_i cos(2pi x/lambda_i - 2pi f_i t + phi_i)",
                ha='center', color='#f1c40f', fontsize=8,
                style='italic')

    # Titre global
    n_actives = sum(1 for p in etat['ondes'] if p['actif'])
    titre_fig.set_text(
        "Superposition d ondes  |  " + str(n_actives) + " onde(s) active(s)" +
        "  |  t=" + f"{t_val:.2f}" + " s  |  x=" + f"{x_val:.3f}" + " m"
    )

    fig.canvas.draw_idle()


# ============================================================
# MISE A JOUR DES SLIDERS SELON L ONDE SELECTIONNEE
# ============================================================

def charger_onde(i):
    """Met a jour les sliders avec les parametres de l onde i."""
    p = etat['ondes'][i]
    sl_A.set_val(p['A'])
    sl_lam.set_val(p['lam'])
    sl_f.set_val(p['f'])
    sl_phi.set_val(p['phi'] / np.pi)
    radio_act.set_active(0 if p['actif'] else 1)


def on_select_onde(label):
    i = NOMS.index(label)
    etat['i_sel'] = i
    charger_onde(i)
    dessiner_tout()


def on_activer(label):
    i = etat['i_sel']
    etat['ondes'][i]['actif'] = (label == 'ON')
    dessiner_tout()


def on_slider_onde(val):
    i = etat['i_sel']
    etat['ondes'][i]['A']   = sl_A.val
    etat['ondes'][i]['lam'] = sl_lam.val
    etat['ondes'][i]['f']   = sl_f.val
    etat['ondes'][i]['phi'] = sl_phi.val * np.pi
    dessiner_tout()


def on_t_change(val):
    dessiner_tout(t_val=sl_t.val)

def on_x_change(val):
    dessiner_tout(x_val=sl_xfix.val)


def on_anim(event):
    etat['anim'] = not etat['anim']
    btn_anim.label.set_text('Anim. OFF' if etat['anim'] else 'Anim. ON')
    btn_anim.label.set_color('#e74c3c' if etat['anim'] else '#f1c40f')


def on_reset(event):
    for i, d in enumerate(INIT):
        etat['ondes'][i] = dict(d)
    etat['i_sel'] = 0
    radio_sel.set_active(0)
    charger_onde(0)
    sl_t.set_val(0.0)
    sl_xfix.set_val(0.0)
    dessiner_tout(0.0, 0.0)


# ============================================================
# ANIMATION
# ============================================================

def update_anim(frame):
    if not etat['anim']:
        return []
    t_new = (frame * 0.15) % (t[-1] - t[0]) + t[0]
    sl_t.set_val(round(t_new, 2))
    dessiner_tout(t_val=t_new, x_val=sl_xfix.val)
    return []


# Callbacks
radio_sel.on_clicked(on_select_onde)
radio_act.on_clicked(on_activer)
for sl in [sl_A, sl_lam, sl_f, sl_phi]:
    sl.on_changed(on_slider_onde)
sl_t.on_changed(on_t_change)
sl_xfix.on_changed(on_x_change)
btn_anim.on_clicked(on_anim)
btn_rst.on_clicked(on_reset)

# Premier affichage
dessiner_tout(0.0, 0.0)

ani = FuncAnimation(fig, update_anim, interval=80,
                    blit=False, cache_frame_data=False)

plt.show()
