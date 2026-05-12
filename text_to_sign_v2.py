import cv2
import os
import numpy as np
from PIL import Image, ImageSequence
import threading
import time

# --- AYARLAR ---
ANIMATION_PATH = 'Animations'
if not os.path.exists(ANIMATION_PATH):
    os.makedirs(ANIMATION_PATH)

# Global değişkenler
current_frames = []
stop_script = False
new_word_event = threading.Event()
current_word_label = "KELIME BEKLENIYOR..."

def load_gif_or_video(path):
    """Dosya türüne göre kareleri yükler"""
    frames = []
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == '.gif':
            img = Image.open(path)
            for frame in ImageSequence.Iterator(img):
                frame = frame.convert('RGB')
                opencv_frame = cv2.cvtColor(np.array(frame), cv2.COLOR_RGB2BGR)
                frames.append(cv2.resize(opencv_frame, (640, 480)))
        else:
            cap = cv2.VideoCapture(path)
            while True:
                ret, frame = cap.read()
                if not ret: break
                frames.append(cv2.resize(frame, (640, 480)))
            cap.release()
    except: pass
    return frames

def input_thread():
    """Terminalden kelime girişini dinler"""
    global current_frames, stop_script, current_word_label
    while not stop_script:
        word = input("\nKelime yazın (Çıkış: q): ").strip().lower()
        if word == 'q':
            stop_script = True
            break
        
        # Dosya ara
        found_file = None
        for e in ['.gif', '.mp4', '.avi', '.jpg', '.png']:
            path = os.path.join(ANIMATION_PATH, f"{word}{e}")
            if os.path.exists(path):
                found_file = path
                break
        
        if found_file:
            print(f">> '{word}' yükleniyor...")
            new_frames = load_gif_or_video(found_file)
            if new_frames:
                current_frames = new_frames
                current_word_label = word.upper()
                new_word_event.set()
        else:
            print(f"[!] '{word}' için dosya bulunamadı.")

def main():
    global current_frames, stop_script
    
    # Giriş dinleyicisini başlat
    t = threading.Thread(target=input_thread, daemon=True)
    t.start()
    
    idx = 0
    cv2.namedWindow('AI Sign Language Player', cv2.WINDOW_NORMAL)
    
    print("\n" + "="*40)
    print("   DYNAMIC SIGN LANGUAGE PLAYER (V3)")
    print("="*40)
    print("Kelimeleri yazın, Recep İvedik şakaları dahil her şey burada!")
    
    while not stop_script:
        if current_frames:
            if new_word_event.is_set():
                idx = 0
                new_word_event.clear()
            
            frame_to_show = current_frames[idx].copy()
            cv2.putText(frame_to_show, f"KELIME: {current_word_label}", (20, 40), 
                        cv2.FONT_HERSHEY_DUPLEX, 1, (0, 255, 0), 2)
            
            cv2.imshow('AI Sign Language Player', frame_to_show)
            idx = (idx + 1) % len(current_frames)
            if cv2.waitKey(30) & 0xFF == ord('q'):
                stop_script = True
                break
        else:
            placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(placeholder, "KELIME BEKLENIYOR...", (120, 240), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.imshow('AI Sign Language Player', placeholder)
            if cv2.waitKey(100) & 0xFF == ord('q'):
                stop_script = True
                break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
