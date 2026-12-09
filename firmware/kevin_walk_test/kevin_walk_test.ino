// Banc de test : marche de Kevin sur Waveshare ESP32-S3-Touch-LCD-7-U (800x480).
//
// Avant de compiler dans Arduino IDE 2 :
//   1. Installer le core « esp32 by Espressif Systems » 3.x et LVGL 9.5.0.
//   2. Comme pour le TP 2, copier son lv_conf.h dans Documents/Arduino/libraries/
//      (à côté du dossier lvgl, pas dedans).
//   3. Depuis la racine du dépôt, lancer : python -I tools/make_lvgl_assets.py
//      avec l'environnement Python de tools/README.md.
//   4. Outils : ESP32S3 Dev Module, OPI PSRAM, Flash 16MB, QIO 80MHz,
//      partition « 16M Flash (3MB APP/9.9MB FATFS) », USB CDC On Boot Disabled.
// Brancher sur UART1 : le port série affiche les FPS par paliers de 1, 3, 5 et 10 sprites
// (5 secondes chacun, en boucle).
// Les FPS comptent les rafraîchissements dessinés ; période LVGL forcée à 10 ms (100 FPS max).

#include <Wire.h>
#include <lvgl.h>
#include "esp_lcd_panel_ops.h"
#include "esp_lcd_panel_rgb.h"
#include "esp_heap_caps.h"

#define W 800
#define H 480

// Variantes de mesure, réglables à la compilation (-D)
#ifndef RENDER_LINES
#define RENDER_LINES 40        // hauteur des deux tampons de dessin LVGL
#endif
#ifndef SOLID_BACKGROUND
#define SOLID_BACKGROUND 0     // 1 : fond uni au lieu de l'image du temple
#endif
#ifndef BACKGROUND_IN_PSRAM
#define BACKGROUND_IN_PSRAM 1  // 1 : fond recopié de la flash vers la PSRAM au démarrage (+15 % de FPS)
#endif

// ---- Matériel (identique au TP 1) -------------------------------------------
#define PIN_SDA 8
#define PIN_SCL 9
#define PIN_TOUCH_INT 4
#define CH422G_MODE 0x24
#define CH422G_OUT  0x38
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
  cfg.data_width = 16;
  cfg.bits_per_pixel = 16;
  cfg.num_fbs = 1;
  cfg.bounce_buffer_size_px = W * 10;
  cfg.flags.fb_in_psram = 1;
  cfg.hsync_gpio_num = 46;
  cfg.vsync_gpio_num = 3;
  cfg.de_gpio_num = 5;
  cfg.pclk_gpio_num = 7;
  cfg.disp_gpio_num = -1;
  const int pins[16] = {14, 38, 18, 17, 10, 39, 0, 45, 48, 47, 21, 1, 2, 42, 41, 40};
  for (int i = 0; i < 16; i++) cfg.data_gpio_nums[i] = pins[i];
  ESP_ERROR_CHECK(esp_lcd_new_rgb_panel(&cfg, &panel));
  ESP_ERROR_CHECK(esp_lcd_panel_reset(panel));
  ESP_ERROR_CHECK(esp_lcd_panel_init(panel));
}

static void touch_init() {
  pinMode(PIN_TOUCH_INT, OUTPUT);
  digitalWrite(PIN_TOUCH_INT, LOW);   // INT basse pendant le reset : adresse 0x5D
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
  Serial.printf("GT911 : %s\n", touch_addr ? "trouve" : "INTROUVABLE");
}

// ---- Pont entre le matériel et LVGL -----------------------------------------

static uint32_t drawn_frames = 0;

// LVGL prépare l'image par bandes ; on copie chaque bande dans l'écran.
static void flush_cb(lv_display_t *disp, const lv_area_t *area, uint8_t *pixels) {
  esp_lcd_panel_draw_bitmap(panel, area->x1, area->y1, area->x2 + 1, area->y2 + 1, pixels);
  if (lv_display_flush_is_last(disp)) drawn_frames++;
  lv_display_flush_ready(disp);
}

