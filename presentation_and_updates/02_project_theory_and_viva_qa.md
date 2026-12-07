# Complete Project Guide: Theory, Code Explanation, Flowcharts & Viva Q&A

---

## 1. Problem Statement & Motivation
**Problem Statement:**  
Design and implement a wearable, low-power IoT smartwatch prototype capable of **real-time gym exercise classification** using onboard motion sensors and **Edge AI (TinyML)**, displaying the recognized exercise on an AMOLED screen and announcing it via audio.

**Why It Matters:**  
- Fitness tracking usually relies on manual logging or cloud processing (which requires constant internet and drains battery).
- Running **TinyML directly on the smartwatch (Edge AI)** gives instant feedback, works offline, and preserves privacy.

---

## 2. Hardware & Sensors Used

| Component | Chip / Spec | Interface & Pins | Role in Project |
| :--- | :--- | :--- | :--- |
| **Microcontroller** | ESP32-S3R8 (Dual-core 240 MHz, 8 MB PSRAM, 32 MB Flash) | Internal | Runs firmware, 50 Hz sampling, Wi-Fi/BLE, and on-device ML inference |
| **6-Axis IMU** | **QMI8658** (3-axis Accelerometer + 3-axis Gyroscope) | I2C (`SDA=15`, `SCL=14`, addr `0x6B`) | Measures linear acceleration (`±8g`) and angular rotation (`±1024 dps`) of the wrist |
| **Display** | 2.06" AMOLED `410×502` (**CO5300** driver) | QSPI (`CS=12, SCLK=11, D0-D3=4..7, RST=8`) | Displays sensor status, selected class, live IMU data, and final prediction |
| **Storage** | MicroSD (TF) Card Slot | 1-bit `SD_MMC` (`CLK=2, CMD=1, D0=3`) | Stores 50 Hz labeled `.csv` training datasets |
| **Power Management** | **AXP2101** PMIC + 3.7V LiPo Battery | I2C (`SDA=15`, `SCL=14`) | Manages battery charging, voltage rails, and 6-sec hardware power-off |
| **User Buttons** | `BOOT` (`GPIO 0`, active LOW) & `PWR` (`GPIO 10`, active HIGH) | GPIO | Switches exercise classes, starts/stops recording, toggles Wi-Fi file manager |

---

## 3. Header Files & Libraries Used

In C++ / Arduino, `#include <...>` imports **header files** that give your program pre-written functions and hardware drivers:

| Header File | Library Source | Purpose in `02_data_logger.ino` |
| :--- | :--- | :--- |
| `<Wire.h>` | Built-in Arduino ESP32 Core | Handles **I2C communication** (`SDA=15, SCL=14`) to configure and read registers from the QMI8658 IMU. *(Replaced `SensorLib` after `SensorLib` caused an `InstrFetchProhibited` crash on ESP32 core v3.3.12.)* |
| `<SD_MMC.h>` | Built-in Arduino ESP32 Core | Drives the **microSD card slot** in 1-bit SDMMC mode (`CLK=2, CMD=1, D0=3`) to create, list, read, and delete `.csv` files. |
| `<WiFi.h>` | Built-in Arduino ESP32 Core | Enables the ESP32-S3's Wi-Fi radio in Access Point (`WIFI_AP`) mode to broadcast the `Watch_SD` hotspot. |
| `<WebServer.h>` | Built-in Arduino ESP32 Core | Runs an HTTP web server on port `80` (`http://192.168.4.1`) so any browser can manage SD card files. |
| `<Arduino_GFX_Library.h>` | `GFX Library for Arduino` (Library Manager) | Provides `Arduino_ESP32QSPI` and `Arduino_CO5300` classes to draw text, colors, and UI on the 410×502 AMOLED screen. |

---

## 4. Code Workflow & Key Functions (`02_data_logger.ino`)

