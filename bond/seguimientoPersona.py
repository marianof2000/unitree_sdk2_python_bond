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
threshold_x = 0.3  # Umbral para considerar un movimiento horizontal
threshold_y = 0.3  # Umbral para acercarse/alejarse

# Inicialización de MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_drawing = mp.solutions.drawing_utils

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

def get_pose_coordinates(frame):
    """
    Detecta el cuerpo humano y devuelve las coordenadas del centro.
    """
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(rgb_frame)

    if results.pose_landmarks:
        # Calcular el centro del cuerpo basado en hombros
        left_shoulder = results.pose_landmarks.landmark[mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = results.pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_SHOULDER]
        x_center = (left_shoulder.x + right_shoulder.x) / 2
        y_center = (left_shoulder.y + right_shoulder.y) / 2
        return x_center, y_center
    return None, None

def move_robot_based_on_pose(x_norm, y_norm):
    """
    Mueve el robot en función de la posición normalizada del cuerpo.
    """
    vx = 0.0  # Velocidad lineal
    vyaw = 0.0  # Velocidad angular

    # Movimiento hacia adelante/atrás basado en la posición y_norm
    if y_norm is not None and y_norm > (0.5 + threshold_y):
        vx = -linear_speed  # Alejarse (hacia atrás)
    elif y_norm is not None and y_norm < (0.5 - threshold_y):
        vx = linear_speed  # Acercarse (hacia adelante)

    # Rotación basada en la posición x_norm
    if x_norm is not None and x_norm < (0.5 - threshold_x):
        vyaw = angular_speed  # Girar a la izquierda
    elif x_norm is not None and x_norm > (0.5 + threshold_x):
        vyaw = -angular_speed  # Girar a la derecha

    try:
        sport_client.Move(vx=vx, vy=0.0, vyaw=vyaw)
        print(f"Moviendo robot: vx={vx}, vyaw={vyaw}")
    except Exception as e:
        print("Error enviando el comando de movimiento:", e)

if __name__ == "__main__":
    print("Presiona ESC para salir.")

    # Abre una ventana para mostrar el video
    cv2.namedWindow("Seguimiento de Persona con MediaPipe", cv2.WINDOW_NORMAL)

    try:
        while True:
            frame = get_camera_frame()
            if frame is not None:
                # Obtener coordenadas del centro del cuerpo
                x_norm, y_norm = get_pose_coordinates(frame)

                # Mover el robot basado en las coordenadas del cuerpo
                move_robot_based_on_pose(x_norm, y_norm)

                # Dibujar los landmarks en la imagen
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = pose.process(rgb_frame)
                if results.pose_landmarks:
                    mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

                # Mostrar el frame procesado
                cv2.imshow("Seguimiento de Persona con MediaPipe", frame)

            # Salir al presionar ESC
            if cv2.waitKey(1) & 0xFF == 27:
                break

    except Exception as e:
        print(f"Error durante la ejecución: {e}")
    finally:
        # Limpieza final
        pose.close()
        video_client.Close()
        sport_client.Close()
        cv2.destroyAllWindows()
        print("Programa terminado.")
