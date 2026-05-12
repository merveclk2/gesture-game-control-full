import cv2
import mediapipe as mp
import pyautogui
import numpy as np

# PyAutoGUI ayarları
pyautogui.FAILSAFE = False
screen_w, screen_h = pyautogui.size()

# MediaPipe Tasks API
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='hand_landmarker.task'),
    running_mode=VisionRunningMode.IMAGE,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

cap = cv2.VideoCapture(0)

# Değişkenler
prev_index_y = 0
click_cooldown = 0
prev_mouse_x, prev_mouse_y = 0, 0
smoothing = 6  # Titremeyi engellemek için artırıldı

# Hareket Alanı (Hassasiyeti artırmak için kutuyu daha da küçülttük)
cam_w, cam_h = 640, 480
box_margin_x = 100 # Daha geniş hareket alanı = Daha kontrollü fare
box_margin_y = 80  # Daha geniş hareket alanı = Daha kontrollü fare

print("TURBO KOLAY MOD AKTİF!")
print("- İşaret Parmağı: Seri Fare Takibi")
print("- İki Parmak Bitişik: Hızlı Kaydırma")

with HandLandmarker.create_from_options(options) as landmarker:
    while True:
        success, img = cap.read()
        if not success: break
        img = cv2.flip(img, 1)
        img = cv2.resize(img, (cam_w, cam_h))
        
        # Hareket Alanı Kutusunu Çiz (Görünürlük için yeşil yaptık)
        cv2.rectangle(img, (box_margin_x, box_margin_y), (cam_w - box_margin_x, cam_h - box_margin_y), (0, 255, 0), 2)
        
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        results = landmarker.detect(mp_image)

        if results.hand_landmarks:
            for hand_landmarks in results.hand_landmarks:
                points = []
                for lm in hand_landmarks:
                    points.append((int(lm.x * cam_w), int(lm.y * cam_h)))
                
                thumb_tip = points[4]
                index_tip = points[8]
                middle_tip = points[12]
                
                # 1. FARE HAREKETİ (Yüksek Hassasiyet)
                target_x = np.interp(index_tip[0], (box_margin_x, cam_w - box_margin_x), (0, screen_w))
                target_y = np.interp(index_tip[1], (box_margin_y, cam_h - box_margin_y), (0, screen_h))
                
                curr_mouse_x = prev_mouse_x + (target_x - prev_mouse_x) / smoothing
                curr_mouse_y = prev_mouse_y + (target_y - prev_mouse_y) / smoothing
                pyautogui.moveTo(curr_mouse_x, curr_mouse_y)
                prev_mouse_x, prev_mouse_y = curr_mouse_x, curr_mouse_y

                # 2. TIKLAMA
                dist_click = np.hypot(thumb_tip[0] - index_tip[0], thumb_tip[1] - index_tip[1])
                
                # Mesafeyi ekranda göster (Hangi sayıya düştüğünü görmek için)
                cv2.putText(img, f"Mesafe: {int(dist_click)}", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

                if dist_click < 26 and click_cooldown == 0: # 22'den 26'ya çıkarıldı
                    pyautogui.click()
                    cv2.putText(img, "TIKLANDI!", (200, 200), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 5)
                    click_cooldown = 15 # Cooldown eski haline çekildi
                
                if click_cooldown > 0: click_cooldown -= 1

                # 3. HIZLI KAYDIRMA (Scroll)
                dist_scroll = np.hypot(index_tip[0] - middle_tip[0], index_tip[1] - middle_tip[1])
                if dist_scroll < 40: 
                    if prev_index_y != 0:
                        diff_y = index_tip[1] - prev_index_y
                        if abs(diff_y) > 2:
                            pyautogui.scroll(diff_y * -150) # Kaydırma hızı artırıldı
                    cv2.putText(img, "HIZLI SCROLL", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                prev_index_y = index_tip[1]
                
                # Görselleştirme
                cv2.circle(img, index_tip, 10, (255, 0, 0), cv2.FILLED)
        else:
            prev_index_y = 0

        cv2.imshow("Turbo Kontrol Paneli", img)
        if cv2.waitKey(1) & 0xFF == 27: break

cap.release()
cv2.destroyAllWindows()
