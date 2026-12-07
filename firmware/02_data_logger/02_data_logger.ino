/*
 * Step 2: Wireless Gym Exercise Data Logger (AMOLED + QMI8658 + SD_MMC + Wi-Fi File Manager)
 * Board: Waveshare ESP32-S3-Touch-AMOLED-2.06
 *
 * Controls on the Watch:
 *  - BOOT (short press):       Switch exercise class
 *  - BOOT (hold 1.5 sec):      Toggle Wi-Fi File Manager ON/OFF
 *  - PWR  (short press):       Start / Stop recording to SD card
 *  - PWR  (hold 6 sec):        Hardware power off
 *
 * Wi-Fi File Manager (when ON):
 *  - Connect laptop/phone to Wi-Fi: "Watch_SD" (password: "12345678")
 *  - Open browser to: http://192.168.4.1  (View, Download, or Delete CSV files!)
 */

#include <Wire.h>
#include <SD_MMC.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Arduino_GFX_Library.h>

// RGB565 Color Constants
#ifndef BLACK
  #define BLACK     0x0000
  #define WHITE     0xFFFF
  #define RED       0xF800
  #define GREEN     0x07E0
  #define CYAN      0x07FF
  #define YELLOW    0xFFE0
  #define LIGHTGREY 0xC618
  #define DARKRED   0x2800
#endif

// --- Display Pins (CO5300 QSPI for Waveshare 2.06" AMOLED) ---
#define LCD_CS      12
#define LCD_SCLK    11
#define LCD_SDIO0    4
#define LCD_SDIO1    5
#define LCD_SDIO2    6
#define LCD_SDIO3    7
#define LCD_RESET    8
#define LCD_WIDTH  410
#define LCD_HEIGHT 502

Arduino_DataBus *bus = new Arduino_ESP32QSPI(
  LCD_CS, LCD_SCLK, LCD_SDIO0, LCD_SDIO1, LCD_SDIO2, LCD_SDIO3
);
Arduino_CO5300 *gfx = new Arduino_CO5300(
  bus, LCD_RESET, 0 /* rotation */, LCD_WIDTH, LCD_HEIGHT, 22, 0, 0, 0
);

// --- I2C / SD / Button Pins ---
#define I2C_SDA       15
#define I2C_SCL       14
#define SD_CLK_PIN     2
#define SD_CMD_PIN     1
#define SD_D0_PIN      3
#define BTN_BOOT_PIN   0   // LOW when pressed
#define BTN_PWR_PIN   10   // HIGH when pressed

// --- QMI8658 Registers ---
#define QMI_REG_WHO_AM_I  0x00
#define QMI_REG_CTRL1     0x02
#define QMI_REG_CTRL2     0x03
#define QMI_REG_CTRL3     0x04
#define QMI_REG_CTRL7     0x08
#define QMI_REG_AX_L      0x35

// --- Exercise Classes ---
const char* CLASSES[] = {
  "jumping_jacks",
  "bicep_curls",
  "shoulder_press",
  "squats",
  "rest"
};
const int NUM_CLASSES = 5;
int currentClass = 0;

// --- State ---
uint8_t qmiAddr = 0;
bool imuReady   = false;
bool sdReady    = false;
bool recording  = false;
bool wifiMode   = false;
int  csvCount   = 0;

File logFile;
String currentFileName = "";
uint32_t sampleCount = 0;
uint32_t recStartMs  = 0;

WebServer server(80);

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
    if (readReg(addr, QMI_REG_WHO_AM_I) == 0x05) {
      qmiAddr = addr;
      break;
    }
  }
  if (qmiAddr == 0) return false;
  writeReg(qmiAddr, QMI_REG_CTRL1, 0x40);
  writeReg(qmiAddr, QMI_REG_CTRL2, 0x25); // +-8g
  writeReg(qmiAddr, QMI_REG_CTRL3, 0x65); // +-1024 dps
  writeReg(qmiAddr, QMI_REG_CTRL7, 0x03); // Enable Accel + Gyro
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

  ax = rawAx / 4096.0f;
  ay = rawAy / 4096.0f;
  az = rawAz / 4096.0f;
  gx = rawGx / 32.0f;
  gy = rawGy / 32.0f;
  gz = rawGz / 32.0f;
  return true;
}

