#include "comic.h"

#include "ui.h"

struct Speaker {
  const char *name;
  uint32_t color;
};

static const Speaker MONK = {"Moine", 0x6B3FA0};
static const Speaker GOON = {"Goon", 0xB06A00};
static const Speaker WHISPERING_GOON = {"Goon (à voix basse)", 0xB06A00};
static const Speaker KEVIN = {"Kevin", 0xD0480A};
static const Speaker ASSASSIN = {"Assassin", 0x3A3A4A};

enum class LineKind { Dialogue, Narration, Shout };

struct Line {
  LineKind kind;
  const Speaker *speaker;   // nullptr hors dialogue
  const char *text;
};

static constexpr Line dialogue(const Speaker &speaker, const char *text) {
  return {LineKind::Dialogue, &speaker, text};
}
static constexpr Line narration(const char *text) { return {LineKind::Narration, nullptr, text}; }
static constexpr Line shout(const char *text) { return {LineKind::Shout, nullptr, text}; }

struct Panel {
  const char *image;
  int lineCount;
  Line lines[3];
};

static const Panel PANELS[COMIC_PANEL_COUNT] = {
  {"comic_1", 2, {
    dialogue(MONK, "Kevin est le Goon élu. Il surpassera son maître !"),
    dialogue(GOON, "Sur mon trône ?!"),
  }},
  {"comic_2", 2, {
    narration("Une seule règle : tenir jusqu'au bouquet final."),
    dialogue(WHISPERING_GOON, "Une petite coupe... pour l'élu."),
  }},
  {"comic_3", 2, {
    shout("BOUM !"),
    dialogue(GOON, "Un Goon qui part trop tôt n'est pas un Goon. Banni !"),
  }},
  {"comic_4", 2, {
    narration("Kevin crut avoir échoué seul. Vingt ans de honte et de saké."),
    narration("Mais ce soir, la comète revient... et Maître Goon n'aime pas les prophéties inachevées."),
  }},
  {"comic_5", 2, {
    dialogue(KEVIN, "*hic*... Tiens, ma gourde."),
    dialogue(ASSASSIN, "AÏÏÏE !"),
  }},
  {"comic_6", 2, {
    dialogue(ASSASSIN, "Goon... la mèche... c'était lui... Il se sacre Goon King cette nuit..."),
    dialogue(KEVIN, "Ce n'était pas un accident."),
  }},
  {"comic_7", 3, {
    dialogue(GOON, "Tu veux mon trône ? Passe mes cinq gardiens."),
    dialogue(KEVIN, "La dernière fois, je suis parti trop tôt. Cette fois, je tiens jusqu'au bout."),
    shout("APPUIE POUR COMMENCER"),
  }},
};

static const int BOX_W = 760;
static const int TEXT_W = 720;
static const int NAME_H = 34;

const char *comicImage(int panel) { return PANELS[panel].image; }

int comicLineCount(int panel) { return PANELS[panel].lineCount; }

// Boîte de texte en haut de l'écran, aussi haute que son contenu.
static lv_obj_t *createTextBox(lv_obj_t *parent, uint32_t color) {
  lv_obj_t *box = createBox(parent, 20, 12, BOX_W, LV_SIZE_CONTENT, color, 3);
  lv_obj_set_style_pad_hor(box, (BOX_W - TEXT_W) / 2 - 3, 0);
  lv_obj_set_style_pad_ver(box, 8, 0);
  return box;
}

static void showDialogue(lv_obj_t *parent, const Line &line) {
  lv_obj_t *box = createTextBox(parent, COLOR_CREAM);
  lv_obj_t *name = createLabel(box, line.speaker->name, FONT_BOLD, line.speaker->color);
  lv_obj_align(name, LV_ALIGN_TOP_LEFT, 0, 0);
  lv_obj_t *text = createLabel(box, line.text, FONT_TEXT, COLOR_BLACK);
  lv_obj_set_width(text, TEXT_W);
  lv_obj_set_style_text_align(text, LV_TEXT_ALIGN_LEFT, 0);
  lv_obj_align(text, LV_ALIGN_TOP_LEFT, 0, NAME_H);
}

static void showNarration(lv_obj_t *parent, const Line &line) {
  lv_obj_t *box = createTextBox(parent, COLOR_YELLOW);
  lv_obj_t *text = createLabel(box, line.text, FONT_TEXT, COLOR_BLACK);
  lv_obj_set_width(text, TEXT_W);
  lv_obj_align(text, LV_ALIGN_TOP_LEFT, 0, 0);
}

static void showShout(lv_obj_t *parent, const Line &line) {
  lv_obj_t *box = createTextBox(parent, COLOR_CREAM);
  lv_obj_t *text = createLabel(box, line.text, FONT_TITLE, COLOR_RED);
  lv_obj_set_width(text, TEXT_W);
  lv_obj_align(text, LV_ALIGN_TOP_LEFT, 0, 0);
}

void showComicLine(lv_obj_t *parent, int panel, int lineIndex) {
  const Line &line = PANELS[panel].lines[lineIndex];
  lv_obj_clean(parent);
  switch (line.kind) {
    case LineKind::Dialogue:  showDialogue(parent, line); break;
    case LineKind::Narration: showNarration(parent, line); break;
    case LineKind::Shout:     showShout(parent, line); break;
  }
  createStartHint(parent);
}
