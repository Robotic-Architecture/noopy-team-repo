# Noopy — Intégration de la tourelle et diagnostic du Servo Driver with ESP32 externe (SC09)

**Date :** 8 décembre 2026  
**Périmètre :** carte Waveshare Servo Driver with ESP32 externe, utilisée pour configurer les SC09 avant leur intégration à Noopy. Ne pas confondre avec l'ESP32 de la carte mère WAVEGO Pro.  
**Statut :** essais de configuration rapportés par l'utilisateur et analyse du code source public. Les IDs 60 et 70 ont été attribués aux deux servomoteurs de la tourelle. Aucun flash du driver ni essai d'intégration physique dans Noopy n'est confirmé ; les correctifs proposés n'ont pas été compilés ni testés.

## Contexte et objectif de l'essai

L'objectif est d'ajouter une tourelle à deux axes à Noopy (WAVEGO Pro) en utilisant deux servomoteurs SC09 supplémentaires sur le bus série déjà piloté par l'ESP32 de la carte mère du robot. Le Servo Driver with ESP32 **externe** sert de banc de configuration et de vérification des servos avant leur intégration ; il n'est pas destiné à rester connecté au robot comme second contrôleur du bus.

### Convention de numérotation des servomoteurs

Les douze servos des jambes sont déjà organisés par groupes d'identifiants :

| Groupe | IDs existants ou souhaités |
|---|---|
| Jambe avant droite | 21, 22, 23 |
| Jambe arrière droite | 31, 32, 33 |
| Jambe arrière gauche | 41, 42, 43 |
| Jambe avant gauche | 51, 52, 53 |
| Tourelle (nouveau groupe) | **60, 61** |

Le choix de 60 et 61 prolonge la convention existante : la dizaine identifie le groupe mécanique et les unités distinguent ses actionneurs. L'association de chaque ID à l'axe horizontal (pan) ou vertical (tilt) reste à fixer selon le montage et le code de commande de la tourelle.

### État d'avancement au 8 décembre 2026

| Servomoteur | ID actuellement attribué | ID souhaité | État |
|---|---:|---:|---|
| Tourelle — servo 1 | 60 | 60 | ID cible déjà attribué |
| Tourelle — servo 2 | 70 | 61 | ID provisoire, reste à modifier |

L'utilisateur a effectivement réussi à attribuer les IDs **60 et 70** aux deux servomoteurs, respectivement. Le réglage de la cible d'ID par pas de 10 empêche pour l'instant d'obtenir 61 via l'interface utilisée. La sélection des servos déjà détectés avec `ID Select+` / `ID Select-` pose également problème. La persistance des IDs après extinction et le fonctionnement simultané des deux servos restent à vérifier si cela n'a pas déjà été fait.

### Essai d'intégration du SCS-Y4-2012

Le second objectif consiste à étudier comment insérer un adaptateur de dérivation **SCS-Y4-2012 à l'intérieur du robot**, afin de raccorder les deux SC09 de la tourelle au bus existant sans ajouter un ESP32. Il faut vérifier le brochage et la continuité des voies de l'adaptateur, identifier un point de raccordement accessible dans Noopy, et vérifier que l'alimentation des servos accepte les deux actionneurs supplémentaires. Le plan de raccordement et les précautions sont détaillés en section 8.

Les deux étapes du test sont distinctes : (1) configurer et détecter correctement les deux SC09 sur le driver externe ; (2) intégrer l'adaptateur puis les servos de la tourelle au bus de Noopy. L'échec actuel de l'interface concerne la première étape et ne démontre pas une incompatibilité du SCS-Y4-2012 avec le robot.

## 1. Symptômes et conclusion provisoire

Deux problèmes sont observés dans l'interface Web du driver :

- La valeur `ID to Set` évolue de 10 en 10 au lieu de 1 en 1.
- `ID Select+` et `ID Select-` ne permettent pas de sélectionner correctement les différents servomoteurs connectés et déjà détectés.