// LVGL demande régulièrement : "un doigt est-il posé, et où ?"
static void touch_cb(lv_indev_t *indev, lv_indev_data_t *data) {
  static bool pressed = false;
  static int x = 0, y = 0;
  if (touch_addr) {
    Wire.beginTransmission(touch_addr);
    Wire.write(0x81); Wire.write(0x4E);
    Wire.endTransmission(false);
    Wire.requestFrom(touch_addr, (uint8_t)1);
    uint8_t status = Wire.read();
    if (status & 0x80) {                           // nouvelle donnée disponible
      pressed = (status & 0x0F) > 0;
      if (pressed) {
        uint8_t p[4];
        Wire.beginTransmission(touch_addr);
        Wire.write(0x81); Wire.write(0x50);
        Wire.endTransmission(false);
        Wire.requestFrom(touch_addr, (uint8_t)4);
        for (auto &b : p) b = Wire.read();
        x = p[0] | (p[1] << 8);
        y = p[2] | (p[3] << 8);
      }
      Wire.beginTransmission(touch_addr);          // acquitter
      Wire.write(0x81); Wire.write(0x4E); Wire.write(0);
      Wire.endTransmission();
    }
  }
  data->state = pressed ? LV_INDEV_STATE_PRESSED : LV_INDEV_STATE_RELEASED;
  data->point.x = x;
  data->point.y = y;
}

static uint32_t tick_cb() { return millis(); }

// ---- Banc de test -----------------------------------------------------------
extern "C" {
  LV_IMAGE_DECLARE(temple_background);
  LV_IMAGE_DECLARE(kevin_walk_right_1);
  LV_IMAGE_DECLARE(kevin_walk_right_2);
  LV_IMAGE_DECLARE(kevin_walk_right_3);
  LV_IMAGE_DECLARE(kevin_walk_right_4);
  LV_IMAGE_DECLARE(kevin_walk_right_5);
  LV_IMAGE_DECLARE(kevin_walk_right_6);
  LV_IMAGE_DECLARE(kevin_walk_right_7);
  LV_IMAGE_DECLARE(kevin_walk_right_8);
  LV_IMAGE_DECLARE(kevin_walk_left_1);
  LV_IMAGE_DECLARE(kevin_walk_left_2);
  LV_IMAGE_DECLARE(kevin_walk_left_3);
  LV_IMAGE_DECLARE(kevin_walk_left_4);
  LV_IMAGE_DECLARE(kevin_walk_left_5);
  LV_IMAGE_DECLARE(kevin_walk_left_6);
  LV_IMAGE_DECLARE(kevin_walk_left_7);
  LV_IMAGE_DECLARE(kevin_walk_left_8);
}

static const void *walk_right[] = {
  &kevin_walk_right_1, &kevin_walk_right_2, &kevin_walk_right_3, &kevin_walk_right_4,
  &kevin_walk_right_5, &kevin_walk_right_6, &kevin_walk_right_7, &kevin_walk_right_8
};
static const void *walk_left[] = {
  &kevin_walk_left_1, &kevin_walk_left_2, &kevin_walk_left_3, &kevin_walk_left_4,
  &kevin_walk_left_5, &kevin_walk_left_6, &kevin_walk_left_7, &kevin_walk_left_8
};

static const int max_sprites = 10;
static const int walk_frames = 8;
static const int walk_cycle_ms = 800;
static const int walk_speed = 120;
static lv_obj_t *sprites[max_sprites];
static bool facing_left[max_sprites];
static lv_obj_t *fps_label;
static int sprite_count = 1;
static uint32_t walk_start;
static uint32_t sample_start;

static void move_sprites(lv_timer_t *) {
  const int edge = W - kevin_walk_right_1.header.w;
  const uint32_t elapsed = millis() - walk_start;
  const uint32_t distance = (uint64_t)elapsed * walk_speed / 1000;
  for (int i = 0; i < sprite_count; i++) {
    const int phase = (distance + i * 70) % (2 * edge);
    const bool left = phase >= edge;
    if (left != facing_left[i]) {
      lv_obj_t *sprite = sprites[i];
      const void **frames = left ? walk_left : walk_right;
      lv_animimg_set_src(sprite, frames, walk_frames);
      // Retourner la pose en cours sans relancer le cycle.
      const lv_anim_t *anim = lv_anim_get(sprite, NULL);
      if (anim) {
        const int frame = anim->current_value < walk_frames ? anim->current_value : walk_frames - 1;
        lv_image_set_src(sprite, frames[frame]);
      }
      facing_left[i] = left;
    }
    const int x = left ? 2 * edge - phase : phase;
    lv_obj_set_pos(sprites[i], x, H - kevin_walk_right_1.header.h - i * 24);
  }
}

static void add_sprite(lv_obj_t *screen, int index) {
  lv_obj_t *sprite = lv_animimg_create(screen);
  sprites[index] = sprite;
  facing_left[index] = false;
  lv_animimg_set_src(sprite, walk_right, walk_frames);
  lv_animimg_set_duration(sprite, walk_cycle_ms);
  lv_animimg_set_repeat_count(sprite, LV_ANIM_REPEAT_INFINITE);
  lv_animimg_get_anim(sprite)->act_time = index * walk_cycle_ms / max_sprites;
  lv_animimg_start(sprite);
}

