import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time
from collections import deque

# PyAutoGUI ayarları
pyautogui.FAILSAFE = False

# MediaPipe Ayarları (VIDEO moduna geçildi)
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
    running_mode=VisionRunningMode.VIDEO, # Performans için VIDEO modu
    num_hands=1,
    min_hand_detection_confidence=0.4,
    min_hand_presence_confidence=0.4,
    min_tracking_confidence=0.4
)

cap = cv2.VideoCapture(0) # PC'nin kendi kamerası için 0
# Pencereyi standart yatay yaptık
proc_w, proc_h = 640, 480 

# Kontrol Değişkenleri
history_len = 5
pos_history = deque(maxlen=history_len)
cooldown_time = 0.3
last_action_time = 0
thr_h = 30
thr_v = 40

# Yumuşatma
smooth_x, smooth_y = 0, 0
alpha = 0.9

def game_press(key):
    pyautogui.keyDown(key)
    time.sleep(0.05)
    pyautogui.keyUp(key)

print("SUBWAY SURFERS PERFORMANS MODU AKTIF!")

with HandLandmarker.create_from_options(options) as landmarker:
    while True:
        success, frame = cap.read()
        if not success: break
        
        # Ayna efekti (PC kamerası için daha doğal)
        frame = cv2.flip(frame, 1)
        
        # Görüntüyü küçülterek işlemciyi rahatlatıyoruz
        img = cv2.resize(frame, (proc_w, proc_h))
        
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        # VIDEO modu için zaman damgası gerekiyor
        timestamp_ms = int(time.time() * 1000)
        results = landmarker.detect_for_video(mp_image, timestamp_ms)

        current_time = time.time()
        action_text = ""

        if results.hand_landmarks:
            for hand_landmarks in results.hand_landmarks:
                raw_x = int(hand_landmarks[8].x * proc_w)
                raw_y = int(hand_landmarks[8].y * proc_h)
                
                smooth_x = int(alpha * raw_x + (1 - alpha) * smooth_x) if smooth_x != 0 else raw_x
                smooth_y = int(alpha * raw_y + (1 - alpha) * smooth_y) if smooth_y != 0 else raw_y

                pos_history.append((smooth_x, smooth_y))
                
                # SARI NOKTA
                cv2.circle(img, (smooth_x, smooth_y), 7, (0, 255, 255), cv2.FILLED)

                if len(pos_history) == history_len and (current_time - last_action_time) > cooldown_time:
                    start_pos = pos_history[0]
                    end_pos = pos_history[-1]
                    
                    dx = end_pos[0] - start_pos[0]
                    dy = end_pos[1] - start_pos[1]
                    
                    if abs(dy) > abs(dx) and abs(dy) > thr_v:
                        if dy < 0:
                            game_press('up')
                            action_text = "YUKARI"
                        else:
                            game_press('down')
                            action_text = "ASAGI"
                        last_action_time = current_time
                        pos_history.clear()
                    elif abs(dx) > abs(dy) and abs(dx) > thr_h:
                        if dx > 0:
                            pyautogui.press('right')
                            action_text = "SAG"
                        else:
                            pyautogui.press('left')
                            action_text = "SOL"
                        last_action_time = current_time
                        pos_history.clear()
                    
                    if action_text:
                        print(f">>> HAMLE: {action_text}")
        else:
            pos_history.clear()
            smooth_x, smooth_y = 0, 0

        # Ekrana hamleyi yaz (Küçük ekrana göre ölçeklendi)
        if (current_time - last_action_time) < 0.2 and action_text:
            cv2.putText(img, action_text, (100, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)

        cv2.imshow("Subway Surfers High FPS", img)
        if cv2.waitKey(1) & 0xFF == 27: break

cap.release()
cv2.destroyAllWindows()