| Point | État du diagnostic |
|---|---|
| Le SC09 accepte des identifiants qui ne sont pas des multiples de 10 | Oui ; ce n'est pas une restriction du protocole |
| Le code public incrémente normalement la cible de 1 | Vérifié |
| Un pas de 10 est imposé par le firmware réellement installé | Hypothèse à vérifier |
| Plusieurs requêtes HTTP sont envoyées pour un seul clic | Hypothèse à vérifier |
| Le code public contient un défaut de sélection arrière lié à un entier non signé | Vérifié |
| Le code public ne renvoie pas explicitement de réponse HTTP sur `/cmd` | Vérifié ; conséquence exacte sur le driver à tester |
| La cause exacte des deux symptômes sur le matériel | Non confirmée |

## 2. Architecture et distinction entre les identifiants

```text
Firefox / curl sur le PC
           |
           | Wi-Fi, HTTP (192.168.4.1)
           v
ESP32 du Servo Driver externe
           |
           | UART1, 1 000 000 bauds, RX 18 / TX 19
           v
Bus TTL half-duplex — SC09 (ID unique pour chacun)
```

Les boutons de l'interface ne réalisent pas tous la même opération :

| Bouton | Fonction |
|---|---|
| `Start Searching` | Reconstruit la liste des servos détectés |
| `ID Select+` / `ID Select-` | Change l'index du servo actif dans cette liste |
| `ID to Set+` / `ID to Set-` | Modifie la valeur cible en RAM sur le driver |
| `Set New ID` | Écrit le nouvel identifiant dans la mémoire non volatile du servo actif |

Ainsi, pour les deux servos de la tourelle actuellement configurés, une liste `[60, 70]` devrait être parcourue par `ID Select+` comme suit : `60 → 70 → 60`. Ce bouton ne cherche pas l'ID numérique suivant. `ID to Set+` devrait, lui, faire `60 → 61 → 62`.

## 3. Pourquoi l'ID cible augmente-t-il de 10 en 10 ?

### 3.1 Comportement attendu du code source

Dans le dépôt public Waveshare, `ServoDriver/WEBPAGE.h` associe `ID to Set+` à `toggleCheckbox(1, 9, 0, 0)` et `ID to Set-` à `toggleCheckbox(1, 10, 0, 0)`. La fonction JavaScript fait une requête GET vers `/cmd` avec les quatre paramètres `inputT`, `inputI`, `inputA`, `inputB`.

Dans `CONNECT.h`, le type 1 est dispatché vers `activeCtrl(cmdI)`. Les cas 9 et 10 modifient `servotoSet` d'une unité (`+= 1` et `-= 1`). `servotoSet` est déclaré comme `byte` dans `STSCTRL.h`.

Le code public n'implémente donc pas intentionnellement un pas de 10. Les instructions de vitesse, elles, ont une autre granularité et ne doivent pas être confondues avec l'ID.

### 3.2 Hypothèses à départager

1. Le binaire usine SC actuellement installé diffère du dépôt public et utilise un pas de 10.
2. Le navigateur, une extension, un autre client connecté ou une version différente de l'interface émet plusieurs commandes par clic.
3. L'interface affiche une valeur qui ne correspond pas à l'état courant du driver, notamment si les requêtes s'accumulent ou si l'affichage est ancien.

Le défaut HTTP décrit en section 4.3 peut perturber la réactivité mais **ne prouve pas** que dix requêtes soient émises ou exécutées pour chaque clic. Le code JavaScript public ne contient pas de répétition automatique pour `ID to Set+`.

### 3.3 Test Firefox, sans mouvement ni écriture EEPROM

Isoler le driver externe de Noopy ; aucun clic sur `Middle`, `Position`, `Torque`, `Set New ID`, etc. Pour vérifier l'affichage d'origine, utiliser si nécessaire un seul SC09 de test déjà identifié, hors mécanisme, correctement alimenté.

1. Se connecter au Wi-Fi du driver, normalement `ESP32_DEV`, puis à `http://192.168.4.1`.
2. Fermer les autres onglets et clients accédant au driver.
3. Ouvrir F12 → **Réseau**, activer la persistance du journal si nécessaire, filtrer `cmd`.
4. Relever `ID to Set`. Cliquer une seule fois sur `ID to Set+` et attendre la mise à jour.
5. Compter les requêtes `cmd?inputT=1&inputI=9...` et relever leur statut HTTP. Les requêtes `readSTS` et `readID` sont des lectures périodiques et ne comptent pas comme incrémentations.
6. Comparer le résultat à une commande HTTP isolée (section suivante).

