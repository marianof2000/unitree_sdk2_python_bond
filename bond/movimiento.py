import cv2
import mediapipe as mp
import numpy as np
from unitree_sdk2py.core.channel import ChannelFactoryInitialize
from unitree_sdk2py.go2.video.video_client import VideoClient
from unitree_sdk2py.go2.sport.sport_client import SportClient

# Inicializa la conexión con el robot
ChannelFactoryInitialize(0)

# Inicialización del cliente Video
video_client = VideoClient()
video_client.SetTimeout(3.0)
video_client.Init()

# Inicialización del cliente Sport
sport_client = SportClient()
sport_client.SetTimeout(3.0)
sport_client.Init()

# Variables de movimiento
linear_speed = 0.2  # Velocidad lineal base
angular_speed = 0.3  # Velocidad angular base
threshold_x = 0.4  # Umbral para considerar un movimiento horizontal
threshold_y = 0.4  # Umbral para acercarse/alejarse

def get_camera_frame():
    """
    Obtiene un frame de la cámara del perro robot.
    """
    code, data = video_client.GetImageSample()
    if code == 0:
        image_data = np.frombuffer(bytes(data), dtype=np.uint8)
        frame = cv2.imdecode(image_data, cv2.IMREAD_COLOR)
        return frame
    else:
        print("Error al obtener la imagen.")
        return None


# Inicialización de MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1, min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

def move_robot_based_on_hand(x_norm, y_norm):
    """
    Mueve el robot en función de la posición normalizada de la mano.
    """
    vx = 0.0  
    vyaw = 0.0  

    # Movimiento hacia adelante/atrás basado en la posición y_norm
    if y_norm > (0.5 + threshold_y):
        vx = -linear_speed  # Alejarse (hacia atrás)
    elif y_norm < (0.5 - threshold_y):
        vx = linear_speed  # Acercarse (hacia adelante)

    # Rotación basada en la posición x_norm
    if x_norm < (0.5 - threshold_x):
        vyaw = angular_speed  # Girar a la izquierda
    elif x_norm > (0.5 + threshold_x):
        vyaw = -angular_speed  # Girar a la derecha

    try:
        sport_client.Move(vx=vx, vy=0.0, vyaw=vyaw)
        print(f"Moviendo robot: vx={vx}, vyaw={vyaw}")
    except Exception as e:
        print("Error enviando el comando de movimiento:", e)

if __name__ == "__main__":
    print("Presiona ESC para salir.")

    # Abre una ventana para mostrar el video
    cv2.namedWindow("Detección de Mano con MediaPipe", cv2.WINDOW_NORMAL)

    try:
        while True:
            frame = get_camera_frame()
            if frame is not None:
                # Convierte el frame de BGR a RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # Procesa el frame para detectar manos
                results = hands.process(rgb_frame)

                # Si se detecta una mano
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        # Dibujar los landmarks en la imagen
                        mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                        # Calcular la posición normalizada de la mano
                        x_norm = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST].x
                        y_norm = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST].y

                        # Mover el robot basado en la posición de la mano
                        move_robot_based_on_hand(x_norm, y_norm)

                # Mostrar el frame procesado
                cv2.imshow("Detección de Mano con MediaPipe", frame)

            # Salir al presionar ESC
            if cv2.waitKey(1) & 0xFF == 27:
                break

    except Exception as e:
        print(f"Error durante la ejecución: {e}")
    finally:
        # Limpieza final
        hands.close()
        video_client.Close()
        sport_client.Close()
        cv2.destroyAllWindows()
        print("Programa terminado.")
