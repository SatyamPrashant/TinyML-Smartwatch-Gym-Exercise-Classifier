# Smartwatch AI Gym Exercise Classifier & Workout Coach

![ESP32-S3](https://img.shields.io/badge/Hardware-ESP32--S3--AMOLED--2.06-0284c7?style=for-the-badge)
![TinyML](https://img.shields.io/badge/Edge%20AI-Pure%20C%2B%2B%201D--CNN-10b981?style=for-the-badge)
![Accuracy](https://img.shields.io/badge/Unseen%20Accuracy-90.3%25--92.9%25-f59e0b?style=for-the-badge)
![Python](https://img.shields.io/badge/Companion-Python%20%7C%20BLE%20%7C%20Flask-8b5cf6?style=for-the-badge)

An **Edge AI (TinyML) + IoT Smartwatch Prototype** built on the **Waveshare ESP32-S3-Touch-AMOLED-2.06**.  
This project classifies 5 gym activities (`jumping_jacks`, `bicep_curls`, `shoulder_press`, `squats`, and `rest`) in real time **directly on the wrist** using a pure C++ 1D Convolutional Neural Network (1D-CNN)—requiring no cloud server or internet connection. It also pairs over Bluetooth Low Energy (BLE) with two Python companion modes: a **Real-Time Bluetooth Speaker Announcer** and an interactive **Flask AI Workout Planner Web App**.

**Author:** Satyam Prashant (`26CS4119`)  
**Institution:** M.Tech CSE, NIT Durgapur (IoT Prototype 2026–2027)

---

## 1. Problem Statement & Motivation
Manual workout logging forces users to stop between sets and type into a mobile app, while cloud-based fitness trackers rely on continuous internet connectivity and stream raw sensor data to external servers.  
Our goal was to design a **self-contained, battery-powered wearable** that:
1. Captures wrist motion at a fixed **50 Hz** sampling rate using an onboard 6-axis IMU.
2. Runs neural network inference **on-device in ~2 milliseconds** using pure C++ (no external TinyML runtime crashes).
3. Displays the detected exercise and confidence percentage on a **2.06" AMOLED touchscreen** and announces it aloud through a **Bluetooth speaker**.

---

## 2. Hardware Architecture & Constraints
The prototype runs on the **Waveshare ESP32-S3-Touch-AMOLED-2.06** development board:
- **MCU:** ESP32-S3R8 Dual-Core Xtensa LX7 @ 240 MHz, 512 KB SRAM, 8 MB OPI PSRAM, 32 MB Flash.
- **Motion Sensor:** **QMI8658** 6-axis IMU (`±8g` 3-axis accelerometer + `±1024 °/s` 3-axis gyroscope) over I2C (`SDA=15, SCL=14`, address `0x6B`).
- **Display & Touch:** `410×502` **CO5300** AMOLED over QSPI (`CS=12, SCLK=11, D0-3=4..7, RST=8`) + **FT3168** capacitive touch over I2C (`0x38`).
- **Storage & Power:** MicroSD (TF) card slot via 1-bit `SD_MMC` (`CLK=2, CMD=1, D0=3`) + **AXP2101** PMIC with 3.7V LiPo battery.
- **Why a BLE Audio Bridge?** The ESP32-S3 silicon supports **Bluetooth Low Energy (BLE 5.0)** but does not include Bluetooth Classic (A2DP) hardware required by standard Bluetooth speakers. Therefore, the watch sends lightweight exercise labels over BLE to a laptop, which speaks them aloud through any paired Bluetooth speaker.

| Waveshare ESP32-S3-Touch-AMOLED-2.06 |
| :---: |
| <img src="docs/images/ppt/waveshare_hardware.png" width="460" alt="Waveshare Hardware"/> |

---

## 3. Unified Smartwatch Interface & Wireless File Manager
Instead of flashing separate firmware for data collection and live inference, we containerized both inside a single touchscreen application (`firmware/03_smartwatch_app/03_smartwatch_app.ino`):
- **Home Screen:** Tap **`GYM DATA LOGGER`** (blue) or **`LIVE CLASSIFIER`** (green).
- **Gym Data Logger Mode:** Samples the QMI8658 at a deterministic **50 Hz** (`micros()` timer every `20,000 µs`), writes `timestamp_ms,ax,ay,az,gx,gy,gz` to FAT32 microSD, and updates `ACC`/`GYR` values in place without screen flicker.
- **Built-in Wi-Fi File Manager (`192.168.4.1`):** Holding `BOOT` for 1.5s starts a local Wi-Fi Access Point (`Watch_SD`) and HTTP server (`<WiFi.h>` + `<WebServer.h>`), allowing us to view, download, and delete `.csv` files directly in a browser without physically removing the microSD card.
- **Live AI Classifier Mode:** Displays `MODEL: OK`, `BLE: LINKED`, the smoothed exercise prediction, and Softmax confidence percentage.

### Smartwatch Interface (AMOLED + Capacitive Touch)
| Touchscreen Home Screen | 50 Hz Data Logger | Live AI Classifier |
| :---: | :---: | :---: |
| <img src="docs/images/home_screen.jpg" width="220" alt="Home Screen"/> | <img src="docs/images/data_logger.jpg" width="220" alt="Data Logger"/> | <img src="docs/images/live_classifier.jpg" width="220" alt="Live AI Classifier"/> |

### Wireless Wi-Fi File Manager (`192.168.4.1`)
| Watch Wi-Fi AP Screen | Browser CSV Manager |
| :---: | :---: |
| <img src="docs/images/wifi_watch.jpg" width="210" alt="Watch Wi-Fi Screen"/> | <img src="docs/images/wifi_browser.png" width="540" alt="Browser File Manager"/> |

---

## 4. Data Collection & Preprocessing Pipeline
### Dataset Collection (`dataset/`)
- **5 Target Classes:** `jumping_jacks`, `bicep_curls`, `shoulder_press`, `squats`, and `rest`.
- **Recording Protocol:** Worn snugly on the **right wrist** with upright screen orientation for consistency. Recorded **4 separate ~60-second CSV files per class** (**20 files total**, ~3,000 rows per file at **50.0 Hz**).
- **Diverse Baseline (`rest`):** The 4 `rest` recordings cover standing/sitting still, normal walking, everyday arm gestures, and mixed between-set pauses to prevent false triggers during daily movement.

### Preprocessing & Windowing (`ml_training/clean_dataset.py` & `train_gym_model.ipynb`)
1. **Latency Trimming:** Pressing `PWR` at the start and end of each recording introduces ~2 seconds of non-exercise setup motion. `clean_dataset.py` trims **2.5 seconds (125 rows)** from both ends of every CSV and re-zeros `timestamp_ms` into `dataset_clean/`.
2. **Sliding Windows:** Each cleaned file (~55s) is sliced into **3-second windows (150 samples at 50 Hz)** with a **1-second stride (50 samples)**, yielding **1,068 total windows** across all 20 files.
3. **8 Input Channels (Rotation Invariance):** Alongside the 6 raw axes (`ax, ay, az, gx, gy, gz`), we compute total acceleration magnitude $|a| = \sqrt{a_x^2 + a_y^2 + a_z^2}$ and total angular velocity magnitude $|\omega| = \sqrt{g_x^2 + g_y^2 + g_z^2}$ so predictions remain stable even if the watch tilts slightly.
4. **Z-Score Normalization:** Each channel is standardized ($x' = (x - \mu) / \sigma$) using **training-set statistics only**.
5. **Strict File-Based Split (Zero Data Leakage):** Overlapping windows from the same file are nearly identical, so random window splitting inflates accuracy. Instead, **Files 1–3** form the training set (**800 windows**) and **File 4** is held out as an completely unseen test session (**268 windows**).

### Signal Waveforms & Sliding Window Visualization
| 3-Second Sliding Window (Squats) | Data Augmentation (Scaling + Noise) |
| :---: | :---: |
| <img src="docs/images/ppt/sliding_window_squats.png" width="450" alt="Sliding Window"/> | <img src="docs/images/ppt/data_augmentation.png" width="420" alt="Augmentation"/> |

| Jumping Jacks (6s Waveform) | Bicep Curls (6s Waveform) |
| :---: | :---: |
| <img src="docs/images/ppt/graph_jumping_jacks.png" width="420" alt="Jumping Jacks"/> | <img src="docs/images/ppt/graph_bicep_curls.png" width="420" alt="Bicep Curls"/> |

| Shoulder Press (6s Waveform) | Squats (6s Waveform) |
| :---: | :---: |
| <img src="docs/images/ppt/graph_shoulder_press.png" width="420" alt="Shoulder Press"/> | <img src="docs/images/ppt/graph_squats.png" width="420" alt="Squats"/> |

*Notice how each exercise has a distinct physical signature: Jumping Jacks show high acceleration spikes (`-7g` to `+5g`) and fast rotation (`~490 °/s`); Bicep Curls show low linear acceleration (`~1g`) but strong forearm rotation (`~226 °/s`); Shoulder Press shows strong vertical acceleration (`-1.7g` to `+0.9g`); and Squats show a smooth low-frequency vertical wave.*

---

## 5. 1D-CNN Model, Evaluation & Pure C++ Deployment
### Model Architecture (`5,773` Parameters, `~23 KB` Flash)
`Input (150×8)` → `Conv1D(16, k=5, ReLU)` → `MaxPool1D(3)` → `Conv1D(24, k=3, ReLU)` → `MaxPool1D(5)` → `Flatten(240)` → `Dropout(0.3)` → `Dense(16, ReLU)` → `Dense(5, Softmax)`.

### Accuracy Improvement (`78.0%` → `90.3%–92.9%` on Unseen File 4)
- **Initial Baseline (`78.0%`):** Used `GlobalAveragePooling1D()` on 6 raw axes, which averaged out time-order and overfit to static wrist tilt—misclassifying `bicep_curls_4.csv` as `rest`.
- **Final Model (`90.3%–92.9%`):** Adding the 2 magnitude channels (`|a|`, `|ω|`), replacing average pooling with `MaxPool1D + Flatten()` to preserve repetition rhythm, and applying `3×` training augmentation (`0.85×–1.15×` scaling + `σ=0.05` noise, expanding `800 → 2,400` training windows) achieved **100% recall** on `jumping_jacks`, `squats`, and `shoulder_press` on unseen File 4.
- **Pure C++ Export (`gym_cnn_weights.h`):** To avoid precompiled `tflm_esp32` ABI crashes on ESP32 Arduino Core `3.3.12`, Cell 6 of `train_gym_model.ipynb` exports all `5,773` trained weights and normalization constants directly as C++ `const float` arrays. On the watch, `runInference()` executes in **~2 ms** followed by a **3-window majority vote** and `>55%` Softmax confidence gate.

| Learned 1D-CNN Filter Activation | Confusion Matrix (Unseen Test Session) |
| :---: | :---: |
| <img src="docs/images/ppt/cnn_filter_activation.png" width="440" alt="CNN Filter"/> | <img src="docs/images/confusion_matrix.png" width="330" alt="Confusion Matrix"/> |

---

## 6. Two Companion Python Modes (`companion_audio/`)
1. **Real-Time Bluetooth Speaker Mode (`speaker_bridge.py`):**  
   Connects to `GymWatch_S3` over BLE using `bleak` + `asyncio`. Extracts the exercise label from incoming notifications, ignores duplicate/unchanged labels, and speaks new exercises aloud in a background `queue` + `threading` worker via Windows `System.Speech` (`subprocess`).
2. **AI Workout Planner Web App (`workout_web_app.py`):**  
   A local **Flask** dashboard (`http://127.0.0.1:5000`) where users configure target reps (`Squats`, `Bicep Curls`, `Shoulder Press`, `Jumping Jacks`) and rest duration. Uses a smooth state machine (`PREPARE` → `ACTIVE` → `REST` → `FINISHED`) with voice countdowns and monotonic rep tracking driven by the watch's adaptive peak-valley rep counter.

| AI Workout Coach Dashboard (`127.0.0.1:5000`) |
| :---: |
| <img src="docs/images/workout_webapp.png" width="580" alt="Workout Planner Web App"/> |

---

## 7. Folder Structure
- `firmware/03_smartwatch_app/` — Final unified Arduino sketch (`03_smartwatch_app.ino`) + pure C++ model weights (`gym_cnn_weights.h`)
- `firmware/01_sensor_check/` & `02_data_logger/` — Earlier bring-up & standalone logger sketches
- `companion_audio/` — `speaker_bridge.py`, `workout_web_app.py`, and `requirements.txt`
- `dataset/` & `dataset_clean/` — 20 raw and latency-trimmed 50 Hz CSV recordings
- `ml_training/` — `clean_dataset.py`, Google Colab notebook (`train_gym_model.ipynb`), and `confusion_matrix_new.png`
- `presentation_and_updates/` — Final presentation decks, exhaustive learning report PDF, and daily work log
- `docs/images/` — Aligned watch, web app, Wi-Fi, signal graph, and confusion matrix screenshots

---

## 8. Quick Start

### Watch Firmware (Arduino IDE)
1. Install **esp32** board support (`v3.x`) and **GFX Library for Arduino**.
2. Open `firmware/03_smartwatch_app/03_smartwatch_app.ino`.
3. Under **Tools**: Board = `ESP32S3 Dev Module`, `USB CDC On Boot = Enabled`, `PSRAM = OPI PSRAM`, `Partition Scheme = Huge APP (3MB No OTA/1MB SPIFFS)`.
4. Upload to the watch.

### Laptop Companion Apps (Python 3.10+)
```bash
pip install -r companion_audio/requirements.txt
```
* **Option A — Real-Time Bluetooth Speaker Mode:**
  ```bash
  python companion_audio/speaker_bridge.py
  ```
* **Option B — Workout Planner Web App:**
  ```bash
  python companion_audio/workout_web_app.py
  # Open http://127.0.0.1:5000 in your browser
  ```
