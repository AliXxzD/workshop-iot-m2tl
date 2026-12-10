// Format du paquet envoyé par le contrôleur (gourde) à la carte écran en ESP-NOW.
// C'est le contrat entre le contrôleur et le jeu : toute modification du format
// incrémente CONTROLLER_PACKET_VERSION.
//
// L'IDE Arduino ne compile que le dossier du sketch : un #include vers un autre
// dossier peut échouer, le jeu garde donc une copie identique de ce fichier.
//
// Valeurs brutes, little-endian (ESP32 des deux côtés), structure sans bourrage.
// Côté jeu : vérifier la taille reçue, copier avec memcpy, puis vérifier
// format_id et version avant de lire les champs.

#pragma once
#include <stdint.h>

#define CONTROLLER_PACKET_ID      0x47  // 'G' comme Goon
#define CONTROLLER_PACKET_VERSION 1
#define CONTROLLER_ESPNOW_CHANNEL 1     // canal Wi-Fi commun au contrôleur et à l'écran

struct __attribute__((packed)) ControllerPacket {
  uint8_t  format_id;   // CONTROLLER_PACKET_ID
  uint8_t  version;     // CONTROLLER_PACKET_VERSION
  uint32_t seq;         // numéro de séquence, +1 à chaque envoi
  uint32_t ms;          // millis() du contrôleur à l'envoi
  int16_t  accel[3];    // x, y, z bruts, ±8 g : 4096 = 1 g ; 0 si MPU6050 absent
  int16_t  gyro[3];     // x, y, z bruts, ±1000 °/s : 32,8 = 1 °/s ; 0 si MPU6050 absent
  uint16_t joy_x;       // 0-4095, ~2048 au repos
  uint16_t joy_y;       // 0-4095, ~2048 au repos
  uint8_t  button;      // 1 = bouton du joystick enfoncé
  uint16_t sound;       // amplitude crête à crête du micro sur les 20 ms écoulées (0-4095)
};

// 250 octets : taille maximale d'un envoi ESP-NOW v1 (ESP_NOW_MAX_DATA_LEN)
static_assert(sizeof(ControllerPacket) <= 250, "paquet trop gros pour ESP-NOW");
static_assert(sizeof(ControllerPacket) == 29, "format modifié : incrémenter CONTROLLER_PACKET_VERSION");
