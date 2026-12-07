/*
 * Step 3: Unified Smartwatch App (Touchscreen Home + Data Logger + Live TinyML Classifier + BLE)
 * Board: Waveshare ESP32-S3-Touch-AMOLED-2.06
 *
 * Required Libraries (Arduino Library Manager):
 *  - "GFX Library for Arduino" (by Moon On Our Nation)
 *  - "tflm_esp32" (TensorFlow Lite Micro for ESP32 v3.x)
 *
 * Modes:
 *  - HOME SCREEN: Tap "GYM DATA LOGGER" or "LIVE CLASSIFIER" (or press BOOT/PWR)
 *  - GYM DATA LOGGER: Same 50Hz SD card logger + Wi-Fi File Manager (192.168.4.1)
 *  - LIVE CLASSIFIER: Real-time 50Hz TinyML classification + AMOLED + BLE audio trigger
 */

#include <Wire.h>
#include <SD_MMC.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Arduino_GFX_Library.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

#include <math.h>
#include "gym_cnn_weights.h"

// RGB565 Colors
#define BLACK     0x0000
#define WHITE     0xFFFF
#define RED       0xF800
#define GREEN     0x07E0
#define CYAN      0x07FF
#define YELLOW    0xFFE0
#define LIGHTGREY 0xC618
#define DARKRED   0x2800
#define CARD_BG   0x18E3
#define BLUE_BTN  0x039F
#define GRN_BTN   0x04A4

// --- Display & Touch Pins (Waveshare 2.06" AMOLED) ---
#define LCD_CS      12
#define LCD_SCLK    11
#define LCD_SDIO0    4
#define LCD_SDIO1    5
#define LCD_SDIO2    6
#define LCD_SDIO3    7
#define LCD_RESET    8
#define LCD_WIDTH  410
#define LCD_HEIGHT 502

#define TP_I2C_ADDR 0x38
#define TP_RST       9

Arduino_DataBus *bus = new Arduino_ESP32QSPI(
  LCD_CS, LCD_SCLK, LCD_SDIO0, LCD_SDIO1, LCD_SDIO2, LCD_SDIO3
);
Arduino_CO5300 *gfx = new Arduino_CO5300(
  bus, LCD_RESET, 0, LCD_WIDTH, LCD_HEIGHT, 22, 0, 0, 0
);

// --- I2C / SD / Button Pins ---
#define I2C_SDA       15
#define I2C_SCL       14
#define SD_CLK_PIN     2
#define SD_CMD_PIN     1
#define SD_D0_PIN      3
#define BTN_BOOT_PIN   0
#define BTN_PWR_PIN   10

// --- QMI8658 Registers ---
#define QMI_REG_WHO_AM_I  0x00
#define QMI_REG_CTRL1     0x02
#define QMI_REG_CTRL2     0x03
#define QMI_REG_CTRL3     0x04
#define QMI_REG_CTRL7     0x08
#define QMI_REG_AX_L      0x35

// --- App Modes ---
enum AppMode { MODE_HOME, MODE_LOGGER, MODE_CLASSIFY };
AppMode appMode = MODE_HOME;

// --- Logger State ---
const char* LOG_CLASSES[] = {
  "jumping_jacks", "bicep_curls", "shoulder_press", "squats", "rest"
};
int currentClass = 0;
uint8_t qmiAddr = 0;
bool imuReady = false, sdReady = false, recording = false, wifiMode = false;
int csvCount = 0;
File logFile;
String currentFileName = "";
uint32_t sampleCount = 0, recStartMs = 0;
WebServer server(80);

// --- TinyML State (Pure C++ 1D-CNN, zero external ML library!) ---
bool mlReady = true;

float ringBuf[WINDOW_SIZE][8];
int ringHead = 0;
int ringFilled = 0;
int voteHist[3] = {2, 2, 2}; // default 'rest'
int voteIdx = 0;
int lastAnnounced = -1;
int lastActiveEx = -1;
int lastPredClass = 2;
float lastPredConf = 0.0f;

// --- Rep Counter State ---
int repCount = 0;
int lastSentRep = -1;
float lpMag = 1.0f;
float avgMag = 1.0f;
bool repArmed = false;
uint32_t lastRepMs = 0;