```mermaid
flowchart TD
    A[Power On / setup] --> B[Init Buttons, CO5300 AMOLED, QMI8658 IMU, SD_MMC]
    B --> C[Draw Static UI]
    C --> D{loop}
    D -->|Every 20ms = 50Hz| E[readQMI8658: ax,ay,az,gx,gy,gz]
    E -->|If recording| F[Write CSV row to SD & flush every 50 samples]
    D -->|Every 200ms| G[updateLiveNumbers on AMOLED without clearing screen]
    D -->|BOOT short press| H[Cycle exercise class]
    D -->|BOOT hold 1.5s| I[Toggle Wi-Fi File Manager AP 192.168.4.1]
    D -->|PWR short press| J[toggleRecording: Start / Stop CSV file]
```

### Complete Function-by-Function Reference (`02_data_logger.ino`)
- `writeReg(addr, reg, val)` & `readReg(addr, reg)`: Low-level I2C helpers that write a configuration byte or read a single register from the QMI8658 sensor.
- `initQMI8658()`: Probes I2C addresses `0x6B`/`0x6A` for `WHO_AM_I == 0x05`, sets `CTRL1=0x40` (auto-increment), `CTRL2=0x25` (`±8g`), `CTRL3=0x65` (`±1024 dps`), and `CTRL7=0x03` (enables accelerometer + gyroscope).
- `readQMI8658(ax, ay, az, gx, gy, gz)`: Performs a 12-byte burst read starting at register `0x35` (`AX_L`), combines low/high bytes into signed 16-bit integers, and scales them (`raw / 4096.0` for `g`, `raw / 32.0` for `dps`).
- `countCsvFiles()`: Scans `/` on the microSD card and counts how many `.csv` files exist so the screen shows `SD: OK (N)`.
- `nextFileName(label)`: Finds the next unused filename (e.g., `/squats_1.csv`, `/squats_2.csv`) so old recordings are never overwritten.
- `handleRoot() / handleDownload() / handleDelete()`: Web server handlers for `http://192.168.4.1` that render the HTML file table, stream CSV downloads, and delete files from the SD card.
- `currentBg()` & `drawStaticUI()`: Draws the non-changing screen layout (header, status, class name, instructions) only when state/class changes.
- `updateLiveNumbers(...)`: Uses `gfx->setTextColor(WHITE, bg)` to overwrite only the changing `ACC`, `GYR`, and `Samples` text in place—eliminating screen flicker.
- `toggleWifiMode()`: Switches Wi-Fi Access Point (`Watch_SD`) and HTTP server ON/OFF when `BOOT` is held for 1.5 seconds.
- `toggleRecording()`: Opens a new `.csv` file with header `timestamp_ms,ax,ay,az,gx,gy,gz` on `PWR` press, or flushes and closes it on stop.
- `setup()`: Runs once on boot—initializes Serial, buttons, CO5300 AMOLED (`setBrightness(200)`), QMI8658 IMU, `SD_MMC`, and draws initial UI.
- `loop()`: Runs continuously—handles Wi-Fi requests, samples IMU at a fixed **50 Hz** (`micros() - nextSampleUs >= 0` with `+20000`), updates live screen numbers every 200 ms, and polls `BOOT` and `PWR` buttons.

---

## 5. Data Collection & ML Pipeline (Algorithm Overview)

1. **Data Collection Protocol:**
   - Watch worn snugly on the **dominant wrist** in a fixed orientation.
   - Sampled at **50 Hz** (`timestamp_ms, ax, ay, az, gx, gy, gz`).
   - 5 distinct classes: `jumping_jacks`, `bicep_curls`, `shoulder_press`, `squats`, `rest`.
2. **Preprocessing (Windowing):**
   - Continuous recordings are sliced into **3-second sliding windows** (`150 samples × 6 axes = 900 values per window`) with a **1-second stride**.
