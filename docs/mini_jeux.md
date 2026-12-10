# Vengeance of the Goon : les épreuves du temple

Contenu conçu avec l'aide de l'IA (Claude Opus 5.5), voir `AI_LOG.md`.

## Principe

Kevin, disciple déchu devenu alcoolique, gravit un temple de 6 étages pour se venger de Maître Goon, qui l'a saboté il y a vingt ans (scénario : `docs/scenario.md`). Il se déplace en jeu de plateforme (marche, saut, corde, échelle). À chaque étage, un gardien le défie dans une épreuve parodique à double sens, jouée avec le contrôleur en forme de banane.

Plus on monte, plus le gardien enchaîne d'épreuves : 1 épreuve aux étages 1 à 3, 2 aux étages 4 et 5, puis le combat final.

Toutes les épreuves suivent le même modèle : un gardien, une jauge à remplir, un chrono, un geste. Réussite : le gardien prend son visage vaincu et Kevin monte. Échec : Kevin perd de la vie et recommence l'épreuve. Une gorgée de saké lui rend de la vie, mais le fait tituber (marche ivre, écran qui tangue).

Déroulé de chaque épreuve :
1. **Préparation :** le gardien lance son défi, une petite image montre le geste attendu. Pendant ce temps, le jeu mesure le bruit de la salle (épreuves au micro) et prévient si elle est trop bruyante.
2. **Start :** le joueur appuie sur le bouton du joystick (l'écran tactile est hors de portée quand on tient la banane). Les détecteurs de gestes repartent de zéro.
3. **Compte à rebours** « 3, 2, 1 », puis le chrono démarre.
4. **Épreuve**, puis réussite ou échec.

## Le contrôleur

Un deuxième ESP32 dans un boîtier imprimé en 3D en forme de banane lit les capteurs et envoie leur état à l'écran environ 50 fois par seconde, sans fil (ESP-NOW).

| Capteur | Ce qu'il détecte |
|---|---|
| Joystick | direction, rythme, rotation, vitesse d'agitation |
| Accéléromètre MPU6050 | coups secs, secousses, inclinaison |
| Micro (Grove Sound Sensor) | intensité du son : cri, souffle |

## Les épreuves

| Étage | Gardien | Épreuve | Geste | Capteur |
|---|---|---|---|---|
| 1 | Le charpentier | Enfoncer des clous | Coup sec au bon moment | Accéléromètre |
| 2 | Le ramoneur | Ramoner la cheminée | Joystick en cercle | Joystick |
| 3 | Le clown dépressif | Gonfler le ballon | Souffle long, s'arrêter avant l'éclatement | Micro |
| 4 | Le fermier | Surveiller les moutons, puis traire les vaches | Crier, puis haut-bas en rythme | Micro, joystick |
| 5 | Le génie | Frotter la lampe, puis faire éclore la fleur | Secouer gauche-droite, puis agiter au plus vite | Accéléromètre, joystick |
| 6 | Maître Goon | Combat aux feux d'artifice | Lancer vers l'avant, interruptions, bouquet final | Tous |
| Victoire | Kevin, Goon King | Faire sauter le champagne | Secouer puis incliner | Accéléromètre |

### Étage 1 : le charpentier, enfoncer des clous
- **Gardien :** charpentier barbu et macho, maillet géant sur l'épaule.
- **Fonctionnement :** un clou est posé, un curseur oscille sur une jauge. Le joueur donne un coup sec avec la banane quand le curseur est dans la zone verte. Trois coups réussis enfoncent le clou ; plusieurs clous à enfoncer avant la fin du chrono.
- **Détection :** pic d'accélération au-dessus d'un seuil.

### Étage 2 : le ramoneur, ramoner la cheminée
- **Gardien :** ramoneur couvert de suie, haut-de-forme cabossé, hérisson au bout d'une perche.
- **Fonctionnement :** le joueur fait tourner le joystick en cercles. Chaque tour complet descend le hérisson dans le conduit et vide la jauge de suie. Il faut la vider avant la fin du chrono.
- **Détection :** suivi de l'angle du joystick, un tour = passage par les 4 quadrants dans l'ordre.

### Étage 3 : le clown dépressif, gonfler le ballon
- **Gardien :** grand clown triste, maquillage blanc, larme peinte, costume à pois délavé.
- **Fonctionnement :** le joueur souffle dans le micro, le ballon grossit tant qu'il souffle. Il doit s'arrêter dans une zone étroite : pas assez, le ballon reste mou ; trop, il éclate. En cas de réussite, le clown tord le ballon (l'image tremble, « couic couic ») et le ballon apparaît sculpté en sabre de clown : une longue lame et deux boules à la garde, sabre classique de sculpteur de ballons... au double sens assumé.
- **Détection :** intensité sonore au-dessus d'un seuil calibré au démarrage, durée du souffle.

### Étage 4 : le fermier, surveiller les moutons puis traire les vaches
- **Gardien :** fermier en salopette, chapeau de paille, brin de paille à la bouche. Il veut partir « faire du goon » et confie sa ferme à Kevin : s'il la tient correctement, il le laisse monter.
- **Épreuve 1, les moutons :** les moutons s'approchent peu à peu de Kevin. Pour les tenir à distance, le joueur hurle dans le micro : chaque cri les fait reculer. Si un mouton arrive jusqu'à Kevin, il perd de la vie. Il faut tenir jusqu'à la fin du chrono. Épreuve retirée si le micro se révèle peu fiable dans une salle bruyante.
- **Épreuve 2, les vaches :** le joueur pousse le joystick de haut en bas en suivant un rythme affiché. Trop rapide, la vache rue ; trop lent, rien ne coule ; dans le rythme, le seau se remplit.
- **Détection :** pic d'intensité sonore bref au-dessus d'un seuil calibré au démarrage ; fréquence des allers-retours du joystick comparée au rythme.

### Étage 5 : le génie, la lampe puis la fleur
- **Gardien :** génie lavande, blasé et bedonnant, coincé dans sa lampe depuis trop longtemps.
- **Épreuve 1, frotter la lampe :** le joueur secoue la banane de gauche à droite à un rythme régulier. Trop fort, la lampe chauffe et rougit à l'écran ; trop mou, le génie se rendort. Jauge pleine : le génie sort.
- **Épreuve 2, la fleur :** « Mon jardin est mort depuis 3 000 ans. » Kevin arrose une fleur de saké en agitant le joystick le plus vite possible, dans n'importe quelle direction. La fleur passe de bouton à éclose avant la fin du chrono.
- **Détection :** accélération latérale (amplitude et fréquence) ; nombre d'allers-retours du joystick par seconde.

### Étage 6 : Maître Goon, combat aux feux d'artifice
- **Boss :** l'ancien maître de Kevin, showman arrogant, robe dorée, lunettes noires, ceinture de fusées.
- **Phase « artifices » :** le joueur lance des fusées sur Maître Goon par un geste de lancer vers l'avant. Chaque fusée qui touche lui retire de la vie.
- **Phase « interruption » :** Maître Goon arrête le combat et impose une épreuve éclair tirée des étages précédents (« attends, mon bâton est terni : polis-le ! »). Échec : Maître Goon regagne de la vie.
- **Alternance :** les deux phases alternent, de plus en plus vite.
- **Bouquet final :** suite de lancers de plus en plus rapides ; l'écran flashe à chaque tir, le dernier déclenche le bouquet.
- **Détection :** pic d'accélération dans l'axe avant ; détections des étages précédents réutilisées.

### Victoire : le champagne du Goon King
- Kevin secoue la banane de haut en bas pour faire monter la pression, puis l'incline pour faire sauter le bouchon et arroser le temple. Il est couronné Goon King.
- **Détection :** secousses verticales, puis inclinaison.