| Observation | Interprétation |
|---|---|
| Une requête, puis +10, également reproduit avec curl | Forte indication d'un comportement spécifique au firmware installé ou de son état serveur |
| Dix requêtes, puis +10 | Répétition des commandes à rechercher côté client |
| Une requête, puis +1 via curl mais +10 depuis le navigateur | Priorité au diagnostic du client Web / affichage |
| Requête en attente, erreur HTTP ou affichage bloqué | Diagnostiquer la communication et la réponse du serveur |

### 3.4 Test direct avec curl sous Ubuntu

Fermer la page Web avant les tests curl pour éviter les requêtes concurrentes. Vérifier que le PC est connecté au point d'accès du driver. Les commandes suivantes ne demandent aucun mouvement et ne changent pas l'EEPROM ; elles correspondent au protocole HTTP public, à confirmer sur le firmware réellement installé.

```bash
BASE=http://192.168.4.1
curl -sS --max-time 5 "$BASE/readID"; echo
curl -sS --max-time 5 "$BASE/readSTS"; echo
```

Envoyer **une seule** incrémentation de la cible :

```bash
curl -i --max-time 5 \
  "$BASE/cmd?inputT=1&inputI=9&inputA=0&inputB=0"
```

Puis relire l'état :

```bash
curl -sS --max-time 5 "$BASE/readSTS"; echo
```

Attention : dans le code public, `ID to Set` peut ne pas être affiché si le feedback est considéré en erreur. Une requête qui expire ne signifie pas que la commande n'a pas été exécutée : **ne pas la relancer automatiquement**. Vérifier d'abord l'état.

## 4. Pourquoi `ID Select+` / `ID Select-` ne fonctionnent-ils pas ?

### 4.1 Liste détectée et index de sélection

Dans `STSCTRL.h` :

- `listID` contient les identifiants détectés ;
- `searchNum` est le nombre de résultats ;
- `activeNumInList` est l'index du servo actif, déclaré comme `byte` (non signé).

Le code de `BOARD_DEV.h` remplit la liste par Ping successifs ; le code de `CONNECT.h` récupère le servo actif via `listID[activeNumInList]`.

Si deux servos possèdent le même ID, une recherche peut ne donner qu'une entrée ou des réponses perturbées : elle ne permet pas de distinguer physiquement les deux servos. Vérifier les IDs séparément avant de les regrouper. Si la liste contient au moins deux IDs distincts, le bouton `+` devrait fonctionner dans le cas nominal.

### 4.2 Défauts de gestion de l'index dans le dépôt public

Le code ajoute le déplacement à un `byte` avant de contrôler la borne inférieure. Depuis l'index 0, une décrémentation produit 255 au lieu de -1 ; le test `< 0` ne peut pas fonctionner sur cette variable non signée. Le code prévu pour le retour arrière utilise par ailleurs `searchNum` au lieu de `searchNum - 1`, qui est le dernier index valide.

Cela explique un défaut concret de `ID Select-` au premier élément ; **cela ne suffit pas à expliquer pourquoi `ID Select+` ne fonctionne pas lorsque plusieurs IDs distincts sont détectés**.

Le scan remet également le nombre de résultats à zéro pendant la reconstruction de la liste sans systématiquement remettre l'index actif à zéro. Un index précédemment valide peut donc devenir invalide après un nouveau scan. Des tâches différentes lisent ou modifient cet état : une protection du bus et de la liste est souhaitable si les accès simultanés persistent.

### 4.3 Défaut du serveur HTTP

Dans la version publique, le gestionnaire `/cmd` effectue le dispatch, mais ne termine pas explicitement la requête par `server.send(...)`. Un client peut donc ne pas recevoir de réponse correcte ou attendre inutilement. Parallèlement, l'interface lance des lectures d'état périodiques.

Ce défaut est commun aux boutons de sélection et de réglage de l'ID. Il est donc pertinent de le corriger, sans affirmer qu'il constitue à lui seul la cause des symptômes matériels observés.

### 4.4 Test de sélection indépendant du navigateur

Sur le banc de test, connecter au moins deux SC09 ayant des IDs distincts, hors mécanisme, avec alimentation appropriée. Vérifier d'abord la liste, puis tester séparément chaque direction :

```bash
curl -sS --max-time 5 "$BASE/readID"; echo
curl -sS --max-time 5 "$BASE/readSTS"; echo
curl -i --max-time 5 \
  "$BASE/cmd?inputT=0&inputI=1&inputA=0&inputB=0"
curl -sS --max-time 5 "$BASE/readSTS"; echo
```

