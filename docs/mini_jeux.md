# Vengeance of the Goon : les épreuves du temple

Contenu conçu avec l'aide de l'IA (Claude Opus 5.5), voir `AI_LOG.md`.

## Principe

Kevin, disciple déchu devenu alcoolique, gravit un temple de 6 étages pour se venger de Maître Goon, qui l'a saboté il y a vingt ans (scénario : `docs/scenario.md`).

À chaque étage : un **niveau d'action**, puis l'**épreuve** d'un gardien. Tout se joue avec le contrôleur en forme de banane.

- **Vies :** 3 cœurs. Deux chocs dans un niveau coûtent 1 cœur ; une épreuve ratée coûte 1 cœur et se recommence.
- **Checkpoint :** après un Game Over, on reprend juste avant le dernier gardien atteint.
- **Saké :** boire rend 1 cœur, mais Kevin a le hoquet pendant tout l'étage suivant : commandes inversées dans les niveaux, gestes bloqués un instant dans les épreuves.
- **Fiche « Comment jouer » :** avant chaque niveau et chaque épreuve, avec le but, le geste animé et le piège. Le bouton du joystick lance la partie.
- **Niveaux :** le bouton « NIVEAUX » de l'accueil lance directement le niveau ou l'épreuve choisi.

## Le contrôleur

Un ESP32-C6 dans une banane imprimée en 3D lit les capteurs et envoie leur état à l'écran 50 fois par seconde, sans fil (ESP-NOW). Si la banane se déconnecte, le jeu se met en pause.

| Capteur | Ce qu'il détecte |
|---|---|
| Joystick | direction, rotation, vitesse d'agitation, clic |
| Accéléromètre MPU6050 | coups secs, secousses |
| Micro (Grove Sound Sensor) | intensité du souffle |

## Les étages

| Étage | Niveau d'action | Gardien | Épreuve | Geste |
|---|---|---|---|---|
| 1 | Échafaudage, éviter les rondins | Le charpentier | Enfoncer des clous | Coup sec au bon moment |
| 2 | Grimper dans la cheminée | Le ramoneur | Ramoner | Secouer de haut en bas |
| 3 | Sauter de ballon en ballon | Le clown dépressif | Gonfler le ballon | Souffler, puis s'arrêter à temps |
| 4 | Course à dos de mouton | Le fermier | Traire la vache | Secouer de haut en bas |
| 5 | Tapis volant, au joystick | Le génie | Frotter la lampe, puis arroser la fleur | Secouer de gauche à droite, puis agiter le joystick |
| 6 | Grimper à la tour | Maître Goon | Combat final | Viser au joystick, coup sec |
| Victoire | | Kevin, Goon King | Faire sauter le champagne | Secouer 10 fois |

## Les épreuves

- **Clous :** 3 clous, 3 coups réussis par clou, en 28 secondes. Le coup compte si le curseur est dans le vert. Un coup raté coûte 2 secondes. Le jeu compense le temps de réaction du matériel (70 ms).
- **Ramoneur :** décrocher 8 tas de suie en 28 secondes, 3 coups par tas.
- **Ballon :** garder le ballon dans le vert 3,5 secondes au total, en 26 secondes. Trop gonflé, il éclate. Avant l'épreuve, le jeu mesure le bruit de la salle puis la force du souffle.
- **Vache :** 24 tractions en 28 secondes, sans rythme imposé.
- **Lampe :** 60 frottements en 22 secondes, ni trop mous ni trop forts.
- **Fleur :** 30 allers-retours rapides du joystick en 20 secondes.
- **Maître Goon :** vider sa barre de vie en 130 secondes. Quand le viseur est vert, un coup sec touche à coup sûr. Il riposte par trois attaques : bouclier doré (frotter), barbe tornade (tourner le joystick), fusée géante (souffler la mèche).
- **Champagne :** le bouchon saute à la 10e secousse ; Kevin est couronné Goon King.
