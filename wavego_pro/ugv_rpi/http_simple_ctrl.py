import argparse
import json
import time

import requests


DEFAULT_DURATION = 3
DEFAULT_SPEED = 0.2
MAX_DURATION = 10
MAX_SPEED = 0.5


def send_speed(url, speed):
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


def main():
    parser = argparse.ArgumentParser(
        description="Fait avancer le robot en ligne droite, puis l'arrête."
    )
    parser.add_argument("ip", help="Adresse IP du robot")
    parser.add_argument(
        "--duration",
        type=float,
        default=DEFAULT_DURATION,
        help=f"Durée du déplacement en secondes (max. {MAX_DURATION})",
    )
    parser.add_argument(
        "--speed",
        type=float,
        default=DEFAULT_SPEED,
        help=f"Vitesse des roues (max. {MAX_SPEED})",
    )
    args = parser.parse_args()

    if not 0 < args.duration <= MAX_DURATION:
        parser.error(f"--duration doit être entre 0 et {MAX_DURATION} secondes")
    if not 0 < args.speed <= MAX_SPEED:
        parser.error(f"--speed doit être entre 0 et {MAX_SPEED}")

    url = f"http://{args.ip}:5000/send_command"
    try:
        send_speed(url, args.speed)
        print(f"Avance pendant {args.duration:g} seconde(s)...")
        time.sleep(args.duration)
    finally:
        send_speed(url, 0)
        print("Arrêt demandé.")


if __name__ == "__main__":
    main()