Pour le sens inverse, remplacer `inputI=1` par `inputI=-1`. Comparer `Active ID` dans la réponse et `ID:` sur l'OLED. Un changement sur l'OLED sans changement dans le navigateur oriente vers un défaut d'affichage ; un échec sur les deux oriente vers le serveur ou l'état de la liste.

## 5. Correctifs proposés dans le firmware SC

Les extraits suivants sont des propositions de modification du dépôt public, pas un patch compilé ou testé sur matériel. Conserver une copie du code original et compiler avant tout téléversement.

### 5.1 Sécuriser la sélection (`CONNECT.h`)

Remplacer `activeID()` par une version qui effectue le calcul en entier signé et gère le rebouclage :

```cpp
void activeID(int delta) {
    const int n = static_cast<int>(searchNum);
    if (searchedStatus || searchCmd || n <= 0) {
        return;
    }
    if (delta != 1 && delta != -1) return;
    int idx = static_cast<int>(activeNumInList);
    if (idx >= n) idx = 0;
    idx = (idx + delta + n) % n;
    activeNumInList = static_cast<byte>(idx);
}
```

Dans `pingAll()` (`BOARD_DEV.h`), remettre `activeNumInList = 0` au lancement du scan, après avoir marqué la recherche en cours, et à la fin avant de publier la liste prête. Refuser les commandes de servo pendant la recherche et lorsqu'aucun résultat valide n'existe. Protéger également `getFeedBack`, `handleSTS`, l'OLED et les fonctions ESP-NOW de toute utilisation d'un index invalide. Pour une correction robuste aux accès simultanés, sérialiser scan, lectures et écritures du bus dans une seule tâche (ou employer un mutex commun) ; les simples gardes d'index ne constituent pas une synchronisation complète.

### 5.2 Corriger les bornes de la cible (`CONNECT.h`)

Dans `activeCtrl()`, remplacer les deux cas concernés :

```cpp
case 9:
    if (servotoSet < 250) ++servotoSet;
    break;
case 10:
    if (servotoSet > 0) --servotoSet;
    break;
```

Cette version sature aux bornes 0 et 250, plage choisie pour rester compatible avec l'interface publique. Elle évite le sous-débordement du `byte` lors de `0 - 1`. Elle ne change pas l'EEPROM.

Pour le diagnostic, ajouter temporairement dans ces deux cas un log série de la valeur avant/après. Une seule commande doit produire un seul log et un écart de 1, hors saturation.

### 5.3 Répondre aux requêtes HTTP (`CONNECT.h`)

Dans le gestionnaire `/cmd`, après avoir validé les paramètres et exécuté le dispatch, envoyer une réponse unique :

```cpp
server.send(200, "text/plain", "OK");
```

Utiliser de préférence `server.arg("inputT")` et `server.arg("inputI")` plutôt que de dépendre de l'ordre des paramètres. Vérifier leur présence avec `server.hasArg(...)` et rejeter les valeurs non numériques ou les commandes inconnues (HTTP 400). Pour une commande refusée parce que le scan est en cours, renvoyer par exemple HTTP 409. Ne pas envoyer `OK` si une commande a été refusée ; le statut HTTP ne confirme pas à lui seul une écriture EEPROM ou une réponse servo.

Dans `handleID()`, prévoir aussi une réponse explicite lorsqu'aucune recherche n'a été terminée. Dans `handleSTS()`, afficher `ID to Set` indépendamment du feedback d'un servo, ainsi qu'un état explicite lorsque la liste est vide. Cela facilite le diagnostic même lorsque les moteurs sont débranchés.

### 5.4 Après un changement d'ID

Le code public écrit l'ID mais ne reconstruit pas immédiatement la liste détectée. Demander un nouveau scan après une écriture et vérifier la présence du nouvel ID. Avant toute écriture, n'avoir qu'un seul SC09 connecté ; ne jamais utiliser les IDs de diffusion pour cette opération. Ne modifier aucun ID des douze servos de Noopy.

## 6. Recompiler le firmware SC sous Ubuntu

### 6.1 Préparer les sources et conserver la possibilité de revenir en arrière

Installer Arduino IDE depuis <https://www.arduino.cc/en/software> et Git si nécessaire :

