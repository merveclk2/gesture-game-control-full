import cv2
import numpy as np
import os

# 1. Klasör Ayarları
DATA_PATH = 'MP_Data'
OUTPUT_PATH = 'PNG_Data'

# Türkçe karakterleri İngilizceye çeviren fonksiyon
def clean_name(name):
    replace_map = {
        'ç': 'c', 'ğ': 'g', 'ı': 'i', 'ö': 'o', 'ş': 's', 'ü': 'u',
        'Ç': 'C', 'Ğ': 'G', 'İ': 'I', 'Ö': 'O', 'Ş': 'S', 'Ü': 'U'
    }
    for tr, eng in replace_map.items():
        name = name.replace(tr, eng)
    return name

# El bağlantıları
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (0, 9), (9, 10), (10, 11), (11, 12),
    (0, 13), (13, 14), (14, 15), (15, 16),
    (0, 17), (17, 18), (18, 19), (19, 20),
    (5, 9), (9, 13), (13, 17)
]

if not os.path.exists(OUTPUT_PATH):
    os.makedirs(OUTPUT_PATH)

print("Veri klasorleri taraniyor...")
# Mevcut klasörleri diskten oku (actions listesine bağımlı kalma)
actual_actions = [d for d in os.listdir(DATA_PATH) if os.path.isdir(os.path.join(DATA_PATH, d))]

for action in actual_actions:
    action_path = os.path.join(DATA_PATH, action)
    # Klasör ismini temizle (Türkçe karakterlerden arındır)
    clean_action_name = clean_name(action)
    output_action_path = os.path.join(OUTPUT_PATH, clean_action_name)
    
    if not os.path.exists(output_action_path):
        os.makedirs(output_action_path)

    print(f"Isleniyor: {action} -> {clean_action_name}")
    
    sequences = os.listdir(action_path)
    for seq in sequences:
        seq_path = os.path.join(action_path, seq)
        if not os.path.isdir(seq_path): continue
        
        frames = [f for f in os.listdir(seq_path) if f.endswith('.npy')]
        
        for frame_file in frames:
            try:
                res = np.load(os.path.join(seq_path, frame_file))
                img = np.zeros((480, 640, 3), dtype=np.uint8)
                
                left_hand = res[:63].reshape(21, 3)
                right_hand = res[63:].reshape(21, 3)
                
                for hand in [left_hand, right_hand]:
                    if np.all(hand == 0): continue
                    
                    for lm in hand:
                        x, y = int(lm[0] * 640), int(lm[1] * 480)
                        cv2.circle(img, (x, y), 3, (0, 255, 0), -1)
                    
                    for connection in HAND_CONNECTIONS:
                        start_idx, end_idx = connection
                        x1, y1 = int(hand[start_idx][0] * 640), int(hand[start_idx][1] * 480)
                        x2, y2 = int(hand[end_idx][0] * 640), int(hand[end_idx][1] * 480)
                        cv2.line(img, (x1, y1), (x2, y2), (255, 255, 255), 1)

                png_name = f"{clean_action_name}_{seq}_{frame_file.replace('.npy', '.png')}"
                cv2.imwrite(os.path.join(output_action_path, png_name), img)
            except Exception as e:
                print(f"Hata ({action}/{seq}/{frame_file}): {e}")

    print(f"{clean_action_name} tamamlandi.")

print("\n--- TUM VERILER BASARIYLA DONUSTURULDU! ---")
print(f"Yeni tertemiz veri setin burada: '{OUTPUT_PATH}'")
