#include "comic.h"

static const Speaker MONK = {"Moine", 0x6B3FA0};
static const Speaker GOON = {"Goon", 0xB06A00};
static const Speaker WHISPERING_GOON = {"Goon (à voix basse)", 0xB06A00};
static const Speaker KEVIN = {"Kevin", 0xD0480A};
static const Speaker ASSASSIN = {"Assassin", 0x3A3A4A};

struct Panel {
  const char *image;
  BoxPlace boxPlace;
  int lineCount;
  Line lines[3];
};

static const Panel PANELS[COMIC_PANEL_COUNT] = {
  {"comic_1", BoxPlace::Top, 2, {
    dialogue(MONK, "Kevin est le Goon élu. Il surpassera son maître !"),
    dialogue(GOON, "Sur mon trône ?!"),
  }},
  {"comic_2", BoxPlace::Top, 2, {
    narration("Une seule règle : tenir jusqu'au bouquet final."),
    dialogue(WHISPERING_GOON, "Une petite coupe... pour l'élu."),
  }},
  {"comic_3", BoxPlace::Top, 2, {
    shout("BOUM !"),
    dialogue(GOON, "Un Goon qui part trop tôt n'est pas un Goon. Banni !"),
  }},
  {"comic_4", BoxPlace::Top, 2, {
    narration("Kevin crut avoir échoué seul. Vingt ans de honte et de saké."),
    narration("Mais ce soir, la comète revient... et Maître Goon n'aime pas les prophéties inachevées."),
  }},
  {"comic_5", BoxPlace::Top, 2, {
    dialogue(KEVIN, "*hic*... Tiens, ma gourde."),
    dialogue(ASSASSIN, "AÏÏÏE !"),
  }},
  {"comic_6", BoxPlace::Top, 2, {
    dialogue(ASSASSIN, "Goon... la mèche... c'était lui... Il se sacre Goon King cette nuit..."),
    dialogue(KEVIN, "Ce n'était pas un accident."),
  }},
  {"comic_7", BoxPlace::Bottom, 3, {
    dialogue(GOON, "Tu veux mon trône ? Passe mes cinq gardiens."),
    dialogue(KEVIN, "La dernière fois, je suis parti trop tôt. Cette fois, je tiens jusqu'au bout."),
    shout("APPUIE POUR COMMENCER"),
  }},
};

const char *comicImage(int panel) { return PANELS[panel].image; }

int comicLineCount(int panel) { return PANELS[panel].lineCount; }

const Line &comicLine(int panel, int index) { return PANELS[panel].lines[index]; }

BoxPlace comicBoxPlace(int panel) { return PANELS[panel].boxPlace; }
