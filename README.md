# Smartwatch AI Gym Exercise Classifier & Workout Coach

![ESP32-S3](https://img.shields.io/badge/Hardware-ESP32--S3--AMOLED--2.06-0284c7?style=for-the-badge)
![TinyML](https://img.shields.io/badge/Edge%20AI-Pure%20C%2B%2B%201D--CNN-10b981?style=for-the-badge)
![Accuracy](https://img.shields.io/badge/Unseen%20Accuracy-90.3%25--92.9%25-f59e0b?style=for-the-badge)
![Python](https://img.shields.io/badge/Companion-Python%20%7C%20BLE%20%7C%20Flask-8b5cf6?style=for-the-badge)

An **Edge AI (TinyML) + IoT Smartwatch Prototype** built on the **Waveshare ESP32-S3-Touch-AMOLED-2.06**.  
Classifies 5 gym activities (`jumping_jacks`, `bicep_curls`, `shoulder_press`, `squats`, `rest`) in real time directly on the wrist using a pure C++ 1D-CNN, and pairs over Bluetooth Low Energy (BLE) with two Python companion modes: a **Real-Time Bluetooth Speaker Announcer** and a **Flask AI Workout Planner Web App**.

**Authors:** Ashutosh Yadav (`26CS4119`) & Satyam Prashant (`26CS4110`)  
**Institution:** M.Tech CSE, NIT Durgapur (IoT Prototype 2026–2027)

---

## Live Prototype Screenshots

### Smartwatch Interface (AMOLED + Capacitive Touch)
| Touchscreen Home Screen | 50 Hz Data Logger | Live AI Classifier |
| :---: | :---: | :---: |
| <img src="docs/images/home_screen.jpg" width="220" alt="Home Screen"/> | <img src="docs/images/data_logger.jpg" width="220" alt="Data Logger"/> | <img src="docs/images/live_classifier.jpg" width="220" alt="Live AI Classifier"/> |

### Wireless Wi-Fi File Manager (`192.168.4.1`)
| Watch Wi-Fi AP Screen | Browser CSV Manager |
| :---: | :---: |
| <img src="docs/images/wifi_watch.jpg" width="210" alt="Watch Wi-Fi Screen"/> | <img src="docs/images/wifi_browser.png" width="540" alt="Browser File Manager"/> |

### Workout Planner Web App & Model Evaluation
| AI Workout Coach Dashboard (`127.0.0.1:5000`) | Confusion Matrix (Unseen Test Session) |
| :---: | :---: |
| <img src="docs/images/workout_webapp.png" width="460" alt="Workout Planner Web App"/> | <img src="docs/images/confusion_matrix.png" width="320" alt="Confusion Matrix"/> |

### Hardware & Signal Analysis (From Final Presentation)
| Waveshare ESP32-S3-Touch-AMOLED-2.06 | 3-Second Sliding Window (Squats) |
| :---: | :---: |
| <img src="docs/images/ppt/waveshare_hardware.png" width="380" alt="Waveshare Hardware"/> | <img src="docs/images/ppt/sliding_window_squats.png" width="460" alt="Sliding Window"/> |

| Jumping Jacks (6s Waveform) | Bicep Curls (6s Waveform) |
| :---: | :---: |
| <img src="docs/images/ppt/graph_jumping_jacks.png" width="420" alt="Jumping Jacks"/> | <img src="docs/images/ppt/graph_bicep_curls.png" width="420" alt="Bicep Curls"/> |

| Shoulder Press (6s Waveform) | Squats (6s Waveform) |
| :---: | :---: |
| <img src="docs/images/ppt/graph_shoulder_press.png" width="420" alt="Shoulder Press"/> | <img src="docs/images/ppt/graph_squats.png" width="420" alt="Squats"/> |

| Learned 1D-CNN Filter Activation | Data Augmentation (Scaling + Noise) |
| :---: | :---: |
| <img src="docs/images/ppt/cnn_filter_activation.png" width="420" alt="CNN Filter"/> | <img src="docs/images/ppt/data_augmentation.png" width="420" alt="Augmentation"/> |

---

## Features
- **Unified Touchscreen UI (FT3168 + CO5300 AMOLED):**
  - **Gym Data Logger:** Fixed 50 Hz QMI8658 IMU recording to FAT32 microSD (`SD_MMC`) + built-in **Wi-Fi File Manager** (`Watch_SD` → `http://192.168.4.1`) to view, download, and delete CSVs wirelessly.
  - **Live AI Classifier:** Real-time pure C++ 1D-CNN (`gym_cnn_weights.h`, **90.3%–92.9%** unseen test accuracy) with 3-window majority-vote smoothing and background adaptive rep counting.
- **Two Companion Python Modes (`companion_audio/`):**
  1. **Real-Time Speaker Mode (`speaker_bridge.py`):** Speaks each detected exercise aloud via BLE + Windows `System.Speech` through your paired Bluetooth speaker.
  2. **Workout Planner Web App (`workout_web_app.py`):** Local Flask dashboard (`http://127.0.0.1:5000`) to set target reps, track live repetitions, and guide rest timers with voice coaching.

---

## Folder Structure
- `firmware/03_smartwatch_app/` — Final unified Arduino sketch (`03_smartwatch_app.ino`) + pure C++ model weights (`gym_cnn_weights.h`)
- `firmware/01_sensor_check/` & `02_data_logger/` — Earlier bring-up & standalone logger sketches
- `companion_audio/` — `speaker_bridge.py`, `workout_web_app.py`, and `requirements.txt`
- `dataset/` & `dataset_clean/` — 20 raw and latency-trimmed 50 Hz CSV recordings
- `ml_training/` — `clean_dataset.py`, Google Colab notebook (`train_gym_model.ipynb`), and `confusion_matrix_new.png`
- `presentation_and_updates/` — 32-slide PPT (`03_project_presentation.pptx`), exhaustive learning report PDF, and daily work log
- `docs/images/` — Aligned watch, web app, Wi-Fi, and confusion matrix screenshots

---

## Quick Start

### 1. Watch Firmware (Arduino IDE)
1. Install **esp32** board support (`v3.x`) and **GFX Library for Arduino**.
2. Open `firmware/03_smartwatch_app/03_smartwatch_app.ino`.
3. Under **Tools**: Board = `ESP32S3 Dev Module`, `USB CDC On Boot = Enabled`, `PSRAM = OPI PSRAM`, `Partition Scheme = Huge APP (3MB No OTA/1MB SPIFFS)`.
4. Upload to the watch.

### 2. Laptop Companion Apps (Python 3.10+)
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
