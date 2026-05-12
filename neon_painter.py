import cv2
import mediapipe as mp
import numpy as np
import time

# MediaPipe Tasks API Ayarları
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

# Çizim Ayarları
canvas = None
prev_x, prev_y = 0, 0
color = (0, 255, 255) # Neon Sarı
thickness = 8

# MediaPipe Modeli (Mevcut hand_landmarker.task dosyanı kullanır)
options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=1
)

cap = cv2.VideoCapture(0)

print("🚀 Neon Air Painter (Yeni Sürüm) Başlatıldı!")
print("- İşaret ve Baş parmağını birleştir: ÇİZ")
print("- 'c' tuşu: TEMİZLE | 'q' tuşu: ÇIKIŞ")

with HandLandmarker.create_from_options(options) as landmarker:
    while cap.isOpened():
        success, img = cap.read()
        if not success: break
        
        img = cv2.flip(img, 1)
        h, w, c = img.shape
        
        if canvas is None:
            canvas = np.zeros_like(img)

        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        # El tespiti
        results = landmarker.detect_for_video(mp_image, int(time.time() * 1000))

        if results.hand_landmarks:
            for hand_landmarks in results.hand_landmarks:
                # Parmak uçlarını al (Index=8, Thumb=4, Middle=12, Ring=16, Pinky=20)
                it = hand_landmarks[8]
                tt = hand_landmarks[4]
                
                ix, iy = int(it.x * w), int(it.y * h)
                tx, ty = int(tt.x * w), int(tt.y * h)
                
                # 1. Çizim Kontrolü (Pinch)
                distance = np.hypot(ix - tx, iy - ty)
                if distance < 45: 
                    if prev_x == 0 and prev_y == 0:
                        prev_x, prev_y = ix, iy
                    cv2.line(canvas, (prev_x, prev_y), (ix, iy), color, thickness)
                    cv2.line(canvas, (prev_x, prev_y), (ix, iy), (255, 255, 255), 2)
                    prev_x, prev_y = ix, iy
                else:
                    prev_x, prev_y = 0, 0

                # 2. Akıllı Temizleme Kontrolü (Beş Parmak Açık mı?)
                # Parmak uçlarının bilekten (0) uzaklığına bakarak elin açık olduğunu anlıyoruz
                wrist = hand_landmarks[0]
                fingers_tips = [hand_landmarks[8], hand_landmarks[12], hand_landmarks[16], hand_landmarks[20]]
                is_open = all(np.hypot(f.x - wrist.x, f.y - wrist.y) > 0.3 for f in fingers_tips)
                
                if is_open:
                    canvas = np.zeros_like(img)
                    cv2.putText(img, "TEMIZLENDI", (w//2-100, h//2), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)

                # İmleç
                cv2.circle(img, (ix, iy), 8, color, -1)

        # Görüntüleri Birleştir
        img_gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
        _, img_inv = cv2.threshold(img_gray, 20, 255, cv2.THRESH_BINARY_INV)
        img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR)
        img = cv2.bitwise_and(img, img_inv)
        img = cv2.bitwise_or(img, canvas)

        cv2.imshow("Neon Air Painter", img)
        
        key = cv2.waitKey(1)
        if key & 0xFF == ord('q'): break
        if key & 0xFF == ord('c'): canvas = np.zeros_like(img)

cap.release()
cv2.destroyAllWindows()

