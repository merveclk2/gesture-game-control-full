import cv2
import numpy as np
import os
import mediapipe as mp
import time

# 1. MediaPipe Kurulumu
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

# 2. Yeni Kelimeler
DATA_PATH = os.path.join('MP_Data') 
new_actions = ['Nasilsin', 'Super'] # Yeni kelimelerimiz
no_sequences = 30 
sequence_length = 30 

def extract_landmarks(results):
    lh = np.zeros(21*3)
    rh = np.zeros(21*3)
    if results.hand_landmarks:
        for idx, landmarks in enumerate(results.hand_landmarks):
            handedness = results.handedness[idx][0].category_name
            coords = np.array([[lm.x, lm.y, lm.z] for lm in landmarks]).flatten()
            if handedness == 'Left':
                lh = coords
            else:
                rh = coords
    return np.concatenate([lh, rh])

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=2
)

cap = cv2.VideoCapture(0)
with HandLandmarker.create_from_options(options) as landmarker:
    print("--- YENI KELIMELER ICIN KAYIT BASLIYOR ---")
    for action in new_actions:
        for sequence in range(no_sequences):
            os.makedirs(os.path.join(DATA_PATH, action, str(sequence)), exist_ok=True)

        for sequence in range(no_sequences):
            for frame_num in range(sequence_length):
                success, frame = cap.read()
                if not success: break
                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
                timestamp_ms = int(time.time() * 1000)
                
                results = landmarker.detect_for_video(mp_image, timestamp_ms)

                display_frame = cv2.resize(frame, (640, 480))

                if frame_num == 0: 
                    cv2.putText(display_frame, f'SIRADAKI: {action}', (50,200), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,255,255), 3, cv2.LINE_AA)
                    cv2.putText(display_frame, 'HAZIRLAN...', (150,300), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0,255,0), 4, cv2.LINE_AA)
                    cv2.imshow('Yeni Veri Toplayici', display_frame)
                    cv2.waitKey(2000) 
                
                cv2.putText(display_frame, f'KAYIT: {action} | Video: {sequence}/30', (15,40), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2, cv2.LINE_AA)
                cv2.imshow('Yeni Veri Toplayici', display_frame)

                keypoints = extract_landmarks(results)
                npy_path = os.path.join(DATA_PATH, action, str(sequence), str(frame_num))
                np.save(npy_path, keypoints)

                if cv2.waitKey(1) & 0xFF == 27: 
                    cap.release()
                    cv2.destroyAllWindows()
                    exit()

    cap.release()
    cv2.destroyAllWindows()
    print("\n--- 'Nasilsin' ve 'Super' KAYITLARI TAMAMLANDI! ---")
    print("Simdi 'convert_to_png.py' calistirarak bunlari resme donusturebilirsin.")
