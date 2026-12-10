#include "gourd_receiver.h"

#include <Arduino.h>
#include <WiFi.h>
#include <esp_now.h>
#include "controller_packet.h"

using gestures::ControllerSample;

static const int QUEUE_LENGTH = 64;             // ~1,3 s de paquets : rien ne se perd pendant un chargement
static const uint32_t RADIO_TIMEOUT_MS = 3000;
static const uint32_t SILENCE_MS = 1000;        // sans paquet depuis ce délai : gourde perdue

static QueueHandle_t packets;
static uint32_t lastPacketMs = 0;
static bool connected = false;

// Appelée par la tâche Wi-Fi : range le paquet, lu plus tard par loop().
static void onPacket(const esp_now_recv_info_t *, const uint8_t *data, int length) {
  ControllerPacket packet;
  if (length != sizeof(packet)) return;
  memcpy(&packet, data, sizeof(packet));
  if (packet.format_id != CONTROLLER_PACKET_ID || packet.version != CONTROLLER_PACKET_VERSION) return;
  xQueueSend(packets, &packet, 0);   // file pleine : le paquet est perdu
}

static bool startRadio() {
  WiFi.persistent(false);
  WiFi.mode(WIFI_STA);
  WiFi.setChannel(CONTROLLER_ESPNOW_CHANNEL);
  const uint32_t start = millis();
  while (!WiFi.STA.started()) {
    if (millis() - start > RADIO_TIMEOUT_MS) return false;
    delay(10);
  }
  WiFi.setSleep(false);   // la radio écoute en permanence
  return esp_now_init() == ESP_OK && esp_now_register_recv_cb(onPacket) == ESP_OK;
}

void initGourd() {
  packets = xQueueCreate(QUEUE_LENGTH, sizeof(ControllerPacket));
  if (packets && startRadio()) {
    Serial.printf("GOURD en attente, canal %d\n", CONTROLLER_ESPNOW_CHANNEL);
  } else {
    Serial.println("GOURD erreur : radio indisponible, jouer au clavier");
  }
}

static void copyPacket(const ControllerPacket &packet, ControllerSample &sample) {
  for (int i = 0; i < 3; i++) {
    sample.accel[i] = packet.accel[i];
    sample.gyro[i] = packet.gyro[i];
  }
  sample.joy_x = packet.joy_x;
  sample.joy_y = packet.joy_y;
  sample.button = packet.button;
  sample.sound = packet.sound;
}

static void updateConnection(bool received) {
  if (received) lastPacketMs = millis();
  const bool nowConnected = received || (connected && millis() - lastPacketMs < SILENCE_MS);
  if (nowConnected == connected) return;
  connected = nowConnected;
  Serial.println(connected ? "GOURD connectee" : "GOURD perdue");
}

bool readGourdSample(ControllerSample &sample) {
  ControllerPacket packet;
  const bool received = packets && xQueueReceive(packets, &packet, 0) == pdTRUE;
  updateConnection(received);
  if (received) copyPacket(packet, sample);
  return received;
}