// --- BLE Audio Trigger ---
#define BLE_SERVICE_UUID "19B10000-E8F2-537E-4F6C-D104768A1214"
#define BLE_CHAR_UUID    "19B10001-E8F2-537E-4F6C-D104768A1214"
BLECharacteristic *pExerciseChar = nullptr;
bool bleConnected = false;

class WatchServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer* pServer) { bleConnected = true; }
  void onDisconnect(BLEServer* pServer) {
    bleConnected = false;
    pServer->getAdvertising()->start();
  }
};

// ================= TOUCH (FT3168) =================
void initTouch() {
  pinMode(TP_RST, OUTPUT);
  digitalWrite(TP_RST, LOW);
  delay(20);
  digitalWrite(TP_RST, HIGH);
  delay(50);
}

bool readTouch(uint16_t &tx, uint16_t &ty) {
  Wire.beginTransmission(TP_I2C_ADDR);
  Wire.write(0x02);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)TP_I2C_ADDR, (uint8_t)5) != 5) return false;

  uint8_t pts = Wire.read() & 0x0F;
  uint8_t xh = Wire.read(), xl = Wire.read();
  uint8_t yh = Wire.read(), yl = Wire.read();
  if (pts == 0) return false;

  tx = ((xh & 0x0F) << 8) | xl;
  ty = ((yh & 0x0F) << 8) | yl;
  return true;
}

// ================= QMI8658 IMU =================
void writeReg(uint8_t addr, uint8_t reg, uint8_t val) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.write(val);
  Wire.endTransmission();
}

uint8_t readReg(uint8_t addr, uint8_t reg) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.endTransmission(false);
  Wire.requestFrom(addr, (uint8_t)1);
  return Wire.available() ? Wire.read() : 0xFF;
}

bool initQMI8658() {
  uint8_t candidates[] = {0x6B, 0x6A};
  for (uint8_t addr : candidates) {
    if (readReg(addr, QMI_REG_WHO_AM_I) == 0x05) { qmiAddr = addr; break; }
  }
  if (qmiAddr == 0) return false;
  writeReg(qmiAddr, QMI_REG_CTRL1, 0x40);
  writeReg(qmiAddr, QMI_REG_CTRL2, 0x25);
  writeReg(qmiAddr, QMI_REG_CTRL3, 0x65);
  writeReg(qmiAddr, QMI_REG_CTRL7, 0x03);
  delay(50);
  return true;
}

bool readQMI8658(float &ax, float &ay, float &az, float &gx, float &gy, float &gz) {
  Wire.beginTransmission(qmiAddr);
  Wire.write(QMI_REG_AX_L);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(qmiAddr, (uint8_t)12) != 12) return false;

  int16_t rawAx = (int16_t)(Wire.read() | (Wire.read() << 8));
  int16_t rawAy = (int16_t)(Wire.read() | (Wire.read() << 8));
  int16_t rawAz = (int16_t)(Wire.read() | (Wire.read() << 8));
  int16_t rawGx = (int16_t)(Wire.read() | (Wire.read() << 8));
  int16_t rawGy = (int16_t)(Wire.read() | (Wire.read() << 8));
  int16_t rawGz = (int16_t)(Wire.read() | (Wire.read() << 8));

  ax = rawAx / 4096.0f; ay = rawAy / 4096.0f; az = rawAz / 4096.0f;
  gx = rawGx / 32.0f;   gy = rawGy / 32.0f;   gz = rawGz / 32.0f;
  return true;
}

// ================= SD & WI-FI LOGGER HELPERS =================
int countCsvFiles() {
  if (!sdReady) return 0;
  int count = 0;
  File root = SD_MMC.open("/");
  if (!root) return 0;
  File f = root.openNextFile();
  while (f) {
    if (!f.isDirectory() && String(f.name()).endsWith(".csv")) count++;
    f.close();
    f = root.openNextFile();
  }
  root.close();
  return count;
}

String nextFileName(const char* label) {
  for (int idx = 1; idx < 999; idx++) {
    String path = "/" + String(label) + "_" + String(idx) + ".csv";
    if (!SD_MMC.exists(path)) return path;
  }
  return "/" + String(label) + "_999.csv";
}

