import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import cv2
import numpy as np
import mediapipe as mp
import tensorflow as tf
import os
from config import MODELS_DIR, SEQUENCE_LENGTH

# Carrega o cérebro da IA
model = tf.keras.models.load_model(os.path.join(MODELS_DIR, "modelo_libras.keras"))
classes = ["oi", "tchau"]

# Configura o MediaPipe
options = mp.tasks.vision.HolisticLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path="models/holistic_landmarker.task"),
    running_mode=mp.tasks.vision.RunningMode.VIDEO
)

cap = cv2.VideoCapture(0)
sequence = []

with mp.tasks.vision.HolisticLandmarker.create_from_options(options) as landmarker:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break

        # Processa a imagem da webcam
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        res = landmarker.detect_for_video(mp_img, int(cap.get(cv2.CAP_PROP_POS_MSEC)))

        # Extrai e normaliza as mãos
        frame_data = []
        for hand in [res.left_hand_landmarks, res.right_hand_landmarks]:
            if hand:
                coords = np.array([[lm.x, lm.y, lm.z] for lm in hand])
                coords -= coords[0]
                frame_data.extend((coords / np.linalg.norm(coords[9])).flatten())
            else:
                frame_data.extend([0.0] * 63)

        sequence.append(frame_data)
        sequence = sequence[-SEQUENCE_LENGTH:] # Mantém os últimos 30 frames

        # Se tiver frames suficientes, faz a previsão
        if len(sequence) == SEQUENCE_LENGTH:
            prediction = model.predict(np.expand_dims(sequence, axis=0), verbose=0)
            class_idx = np.argmax(prediction)
            prob = prediction[0][class_idx]

            # Mostra na tela se tiver mais de 80% de certeza
            if prob > 0.8:
                text = f"{classes[class_idx].upper()} ({prob*100:.0f}%)"
                cv2.putText(frame, text, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)

        cv2.imshow('Tradutor de Libras', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()
