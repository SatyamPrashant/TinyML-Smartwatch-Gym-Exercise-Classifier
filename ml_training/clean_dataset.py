"""
Cleans the 20 raw CSVs in e:/Smartwatch_IOT_project/dataset/ by:
  1. Trimming the first 2.5s (125 rows) and last 2.5s (125 rows) to remove
     button-press / setup latency.
  2. Re-zeroing timestamp_ms so each cleaned file starts cleanly at 0 ms.
  3. Saving cleaned files to e:/Smartwatch_IOT_project/dataset_clean/
  4. Plotting real sensor waveforms from one sample of each class.
"""

import os
import glob
import csv
import numpy as np
import matplotlib.pyplot as plt

RAW_DIR = r"e:\Smartwatch_IOT_project\dataset"
CLEAN_DIR = r"e:\Smartwatch_IOT_project\dataset_clean"
PLOT_PATH = r"e:\Smartwatch_IOT_project\presentation_and_updates\assets\fig6_real_data_waveforms.png"

TRIM_HEAD = 125  # 2.5 seconds at 50 Hz
TRIM_TAIL = 125  # 2.5 seconds at 50 Hz

os.makedirs(CLEAN_DIR, exist_ok=True)
os.makedirs(os.path.dirname(PLOT_PATH), exist_ok=True)

files = sorted(glob.glob(os.path.join(RAW_DIR, "*.csv")))
all_stats = {}

for f in files:
    name = os.path.basename(f)
    with open(f, "r", newline="") as fp:
        reader = csv.reader(fp)
        header = next(reader)
        rows = [r for r in reader if len(r) == 7]

    trimmed = rows[TRIM_HEAD: len(rows) - TRIM_TAIL]
    out_path = os.path.join(CLEAN_DIR, name)

    t0 = int(float(trimmed[0][0]))
    with open(out_path, "w", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(header)
        for r in trimmed:
            t_new = int(float(r[0])) - t0
            writer.writerow([t_new] + r[1:])

    arr = np.array([[float(x) for x in r[1:]] for r in trimmed])
    print(f"{name:25s} | raw={len(rows):4d} -> clean={len(trimmed):4d} ({len(trimmed)/50:.1f}s) | "
          f"acc_max={np.abs(arr[:,:3]).max():.2f}g | gyr_max={np.abs(arr[:,3:]).max():.1f}dps")

# Plot 6 seconds from *_1.csv of each class
classes = [
    ("jumping_jacks_1.csv", "1. Jumping Jacks (Real Data)"),
    ("bicep_curls_1.csv",   "2. Bicep Curls (Real Data)"),
    ("shoulder_press_1.csv","3. Shoulder Press (Real Data)"),
    ("squats_1.csv",        "4. Squats (Real Data)"),
    ("rest_1.csv",          "5. Rest / Idle (Real Data)"),
]

fig, axes = plt.subplots(5, 2, figsize=(10.5, 8.5), dpi=200, sharex=True)
fig.patch.set_facecolor("white")

for row_idx, (fname, title) in enumerate(classes):
    fpath = os.path.join(CLEAN_DIR, fname)
    with open(fpath, "r") as fp:
        r = list(csv.reader(fp))[1:301]  # First 6 seconds (300 samples)
    data = np.array([[float(x) for x in row] for row in r])
    t = data[:, 0] / 1000.0

    ax_l, ax_r = axes[row_idx, 0], axes[row_idx, 1]
    ax_l.plot(t, data[:, 1], label="ax", color="#EF4444", lw=1.2)
    ax_l.plot(t, data[:, 2], label="ay", color="#10B981", lw=1.2)
    ax_l.plot(t, data[:, 3], label="az", color="#3B82F6", lw=1.2)
    ax_l.set_title(title, loc="left", fontsize=9.5, fontweight="bold")
    ax_l.set_ylabel("Accel (g)", fontsize=8.5)
    ax_l.grid(True, alpha=0.25)
    if row_idx == 0:
        ax_l.legend(loc="upper right", ncol=3, fontsize=7.5)

    ax_r.plot(t, data[:, 4], label="gx", color="#F59E0B", lw=1.2)
    ax_r.plot(t, data[:, 5], label="gy", color="#8B5CF6", lw=1.2)
    ax_r.plot(t, data[:, 6], label="gz", color="#06B6D4", lw=1.2)
    ax_r.set_title("Gyroscope (dps)", loc="left", fontsize=9, color="#475569")
    ax_r.set_ylabel("Gyro (dps)", fontsize=8.5)
    ax_r.grid(True, alpha=0.25)
    if row_idx == 0:
        ax_r.legend(loc="upper right", ncol=3, fontsize=7.5)

axes[4, 0].set_xlabel("Time (seconds)", fontsize=9)
axes[4, 1].set_xlabel("Time (seconds)", fontsize=9)
fig.suptitle("Actual Recorded QMI8658 Waveforms from Your Smartwatch (6s Preview)",
             fontsize=12.5, fontweight="bold", y=0.995)
plt.tight_layout(rect=[0, 0, 1, 0.975])
plt.savefig(PLOT_PATH, dpi=200)
plt.close(fig)
print(f"\nSaved real data waveform plot: {PLOT_PATH}")
