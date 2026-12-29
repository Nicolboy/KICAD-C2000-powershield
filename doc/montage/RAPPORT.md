# Versions « montage main » du powershield et du devkit C

Nuit du 2026-12-29, de 20:59 à 21:58. Fusionné dans `main` le même soir, après reprise de pistes à la main dans KiCad. Les tableaux ci-dessous décrivent la carte **avant** ces reprises (longueurs, vias, résistances). Rien n'est commandé.

## Résultat

| | Shield avant | Shield après | Devkit C avant | Devkit C après |
|---|---|---|---|---|
| CMS dessous | 172 | **0** | 19 | **0** |
| Pochoirs / refusions | 2 | **1** | 2 | **1** |
| Erreurs DRC / liaisons manquantes / écarts avec le schéma | 0 / 0 / 0 | **0 / 0 / 0** | 0 / 0 / 0 | **0 / 0 / 0** |
| Erreurs ERC | 0 | **0** | 0 | **0** |
| Raccords non centrés | 0 | **0** | 0 | **0** |
| Cuivre sous l'antenne ESP32, par couche de masse | 111 à 115 mm² | **0 mm² sur les 4 couches** | sans objet | sans objet |
| Isolement GND / GND_PRI | 3,00 mm | **3,00 mm** | – | – |
| Longueur de pistes | 10,70 m | 9,86 m | 1,76 m | 1,79 m |
| Vias | 397 | 717 | 75 | 118 |

Contour, connecteurs, trous de fixation et brochages sont identiques à `main` (comparaison automatique pastille par pastille), sauf H1, volontairement. Les cartes restent interchangeables avec les versions actuelles et avec la HT.

## Ce qui change

**Shield**
- Toutes les pièces CMS sont sur le dessus. Les cellules de protection gardent leur emplacement ; seule la face change.
- Les régulateurs U1 et U12 passent entre COM et HV_IO, U11 et U13 sous le devkit C2000 (supports hauts de 8,5 mm).
- Les découplages qui étaient sous les connecteurs sont juste au-dessus d'eux. D41 et D43 ont été déplacées.
- Zone sans cuivre de 40 × 9,5 mm autour de l'antenne. Position tirée du plan Espressif : la broche 1 est à y = 146, le bord du devkit à 147,6, l'antenne va jusqu'à 153,9.
- **H1 n'est plus relié à la masse**, car il touche l'antenne. Le symbole a été changé au schéma. Mettre une vis nylon à cet endroit.
- Chaque repère de sérigraphie est à côté de sa pièce. Étiquettes courtes sur les points de test.
- D43 : la valeur du schéma passe de ESDA25W à ESDA25L, seule version compatible avec l'empreinte SOT-23. **Brochage vérifié le 2026-12-29 sur la fiche ST (DocID7058 Rev 5, p. 1, 3 et 6)** : 1 et 2 = cathodes (CC2, CC1), 3 = anode commune (GND_PRI), 24 V de tenue, 50 pF. Prendre le suffixe **L**, pas W (SOT-323).
- Règle « hauteur de texte minimale » abaissée de 1,0 à 0,8 mm.

**Devkit C**
- Découplages contre les broches de U1 ; régulateurs à la place du logo, qui passe dessous. Il ne reste que les barrettes J1 et J2 à souder dessous.
- Il n'a pas d'antenne : son plan de masse est conservé.

## Contrôles que le DRC ne fait pas

Résistance continue calculée sur le cuivre (35 µm dehors, 17,5 µm dedans) :

| Chemin | Avant | Après |
|---|---|---|
| USB-C → Q1 | 5,58 mΩ | 2,26 mΩ |
| Q1 → sortie J16 (5 A) | 1,48 mΩ | 1,54 mΩ |
| Retour GND_PRI | 2,09 mΩ | 1,84 mΩ |
| 5 V → régulateurs | 21 à 33 mΩ | 12 à 27 mΩ |
| 5 V → C2000 | 1,36 mΩ | 1,85 mΩ |
| 5 V → ESP32 | 3,02 mΩ | 3,25 mΩ |

- Tous les nets primaires contre tous les nets secondaires : 2,75 mm au plus court, comme l'original (vers x = 175, y = 46).
- Pistes ADC à moins de 0,5 mm d'une piste numérique : 0 mm. Le premier routage en avait 78 mm ; corrigé.
- Aucune piste dans le plan de masse In1 du shield.

## Ce qui n'est pas vérifié

- Aucune carte fabriquée, aucune mesure, aucune simulation. La portée de l'antenne n'est pas chiffrée.
- Le routage est automatique. Il respecte les règles, mais il est moins ordonné qu'un routage à la main, surtout autour du support C2000, et utilise plus de vias. À relire dans KiCad avant commande.
- Le plan de masse du dessous est plus découpé ; le retour se fait surtout par In1.
- Échauffement des régulateurs sous le devkit non calculé.

## Après la nuit

