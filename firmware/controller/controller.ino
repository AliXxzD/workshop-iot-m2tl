// Contrôleur "gourde" de Vengeance of the Goon (2e ESP32).
// Lit le MPU6050, le joystick et le micro, envoie leur état brut 50 fois/s
// en broadcast ESP-NOW (format : controller_packet.h) et affiche les valeurs
// sur le port série 10 fois/s pour la calibration.
//
// Réglages de l'IDE (ESP32 classique, à confirmer par le modèle affiché au démarrage) :
//   Core "esp32 by Espressif Systems" 3.x, carte "ESP32 Dev Module", autres réglages par défaut.
//   Moniteur série à 115200 bauds. Au démarrage, la ligne "Puce :" donne le modèle
//   exact (ESP.getChipModel()) : si ce n'est pas un ESP32 classique (S3, C3...),
//   les broches ci-dessous n'existent pas toutes, les adapter.
//
// Câblage :
//   Capteur                    Broche ESP32
//   MPU6050 VCC                3V3 (alimentation 3,3 V)
//   MPU6050 GND                GND
//   MPU6050 SDA                GPIO21
//   MPU6050 SCL                GPIO22
//   Joystick VRx               GPIO34 (ADC1)
//   Joystick VRy               GPIO35 (ADC1)
//   Joystick SW (bouton)       GPIO32 (pull-up interne, appuyé = GND)
//   Joystick +5V / GND         3V3 / GND (sortie 0-3,3 V)
//   Micro Grove SIG            GPIO36 / VP (ADC1)
//   Micro Grove VCC / GND      3V3 / GND
//
// Attention : le Grove Sound Sensor est donné pour 5 V. L'entrée ESP32 ne doit
// jamais dépasser 3,3 V : l'alimenter en 3,3 V (tester qu'il réagit), ou en 5 V
// avec un pont diviseur sur SIG (10 kΩ en série, 20 kΩ vers GND).
// Joystick et micro restent sur l'ADC1 : l'ADC2 est inutilisable radio active.

#include <WiFi.h>
#include <esp_now.h>
#include <Wire.h>
#include "controller_packet.h"

// ---- Broches (à adapter au câblage réel) ------------------------------------
#define PIN_SDA     21
#define PIN_SCL     22
#define PIN_JOY_X   34
#define PIN_JOY_Y   35
#define PIN_JOY_BTN 32
#define PIN_MIC     36

// ---- MPU6050 ----------------------------------------------------------------
#define MPU_ADDR         0x68
#define MPU_PWR_MGMT_1   0x6B
#define MPU_GYRO_CONFIG  0x1B
#define MPU_ACCEL_CONFIG 0x1C
#define MPU_ACCEL_XOUT_H 0x3B

#define SEND_PERIOD_MS  20   // 50 paquets/s
#define PRINT_PERIOD_MS 100  // 10 lignes/s

static const uint8_t BROADCAST_ADDR[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};

static bool mpu_ok = false;
static uint32_t seq = 0;
static uint32_t send_errors = 0;
static uint32_t mpu_errors = 0;
static uint32_t last_send_ms = 0;
static uint32_t last_print_ms = 0;
static uint16_t sound_min = 4095;
static uint16_t sound_max = 0;

static bool mpu_write(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}

// Réveille le MPU6050 et fixe les échelles ; false s'il ne répond pas.
static bool mpu_init() {
  return mpu_write(MPU_PWR_MGMT_1, 0x01)      // sortie de veille, horloge PLL du gyro
      && mpu_write(MPU_ACCEL_CONFIG, 0x10)    // ±8 g : 4096 LSB/g
      && mpu_write(MPU_GYRO_CONFIG, 0x10);    // ±1000 °/s : 32,8 LSB/(°/s)
}

// Lit accélération et gyroscope (14 octets dès 0x3B, température ignorée).
static bool mpu_read(ControllerPacket &p) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(MPU_ACCEL_XOUT_H);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(MPU_ADDR, 14) != 14) return false;
  int16_t v[7];
  for (int i = 0; i < 7; i++) {
    uint8_t high = Wire.read();
    uint8_t low = Wire.read();
    v[i] = (int16_t)((high << 8) | low);
  }
  for (int i = 0; i < 3; i++) {
    p.accel[i] = v[i];
    p.gyro[i] = v[i + 4];
  }
  return true;
}

