#include "floors.h"

const Floor FLOORS[FLOOR_COUNT] = {
  // 1. Le charpentier
  {
    .guardian = "carpenter",
    .sceneCount = 4,
    .scenes = {
      {"courtyard", 392,  60, 768, 0, nullptr, "Joystick : marcher"},
      {"entrance",  386,  40, 462},   // sortie : le portail, au milieu
      {"hall",      400, 130, 670},   // sortie : le pied de l'escalier
      {"workshop",  400, 140, 510, 620, "carpenter"},
    },
    .versusImage = "vs_carpenter",
    .versusLineCount = 2,
    .versusLines = {
      dialogue(CARPENTER, "Alors, le disciple ? On vient se faire planter ?"),
      dialogue(CARPENTER, "Montre-moi si tu sais taper là où il faut."),
    },
    .trialCount = 1,
    .trials = {&NAILS_TRIAL},
    .victoryImage = "win_carpenter",
    .victoryLine = dialogue(CARPENTER, "Trois coups et c'est rentré... Passe, maestro."),
  },
  // 2. Le ramoneur
  {
    .guardian = "sweep",
    .sceneCount = 2,
    .scenes = {
      {"landing_2", 398, 140, 700},
      {"room_2",    398,  60, 370, 480, "sweep"},
    },
    .versusImage = "vs_sweep",
    .versusLineCount = 2,
    .versusLines = {
      dialogue(SWEEP, "Ta cheminée, elle a pas vu le hérisson depuis combien de temps ?"),
      dialogue(SWEEP, "Vingt ans de saké, ça encrasse le conduit. Viens là, que je te montre comment on ramone."),
    },
    .trialCount = 1,
    .trials = {&SWEEP_TRIAL},
    .victoryImage = "win_sweep",
    .victoryLine = dialogue(SWEEP, "Propre jusqu'au fond ! Monte, t'as le coup de poignet."),
  },
  // 3. Le clown dépressif
  {
    .guardian = "clown",
    .sceneCount = 2,
    .scenes = {
      {"landing_3", 398, 140, 695},
      {"room_3",    398,  60, 370, 480, "clown"},
    },
    .versusImage = "vs_clown",
    .versusLineCount = 2,
    .versusLines = {
      dialogue(CLOWN, "Souffle... Plus personne ne souffle dans mes ballons."),
      dialogue(CLOWN, "Vas-y longtemps, mais sache te retenir. D'habitude, ça m'éclate à la figure."),
    },
    .trialCount = 1,
    .trials = {&BALLOON_TRIAL},
    .victoryImage = "win_clown",
    .victoryLine = dialogue(CLOWN, "Il est long, il est ferme, et il couine... J'ai presque souri."),
  },
  // 4. Le fermier
  {
    .guardian = "farmer",
    .sceneCount = 2,
    .scenes = {
      {"landing_4", 398, 140, 710},
      {"room_4",    398,  60, 485, 595, "farmer"},
    },
    .versusImage = "vs_farmer",
    .versusLineCount = 2,
    .versusLines = {
      dialogue(FARMER, "Te voilà enfin ! Garde ma ferme, moi je pars faire du goon."),
      dialogue(FARMER, "Hurle pour tenir les moutons, puis vide-moi les vaches. En rythme, elles aiment ça !"),
    },
    .trialCount = 2,
    .trials = {&SHEEP_TRIAL, &COW_TRIAL},
    .victoryImage = "win_farmer",
    .victoryLine = dialogue(FARMER, "Déjà fini ? Moi aussi... Monte, t'as des mains en or."),
  },
  // 5. Le génie
  {
    .guardian = "genie",
    .sceneCount = 2,
    .scenes = {
      {"landing_5", 398, 140, 690},
      {"room_5",    398,  60, 385},   // sortie : la lampe, sur son socle
    },
    .versusImage = "vs_genie",
    .versusLineCount = 3,
    .versusLines = {
      dialogue(GENIE, "3 000 ans qu'on ne m'avait pas frotté comme ça."),
      dialogue(GENIE, "Trois vœux ? Pas de trois vœux. La maison ne fait plus ça."),
      dialogue(GENIE, "Par contre, ma plante a soif. Arrose-la, et on verra."),
    },
    .trialCount = 2,
    .trials = {&LAMP_TRIAL, &FLOWER_TRIAL},
    .trialsBeforeVersus = 1,   // le génie sort de la lampe
    .victoryImage = "win_genie",
    .victoryLine = dialogue(GENIE, "Elle a tout bu, la coquine. Monte, petit, t'as la main verte."),
  },
  // 6. Maître Goon
  {
    .guardian = "master_goon",
    .sceneCount = 2,
    .scenes = {
      {"landing_6", 398, 140, 685},
      {"room_6",    398,  60, 460, 570, "master_goon"},
    },
    .versusImage = "vs_master_goon",
    .versusLineCount = 2,
    .versusLines = {
      dialogue(GOON, "Tu es venu finir ce que tu as commencé trop tôt ?"),
      dialogue(GOON, "Moi, mes fusées partent quand JE veux. Voyons combien de temps tu tiens."),
    },
    .trialCount = 1,
    .trials = {&BOSS_TRIAL},
    .victoryImage = "win_master_goon",
    .victoryLine = dialogue(GOON, "Impossible... Il a tenu jusqu'au bouquet final..."),
  },
};
