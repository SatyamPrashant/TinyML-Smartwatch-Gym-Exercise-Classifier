"""
Generates the 34-slide PowerPoint presentation with simple, full, easy-to-read English
sentences and well-balanced card layouts (no awkward empty space):
  e:/Smartwatch_IOT_project/presentation_and_updates/03_project_presentation.pptx
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = r"e:\Smartwatch_IOT_project\presentation_and_updates"
ASSET_DIR = os.path.join(BASE_DIR, "assets")
UPLOADS = r"C:\Users\hp\.gemini\antigravity\brain\0503cfc0-5e40-4ca7-ab31-b4811ab9cbb6\.user_uploaded"

IMG_WEBAPP   = os.path.join(UPLOADS, "media_1796394256663_6dcae715.png")
IMG_WIFIBROW = os.path.join(UPLOADS, "media_1796398648157_b4c114fa.png")
IMG_HOME     = os.path.join(UPLOADS, "media_1796398841256_0ce6c8f7.jpg")
IMG_CURLS    = os.path.join(UPLOADS, "media_1796398852204_08e4ecdc.jpg")
IMG_SQUATS   = os.path.join(UPLOADS, "media_1796398879201_94c49d43.jpg")
IMG_JACKS    = os.path.join(UPLOADS, "media_1796398885809_0054e356.jpg")
IMG_WIFIWATC = os.path.join(UPLOADS, "media_1796398899137_f6341173.jpg")
IMG_LIVEAI   = os.path.join(UPLOADS, "media_1796398903050_6b9df5cc.jpg")
IMG_CM       = r"e:\Smartwatch_IOT_project\ml_training\confusion_matrix_new.png"

BG_COLOR     = RGBColor(15, 23, 42)
CARD_COLOR   = RGBColor(30, 41, 59)
CODE_BG      = RGBColor(17, 24, 39)
ACCENT_CYAN  = RGBColor(34, 211, 238)
ACCENT_GOLD  = RGBColor(250, 204, 21)
ACCENT_GREEN = RGBColor(74, 222, 128)
ACCENT_RED   = RGBColor(248, 113, 113)
TEXT_WHITE   = RGBColor(248, 250, 252)
TEXT_MUTED   = RGBColor(148, 163, 184)

TOTAL_SLIDES = 32


def set_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_COLOR


def add_header(slide, title, subtitle=""):
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.24), Inches(12.2), Inches(0.86))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(13)
        p2.font.color.rgb = TEXT_MUTED
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.12), Inches(12.2), Inches(0.03))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_CYAN
    bar.line.fill.background()


def add_card(slide, left, top, width, height, title, paragraphs, title_color=ACCENT_GOLD, font_size=14.5, is_code=False):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = CODE_BG if is_code else CARD_COLOR
    card.line.color.rgb = RGBColor(51, 65, 85)

    tb = slide.shapes.add_textbox(Inches(left + 0.25), Inches(top + 0.20), Inches(width - 0.50), Inches(height - 0.36))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(17.5)
    p.font.bold = True
    p.font.color.rgb = title_color
    p.space_after = Pt(10)

    for text in paragraphs:
        bp = tf.add_paragraph()
        bp.text = text
        bp.font.size = Pt(font_size)
        bp.line_spacing = 1.22
        if is_code:
            bp.font.name = "Consolas"
            bp.font.color.rgb = RGBColor(167, 243, 208)
            bp.space_after = Pt(6)
        else:
            bp.font.color.rgb = TEXT_WHITE
            bp.space_after = Pt(10)


def add_footer(slide, page_num):
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(12.2), Inches(0.32))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = f"M.Tech CSE | NIT Durgapur | IoT Prototype 2026–2027        Slide {page_num}/{TOTAL_SLIDES}"
    p.font.size = Pt(10.5)
    p.font.color.rgb = TEXT_MUTED
    p.alignment = PP_ALIGN.RIGHT


def add_img(slide, path_or_name, left, top, width=None, height=None):
    path = path_or_name if os.path.isabs(path_or_name) else os.path.join(ASSET_DIR, path_or_name)
    if os.path.exists(path):
        kw = {}
        if width is not None: kw["width"] = Inches(width)
        if height is not None: kw["height"] = Inches(height)
        slide.shapes.add_picture(path, Inches(left), Inches(top), **kw)


def build_presentation(output_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1. Title Slide
    s = prs.slides.add_slide(blank); set_bg(s)
    tb = s.shapes.add_textbox(Inches(0.8), Inches(1.2), Inches(11.7), Inches(5.2))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Real-Time Gym Exercise Classification\n& AI Workout Coach on a Smartwatch"
    p.font.size = Pt(40); p.font.bold = True; p.font.color.rgb = TEXT_WHITE; p.alignment = PP_ALIGN.CENTER

    p2 = tf.add_paragraph()
    p2.text = "\nM.Tech CSE  |  NIT Durgapur  |  IoT Prototype 2026–2027"
    p2.font.size = Pt(22); p2.font.bold = True; p2.font.color.rgb = ACCENT_CYAN; p2.alignment = PP_ALIGN.CENTER

    p3 = tf.add_paragraph()
    p3.text = "\nPresented By:\nAshutosh Yadav (26CS4119)   &   Satyam Prashant (26CS4110)"
    p3.font.size = Pt(20); p3.font.color.rgb = ACCENT_GOLD; p3.alignment = PP_ALIGN.CENTER

    p4 = tf.add_paragraph()
    p4.text = "\nHardware: Waveshare ESP32-S3-Touch-AMOLED-2.06  |  Edge AI (TinyML) + BLE Bluetooth Speaker Audio"
    p4.font.size = Pt(14); p4.font.color.rgb = TEXT_MUTED; p4.alignment = PP_ALIGN.CENTER

    # 2. Problem Statement & Motivation
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "1. Problem Statement & Motivation", "Why did we build a smart workout assistant on a wristwatch?")
    add_card(s, 0.55, 1.38, 5.95, 5.4, "The Everyday Problem in the Gym", [
        "When people work out at the gym, they usually have to stop between sets and manually type their exercises and repetition counts into a phone app, which breaks focus.",
        "Many commercial fitness watches depend on the internet and send your personal sensor data to a remote cloud server, which causes delay and needs a constant connection.",
        "Our goal is to build a standalone, battery-powered smartwatch that automatically understands which exercise you are doing right on your wrist, displays it clearly, and guides you with voice announcements."
    ], ACCENT_GOLD, 14.5)
    add_card(s, 6.8, 1.38, 5.95, 5.4, "How Our Prototype Solves This", [
        "We trained a lightweight Artificial Intelligence model (a 1D Convolutional Neural Network) and placed it directly inside the smartwatch's memory using pure C++.",
        "The watch has a touchscreen home menu with two built-in modes: a wireless Data Logger (to record training data) and a Live AI Classifier (to recognize exercises in real time).",
        "On the laptop side, a lightweight Python bridge connects over Bluetooth Low Energy and announces each detected exercise out loud through a Bluetooth speaker."
    ], ACCENT_GREEN, 14.5)
    add_footer(s, 2)

    # 3. Scope Selection
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "2. Project Scope: Why Gym Exercises Instead of Badminton?", "Making a smart engineering choice for accuracy and safe live demonstration")
    add_card(s, 0.55, 1.38, 5.95, 5.4, "Why Badminton Was Too Risky in 7 Days", [
        "A badminton swing happens in less than 0.3 seconds with extreme wrist speed (more than 16g force), making it very hard to catch a single shot cleanly.",
        "Shots like Overhead Smash and Clear follow almost the exact same arm path, so a wrist sensor easily confuses them.",
        "Collecting badminton data needs a court and a partner feeding shuttlecocks, and we cannot safely swing a racket inside a classroom during our final demo."
    ], ACCENT_RED, 14.5)
    add_card(s, 6.8, 1.38, 5.95, 5.4, "Why Gym Exercises Work So Well", [
        "Gym exercises like squats, bicep curls, shoulder press, and jumping jacks are smooth, repeating movements (roughly 0.5 to 3 repetitions per second).",
        "Each of these exercises moves the wrist along a completely different path and angle, so the AI model can tell them apart reliably.",
        "We can record clean data indoors and demonstrate the watch live right in front of the evaluation panel without needing any extra equipment."
    ], ACCENT_GREEN, 14.5)
    add_footer(s, 3)

    # 4. Watch Hardware Overview
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "3. Smartwatch Hardware Overview", "Inside the Waveshare ESP32-S3-Touch-AMOLED-2.06 board")
    add_card(s, 0.55, 1.38, 7.7, 5.4, "Main Hardware Parts & What Each One Does", [
        "ESP32-S3R8 Brain: A dual-core 240 MHz microcontroller with special math instructions that help run AI calculations quickly.",
        "Memory: Includes 512 KB fast RAM, 8 MB extra PSRAM, and 32 MB Flash storage (enough space for our UI, Wi-Fi server, Bluetooth, and AI weights).",
        "2.06-inch AMOLED Screen & Touch: High-contrast 410×502 color display (CO5300 chip) paired with a capacitive touchscreen sensor (FT3168 chip).",
        "QMI8658 Motion Sensor: A tiny 6-axis sensor that measures both straight-line acceleration and wrist rotation.",
        "MicroSD Slot & Battery: Holds our recorded CSV files and runs wirelessly on a 3.7V rechargeable lithium battery managed by the AXP2101 power chip."
    ], ACCENT_CYAN, 14)
    add_img(s, IMG_HOME, 8.65, 1.42, height=5.25)
    add_footer(s, 4)

    # 5. Hardware Block Diagram
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "4. Hardware Architecture & GPIO Pin Connections", "How the ESP32-S3 processor talks to every sensor and screen pin")
    add_img(s, "fig1_hardware_block.png", 0.65, 1.32, width=12.0)
    add_footer(s, 5)

    # 6. Hardware Limitations
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "5. Hardware Limitations & How We Worked Around Them", "Real physical limits of the smartwatch hardware")
    add_card(s, 0.55, 1.38, 12.2, 5.4, "Four Hardware Constraints We Discovered & Solved", [
        "1. No Standard Bluetooth Audio (Bluetooth Classic): Normal Bluetooth speakers use Bluetooth Classic (A2DP) to play music, but the ESP32-S3 chip only has Bluetooth Low Energy (BLE 5.0). So the watch cannot pair directly to a speaker. Instead, the watch sends a short text message over BLE to our laptop, and the laptop speaks it out loud through the Bluetooth speaker.",
        "2. Weak Onboard Watch Speaker: The watch's tiny onboard audio hardware is too quiet for a classroom or gym, so routing audio through a laptop-connected Bluetooth speaker gives loud, clear voice feedback.",
        "3. SD Card Formatting Rule: The watch's SD_MMC hardware driver only understands the FAT32 file system; exFAT or NTFS cards will fail to mount.",
        "4. Power Button Rule: Plugging in the USB-C cable automatically turns the watch on; when running on battery, you must hold the PWR button for 6 seconds to power off completely."
    ], ACCENT_RED, 13.8)
    add_footer(s, 6)

    # 7. Software Challenges & Debugging Wins
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "6. Software Challenges & How We Fixed Them", "Important bugs we solved while building the watch firmware")
    add_card(s, 0.55, 1.38, 12.2, 5.4, "Real Firmware Bugs Solved Step by Step", [
        "1. SensorLib Crash: At first, using the popular SensorLib library caused the watch to crash and reboot every second because it was incompatible with the latest ESP32 software (v3.3.12). We solved this by writing our own 40-line direct I2C driver using Wire.h.",
        "2. Blank Screen Issue: Waveshare's 2.06-inch watch uses different display pins (SCLK=11, RST=8) than smaller models and starts at zero brightness. Setting the exact pins and calling setBrightness(200) lit up the screen.",
        "3. Screen Blinking Issue: Clearing the whole screen every 0.5 seconds made the display flicker. We fixed this by drawing static labels only once and updating only the changing numbers in place.",
        "4. TensorFlow Library Crash: Precompiled TFLite Micro libraries crashed on ESP32 v3.3.12, so we exported our trained model into plain C++ arrays (gym_cnn_weights.h) that never crash."
    ], ACCENT_GREEN, 13.8)
    add_footer(s, 7)

    # 8. Sensors Physics & Math
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "7. How the QMI8658 Motion Sensor Works", "Understanding accelerometer and gyroscope readings mathematically")
    add_img(s, "fig5_imu_physics.png", 0.6, 1.32, width=12.1)
    add_card(s, 0.6, 5.80, 12.1, 1.15, "Why Do We Use Both Sensors Together?", [
        "Even when your arm is still, the accelerometer feels Earth's gravity (-1g) and tells us which way your wrist is tilted. The gyroscope ignores gravity and measures how fast your wrist twists (degrees per second). Together, they easily separate exercises like Bicep Curls from Shoulder Press."
    ], ACCENT_CYAN, 13)
    add_footer(s, 8)

    # 9. Target Classes & Overlap
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "8. Target Classes & Overlap Analysis", "Choosing 5 distinct classes so the AI does not get confused")
    add_card(s, 0.55, 1.38, 7.2, 5.4, "The 5 Classes Our Watch Recognizes", [
        "1. jumping_jacks: Wide arm sweeps above your head create the largest acceleration (up to 8g) and fast wrist rotation.",
        "2. bicep_curls: Your forearm swings up and down in front of your body, creating a strong rotational wave in the gyroscope.",
        "3. shoulder_press: Your hand pushes straight up above your head with strong upward acceleration and very little wrist twisting.",
        "4. squats: Holding your arms forward while squatting creates a smooth, slow up-and-down vertical wave.",
        "5. rest: Normal standing, sitting, walking, and checking your watch so the AI knows when you are NOT exercising."
    ], ACCENT_GREEN, 14)
    add_card(s, 8.05, 1.38, 4.7, 5.4, "Why We Avoided Push-ups & Planks", [
        "During push-ups and planks, your hands stay flat on the floor and your wrists barely move, giving almost no useful signal to a smartwatch.",
        "Why 'rest' is mandatory: Without a rest class, the AI would be forced to guess one of the 4 exercises even while you are just walking around."
    ], ACCENT_GOLD, 14)
    add_footer(s, 9)

    # 10. Real Recorded Waveforms
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "9. Real Sensor Waveforms Recorded from Our Watch", "Actual 50 Hz accelerometer and gyroscope graphs from our collected CSV files")
    add_img(s, "fig6_real_data_waveforms.png", 1.1, 1.25, width=11.1)
    add_footer(s, 10)

    # 11. Unified Touchscreen Home Screen
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "10. Unified Touchscreen Watch Interface", "Keeping Data Collection and Live AI together in one app")
    add_card(s, 0.55, 1.38, 7.6, 5.4, "How the Home Screen Works", [
        "Instead of uploading one program for data collection and a different program for AI testing, we combined both into one unified app (03_smartwatch_app.ino).",
        "When the watch turns on, the FT3168 touchscreen controller lets you tap between two big buttons on the Home Screen:",
        "  • GYM DATA LOGGER (Blue Button): Opens the 50 Hz microSD recorder and the Wi-Fi File Manager.",
        "  • LIVE CLASSIFIER (Green Button): Starts the real-time AI model and Bluetooth audio link.",
        "Every screen also has a '< HOME' button in the top-right corner so we can demonstrate both features live to the judges."
    ], ACCENT_CYAN, 14)
    add_img(s, IMG_HOME, 8.65, 1.42, height=5.25)
    add_footer(s, 11)

    # 12. Data Logger Mode on Watch
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "11. Data Logger Mode on the Watch", "Wireless 50 Hz recording for every exercise class")
    add_img(s, IMG_CURLS, 0.7, 1.42, height=4.4)
    add_img(s, IMG_SQUATS, 4.9, 1.42, height=4.4)
    add_img(s, IMG_JACKS, 9.1, 1.42, height=4.4)
    add_card(s, 0.7, 5.95, 11.9, 0.98, "Simple Physical Controls While Exercising", [
        "Press BOOT briefly to pick an exercise class, then press PWR briefly to start or stop saving a CSV file onto the microSD card. Live ACC and GYR numbers update smoothly on screen."
    ], ACCENT_GOLD, 13.5)
    add_footer(s, 12)

    # 13. Wi-Fi File Manager
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "12. Built-In Wi-Fi File Manager (192.168.4.1)", "Downloading and deleting SD card files wirelessly without removing the card")
    add_img(s, IMG_WIFIWATC, 0.55, 1.42, height=5.25)
    add_img(s, IMG_WIFIBROW, 4.2, 1.42, width=8.55)
    add_card(s, 4.2, 5.65, 8.55, 1.25, "Why Wi-Fi File Management Saves So Much Time", [
        "Using <WiFi.h> and <WebServer.h>, holding BOOT for 1.5 seconds turns the watch into a Wi-Fi hotspot ('Watch_SD'). Opening 192.168.4.1 in any browser lets us view, download, or delete CSV files directly—saving us from popping out the tiny microSD card every time."
    ], ACCENT_GREEN, 13)
    add_footer(s, 13)

    # 14. Firmware Header Files & Libraries
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "13. Watch Code Header Files & Libraries (.ino)", "What each #include library brings into 03_smartwatch_app.ino")
    add_card(s, 0.55, 1.38, 5.95, 5.4, "Built-in ESP32 Libraries", [
        "<Wire.h>: Lets the watch talk over the 2-wire I2C bus (pins 15 and 14) to read the motion sensor and the touchscreen.",
        "<SD_MMC.h>: Connects to the microSD card slot so we can create, count, read, and delete CSV files.",
        "<WiFi.h> & <WebServer.h>: Creates the 'Watch_SD' Wi-Fi hotspot and runs the webpage at 192.168.4.1.",
        "<BLEDevice.h>, <BLEServer.h>, <BLE2902.h>: Lets the watch broadcast exercise results over Bluetooth Low Energy to our laptop."
    ], ACCENT_CYAN, 13.5)
    add_card(s, 6.8, 1.38, 5.95, 5.4, "Display, Math & AI Model Headers", [
        "<Arduino_GFX_Library.h>: Draws rounded buttons, text, and colors on the 410×502 AMOLED screen using fast 4-lane QSPI.",
        "<math.h>: Gives us sqrtf() (square root for motion magnitude) and expf() (used in Softmax probability math).",
        "\"gym_cnn_weights.h\": Our own header file exported from Google Colab that stores the trained 1D-CNN numbers inside the watch."
    ], ACCENT_GOLD, 13.5)
    add_footer(s, 14)

    # 15. Firmware Flowchart
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "14. Watch Firmware Flowchart", "How the program handles sensors, display, touch, and Wi-Fi at the same time")
    add_img(s, "fig3_firmware_flowchart.png", 1.35, 1.25, width=10.6)
    add_footer(s, 15)

    # 16. Code Deep Dive Part 1: Direct I2C Driver
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "15. Watch Code Explained (Part 1): Reading the Motion Sensor", "How initQMI8658() and readQMI8658() talk to the hardware directly")
    add_card(s, 0.55, 1.38, 5.95, 5.4, "Plain-English Explanation", [
        "First, initQMI8658() knocks on I2C address 0x6B and asks for its ID register (WHO_AM_I). If the chip replies 0x05, we know the sensor is ready.",
        "Next, it configures the sensor's range to ±8g for acceleration and ±1024 degrees/sec for rotation, and turns both sensors on.",
        "Every 20 milliseconds, readQMI8658() grabs 12 bytes in one burst, glues each pair of bytes into a signed 16-bit number, and divides by 4096.0 and 32.0 to get real units."
    ], ACCENT_CYAN, 14)
    add_card(s, 6.8, 1.38, 5.95, 5.4, "Actual C++ Code in 03_smartwatch_app.ino", [
        "Wire.beginTransmission(qmiAddr);",
        "Wire.write(0x35); // Start at AX_L register",
        "Wire.endTransmission(false);",
        "Wire.requestFrom(qmiAddr, (uint8_t)12);",
        "int16_t rawAx = Wire.read() | (Wire.read() << 8);",
        "// ... same for ay, az, gx, gy, gz ...",
        "ax = rawAx / 4096.0f;  // Convert to g",
        "gx = rawGx / 32.0f;    // Convert to deg/s"
    ], ACCENT_GOLD, 13, is_code=True)
    add_footer(s, 16)

    # 17. Code Deep Dive Part 2: 50 Hz Timer & Flicker-Free UI
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "16. Watch Code Explained (Part 2): Exact 50 Hz Timing & Smooth UI", "Why we use micros() instead of delay() and how we stopped screen flicker")
    add_card(s, 0.55, 1.38, 5.95, 5.4, "Keeping an Exact 50 Hz Clock", [
        "Our AI model expects every sensor reading to be spaced evenly—exactly 20 milliseconds apart (50 samples per second).",
        "If we used delay(20), drawing on the screen would add extra delay and ruin the timing.",
        "Instead, we check the watch's microsecond clock (micros() - nextSampleUs >= 0) and step forward by 20,000 microseconds each tick. SD card writes are flushed once per second so saving never slows down sampling."
    ], ACCENT_GREEN, 14)
    add_card(s, 6.8, 1.38, 5.95, 5.4, "Stopping the AMOLED Screen Flicker", [
        "Earlier, calling fillScreen(BLACK) every half-second erased the entire screen and redrew everything, causing a visible blink.",
        "We fixed this by drawing the titles and buttons only once when entering a screen.",
        "For live numbers like ACC, GYR, and Confidence %, we pass both text color and background color (setTextColor(WHITE, BLACK)) so only those few characters are overwritten cleanly."
    ], ACCENT_CYAN, 14)
    add_footer(s, 17)

    # 18. Code Deep Dive Part 3: Touch & Wi-Fi Handlers
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "17. Watch Code Explained (Part 3): Touchscreen & Wi-Fi Server", "How finger taps and browser downloads work inside the watch")
    add_card(s, 0.55, 1.38, 5.95, 5.4, "Detecting Finger Taps (readTouch)", [
        "The FT3168 touch chip sits at I2C address 0x38. Every 300 ms, readTouch(tx, ty) checks if at least one finger is touching the glass.",
        "If yes, it reads the X and Y pixel coordinates of your finger.",
        "On the Home Screen, tapping the top blue box (Y between 120 and 280) opens the Data Logger; tapping the bottom green box (Y between 300 and 460) opens the Live AI Classifier."
    ], ACCENT_GOLD, 14)
    add_card(s, 6.8, 1.38, 5.95, 5.4, "How the 192.168.4.1 Webpage Works", [
        "When Wi-Fi mode turns on, the watch creates a local network called 'Watch_SD' and listens on port 80 with three routes:",
        "  • '/' (handleRoot): Scans the SD card and builds an HTML table showing every CSV file and its size.",
        "  • '/download' (handleDownload): Sends the chosen CSV file straight to your laptop browser.",
        "  • '/delete' (handleDelete): Deletes unwanted test files directly from the microSD card."
    ], ACCENT_GREEN, 14)
    add_footer(s, 18)

    # 19. Data Collection & Cleaning
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "18. Data Collection & Latency Trimming (clean_dataset.py)", "How we recorded 20 clean datasets and removed button-press noise")
    add_card(s, 0.55, 1.38, 5.95, 5.4, "Recording Rules We Followed", [
        "We wore the watch snugly on the right wrist with the screen text upright so the X, Y, and Z sensor directions stayed identical across all recordings.",
        "We recorded 4 separate 60-second files for each of the 5 classes (20 files total, ~3,000 rows per file at an exact 50.0 Hz rate).",
        "For the 'rest' class, we recorded standing still, walking normally, drinking water, and checking the watch so it wouldn't trigger falsely during daily life."
    ], ACCENT_CYAN, 14)
    add_card(s, 6.8, 1.38, 5.95, 5.4, "Why We Trimmed Start & End Latency", [
        "Whenever you press the PWR button to start and stop recording, the first ~2 seconds and last ~2 seconds capture you reaching for the button instead of exercising.",
        "Our Python script clean_dataset.py automatically removes the first 2.5 seconds (125 rows) and last 2.5 seconds (125 rows) from every CSV file.",
        "It also resets the timestamps to start at 0 ms and saves the clean ~55-second files into the dataset_clean folder."
    ], ACCENT_GOLD, 14)
    add_footer(s, 19)

    # 20. Why 50 Hz, 3s Window, 4 Sets?
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "19. Design Choices: Sampling Rate, Window Size & File Splits", "Why we picked 50 Hz, 150-sample windows, and 4 separate recordings")
    add_card(s, 0.55, 1.38, 3.85, 5.4, "Why 50 Hz?", [
        "Human gym repetitions happen slowly—usually 0.5 to 3 times per second.",
        "By the Nyquist Theorem, sampling at 50 times per second (50 Hz) captures every smooth curve cleanly.",
        "Faster rates like 200 Hz would create huge files and slow down the watch for no extra accuracy."
    ], ACCENT_CYAN, 14)
    add_card(s, 4.7, 1.38, 3.85, 5.4, "Why 3s (150 Samples)?", [
        "At 50 Hz, a 3-second window contains 50 × 3 = 150 readings.",
        "One full squat or bicep curl takes about 1.5 to 2.5 seconds, so 3 seconds guarantees at least 1 to 2 full repetitions fit inside every window.",
        "Sliding the window forward by 1 second gives fresh predictions every second."
    ], ACCENT_GOLD, 14)
    add_card(s, 8.85, 1.38, 3.9, 5.4, "Why 4 Separate Files?", [
        "Overlapping windows from the same recording look almost identical.",
        "If we mixed all windows randomly, the test set would contain near-copies of training data (fake 99% accuracy).",
        "Training on Files 1–3 and testing on unseen File 4 proves our model truly works on new sessions."
    ], ACCENT_GREEN, 14)
    add_footer(s, 20)

    # 21. Model Training in Google Colab
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "20. Training the AI Model in Google Colab", "Step-by-step walkthrough of train_gym_model.ipynb")
    add_card(s, 0.55, 1.38, 12.2, 5.4, "What Happens Inside Our Google Colab Notebook", [
        "1. Adding Rotation-Invariant Channels (Cell 2): Besides the 6 raw axes (ax, ay, az, gx, gy, gz), we calculate total acceleration |a| and total rotation |ω|. These 2 extra channels stay the same even if your wrist is tilted slightly differently, giving 150×8 windows.",
        "2. Z-Score Normalization: We calculate the average (mean) and spread (std) using only the training files (Files 1–3) and scale all numbers so acceleration (~1g) and gyroscope (~200 dps) are treated fairly.",
        "3. Data Augmentation (Cell 3): We create extra training examples with slight random speed/strength scaling (0.85× to 1.15×) and tiny random noise so the model handles different workout speeds.",
        "4. Training & Honest Testing (Cells 3–4): We train the 1D-CNN for 30 epochs and test it strictly on File 4, which the model has never seen before."
    ], ACCENT_CYAN, 13.8)
    add_footer(s, 21)

    # 22. CNN Architecture Diagram
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "21. 1D-CNN Architecture & Layer Shapes", "How a 150×8 motion window turns into 5 exercise probabilities")
    add_img(s, "fig7_cnn_architecture.png", 0.65, 1.48, width=12.0)
    add_card(s, 0.65, 5.48, 12.0, 1.42, "Why This Architecture Worked So Much Better", [
        "Our first model used GlobalAveragePooling1D, which averaged out the timing of the motion and scored 78.0% because it memorized wrist tilt. Switching to MaxPooling + Flatten() kept the repeating up-and-down rhythm intact and boosted unseen accuracy to 90.3%–92.9%."
    ], ACCENT_GOLD, 13.5)
    add_footer(s, 22)

    # 23. Mathematical Foundations
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "22. Mathematical Foundations of the AI Pipeline", "Simple explanation of the formulas powering our model")
    add_card(s, 0.55, 1.38, 5.95, 5.4, "Preprocessing & Feature Math", [
        "Z-Score Normalization:  x_norm = (x - μ) / σ. This centers every sensor channel around 0 so large gyroscope numbers don't overpower small accelerometer numbers.",
        "Total Magnitude:  |a| = sqrt(ax² + ay² + az²). Even if you twist your watch, the total length of the motion vector stays the same.",
        "1D Convolution:  Slides a small pattern-detector filter (length 5 or 3) across time and applies ReLU (keeps positive matches, sets negatives to 0) to spot curls, presses, and jumps."
    ], ACCENT_CYAN, 13.8)
    add_card(s, 6.8, 1.38, 5.95, 5.4, "Prediction & Smoothing Math", [
        "MaxPooling1D: Picks the strongest match inside each small time chunk, shrinking the data size while keeping the important peaks.",
        "Dense Layers & Softmax:  P(c) = exp(z_c) / Σ exp(z_j). Converts the final 5 raw scores into clean percentages that add up to 100%.",
        "3-Window Majority Vote: Looks at the last 3 consecutive 1-second predictions and picks whichever exercise appeared at least twice, removing brief 1-second glitches."
    ], ACCENT_GOLD, 13.8)
    add_footer(s, 23)

    # 24. Updated Confusion Matrix
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "23. Model Performance & Updated Confusion Matrix", "Real accuracy measured on unseen test recordings (File 4)")
    add_img(s, IMG_CM, 0.7, 1.36, height=5.35)
    add_card(s, 6.95, 1.38, 5.8, 5.35, "What the Confusion Matrix Shows", [
        "First Attempt (78.0%): The model confused Bicep Curls File 4 with Rest because the wrist was tilted slightly differently.",
        "Updated Model (90.3%–92.9%): Adding rotation-invariant magnitude channels and Flatten() fixed the problem without needing to re-collect any data!",
        "Jumping Jacks, Squats, and Shoulder Press achieved 100% recall—every single test window was classified accurately.",
        "During live wear, the 3-window smoother filters out isolated slips for steady real-time tracking."
    ], ACCENT_GREEN, 14)
    add_footer(s, 24)

    # 25. Python to C/C++ Conversion
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "24. Converting Python AI to C/C++ (gym_cnn_weights.h)", "How we move the trained neural network from Google Colab onto the watch")
    add_card(s, 0.55, 1.38, 5.95, 5.4, "How Python Exports Weights to C++", [
        "Our smartwatch only runs compiled C++ code and cannot run Python or TensorFlow directly.",
        "Because precompiled TFLite Arduino libraries crashed on ESP32 v3.3.12, Cell 6 of our Colab notebook extracts all trained numbers from Keras using layer.get_weights().",
        "It writes those weights, biases, and normalization values as plain C++ arrays inside a single 69 KB header file called gym_cnn_weights.h."
    ], ACCENT_CYAN, 14)
    add_card(s, 6.8, 1.38, 5.95, 5.4, "What gym_cnn_weights.h Looks Like", [
        "const int NUM_CLASSES = 5;",
        "const int WINDOW_SIZE = 150;",
        "const char* GYM_CLASSES[] = {\"bicep_curls\", ...};",
        "const float FEAT_MEAN[8] = { -0.152215f, ... };",
        "const float FEAT_STD[8]  = {  0.404677f, ... };",
        "const float CONV1_W[640] = { ... }; // Conv1 weights",
        "const float CONV2_W[1152]= { ... }; // Conv2 weights",
        "const float D1_W[3840], D2_W[80];   // Dense layers"
    ], ACCENT_GOLD, 13, is_code=True)
    add_footer(s, 25)

    # 26. Running CNN in Pure C++ inside .ino
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "25. Running the CNN in Pure C++ on the Watch", "What happens every 1 second inside runInference()")
    add_card(s, 0.55, 1.38, 12.2, 5.4, "Four Simple Steps Inside runInference()", [
        "1. Circular Ring Buffer: At 50 Hz, every new IMU reading (6 raw axes + 2 magnitudes) is stored in a rolling 150-slot memory array (ringBuf[150][8]), always keeping the latest 3 seconds of movement.",
        "2. Normalization: Once every second, those 150 samples are scaled using FEAT_MEAN and FEAT_STD so they match the exact scale used during Colab training.",
        "3. Pure C++ Neural Network: Simple nested for-loops multiply the numbers through Conv1D, MaxPool1D, Conv1D, MaxPool1D, Dense, and Softmax in about 2 milliseconds.",
        "4. Output & BLE Notify: Applies the 3-window majority vote, updates lastPredClass and lastPredConf, and sends the detected exercise name over BLE whenever the class changes."
    ], ACCENT_GREEN, 14.5)
    add_footer(s, 26)

    # 27. Live AI Classifier on Watch
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "26. Live AI Classifier Mode on the Watch", "Clean wearable display showing live prediction and Bluetooth status")
    add_card(s, 0.55, 1.38, 7.7, 5.4, "What You See on the Watch Screen", [
        "Top Status Line: Shows MODEL: OK in green (meaning the C++ weights are loaded) and BLE: LINKED in green when connected to your laptop.",
        "Detected Exercise: Shows the active exercise name in large green letters (or grey when resting).",
        "Confidence Percentage: Shows how sure the AI is (for example, Conf: 100.0% while doing squats).",
        "Bluetooth Speaker Trigger: Whenever you switch to a new exercise, the watch sends a short BLE notification to the laptop so the Bluetooth speaker announces it aloud."
    ], ACCENT_CYAN, 14)
    add_img(s, IMG_LIVEAI, 8.65, 1.42, height=5.25)
    add_footer(s, 27)

    # 28. Benefits of TinyML
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "27. Why TinyML? Benefits of Running AI on the Watch", "Why Edge AI is better than sending all sensor data to the cloud")
    cards = [
        ("Instant Response (~2 ms)", ["The entire neural network finishes in ~2 milliseconds right inside the watch, so there is zero waiting for internet servers."], ACCENT_CYAN),
        ("Works 100% Offline", ["Exercise recognition works anywhere—even in a basement gym with no Wi-Fi or mobile signal."], ACCENT_GREEN),
        ("Private & Free Forever", ["Your raw wrist movement data never leaves your watch, and there are zero cloud server or API fees."], ACCENT_GOLD),
        ("Battery Friendly", ["Because the watch only sends tiny text labels over BLE instead of streaming 50 Hz raw data, the battery lasts much longer."], ACCENT_CYAN),
    ]
    for i, (t, b, c) in enumerate(cards):
        add_card(s, 0.55 + (i%2)*6.25, 1.38 + (i//2)*2.75, 5.95, 2.52, t, b, c, 14)
    add_footer(s, 28)

    # 29. BLE Speaker Pipeline Flowchart
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "28. Real-Time Bluetooth Speaker Audio Pipeline", "How the watch announces exercises aloud via speaker_bridge.py")
    add_img(s, "fig8_speaker_flowchart.png", 0.65, 1.55, width=12.0)
    add_card(s, 0.65, 5.45, 12.0, 1.45, "Why Use a Companion Audio Bridge?", [
        "Since the ESP32-S3 chip only supports Bluetooth Low Energy (BLE) and cannot pair directly to a standard Bluetooth Classic speaker, our Python script bridges that gap cleanly—giving loud, crystal-clear announcements through any Bluetooth speaker."
    ], ACCENT_GOLD, 13.5)
    add_footer(s, 29)

    # 30. Mode 1: Real-Time Speaker Mode
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "29. Bluetooth Audio Code Explained (speaker_bridge.py)", "Libraries and logic powering real-time spoken feedback")
    add_card(s, 0.55, 1.38, 5.95, 5.4, "Python Libraries Used (Plain English)", [
        "bleak & asyncio: The bleak library scans for our watch ('GymWatch_S3') over Bluetooth Low Energy and listens for incoming messages without freezing the program.",
        "queue & threading: Speaking a word out loud takes 1–2 seconds. We put a waiting list (queue) and a separate background worker (thread) so Bluetooth never stalls while the speaker is talking.",
        "subprocess + Windows System.Speech: Calls Windows' built-in voice synthesizer safely in a separate process so it never clashes with bleak."
    ], ACCENT_CYAN, 13.8)
    add_card(s, 6.8, 1.38, 5.95, 5.4, "How the Program Logic Works", [
        "1. Whenever the watch detects a movement, it sends a short text message over BLE to the laptop.",
        "2. The function on_notify() reads the exercise name (e.g., 'squats' or 'bicep_curls').",
        "3. It compares the name with last_spoken_label. If it is the same exercise you were already doing, it stays quiet so it doesn't repeat annoyingly.",
        "4. Whenever you switch exercises, the background worker speaks the new exercise out loud through your Bluetooth speaker."
    ], ACCENT_GREEN, 13.8)
    add_footer(s, 30)

    # 31. Timeline & Future Scope
    s = prs.slides.add_slide(blank); set_bg(s)
    add_header(s, "30. Project Summary & Future Scope", "Everything achieved in 7 days and where this project can go next")
    add_card(s, 0.55, 1.38, 5.95, 5.4, "What We Achieved", [
        "Hardware Bring-Up: Configured QMI8658 IMU, SD_MMC, CO5300 AMOLED, FT3168 touch, and buttons on Waveshare ESP32-S3.",
        "Wireless Data Pipeline: Built a flicker-free 50 Hz Data Logger + Wi-Fi File Manager (192.168.4.1) and collected 20 clean datasets.",
        "End-to-End AI & Audio: Trained a 1D-CNN (90.3%–92.9% unseen accuracy), deployed pure C++ weights on the watch, and built real-time BLE Bluetooth speaker announcements."
    ], ACCENT_GREEN, 14)
    add_card(s, 6.8, 1.38, 5.95, 5.4, "Future Scope", [
        "Build an interactive Workout Planner & Repetition Counter web dashboard to guide structured sets and rest timers.",
        "Add more gym exercises (such as lateral raises, lunges, and dumbbell rows) and collect data from more volunteers.",
        "Add form-quality feedback to warn the user if a repetition is too fast or incomplete."
    ], ACCENT_CYAN, 14)
    add_footer(s, 31)

    # 32. Thank You Slide
    s = prs.slides.add_slide(blank); set_bg(s)
    tb = s.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.3), Inches(3.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Thank You!"
    p.font.size = Pt(54); p.font.bold = True; p.font.color.rgb = ACCENT_CYAN; p.alignment = PP_ALIGN.CENTER

    p2 = tf.add_paragraph()
    p2.text = "\nQuestions & Live Demonstration"
    p2.font.size = Pt(24); p2.font.color.rgb = TEXT_WHITE; p2.alignment = PP_ALIGN.CENTER

    p3 = tf.add_paragraph()
    p3.text = "\nAshutosh Yadav (26CS4119)   |   Satyam Prashant (26CS4110)\nM.Tech CSE  |  NIT Durgapur  |  IoT Prototype 2026–2027"
    p3.font.size = Pt(17); p3.font.color.rgb = ACCENT_GOLD; p3.alignment = PP_ALIGN.CENTER
    add_footer(s, 32)

    prs.save(output_path)
    print(f"Saved {TOTAL_SLIDES}-slide presentation to: {output_path}")


if __name__ == "__main__":
    build_presentation(os.path.join(BASE_DIR, "03_project_presentation.pptx"))
