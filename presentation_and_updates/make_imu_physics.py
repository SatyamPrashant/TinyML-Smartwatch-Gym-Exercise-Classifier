"""
Generates fig5_imu_physics.png illustrating 3-axis Accelerometer & Gyroscope
sensing physics and raw-to-physical unit conversion formulas.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ASSET_DIR = r"e:\Smartwatch_IOT_project\presentation_and_updates\assets"
os.makedirs(ASSET_DIR, exist_ok=True)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4), dpi=200)
fig.patch.set_facecolor("white")

# Left: Accelerometer
ax1.set_xlim(0, 1)
ax1.set_ylim(0, 1)
ax1.axis("off")
ax1.add_patch(patches.FancyBboxPatch((0.03, 0.05), 0.94, 0.90,
              boxstyle="round,pad=0.02,rounding_size=0.04",
              facecolor="#EFF6FF", edgecolor="#2563EB", lw=2))
ax1.text(0.5, 0.88, "3-Axis Accelerometer (Linear + Gravity)",
         ha="center", va="center", fontsize=11.5, fontweight="bold", color="#1E3A8A")

# Draw watch + X, Y, Z axes
ax1.add_patch(patches.FancyBboxPatch((0.36, 0.44), 0.28, 0.24,
              boxstyle="round,pad=0.01,rounding_size=0.03",
              facecolor="#0F172A", edgecolor="#38BDF8", lw=2))
ax1.text(0.50, 0.56, "Watch\nQMI8658", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")

ax1.annotate("", xy=(0.76, 0.56), xytext=(0.64, 0.56), arrowprops=dict(arrowstyle="-|>", color="#EF4444", lw=2.2))
ax1.text(0.79, 0.56, "+X (Right)", color="#DC2626", fontsize=9, fontweight="bold", va="center")

ax1.annotate("", xy=(0.50, 0.78), xytext=(0.50, 0.68), arrowprops=dict(arrowstyle="-|>", color="#10B981", lw=2.2))
ax1.text(0.52, 0.77, "+Y (Up)", color="#059669", fontsize=9, fontweight="bold", va="center")

ax1.annotate("", xy=(0.24, 0.42), xytext=(0.36, 0.48), arrowprops=dict(arrowstyle="-|>", color="#3B82F6", lw=2.2))
ax1.text(0.11, 0.39, "+Z (Out)", color="#2563EB", fontsize=9, fontweight="bold", va="center")

ax1.text(0.5, 0.23, "Measured:  a_total = a_motion - g_gravity\n"
                    "Scale (±8g, 16-bit):  a (g) = raw_int16 / 4096.0\n"
                    "Magnitude:  |a| = sqrt(ax² + ay² + az²)",
         ha="center", va="center", fontsize=9, color="#0F172A",
         bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#93C5FD"))

# Right: Gyroscope
ax2.set_xlim(0, 1)
ax2.set_ylim(0, 1)
ax2.axis("off")
ax2.add_patch(patches.FancyBboxPatch((0.03, 0.05), 0.94, 0.90,
              boxstyle="round,pad=0.02,rounding_size=0.04",
              facecolor="#F5F3FF", edgecolor="#7C3AED", lw=2))
ax2.text(0.5, 0.88, "3-Axis Gyroscope (Angular Velocity)",
         ha="center", va="center", fontsize=11.5, fontweight="bold", color="#4C1D95")

ax2.add_patch(patches.FancyBboxPatch((0.36, 0.44), 0.28, 0.24,
              boxstyle="round,pad=0.01,rounding_size=0.03",
              facecolor="#0F172A", edgecolor="#A78BFA", lw=2))
ax2.text(0.50, 0.56, "Wrist\nRotation", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")

# Curved rotation arcs
arc1 = patches.Arc((0.50, 0.56), 0.44, 0.38, angle=0, theta1=20, theta2=160, color="#F59E0B", lw=2.2)
ax2.add_patch(arc1)
ax2.text(0.50, 0.78, "Pitch / Roll / Yaw (deg/s)", ha="center", color="#B45309", fontsize=9, fontweight="bold")

ax2.text(0.5, 0.23, "Measured:  ω = dθ / dt  (degrees per second)\n"
                    "Scale (±1024 dps, 16-bit):  ω (dps) = raw_int16 / 32.0\n"
                    "Angle Change:  Δθ ≈ ω × Δt  (Δt = 0.02s at 50 Hz)",
         ha="center", va="center", fontsize=9, color="#0F172A",
         bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#C4B5FD"))

plt.tight_layout()
out = os.path.join(ASSET_DIR, "fig5_imu_physics.png")
plt.savefig(out, dpi=200)
plt.close(fig)
print("Saved:", out)
