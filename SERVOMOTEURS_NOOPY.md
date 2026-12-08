# Commande des servomoteurs de Noopy

Constat établi le 8 décembre 2026 par lecture du code et de la configuration de `ws@noopy.local`. **Aucune commande de mouvement n'a été envoyée et aucun essai physique n'a été effectué.**

## État constaté

- Le programme est `/home/ws/wavego_pro/ugv_rpi/app.py` ; sa configuration est `/home/ws/wavego_pro/ugv_rpi/config.yaml`.
- `base_config.module_type` vaut `0` : aucun module supérieur déclaré (`1` = bras, `2` = tourelle pan/tilt). Ce paramètre ne décrit **pas** les jambes du quadrupède.
- Aucun processus Python de contrôle et aucune écoute TCP sur les ports `5000` et `8888` n'étaient actifs lors de l'inspection.
- Les lignes `@reboot` du crontab de `ws` pour l'application et Jupyter sont commentées. Le lancement de l'application n'est donc pas automatique dans cette configuration.
- Le code local du dépôt et le code du robot sont identiques pour `app.py` et `base_ctrl.py` (SHA-256 vérifiés).

## Chemin de commande

Le Raspberry Pi transmet des objets JSON terminés par un saut de ligne à l'ESP32 via l'UART à `115200` bauds. `app.py` ouvre `/dev/serial0` sur un Raspberry Pi autre que le Pi 5 et `/dev/ttyAMA0` sur Pi 5. Sur ce robot, `/dev/serial0` pointe vers `/dev/ttyAMA10`. La classe `BaseController` dans `base_ctrl.py` met les objets en file puis les écrit sur le port série.

Si une tourelle pan/tilt est présente, la méthode Python est `base.gimbal_ctrl(x, y, vitesse, acceleration)` ; elle envoie :

```json
{"T":133,"X":0,"Y":0,"SPD":200,"ACC":10}
```

`X` est l'angle horizontal en degrés, de `-180` à `180`. `Y` est l'angle vertical ; la documentation du jeu de commandes donne `-30` à `90` degrés, tandis que le tutoriel pan/tilt mentionne `-45` à `90`. Employer la plage conservatrice `-30` à `90` tant que le matériel n'est pas confirmé. `SPD=0` signifie la vitesse maximale et `ACC=0` l'accélération maximale selon le tutoriel ; choisir des valeurs positives adaptées au matériel pour un essai prudent.

Autre méthode : `base.gimbal_base_ctrl(x, y, vitesse)` envoie `T:141` pour un déplacement continu (`-1`, `0`, `1` par axe ; `2,2` demande le retour au centre). La commande de déplacement continu nécessite un arrêt explicite et ne convient pas à un premier essai sans surveillance.

L'interface Web, si `app.py` tourne, est sur `http://noopy.local:5000`. Son client émet l'événement `json` dans l'espace Socket.IO `/json` avec le même objet `T:133`. Le serveur le relaie à l'ESP32. Le navigateur envoie aussi une commande `T:1` à la connexion, ce qui impose de traiter l'ouverture de l'interface comme une interaction avec le robot.

## Commandes de configuration des servos

`bus_servo_torque_lock(id, cmd)` utilise `T:210`, `bus_servo_id_set(raw, new)` utilise `T:501`, et `bus_servo_mid_set(id)` utilise `T:502`. L'ID `255` est une adresse de diffusion. Le changement d'ID et le réglage du milieu modifient la configuration matérielle ; ne pas les utiliser pour simplement orienter la tourelle.

## Servos des jambes : clarification du 8 décembre 2026

Le dépôt contient aussi le micrologiciel WAVEGO Pro dans `wavego_pro/wavego_pro_platformio/WAVEGO_Pro_PlatformIO/src/`. Les fichiers `Config.h`, `BodyCtrl.h` et `main.cpp` sont identiques sur le PC et le robot. Cela ne prouve pas à lui seul que cette version est effectivement flashée dans l'ESP32 ; aucune commande de mouvement ni requête au bus servo n'a été effectuée pour le confirmer.