```bash
sudo apt update
sudo apt install git curl
mkdir -p ~/dev
cd ~/dev
git clone https://github.com/waveshare/Servo-Driver-with-ESP32.git
cd Servo-Driver-with-ESP32
git rev-parse HEAD
git switch -c noopy-sc-driver-fix
```

Noter le hash affiché dans le journal du projet. Le dépôt public examiné contient le sketch `ServoDriver/ServoDriver.ino` et les en-têtes associés. Une autre distribution Waveshare peut nommer le sketch `ServoDriverSC.ino` : dans ce cas, conserver les fichiers de cette distribution ensemble et le nom du dossier identique à celui du sketch principal.

Avant de flasher, télécharger et conserver le firmware usine **SC** depuis la documentation Waveshare (lien en section 9). Pour préserver exactement le firmware actuellement installé, on peut aussi réaliser une sauvegarde complète avec esptool, en identifiant d'abord la taille réelle de la flash. Exemple facultatif, avec esptool récent et un driver dont la flash a été confirmée à 4 Mio :

```bash
python3 -m venv ~/dev/esp-flash-venv
source ~/dev/esp-flash-venv/bin/activate
pip install esptool
# Adapter le port après l'avoir identifié (section 7).
python -m esptool --chip esp32 --port /dev/ttyUSB0 flash-id
# Uniquement si la capacité lue est bien 4 Mio :
python -m esptool --chip esp32 --port /dev/ttyUSB0 read-flash \
  0x0 0x400000 ~/dev/servo-driver-original-4MiB.bin
sha256sum ~/dev/servo-driver-original-4MiB.bin
```

Sur esptool 4.x, les sous-commandes correspondantes peuvent s'écrire `flash_id` et `read_flash`. Ne pas supposer la capacité de la flash à partir du WAVEGO Pro. Garder la sauvegarde en local ; elle peut contenir des paramètres Wi-Fi. Une lecture peut échouer si des protections sont actives. Ne pas désactiver les protections pour la forcer.

### 6.2 Installer le support ESP32

Dans Arduino IDE :

- Fichier → Préférences → URL supplémentaires du gestionnaire de cartes : `https://dl.espressif.com/dl/package_esp32_index.json`.
- Outils → Type de carte → Gestionnaire de cartes : rechercher `esp32 by Espressif Systems`.
- Pour ce code ancien, commencer par **1.0.6**, version recommandée par le tutoriel Waveshare. Les versions 3.x ont notamment des signatures de callbacks ESP-NOW différentes. Ne pas choisir automatiquement la version la plus récente pour ce sketch.

### 6.3 Installer les bibliothèques

Télécharger le paquet de dépendances ST/SC depuis le tutoriel officiel en section 9. Extraire les répertoires dans le dossier `libraries` du Sketchbook (souvent `~/Arduino/libraries/`, à confirmer dans Fichier → Préférences).

Les bibliothèques nécessaires au sketch examiné sont :

- `SCServo` : utiliser la version fournie par Waveshare avec le support SCSCL et les méthodes utilisées par ce firmware ; une autre version peut présenter des incompatibilités d'API.
- `Adafruit SSD1306`, `Adafruit GFX Library`, leurs dépendances (notamment `Adafruit BusIO` selon version) ;
- `Adafruit NeoPixel`.

Éviter les installations en double de `SCServo`. Les bibliothèques Wi-Fi, WebServer, Wire et ESP-NOW sont fournies par le support ESP32. Relancer Arduino IDE après une installation manuelle.

### 6.4 Vérifier que le firmware cible bien la série SC

Ouvrir `ServoDriver/ServoDriver.ino`. Dans `STSCTRL.h`, vérifier que la section SC est active et que la section ST est commentée. Les éléments caractéristiques sont :

```cpp
#define CTRL_SC_SERVO
SCSCL st;
int SERVO_TYPE_SELECT = 2;
```

Le dépôt public examiné contient déjà cette sélection SC. Le bus de servos doit rester à 1 Mbit/s sur RX 18/TX 19. Ne pas mélanger le firmware SC09 avec celui des ST3215, dont la représentation de position et le protocole de registre diffèrent. Ne pas modifier ici les limites angulaires ni le mode moteur ; ces paramètres sont hors du périmètre du diagnostic.

