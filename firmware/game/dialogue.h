// Boîtes de texte : répliques des personnages, récitatifs et onomatopées.
#pragma once

#include <lvgl.h>

struct Speaker {
  const char *name;
  uint32_t color;
};

inline constexpr Speaker KEVIN = {"Kevin", 0xD0480A};
inline constexpr Speaker CARPENTER = {"Charpentier", 0x8A4B12};
inline constexpr Speaker SWEEP = {"Ramoneur", 0x4A4048};
inline constexpr Speaker CLOWN = {"Clown", 0xC23B22};
inline constexpr Speaker FARMER = {"Fermier", 0x2F6FB0};
inline constexpr Speaker GENIE = {"Génie", 0x7A3FA8};
inline constexpr Speaker GOON = {"Maître Goon", 0xB06A00};

enum class LineKind { Dialogue, Narration, Shout };

struct Line {
  LineKind kind;
  const Speaker *speaker;   // nullptr hors dialogue
  const char *text;
};

constexpr Line dialogue(const Speaker &speaker, const char *text) {
  return {LineKind::Dialogue, &speaker, text};
}
constexpr Line narration(const char *text) { return {LineKind::Narration, nullptr, text}; }
constexpr Line shout(const char *text) { return {LineKind::Shout, nullptr, text}; }

enum class BoxPlace { Top, Bottom };

// Ajoute une boîte de texte et le rappel « Start » par-dessus l'écran.
void showLine(lv_obj_t *parent, const Line &line, BoxPlace place = BoxPlace::Top);
