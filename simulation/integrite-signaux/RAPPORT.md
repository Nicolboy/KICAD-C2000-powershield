# Intégrité des signaux — devkit C, shield et carte HT

30 décembre 2026. Simulation ngspice sur le cuivre réel, sans mesure sur carte.
La carte HT et les valeurs hors MLCC n'ont pas été modifiées.

## Réponse

**Oui, le devkit C pilote les cartes filles à 1 MHz**, avec jusqu'à 60 cm de nappe,
dans tous les cas simulés : 43 liaisons × 3 vitesses de broche × 3 longueurs = 387 cas.
Le niveau haut atteint au moins 99,8 % de l'alimentation et le retard va de 9 à 41 ns.

Trois points sont à améliorer, dont un sur la HT à traiter avant fabrication.

![Signaux](signaux.png)

## À décider

| Priorité | Constat | Proposition (E12) |
|---|---|---|
| **1 — HT** | R35 = 150 Ω ne donne que 4,2 mA à la LED du VODA1275 (3,3 V moins 2,65 V). En typique, Q5 reçoit 8,4 V de grille. Au pire cas de fiche, 1,5 V : **Q5 peut ne pas conduire** | R73 = 10 MΩ (la fiche dit que le VODA1275 a son propre circuit de blocage) et R35 = 47 Ω. Pire cas calculé : 14 V |
| **1 — HT** | Q4 (MMBF170) commandé en 3,3 V, alors que son seuil peut aller jusqu'à 3 V | MOSFET SOT-23 à seuil bas, même brochage G-S-D à contrôler. La carte HV emploie aussi le MMBF170 (Q3, Q4) |
| 2 — shield | R35 à R38 = 10 Ω (`Stage1_EN`, `Stage2_EN`, `HV_EN`, `Discharge`) : le signal rebondit. Creux à 1,84 V après la montée, bosse à 1,21 V après la descente, dépassement de 0,42 V. Le seuil opposé n'est jamais atteint, mais on sort des niveaux garantis (2,0 et 0,8 V) | **47 Ω** : creux 2,0 V, bosse 0,82 V, dépassement nul, 4 ns de retard en plus. Les 10 Ω sont ton choix (décision #20) : non modifiés |
| 2 — shield | I2C : montée de 735 à 826 ns avec R68 et R69 = 4,7 kΩ. Correct à 100 kHz (1000 ns admis), **pas à 400 kHz** (300 ns admis) | 1 kΩ pour du 400 kHz : 157 à 177 ns, niveau bas 0,26 V. Rien à faire à 100 kHz |
| 3 — carte HV | Fronts PWM reçus par les SN74LVC1G08 : 9,5 ns/V en typique, 13,3 ns/V au pire, pour 10 ns/V recommandés. Baisser R à 47 Ω ne suffit pas (12,5) | Entrée à trigger de Schmitt sur la carte HV. Le shield n'est pas en cause |

## Résultats par famille

| Voies | Retard (ns) | Dépassement | Verdict |
|---|---|---|---|
| PWM 1 à 4, 100 Ω | 13 à 35 | 1 mV | bon |
| UART TX, SPI, CAN TX, `CMP_OUT`, `CLB_OUT` | 13 à 40 | 1 mV | bon |
| EN et `Discharge`, 10 Ω | 9 à 29 | 418 mV | fonctionne, à amortir |
| UART RX, SPI SOMI, CAN RX, `nFAULT` | 22 à 41 | 69 mV | bon ; creux à 1,94 V sur UART RX dans le cas rapide |
| `ADC_8` (comparateur depuis la HT), 22 Ω | 10 à 26 | 560 mV | fonctionne ; la BAT54S écrête |

L'écart entre retard à la montée et à la descente reste sous 0,3 ns : le rapport cyclique
est conservé. Les seuils de l'ISO7710 (0,3 et 0,7 VCC) sont franchis une seule fois.

