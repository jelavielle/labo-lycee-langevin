# Créé par Jeremy, version EduPython 07/01/2026
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# PARAMÈTRES (modifiables)
x = np.linspace(-2, 2, 10000)  # 10k points (EduPython OK)
λ1, λ2 = 0.2, 0.2
phi1, phi2 = 0,0           # DÉCALAGES PHASES
f1, f2 = 2, 2

def ondes(t):
    u1 = np.cos(-2*np.pi*x/λ1 + f1*t + phi1)
    u2 = np.cos(-2*np.pi*x/λ2 + f2*t + phi2)
    delta_phi = phi1 - phi2
    return u1, u2, u1 + u2, delta_phi

# GRAPHIQUE
fig, ax = plt.subplots(figsize=(12, 6))
ax.set_ylim(-2.5, 2.5)
ax.set_xlabel("Position x →")
ax.set_ylabel("Amplitude")
ax.set_title("SUPERPOSITION ONDES\nΔφ = φ₁ - φ₂")

line1, = ax.plot([], [], 'b-', lw=2, label="u₁")
line2, = ax.plot([], [], 'r--', lw=2, label="u₂")
line_tot, = ax.plot([], [], 'k-', lw=4, label="u_tot")
ax.legend()
ax.grid(True, alpha=0.3)

# TEXTE Δφ
texte_phi = ax.text(0.02, 0.9, '', transform=ax.transAxes, fontsize=14,
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow"))

def update(t):
    u1, u2, utot, delta_phi = ondes(t)
    line1.set_data(x, u1)
    line2.set_data(x, u2)
    line_tot.set_data(x, utot)

    deg = np.degrees(delta_phi)
    texte_phi.set_text(f"Δφ = {delta_phi:.2f} rad = {deg:.0f}°")
    return line1, line2, line_tot, texte_phi

# ANIMATION
ani = FuncAnimation(fig, update, frames=np.linspace(0, 20, 200),
                    interval=50, blit=False, repeat=True)
plt.tight_layout()
plt.show()
