"""
Generates high-resolution diagrams, sensor waveform graphs, flowcharts,
and compiles the comprehensive PDF study guide:
  e:/Smartwatch_IOT_project/presentation_and_updates/02_complete_project_guide.pdf
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
    PageBreak, KeepTogether
)

BASE_DIR = r"e:\Smartwatch_IOT_project\presentation_and_updates"
ASSET_DIR = os.path.join(BASE_DIR, "assets")
PDF_PATH = os.path.join(BASE_DIR, "02_complete_project_guide.pdf")
os.makedirs(ASSET_DIR, exist_ok=True)


# ==============================================================================
# 1. GENERATE DIAGRAMS & GRAPHS
# ==============================================================================
def draw_box(ax, x, y, w, h, title, subtitle="", facecolor="#1E293B", edgecolor="#0EA5E9", textcolor="white"):
    box = patches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
        facecolor=facecolor, edgecolor=edgecolor, linewidth=2
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center",
                fontsize=10.5, fontweight="bold", color=textcolor)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                fontsize=8.2, color="#CBD5E1")
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=10.5, fontweight="bold", color=textcolor)


def draw_arrow(ax, x1, y1, x2, y2, label="", color="#38BDF8"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=2, shrinkA=2, shrinkB=2)
    )
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my + 0.025, label, ha="center", va="bottom",
                fontsize=8, color="#0F172A", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.15", facecolor="#E0F2FE", edgecolor="none"))


def make_hardware_diagram():
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=200)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.95, "Waveshare ESP32-S3-Touch-AMOLED-2.06 Hardware Architecture",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

    # Center MCU
    draw_box(ax, 0.34, 0.36, 0.32, 0.28,
             "ESP32-S3R8 MCU",
             "Dual-Core 240 MHz | 8MB PSRAM\n32MB Flash | Wi-Fi + BLE 5.0",
             facecolor="#0F172A", edgecolor="#0284C7")

    # Left peripherals
    draw_box(ax, 0.03, 0.68, 0.23, 0.18,
             "QMI8658 6-Axis IMU",
             "Accel (±8g) + Gyro (±1024 dps)\nAddr: 0x6B (50 Hz)",
             facecolor="#1E3A8A", edgecolor="#3B82F6")
    draw_box(ax, 0.03, 0.39, 0.23, 0.18,
             "MicroSD (TF) Slot",
             "1-bit SD_MMC\nCLK=2, CMD=1, D0=3",
             facecolor="#065F46", edgecolor="#10B981")
    draw_box(ax, 0.03, 0.10, 0.23, 0.18,
             "AXP2101 PMU & Battery",
             "3.7V LiPo Charging\n6s PWR Hold Shutdown",
             facecolor="#7C2D12", edgecolor="#F97316")

    # Right peripherals
    draw_box(ax, 0.74, 0.68, 0.23, 0.18,
             "2.06\" CO5300 AMOLED",
             "410×502 QSPI Display\nCS=12, SCLK=11, D0-3=4..7",
             facecolor="#4C1D95", edgecolor="#8B5CF6")
    draw_box(ax, 0.74, 0.39, 0.23, 0.18,
             "User Buttons",
             "BOOT (GPIO 0, Active LOW)\nPWR (GPIO 10, Active HIGH)",
             facecolor="#334155", edgecolor="#64748B")
    draw_box(ax, 0.74, 0.10, 0.23, 0.18,
             "Wi-Fi / BLE Bridge",
             "192.168.4.1 File Manager\n& Bluetooth Speaker Audio",
             facecolor="#0E7490", edgecolor="#06B6D4")

    # Arrows
    draw_arrow(ax, 0.26, 0.77, 0.34, 0.57, "I2C SDA=15, SCL=14", "#2563EB")
    draw_arrow(ax, 0.26, 0.48, 0.34, 0.48, "SD_MMC", "#059669")
    draw_arrow(ax, 0.26, 0.19, 0.34, 0.40, "I2C + Power", "#EA580C")

    draw_arrow(ax, 0.66, 0.57, 0.74, 0.77, "QSPI (RST=8)", "#7C3AED")
    draw_arrow(ax, 0.74, 0.48, 0.66, 0.48, "GPIO 0 / 10", "#475569")
    draw_arrow(ax, 0.66, 0.40, 0.74, 0.19, "2.4 GHz RF", "#0891B2")

    out = os.path.join(ASSET_DIR, "fig1_hardware_block.png")
    plt.tight_layout()
    plt.savefig(out, dpi=200)
    plt.close(fig)
    return out


def make_sensor_waveforms():
    t = np.linspace(0, 4.0, 200)  # 4 seconds at 50 Hz
    fig, axes = plt.subplots(5, 2, figsize=(10, 8.2), dpi=200, sharex=True)
    fig.patch.set_facecolor("white")

    profiles = [
        ("1. Jumping Jacks (Wide Arm Sweep)",
         1.8 * np.sin(2 * np.pi * 1.1 * t),
         -0.8 + 1.2 * np.cos(2 * np.pi * 1.1 * t),
         0.4 * np.sin(2 * np.pi * 2.2 * t),
         320 * np.cos(2 * np.pi * 1.1 * t),
         140 * np.sin(2 * np.pi * 1.1 * t),
         "High amplitude + fast gyro sweep"),
        ("2. Bicep Curls (Forearm Rotation)",
         0.3 * np.sin(2 * np.pi * 0.7 * t),
         -0.9 + 0.7 * np.sin(2 * np.pi * 0.7 * t),
         0.6 * np.cos(2 * np.pi * 0.7 * t),
         210 * np.cos(2 * np.pi * 0.7 * t),
         45 * np.sin(2 * np.pi * 0.7 * t),
         "Strong pitch rotation (GYR X) + gravity shift"),
        ("3. Shoulder Press (Vertical Overhead Push)",
         0.2 * np.sin(2 * np.pi * 0.65 * t),
         -1.0 + 0.85 * np.sin(2 * np.pi * 0.65 * t),
         0.15 * np.sin(2 * np.pi * 0.65 * t),
         65 * np.cos(2 * np.pi * 0.65 * t),
         35 * np.sin(2 * np.pi * 0.65 * t),
         "Strong vertical accel, lower wrist rotation"),
        ("4. Squats (Vertical Body Bounce)",
         0.15 * np.sin(2 * np.pi * 0.55 * t),
         -1.0 + 0.45 * np.sin(2 * np.pi * 0.55 * t),
         0.2 * np.cos(2 * np.pi * 0.55 * t),
         35 * np.sin(2 * np.pi * 0.55 * t),
         20 * np.cos(2 * np.pi * 0.55 * t),
         "Smooth low-freq vertical wave, minimal gyro"),
        ("5. Rest / Idle (Standing & Walking)",
         0.05 * np.sin(2 * np.pi * 0.3 * t) + 0.02 * np.random.RandomState(1).randn(len(t)),
         -0.98 + 0.04 * np.random.RandomState(2).randn(len(t)),
         0.08 + 0.03 * np.random.RandomState(3).randn(len(t)),
         12 * np.random.RandomState(4).randn(len(t)),
         10 * np.random.RandomState(5).randn(len(t)),
         "Flat gravity (~ -1g) + tiny noise"),
    ]

    for row, (title, ax_s, ay_s, az_s, gx_s, gy_s, note) in enumerate(profiles):
        a_left = axes[row, 0]
        a_right = axes[row, 1]

        a_left.plot(t, ax_s, label="ax", color="#EF4444", lw=1.4)
        a_left.plot(t, ay_s, label="ay", color="#10B981", lw=1.4)
        a_left.plot(t, az_s, label="az", color="#3B82F6", lw=1.4)
        a_left.set_ylim(-3.2, 2.5)
        a_left.set_ylabel("Accel (g)", fontsize=8.5)
        a_left.set_title(title, loc="left", fontsize=9.5, fontweight="bold", color="#0F172A")
        a_left.grid(True, alpha=0.25)
        if row == 0:
            a_left.legend(loc="upper right", ncol=3, fontsize=7.5)

        a_right.plot(t, gx_s, label="gx", color="#F59E0B", lw=1.4)
        a_right.plot(t, gy_s, label="gy", color="#8B5CF6", lw=1.4)
        a_right.set_ylim(-400, 400)
        a_right.set_ylabel("Gyro (dps)", fontsize=8.5)
        a_right.set_title(note, loc="left", fontsize=8.5, color="#475569")
        a_right.grid(True, alpha=0.25)
        if row == 0:
            a_right.legend(loc="upper right", ncol=2, fontsize=7.5)

    axes[4, 0].set_xlabel("Time (seconds) — 50 samples/sec", fontsize=9)
    axes[4, 1].set_xlabel("Time (seconds) — 50 samples/sec", fontsize=9)

    fig.suptitle("Expected QMI8658 Sensor Signatures Across the 5 Gym Classes",
                 fontsize=12.5, fontweight="bold", color="#0F172A", y=0.995)
    plt.tight_layout(rect=[0, 0, 1, 0.975])
    out = os.path.join(ASSET_DIR, "fig2_sensor_waveforms.png")
    plt.savefig(out, dpi=200)
    plt.close(fig)
    return out


def make_firmware_flowchart():
    fig, ax = plt.subplots(figsize=(9.5, 6.2), dpi=200)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.96, "Firmware Execution Flowchart (02_data_logger.ino)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

    draw_box(ax, 0.32, 0.83, 0.36, 0.09, "1. Power On & setup()",
             "Init Buttons, CO5300 AMOLED, QMI8658, SD_MMC", facecolor="#0F172A", edgecolor="#0284C7")
    draw_box(ax, 0.32, 0.69, 0.36, 0.08, "2. drawStaticUI()",
             "Show IMU/SD status & selected class", facecolor="#1E293B", edgecolor="#38BDF8")
    draw_box(ax, 0.35, 0.54, 0.30, 0.09, "3. Main loop()",
             "Runs continuously", facecolor="#1E3A8A", edgecolor="#60A5FA")

    # 4 branches from loop()
    draw_box(ax, 0.03, 0.30, 0.22, 0.14, "Every 20 ms (50 Hz)",
             "readQMI8658()\nWrite CSV row if recording\nFlush every 50 samples",
             facecolor="#065F46", edgecolor="#10B981")
    draw_box(ax, 0.27, 0.30, 0.22, 0.14, "Every 200 ms",
             "updateLiveNumbers()\nUpdate ACC/GYR in-place\n(Zero screen flicker)",
             facecolor="#4C1D95", edgecolor="#8B5CF6")
    draw_box(ax, 0.51, 0.30, 0.22, 0.14, "BOOT Button",
             "Short: Next exercise class\nHold 1.5s: Toggle Wi-Fi\nAP (192.168.4.1)",
             facecolor="#0E7490", edgecolor="#06B6D4")
    draw_box(ax, 0.75, 0.30, 0.22, 0.14, "PWR Button",
             "Short: Start / Stop\nCSV recording on SD\nHold 6s: Power Off",
             facecolor="#7C2D12", edgecolor="#F97316")

    draw_box(ax, 0.25, 0.06, 0.50, 0.12, "Wi-Fi File Manager (When Active)",
             "SSID: Watch_SD | URL: http://192.168.4.1\nList, Download, or Delete CSVs from MicroSD Card",
             facecolor="#1E293B", edgecolor="#06B6D4")

    draw_arrow(ax, 0.50, 0.83, 0.50, 0.77)
    draw_arrow(ax, 0.50, 0.69, 0.50, 0.63)
    draw_arrow(ax, 0.38, 0.54, 0.14, 0.44)
    draw_arrow(ax, 0.46, 0.54, 0.38, 0.44)
    draw_arrow(ax, 0.54, 0.54, 0.62, 0.44)
    draw_arrow(ax, 0.62, 0.54, 0.86, 0.44)
    draw_arrow(ax, 0.62, 0.30, 0.55, 0.18, "Wi-Fi ON")

    out = os.path.join(ASSET_DIR, "fig3_firmware_flowchart.png")
    plt.tight_layout()
    plt.savefig(out, dpi=200)
    plt.close(fig)
    return out


def make_ml_pipeline():
    fig, ax = plt.subplots(figsize=(10, 3.6), dpi=200)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(0.5, 0.90, "TinyML Training & Real-Time Inference Algorithm Pipeline",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A")

    stages = [
        ("1. Raw 50 Hz Data", "6 axes:\nax,ay,az,gx,gy,gz\n(20 CSV files)", "#1E293B", "#64748B"),
        ("2. Sliding Window", "3.0s = 150 samples\n150×6 = 900 values\n1.0s stride", "#1E3A8A", "#3B82F6"),
        ("3. Spectral Features", "FFT Dominant Freq,\nRMS, Mean, Std,\nMin/Max per axis", "#4C1D95", "#8B5CF6"),
        ("4. Neural Network", "int8 Quantized\n(<50 KB Flash)\n5 Output Classes", "#065F46", "#10B981"),
        ("5. Watch + Audio", "Majority-vote filter\nAMOLED Display +\nBT Speaker Alert", "#0E7490", "#06B6D4"),
    ]
    for i, (t, sub, fc, ec) in enumerate(stages):
        x = 0.02 + i * 0.198
        draw_box(ax, x, 0.22, 0.17, 0.52, t, sub, facecolor=fc, edgecolor=ec)
        if i < 4:
            draw_arrow(ax, x + 0.17, 0.48, x + 0.198, 0.48, "", "#0284C7")

    out = os.path.join(ASSET_DIR, "fig4_ml_pipeline.png")
    plt.tight_layout()
    plt.savefig(out, dpi=200)
    plt.close(fig)
    return out


# ==============================================================================
# 2. BUILD REPORTLAB PDF
# ==============================================================================
def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawRightString(A4[0] - 0.65 * inch, 0.45 * inch,
                           f"Smartwatch Gym Exercise Classifier (ESP32-S3 + TinyML)  |  Page {doc.page}")
    canvas.restoreState()


def build_pdf(fig1, fig2, fig3, fig4):
    doc = SimpleDocTemplate(
        PDF_PATH,
        pagesize=A4,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.70 * inch,
        title="Smartwatch Gym Exercise Classifier - Complete Study & Review Guide"
    )

    styles = getSampleStyleSheet()
    S_TITLE = ParagraphStyle(
        "TitleCustom", parent=styles["Title"],
        fontSize=22, leading=27, textColor=colors.HexColor("#0F172A"),
        spaceAfter=8, alignment=1
    )
    S_SUBTITLE = ParagraphStyle(
        "SubCustom", parent=styles["Normal"],
        fontSize=11.5, leading=16, textColor=colors.HexColor("#0284C7"),
        spaceAfter=18, alignment=1
    )
    S_H1 = ParagraphStyle(
        "H1Custom", parent=styles["Heading1"],
        fontSize=15, leading=20, textColor=colors.HexColor("#0F172A"),
        spaceBefore=14, spaceAfter=6, borderPadding=4
    )
    S_H2 = ParagraphStyle(
        "H2Custom", parent=styles["Heading2"],
        fontSize=12, leading=16, textColor=colors.HexColor("#0369A1"),
        spaceBefore=10, spaceAfter=4
    )
    S_BODY = ParagraphStyle(
        "BodyCustom", parent=styles["Normal"],
        fontSize=10, leading=14.8, textColor=colors.HexColor("#1E293B"),
        spaceAfter=7
    )
    S_CAP = ParagraphStyle(
        "CapCustom", parent=styles["Normal"],
        fontSize=8.8, leading=12, textColor=colors.HexColor("#475569"),
        alignment=1, spaceBefore=3, spaceAfter=10
    )
    S_QA_Q = ParagraphStyle(
        "QAQ", parent=styles["Normal"],
        fontSize=10.2, leading=14, textColor=colors.HexColor("#0F172A"),
        spaceBefore=8, spaceAfter=2
    )
    S_QA_A = ParagraphStyle(
        "QAA", parent=styles["Normal"],
        fontSize=9.8, leading=14, textColor=colors.HexColor("#334155"),
        leftIndent=12, spaceAfter=6
    )

    def make_table(data, col_widths):
        t = Table(data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 9.2),
            ("FONTSIZE", (0, 1), (-1, -1), 8.8),
            ("LEADING", (0, 0), (-1, -1), 12),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F8FAFC"), colors.HexColor("#E2E8F0")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        return t

    story = []

    # --- COVER HEADER ---
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("Real-Time Gym Exercise Classification & Audio Feedback<br/>Using a Smartwatch (ESP32-S3 + TinyML)", S_TITLE))
    story.append(Paragraph("Complete Project Documentation, Code Walkthrough, Sensor Theory, Diagrams & Viva Q&A<br/>Hardware: Waveshare ESP32-S3-Touch-AMOLED-2.06  |  Status: 20 Datasets Collected", S_SUBTITLE))

    # --- CHAPTER 1 ---
    story.append(Paragraph("1. Problem Statement, Motivation & Project Scope", S_H1))
    story.append(Paragraph(
        "<b>Problem Statement:</b> People exercising in a gym often want automatic tracking of what exercise they are performing without stopping to type into a phone app. Traditional cloud-based fitness trackers require constant internet connectivity, introduce latency, and raise privacy concerns by streaming raw sensor data to external servers. Our goal is to build a self-contained, battery-powered IoT smartwatch prototype that classifies gym exercises <b>directly on the wrist in real time</b> using Edge AI (TinyML), displays the detected exercise on its AMOLED screen, and announces it via audio.",
        S_BODY
    ))
    story.append(Paragraph(
        "<b>Why Gym Exercises Instead of Badminton?</b> During initial planning, we compared badminton shot classification against gym exercise classification. Badminton strokes are explosive 0.3-second bursts exceeding 16g acceleration, require court access and shuttle feeding, and have high signal overlap between shots like Smash and Clear. Moreover, swinging a racket in a classroom during a live panel review is unsafe, and shadow-swings lack shuttle impact vibration. Gym exercises (<b>jumping jacks, bicep curls, shoulder press, squats, and rest</b>) are rhythmic 0.5–3 Hz movements with distinct wrist paths, can be collected cleanly indoors, and can be demonstrated live right in front of the review panel.",
        S_BODY
    ))

    # --- CHAPTER 2 ---
    story.append(Paragraph("2. Hardware Architecture & Sensors Used", S_H1))
    story.append(Paragraph(
        "The project runs on the <b>Waveshare ESP32-S3-Touch-AMOLED-2.06</b>, a wearable development board built around the ESP32-S3R8 microcontroller. Unlike basic microcontrollers such as the Arduino Uno (which has only 2 KB of RAM), the ESP32-S3R8 provides a dual-core 240 MHz processor with AI vector instructions, <b>8 MB of PSRAM</b>, and <b>32 MB of Flash</b>—making it powerful enough to sample motion sensors, drive a high-resolution AMOLED screen, host a Wi-Fi file server, and execute neural networks locally.",
        S_BODY
    ))
    story.append(Image(fig1, width=6.8 * inch, height=3.8 * inch))
    story.append(Paragraph("Figure 1: Complete hardware block diagram and GPIO/bus connections inside the Waveshare smartwatch.", S_CAP))

    hw_rows = [
        [Paragraph("<b>Component</b>", S_BODY), Paragraph("<b>Chip / Spec</b>", S_BODY), Paragraph("<b>Pins / Bus</b>", S_BODY), Paragraph("<b>Function in Project</b>", S_BODY)],
        ["Microcontroller", "ESP32-S3R8 (240 MHz Dual-Core, 8MB PSRAM, 32MB Flash)", "Internal", "Runs 50 Hz sampling loop, Wi-Fi server, AMOLED UI, and TinyML model."],
        ["6-Axis IMU Sensor", "QMI8658 (3-Axis Accel + 3-Axis Gyro)", "I2C: SDA=15, SCL=14 (Addr 0x6B)", "Captures wrist linear acceleration (±8g) and angular rotation (±1024 dps)."],
        ["AMOLED Display", "2.06\" CO5300 (410×502 px, 16.7M colors)", "QSPI: CS=12, SCLK=11, D0-3=4..7, RST=8", "Displays sensor status, active class, live ACC/GYR values, and predictions."],
        ["MicroSD (TF) Slot", "FAT32 MicroSD Card", "1-bit SD_MMC: CLK=2, CMD=1, D0=3", "Stores labeled 50 Hz .csv training files wirelessly on the watch."],
        ["Power Management", "AXP2101 PMIC + 3.7V LiPo Battery", "I2C: SDA=15, SCL=14", "Manages battery charging, voltage rails, and 6-second hardware shutdown."],
        ["User Buttons", "BOOT & PWR Tactile Buttons", "BOOT=GPIO 0 (LOW), PWR=GPIO 10 (HIGH)", "BOOT cycles class / toggles Wi-Fi; PWR starts/stops recording."],
    ]
    story.append(make_table(hw_rows, [1.2*inch, 1.8*inch, 1.6*inch, 2.5*inch]))
    story.append(Spacer(1, 0.15 * inch))

    # --- CHAPTER 3 ---
    story.append(PageBreak())
    story.append(Paragraph("3. How Sensors Vary Across Each Exercise", S_H1))
    story.append(Paragraph(
        "The <b>QMI8658 6-axis IMU</b> produces six numbers on every reading: three accelerometer axes (<b>ax, ay, az</b> in units of gravity <i>g</i>) and three gyroscope axes (<b>gx, gy, gz</b> in degrees per second, <i>dps</i>). Even when you stand completely still, the accelerometer measures <b>-1.0 g</b> along whichever axis points toward the Earth due to gravity—telling the AI the <b>orientation</b> of your wrist. When you move, dynamic acceleration adds on top of gravity. Meanwhile, the gyroscope ignores gravity and measures <b>how fast your wrist is rotating</b>.",
        S_BODY
    ))
    story.append(Paragraph(
        "Because each of our 5 classes moves the wrist along a different 3D path and rotation, their sensor waveforms look clearly different—which is why a machine learning model can separate them accurately:",
        S_BODY
    ))
    story.append(Image(fig2, width=6.9 * inch, height=5.65 * inch))
    story.append(Paragraph("Figure 2: Typical Accelerometer (left) and Gyroscope (right) waveform signatures across the 5 classes at 50 Hz.", S_CAP))

    # --- CHAPTER 4 ---
    story.append(PageBreak())
    story.append(Paragraph("4. Header Files & Libraries Explained in Detail", S_H1))
    story.append(Paragraph(
        "In Arduino C++, <b>header files</b> (<code>#include &lt;...&gt;</code>) import pre-written drivers and helper functions so we don't have to write low-level hardware protocols from scratch. Below is every header file used in <code>02_data_logger.ino</code> and how it works:",
        S_BODY
    ))

    lib_rows = [
        [Paragraph("<b>Header / Library</b>", S_BODY), Paragraph("<b>Source</b>", S_BODY), Paragraph("<b>How It Works & Why We Use It</b>", S_BODY)],
        ["<Wire.h>", "Built-in ESP32 Core", "Implements the I2C two-wire protocol (SDA=15, SCL=14). We use it to talk directly to QMI8658 registers (0x6B). Earlier, the external SensorLib library crashed with InstrFetchProhibited on ESP32 core 3.3.12; replacing it with direct Wire register reads made the code 100% stable."],
        ["<SD_MMC.h>", "Built-in ESP32 Core", "Uses the ESP32-S3's dedicated hardware SDMMC controller in 1-bit mode (CLK=2, CMD=1, D0=3) instead of slower SPI. It mounts the FAT32 microSD card at /sdcard so we can create, count, stream, and delete .csv files."],
        ["<WiFi.h>", "Built-in ESP32 Core", "Controls the 2.4 GHz Wi-Fi radio. When BOOT is held for 1.5s, WiFi.softAP(\"Watch_SD\", \"12345678\") turns the watch into a standalone Wi-Fi hotspot (no router needed)."],
        ["<WebServer.h>", "Built-in ESP32 Core", "Runs a lightweight HTTP server on port 80 (http://192.168.4.1). It maps URLs (/ , /download, /delete) to C++ functions so any laptop or phone browser can manage the watch's SD card files wirelessly."],
        ["<Arduino_GFX_Library.h>", "GFX Library for Arduino (Library Manager)", "Provides Arduino_ESP32QSPI (4-lane high-speed SPI bus) and Arduino_CO5300 (display driver for 410×502 AMOLED). It handles pixel drawing, text rendering, and screen brightness (setBrightness(200))."],
    ]
    story.append(make_table(lib_rows, [1.55*inch, 1.35*inch, 4.2*inch]))

    # --- CHAPTER 5 ---
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph("5. Firmware Workflow & Code Walkthrough (02_data_logger.ino)", S_H1))
    story.append(Paragraph(
        "The data logger firmware has two jobs: (1) sample the QMI8658 IMU at an exact, steady <b>50 Hz</b> rate and save rows to the microSD card when recording, and (2) give the user an intuitive watch interface plus a wireless Wi-Fi file manager.",
        S_BODY
    ))
    story.append(Image(fig3, width=6.8 * inch, height=4.4 * inch))
    story.append(Paragraph("Figure 3: Execution flowchart of 02_data_logger.ino showing setup(), 50 Hz sampling, UI updates, and button controls.", S_CAP))

    story.append(Paragraph("Detailed Explanation of Key Functions:", S_H2))
    fn_items = [
        "<b>writeReg() &amp; readReg():</b> Low-level I2C helpers. <code>writeReg</code> sends a register address and configuration byte to the QMI8658; <code>readReg</code> asks the sensor for 1 byte back (used to check <code>WHO_AM_I == 0x05</code>).",
        "<b>initQMI8658():</b> Scans I2C addresses <code>0x6B</code> and <code>0x6A</code>, verifies the chip ID, enables address auto-increment (<code>CTRL1=0x40</code>), sets accelerometer range to <b>±8g</b> (<code>CTRL2=0x25</code>), gyroscope range to <b>±1024 dps</b> (<code>CTRL3=0x65</code>), and turns both sensors on (<code>CTRL7=0x03</code>).",
        "<b>readQMI8658(ax, ay, az, gx, gy, gz):</b> Requests 12 consecutive bytes starting at register <code>0x35</code>. Each axis is a 16-bit signed integer split across 2 bytes (low byte + high byte). Dividing raw accelerometer values by <code>4096.0</code> converts them to <i>g</i>, and dividing raw gyroscope values by <code>32.0</code> converts them to <i>dps</i>.",
        "<b>Fixed 50 Hz Timer in loop():</b> Instead of using <code>delay(20)</code> (which drifts whenever the screen updates), we check <code>(int32_t)(micros() - nextSampleUs) &gt;= 0</code> and add <code>20000</code> microseconds each tick. This guarantees exact 20 ms spacing (50 samples/sec). Writes are flushed to the SD card every 50 samples (1 second) so disk writes don't stall sampling.",
        "<b>drawStaticUI() &amp; updateLiveNumbers():</b> Initially, calling <code>fillScreen()</code> every 500 ms caused the AMOLED screen to blink. Now, <code>drawStaticUI()</code> runs only when changing classes or modes, while <code>updateLiveNumbers()</code> passes both foreground and background colors (<code>gfx-&gt;setTextColor(WHITE, bg)</code>) to overwrite only the changing numbers in place—giving zero flicker.",
        "<b>countCsvFiles() &amp; nextFileName():</b> Scans the SD card root folder to count saved CSVs and automatically picks the next free filename (e.g., <code>/squats_1.csv</code>, <code>/squats_2.csv</code>) so previous recordings are never overwritten.",
        "<b>toggleWifiMode(), handleRoot(), handleDownload(), handleDelete():</b> Holding <code>BOOT</code> for 1.5s starts the <code>Watch_SD</code> Wi-Fi Access Point. Visiting <code>http://192.168.4.1</code> triggers <code>handleRoot()</code> to build an HTML table of all CSVs with one-click Download and Delete links."
    ]
    for item in fn_items:
        story.append(Paragraph(f"• {item}", S_BODY))

    # --- CHAPTER 6 ---
    story.append(PageBreak())
    story.append(Paragraph("6. Data Collection Protocol & TinyML Algorithm", S_H1))
    story.append(Paragraph(
        "<b>Standardized Wearing &amp; Collection Rules:</b> All 20 recordings (4 sets × 5 classes, 45–60 seconds each) were collected wirelessly on battery with the watch strapped snugly on the <b>right wrist</b>, screen text upright, so the X/Y/Z axes never flip. The 4 <code>rest</code> files cover standing/sitting still, normal walking, everyday arm movements (drinking water, checking phone), and mixed between-set pauses.",
        S_BODY
    ))
    story.append(Image(fig4, width=6.9 * inch, height=2.5 * inch))
    story.append(Paragraph("Figure 4: End-to-end TinyML pipeline from raw 50 Hz CSV recordings to on-watch inference and audio output.", S_CAP))

    story.append(Paragraph(
        "<b>Training &amp; Evaluation Results (Google Colab):</b> Using <code>train_gym_model.ipynb</code>, we trained a lightweight 1D-CNN on Files 1–3 and tested on unseen File 4. Adding rotation-invariant magnitude channels (<code>acc_mag</code> and <code>gyr_mag</code>) and data augmentation boosted unseen test accuracy from 78.0% to <b>90.3%–92.9%</b> (achieving <b>100%</b> on Jumping Jacks, Squats, and Shoulder Press). To avoid precompiled <code>tflm_esp32</code> ABI crashes on ESP32 Core 3.3.12, the trained weights were exported to pure C++ (<code>gym_cnn_weights.h</code>) and executed directly inside <code>03_smartwatch_app.ino</code> alongside a Touchscreen Home Screen (FT3168) and BLE audio bridge (<code>speaker_bridge.py</code> via Windows SAPI).",
        S_BODY
    ))
    cm_path = r"e:\Smartwatch_IOT_project\ml_training\confusion_matrix_new.png"
    if os.path.exists(cm_path):
        story.append(Image(cm_path, width=4.6 * inch, height=3.8 * inch))
        story.append(Paragraph("Figure 5: Confusion Matrix on held-out test session (File 4) showing strong separation across all 5 classes.", S_CAP))
    story.append(Paragraph("Why These Specific Algorithm Parameters?", S_H2))
    algo_items = [
        "<b>50 Hz Sampling Rate:</b> Human gym reps occur at 0.5–3 Hz. By the Nyquist Sampling Theorem, 50 Hz captures every motion curve cleanly without wasting flash memory or CPU cycles.",
        "<b>3-Second Sliding Window (150 Samples) with 1-Second Stride:</b> At 50 Hz, 3 seconds equals 150 samples (900 total numbers across 6 axes). Since one rep takes 1.5–2.5 seconds, a 3s window guarantees 1–2 full repetitions per prediction while updating smoothly every 1 second.",
        "<b>4 Separate Files per Class:</b> Overlapping windows inside a single file are nearly identical. Having 4 separate files lets us train on Files 1–3 and test on File 4 (an unseen session), preventing data leakage and fake accuracy.",
        "<b>Spectral Analysis + int8 Neural Network:</b> Extracting FFT dominant frequencies, RMS, mean, and standard deviation turns raw waveforms into compact motion signatures. Quantizing the trained neural network to 8-bit integers (int8) shrinks it under ~50 KB so it runs in milliseconds on the ESP32-S3.",
        "<b>Bluetooth Speaker Audio Workaround:</b> Standard Bluetooth speakers require Bluetooth Classic (A2DP), whereas the ESP32-S3 hardware only supports Bluetooth Low Energy (BLE 5.0). Therefore, the watch transmits the detected exercise label (just a few bytes) over BLE/Wi-Fi to a companion laptop/phone, which speaks the exercise aloud over the connected Bluetooth speaker."
    ]
    for item in algo_items:
        story.append(Paragraph(f"• {item}", S_BODY))

    # --- CHAPTER 7 ---
    story.append(PageBreak())
    story.append(Paragraph("7. External Examiner / Viva Questions & Model Answers", S_H1))
    story.append(Paragraph(
        "Below are the most likely technical questions an external review panel will ask, along with clear, confident answers:",
        S_BODY
    ))

    qas = [
        ("Q1. Why did you choose ESP32-S3 instead of an Arduino Uno or standard ESP32?",
         "An Arduino Uno has only 2 KB of RAM and cannot run neural networks or drive a 410×502 QSPI AMOLED display. The ESP32-S3R8 features a dual-core 240 MHz processor with AI vector instructions, 8 MB PSRAM, 32 MB Flash, and built-in Wi-Fi/BLE—making it ideal for TinyML on a wearable."),
        ("Q2. Why do you need both an Accelerometer and a Gyroscope? Wouldn't one be enough?",
         "The accelerometer measures linear acceleration and gravity (tilt/orientation), whereas the gyroscope measures angular velocity (wrist rotation). Using all 6 axes lets the model separate exercises with similar vertical paths—such as bicep curls (strong forearm rotation) versus shoulder press (straight vertical push)."),
        ("Q3. Why is the 'rest' class necessary?",
         "A classifier with only 4 exercise classes is forced to pick one of them even when the user is standing still or walking. Including a diverse 'rest' class gives the model a safe baseline and prevents false alarms during normal daily movement."),
        ("Q4. Why did you sample at 50 Hz and use a 3-second window (150 samples)?",
         "Gym exercises are slow periodic motions (0.5–3 Hz), so 50 Hz easily satisfies the Nyquist theorem without bloating files. One repetition takes ~1.5–2.5 seconds, so a 3-second window (150 samples) ensures 1–2 complete reps are captured per window while a 1-second stride keeps live updates responsive."),
        ("Q5. How do you ensure your test accuracy is real and not caused by data leakage?",
         "Because sliding windows overlap, windows from the same recording file are almost identical. We recorded 4 separate files per class so we can split by file/session (training on files 1–3 and evaluating on held-out file 4) rather than splitting windows randomly."),
        ("Q6. Why did you write a custom I2C driver instead of using SensorLib?",
         "During hardware bring-up, the latest SensorLib wrapper caused an InstrFetchProhibited panic on ESP32 Arduino Core 3.3.12. Communicating directly with QMI8658 registers over Wire.h (0x6B, registers 0x35–0x40) eliminated the crash and gave us deterministic 50 Hz reads."),
        ("Q7. How did you fix the AMOLED screen flickering during live updates?",
         "Calling fillScreen() every 500 ms erased and redrew the entire 410×502 display, causing visible blinking. We separated drawStaticUI() (runs only on state changes) from updateLiveNumbers(), which overwrites only the changing text in place using foreground + background colors."),
        ("Q8. Why can't the smartwatch pair directly with a normal Bluetooth speaker?",
         "Consumer Bluetooth speakers use Bluetooth Classic (A2DP), which the ESP32-S3 silicon does not have—it only supports Bluetooth Low Energy (BLE 5.0). We solve this cleanly by sending the short exercise label over BLE/Wi-Fi to a laptop/phone connected to the Bluetooth speaker, which announces it aloud.")
    ]
    for q, a in qas:
        story.append(KeepTogether([
            Paragraph(f"<b>{q}</b>", S_QA_Q),
            Paragraph(a, S_QA_A)
        ]))

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"PDF generated successfully: {PDF_PATH}")


if __name__ == "__main__":
    f1 = make_hardware_diagram()
    f2 = make_sensor_waveforms()
    f3 = make_firmware_flowchart()
    f4 = make_ml_pipeline()
    build_pdf(f1, f2, f3, f4)
