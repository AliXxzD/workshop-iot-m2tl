#include "dialogue.h"

#include <string.h>
#include "effects.h"
#include "trial.h"   // sprite(), createSprite()
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const int SCREEN_MARGIN = 8;
static const int BORDER = 4;          // bord de createComicBox()
static const int HINT_OVERLAP = 24;   // partie de la pastille Start posée sur la boîte
static const int POP_HEIGHT = 24;
static const uint32_t POP_MS = 180;

// Réplique
static const int BOX_X = 116;
static const int BOX_Y = 24;          // sous le haut de l'onglet
static const int BOX_W = 664;
static const int BOX_MIN_H = 88;
static const int TEXT_X = 22;
static const int TEXT_Y = 27;         // sous l'onglet
static const int TEXT_W = BOX_W - 2 * BORDER - 2 * TEXT_X;
static const int TEXT_BOTTOM = 18;    // la pastille Start ne cache pas la dernière ligne
static const int FACE_X = 12;
static const uint32_t LETTER_MS = 33;

// Récitatif
static const int CAPTION_TEXT_W = 690;
static const int CAPTION_BAR_W = 12;
static const int CAPTION_PADDING = 16;

// Cri
static const int SMALL_SHOUT_TEXT_W = 200;

// ---- Morceaux communs --------------------------------------------------------

static lv_point_t measure(const char *text, const lv_font_t *font, int maxWidth) {
  lv_point_t size;
  lv_text_get_size(&size, text, font, 0, 0, maxWidth, LV_TEXT_FLAG_NONE);
  return size;
}

// Zone de toute la largeur de l'écran, qui arrive avec un petit rebond.
static lv_obj_t *createZone(lv_obj_t *parent, BoxPlace place, int height) {
  const bool isTop = place == BoxPlace::Top;
  lv_obj_t *zone = createLayer(parent);
  lv_obj_set_pos(zone, 0, isTop ? SCREEN_MARGIN : 480 - SCREEN_MARGIN - height);
  lv_obj_set_height(zone, height);
  dropIn(zone, isTop ? POP_HEIGHT : -POP_HEIGHT, POP_MS);
  return zone;
}

static lv_obj_t *createText(lv_obj_t *box, const char *text, int x, int y) {
  lv_obj_t *label = createLabel(box, text, FONT_TEXT, COLOR_BLACK);
  lv_obj_set_style_text_align(label, LV_TEXT_ALIGN_LEFT, 0);
  lv_obj_align(label, LV_ALIGN_TOP_LEFT, x, y);
  return label;
}

// ---- Texte lettre par lettre -------------------------------------------------

static char typedText[256];   // réplique entière
static lv_obj_t *typedLabel = nullptr;

static bool startsLetter(char byte) { return (byte & 0xC0) != 0x80; }   // faux : suite d'une lettre accentuée

static void showLetters(void *label, int32_t bytes) {
  while (!startsLetter(typedText[bytes])) bytes++;
  lv_label_set_text_fmt((lv_obj_t *)label, "%.*s", (int)bytes, typedText);
}

// Fixe les retours à la ligne : un mot en train de s'écrire ne saute pas à la ligne suivante.
static void fixLineBreaks(lv_obj_t *label) {
  lv_obj_update_layout(label);
  uint32_t letter = 0;
  for (char *c = typedText; *c; c++) {
    if (!startsLetter(*c)) continue;
    lv_point_t here, next;
    lv_label_get_letter_pos(label, letter, &here);
    lv_label_get_letter_pos(label, letter + 1, &next);
    if (*c == ' ' && next.y > here.y) *c = '\n';
    letter++;
  }
}

static void typeText(lv_obj_t *label, const char *text) {
  typedLabel = label;
  strlcpy(typedText, text, sizeof(typedText));
  fixLineBreaks(label);
  const int length = strlen(typedText);
  animate(label, showLetters, 0, length, length * LETTER_MS);
}

bool finishLine() {
  // L'animation disparaît avec son texte : typedLabel n'est utilisé que s'il existe encore.
  if (!typedLabel || !lv_anim_get(typedLabel, showLetters)) return false;
  lv_anim_delete(typedLabel, showLetters);
  showLetters(typedLabel, strlen(typedText));
  return true;
}

