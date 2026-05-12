import cv2
import numpy as np
import mediapipe as mp
import tensorflow as tf
import time
from collections import deque
from gtts import gTTS
import pygame
import threading
import os

# 1. Ses Motoru (gTTS + Pygame) Hazırlığı
pygame.mixer.init()

# Kelime Eşleme Sözlüğü (Display ve Ses için Türkçe karakterler)
turkish_labels = {
    'Guzel': 'Güzel',
    'Hayir': 'Hayır',
    'Iyi': 'İyi',
    'Kotu': 'Kötü',
    'Lutfen': 'Lütfen',
    'Merhaba': 'Merhaba',
    'Nasilsin': 'Nasılsın',
    'Super': 'Süper',
    'Tesekkur': 'Teşekkür',
    'ben': 'Ben',
    'cirkin': 'Çirkin',
    'cok': 'Çok',
    'sevgi': 'Sevgi'
}

def speak_text(text):
    """Google TTS kullanarak seslendirir"""
    try:
        # Türkçe karakterli haliyle seslendir
        spoken_text = turkish_labels.get(text, text)
        tts = gTTS(text=spoken_text, lang='tr')
        filename = f"voice_{text}.mp3"
        
        if not os.path.exists(filename):
            tts.save(filename)
        
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
    except Exception as e:
        print(f"Ses Hatasi: {e}")

# 2. Ayarlar ve Model
MODEL_PATH = 'my_gesture_cnn_model.h5'
IMG_SIZE = 128
# Bu liste klasör isimleriyle birebir aynı olmalı (Eğitim sırasına göre)
actions = ['Guzel', 'Hayir', 'Iyi', 'Kotu', 'Lutfen', 'Merhaba', 'Nasilsin', 'Super', 'Tesekkur', 'ben', 'cirkin', 'cok', 'sevgi']

print("Model yukleniyor...")
model = tf.keras.models.load_model(MODEL_PATH)
print("Model hazir!")

# 3. MediaPipe Tasks Kurulumu
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (0, 9), (9, 10), (10, 11), (11, 12),
    (0, 13), (13, 14), (14, 15), (15, 16),
    (0, 17), (17, 18), (18, 19), (19, 20),
    (5, 9), (9, 13), (13, 17)
]

prediction_buffer = deque(maxlen=10)

# Kontrol Değişkenleri
last_spoken_word = ""
current_stable_word = ""
stable_start_time = 0
show_voice_log_until = 0 

def render_skeleton(hand_landmarks_list, w, h):
    img = np.zeros((h, w, 3), dtype=np.uint8)
    if hand_landmarks_list:
        for hand_landmarks in hand_landmarks_list:
            for lm in hand_landmarks:
                cx, cy = int(lm.x * w), int(lm.y * h)
                cv2.circle(img, (cx, cy), 3, (0, 255, 0), -1)
            for connection in HAND_CONNECTIONS:
                start_idx, end_idx = connection
                if start_idx < len(hand_landmarks) and end_idx < len(hand_landmarks):
                    lm_start = hand_landmarks[start_idx]
                    lm_end = hand_landmarks[end_idx]
                    cv2.line(img, (int(lm_start.x * w), int(lm_start.y * h)), (int(lm_end.x * w), int(lm_end.y * h)), (255, 255, 255), 1)
    return img

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=2
)

cap = cv2.VideoCapture(0)
current_prediction = "EL BEKLENIYOR"
confidence = 0

with HandLandmarker.create_from_options(options) as landmarker:
    while cap.isOpened():
        success, frame = cap.read()
        if not success: break
        
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        results = landmarker.detect_for_video(mp_image, int(time.time() * 1000))
        
        if results.hand_landmarks:
            skeleton_img = render_skeleton(results.hand_landmarks, w, h)
            input_img = cv2.resize(skeleton_img, (IMG_SIZE, IMG_SIZE))
            input_img = np.expand_dims(input_img, axis=0)
            
            res = model.predict(input_img, verbose=0)[0]
            prediction_buffer.append(res)
            
            average_res = np.mean(prediction_buffer, axis=0)
            idx = np.argmax(average_res)
            confidence = average_res[idx]
            detected_word = actions[idx]
            
            if detected_word == current_stable_word:
                elapsed_time = time.time() - stable_start_time
                if elapsed_time >= 3.0:
                    if detected_word != last_spoken_word and confidence > 0.7:
                        threading.Thread(target=speak_text, args=(detected_word,)).start()
                        last_spoken_word = detected_word
                        show_voice_log_until = time.time() + 2.0
            else:
                current_stable_word = detected_word
                stable_start_time = time.time()

            # Ekranda görünecek kelimeyi Türkçe karaktere çevir
            current_prediction = turkish_labels.get(detected_word, detected_word)
            cv2.imshow('Skeleton View', skeleton_img)
        else:
            current_prediction = "EL BEKLENIYOR"
            confidence = 0
            prediction_buffer.clear()
            current_stable_word = ""

        # ARAYÜZ
        cv2.rectangle(frame, (0,0), (w, 60), (30, 30, 30), cv2.FILLED)
        color = (0, 255, 0) if confidence > 0.6 else (0, 255, 255)
        
        if current_stable_word != "" and current_stable_word != "EL BEKLENIYOR":
            prog = min((time.time() - stable_start_time) / 3.0, 1.0)
            cv2.rectangle(frame, (20, 50), (int(20 + (w-40)*prog), 55), (0, 255, 0), cv2.FILLED)

        # Türkçe karakterli tahmin
        cv2.putText(frame, f"TAHMIN: {current_prediction.upper()}", (20, 40), 
                    cv2.FONT_HERSHEY_DUPLEX, 1, color, 2)
        cv2.putText(frame, f"STABILITE: %{int(confidence*100)}", (w-250, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        if time.time() < show_voice_log_until:
            spoken_turkish = turkish_labels.get(last_spoken_word, last_spoken_word)
            cv2.putText(frame, f"--- AI SESI: {spoken_turkish.upper()} ---", (w//2-180, h-30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        cv2.imshow('AI Sign Language - TR Character Support', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()


