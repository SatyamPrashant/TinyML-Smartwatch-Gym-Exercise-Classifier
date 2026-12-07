/*
 * Step 1: Sensor & Hardware Check for Waveshare ESP32-S3-Touch-AMOLED-2.06
 *
 * Uses built-in Wire (I2C) directly for QMI8658 — no external libraries needed!
 *
 * What this tests:
 *  1. QMI8658 6-axis IMU (Accelerometer + Gyroscope) over I2C (SDA=15, SCL=14)
 *  2. MicroSD (TF) card slot over 1-bit SD_MMC (CLK=2, CMD=1, D0=3)
 *  3. BOOT button (GPIO 0) and PWR button (GPIO 10)
 */

#include <Wire.h>
#include <SD_MMC.h>

// --- Pin Definitions (Waveshare ESP32-S3-Touch-AMOLED-2.06) ---
#define I2C_SDA       15
#define I2C_SCL       14

#define SD_CLK_PIN     2
#define SD_CMD_PIN     1
#define SD_D0_PIN      3

#define BTN_BOOT_PIN   0   // LOW when pressed
#define BTN_PWR_PIN   10   // HIGH when pressed

// --- QMI8658 Registers ---
#define QMI_REG_WHO_AM_I  0x00  // Expected: 0x05
#define QMI_REG_CTRL1     0x02  // 0x40 = address auto-increment
#define QMI_REG_CTRL2     0x03  // 0x25 = Accel +-8g
#define QMI_REG_CTRL3     0x04  // 0x65 = Gyro +-1024 dps
#define QMI_REG_CTRL7     0x08  // 0x03 = Enable Accel + Gyro
#define QMI_REG_AX_L      0x35  // 12 bytes: ax, ay, az, gx, gy, gz

uint8_t qmiAddr = 0;
bool imuReady = false;
bool sdReady  = false;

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

  writeReg(qmiAddr, QMI_REG_CTRL1, 0x40); // Auto-increment for burst reads
  writeReg(qmiAddr, QMI_REG_CTRL2, 0x25); // Accel: +-8g
  writeReg(qmiAddr, QMI_REG_CTRL3, 0x65); // Gyro:  +-1024 dps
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

  ax = rawAx / 4096.0f;  // +-8g scale
  ay = rawAy / 4096.0f;
  az = rawAz / 4096.0f;
  gx = rawGx / 32.0f;    // +-1024 dps scale
  gy = rawGy / 32.0f;
  gz = rawGz / 32.0f;
  return true;
}

void setup() {
  Serial.begin(115200);
  delay(1500);

  Serial.println("\n========================================");
  Serial.println("  ESP32-S3-Touch-AMOLED-2.06 Sensor Check");
  Serial.println("========================================");

  // 1. Setup Buttons
  Serial.println("[STEP 1] Configuring buttons...");
  pinMode(BTN_BOOT_PIN, INPUT_PULLUP);
  pinMode(BTN_PWR_PIN, INPUT);

  // 2. Initialize I2C and QMI8658 IMU
  Serial.println("[STEP 2] Initializing QMI8658 IMU...");
  Wire.begin(I2C_SDA, I2C_SCL);
  Wire.setClock(400000);
  if (!initQMI8658()) {
    Serial.println("[FAIL] QMI8658 IMU not found at 0x6B or 0x6A!");
  } else {
    imuReady = true;
    Serial.printf("[OK]   QMI8658 IMU detected at 0x%02X! (+-8g, +-1024dps)\n", qmiAddr);
  }

  // 3. Initialize MicroSD Card (1-bit SD_MMC mode)
  Serial.println("[STEP 3] Initializing SD_MMC...");
  if (!SD_MMC.setPins(SD_CLK_PIN, SD_CMD_PIN, SD_D0_PIN)) {
    Serial.println("[FAIL] SD_MMC.setPins failed!");
  } else if (!SD_MMC.begin("/sdcard", true)) {
    Serial.println("[FAIL] SD Card mount failed! Make sure card is FAT32 and inserted before boot.");
  } else if (SD_MMC.cardType() == CARD_NONE) {
    Serial.println("[FAIL] No SD card detected in slot.");
  } else {
    uint64_t cardSizeMB = SD_MMC.cardSize() / (1024 * 1024);
    Serial.printf("[OK]   SD Card mounted! Size: %llu MB\n", cardSizeMB);

    File testFile = SD_MMC.open("/sensor_test.txt", FILE_WRITE);
    if (testFile) {
      testFile.println("Waveshare ESP32-S3 SD card write test OK!");
      testFile.close();
      Serial.println("[OK]   Created /sensor_test.txt on SD card.");
      sdReady = true;
    } else {
      Serial.println("[FAIL] Could not write /sensor_test.txt to SD card.");
    }
  }

  Serial.println("----------------------------------------");
  Serial.println("Tilt/shake the watch & press BOOT/PWR.");
  Serial.println("Printing IMU values every 200ms...");
  Serial.println("----------------------------------------\n");
}

void loop() {
  static uint32_t lastPrint = 0;

  if (digitalRead(BTN_BOOT_PIN) == LOW) {
    Serial.println(">>> BOOT button pressed!");
    delay(250);
  }
  if (digitalRead(BTN_PWR_PIN) == HIGH) {
    Serial.println(">>> PWR button pressed!");
    delay(250);
  }

  if (imuReady && (millis() - lastPrint >= 200)) {
    lastPrint = millis();
    float ax, ay, az, gx, gy, gz;
    if (readQMI8658(ax, ay, az, gx, gy, gz)) {
      Serial.printf("ACC(g): X=%6.2f Y=%6.2f Z=%6.2f | GYR(dps): X=%7.2f Y=%7.2f Z=%7.2f\n",
                    ax, ay, az, gx, gy, gz);
    }
  }
}
