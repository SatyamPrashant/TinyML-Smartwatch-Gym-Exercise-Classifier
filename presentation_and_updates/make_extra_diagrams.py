"""
Generates two additional diagrams:
  - fig7_cnn_architecture.png: Layer-by-layer 1D-CNN diagram with tensor shapes
  - fig8_python_modes_flowchart.png: Flowchart of Mode 1 (speaker_bridge.py) & Mode 2 (workout_web_app.py)
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ASSET_DIR = r"e:\Smartwatch_IOT_project\presentation_and_updates\assets"
os.makedirs(ASSET_DIR, exist_ok=True)


def draw_box(ax, x, y, w, h, title, sub="", fc="#1E293B", ec="#0284C7", tc="white"):
    ax.add_patch(patches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.015,rounding_size=0.03",
        facecolor=fc, edgecolor=ec, lw=2
    ))
    if sub:
        ax.text(x + w/2, y + h*0.64, title, ha="center", va="center", fontsize=9.5, fontweight="bold", color=tc)
        ax.text(x + w/2, y + h*0.28, sub, ha="center", va="center", fontsize=7.8, color="#CBD5E1")
    else:
        ax.text(x + w/2, y + h/2, title, ha="center", va="center", fontsize=9.5, fontweight="bold", color=tc)


def draw_arrow(ax, x1, y1, x2, y2, col="#0284C7"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=2, shrinkA=2, shrinkB=2))


# 1. CNN Architecture Diagram
fig, ax = plt.subplots(figsize=(11, 4.2), dpi=200)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
fig.patch.set_facecolor("white")
ax.text(0.5, 0.92, "1D-CNN Architecture & Tensor Shapes (gym_cnn_weights.h)",
        ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

layers = [
    ("Input Window", "(150, 8)\n6 axes + 2 mag", "#1E293B", "#64748B"),
    ("Conv1D + ReLU", "(150, 16)\n16 filters, k=5", "#1E3A8A", "#3B82F6"),
    ("MaxPool1D(3)", "(50, 16)\nDownsample 3x", "#312E81", "#6366F1"),
    ("Conv1D + ReLU", "(50, 24)\n24 filters, k=3", "#4C1D95", "#8B5CF6"),
    ("MaxPool1D(5)\n+ Flatten", "(240,)\nFeature vector", "#701A75", "#D946EF"),
    ("Dense(16)\n+ ReLU", "(16,)\nHidden layer", "#065F46", "#10B981"),
    ("Dense(5)\n+ Softmax", "(5,)\nClass Probs", "#0E7490", "#06B6D4"),
]
w = 0.118
gap = 0.022
for i, (t, s, fc, ec) in enumerate(layers):
    x = 0.02 + i * (w + gap)
    draw_box(ax, x, 0.24, w, 0.50, t, s, fc, ec)
    if i < len(layers) - 1:
        draw_arrow(ax, x + w, 0.49, x + w + gap, 0.49)

ax.text(0.5, 0.09, "Total Compute: ~157,000 multiply-adds  |  Inference Time on ESP32-S3 (240 MHz): ~2 ms  |  Pure C++ (Zero TFLite Crash)",
        ha="center", va="center", fontsize=9.5, color="#0F172A",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#E0F2FE", edgecolor="#7DD3FC"))

plt.tight_layout()
plt.savefig(os.path.join(ASSET_DIR, "fig7_cnn_architecture.png"), dpi=200)
plt.close(fig)

# 2. Two Python Companion Modes Flowchart
fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=200)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
fig.patch.set_facecolor("white")
ax.text(0.5, 0.94, "Two Independent Companion Modes (BLE + Windows Audio)",
        ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

draw_box(ax, 0.35, 0.74, 0.30, 0.13, "Smartwatch (GymWatch_S3)",
         "Sends BLE Notify: 'exercise:repCount'", "#0F172A", "#0284C7")

# Mode 1 (Left)
draw_box(ax, 0.05, 0.48, 0.38, 0.14, "Mode 1: speaker_bridge.py",
         "Standalone Real-Time Speaker Mode", "#1E3A8A", "#3B82F6")
draw_box(ax, 0.05, 0.26, 0.38, 0.14, "Parse Exercise Label Only",
         "Ignore repCount; trigger only on label change", "#1E293B", "#60A5FA")
draw_box(ax, 0.05, 0.05, 0.38, 0.13, "Speak via System.Speech",
         "Announces 'Bicep curls', 'Squats', etc.", "#065F46", "#10B981")

# Mode 2 (Right)
draw_box(ax, 0.57, 0.48, 0.38, 0.14, "Mode 2: workout_web_app.py",
         "Flask Web Dashboard (127.0.0.1:5000)", "#4C1D95", "#8B5CF6")
draw_box(ax, 0.57, 0.26, 0.38, 0.14, "State Machine + Rep Counter",
         "PREPARE (4s) -> ACTIVE (reps) -> REST (60s)", "#1E293B", "#A78BFA")
draw_box(ax, 0.57, 0.05, 0.38, 0.13, "Live Web UI + Voice Coach",
         "Progress bar, timer & Bluetooth speaker cues", "#0E7490", "#06B6D4")

draw_arrow(ax, 0.42, 0.74, 0.24, 0.62)
draw_arrow(ax, 0.58, 0.74, 0.76, 0.62)
draw_arrow(ax, 0.24, 0.48, 0.24, 0.40)
draw_arrow(ax, 0.24, 0.26, 0.24, 0.18)
draw_arrow(ax, 0.76, 0.48, 0.76, 0.40)
draw_arrow(ax, 0.76, 0.26, 0.76, 0.18)

plt.tight_layout()
plt.savefig(os.path.join(ASSET_DIR, "fig8_python_modes_flowchart.png"), dpi=200)
plt.close(fig)
print("Generated fig7 and fig8!")
