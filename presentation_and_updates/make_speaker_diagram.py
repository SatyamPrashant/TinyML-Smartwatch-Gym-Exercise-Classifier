"""
Generates fig8_speaker_flowchart.png showing ONLY the Real-Time Bluetooth Speaker
audio pipeline (Watch -> BLE -> speaker_bridge.py -> Bluetooth Speaker).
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
    ax.text(x + w/2, y + h*0.64, title, ha="center", va="center", fontsize=10, fontweight="bold", color=tc)
    ax.text(x + w/2, y + h*0.28, sub, ha="center", va="center", fontsize=8.2, color="#CBD5E1")


def draw_arrow(ax, x1, y1, x2, y2, col="#0284C7"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2, shrinkA=2, shrinkB=2))


fig, ax = plt.subplots(figsize=(10.5, 3.8), dpi=200)
ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
fig.patch.set_facecolor("white")
ax.text(0.5, 0.90, "Real-Time Bluetooth Speaker Audio Pipeline (speaker_bridge.py)",
        ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

steps = [
    ("1. Watch AI", "Pure C++ 1D-CNN\ndetects exercise", "#0F172A", "#0284C7"),
    ("2. BLE Notify", "'GymWatch_S3' sends\nlabel over BLE 5.0", "#1E3A8A", "#3B82F6"),
    ("3. bleak + Queue", "Reads label & checks\nif exercise changed", "#4C1D95", "#8B5CF6"),
    ("4. System.Speech", "Windows speaks phrase\nvia subprocess", "#065F46", "#10B981"),
    ("5. BT Speaker", "Loud, clear audio\nannouncement", "#0E7490", "#06B6D4"),
]
w = 0.168
gap = 0.03
for i, (t, s, fc, ec) in enumerate(steps):
    x = 0.02 + i * (w + gap)
    draw_box(ax, x, 0.22, w, 0.50, t, s, fc, ec)
    if i < len(steps) - 1:
        draw_arrow(ax, x + w, 0.47, x + w + gap, 0.47)

plt.tight_layout()
plt.savefig(os.path.join(ASSET_DIR, "fig8_speaker_flowchart.png"), dpi=200)
plt.close(fig)
print("Generated fig8_speaker_flowchart.png!")
