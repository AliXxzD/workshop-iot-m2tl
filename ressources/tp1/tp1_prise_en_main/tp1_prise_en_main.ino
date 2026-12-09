// TP 1 : prise en main de la Waveshare ESP32-S3-Touch-LCD-7 (800x480)
//   1. scanner le bus I2C        2. allumer l'écran (barres de couleur)
//   3. lire le tactile et dessiner un carré blanc sous le doigt
//
// Outils : carte "ESP32S3 Dev Module", PSRAM "OPI PSRAM", Flash 16MB,
//          USB CDC On Boot "Disabled", moniteur série à 115200 bauds.
// Aucune bibliothèque externe : seulement le support esp32 d'Espressif (3.x).

#include <Wire.h>
#include "esp_lcd_panel_ops.h"
#include "esp_lcd_panel_rgb.h"

#define W 800
#define H 480

// ---- Brochage (documentation Waveshare) ------------------------------------
#define PIN_SDA 8        // bus I2C partagé : tactile + extenseur CH422G
#define PIN_SCL 9
#define PIN_TOUCH_INT 4

// Extenseur de broches CH422G : une adresse I2C par registre
#define CH422G_MODE 0x24     // 0x01 = les broches EXIO sont des sorties
#define CH422G_OUT  0x38     // état des sorties EXIO0..EXIO7
#define EXIO_TP_RST    (1 << 1)
#define EXIO_BACKLIGHT (1 << 2)
#define EXIO_LCD_RST   (1 << 3)
#define EXIO_SD_CS     (1 << 4)

static esp_lcd_panel_handle_t panel;
static uint8_t exio = EXIO_SD_CS;
static uint8_t touch_addr = 0;

static void i2c_write(uint8_t addr, uint8_t value) {
  Wire.beginTransmission(addr);
  Wire.write(value);
  Wire.endTransmission();
}

static void exio_set(uint8_t mask, bool on) {
  exio = on ? (exio | mask) : (exio & ~mask);
  i2c_write(CH422G_OUT, exio);
}

// ---- Étape 1 : qui répond sur le bus I2C ? ----------------------------------
static void i2c_scan() {
  Serial.println("Scan I2C (attendu : 0x24 et 0x38 = CH422G, 0x5D ou 0x14 = GT911)");
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) Serial.printf("  périphérique à 0x%02X\n", a);
  }
}

// ---- Étape 2 : l'écran RGB --------------------------------------------------
static void lcd_init() {
  esp_lcd_rgb_panel_config_t cfg = {};
  cfg.clk_src = LCD_CLK_SRC_DEFAULT;
  cfg.timings.pclk_hz = 16 * 1000 * 1000;
  cfg.timings.h_res = W;
  cfg.timings.v_res = H;
  cfg.timings.hsync_pulse_width = 4;
  cfg.timings.hsync_back_porch = 8;
  cfg.timings.hsync_front_porch = 8;
  cfg.timings.vsync_pulse_width = 4;
  cfg.timings.vsync_back_porch = 8;
  cfg.timings.vsync_front_porch = 8;
  cfg.timings.flags.pclk_active_neg = 1;
  cfg.data_width = 16;                    // RGB565
  cfg.bits_per_pixel = 16;
  cfg.num_fbs = 1;
  cfg.bounce_buffer_size_px = W * 10;     // tampon relais en RAM interne
  cfg.flags.fb_in_psram = 1;              // l'image (768 Ko) vit dans la PSRAM
  cfg.hsync_gpio_num = 46;
  cfg.vsync_gpio_num = 3;
  cfg.de_gpio_num = 5;
  cfg.pclk_gpio_num = 7;
  cfg.disp_gpio_num = -1;
  // Ordre RGB565 : B3..B7, G2..G7, R3..R7
  const int pins[16] = {14, 38, 18, 17, 10, 39, 0, 45, 48, 47, 21, 1, 2, 42, 41, 40};
  for (int i = 0; i < 16; i++) cfg.data_gpio_nums[i] = pins[i];

  ESP_ERROR_CHECK(esp_lcd_new_rgb_panel(&cfg, &panel));
  ESP_ERROR_CHECK(esp_lcd_panel_reset(panel));
  ESP_ERROR_CHECK(esp_lcd_panel_init(panel));
}

static void color_bars() {
  const uint16_t colors[8] = {0xFFFF, 0xFFE0, 0x07FF, 0x07E0, 0xF81F, 0xF800, 0x001F, 0x0000};
  static uint16_t line[W];
  for (int x = 0; x < W; x++) line[x] = colors[x * 8 / W];
  for (int y = 0; y < H; y++) esp_lcd_panel_draw_bitmap(panel, 0, y, W, y + 1, line);
}

// ---- Étape 3 : le tactile GT911 ---------------------------------------------
static void touch_init() {
  // INT basse pendant le reset : le GT911 choisit l'adresse 0x5D
  pinMode(PIN_TOUCH_INT, OUTPUT);
  digitalWrite(PIN_TOUCH_INT, LOW);
  delay(10);
  exio_set(EXIO_TP_RST, false);
  delay(100);
  exio_set(EXIO_TP_RST, true);
  delay(200);
  pinMode(PIN_TOUCH_INT, INPUT);

  for (uint8_t a : {0x5D, 0x14}) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { touch_addr = a; break; }
  }
  Serial.printf("GT911 : %s\n", touch_addr ? "trouvé" : "INTROUVABLE");
}

// Lit le premier doigt posé. Retourne false s'il n'y en a pas.
static bool touch_read(int &x, int &y) {
  Wire.beginTransmission(touch_addr);
  Wire.write(0x81); Wire.write(0x4E);               // registre d'état 0x814E
  Wire.endTransmission(false);
  Wire.requestFrom(touch_addr, (uint8_t)1);
  uint8_t status = Wire.read();
  if (!(status & 0x80)) return false;               // pas de nouvelle donnée

  bool touched = (status & 0x0F) > 0;
  if (touched) {
    uint8_t p[4];
    Wire.beginTransmission(touch_addr);
    Wire.write(0x81); Wire.write(0x50);             // coordonnées du doigt 1
    Wire.endTransmission(false);
    Wire.requestFrom(touch_addr, (uint8_t)4);
    for (auto &b : p) b = Wire.read();
    x = p[0] | (p[1] << 8);
    y = p[2] | (p[3] << 8);
  }
  Wire.beginTransmission(touch_addr);               // acquitter la lecture
  Wire.write(0x81); Wire.write(0x4E); Wire.write(0);
  Wire.endTransmission();
  return touched;
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  i2c_scan();

  i2c_write(CH422G_MODE, 0x01);          // EXIO en sorties
  exio_set(EXIO_LCD_RST, false);         // reset de l'écran
  delay(10);
  exio_set(EXIO_LCD_RST, true);
  delay(100);

  lcd_init();
  color_bars();
  exio_set(EXIO_BACKLIGHT, true);        // rétroéclairage : après le premier affichage
  touch_init();
}

void loop() {
  static uint16_t square[16 * 16];
  if (!touch_addr) { delay(1000); return; }
  int x, y;
  if (touch_read(x, y)) {
    Serial.printf("toucher : x=%d y=%d\n", x, y);
    for (auto &p : square) p = 0xFFFF;
    int x0 = constrain(x - 8, 0, W - 16), y0 = constrain(y - 8, 0, H - 16);
    esp_lcd_panel_draw_bitmap(panel, x0, y0, x0 + 16, y0 + 16, square);
  }
  delay(10);
}
