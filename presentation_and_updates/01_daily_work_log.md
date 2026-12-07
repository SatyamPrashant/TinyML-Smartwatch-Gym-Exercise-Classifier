# Daily Work Log & Remaining Roadmap

**Project:** Real-Time Gym Exercise Classification & Audio Feedback on a Smartwatch (TinyML + IoT)  
**Hardware:** Waveshare ESP32-S3-Touch-AMOLED-2.06  
**Target Classes:** `jumping_jacks`, `bicep_curls`, `shoulder_press`, `squats`, `rest`

---

## Completed Work

### Day 1 — Nov 30, 2026: Planning & Environment Setup
- **Feasibility & Scope Decision:**
  - Evaluated Badminton Shot Classification vs. Gym Exercise Classification for a 7-day timeline.
  - Selected **Gym Exercises** (5 low-overlap classes: `jumping_jacks`, `bicep_curls`, `shoulder_press`, `squats`, `rest`) for reliable data collection, low sensor clipping, and safe live classroom demonstration.
  - Identified ESP32-S3 Bluetooth limitation: ESP32-S3 supports **BLE 5.0** (not Bluetooth Classic A2DP), so audio announcement will use a **BLE/Wi-Fi companion bridge** on laptop/phone connected to a Bluetooth speaker.
- **Project Scaffolding & IDE Setup:**
  - Created workspace structure in `e:\Smartwatch_IOT_project\`.
  - Installed **Arduino IDE 2.x** and **`esp32` by Espressif Systems (v3.3.12)**.

### Day 2 — Dec 1, 2026: Hardware Verification (`01_sensor_check.ino`)
- **Debugged `SensorLib` Crash:**
  - Initial test using `SensorLib` (`SensorQMI8658.hpp`) caused an `InstrFetchProhibited` (`PC: 0x00000000`) crash due to library/core version mismatch.
  - Replaced `SensorLib` with a **direct `Wire` (I2C) driver** reading QMI8658 registers (`0x6B`/`0x6A`, `WHO_AM_I = 0x05`) directly—zero external library dependencies.
- **Verified Hardware:**
  - **QMI8658 6-axis IMU:** Confirmed live 3-axis accelerometer (`±8g`) and 3-axis gyroscope (`±1024 dps`) readings in Serial Monitor.
  - **Buttons:** Confirmed `BOOT` (`GPIO 0`) and `PWR` (`GPIO 10`) button interrupts/reads.
  - **MicroSD Slot:** Configured 1-bit `SD_MMC` (`CLK=2, CMD=1, D0=3`).

### Day 3–4 — Dec 2–3, 2026: AMOLED Data Logger, Wi-Fi File Manager & Full Dataset Collection
- **AMOLED Display Bring-up:**
  - Installed `GFX Library for Arduino` (`Arduino_GFX_Library.h`).
  - Verified exact Waveshare 2.06" CO5300 QSPI pins (`CS=12, SCLK=11, SDIO0-3=4..7, RST=8`) and enabled panel brightness (`gfx->setBrightness(200)`).
  - Eliminated screen flicker by replacing full-screen clears with in-place text updates.
- **Wireless Data Logger + File Management (`02_data_logger.ino`):**
  - Implemented fixed **50 Hz** sampling (`20,000 µs` timer) writing `timestamp_ms,ax,ay,az,gx,gy,gz` to FAT32 microSD card.
  - Added `BOOT` short-press to cycle exercise classes, `PWR` short-press to Start/Stop recording, and live `ACC` + `GYR` display.
  - Added **Built-in Wi-Fi File Manager** (`BOOT` hold 1.5s → AP `Watch_SD` at `http://192.168.4.1`) to view, download, and delete `.csv` files wirelessly without an SD card reader.
- **Dataset Collection Completed (20 Files Total):**
  - Collected **4 recordings each** for all 5 target classes:
    - `jumping_jacks` (4 files)
    - `bicep_curls` (4 files)
    - `shoulder_press` (4 files)
    - `squats` (4 files)
    - `rest` (4 files: standing/sitting, walking, everyday arm movements, mixed idle)

---

### Day 5 — Dec 3–4, 2026: Dataset Cleaning, Colab Model Training, Unified App & BLE Audio Bridge
- **Dataset Cleaning (`clean_dataset.py`):**
  - Verified all 20 CSVs recorded at an exact **50.0 Hz** (~60s each).
  - Trimmed 2.5 seconds (125 rows) from start and end of every file to remove button-press latency (`dataset_clean/`).
- **Model Training in Google Colab (`train_gym_model.ipynb`):**
  - Added 2 rotation-invariant magnitude channels (`acc_mag`, `gyr_mag`) → `150 × 8` input windows, `Flatten()`, and amplitude/noise augmentation.
  - Trained on Files 1–3 and evaluated on held-out File 4: achieved **90.3% – 92.9% accuracy** (**100%** on `jumping_jacks`, `squats`, `shoulder_press`).
  - Exported pure C++ weights (`gym_cnn_weights.h`) to avoid `tflm_esp32` precompiled binary ABI crashes on ESP32 Core 3.3.12.
- **Unified Touchscreen App (`03_smartwatch_app.ino`):**
  - Built FT3168 capacitive touchscreen Home Screen with **`GYM DATA LOGGER`** + **`LIVE CLASSIFIER`** + **`< HOME`** button.
  - Implemented pure C++ 1D-CNN forward pass + 3-window majority vote smoothing + BLE notifications (`GymWatch_S3`).
- **Bluetooth Speaker Audio Bridge (`speaker_bridge.py`):**
  - Connected laptop to `GymWatch_S3` over BLE (`bleak`) and announced predictions via Windows SAPI (`win32com.client` with `pythoncom.CoInitialize()`).

---

## Remaining Work (Before Monday Review)

### Dec 5–6, 2026: Rehearsal & Final Polish
- [ ] Verify Bluetooth speaker audio output end-to-end with `speaker_bridge.py`.
- [ ] Record a 1-minute backup demo video (watch + speaker).
- [ ] Rehearse presentation & Viva Q&A from `02_complete_project_guide.pdf` and `03_project_presentation.pptx`.