Appliquer les modifications de la section 5, puis vérifier les différences :

```bash
git diff -- ServoDriver
git diff --check
```

### 6.5 Paramètres Arduino IDE et compilation

| Paramètre | Choix initial |
|---|---|
| Type de carte | ESP32 Dev Module |
| CPU Frequency | 240 MHz |
| Flash Size | À confirmer sur le module (4 MB uniquement si confirmé) |
| Partition Scheme | Huge APP, si compatible avec la flash réelle |
| Upload Speed | 115200 pour un premier essai fiable ; augmenter ensuite si nécessaire |
| PSRAM | Le tutoriel générique Waveshare recommande Enabled ; vérifier la présence réelle de PSRAM. Sur le module ESP32-WROOM-32 annoncé pour le driver externe, la PSRAM n'est normalement pas intégrée : utiliser Disabled si absente |

Conserver les autres réglages par défaut de la cible si aucune consigne spécifique à la révision matérielle n'est disponible. Cliquer sur **Vérifier** (✓). Corriger toute erreur avant le flash. Une erreur sur `esp_now_recv_cb_t` indique notamment une incompatibilité de version du support ESP32 ; une erreur sur `SCSCL` ou `WritePosEx` peut indiquer une mauvaise version de SCServo.

## 7. Téléverser uniquement sur le driver externe

**Ne pas flasher la carte mère de Noopy.** Débrancher le driver du bus de servos et de son alimentation de puissance avant toute programmation ; ne laisser que l'USB-C vers le PC avec un câble de données. Le robot reste hors de ce montage.

Identifier le port en comparant la liste avant et après connexion :

```bash
ls /dev/ttyUSB* /dev/ttyACM* 2>/dev/null
ls -l /dev/serial/by-id/ 2>/dev/null
```

Si l'accès au port est refusé sous Ubuntu, vérifier le groupe du périphérique (`ls -l /dev/ttyUSB0`) ; typiquement :

```bash
sudo usermod -aG dialout "$USER"
```

Fermer puis rouvrir la session pour appliquer le groupe. Fermer aussi le moniteur série ou tout programme utilisant le même port.

Dans Arduino IDE, sélectionner le port identifié dans **Outils → Port**, puis cliquer sur **Téléverser** (→). En cas de blocage sur `Connecting...`, essayer la séquence BOOT/EN seulement si ces boutons existent sur cette révision : maintenir BOOT, appuyer puis relâcher EN/RESET, et relâcher BOOT lorsque la connexion de programmation est engagée. Vérifier aussi câble, port et vitesse avant de réessayer.

Après succès, redémarrer si nécessaire. Vérifier l'écran OLED et le réseau Wi-Fi. L'ouverture de l'interface du driver externe ne doit pas être assimilée au démarrage de `app.py` de Noopy. Rester en mode Normal, sans ESP-NOW, sans Serial Forwarding et sans commande de mouvement pour les tests initiaux.

## 8. Validation sur banc et intégration future

| Test | Résultat attendu |
|---|---|
| Driver seul, interface ouverte | Interface accessible ; absence de servo indiquée proprement |
| Un seul clic `ID to Set+` / `-` | Variation de ±1 hors saturation ; une requête et une réponse HTTP |
| Cible 0 puis `-` | Reste à 0, aucun sous-débordement |
| Deux SC09 avec les IDs actuels 60 et 70 | Les deux IDs apparaissent dans la liste |
| Sélection `+` / `-` | Passage 60 → 70 → 60, rebouclage dans les deux sens |
| Nouveau scan après réduction du nombre de servos | Index valide ou état sans servo |
| Scan après redémarrage avec ID 61 | Servo détecté si le câblage, le débit et l'alimentation sont corrects |
| Changement de l'ID 70 vers 61 (après les tests précédents, uniquement ce servo connecté) | Le scan détecte 61 au lieu de 70 ; persistance après extinction |
| Reconnexion des deux servos de la tourelle | IDs 60 et 61 détectés et sélectionnables séparément |

Pour alimenter les SC09 pendant les tests, vérifier les tensions admissibles des deux équipements ; utiliser une source stabilisée de 6 V compatible avec le driver et le servo, et suffisamment dimensionnée. Ne pas appliquer une batterie 2S directement à un SC09 prévu pour 4–6 V. Effectuer les branchements hors tension et maintenir les actionneurs hors du mécanisme.

