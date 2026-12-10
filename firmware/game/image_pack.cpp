#include "image_pack.h"

#include <Arduino.h>
#include <esp_heap_caps.h>
#include <esp_partition.h>
#include <miniz.h>   // décompresseur tinfl de la ROM
#include "trial.h"   // sprite()

// Format du pack : voir tools/make_image_pack.py
struct PackHeader {
  char magic[4];
  uint16_t version;
  uint16_t backgroundCount;
  uint16_t spriteCount;
  uint16_t unused;
};

struct PackEntry {
  char name[24];
  uint32_t offset;   // depuis le début du pack
  uint32_t size;     // taille compressée
  uint16_t width;
  uint16_t height;
  uint16_t colorFormat;   // lv_color_format_t
  uint16_t unused;
};

static_assert(sizeof(PackHeader) == 12 && sizeof(PackEntry) == 40, "format du pack");

static const uint16_t PACK_VERSION = 2;
static const size_t BACKGROUND_BYTES = 800 * 480 * sizeof(uint16_t);

static const uint8_t *pack = nullptr;   // pack en flash, nullptr s'il est inutilisable
static size_t packCapacity = 0;
static uint8_t *backgroundPixels = nullptr;

static lv_image_dsc_t *sprites = nullptr;   // un par sprite du pack ; data == nullptr s'il n'est pas chargé
static size_t spriteBytes = 0;              // PSRAM occupée par les sprites chargés
static lv_image_dsc_t missingSprite;        // carré de remplacement

lv_image_dsc_t backgroundImage;

// ---- Table du pack ----------------------------------------------------------

static const PackHeader *packHeader() { return (const PackHeader *)pack; }

// Les fonds d'abord, puis les sprites.
static const PackEntry *backgroundEntries() { return (const PackEntry *)(pack + sizeof(PackHeader)); }
static const PackEntry *spriteEntries() { return backgroundEntries() + packHeader()->backgroundCount; }

static bool isPackValid() {
  const PackHeader *header = packHeader();
  if (memcmp(header->magic, "GOON", 4) != 0 || header->version != PACK_VERSION) return false;
  const size_t entryCount = header->backgroundCount + header->spriteCount;
  return sizeof(PackHeader) + entryCount * sizeof(PackEntry) <= packCapacity;
}

// Position d'un nom dans une partie de la table, ou -1.
static int findEntry(const PackEntry *entries, int count, const char *name) {
  for (int i = 0; i < count; i++) {
    if (strncmp(entries[i].name, name, sizeof(entries[i].name)) == 0) return i;
  }
  return -1;
}

// ---- Images -----------------------------------------------------------------

// Taille d'une image décompressée. RGB565A8 ajoute un octet de transparence par pixel.
static size_t pixelBytes(const PackEntry &entry) {
  const size_t bytesPerPixel = entry.colorFormat == LV_COLOR_FORMAT_RGB565A8 ? 3 : 2;
  return entry.width * entry.height * bytesPerPixel;
}

static void describeImage(lv_image_dsc_t &image, int width, int height, int colorFormat,
                          const uint8_t *pixels, size_t bytes) {
  image.header.magic = LV_IMAGE_HEADER_MAGIC;
  image.header.cf = colorFormat;
  image.header.w = width;
  image.header.h = height;
  image.header.stride = width * sizeof(uint16_t);
  image.data_size = bytes;
  image.data = pixels;
}

// Vrai si l'image a été décompressée en entier et sans erreur.
static bool decompress(const PackEntry &entry, uint8_t *pixels, size_t bytes) {
  if (entry.offset > packCapacity || entry.size > packCapacity - entry.offset) return false;
  static tinfl_decompressor decompressor;   // ~11 Ko : trop gros pour la pile
  tinfl_init(&decompressor);
  size_t inBytes = entry.size;
  size_t outBytes = bytes;
  const tinfl_status status =
      tinfl_decompress(&decompressor, pack + entry.offset, &inBytes, pixels, pixels, &outBytes,
                       TINFL_FLAG_PARSE_ZLIB_HEADER | TINFL_FLAG_USING_NON_WRAPPING_OUTPUT_BUF);
  return status == TINFL_STATUS_DONE && outBytes == bytes;
}

// ---- Ouverture --------------------------------------------------------------