Le micrologiciel définit 12 servos, trois par jambe. Les IDs sont :

| Jambe (`leg`) | Position | Hanche H | Articulation A | Articulation B |
| --- | --- | ---: | ---: | ---: |
| 1 | avant gauche | 51 | 53 | 52 |
| 2 | arrière gauche | 43 | 41 | 42 |
| 3 | avant droite | 21 | 23 | 22 |
| 4 | arrière droite | 33 | 31 | 32 |

Les servos des jambes sont commandés par un **bus série UART** dédié : `BodyCtrl::init()` ouvre `Serial1` à `1 000 000` bauds sur RX 18 / TX 19, et la bibliothèque `SCServo` adresse chaque servo par son ID. Le lien Raspberry Pi–ESP32 à `115 200` bauds est un autre UART. Les noms `ServoMiddlePWM` et `GoalPWM` désignent des valeurs de position dans le code ; ils n'impliquent pas une sortie PWM séparée par servo.

La commande directe d'un servo est `{"T":103,"id":21,"goal":511,"time":0,"spd":0}` ; `id` désigne le servo, `goal` une position brute et `time`/`spd` règlent le mouvement. Il s'agit ici d'un **exemple de format uniquement**, non exécuté. `main.cpp` la transmet à `BodyCtrl::singleServoCtrl`, qui appelle `sc.WritePos(id, pos, duration, speed)`.

Pour déplacer une jambe par sa position cartésienne avec les trois servos coordonnés, la commande est `{"T":113,"leg":1,"x":16,"y":90,"z":25}`. Elle calcule les angles des trois articulations de la jambe indiquée. Elle n'est pas équivalente à une commande indépendante de chaque servo.

La [documentation officielle WAVEGO Pro](https://www.waveshare.com/wiki/WAVEGO_Pro) réserve `T:103` au mode assemblage (liaison G15–3,3 V) et déconseille son usage pour bouger le robot assemblé : les articulations sont contraintes mécaniquement. Le code `main.cpp` appelle en continu `bodyCtrl.robotCtrl()`, qui peut réécrire les positions des 12 servos. Il faut donc considérer `T:103` comme une capacité du micrologiciel, pas comme une méthode validée pour piloter durablement une articulation de Noopy en marche. Ne pas changer les IDs ni les positions zéro pour tester cette capacité.

## Avant tout essai

Prévenir l'utilisateur **avant** toute commande susceptible de déplacer le robot ou ses servos. Vérifier la présence de la tourelle ou du bras et la valeur voulue de `module_type`. Démarrer `app.py` peut déjà provoquer un mouvement : dans son bloc principal, il envoie `gimbal_ctrl(0, 0, 200, 10)` pour toute valeur de `module_type` autre que `1`, y compris `0`, puis il initialise le microcontrôleur. Il ne faut donc pas démarrer l'application comme simple test de connectivité sans cet avertissement.

## Journal des modifications

- 2026-12-08 : création de ce document sur le PC et de sa copie `/home/ws/SERVOMOTEURS_NOOPY.md` sur le robot. Aucun code, paramètre, service ou servo modifié.
- 2026-12-08 : ajout des commandes et IDs des servos des jambes, et précision que `module_type: 0` ne concerne que le module supérieur. Même correction copiée sur le robot ; aucun essai physique ni changement de configuration.
- 2026-12-08 : ajout de la distinction entre l'UART Raspberry Pi–ESP32 et le bus série des servos ; déplacement de la documentation locale dans `noopy-team-repo`, conformément à la demande, et suppression de l'ancienne copie locale dans `Noopy`. La copie du robot reste dans `/home/ws/SERVOMOTEURS_NOOPY.md` car aucun clone de `noopy-team-repo` n'y est présent ; elle est synchronisée avec ce document. Aucun code ni paramètre du robot modifié.
