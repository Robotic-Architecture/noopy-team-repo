# Noopy
Noopy team

## accès au robot:

Le robot se connecte automatiquement à iot si le réseau est disponible.

Sinon il crée son propre réseau nommé Noopy (mdp: 1234567890)

- Pour un contrôle basique: accès à l'interface web
--> taper dans la barre de recherche [IP]:5000

- accès ssh:

```bash
ssh ws@noopy.local

mdp = ws
```

Si `noopy.local` n'est pas résolu, essayer `raspberrypi.local`.

Pour arrêter l'exécution de `app.py`, depuis la Raspberry :

```bash
crontab -e
```

Commenter la première ligne démarrant `app.py` au démarrage du robot, puis redémarrer :

```bash
sudo reboot
```

## lancer des commandes à l'aide du serveur HTTP

Le script `http_ctrl.py` définit les fonctions de contrôle du robot via des requêtes HTTP.

## Jalon 2 : tour du terrain rectangulaire en boucle ouverte

V1 : contrôle par requête HTTP et envoi des commandes JSON

```bash
python3 tour_rectangle.py
```

V2 : script Python autonome, à copier dans le dossier du robot contenant `base_ctrl.py`. Depuis ce dossier, lancer sur la Raspberry :

```bash
python3 tour_rectangle_local.py
```

Cette version utilise directement le port série du robot (sans HTTP). Arrêter `app.py` avant de la lancer, car ce dernier utilise le même port série. Les durées et la vitesse sont configurables en haut de `tour_rectangle_local.py`.
