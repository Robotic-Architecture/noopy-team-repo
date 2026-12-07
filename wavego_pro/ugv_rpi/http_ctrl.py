import json
import time

import requests

# Fonctions de contrôle du robot par requêtes HTTP et envoi via commandes JSON


def move_forward(url, speed, duration):
    command = json.dumps(
        {"T": 1, "L": speed, "R": speed},
        separators=(",", ":"),
    )
    response = requests.post(
        url,
        data={"command": f"base -c {command}"},
        timeout=3,
    )
    response.raise_for_status()
    print(response.text)
    print(f"Avance pendant {duration:g} seconde(s)...")
    time.sleep(duration)


def rotate_90_L(url):
    speed=0.2
    duration=7.0
    command = json.dumps(
        {"T": 1, "L": -speed, "R": speed},
        separators=(",", ":"),
    )
    response = requests.post(
        url,
        data={"command": f"base -c {command}"},
        timeout=3,
    )
    response.raise_for_status()
    print(response.text)
    print(f"Tourne pendant {duration:g} seconde(s)...")
    time.sleep(duration)
