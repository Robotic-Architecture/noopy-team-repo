import argparse
import json
import time

import requests

speed=0.2
long_time=20.0
short_time=10.0
IP='172.19.147.110'

def move_forward(url, speed,time):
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
    print(f"Avance pendant {time:g} seconde(s)...")
    time.sleep(time)

def rotate_90_L(url):
    speed=0.2
    time=7.0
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
    print(f"Tourne pendant {time:g} seconde(s)...")
    time.sleep(time)

def main():


    url = f"http://{IP}:5000/send_command"
    try:

        move_forward(url, speed,short_time)
        
        rotate_90_L(url)

        move_forward(url, speed,long_time)

        rotate_90_L(url)

        move_forward(url, speed,short_time)

        rotate_90_L(url)

        move_forward(url, speed,long_time)

        rotate_90_L(url)

    finally:
        move_forward(url, 0,0)
        print("Arrêt demandé.")


if __name__ == "__main__":
    main()