- Pistes reprises à la main sur les deux cartes.
- Bouts de piste orphelins du routage automatique menés jusqu'à un centre, ou supprimés ; trois vias d'alimentation du shield rentrés dans leur zone.
- Les 13 avertissements de sérigraphie du shield sont corrigés : 0 erreur et 0 avertissement au DRC sur les deux cartes.

## Étapes chronométrées

Durée de chaque commande. L'écriture des scripts s'ajoute à ces temps.

| Heure | Étape | Durée (s) | Issue |
|---|---|---|---|
| 21:03:09 | Shield : placement une face | 1,1 | échec |
| 21:03:18 | Shield : placement une face (2) | 1,2 | échec |
| 21:03:26 | Shield : placement une face (3) | 1,5 | ok |
| 21:04:06 | Shield : placement une face (4) | 1,5 | ok |
| 21:05:01 | Shield : placement une face (5) | 1,5 | ok |
| 21:05:02 | Shield : DRC du placement | 10,9 | ok |
| 21:05:55 | Shield : DRC du placement (2) | 10,6 | ok |
| 21:06:09 | Shield : routage 1 | 598,4 | échec |
| 21:19:45 | Shield : routage 1, 4 variantes en parallele | 137,0 | ok |
| 21:22:26 | Shield : routage 2 (3 variantes) | 372,4 | ok |
| 21:23:22 | Devkit C : placement une face | 0,5 | ok |
| 21:23:53 | Devkit C : routage 1 (2 variantes) | 50,7 | ok |
| 21:24:56 | Devkit C : routage 2 (4 variantes) | 65,4 | ok |
| 21:26:29 | Devkit C : routage 3 (4 variantes) | 59,0 | ok |
| 21:27:52 | Devkit C : finition et DRC | 7,5 | ok |
| 21:28:27 | Shield : finition et DRC (routage 2) | 2,6 | échec |
| 21:28:35 | Shield : finition et DRC (routage 2) | 135,5 | ok |
| 21:30:52 | Shield : finition et DRC (variante 2.5/2.0) | 35,6 | ok |
| 21:31:53 | Shield : routage 3, classes de nets (4 variantes) | 308,4 | ok |
| 21:32:40 | Devkit C : DRC final | 3,8 | ok |
| 21:32:44 | Devkit C : compatibilite avec l'origine | 0,6 | ok |
| 21:33:01 | Devkit C : DRC final | 3,7 | ok |
| 21:33:05 | Devkit C : ERC | 3,1 | ok |
| 21:36:44 | Shield : finition et DRC (routage 3) | 47,0 | ok |
| 21:37:48 | Shield : passe de reprise 1 | 76,8 | ok |
| 21:39:21 | Shield : passe de reprise 2 | 82,2 | ok |
| 21:40:49 | Shield : reprise de la variante a peu de vias | 118,3 | ok |
| 21:42:55 | Shield : reprise 2 de la variante | 81,4 | ok |
| 21:46:20 | Shield : DRC final | 19,7 | ok |
| 21:46:40 | Shield : antenne et isolement | 4,7 | ok |
| 21:46:40 | Shield : compatibilite avec l'origine | 2,2 | ok |
| 21:46:40 | Shield : raccords stricts | 2,8 | ok |
| 21:48:01 | Shield : DRC final | 19,8 | ok |
| 21:48:21 | Shield : antenne et isolement | 4,6 | ok |
| 21:48:21 | Shield : compatibilite avec l'origine | 2,1 | ok |
| 21:48:21 | Shield : raccords stricts | 2,7 | ok |
| 21:50:01 | Shield : ecartement analogique / numerique | 73,1 | ok |
| 21:52:34 | Shield : DRC final | 19,9 | ok |
| 21:52:54 | Shield : antenne et isolement | 4,7 | ok |
| 21:52:54 | Shield : compatibilite avec l'origine | 2,2 | ok |
| 21:52:54 | Shield : raccords stricts | 2,8 | ok |

Total des commandes : 2379 s, soit 40 min.

## Ce qui a échoué en route

1. **Placement, essais 1 et 2** : deux appels de l'API KiCad incorrects.
2. **Routage 1** : arrêté après 598 s. Une erreur d'arrondi du routeur le faisait boucler sur 5V_C2000.
3. **Routage 2** : 100 % relié, mais 499 écarts d'isolement, car le routeur appliquait 0,2 mm à tous les nets. Il lit maintenant les classes du projet.
4. **Routage 3** : 8 écarts et 4 liaisons coupées par le remplissage des zones, corrigés par les passes de reprise.
5. **Devkit C, routage 2** : via et pistes trop près du détrompage JTAG, corrigé au routage 3.
6. **Couture des masses** : un via trop proche d'une pastille, sur chaque carte. Corrigé.

## Refaire

`outils/place_shield.py` (placement), `exporte.py`, `routeur.cs` (compilé par `compile.sh`), `reprise.sh`, puis `final.sh`. Le devkit C a les siens dans son dépôt. `place_shield.py` part de la carte de `main`.