// ================= SD HELPERS =================
int countCsvFiles() {
  if (!sdReady) return 0;
  int count = 0;
  File root = SD_MMC.open("/");
  if (!root) return 0;
  File f = root.openNextFile();
  while (f) {
    String name = String(f.name());
    if (!f.isDirectory() && name.endsWith(".csv")) count++;
    f.close();
    f = root.openNextFile();
  }
  root.close();
  return count;
}

String nextFileName(const char* label) {
  int idx = 1;
  while (idx < 999) {
    String path = "/" + String(label) + "_" + String(idx) + ".csv";
    if (!SD_MMC.exists(path)) return path;
    idx++;
  }
  return "/" + String(label) + "_999.csv";
}

// ================= WI-FI FILE MANAGER =================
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
      html += "<a class='btn del' href='/delete?f=" + name + "' onclick=\"return confirm('Delete " + name.substring(1) + "?')\">Delete</a>";
      html += "</td></tr>";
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

// ================= DISPLAY UI (NO FLICKER) =================
uint16_t currentBg() {
  return recording ? DARKRED : BLACK;
}

void drawStaticUI() {
  uint16_t bg = currentBg();
  gfx->fillScreen(bg);

  gfx->setTextSize(3);
  gfx->setTextColor(CYAN, bg);
  gfx->setCursor(30, 30);
  gfx->println("GYM DATA LOGGER");

  gfx->setTextSize(2);
  gfx->setCursor(30, 75);
  gfx->setTextColor(imuReady ? GREEN : RED, bg);
  gfx->print(imuReady ? "IMU: OK   " : "IMU: FAIL ");
  gfx->setTextColor(sdReady ? GREEN : RED, bg);
  gfx->printf("SD: %s (%d)", sdReady ? "OK" : "FAIL", csvCount);

  if (wifiMode) {
    gfx->setTextColor(YELLOW, bg);
    gfx->setCursor(30, 130);
    gfx->println("WIFI FILE MANAGER ON");
    gfx->setTextColor(WHITE, bg);
    gfx->setCursor(30, 170);
    gfx->println("1. Connect WiFi: Watch_SD");
    gfx->setCursor(30, 200);
    gfx->println("   Pass: 12345678");
    gfx->setCursor(30, 240);
    gfx->println("2. Open in browser:");
    gfx->setTextColor(CYAN, bg);
    gfx->setTextSize(3);
    gfx->setCursor(30, 275);
    gfx->println("192.168.4.1");
    gfx->setTextSize(2);
    gfx->setTextColor(LIGHTGREY, bg);
    gfx->setCursor(30, 340);
    gfx->println("Hold BOOT 1.5s to exit");
    return;
  }

  gfx->setTextColor(WHITE, bg);
  gfx->setCursor(30, 125);
  gfx->println("CLASS (BOOT=next, Hold=WiFi):");

  gfx->setTextSize(4);
  gfx->setTextColor(YELLOW, bg);
  gfx->setCursor(30, 160);
  gfx->println(CLASSES[currentClass]);

  gfx->setTextSize(3);
  gfx->setCursor(30, 230);
  if (recording) {
    gfx->setTextColor(RED, bg);
    gfx->println("STATUS: RECORDING");
    gfx->setTextSize(2);
    gfx->setTextColor(WHITE, bg);
    gfx->setCursor(30, 305);
    gfx->println(currentFileName);
  } else {
    gfx->setTextColor(GREEN, bg);
    gfx->println("STATUS: READY");
    gfx->setTextSize(2);
    gfx->setTextColor(LIGHTGREY, bg);
    gfx->setCursor(30, 275);
    gfx->println("Press PWR to START");
  }
}