**ADC.** Durée minimale d'acquisition pour 1/2 LSB sur 12 bits, avec 100 Ω et 100 pF :
80 ns derrière un ampli, 145 ns derrière 100 Ω de plus. Pour les thermistances
(10 kΩ // 10 kΩ), il faut 3,4 µs, à régler dans le firmware.

**Diaphonie.** Estimée par formule, non simulée : environ 1 % entre pistes voisines, soit 40 mV.
Dans la nappe, chaque signal est entouré de deux masses.

## Carte HT, signaux internes

57 cas. Aucun faux franchissement de seuil.

- `PWM_PRI_OUT` (112 mm, 6 circuits) : palier vers 1,2 V et recul de 0,1 V au plus sur les
  horloges d'U21 et U23. Un double coup d'horloge ferait perdre le compte des surintensités
  consécutives. **À regarder à l'oscilloscope** à la mise en service.
- `~{PRE_OCP}`, `~{PRE}` et `COMP` : dépassements de 1,2 à 1,8 V avec un étage de sortie très
  rapide, 0,2 à 0,6 V en typique. Une résistance de 22 Ω à la source les ramène sous 0,1 V
  (vérifié sur les deux premiers). À prévoir à la prochaine révision, pas bloquant.

## Condensateurs et résistances

- Toutes les résistances du shield et du devkit C étaient déjà en E12.
- Shield : C62 (4,7 µF), C76, C78, C80 et C82 (2,2 µF) passent à **10 µF**, valeur admise par
  la fiche du TLV761 (1 à 220 µF). C62 voit jusqu'à 25 V : prendre le modèle 50 V.
- **Devkit C, C13 reste à 2,2 µF** : la fiche du C2000 l'impose entre VREFHI et VREFLO
  (SPRSP85D p. 46).
- DRC, ERC et parité du shield : 0 après changement, hors exclusions déjà acceptées (23 au DRC, 2 à l’ERC). Plan de pose et listes d'achat à jour.

## Hypothèses

| Donnée | Valeur | Source |
|---|---|---|
| Cuivre | longueurs, largeurs, vias et embranchements des trois cartes | fichiers KiCad |
| Broche C2000 | 48 à 96 Ω | SPRSP85D p. 79 |
| Front C2000 | 1 / 2,5 / 6 ns | 6 ns max p. 117 ; 1 et 2,5 ns **supposés** |
| Nappe | 4,86 ns/m | fiche 3M, lue dans un extrait de recherche |
| Impédance de nappe | 108 Ω | **estimée** par la géométrie, non balayée |
| Sortie ISO7710 | 35 à 150 Ω | 0,1 V typ et 0,3 V max à 2 mA, p. 12 |
| Sorties LVC | 12 à 35 Ω | **supposées** |
| Entrée côté carte fille autre que HT | 50 mm de piste et 10 pF | **supposées** |
| VODA1275 | courant de sortie proportionnel à celui de la LED | fiche p. 2 et 4 ; VF pire cas 2,95 V |

Non traité : plans de masse supposés parfaits, rebond de masse, plusieurs voies commutant
ensemble, couplage venu de l'étage de puissance, carte fille non alimentée.

## Difficultés

- `nFAULT` ne convergeait pas : boucle d'inductances sans résistance. Résistance du cuivre ajoutée.
- Charge d'R39 mal modélisée sur la HT, d'où un faux niveau haut à 74 %. Corrigée.
- Premier indicateur de rebond trop pessimiste sur les lignes EN : il comptait depuis la crête.
  Remplacé par la marge aux seuils réels, puis tout a été relancé.
- Fenêtre I2C trop courte pour 4,7 kΩ. Allongée.

## Temps passé

| Étape | Durée |
|---|---|
| Tri et changement des valeurs, contrôles | 3 min 28 s |
| Extraction du cuivre et lecture des fiches | 2 min 32 s |
| Modèle, validation, simulation devkit et shield | 3 min 19 s |
| Interfaces et fiches de la HT | 1 min 02 s |
| Simulation HT, I2C, ADC, VODA1275 | 1 min 23 s |
| Figures, mesures refaites, listes et rapport | 2 min 37 s |

## Refaire l'étude

`extrait_cuivre.py` (Python de KiCad), puis `etape0.py` (le banc contre des formules exactes :
RC à 11,506 ns, ligne à 4,86 ns/m, tension doublée en bout ouvert), `liaisons.py tout`,
`liaisons.py essais`, `ht_interne.py`, `divers.py` et `figures.py`.