void handleRoot() {
  String html = "<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width,initial-scale=1'>";
  html += "<style>body{font-family:sans-serif;max-width:700px;margin:20px auto;padding:0 15px;background:#111;color:#eee;}";
  html += "table{width:100%;border-collapse:collapse;margin-top:15px;}th,td{padding:10px;border-bottom:1px solid #333;text-align:left;}";
  html += "a.btn{padding:6px 10px;border-radius:4px;text-decoration:none;color:#fff;font-size:13px;margin-right:5px;}";
  html += ".dl{background:#0284c7;}.del{background:#dc2626;}</style></head><body>";
  html += "<h2>Watch SD Card CSV Files</h2><table><tr><th>File</th><th>Size</th><th>Actions</th></tr>";
  File root = SD_MMC.open("/");
  File f = root.openNextFile();
  while (f) {
    String name = String(f.name());
    if (!name.startsWith("/")) name = "/" + name;
    if (!f.isDirectory() && name.endsWith(".csv")) {
      html += "<tr><td>" + name.substring(1) + "</td><td>" + String(f.size()) + " B</td><td>";
      html += "<a class='btn dl' href='/download?f=" + name + "'>Download</a>";
      html += "<a class='btn del' href='/delete?f=" + name + "' onclick=\"return confirm('Delete?')\">Delete</a></td></tr>";
    }
    f.close();
    f = root.openNextFile();
  }
  root.close();
  html += "</table></body></html>";
  server.send(200, "text/html", html);
}

void handleDownload() {
  if (!server.hasArg("f")) { server.send(400, "text/plain", "Missing file"); return; }
  String path = server.arg("f");
  if (!path.startsWith("/")) path = "/" + path;
  if (!SD_MMC.exists(path)) { server.send(404, "text/plain", "Not found"); return; }
  File f = SD_MMC.open(path, FILE_READ);
  server.sendHeader("Content-Disposition", "attachment; filename=" + path.substring(1));
  server.streamFile(f, "text/csv");
  f.close();
}

void handleDelete() {
  if (server.hasArg("f")) {
    String path = server.arg("f");
    if (!path.startsWith("/")) path = "/" + path;
    SD_MMC.remove(path);
    csvCount = countCsvFiles();
  }
  server.sendHeader("Location", "/");
  server.send(303);
}

// ================= TINYML INFERENCE (PURE C++ 1D-CNN) =================
void initTinyML() {
  mlReady = true;
}

