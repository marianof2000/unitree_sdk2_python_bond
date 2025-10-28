from unitree_sdk2py.core.channel import ChannelFactoryInitialize
from unitree_sdk2py.go2.sport.sport_client import SportClient
from pynput import keyboard

# Inicializa ChannelFactory
ChannelFactoryInitialize(0)

# Inicialización del cliente Sport
client = SportClient()
client.SetTimeout(3.0)
client.Init()

# Variables globales para smovimiento
linear_speed = 0.2  # Velocidad lineal (m/s)
angular_speed = 0.5  # Velocidad angular (rad/s)
current_vx = 0.0  # Velocidad lineal actual
current_vyaw = 0.0  # Velocidad angular actual

def send_move_command():
    """
    Envía un comando para mover el robot con las velocidades actuales.
    """
    try:
        client.Move(vx=current_vx, vy=0.0, vyaw=current_vyaw)
        print(f"Comando enviado: vx={current_vx}, vyaw={current_vyaw}")
    except Exception as e:
        print("Error enviando el comando de movimiento:", e)

def stop_robot():
    """
    Envía un comando para detener al robot.
    """
    global current_vx, current_vyaw
    try:
        current_vx = 0.0
        current_vyaw = 0.0
        client.Move(vx=current_vx, vy=0.0, vyaw=current_vyaw)
        print("Comando enviado: el robot se ha detenido.")
    except Exception as e:
        print("Error enviando el comando de detener:", e)

def sit_robot():
    """
    Envía un comando para sentar al robot.
    """
    try:
        client.Sit()
        print("Comando enviado: el robot se está sentando.")
    except Exception as e:
        print("Error enviando el comando de sentar:", e)

def stand_up_robot():
    """
    Envía un comando para poner al robot en pie.
    """
    try:
        client.StandUp()
        print("Comando enviado: el robot se está poniendo en pie.")
    except Exception as e:
        print("Error enviando el comando de ponerse en pie:", e)


def on_press(key):
    """
    Maneja las pulsaciones de teclas.
    """
    global current_vx, current_vyaw
    try:
        if hasattr(key, 'char'):
            if key.char == 'w':
                current_vx = linear_speed  # Adelante
            elif key.char == 's':
                current_vx = -linear_speed  # Atrás
            elif key.char == 'a':
                current_vyaw = angular_speed  # Girar a la izquierda
            elif key.char == 'd':
                current_vyaw = -angular_speed  # Girar a la derecha
            elif key.char == 'q':
                sit_robot()  # Sentar al robot
            elif key.char == 'e':
                stand_up_robot()  # Poner al robot en pie

            send_move_command()
    except AttributeError:
        pass

def on_release(key):
    """
    Maneja la liberación de teclas. Detiene el movimiento en la dirección asociada a la tecla liberada.
    """
    global current_vx, current_vyaw
    try:
        if hasattr(key, 'char'):
            if key.char in ['w', 's']:
                current_vx = 0.0  # Detener movimiento lineal
            elif key.char in ['a', 'd']:
                current_vyaw = 0.0  # Detener rotación

            send_move_command()

        # Detiene el programa si se presiona ESC
        if key == keyboard.Key.esc:
            return False
    except AttributeError:
        pass

# Main
if __name__ == "__main__":
    print("Control del robot con teclas:")
    print("  W/A/S/D: Movimiento")
    print("  Q: Sentar al robot")
    print("  E: Poner al robot en pie")
    print("  ESC: Salir")
    try:
        with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
            listener.join()
    finally:
        # Detenemos al robot al finalizar
        stop_robot()
        print("Cliente cerrado.")
