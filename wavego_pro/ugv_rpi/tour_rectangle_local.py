import time
from base_ctrl import BaseController

# commande du robot pour faire le tour d'un rectangle en boucle ouverte en local
# s'assurer que app.py est bien éteint avant de lancer ce script, sinon conflit sur le port série

SPEED = 0.2
SHORT_SIDE_TIME = 3.0
LONG_SIDE_TIME = 5.0
TURN_TIME = 1.5


def is_raspberry_pi5():
    with open("/proc/cpuinfo", "r") as cpuinfo:
        return any(
            "Raspberry Pi 5" in line
            for line in cpuinfo
            if line.startswith("Model")
        )


def main():
    serial_device = "/dev/ttyAMA0" if is_raspberry_pi5() else "/dev/serial0"
    base = BaseController(serial_device, 115200)

    route = (
        (SPEED, SPEED, SHORT_SIDE_TIME, "petit cote"),
        (-SPEED, SPEED, TURN_TIME, "virage a gauche"),
        (SPEED, SPEED, LONG_SIDE_TIME, "grand cote"),
        (-SPEED, SPEED, TURN_TIME, "virage a gauche"),
        (SPEED, SPEED, SHORT_SIDE_TIME, "petit cote"),
        (-SPEED, SPEED, TURN_TIME, "virage a gauche"),
        (SPEED, SPEED, LONG_SIDE_TIME, "grand cote"),
        (-SPEED, SPEED, TURN_TIME, "virage a gauche"),
    )

    try:
        for left_speed, right_speed, duration, step_name in route:
            print(f"{step_name} pendant {duration:g} seconde(s)")
            base.base_speed_ctrl(left_speed, right_speed)
            time.sleep(duration)
            
    finally:
        base.base_speed_ctrl(0, 0)
        time.sleep(0.1)
        base.gimbal_dev_close()
        print("Arret demande.")


if __name__ == "__main__":
    main()
