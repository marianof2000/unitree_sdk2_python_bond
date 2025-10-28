import cv2
import mediapipe as mp
import numpy as np
from unitree_sdk2py.core.channel import ChannelFactoryInitialize
from unitree_sdk2py.go2.video.video_client import VideoClient

# Inicializa la conexión con el robot
ChannelFactoryInitialize(0)
video_client = VideoClient()
video_client.SetTimeout(3.0)
video_client.Init()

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
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=2, min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

if __name__ == "__main__":
    print("Presiona ESC para salir.")

    # Abre una única ventana para mostrar el video
    cv2.namedWindow("Detección de Mano con MediaPipe", cv2.WINDOW_NORMAL)

    try:
        while True:
            frame = get_camera_frame()
            if frame is not None:
                # Convierte el frame de BGR a RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # Procesa el frame para detectar manos
                results = hands.process(rgb_frame)

                # Si se detectan manos, dibuja los landmarks
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                # Muestra el frame procesado en la misma ventana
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
        cv2.destroyAllWindows()
        print("Programa terminado.")