void runInference() {
  if (!mlReady || ringFilled < WINDOW_SIZE) return;

  static float normIn[150][8];
  static float c1[150][16];
  static float p1[50][16];
  static float c2[50][24];
  static float p2[240];
  float d1[16];
  float logits[5];

  // 1. Normalize input window (150 x 8)
  int start = ringHead;
  for (int i = 0; i < WINDOW_SIZE; i++) {
    int idx = (start + i) % WINDOW_SIZE;
    for (int ch = 0; ch < 8; ch++) {
      normIn[i][ch] = (ringBuf[idx][ch] - FEAT_MEAN[ch]) / FEAT_STD[ch];
    }
  }

  // 2. Conv1D(16, kernel=5, padding='same', ReLU)
  for (int t = 0; t < 150; t++) {
    for (int f = 0; f < 16; f++) {
      float sum = CONV1_B[f];
      for (int k = 0; k < 5; k++) {
        int ti = t + k - 2;
        if (ti >= 0 && ti < 150) {
          for (int ch = 0; ch < 8; ch++) {
            sum += normIn[ti][ch] * CONV1_W[((k * 8) + ch) * 16 + f];
          }
        }
      }
      c1[t][f] = sum > 0.0f ? sum : 0.0f;
    }
  }

  // 3. MaxPool1D(3) -> 50 x 16
  for (int t = 0; t < 50; t++) {
    for (int f = 0; f < 16; f++) {
      float m = c1[t * 3][f];
      if (c1[t * 3 + 1][f] > m) m = c1[t * 3 + 1][f];
      if (c1[t * 3 + 2][f] > m) m = c1[t * 3 + 2][f];
      p1[t][f] = m;
    }
  }

  // 4. Conv1D(24, kernel=3, padding='same', ReLU)
  for (int t = 0; t < 50; t++) {
    for (int f = 0; f < 24; f++) {
      float sum = CONV2_B[f];
      for (int k = 0; k < 3; k++) {
        int ti = t + k - 1;
        if (ti >= 0 && ti < 50) {
          for (int ch = 0; ch < 16; ch++) {
            sum += p1[ti][ch] * CONV2_W[((k * 16) + ch) * 24 + f];
          }
        }
      }
      c2[t][f] = sum > 0.0f ? sum : 0.0f;
    }
  }

  // 5. MaxPool1D(5) + Flatten -> 10 x 24 = 240
  for (int t = 0; t < 10; t++) {
    for (int f = 0; f < 24; f++) {
      float m = c2[t * 5][f];
      for (int j = 1; j < 5; j++) {
        if (c2[t * 5 + j][f] > m) m = c2[t * 5 + j][f];
      }
      p2[t * 24 + f] = m;
    }
  }

  // 6. Dense(16, ReLU)
  for (int j = 0; j < 16; j++) {
    float sum = D1_B[j];
    for (int i = 0; i < 240; i++) sum += p2[i] * D1_W[i * 16 + j];
    d1[j] = sum > 0.0f ? sum : 0.0f;
  }

  // 7. Dense(5) + Softmax
  float maxLogit = -1e9f;
  for (int c = 0; c < NUM_CLASSES; c++) {
    float sum = D2_B[c];
    for (int j = 0; j < 16; j++) sum += d1[j] * D2_W[j * 5 + c];
    logits[c] = sum;
    if (sum > maxLogit) maxLogit = sum;
  }
  float expSum = 0.0f;
  for (int c = 0; c < NUM_CLASSES; c++) {
    logits[c] = expf(logits[c] - maxLogit);
    expSum += logits[c];
  }

  int bestClass = 2;
  float bestProb = -1.0f;
  for (int c = 0; c < NUM_CLASSES; c++) {
    float prob = logits[c] / expSum;
    if (prob > bestProb) { bestProb = prob; bestClass = c; }
  }

  // 3-window majority vote smoothing
  voteHist[voteIdx] = bestClass;
  voteIdx = (voteIdx + 1) % 3;
  int counts[NUM_CLASSES] = {0};
  for (int k = 0; k < 3; k++) counts[voteHist[k]]++;
  int smoothed = bestClass;
  for (int c = 0; c < NUM_CLASSES; c++) {
    if (counts[c] >= 2) smoothed = c;
  }

  lastPredClass = smoothed;
  lastPredConf  = bestProb * 100.0f;

  // Reset rep counter ONLY when switching between two different active exercises (not on brief 'rest')
  if (smoothed != lastAnnounced && bestProb > 0.55f) {
    lastAnnounced = smoothed;
    if (smoothed != 2 && smoothed != lastActiveEx) {
      lastActiveEx = smoothed;
      repCount = 0;
      lastSentRep = 0;
    }
    if (bleConnected && pExerciseChar) {
      String msg = String(GYM_CLASSES[smoothed]) + ":" + String(repCount);
      pExerciseChar->setValue(msg.c_str());
      pExerciseChar->notify();
    }
  }
}

// ================= SCREENS & UI =================
void drawBackButton(uint16_t bg) {
  gfx->fillRoundRect(295, 20, 95, 42, 8, CARD_BG);
  gfx->setTextSize(2);
  gfx->setTextColor(WHITE, CARD_BG);
  gfx->setCursor(308, 33);
  gfx->print("< HOME");
}

void drawHomeScreen() {
  gfx->fillScreen(BLACK);
  gfx->setTextSize(3);
  gfx->setTextColor(CYAN, BLACK);
  gfx->setCursor(45, 35);
  gfx->println("GYM SMARTWATCH");

  gfx->setTextSize(2);
  gfx->setTextColor(LIGHTGREY, BLACK);
  gfx->setCursor(45, 75);
  gfx->println("Tap a mode to launch:");

  // Card 1: Data Logger
  gfx->fillRoundRect(30, 125, 350, 150, 16, BLUE_BTN);
  gfx->setTextSize(3);
  gfx->setTextColor(WHITE, BLUE_BTN);
  gfx->setCursor(55, 165);
  gfx->println("GYM DATA LOGGER");
  gfx->setTextSize(2);
  gfx->setCursor(55, 215);
  gfx->println("50Hz SD + Wi-Fi 192.168.4.1");

  // Card 2: Live Classifier
  gfx->fillRoundRect(30, 305, 350, 150, 16, GRN_BTN);
  gfx->setTextSize(3);
  gfx->setTextColor(WHITE, GRN_BTN);
  gfx->setCursor(55, 345);
  gfx->println("LIVE CLASSIFIER");
  gfx->setTextSize(2);
  gfx->setCursor(55, 395);
  gfx->println("TinyML AI + Speaker Audio");
}