// Garde le min et le max du micro depuis le dernier envoi.
static void sample_sound() {
  uint16_t v = analogRead(PIN_MIC);
  if (v < sound_min) sound_min = v;
  if (v > sound_max) sound_max = v;
}

// Rend l'amplitude crête à crête de la fenêtre et en ouvre une nouvelle.
static uint16_t take_sound_amplitude() {
  uint16_t amplitude = (sound_max >= sound_min) ? sound_max - sound_min : 0;
  sound_min = 4095;
  sound_max = 0;
  return amplitude;
}

static void espnow_init() {
  WiFi.mode(WIFI_STA);
  WiFi.setChannel(CONTROLLER_ESPNOW_CHANNEL);
  uint32_t start = millis();
  while (!WiFi.STA.started()) {
    if (millis() - start > 3000) {
      Serial.println("ERREUR : le Wi-Fi ne démarre pas (envoi impossible)");
      return;
    }
    delay(100);
  }

  esp_err_t err = esp_now_init();
  if (err != ESP_OK) {
    Serial.printf("ERREUR esp_now_init : %s (envoi impossible)\n", esp_err_to_name(err));
    return;
  }
  esp_now_peer_info_t peer = {};
  memcpy(peer.peer_addr, BROADCAST_ADDR, 6);
  peer.channel = CONTROLLER_ESPNOW_CHANNEL;
  peer.ifidx = WIFI_IF_STA;
  peer.encrypt = false;
  err = esp_now_add_peer(&peer);
  if (err != ESP_OK) {
    Serial.printf("ERREUR esp_now_add_peer : %s (envoi impossible)\n", esp_err_to_name(err));
  }
}

static void print_packet(const ControllerPacket &p) {
  Serial.printf("seq=%lu acc=%6d %6d %6d gyr=%6d %6d %6d joy=%4u %4u btn=%u son=%4u err envoi=%lu mpu=%lu\n",
                (unsigned long)p.seq, p.accel[0], p.accel[1], p.accel[2],
                p.gyro[0], p.gyro[1], p.gyro[2], p.joy_x, p.joy_y,
                p.button, p.sound, (unsigned long)send_errors, (unsigned long)mpu_errors);
}

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.printf("\nContrôleur Goon - Puce : %s rev %u\n", ESP.getChipModel(), ESP.getChipRevision());

  pinMode(PIN_JOY_BTN, INPUT_PULLUP);
  analogReadResolution(12);

  Wire.begin(PIN_SDA, PIN_SCL);
  mpu_ok = mpu_init();
  if (mpu_ok) {
    Serial.println("MPU6050 OK (0x68)");
  } else {
    Serial.println("ERREUR : MPU6050 absent en 0x68 (câblage SDA/SCL/3V3 ?), accélérations envoyées à 0");
  }

  espnow_init();
  Serial.printf("MAC %s, canal %u, paquet %u octets, format 0x%02X v%u\n",
                WiFi.macAddress().c_str(), CONTROLLER_ESPNOW_CHANNEL,
                (unsigned)sizeof(ControllerPacket), CONTROLLER_PACKET_ID, CONTROLLER_PACKET_VERSION);
}

void loop() {
  sample_sound();

  uint32_t now = millis();
  if (now - last_send_ms < SEND_PERIOD_MS) return;
  last_send_ms = now;

  ControllerPacket p = {};
  p.format_id = CONTROLLER_PACKET_ID;
  p.version = CONTROLLER_PACKET_VERSION;
  p.seq = seq++;
  p.ms = now;
  if (mpu_ok && !mpu_read(p)) mpu_errors++;  // accel et gyro restent à 0
  p.joy_x = analogRead(PIN_JOY_X);
  p.joy_y = analogRead(PIN_JOY_Y);
  p.button = (digitalRead(PIN_JOY_BTN) == LOW) ? 1 : 0;
  p.sound = take_sound_amplitude();

  if (esp_now_send(BROADCAST_ADDR, (const uint8_t *)&p, sizeof(p)) != ESP_OK) send_errors++;

  if (now - last_print_ms >= PRINT_PERIOD_MS) {
    last_print_ms = now;
    print_packet(p);
  }
}