void updateLiveNumbers(float ax, float ay, float az, float gx, float gy, float gz) {
  if (wifiMode) return;
  uint16_t bg = currentBg();

  if (recording) {
    gfx->setTextSize(2);
    gfx->setTextColor(WHITE, bg);
    gfx->setCursor(30, 275);
    gfx->printf("Samples: %-6lu (%lus)   ", sampleCount, (millis() - recStartMs) / 1000);
  }

  // Overwrite only the ACC & GYR lines in place (no fillScreen = zero blink!)
  gfx->setTextSize(2);
  gfx->setTextColor(WHITE, bg);
  gfx->setCursor(30, 370);
  gfx->printf("ACC: %5.2f, %5.2f, %5.2f   ", ax, ay, az);
  gfx->setCursor(30, 405);
  gfx->printf("GYR: %6.1f,%6.1f,%6.1f ", gx, gy, gz);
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
    Serial.println("WiFi AP started: Watch_SD -> http://192.168.4.1");
  } else {
    server.stop();
    WiFi.softAPdisconnect(true);
    WiFi.mode(WIFI_OFF);
    csvCount = countCsvFiles();
  }
  drawStaticUI();
}

void toggleRecording() {
  if (!sdReady || wifiMode) return;
  if (!recording) {
    currentFileName = nextFileName(CLASSES[currentClass]);
    logFile = SD_MMC.open(currentFileName, FILE_WRITE);
    if (!logFile) return;
    logFile.println("timestamp_ms,ax,ay,az,gx,gy,gz");
    sampleCount = 0;
    recStartMs = millis();
    recording = true;
  } else {
    logFile.flush();
    logFile.close();
    recording = false;
    csvCount = countCsvFiles();
  }
  drawStaticUI();
}

void setup() {
  Serial.begin(115200);
  delay(1000);

  pinMode(BTN_BOOT_PIN, INPUT_PULLUP);
  pinMode(BTN_PWR_PIN, INPUT);

  gfx->begin();
  gfx->setBrightness(200);

  Wire.begin(I2C_SDA, I2C_SCL);
  Wire.setClock(400000);
  imuReady = initQMI8658();

  if (SD_MMC.setPins(SD_CLK_PIN, SD_CMD_PIN, SD_D0_PIN) &&
      SD_MMC.begin("/sdcard", true) &&
      SD_MMC.cardType() != CARD_NONE) {
    sdReady = true;
    csvCount = countCsvFiles();
  }

  drawStaticUI();
}

void loop() {
  static uint32_t nextSampleUs = micros();
  static uint32_t lastUiMs = 0;
  static uint32_t bootDownMs = 0;
  static bool bootHeldHandled = false;
  static bool lastPwr = LOW;

  if (wifiMode) {
    server.handleClient();
  }

  float ax = 0, ay = 0, az = 0, gx = 0, gy = 0, gz = 0;

  // Fixed 50 Hz sampling (every 20,000 microseconds)
  if (!wifiMode && (int32_t)(micros() - nextSampleUs) >= 0) {
    nextSampleUs += 20000;
    if (imuReady && readQMI8658(ax, ay, az, gx, gy, gz)) {
      if (recording && logFile) {
        logFile.printf("%lu,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n",
                       millis() - recStartMs, ax, ay, az, gx, gy, gz);
        sampleCount++;
        if (sampleCount % 50 == 0) logFile.flush();
      }
    }
  }

  // Update live numbers every 200ms without clearing screen (no blink!)
  if (!wifiMode && (millis() - lastUiMs >= 200)) {
    lastUiMs = millis();
    if (imuReady) readQMI8658(ax, ay, az, gx, gy, gz);
    updateLiveNumbers(ax, ay, az, gx, gy, gz);
  }

  // BOOT button: short press = next class, hold 1.5s = toggle Wi-Fi File Manager
  bool bootPressed = (digitalRead(BTN_BOOT_PIN) == LOW);
  if (bootPressed) {
    if (bootDownMs == 0) {
      bootDownMs = millis();
      bootHeldHandled = false;
    } else if (!bootHeldHandled && (millis() - bootDownMs >= 1500)) {
      bootHeldHandled = true;
      toggleWifiMode();
    }
  } else {
    if (bootDownMs != 0 && !bootHeldHandled && !recording && !wifiMode) {
      currentClass = (currentClass + 1) % NUM_CLASSES;
      drawStaticUI();
    }
    bootDownMs = 0;
  }

  // PWR button: short press = start/stop recording
  bool pwrNow = digitalRead(BTN_PWR_PIN);
  if (lastPwr == LOW && pwrNow == HIGH) {
    toggleRecording();
    delay(50);
  }
  lastPwr = pwrNow;
}