### 8.1 Finaliser la configuration des deux SC09 de la tourelle

1. Hors tension, brancher uniquement le servo actuellement configuré à 70 sur le driver externe. Vérifier son ID par une recherche.
2. Après avoir corrigé ou contourné le problème du pas de 10, choisir la cible 61 avec `ID to Set`, puis utiliser `Set New ID` une seule fois.
3. Effectuer un nouveau scan, puis couper et rétablir l'alimentation pour confirmer que 61 est enregistré. Ne pas modifier le servo déjà configuré à 60.
4. Hors tension, connecter ensemble les deux SC09 au driver externe via le SCS-Y4-2012, après vérification de son brochage. Rechercher les servos et vérifier que 60 et 61 apparaissent, puis tester la sélection dans les deux sens sans lancer de mouvement.

### 8.2 Installer le SCS-Y4-2012 dans Noopy

Le schéma suivant est **fonctionnel** : il ne présume ni du nombre exact de ports libres, ni du point physique où la dérivation pourra être insérée. Ces éléments restent à inspecter sur le robot.

```text
Raspberry Pi
    |
    | UART 115 200 bauds
    v
ESP32 de Noopy (WAVEGO Pro)
    |
    | Bus servo TTL half-duplex, 1 Mbit/s
    | DATA / VCC / GND
    +------------------ 12 SC09 des jambes (IDs inchangés)
    |
    +--- SCS-Y4-2012 (à installer dans le robot)
             +--------- SC09 tourelle 1, ID 60
             +--------- SC09 tourelle 2, ID 61
```

L'adaptateur est destiné à servir de dérivation passive du bus, et non de contrôleur ou de régulateur d'alimentation. Avant toute connexion :

- Robot et driver externe hors tension : identifier au multimètre la continuité des lignes DATA, VCC et GND entre les ports du SCS-Y4-2012 et vérifier l'absence de court-circuit entre ces lignes. Ne pas se fier uniquement à la couleur des fils ou à la forme des prises.
- Repérer un raccordement libre sur le bus des jambes ou insérer la dérivation sur une liaison existante en préservant la continuité de cette liaison. Vérifier que les connecteurs et leur brochage sont compatibles.
- Mesurer la tension réelle du bus de Noopy et confirmer que la capacité du régulateur, du câblage et de l'adaptateur est suffisante pour deux SC09 supplémentaires. Avec l'hypothèse de 1 A de courant de blocage par SC09, l'ajout représente jusqu'à environ 2 A supplémentaires dans ce scénario. La capacité de la carte mère et de l'adaptateur n'est pas confirmée.
- Si une alimentation séparée est nécessaire, ne partager que DATA et GND entre les groupes, en isolant leurs VCC et en vérifiant la compatibilité des niveaux logiques. Ne jamais mettre directement en parallèle les sorties de deux alimentations non prévues à cet effet.
- Fixer l'adaptateur dans le châssis avec une isolation électrique et un maintien mécanique appropriés ; éloigner les câbles des articulations et des pièces mobiles. Vérifier l'absence de conflit d'ID avec les autres périphériques.

Ne jamais relier le driver externe au bus actif de Noopy : cela créerait deux maîtres sur le même bus half-duplex. Après intégration, la vérification des IDs doit être effectuée depuis l'ESP32 de Noopy avec un mécanisme de lecture adapté au firmware, sans commande de mouvement ni écriture de configuration des douze jambes.

### 8.3 Commande ultérieure de la tourelle

Le micrologiciel WAVEGO Pro présent dans le dépôt pilote les douze jambes par `Serial1` à 1 Mbit/s (RX 18 / TX 19). Le lien Raspberry Pi–ESP32 à 115 200 bauds est distinct. En principe, les IDs 60 et 61 peuvent être adressés sur le même bus par la bibliothèque SCServo ; la prise en charge par les commandes de haut niveau de la tourelle doit toutefois être vérifiée dans le micrologiciel effectivement flashé.

Vérifier notamment la correspondance des IDs avec les axes pan/tilt et la prise en charge éventuelle de `T:133` dans le firmware WAVEGO Pro. La présence de cette commande dans le client Python ne prouve pas sa prise en charge par l'ESP32. Le paramètre `module_type: 0` décrit l'absence de module supérieur déclaré et non les jambes ; ne pas le modifier avant d'avoir confirmé la chaîne de commande appropriée. Le `T:103` du WAVEGO Pro est prévu pour le mode assemblage et ne constitue pas une méthode validée pour le pilotage normal du robot.