void drawLoggerStatic() {
  uint16_t bg = recording ? DARKRED : BLACK;
  gfx->fillScreen(bg);
  drawBackButton(bg);

  gfx->setTextSize(3);
  gfx->setTextColor(CYAN, bg);
  gfx->setCursor(25, 28);
  gfx->println("DATA LOGGER");

  gfx->setTextSize(2);
  gfx->setCursor(25, 78);
  gfx->setTextColor(imuReady ? GREEN : RED, bg);
  gfx->print(imuReady ? "IMU: OK  " : "IMU: FAIL ");
  gfx->setTextColor(sdReady ? GREEN : RED, bg);
  gfx->printf("SD: %s (%d)", sdReady ? "OK" : "FAIL", csvCount);

  if (wifiMode) {
    gfx->setTextColor(YELLOW, bg);
    gfx->setCursor(25, 130); gfx->println("WIFI FILE MANAGER ON");
    gfx->setTextColor(WHITE, bg);
    gfx->setCursor(25, 170); gfx->println("WiFi: Watch_SD / 12345678");
    gfx->setTextColor(CYAN, bg); gfx->setTextSize(3);
    gfx->setCursor(25, 225); gfx->println("http://192.168.4.1");
    gfx->setTextSize(2); gfx->setTextColor(LIGHTGREY, bg);
    gfx->setCursor(25, 290); gfx->println("Hold BOOT 1.5s to exit");
    return;
  }

  gfx->setTextColor(WHITE, bg);
  gfx->setCursor(25, 125);
  gfx->println("CLASS (BOOT=next, Hold=WiFi):");
  gfx->setTextSize(4);
  gfx->setTextColor(YELLOW, bg);
  gfx->setCursor(25, 160);
  gfx->println(LOG_CLASSES[currentClass]);

  gfx->setTextSize(3);
  gfx->setCursor(25, 230);
  if (recording) {
    gfx->setTextColor(RED, bg);
    gfx->println("STATUS: RECORDING");
    gfx->setTextSize(2); gfx->setTextColor(WHITE, bg);
    gfx->setCursor(25, 305); gfx->println(currentFileName);
  } else {
    gfx->setTextColor(GREEN, bg);
    gfx->println("STATUS: READY");
    gfx->setTextSize(2); gfx->setTextColor(LIGHTGREY, bg);
    gfx->setCursor(25, 275); gfx->println("Press PWR to START");
  }
}

void drawClassifierStatic() {
  gfx->fillScreen(BLACK);
  drawBackButton(BLACK);

  gfx->setTextSize(3);
  gfx->setTextColor(CYAN, BLACK);
  gfx->setCursor(25, 28);
  gfx->println("AI CLASSIFIER");

  gfx->setTextSize(2);
  gfx->setCursor(25, 78);
  gfx->setTextColor(mlReady ? GREEN : RED, BLACK);
  gfx->print(mlReady ? "MODEL: OK  " : "MODEL: FAIL ");
  gfx->setTextColor(bleConnected ? GREEN : YELLOW, BLACK);
  gfx->println(bleConnected ? "BLE: LINKED" : "BLE: WAIT");

  gfx->setTextColor(LIGHTGREY, BLACK);
  gfx->setCursor(25, 150);
  gfx->println("DETECTED EXERCISE:");
}

void updateClassifierLive() {
  gfx->setTextSize(4);
  gfx->setTextColor(lastPredClass == 2 ? LIGHTGREY : GREEN, BLACK);
  gfx->setCursor(25, 195);
  gfx->printf("%-15s", GYM_CLASSES[lastPredClass]);

  gfx->setTextSize(3);
  gfx->setTextColor(YELLOW, BLACK);
  gfx->setCursor(25, 270);
  if (ringFilled < WINDOW_SIZE) {
    gfx->printf("Buffering %d%%   ", (ringFilled * 100) / WINDOW_SIZE);
  } else {
    gfx->printf("Conf: %5.1f%%    ", lastPredConf);
  }

  gfx->setTextSize(2);
  gfx->setTextColor(bleConnected ? GREEN : YELLOW, BLACK);
  gfx->setCursor(155, 78);
  gfx->print(bleConnected ? "BLE: LINKED " : "BLE: WAIT   ");
}

