# tour d'un rectangle en boucle ouverte via requêtes HTTP et commandes JSON

from http_ctrl import move_forward, rotate_90_L

speed=0.2
long_time=5
short_time=3

IP='172.19.147.110'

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
