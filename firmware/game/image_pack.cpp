#include "image_pack.h"

#include <Arduino.h>
#include <esp_heap_caps.h>
#include <esp_partition.h>
#include <miniz.h>   // décompresseur tinfl de la ROM

// Format du pack : voir tools/make_image_pack.py
struct PackHeader {
  char magic[4];
  uint16_t version;
  uint16_t count;
};

struct PackEntry {
  char name[16];
  uint32_t offset;   // depuis le début du pack
  uint32_t size;     // taille compressée
};

static_assert(sizeof(PackHeader) == 8 && sizeof(PackEntry) == 24, "format du pack");

static const uint16_t PACK_VERSION = 1;
static const int IMAGE_W = 800;
static const int IMAGE_H = 480;
static const size_t IMAGE_BYTES = IMAGE_W * IMAGE_H * sizeof(uint16_t);

static const uint8_t *pack = nullptr;   // pack en flash, nullptr s'il est inutilisable
static size_t packCapacity = 0;
static uint8_t *pixels = nullptr;       // tampon PSRAM de l'image décompressée

lv_image_dsc_t backgroundImage;

static const PackHeader *packHeader() { return (const PackHeader *)pack; }

static bool isPackValid() {
  const PackHeader *header = packHeader();
  return memcmp(header->magic, "GOON", 4) == 0 && header->version == PACK_VERSION &&
         sizeof(PackHeader) + header->count * sizeof(PackEntry) <= packCapacity;
}

static void describeBackgroundImage() {
  backgroundImage.header.magic = LV_IMAGE_HEADER_MAGIC;
  backgroundImage.header.cf = LV_COLOR_FORMAT_RGB565;
  backgroundImage.header.w = IMAGE_W;
  backgroundImage.header.h = IMAGE_H;
  backgroundImage.header.stride = IMAGE_W * sizeof(uint16_t);
  backgroundImage.data_size = IMAGE_BYTES;
  backgroundImage.data = pixels;
}

void openImagePack() {
  pixels = (uint8_t *)heap_caps_malloc(IMAGE_BYTES, MALLOC_CAP_SPIRAM);
  if (!pixels) {
    Serial.println("IMAGES erreur : PSRAM insuffisante");
    return;
  }
  describeBackgroundImage();

  const esp_partition_t *partition =
      esp_partition_find_first(ESP_PARTITION_TYPE_DATA, ESP_PARTITION_SUBTYPE_DATA_FAT, "ffat");
  if (!partition) {
    Serial.println("IMAGES erreur : partition ffat absente, voir le menu Outils");
    return;
  }
  esp_partition_mmap_handle_t handle;   // jamais libéré : le pack sert pendant tout le jeu
  const esp_err_t error = esp_partition_mmap(partition, 0, partition->size, ESP_PARTITION_MMAP_DATA,
                                             (const void **)&pack, &handle);
  if (error != ESP_OK) {
    pack = nullptr;
    Serial.printf("IMAGES erreur : mmap %s\n", esp_err_to_name(error));
    return;
  }
  packCapacity = partition->size;
  if (!isPackValid()) {
    pack = nullptr;
    Serial.println("IMAGES erreur : pack absent ou invalide, voir tools/README.md");
  }
}

static const PackEntry *findEntry(const char *name) {
  if (!pack) return nullptr;
  const PackEntry *entries = (const PackEntry *)(pack + sizeof(PackHeader));
  for (int i = 0; i < packHeader()->count; i++) {
    if (strncmp(entries[i].name, name, sizeof(entries[i].name)) == 0) return &entries[i];
  }
  return nullptr;
}

// Vrai si l'image a été décompressée en entier et sans erreur.
static bool decompress(const PackEntry *entry) {
  if (entry->offset > packCapacity || entry->size > packCapacity - entry->offset) return false;
  static tinfl_decompressor decompressor;   // ~11 Ko : trop gros pour la pile
  tinfl_init(&decompressor);
  size_t inBytes = entry->size;
  size_t outBytes = IMAGE_BYTES;
  const tinfl_status status =
      tinfl_decompress(&decompressor, pack + entry->offset, &inBytes, pixels, pixels, &outBytes,
                       TINFL_FLAG_PARSE_ZLIB_HEADER | TINFL_FLAG_USING_NON_WRAPPING_OUTPUT_BUF);
  return status == TINFL_STATUS_DONE && outBytes == IMAGE_BYTES;
}

bool loadImage(const char *name) {
  const uint32_t start = millis();
  const PackEntry *entry = findEntry(name);
  if (!entry) {
    Serial.printf("IMAGE %s erreur : absente du pack\n", name);
    return false;
  }
  if (!decompress(entry)) {
    Serial.printf("IMAGE %s erreur : donnees abimees\n", name);
    return false;
  }
  Serial.printf("IMAGE %s %lu ms\n", name, (unsigned long)(millis() - start));
  return true;
}
