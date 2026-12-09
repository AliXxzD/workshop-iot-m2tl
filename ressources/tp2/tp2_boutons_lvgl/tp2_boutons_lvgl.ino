// TP 2 : afficher des boutons, un interrupteur et un curseur avec LVGL 9
// Waveshare ESP32-S3-Touch-LCD-7 (800x480).
//
// Avant de compiler :
//   1. Installer la bibliothèque "lvgl" (version 9.x) par le Gestionnaire de bibliothèques.
//   2. Copier le fichier lv_conf.h fourni dans Documents/Arduino/libraries/
//      (à côté du dossier lvgl, pas dedans).
//   3. Mêmes réglages de carte que le TP 1 (PSRAM : OPI PSRAM, Flash 16MB...).

#include <Wire.h>
#include <lvgl.h>
#include "esp_lcd_panel_ops.h"
#include "esp_lcd_panel_rgb.h"
#include "esp_heap_caps.h"

#define W 800
#define H 480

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

// LVGL prépare l'image par bandes ; on copie chaque bande dans l'écran.
static void flush_cb(lv_display_t *disp, const lv_area_t *area, uint8_t *pixels) {
  esp_lcd_panel_draw_bitmap(panel, area->x1, area->y1, area->x2 + 1, area->y2 + 1, pixels);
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

// ---- L'interface : widgets et événements -------------------------------------
static lv_obj_t *count_label, *slider_label;
static int count = 0;

static void on_button(lv_event_t *e) {
  count++;
  lv_label_set_text_fmt(count_label, "Appuis : %d", count);
}

static void on_switch(lv_event_t *e) {
  lv_obj_t *sw = lv_event_get_target_obj(e);
  bool on = lv_obj_has_state(sw, LV_STATE_CHECKED);
  lv_obj_set_style_bg_color(lv_screen_active(),
                            on ? lv_color_hex(0x1c2430) : lv_color_hex(0xf2f4f8), 0);
}

static void on_slider(lv_event_t *e) {
  lv_obj_t *s = lv_event_get_target_obj(e);
  lv_label_set_text_fmt(slider_label, "Curseur : %d", (int)lv_slider_get_value(s));
}

static void build_ui() {
  lv_obj_t *scr = lv_screen_active();
  lv_obj_set_style_bg_color(scr, lv_color_hex(0xf2f4f8), 0);

  lv_obj_t *title = lv_label_create(scr);
  lv_label_set_text(title, "Hello LVGL !");
  lv_obj_set_style_text_font(title, &lv_font_montserrat_28, 0);
  lv_obj_align(title, LV_ALIGN_TOP_MID, 0, 20);

  // Bouton
  lv_obj_t *btn = lv_button_create(scr);
  lv_obj_set_size(btn, 220, 80);
  lv_obj_align(btn, LV_ALIGN_TOP_LEFT, 60, 100);
  lv_obj_add_event_cb(btn, on_button, LV_EVENT_CLICKED, NULL);
  lv_obj_t *btn_label = lv_label_create(btn);
  lv_label_set_text(btn_label, "Appuyez ici");
  lv_obj_set_style_text_font(btn_label, &lv_font_montserrat_20, 0);
  lv_obj_center(btn_label);

  count_label = lv_label_create(scr);
  lv_label_set_text(count_label, "Appuis : 0");
  lv_obj_set_style_text_font(count_label, &lv_font_montserrat_20, 0);
  lv_obj_align_to(count_label, btn, LV_ALIGN_OUT_RIGHT_MID, 30, 0);

  // Interrupteur : change la couleur du fond
  lv_obj_t *sw = lv_switch_create(scr);
  lv_obj_set_size(sw, 110, 56);
  lv_obj_align(sw, LV_ALIGN_TOP_LEFT, 60, 230);
  lv_obj_add_event_cb(sw, on_switch, LV_EVENT_VALUE_CHANGED, NULL);
  lv_obj_t *sw_label = lv_label_create(scr);
  lv_label_set_text(sw_label, "Fond sombre");
  lv_obj_set_style_text_font(sw_label, &lv_font_montserrat_20, 0);
  lv_obj_align_to(sw_label, sw, LV_ALIGN_OUT_RIGHT_MID, 30, 0);

  // Curseur
  lv_obj_t *slider = lv_slider_create(scr);
  lv_obj_set_size(slider, 500, 24);
  lv_obj_align(slider, LV_ALIGN_TOP_LEFT, 60, 360);
  lv_obj_add_event_cb(slider, on_slider, LV_EVENT_VALUE_CHANGED, NULL);
  slider_label = lv_label_create(scr);
  lv_label_set_text(slider_label, "Curseur : 0");
  lv_obj_set_style_text_font(slider_label, &lv_font_montserrat_20, 0);
  lv_obj_align_to(slider_label, slider, LV_ALIGN_OUT_TOP_LEFT, 0, -12);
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

  // Deux tampons de 40 lignes dans la RAM interne (rapide) : LVGL dessine bande par bande
  const size_t lines = 40, bytes = W * lines * sizeof(uint16_t);
  void *buf1 = heap_caps_malloc(bytes, MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
  void *buf2 = heap_caps_malloc(bytes, MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
  if (!buf1 || !buf2) {
    Serial.println("Memoire insuffisante pour les tampons LVGL");
    while (true) delay(1000);
  }
  lv_display_t *disp = lv_display_create(W, H);
  lv_display_set_flush_cb(disp, flush_cb);
  lv_display_set_buffers(disp, buf1, buf2, bytes, LV_DISPLAY_RENDER_MODE_PARTIAL);

  lv_indev_t *indev = lv_indev_create();
  lv_indev_set_type(indev, LV_INDEV_TYPE_POINTER);
  lv_indev_set_read_cb(indev, touch_cb);

  build_ui();
  lv_timer_handler();                    // premier dessin avant d'allumer
  exio_set(EXIO_BACKLIGHT, true);
}

void loop() {
  lv_timer_handler();                    // traite les événements et redessine
  delay(5);
}