3. **Feature Extraction & Classification:**
   - **Spectral Analysis / Time-Frequency Features:** Extracts RMS, mean, standard deviation, peak-to-peak, and FFT dominant frequency peaks per axis.
   - **Classifier:** A lightweight Neural Network (or 1D-CNN) quantized to **int8** via **Edge Impulse / TensorFlow Lite Micro** so it fits easily in ESP32-S3 RAM/Flash and runs in milliseconds.

---

## 6. External Examiner / Viva Q&A (Questions & Model Answers)

### Q1: Why did you choose ESP32-S3 instead of a normal Arduino Uno or standard ESP32?
**Answer:** An Arduino Uno has only 2 KB of RAM and cannot run neural networks or drive a 410×502 QSPI AMOLED display. The **ESP32-S3R8** has a dual-core 240 MHz processor with vector instructions for AI, **8 MB PSRAM**, **32 MB Flash**, and built-in Wi-Fi/BLE—making it ideal for TinyML on a wearable.

### Q2: Why did you sample at 50 Hz with ±8g and ±1024 dps?
**Answer:** Human gym exercises are relatively slow periodic motions (typically 0.5–3 Hz). By the **Nyquist theorem**, 50 Hz (capturing up to 25 Hz) is more than enough to capture every repetition smoothly while keeping CSV file sizes and model input sizes small. `±8g` and `±1024 dps` prevent sensor clipping during fast movements like jumping jacks.

### Q3: Why do you need both an Accelerometer and a Gyroscope?
**Answer:** The accelerometer measures linear acceleration and gravity (orientation), while the gyroscope measures angular velocity (wrist rotation). Combining all 6 axes helps the model distinguish exercises that move vertically in similar paths—for example, **bicep curls** (forearm rotation) vs. **shoulder press** (straight overhead push).

### Q4: Why did you include a `rest` class?
**Answer:** Without a `rest` (or `idle`) class, a classifier forced to pick among 4 exercises will constantly misclassify standing, walking, or adjusting the watch as an exercise. Including `rest` gives the model a safe baseline when the user is not exercising.

### Q5: How do you avoid overfitting / fake accuracy during training?
**Answer:** Overlapping sliding windows from the same recording session are nearly identical. If we split windows randomly into train and test sets, the model memorizes the session (data leakage). Instead, we split **by recording session or person**, testing on unseen sessions/users.

### Q6: Why can't the ESP32-S3 connect directly to a normal Bluetooth speaker?
**Answer:** Standard Bluetooth speakers use **Bluetooth Classic (A2DP)**, whereas the ESP32-S3 hardware only supports **Bluetooth Low Energy (BLE 5.0)**. Therefore, the watch sends the lightweight exercise label (a few bytes) over BLE/Wi-Fi to a companion laptop/phone, which plays the audio announcement through the connected Bluetooth speaker.

### Q7: Why did you write a direct I2C driver instead of using `SensorLib`?
**Answer:** During testing, the latest `SensorLib` wrapper caused an `InstrFetchProhibited` runtime panic on ESP32 Arduino Core 3.3.12. Reading the QMI8658 registers directly over `Wire` (`0x6B`, `0x35–0x40`) removed the external dependency, eliminated the crash, and gave us full control over the sampling rate and range.

### Q8: Why did you choose a 3-second sliding window (150 samples) with a 1-second stride?
**Answer:** At 50 Hz, 3 seconds equals `3 × 50 = 150` samples. A single gym repetition takes ~1.5–2.5 seconds, so a 3-second window guarantees 1–2 full repetitions are captured in every window without making the watch feel laggy. A 1-second stride updates predictions every second during live use.

### Q9: Why did you record 4 separate files per class instead of 1 long recording?
**Answer:** Recording 4 separate sets introduces natural variation in starting posture and pace, and allows us to split **by file/session** (train on files 1–3, test on file 4). Since sliding windows overlap, splitting randomly within one file would cause data leakage and artificially inflate accuracy.
