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


## lancer des commandes à l'aide du serveur HTTP

Après modification du script http\_simple\_ctrl.py, on peut lancer des commandes à partir de ce script sans passer par l'interface web telle que décrite ci-dessus. Pour ceci :

```sh
cd ~/wavego_pro/ugv_rpi
python3 http_simple_ctrl.py raspberrypi.local
--> input your json cmd: {"T":1,"L":0.5,"R":0.5} # Le robot va tout droit avec cette commande
```


