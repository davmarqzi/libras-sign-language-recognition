import os
import cv2
import numpy as np
import mediapipe as mp
from tqdm import tqdm

RAW_DIR = "data/raw"
OUT_DIR = "data/landmarks"
MODEL_PATH = "models/holistic_landmarker.task"

# Inicializa o MediaPipe (modo vídeo)
options = mp.tasks.vision.HolisticLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=mp.tasks.vision.RunningMode.VIDEO
)

os.makedirs(OUT_DIR, exist_ok=True)
videos = [f for f in os.listdir(RAW_DIR) if f.endswith(('.mp4', '.avi', '.mov'))]

if not videos:
    print(f"Nenhum vídeo encontrado em {RAW_DIR}.")
else:
    for video in tqdm(videos, desc="Processando"):
        cap = cv2.VideoCapture(os.path.join(RAW_DIR, video))
        frames = []
        
        with mp.tasks.vision.HolisticLandmarker.create_from_options(options) as landmarker:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret: break
                
                # 1. MediaPipe processa o frame
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                res = landmarker.detect_for_video(mp_img, int(cap.get(cv2.CAP_PROP_POS_MSEC)))
                
                # 2. Extrai e normaliza as mãos (se não houver mão, preenche com zeros)
                frame_data = []
                for hand in [res.left_hand_landmarks, res.right_hand_landmarks]:
                    if hand:
                        coords = np.array([[lm.x, lm.y, lm.z] for lm in hand])
                        coords -= coords[0] # Centraliza no pulso
                        frame_data.extend((coords / np.linalg.norm(coords[9])).flatten()) # Escala pelo tamanho
                    else:
                        frame_data.extend([0.0] * 63) # 21 pontos * x,y,z
                
                frames.append(frame_data)
        
        cap.release()
        if frames:
            np.save(os.path.join(OUT_DIR, os.path.splitext(video)[0] + ".npy"), np.array(frames, dtype=np.float32))