void toggleWifiMode() {
  if (recording) return;
  wifiMode = !wifiMode;
  if (wifiMode) {
    WiFi.mode(WIFI_AP);
    WiFi.softAP("Watch_SD", "12345678");
    server.on("/", handleRoot);
    server.on("/download", handleDownload);
    server.on("/delete", handleDelete);
    server.begin();
  } else {
    server.stop();
    WiFi.softAPdisconnect(true);
    WiFi.mode(WIFI_OFF);
    csvCount = countCsvFiles();
  }
  drawLoggerStatic();
}

void toggleRecording() {
  if (!sdReady || wifiMode) return;
  if (!recording) {
    currentFileName = nextFileName(LOG_CLASSES[currentClass]);
    logFile = SD_MMC.open(currentFileName, FILE_WRITE);
    if (!logFile) return;
    logFile.println("timestamp_ms,ax,ay,az,gx,gy,gz");
    sampleCount = 0; recStartMs = millis(); recording = true;
  } else {
    logFile.flush(); logFile.close(); recording = false;
    csvCount = countCsvFiles();
  }
  drawLoggerStatic();
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("\n[BOOT 0] Starting GymWatch_S3...");

  pinMode(BTN_BOOT_PIN, INPUT_PULLUP);
  pinMode(BTN_PWR_PIN, INPUT);

  gfx->begin();
  gfx->setBrightness(200);
  drawHomeScreen();
  Serial.println("[BOOT 1] Display OK");

  Wire.begin(I2C_SDA, I2C_SCL);
  Wire.setClock(400000);
  initTouch();
  imuReady = initQMI8658();
  Serial.printf("[BOOT 2] IMU=%d\n", imuReady);

  if (SD_MMC.setPins(SD_CLK_PIN, SD_CMD_PIN, SD_D0_PIN) &&
      SD_MMC.begin("/sdcard", true) && SD_MMC.cardType() != CARD_NONE) {
    sdReady = true;
    csvCount = countCsvFiles();
  }
  Serial.printf("[BOOT 3] SD=%d (%d files)\n", sdReady, csvCount);

  Serial.println("[BOOT 4] Init TinyML...");
  initTinyML();
  Serial.printf("[BOOT 4b] TinyML=%d\n", mlReady);

  Serial.println("[BOOT 5] Init BLE...");
  BLEDevice::init("GymWatch_S3");
  BLEServer *pServer = BLEDevice::createServer();
  pServer->setCallbacks(new WatchServerCallbacks());
  BLEService *pService = pServer->createService(BLE_SERVICE_UUID);
  pExerciseChar = pService->createCharacteristic(
    BLE_CHAR_UUID, BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY
  );
  pExerciseChar->addDescriptor(new BLE2902());
  pService->start();
  pServer->getAdvertising()->start();
  Serial.println("[BOOT 6] All ready!");
}