static void reset_fps() {
  drawn_frames = 0;
  sample_start = millis();
  lv_label_set_text_fmt(fps_label, "FPS : -- | Sprites : %d", sprite_count);
}

// Paliers de mesure : 1, 3, 5 puis 10 sprites, puis retour à 1.
static const int steps[] = {1, 3, 5, max_sprites};
static const int step_count = sizeof(steps) / sizeof(steps[0]);
static int step = 0;

static void next_step() {
  step = (step + 1) % step_count;
  const int next = steps[step];
  for (int i = sprite_count; i < next; i++) add_sprite(lv_screen_active(), i);
  for (int i = next; i < sprite_count; i++) lv_obj_delete(sprites[i]);
  sprite_count = next;
  move_sprites(NULL);
  reset_fps();
}

static void build_ui() {
  lv_obj_t *screen = lv_screen_active();
#if SOLID_BACKGROUND
  lv_obj_set_style_bg_color(screen, lv_color_hex(0x203040), 0);
#elif BACKGROUND_IN_PSRAM
  static lv_image_dsc_t background_psram = temple_background;
  uint8_t *pixels = (uint8_t *)heap_caps_malloc(temple_background.data_size, MALLOC_CAP_SPIRAM);
  if (!pixels) {
    Serial.println("PSRAM insuffisante pour le fond");
    while (true) delay(1000);
  }
  memcpy(pixels, temple_background.data, temple_background.data_size);
  background_psram.data = pixels;
  lv_obj_t *background = lv_image_create(screen);
  lv_image_set_src(background, &background_psram);
#else
  lv_obj_t *background = lv_image_create(screen);
  lv_image_set_src(background, &temple_background);
#endif

  walk_start = millis();
  add_sprite(screen, 0);
  move_sprites(NULL);
  lv_timer_create(move_sprites, 16, NULL);

  fps_label = lv_label_create(screen);
  lv_obj_set_pos(fps_label, 8, 8);
  lv_obj_set_style_text_color(fps_label, lv_color_hex(0xffffff), 0);
  lv_obj_set_style_bg_color(fps_label, lv_color_hex(0x000000), 0);
  lv_obj_set_style_bg_opa(fps_label, LV_OPA_COVER, 0);
  reset_fps();
}

static void report_fps() {
  const uint32_t now = millis();
  const uint32_t elapsed = now - sample_start;
  if (elapsed < 1000) return;

  const unsigned fps = (drawn_frames * 1000 + elapsed / 2) / elapsed;
  drawn_frames = 0;
  sample_start = now;
  lv_label_set_text_fmt(fps_label, "FPS : %u | Sprites : %d", fps, sprite_count);
  Serial.printf("FPS : %u | Sprites : %d\n", fps, sprite_count);

  // Palier suivant après 5 mesures d'une seconde
  static int samples = 0;
  if (++samples >= 5) {
    samples = 0;
    next_step();
  }
}

void setup() {
  Serial.begin(115200);
  delay(300);
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  i2c_write(CH422G_MODE, 0x01);
  exio_set(EXIO_LCD_RST, false);
  delay(10);
  exio_set(EXIO_LCD_RST, true);
  delay(100);
  lcd_init();
  touch_init();

  lv_init();
  lv_tick_set_cb(tick_cb);

  // Deux tampons de RENDER_LINES lignes dans la RAM interne (rapide) : LVGL dessine bande par bande
  const size_t lines = RENDER_LINES, bytes = W * lines * sizeof(uint16_t);
  void *buf1 = heap_caps_malloc(bytes, MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
  void *buf2 = heap_caps_malloc(bytes, MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
  if (!buf1 || !buf2) {
    Serial.println("Memoire insuffisante pour les tampons LVGL");
    while (true) delay(1000);
  }
  lv_display_t *disp = lv_display_create(W, H);
  lv_display_set_flush_cb(disp, flush_cb);
  lv_display_set_buffers(disp, buf1, buf2, bytes, LV_DISPLAY_RENDER_MODE_PARTIAL);
  // Test : rafraîchir toutes les 10 ms (33 par défaut) pour mesurer la marge au-delà de 30 FPS
  lv_timer_set_period(lv_display_get_refr_timer(disp), 10);

  lv_indev_t *indev = lv_indev_create();
  lv_indev_set_type(indev, LV_INDEV_TYPE_POINTER);
  lv_indev_set_read_cb(indev, touch_cb);

  build_ui();
  lv_timer_handler();                    // premier dessin avant d'allumer
  exio_set(EXIO_BACKLIGHT, true);
}

void loop() {
  lv_timer_handler();                    // traite les événements et redessine
  report_fps();
  delay(1);
}