static bool mapPack() {
  const esp_partition_t *partition =
      esp_partition_find_first(ESP_PARTITION_TYPE_DATA, ESP_PARTITION_SUBTYPE_DATA_FAT, "ffat");
  if (!partition) {
    Serial.println("IMAGES erreur : partition ffat absente, voir le menu Outils");
    return false;
  }
  esp_partition_mmap_handle_t handle;   // jamais libéré : le pack sert pendant tout le jeu
  const esp_err_t error = esp_partition_mmap(partition, 0, partition->size, ESP_PARTITION_MMAP_DATA,
                                             (const void **)&pack, &handle);
  if (error != ESP_OK) {
    Serial.printf("IMAGES erreur : mmap %s\n", esp_err_to_name(error));
    return false;
  }
  packCapacity = partition->size;
  if (!isPackValid()) {
    Serial.println("IMAGES erreur : pack absent ou invalide, voir tools/README.md");
    return false;
  }
  return true;
}

static void createMissingSprite() {
  static const int SIZE = 32;
  static uint16_t pixels[SIZE * SIZE];
  for (uint16_t &pixel : pixels) pixel = 0xF81F;   // magenta
  describeImage(missingSprite, SIZE, SIZE, LV_COLOR_FORMAT_RGB565, (const uint8_t *)pixels, sizeof(pixels));
}

void openImagePack() {
  createMissingSprite();
  backgroundPixels = (uint8_t *)heap_caps_malloc(BACKGROUND_BYTES, MALLOC_CAP_SPIRAM);
  if (!backgroundPixels) {
    Serial.println("IMAGES erreur : PSRAM insuffisante");
    return;
  }
  describeImage(backgroundImage, 800, 480, LV_COLOR_FORMAT_RGB565, backgroundPixels, BACKGROUND_BYTES);
  if (!mapPack()) {
    pack = nullptr;
    return;
  }
  sprites = (lv_image_dsc_t *)calloc(packHeader()->spriteCount, sizeof(lv_image_dsc_t));
  if (!sprites) {
    Serial.println("IMAGES erreur : memoire insuffisante");
    pack = nullptr;
  }
}

// ---- Fonds ------------------------------------------------------------------

bool loadImage(const char *name) {
  if (!pack) return false;
  const uint32_t start = millis();
  const int index = findEntry(backgroundEntries(), packHeader()->backgroundCount, name);
  if (index < 0) {
    Serial.printf("IMAGE %s erreur : absente du pack\n", name);
    return false;
  }
  if (!decompress(backgroundEntries()[index], backgroundPixels, BACKGROUND_BYTES)) {
    Serial.printf("IMAGE %s erreur : donnees abimees\n", name);
    return false;
  }
  Serial.printf("IMAGE %s %lu ms\n", name, (unsigned long)(millis() - start));
  return true;
}

// ---- Sprites ----------------------------------------------------------------

static unsigned freePsram() { return heap_caps_get_free_size(MALLOC_CAP_SPIRAM); }

// En cas d'échec, l'image devient le carré de remplacement.
static void loadSprite(const PackEntry &entry, lv_image_dsc_t &image) {
  image = missingSprite;
  const size_t bytes = pixelBytes(entry);
  uint8_t *pixels = (uint8_t *)heap_caps_malloc(bytes, MALLOC_CAP_SPIRAM);
  if (!pixels) {
    Serial.printf("SPRITE %s erreur : PSRAM insuffisante, %u octets demandes, %u libres\n", entry.name,
                  (unsigned)bytes, freePsram());
    return;
  }
  if (!decompress(entry, pixels, bytes)) {
    Serial.printf("SPRITE %s erreur : donnees abimees\n", entry.name);
    heap_caps_free(pixels);
    return;
  }
  describeImage(image, entry.width, entry.height, entry.colorFormat, pixels, bytes);
  spriteBytes += bytes;
}

const lv_image_dsc_t *sprite(const char *name) {
  const int index = pack ? findEntry(spriteEntries(), packHeader()->spriteCount, name) : -1;
  if (index < 0) {
    Serial.printf("SPRITE %s erreur : absent du pack\n", name);
    return &missingSprite;
  }
  if (!sprites[index].data) loadSprite(spriteEntries()[index], sprites[index]);
  return &sprites[index];
}

void preloadSprites(std::initializer_list<const char *> names) {
  for (const char *name : names) sprite(name);
}

void freeSprites() {
  if (!pack) return;
  Serial.printf("SPRITES %u octets, PSRAM libre %u\n", (unsigned)spriteBytes, freePsram());
  for (int i = 0; i < packHeader()->spriteCount; i++) {
    if (sprites[i].data != missingSprite.data) heap_caps_free((void *)sprites[i].data);
    sprites[i].data = nullptr;
  }
  spriteBytes = 0;
}
