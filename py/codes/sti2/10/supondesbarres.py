# Créé par Jeremy, SLIDERS + 2 VUES STATIQUES FIXES EduPython 07/01/2026
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

# PARAMÈTRES (ondes VISIBLES)
x = np.linspace(-0.2, 0.2, 4000)
t = np.linspace(-10, 10, 800)
λ1, λ2, f1, f2, phi1, phi2 = 0.01, 0.01, 2, 2, 0, np.pi

def ondes_spatiale():
    u1 = np.cos(2*np.pi*x/λ1 + phi1)  # t=0 fixé → -f1*t supprimé
    u2 = np.cos(2*np.pi*x/λ2 + phi2)
    return u1, u2, u1 + u2

def ondes_temporelle():
    u1 = np.cos(-f1*t + phi1)  # x=0 fixé
    u2 = np.cos(-f2*t + phi2)
    return u1, u2, u1 + u2

# FIGURE 2x1 SANS ANIMATION
fig, (ax_x, ax_t) = plt.subplots(1, 2, figsize=(15, 6))
plt.subplots_adjust(bottom=0.35, left=0.1, right=0.95)

# GAUCHE : ÉVOLUTION SPATIALE t=0 FIXÉ
ax_x.set_xlim(-0.2, 0.2); ax_x.set_ylim(-3.5, 3.5)
ax_x.set_xlabel("x (m)"); ax_x.grid(True, alpha=0.3)
u1x, u2x, u_tx = ondes_spatiale()
line1_x, = ax_x.plot(x, u1x, 'b-', lw=2, label="u₁")
line2_x, = ax_x.plot(x, u2x, 'r--', lw=2, label="u₂")
line_tot_x, = ax_x.plot(x, u_tx, 'k-', lw=3.5, label="u₁+u₂")
ax_x.legend(loc='upper right')
ax_x.set_title("Evolution spatiale (t fixé)")

# DROIT : ÉVOLUTION TEMPORELLE x=0 FIXÉ
ax_t.set_xlim(-10, 10); ax_t.set_ylim(-3.5, 3.5)
ax_t.set_xlabel("t (s)"); ax_t.set_ylabel("Amplitude"); ax_t.grid(True, alpha=0.3)
u1t, u2t, u_tt = ondes_temporelle()
line1_t, = ax_t.plot(t, u1t, 'b-', lw=2, label="u₁")
line2_t, = ax_t.plot(t, u2t, 'r--', lw=2, label="u₂")
line_tot_t, = ax_t.plot(t, u_tt, 'k-', lw=3.5, label="u₁+u₂")
ax_t.legend(loc='upper right')
ax_t.set_title("Evolution temporelle (x fixé)")

# SLIDERS (positions EXACTES)
ax_λ1 = plt.axes([0.08, 0.23, 0.18, 0.03]); s_λ1 = Slider(ax_λ1, 'λ₁', 0.005, 0.04, valinit=λ1)
ax_λ2 = plt.axes([0.08, 0.15, 0.18, 0.03]); s_λ2 = Slider(ax_λ2, 'λ₂', 0.005, 0.04, valinit=λ2)
ax_f1 = plt.axes([0.74, 0.23, 0.18, 0.03]); s_f1 = Slider(ax_f1, 'f₁', 0.5, 4, valinit=f1)
ax_f2 = plt.axes([0.74, 0.15, 0.18, 0.03]); s_f2 = Slider(ax_f2, 'f₂', 0.5, 4, valinit=f2)
ax_Δφ = plt.axes([0.32, 0.08, 0.36, 0.03]); s_Δφ = Slider(ax_Δφ, 'Δφ', -np.pi, np.pi, valinit=phi2)

def update_all(val):
    global λ1, λ2, f1, f2, phi1, phi2
    λ1 = s_λ1.val; λ2 = s_λ2.val; f1 = s_f1.val; f2 = s_f2.val
    phi1, phi2 = 0, s_Δφ.val
    # GAUCHE recalcul
    u1x, u2x, u_tx = ondes_spatiale()
    line1_x.set_ydata(u1x); line2_x.set_ydata(u2x); line_tot_x.set_ydata(u_tx)
    # DROIT recalcul
    u1t, u2t, u_tt = ondes_temporelle()
    line1_t.set_ydata(u1t); line2_t.set_ydata(u2t); line_tot_t.set_ydata(u_tt)
    fig.canvas.draw_idle()

for slider in [s_λ1,s_λ2,s_f1,s_f2,s_Δφ]: slider.on_changed(update_all)

plt.show()