void loop() {
  static uint32_t nextSampleUs = micros();
  static uint32_t lastUiMs = 0, lastInferMs = 0, lastTouchMs = 0;
  static uint32_t bootDownMs = 0;
  static bool bootHeldHandled = false, lastPwr = LOW;

  // --- Touch handling ---
  uint16_t tx, ty;
  if (millis() - lastTouchMs > 300 && readTouch(tx, ty)) {
    lastTouchMs = millis();
    if (appMode == MODE_HOME) {
      if (ty >= 120 && ty <= 280) {
        appMode = MODE_LOGGER;
        drawLoggerStatic();
      } else if (ty >= 300 && ty <= 460) {
        appMode = MODE_CLASSIFY;
        ringFilled = 0; ringHead = 0; lastAnnounced = -1;
        drawClassifierStatic();
      }
    } else if (tx >= 280 && ty <= 80 && !recording && !wifiMode) {
      appMode = MODE_HOME;
      drawHomeScreen();
    }
  }

  if (appMode == MODE_LOGGER && wifiMode) server.handleClient();

  // --- Fixed 50 Hz IMU Sampling ---
  float ax = 0, ay = 0, az = 0, gx = 0, gy = 0, gz = 0;
  if ((int32_t)(micros() - nextSampleUs) >= 0) {
    nextSampleUs += 20000;
    if (imuReady && readQMI8658(ax, ay, az, gx, gy, gz)) {
      if (appMode == MODE_LOGGER && recording && logFile) {
        logFile.printf("%lu,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n",
                       millis() - recStartMs, ax, ay, az, gx, gy, gz);
        sampleCount++;
        if (sampleCount % 50 == 0) logFile.flush();
      } else if (appMode == MODE_CLASSIFY) {
        float accMag = sqrtf(ax*ax + ay*ay + az*az);
        ringBuf[ringHead][0] = ax; ringBuf[ringHead][1] = ay; ringBuf[ringHead][2] = az;
        ringBuf[ringHead][3] = gx; ringBuf[ringHead][4] = gy; ringBuf[ringHead][5] = gz;
        ringBuf[ringHead][6] = accMag;
        ringBuf[ringHead][7] = sqrtf(gx*gx + gy*gy + gz*gz);
        ringHead = (ringHead + 1) % WINDOW_SIZE;
        if (ringFilled < WINDOW_SIZE) ringFilled++;

        // Adaptive Peak-Valley Rep Counter (works for gentle curls AND fast jumping jacks!)
        lpMag  = 0.75f * lpMag  + 0.25f * accMag;
        avgMag = 0.98f * avgMag + 0.02f * accMag;
        float diff = lpMag - avgMag;
        if (lastPredClass != 2 && ringFilled >= WINDOW_SIZE) {
          if (diff > 0.055f) {
            repArmed = true;
          } else if (repArmed && diff < -0.02f && (millis() - lastRepMs > 650)) {
            repArmed = false;
            lastRepMs = millis();
            repCount++;
            if (bleConnected && pExerciseChar) {
              String msg = String(GYM_CLASSES[lastPredClass]) + ":" + String(repCount);
              pExerciseChar->setValue(msg.c_str());
              pExerciseChar->notify();
            }
          }
        } else {
          repArmed = false;
        }
      }
    }
  }

  // --- Inference every 1 second in Classifier mode ---
  if (appMode == MODE_CLASSIFY && millis() - lastInferMs >= 1000) {
    lastInferMs = millis();
    runInference();
    updateClassifierLive();
  }

  // --- Live Logger UI update every 200ms ---
  if (appMode == MODE_LOGGER && !wifiMode && millis() - lastUiMs >= 200) {
    lastUiMs = millis();
    uint16_t bg = recording ? DARKRED : BLACK;
    if (imuReady) readQMI8658(ax, ay, az, gx, gy, gz);
    gfx->setTextSize(2); gfx->setTextColor(WHITE, bg);
    if (recording) {
      gfx->setCursor(25, 275);
      gfx->printf("Samples: %-6lu (%lus)   ", sampleCount, (millis() - recStartMs) / 1000);
    }
    gfx->setCursor(25, 370); gfx->printf("ACC: %5.2f, %5.2f, %5.2f   ", ax, ay, az);
    gfx->setCursor(25, 405); gfx->printf("GYR: %6.1f,%6.1f,%6.1f ", gx, gy, gz);
  }

  // --- Physical Button Controls ---
  bool bootPressed = (digitalRead(BTN_BOOT_PIN) == LOW);
  if (bootPressed) {
    if (bootDownMs == 0) { bootDownMs = millis(); bootHeldHandled = false; }
    else if (appMode == MODE_LOGGER && !bootHeldHandled && millis() - bootDownMs >= 1500) {
      bootHeldHandled = true;
      toggleWifiMode();
    }
  } else {
    if (bootDownMs != 0 && !bootHeldHandled) {
      if (appMode == MODE_HOME) { appMode = MODE_LOGGER; drawLoggerStatic(); }
      else if (appMode == MODE_LOGGER && !recording && !wifiMode) {
        currentClass = (currentClass + 1) % 5;
        drawLoggerStatic();
      }
    }
    bootDownMs = 0;
  }

  bool pwrNow = digitalRead(BTN_PWR_PIN);
  if (lastPwr == LOW && pwrNow == HIGH) {
    if (appMode == MODE_HOME) {
      appMode = MODE_CLASSIFY; ringFilled = 0; ringHead = 0; lastAnnounced = -1;
      drawClassifierStatic(); 
    } else if (appMode == MODE_LOGGER) {
      toggleRecording();
    }
    delay(50);
  }
  lastPwr = pwrNow;
}
