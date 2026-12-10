// Épreuve d'un gardien. Chaque épreuve remplit une structure Trial ; trial.cpp gère ce qui est
// commun : consigne, calibration du micro, décompte, chrono, réplique d'échec.
#pragma once

#include <lvgl.h>
#include <initializer_list>
#include "dialogue.h"
#include "gestures.h"
#include "hint.h"

// Winning : l'épreuve est gagnée mais montre encore une animation, le chrono ne compte plus.
enum class TrialStatus { Playing, Winning, Won, Lost };

struct Trial {
  const char *name;         // trace série
  const char *background;   // image de fond, dans le pack
  const char *goal;         // fiche « Comment jouer », voir guide.h
  const char *gesture;
  Hint hint;                // dessin du geste
  const char *warning;
  Line failure;             // réplique du gardien en cas d'échec
  uint32_t durationMs;      // chrono ; 0 = sans limite
  bool timeoutWins;         // chrono à 0 : victoire au lieu d'un échec

  // Crée les objets de l'épreuve dans un parent vide et la remet à son état de départ.
  // Rappelée à chaque essai : les pointeurs LVGL d'avant ne sont plus valables.
  void (*show)(lv_obj_t *parent);
  // Début du jeu, après le décompte.
  void (*start)(uint32_t now);
  // Reçoit chaque échantillon du contrôleur pendant le jeu.
  void (*feed)(const gestures::ControllerSample &sample, uint32_t now);
  // Appelée à chaque tour de loop() pendant le jeu.
  TrialStatus (*update)(uint32_t now);
};

// Une ligne par épreuve, définie dans son fichier.
extern const Trial NAILS_TRIAL;
extern const Trial SWEEP_TRIAL;
extern const Trial BALLOON_TRIAL;
extern const Trial COW_TRIAL;
extern const Trial LAMP_TRIAL;
extern const Trial FLOWER_TRIAL;
extern const Trial BOSS_TRIAL;
extern const Trial CHAMPAGNE_TRIAL;

// Retard entre ce que le joueur voit et son geste reçu : affichage, capteur et radio. Un coup est
// jugé sur ce qui était affiché quand le joueur a frappé.
const uint32_t INPUT_LATENCY_MS = 70;

// ---- Services fournis aux épreuves -------------------------------------------
// Bandeau du haut (y 0 à 60) : réservé à ces deux services et au chrono.

// Texte d'avancement, en haut à gauche (« Clou 2/3 »).
void setTrialStatus(const char *text);

// Petit mot affiché une seconde environ (« RATÉ ! »), dans une boîte centrée à y = 70.
void showTrialMessage(const char *text, uint32_t color);

// Retire du temps au chrono, pour punir une erreur pendant le jeu.
void loseTrialTime(uint32_t ms);

// Son au-dessus duquel le joueur souffle, d'après l'étalonnage du micro.
int32_t blowThreshold();

// ---- Sprites -----------------------------------------------------------------

// Image d'un sprite du pack ; jamais nullptr (carré de remplacement si le nom est inconnu).
// Elle est chargée à la première demande, puis gardée jusqu'au prochain écran.
const lv_image_dsc_t *sprite(const char *name);

// Charge d'avance les sprites qui apparaîtront en cours de jeu : un chargement fait une saccade.
void preloadSprites(std::initializer_list<const char *> names);

// Ajoute un sprite, coin haut gauche en (x, y).
lv_obj_t *createSprite(lv_obj_t *parent, const char *name, int x, int y);