// ---- Réplique ----------------------------------------------------------------

static void createNameTab(lv_obj_t *zone, const Speaker &speaker) {
  const int width = measure(speaker.name, FONT_BOLD, LV_COORD_MAX).x + 36;
  lv_obj_t *tab = createBox(zone, BOX_X + 16, 0, width, 44, speaker.color, BORDER);
  lv_obj_set_style_radius(tab, 12, 0);
  createLabel(tab, speaker.name, FONT_BOLD, COLOR_WHITE);
}

// Médaillon et pointe de la bulle, à mi-hauteur de la boîte.
static void createFace(lv_obj_t *zone, const char *face, int middleY) {
  const lv_image_dsc_t *tail = sprite("bubble_tail");
  createSprite(zone, "bubble_tail", BOX_X + BORDER - tail->header.w, middleY - tail->header.h / 2);
  createSprite(zone, face, FACE_X, middleY - sprite(face)->header.h / 2);
}

static void showDialogue(lv_obj_t *parent, const Line &line, BoxPlace place) {
  const int textHeight = measure(line.text, FONT_TEXT, TEXT_W).y;
  const int boxHeight = LV_MAX(BOX_MIN_H, TEXT_Y + textHeight + TEXT_BOTTOM + 2 * BORDER);
  const int hintY = BOX_Y + boxHeight - HINT_OVERLAP;

  lv_obj_t *zone = createZone(parent, place, hintY + START_HINT_H);
  lv_obj_t *box = createComicBox(zone, BOX_X, BOX_Y, BOX_W, boxHeight, COLOR_CREAM, 18);
  createFace(zone, line.speaker->face, BOX_Y + boxHeight / 2);
  createNameTab(zone, *line.speaker);
  lv_obj_t *text = createText(box, line.text, TEXT_X, TEXT_Y);
  lv_obj_set_width(text, TEXT_W);
  typeText(text, line.text);
  createStartHint(zone, hintY);
}

// ---- Récitatif ---------------------------------------------------------------

static void showCaption(lv_obj_t *parent, const char *text, BoxPlace place) {
  const lv_point_t size = measure(text, FONT_TEXT, CAPTION_TEXT_W);
  const int width = size.x + CAPTION_BAR_W + 2 * CAPTION_PADDING + 2 * BORDER;
  const int height = size.y + 2 * CAPTION_PADDING + 2 * BORDER;
  const int x = (800 - width) / 2;
  const int hintY = height - HINT_OVERLAP / 2;

  lv_obj_t *zone = createZone(parent, place, hintY + START_HINT_H);
  lv_obj_t *box = createComicBox(zone, x, 0, width, height, COLOR_YELLOW, 0);
  createBox(box, 0, 0, CAPTION_BAR_W, lv_pct(100), COLOR_ORANGE, 0);
  lv_obj_t *label = createText(box, text, CAPTION_BAR_W + CAPTION_PADDING, CAPTION_PADDING);
  lv_obj_set_width(label, size.x);
  createStartHint(zone, hintY, x + width - START_HINT_W);
}

// ---- Cri ---------------------------------------------------------------------

static void showShout(lv_obj_t *parent, const char *text, BoxPlace place) {
  const bool isSmall = measure(text, FONT_TITLE, LV_COORD_MAX).x <= SMALL_SHOUT_TEXT_W;
  const char *name = isSmall ? "shout_small" : "shout_large";
  const lv_image_header_t &size = sprite(name)->header;

  lv_obj_t *zone = createZone(parent, place, size.h);
  lv_obj_t *burst = createSprite(zone, name, (800 - size.w) / 2, 0);
  createLabel(burst, text, FONT_TITLE, COLOR_RED);
  createStartHint(zone, size.h - START_HINT_H);
}

void showLine(lv_obj_t *parent, const Line &line, BoxPlace place) {
  switch (line.kind) {
    case LineKind::Dialogue:  showDialogue(parent, line, place); break;
    case LineKind::Narration: showCaption(parent, line.text, place); break;
    case LineKind::Shout:     showShout(parent, line.text, place); break;
  }
}
