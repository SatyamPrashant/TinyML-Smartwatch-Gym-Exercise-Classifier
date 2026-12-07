"""
Builds a truly exhaustive, simple-English Self-Learning Manual & Technical Report PDF
for Ashutosh Yadav (26CS4119) & Satyam Prashant (26CS4110):
  e:/Smartwatch_IOT_project/presentation_and_updates/04_exhaustive_learning_report.pdf
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
    PageBreak, KeepTogether, Preformatted
)

BASE_DIR = r"e:\Smartwatch_IOT_project\presentation_and_updates"
ASSET_DIR = os.path.join(BASE_DIR, "assets")
PDF_PATH = os.path.join(BASE_DIR, "04_exhaustive_learning_report_v2.pdf")
UPLOADS = r"C:\Users\hp\.gemini\antigravity\brain\0503cfc0-5e40-4ca7-ab31-b4811ab9cbb6\.user_uploaded"

IMG_WEBAPP   = os.path.join(UPLOADS, "media_1796394256663_6dcae715.png")
IMG_WIFIBROW = os.path.join(UPLOADS, "media_1796398648157_b4c114fa.png")
IMG_HOME     = os.path.join(UPLOADS, "media_1796398841256_0ce6c8f7.jpg")
IMG_CURLS    = os.path.join(UPLOADS, "media_1796398852204_08e4ecdc.jpg")
IMG_WIFIWATC = os.path.join(UPLOADS, "media_1796398899137_f6341173.jpg")
IMG_LIVEAI   = os.path.join(UPLOADS, "media_1796398903050_6b9df5cc.jpg")
IMG_CM       = r"e:\Smartwatch_IOT_project\ml_training\confusion_matrix_new.png"


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawRightString(
        A4[0] - 0.65 * inch, 0.45 * inch,
        f"M.Tech CSE | NIT Durgapur | IoT Prototype 2026-2027 (Ashutosh & Satyam)  |  Page {doc.page}"
    )
    canvas.restoreState()


def build_report():
    doc = SimpleDocTemplate(
        PDF_PATH, pagesize=A4,
        leftMargin=0.65 * inch, rightMargin=0.65 * inch,
        topMargin=0.65 * inch, bottomMargin=0.70 * inch,
        title="Exhaustive Self-Learning Manual - Smartwatch AI Workout Coach"
    )

    styles = getSampleStyleSheet()
    S_TITLE = ParagraphStyle("T", parent=styles["Title"], fontSize=22, leading=28,
                             textColor=colors.HexColor("#0F172A"), spaceAfter=10, alignment=1)
    S_SUB = ParagraphStyle("S", parent=styles["Normal"], fontSize=11.5, leading=16,
                           textColor=colors.HexColor("#0284C7"), spaceAfter=18, alignment=1)
    S_H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=15.5, leading=21,
                          textColor=colors.HexColor("#0F172A"), spaceBefore=14, spaceAfter=8)
    S_H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12.5, leading=17,
                          textColor=colors.HexColor("#0369A1"), spaceBefore=11, spaceAfter=5)
    S_BODY = ParagraphStyle("B", parent=styles["Normal"], fontSize=10.2, leading=15.5,
                            textColor=colors.HexColor("#1E293B"), spaceAfter=8)
    S_CAP = ParagraphStyle("C", parent=styles["Normal"], fontSize=9, leading=12.5,
                           textColor=colors.HexColor("#475569"), alignment=1, spaceBefore=3, spaceAfter=12)
    S_CODE = ParagraphStyle("Code", parent=styles["Normal"], fontName="Courier", fontSize=8.2, leading=11.2,
                            backColor=colors.HexColor("#F1F5F9"), textColor=colors.HexColor("#0F172A"),
                            leftIndent=8, rightIndent=8, spaceBefore=4, spaceAfter=8, borderPadding=6)

    def add_img(path_or_name, w_in=6.5, h_in=None):
        p = path_or_name if os.path.isabs(path_or_name) else os.path.join(ASSET_DIR, path_or_name)
        if os.path.exists(p):
            kw = {"width": w_in * inch}
            if h_in is not None:
                kw["height"] = h_in * inch
            story.append(Image(p, **kw))

    def make_table(data, widths):
        t = Table(data, colWidths=widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 9.2),
            ("FONTSIZE", (0, 1), (-1, -1), 9),
            ("LEADING", (0, 0), (-1, -1), 13),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F8FAFC"), colors.HexColor("#E2E8F0")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        return t

    story = []

    # ==================== COVER PAGE ====================
    story.append(Spacer(1, 0.8 * inch))
    story.append(Paragraph("Exhaustive Project Learning Manual<br/>&amp; Complete Technical Reference", S_TITLE))
    story.append(Paragraph(
        "<b>Real-Time Gym Exercise Classification &amp; AI Workout Coach on a Smartwatch</b><br/><br/>"
        "M.Tech CSE  |  NIT Durgapur  |  IoT Prototype 2026–2027<br/>"
        "Prepared for: <b>Ashutosh Yadav (26CS4119)</b> &amp; <b>Satyam Prashant (26CS4110)</b><br/>"
        "Hardware Platform: Waveshare ESP32-S3-Touch-AMOLED-2.06", S_SUB
    ))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph(
        "<b>Why This Document Exists:</b><br/>"
        "During the 7-day build of this project, we wrote C++ firmware for the smartwatch, Python scripts for data cleaning and AI training in Google Colab, a Bluetooth speaker announcer, and a Flask web application. Because we moved fast to get everything working, you may not have had time to read every single file and understand how all the pieces connect. This manual is written in simple, everyday English so that both of you can read it from start to finish and understand every single concept, library, function, formula, and design decision—both for your own learning and for answering any question from the review panel.",
        S_BODY
    ))
    story.append(Spacer(1, 0.2 * inch))
    toc_rows = [
        [Paragraph("<b>Chapter</b>", S_BODY), Paragraph("<b>What You Will Learn</b>", S_BODY)],
        ["Chapter 1", "The Big Picture: Problem Statement, Scope Choice & Simple Analogies for Every Technology"],
        ["Chapter 2", "Inside the Smartwatch: Hardware Parts, Pin Connections & Limitations We Solved"],
        ["Chapter 3", "Motion Sensor Physics & Math: How Accelerometer and Gyroscope Read Your Wrist"],
        ["Chapter 4", "Data Collection & Cleaning: Why 50 Hz, 3-Second Windows, 4 Files & Latency Trimming"],
        ["Chapter 5", "Complete Code Guide for Watch Firmware (03_smartwatch_app.ino) — Every Header & Function"],
        ["Chapter 6", "Training the 1D-CNN in Google Colab & Converting Python Weights to C++ (gym_cnn_weights.h)"],
        ["Chapter 7", "Understanding Both Python Companion Apps (speaker_bridge.py & workout_web_app.py)"],
        ["Chapter 8", "Viva & Panel Review Survival Guide: 12 Tough Questions with Clear Spoken Answers"],
    ]
    story.append(make_table(toc_rows, [1.2 * inch, 5.9 * inch]))
    story.append(PageBreak())

    # ==================== CHAPTER 1 ====================
    story.append(Paragraph("Chapter 1: The Big Picture &amp; Everyday Analogies", S_H1))
    story.append(Paragraph(
        "Before reading any C++ or Python code, let us understand what our system actually does in plain words. Imagine wearing a normal wristwatch while doing gym exercises like squats, bicep curls, shoulder press, or jumping jacks. Inside our Waveshare smartwatch is a tiny motion chip (called an IMU) that feels every movement of your wrist 50 times every second. We taught a small Artificial Intelligence (AI) brain to recognize the motion pattern of each exercise and placed that brain directly inside the watch.",
        S_BODY
    ))
    story.append(Paragraph(
        "Because the AI brain lives inside the watch itself (this is called <b>Edge AI</b> or <b>TinyML</b>), the watch does not need an internet connection to know what exercise you are doing. It immediately shows the exercise name on its bright AMOLED screen. And if you want voice coaching through a Bluetooth speaker, the watch sends a tiny text message over Bluetooth Low Energy to your laptop, and your laptop speaks it out loud!",
        S_BODY
    ))

    story.append(Paragraph("1.1 Why Gym Exercises Instead of Badminton?", S_H2))
    story.append(Paragraph(
        "At the very beginning, we thought about classifying badminton shots (Smash, Clear, Drop, Net). However, a badminton swing lasts less than 0.3 seconds and hits over 16g of force, which makes it very easy to miss a shot or confuse Smash with Clear. Recording badminton data also requires booking a court and having someone feed shuttlecocks, and you cannot safely swing a racket inside a classroom during your final demo. Gym exercises—<b>jumping jacks, bicep curls, shoulder press, squats, and rest</b>—are smooth, repeating movements (0.5 to 3 times per second) that are easy to record indoors and 100% safe to demonstrate live in front of professors.",
        S_BODY
    ))

    story.append(Paragraph("1.2 Seven Technical Terms Explained in Simple Words", S_H2))
    terms = [
        "<b>1. Microcontroller (ESP32-S3R8):</b> Unlike your laptop, which runs Windows and Python programs, a microcontroller is a tiny computer on one chip designed to run one C++ program continuously on a battery. Our ESP32-S3R8 has two 240 MHz processor cores, 8 MB of PSRAM (fast working memory), and 32 MB of Flash (permanent storage like a pen drive).",
        "<b>2. I2C Bus (SDA and SCL):</b> Think of I2C like a shared two-wire telephone line inside the watch (wire 15 carries data, wire 14 carries the clock beat). Multiple chips share these same two wires, and each chip has its own unique 'house number' (address). Our motion sensor lives at address 0x6B, and our touchscreen chip lives at address 0x38.",
        "<b>3. QSPI (Quad SPI):</b> A super-fast 4-lane highway used only to send screen graphics from the ESP32-S3 to the 410×502 AMOLED display so the screen updates smoothly without lag.",
        "<b>4. SDMMC (SD Card Controller):</b> A built-in hardware circuit inside the ESP32-S3 that reads and writes CSV files on the microSD card inserted in the side of the watch.",
        "<b>5. Wi-Fi Access Point (AP Mode):</b> Usually your phone connects to a router. In AP mode, the watch itself acts like a mini Wi-Fi router named 'Watch_SD'. When your laptop connects to it, you can open http://192.168.4.1 in Chrome/Edge to download or delete SD card files without ever taking the SD card out.",
        "<b>6. BLE (Bluetooth Low Energy 5.0) vs. Bluetooth Classic:</b> Normal Bluetooth speakers use 'Bluetooth Classic (A2DP)' to stream continuous music. The ESP32-S3 chip does NOT have Bluetooth Classic hardware—it only has BLE 5.0, which is meant for sending tiny text messages while saving battery. That is why the watch sends a tiny label like 'squats:3' over BLE to the laptop, and the laptop speaks it out loud through the Bluetooth speaker.",
        "<b>7. Flask (Python Web Framework):</b> Flask is a lightweight Python tool that lets a Python script act like a local website on your laptop (at http://127.0.0.1:5000). When you click 'Start Workout' in Chrome, Chrome sends a message to Flask, and Flask tells Python to start the workout timer and Bluetooth voice coach."
    ]
    for t in terms:
        story.append(Paragraph(f"• {t}", S_BODY))
    story.append(PageBreak())

    # ==================== CHAPTER 2 ====================
    story.append(Paragraph("Chapter 2: Hardware Parts, Pins &amp; Limitations", S_H1))
    add_img("fig1_hardware_block.png", 6.6, 3.7)
    story.append(Paragraph("Figure 1: Complete hardware block diagram of the Waveshare ESP32-S3-Touch-AMOLED-2.06 smartwatch.", S_CAP))

    story.append(Paragraph(
        "Every wire inside the watch is permanently connected on the circuit board to specific GPIO (General Purpose Input/Output) pin numbers. Knowing these pin numbers is how our C++ code talks to the right component:",
        S_BODY
    ))
    pin_rows = [
        [Paragraph("<b>Component</b>", S_BODY), Paragraph("<b>Chip Name</b>", S_BODY), Paragraph("<b>Exact GPIO Pins</b>", S_BODY), Paragraph("<b>What It Does</b>", S_BODY)],
        ["Motion Sensor (IMU)", "QMI8658", "I2C: SDA=15, SCL=14 (Addr 0x6B)", "Measures 3-axis linear acceleration (±8g) and 3-axis wrist rotation (±1024 dps)."],
        ["Touchscreen Sensor", "FT3168", "I2C: SDA=15, SCL=14, RST=9 (Addr 0x38)", "Detects finger taps on the glass and reports (X, Y) pixel coordinates."],
        ["AMOLED Display", "CO5300 (410×502)", "QSPI: CS=12, SCLK=11, D0-3=4..7, RST=8", "Shows the Home Screen, Data Logger, Wi-Fi info, and Live AI predictions."],
        ["MicroSD Card Slot", "1-bit SD_MMC", "CLK=2, CMD=1, D0=3", "Saves 50 Hz CSV training files onto a FAT32-formatted microSD card."],
        ["Power Chip & Battery", "AXP2101 + 3.7V LiPo", "I2C: SDA=15, SCL=14", "Charges battery via USB-C; powers off watch when PWR is held for 6 seconds."],
        ["Physical Buttons", "BOOT & PWR", "BOOT=GPIO 0 (LOW), PWR=GPIO 10 (HIGH)", "BOOT switches classes or toggles Wi-Fi; PWR starts/stops recording."]
    ]
    story.append(make_table(pin_rows, [1.3*inch, 1.2*inch, 2.0*inch, 2.6*inch]))

    story.append(Paragraph("2.1 Real Hardware &amp; Software Limitations We Encountered", S_H2))
    story.append(Paragraph(
        "During our build, we ran into four real engineering roadblocks that taught us a lot about embedded systems: "
        "(1) <b>SensorLib Crash:</b> When we first used the third-party SensorLib library, the watch crashed and rebooted every second (`InstrFetchProhibited`) because that library did not match ESP32 Arduino Core 3.3.12. We replaced it with 40 lines of our own direct `Wire.h` I2C register code, which fixed the crash forever. "
        "(2) <b>Blank &amp; Flickering Screen:</b> Waveshare's 2.06-inch board uses `SCLK=11` and `RST=8` (unlike smaller 1.8-inch boards) and starts at 0 brightness until `setBrightness(200)` is called. Also, clearing the entire screen every 0.5s caused blinking, so we switched to updating only the changing numbers in place. "
        "(3) <b>tflm_esp32 ABI Crash:</b> The precompiled TensorFlow Lite Micro Arduino library crashed at boot (`LoadProhibited`) on ESP32 v3.3.12. Instead of fighting library versions, we exported our trained neural network weights into plain C++ arrays (`gym_cnn_weights.h`) and wrote a clean 70-line forward pass. "
        "(4) <b>BLE vs. Bluetooth Classic:</b> Because ESP32-S3 lacks Bluetooth Classic A2DP, we built the Python BLE audio bridge to speak through a laptop-connected Bluetooth speaker.",
        S_BODY
    ))
    story.append(PageBreak())

    # ==================== CHAPTER 3 ====================
    story.append(Paragraph("Chapter 3: How the Motion Sensor (QMI8658) Works", S_H1))
    add_img("fig5_imu_physics.png", 6.6, 2.75)
    story.append(Paragraph("Figure 2: Physical axes and conversion formulas for the 3-axis accelerometer and 3-axis gyroscope.", S_CAP))

    story.append(Paragraph(
        "When the QMI8658 sensor measures your wrist, it does not directly send decimal numbers like `0.98 g`. Instead, its internal Analog-to-Digital Converter (ADC) produces 16-bit signed integers ranging from `-32768` to `+32767`. Since we configured the accelerometer range to `±8g`, dividing `32768 / 8` gives `4096.0`. That means every `4096` counts equals `1.0 g`! Similarly, we configured the gyroscope to `±1024 dps`, and `32768 / 1024 = 32.0`, so dividing the raw gyroscope integer by `32.0` gives degrees per second (`dps`).",
        S_BODY
    ))
    story.append(Paragraph(
        "Notice something important: even when the watch is lying completely still on a table, one of the accelerometer axes reads approximately `-1.0 g` (or `+1.0 g`). That is Earth's gravity pulling downward! This is super useful because it tells the AI how your wrist is tilted. Meanwhile, the gyroscope reads near `0.0 dps` when still, and spikes to `200–500 dps` when you swing or twist your forearm.",
        S_BODY
    ))
    add_img("fig6_real_data_waveforms.png", 6.6, 5.3)
    story.append(Paragraph("Figure 3: Real 50 Hz waveforms recorded from our smartwatch across all 5 classes.", S_CAP))
    story.append(PageBreak())

    # ==================== CHAPTER 4 ====================
    story.append(Paragraph("Chapter 4: Data Collection &amp; Cleaning (clean_dataset.py)", S_H1))
    story.append(Paragraph(
        "We collected 20 CSV files on the watch (4 files for each of the 5 classes: `jumping_jacks`, `bicep_curls`, `shoulder_press`, `squats`, and `rest`). Each file was recorded for ~60 seconds while wearing the watch snugly on the **right wrist** with the screen text upright so the X, Y, and Z directions never flipped.",
        S_BODY
    ))
    story.append(Paragraph("4.1 Why 50 Hz, 3-Second Windows (150 Samples), and 4 Separate Files?", S_H2))
    story.append(Paragraph(
        "• <b>Why 50 Hz?</b> Human gym exercises happen slowly—about 0.5 to 3 repetitions per second (0.5–3 Hz). By the Nyquist Sampling Theorem, you must sample at least twice the highest signal frequency (`fs >= 2 * f_max`), and in practice 10–15× is ideal. Sampling at 50 Hz (one reading every 20 milliseconds) captures every curve smoothly without bloating file size.<br/>"
        "• <b>Why a 3-Second Window (150 Samples)?</b> At 50 readings per second, 3 seconds equals `3 × 50 = 150` samples. One full squat or curl takes about 1.5 to 2.5 seconds (going down and coming back up). A 3-second window guarantees that at least 1 to 2 full repetitions fit inside every single window, while sliding the window forward every 1 second (50 samples) keeps live predictions responsive.<br/>"
        "• <b>Why 4 Separate Files per Class?</b> Because sliding windows overlap by 2 seconds, windows inside the same recording look almost identical. If you only recorded 1 big file and split it randomly into training and testing sets, the AI would test on near-copies of what it trained on—giving a fake 99% accuracy (data leakage). By recording 4 separate files, we train on Files 1–3 and test strictly on unseen File 4.<br/>"
        "• <b>Why Trim Start &amp; End Latency?</b> When you press the `PWR` button to start and stop recording, the first ~2 seconds and last ~2 seconds capture your hand reaching for the button instead of exercising. Our script `clean_dataset.py` automatically cuts the first 2.5 seconds (125 rows) and last 2.5 seconds (125 rows) from every CSV, resets `timestamp_ms` to start at `0`, and saves the clean files into `dataset_clean/`.",
        S_BODY
    ))
    story.append(PageBreak())

    # ==================== CHAPTER 5 ====================
    story.append(Paragraph("Chapter 5: Complete Walkthrough of Watch Firmware (03_smartwatch_app.ino)", S_H1))
    story.append(Paragraph(
        "Our smartwatch runs a single C++ program (`03_smartwatch_app.ino`) that contains everything: the Touchscreen Home Screen, the 50 Hz Data Logger, the Wi-Fi File Manager, the pure C++ 1D-CNN AI Classifier, and the BLE transmitter.",
        S_BODY
    ))
    add_img("fig3_firmware_flowchart.png", 6.6, 4.2)
    story.append(Paragraph("Figure 4: Execution flowchart of the smartwatch firmware.", S_CAP))

    story.append(Paragraph("5.1 Every Header File (#include) Explained", S_H2))
    hdr_rows = [
        [Paragraph("<b>Header File</b>", S_BODY), Paragraph("<b>Plain-English Purpose</b>", S_BODY)],
        ["<Wire.h>", "Built-in I2C library. Lets us read and write bytes to the QMI8658 motion sensor (0x6B) and FT3168 touch chip (0x38) over pins 15 and 14."],
        ["<SD_MMC.h>", "Built-in SD card library. Mounts the FAT32 microSD card in 1-bit mode (pins 2, 1, 3) so we can save, list, download, and delete CSVs."],
        ["<WiFi.h> & <WebServer.h>", "Built-in networking libraries. Creates the 'Watch_SD' Wi-Fi hotspot and runs the webpage at http://192.168.4.1."],
        ["<Arduino_GFX_Library.h>", "Installed graphics library. Controls the CO5300 AMOLED screen over QSPI to draw buttons, text, and colors."],
        ["<BLEDevice.h>, <BLEServer.h>, <BLE2902.h>", "Built-in Bluetooth Low Energy libraries. Advertises the watch as 'GymWatch_S3' and pushes live exercise notifications to the laptop."],
        ["<math.h>", "Standard C math library. Gives us sqrtf() for calculating total motion magnitude and expf() for Softmax probabilities."],
        ["\"gym_cnn_weights.h\"", "Our own header exported from Google Colab containing the normalization constants and all trained neural network weights."]
    ]
    story.append(make_table(hdr_rows, [2.1*inch, 5.0*inch]))

    story.append(Paragraph("5.2 Key C++ Functions Explained Line by Line", S_H2))
    story.append(Paragraph(
        "<b>1. initQMI8658() and readQMI8658():</b> `initQMI8658()` checks address `0x6B` for `WHO_AM_I == 0x05`, enables register auto-increment (`CTRL1 = 0x40`), sets `±8g` (`CTRL2 = 0x25`) and `±1024 dps` (`CTRL3 = 0x65`), and turns on both sensors (`CTRL7 = 0x03`). Every 20 ms, `readQMI8658()` reads 12 bytes starting at `0x35`, combines each pair of bytes (`low | (high << 8)`), and divides by `4096.0` and `32.0`.",
        S_BODY
    ))
    story.append(Preformatted(
        "// Exact 50 Hz non-blocking timer inside loop():\n"
        "if ((int32_t)(micros() - nextSampleUs) >= 0) {\n"
        "  nextSampleUs += 20000; // 20,000 microseconds = 20 ms = 50 Hz\n"
        "  if (imuReady && readQMI8658(ax, ay, az, gx, gy, gz)) { ... }\n"
        "}", S_CODE
    ))
    story.append(Paragraph(
        "<b>2. Why `micros()` Instead of `delay(20)`?</b> If we used `delay(20)`, any time spent drawing on the screen would add onto the 20 ms, slowing down our sampling rate! Checking `micros() - nextSampleUs >= 0` guarantees every sample is taken at an exact 50 Hz beat.",
        S_BODY
    ))
    story.append(Paragraph(
        "<b>3. Wi-Fi File Manager (`toggleWifiMode`, `handleRoot`, `handleDownload`, `handleDelete`):</b> Holding `BOOT` for 1.5 seconds starts `WiFi.softAP(\"Watch_SD\", \"12345678\")` and an HTTP server on port 80. When you open `http://192.168.4.1`, `handleRoot()` scans the SD card and sends back an HTML table with Download and Delete buttons. This saves huge time because you never have to pop out the tiny microSD card or use a USB adapter!",
        S_BODY
    ))
    story.append(Paragraph(
        "<b>4. Touchscreen (`readTouch`) &amp; UI Functions (`drawHomeScreen`, `drawLoggerStatic`, `drawClassifierStatic`, `updateClassifierLive`):</b> `readTouch(tx, ty)` reads 5 bytes from FT3168 register `0x02` at `0x38`. Tapping the top card (`ty` 120..280) opens `MODE_LOGGER`, tapping the bottom card (`ty` 300..460) opens `MODE_CLASSIFY`, and tapping `< HOME` in the top-right returns to `MODE_HOME`. To eliminate screen flickering, `draw*Static()` clears the screen only once when entering a mode, while `updateClassifierLive()` overwrites changing text in place using `setTextColor(FG, BLACK)`.",
        S_BODY
    ))
    story.append(Paragraph(
        "<b>5. Pure C++ 1D-CNN (`runInference`) &amp; Background Rep Counter:</b> In `MODE_CLASSIFY`, every 50 Hz sample is pushed into a circular array `ringBuf[150][8]` (6 raw axes + `accMag` + `gyrMag`). Once every second, `runInference()` normalizes those 150×8 numbers, passes them through `Conv1D(16)` → `MaxPool(3)` → `Conv1D(24)` → `MaxPool(5)` → `Dense(16)` → `Dense(5)` → `Softmax`, and applies a 3-window majority vote. Meanwhile, an adaptive baseline tracker (`lpMag - avgMag > +0.055g` then `< -0.02g` with 650 ms cooldown) counts reps silently in the background and sends `<exercise>:<repCount>` over BLE for the web dashboard.",
        S_BODY
    ))

    # Add real watch photos
    story.append(Image(IMG_HOME, width=2.0*inch, height=2.6*inch))
    story.append(Paragraph("Figure 5: Real photo of the Touchscreen Home Screen on our Waveshare watch.", S_CAP))
    story.append(PageBreak())

    # ==================== CHAPTER 6 ====================
    story.append(Paragraph("Chapter 6: Colab Model Training &amp; Python-to-C++ Conversion", S_H1))
    add_img("fig7_cnn_architecture.png", 6.6, 2.5)
    story.append(Paragraph("Figure 6: Layer-by-layer 1D-CNN architecture trained in Google Colab.", S_CAP))

    story.append(Paragraph(
        "<b>Why Our Accuracy Jumped from 78.0% to 90.3%–92.9%:</b> In our first Colab model, we used only the 6 raw axes and `GlobalAveragePooling1D()`. Looking at the confusion matrix, 47 out of 54 windows of `bicep_curls_4.csv` were misclassified as `rest` because the watch was tilted slightly differently (`mean(az) = +0.24` instead of `+0.60`). Our first model had memorized wrist tilt instead of the curling rhythm! By adding 2 rotation-invariant magnitude channels (`acc_mag` and `gyr_mag`), replacing `GlobalAveragePooling1D` with `MaxPooling1D` + `Flatten()` (which preserves time-order), and adding amplitude/noise augmentation, unseen test accuracy jumped to **90.3%–92.9%** (with **100%** recall on Jumping Jacks, Squats, and Shoulder Press).",
        S_BODY
    ))
    add_img(IMG_CM, 4.3, 3.6)
    story.append(Paragraph("Figure 7: Updated Confusion Matrix on held-out unseen File 4.", S_CAP))

    story.append(Paragraph("6.1 How `gym_cnn_weights.h` Converts Python to C++", S_H2))
    story.append(Paragraph(
        "In Cell 6 of `train_gym_model.ipynb`, we loop over each trained Keras layer (`model.layers[0]`, `model.layers[2]`, `model.layers[6]`, `model.layers[7]`) and call `layer.get_weights()`. This returns the learned filter weights and biases as NumPy arrays. Python flattens each array into a 1D list and writes it as standard C++ `const float` arrays (`CONV1_W[640]`, `CONV1_B[16]`, `CONV2_W[1152]`, `CONV2_B[24]`, `D1_W[3840]`, `D1_B[16]`, `D2_W[80]`, `D2_B[5]`) along with `FEAT_MEAN[8]` and `FEAT_STD[8]` into `gym_cnn_weights.h`. That 69 KB header file compiles directly into the watch with zero external ML libraries!",
        S_BODY
    ))
    story.append(PageBreak())

    # ==================== CHAPTER 7 ====================
    story.append(Paragraph("Chapter 7: Both Python Companion Applications Explained", S_H1))
    add_img("fig8_python_modes_flowchart.png", 6.6, 3.4)
    story.append(Paragraph("Figure 8: Flowchart of Mode 1 (speaker_bridge.py) and Mode 2 (workout_web_app.py).", S_CAP))

    story.append(Paragraph("7.1 Mode 1: Real-Time Bluetooth Speaker Mode (`speaker_bridge.py`)", S_H2))
    story.append(Paragraph(
        "This standalone script is for free-form workouts where you just want the Bluetooth speaker to announce whatever exercise you are doing. It uses `bleak` (with Python's `asyncio`) to scan for `'GymWatch_S3'` and listen for incoming messages. Because speaking a phrase out loud takes 1–2 seconds, we use a `queue.Queue()` (a waiting list) and a separate `threading.Thread` so the Bluetooth listener never freezes while the speaker talks. Inside `tts_worker()`, we call Windows' built-in `System.Speech` synthesizer using `subprocess.run(['powershell', ...])`—which completely avoids Windows COM conflicts with `bleak`. Inside `on_notify()`, we split `'squats:3'` at `':'` to keep only `'squats'` and speak only when the exercise actually changes.",
        S_BODY
    ))

    story.append(Paragraph("7.2 Mode 2: Workout Planner Web Application (`workout_web_app.py`)", S_H2))
    story.append(Paragraph(
        "<b>What is Flask and How Does It Work Here?</b> Flask is a Python web framework that turns `workout_web_app.py` into a local web server at `http://127.0.0.1:5000`. When you open that address in Chrome, Flask's `@app.route('/')` sends the HTML/CSS/JavaScript dashboard to your browser. Every 350 milliseconds, JavaScript in the browser quietly asks `@app.route('/status')` for the latest JSON numbers (`phase`, `current_reps`, `countdown`, `watch_exercise`) and updates the progress bar smoothly without refreshing the page. Clicking Start, Skip, or Stop sends a `POST` request to `/start`, `/skip`, or `/stop`.",
        S_BODY
    ))
    story.append(Paragraph(
        "<b>State Machine &amp; Smooth Buffers:</b> A background `timer_worker()` manages four states: <b>PREPARE</b> (4-second spoken countdown: 'Get ready, starting 8 Squats in 3, 2, 1'), <b>ACTIVE</b> (counts reps on the web page only when the watch confirms the target exercise, using monotonic `delta` tracking so reps are never lost if the watch briefly flickers; also gives 'Halfway there' and '2 more reps' cues), <b>REST</b> (announces rest duration, counts down live, warns at '10 seconds left, next up...'), and <b>FINISHED</b>.",
        S_BODY
    ))
    add_img(IMG_WEBAPP, 6.2, 3.2)
    story.append(Paragraph("Figure 9: Live Smartwatch AI Workout Coach web page running at http://127.0.0.1:5000.", S_CAP))
    story.append(PageBreak())

    # ==================== CHAPTER 8 ====================
    story.append(Paragraph("Chapter 8: Viva &amp; Review Panel Survival Guide (12 Q&amp;A)", S_H1))
    qas = [
        ("Q1. Why did you choose ESP32-S3 instead of Arduino Uno?",
         "Arduino Uno has only 2 KB RAM and no Wi-Fi, Bluetooth, or AI support. The ESP32-S3R8 has dual 240 MHz cores, 8 MB PSRAM, 32 MB Flash, Wi-Fi, BLE 5.0, and AI vector instructions—allowing 50 Hz sampling, a 410×502 AMOLED UI, an HTTP file server, and real-time CNN inference on one chip."),
        ("Q2. Why can't the smartwatch connect directly to a Bluetooth speaker?",
         "Standard Bluetooth speakers use Bluetooth Classic (A2DP) for audio streaming, which the ESP32-S3 chip does not have—it only supports Bluetooth Low Energy (BLE 5.0). So we send tiny text labels over BLE to a laptop connected to the speaker, which speaks them aloud."),
        ("Q3. Why did you choose Gym Exercises instead of Badminton?",
         "Badminton swings are 0.3s explosive bursts (>16g) with high overlap between Smash and Clear, and swinging a racket in a classroom demo is unsafe. Gym exercises are rhythmic 0.5–3 Hz movements with distinct wrist paths and are 100% safe to demo live."),
        ("Q4. Why 50 Hz sampling, 3-second windows (150 samples), and 4 separate files?",
         "Gym reps are 0.5–3 Hz, so 50 Hz satisfies the Nyquist theorem without bloating files. One rep takes 1.5–2.5s, so 3s (150 samples) captures 1–2 full reps. Recording 4 separate files lets us train on Files 1–3 and test on unseen File 4, preventing data leakage."),
        ("Q5. Why did you trim 2.5 seconds from the start and end of each CSV?",
         "Pressing the PWR button at the start and end of recording captures ~2 seconds of reaching for the watch rather than exercising. Trimming 125 rows from each end keeps only pure exercise data."),
        ("Q6. How did you improve accuracy from 78.0% to 90.3%–92.9%?",
         "Our first model memorized static wrist tilt via GlobalAveragePooling1D. Adding rotation-invariant magnitude channels (acc_mag, gyr_mag), replacing GAP with MaxPool + Flatten(), and adding scaling/noise augmentation fixed generalization."),
        ("Q7. Why did you write pure C++ inference instead of using TensorFlow Lite Micro?",
         "Precompiled TFLite Arduino libraries (tflm_esp32) crashed at boot (LoadProhibited) due to ABI mismatches with ESP32 Core 3.3.12. Exporting weights to gym_cnn_weights.h in pure C++ eliminated all crashes and runs in ~2 ms."),
        ("Q8. How did you solve the AMOLED blinking and blank screen issues?",
         "We used the exact 2.06\" QSPI pins (SCLK=11, RST=8) with setBrightness(200), and stopped calling fillScreen() every loop—instead updating only changing numbers in place with foreground + background colors."),
        ("Q9. Why did you add a Wi-Fi File Manager (192.168.4.1)?",
         "Removing the tiny microSD card and plugging it into a laptop adapter after every recording session is slow and inconvenient. Using WiFi.h and WebServer.h lets us view, download, and delete CSVs wirelessly in any browser."),
        ("Q10. What is Flask and how does the Workout Planner web app work?",
         "Flask is a Python web framework that serves our dashboard at 127.0.0.1:5000 and exposes JSON/POST routes (/status, /start, /skip, /stop). A background timer manages PREPARE, ACTIVE, REST, and FINISHED states while bleak receives live BLE rep counts from the watch."),
        ("Q11. Why did you separate speaker_bridge.py and workout_web_app.py?",
         "Separating them lets the user run either simple free-form voice announcements (speaker_bridge.py) or a structured rep-counted workout with rest timers (workout_web_app.py) cleanly without mixing their logic."),
        ("Q12. How does the rep counter work without cluttering the watch screen?",
         "An adaptive peak-valley tracker (lpMag - avgMag) counts reps silently on the watch while an active exercise is detected and sends '<exercise>:<repCount>' over BLE. The watch screen stays clean, while the web app displays and tracks the reps.")
    ]
    for q, a in qas:
        story.append(KeepTogether([
            Paragraph(f"<b>{q}</b>", S_BODY),
            Paragraph(a, ParagraphStyle("QA", parent=S_BODY, leftIndent=14, textColor=colors.HexColor("#334155")))
        ]))

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"Generated exhaustive report: {PDF_PATH}")


if __name__ == "__main__":
    build_report()
