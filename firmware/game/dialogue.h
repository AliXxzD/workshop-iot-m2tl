// Boîtes de texte : répliques des personnages, récitatifs et onomatopées.
#pragma once

#include <lvgl.h>

struct Speaker {
  const char *name;
  uint32_t color;
  const char *face;   // sprite de son médaillon
};

inline constexpr Speaker KEVIN = {"Kevin", 0xD0480A, "kevin_face_glad"};
inline constexpr Speaker CARPENTER = {"Charpentier", 0x8A4B12, "carpenter_face"};
inline constexpr Speaker SWEEP = {"Ramoneur", 0x4A4048, "sweep_face"};
inline constexpr Speaker CLOWN = {"Clown", 0xC23B22, "clown_face"};
inline constexpr Speaker FARMER = {"Fermier", 0x2F6FB0, "farmer_face"};
inline constexpr Speaker GENIE = {"Génie", 0x7A3FA8, "genie_face"};
inline constexpr Speaker GOON = {"Maître Goon", 0xB06A00, "master_goon_face"};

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

// Ajoute une boîte de texte et le rappel « Start » par-dessus l'écran. Les répliques s'écrivent
// lettre par lettre.
void showLine(lv_obj_t *parent, const Line &line, BoxPlace place = BoxPlace::Top);

// Affiche d'un coup la réplique en train de s'écrire ; faux s'il n'y en a pas.
bool finishLine();