Avant tout essai de mouvement, sécuriser la tourelle et les jambes, vérifier les limites mécaniques, et avertir l'utilisateur. Ne pas démarrer `app.py` simplement pour tester la connectivité : son initialisation peut envoyer des consignes de mouvement.

## 9. Sources et traçabilité

Code public consulté le 8 décembre 2026 (branche `main`, susceptible d'évoluer) :

- [Dépôt Waveshare Servo-Driver-with-ESP32](https://github.com/waveshare/Servo-Driver-with-ESP32)
- [CONNECT.h — sélection, commandes et serveur HTTP](https://github.com/waveshare/Servo-Driver-with-ESP32/blob/main/ServoDriver/CONNECT.h)
- [WEBPAGE.h — interface et requêtes JavaScript](https://github.com/waveshare/Servo-Driver-with-ESP32/blob/main/ServoDriver/WEBPAGE.h)
- [STSCTRL.h — variables, mode SC, EEPROM](https://github.com/waveshare/Servo-Driver-with-ESP32/blob/main/ServoDriver/STSCTRL.h)
- [BOARD_DEV.h — scan et écran OLED](https://github.com/waveshare/Servo-Driver-with-ESP32/blob/main/ServoDriver/BOARD_DEV.h)
- [ServoDriver.ino — configuration générale](https://github.com/waveshare/Servo-Driver-with-ESP32/blob/main/ServoDriver/ServoDriver.ino)

Documentation :

- [Waveshare — Servo Driver with ESP32](https://www.waveshare.com/wiki/Servo_Driver_with_ESP32) : ressources, firmware usine SC/ST et usage Web.
- [Waveshare — SC09 Servo](https://www.waveshare.com/wiki/SC09_Servo) : spécifications et ressources SC.
- [Waveshare — Arduino IDE pour le driver série ST/SC](https://docs.waveshare.com/ST3215_Servo/Arduino-Use) : dépendances, support ESP32 1.0.6, configuration et flash. Le tutoriel utilise un exemple ST ; pour ce projet, compiler la variante SC.
- [Waveshare — fiche matérielle du driver externe](https://www.waveshare.com/product/modules/servo-driver-with-esp32.htm) : module annoncé et alimentation.

**Conclusion :** les deux SC09 de la tourelle sont actuellement configurés à 60 et 70. Il reste à obtenir 61 pour le second, à vérifier la sélection individuelle des deux servos puis à valider le raccordement du SCS-Y4-2012 dans Noopy. Le code public présente des défauts corrigeables de gestion d'index et de réponse HTTP, mais la cause exacte du pas de 10 et de l'échec de `ID Select+` reste à établir par les tests HTTP et la comparaison avec le firmware réellement installé. Les correctifs et la procédure ci-dessus n'ont pas été compilés ni testés physiquement.

## 10. Remarque annexe — borne de recherche des IDs dans le code public

Le driver utilisé détecte effectivement des IDs supérieurs à 20, selon l'utilisateur. **La borne de recherche à 20 n'est donc pas retenue comme cause des deux problèmes observés.**

Dans `ServoDriver.ino`, le code public initialise `MAX_ID` à 20. Cependant, `setID()` dans `STSCTRL.h` peut augmenter cette borne en RAM lorsqu'un nouvel ID supérieur est programmé. Un autre firmware peut également avoir une borne de démarrage différente. La valeur de `MAX_ID` peut être consultée sur l'OLED pendant un scan dans la version publique.

Uniquement en cas de recompilation de cette version publique, et si nécessaire pour retrouver les IDs 60 et 61 dès le démarrage, il est possible de choisir une borne couvrant ces valeurs, par exemple :

```cpp
int MAX_ID = 100;
```

Ce réglage facultatif couvre aussi l'ID provisoire 70 et les IDs des jambes. Ne pas augmenter arbitrairement la borne jusqu'à 253 sans vérifier les tailles des tableaux : plusieurs tableaux publics ont 253 éléments (indices 0 à 252), tandis que le scan emploie une borne inclusive. Cette remarque est indépendante du diagnostic de l'incrémentation et de la sélection.
