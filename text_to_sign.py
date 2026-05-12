import cv2
import os
import time

# 1. Ayarlar
PNG_DATA_PATH = 'PNG_Data'
# Sistemdeki orijinal klasör isimleri
actions = ['Guzel', 'Hayir', 'Iyi', 'Kotu', 'Lutfen', 'Merhaba', 'Nasilsin', 'Super', 'Tesekkur', 'ben', 'cirkin', 'cok', 'sevgi']

def play_animation(action):
    """Belirlenen kelimenin iskelet animasyonunu oynatır"""
    folder_path = os.path.join(PNG_DATA_PATH, action)
    
    if not os.path.exists(folder_path):
        print(f"\n[HATA] '{action}' klasörü bulunamadı. Lütfen PNG_Data klasörünü kontrol edin.")
        return

    # Kareleri (Sequence 0) hafızaya al
    frames = []
    for i in range(30):
        img_path = os.path.join(folder_path, f"{action}_0_{i}.png")
        if os.path.exists(img_path):
            img = cv2.imread(img_path)
            # Pencereyi biraz büyütelim daha net görünsün
            img = cv2.resize(img, (640, 480))
            frames.append(img)
    
    if not frames:
        print(f"\n[HATA] '{action}' için kareler yüklenemedi. Dosya isimlerini kontrol edin.")
        return

    print(f"\n>> '{action}' işareti gösteriliyor... (Kapatmak için 'q' tuşuna basın)")
    
    # Animasyon döngüsü
    idx = 0
    while True:
        cv2.imshow('AI Sign Language Translator - Animation', frames[idx])
        idx = (idx + 1) % len(frames)
        
        # Kare hızı (ms) - 50ms = 20 FPS
        if cv2.waitKey(50) & 0xFF == ord('q'):
            break

    cv2.destroyAllWindows()

def main():
    while True:
        print("\n" + "="*40)
        print("      METİNDEN İŞARETE DÖNÜŞTÜRÜCÜ")
        print("="*40)
        print(f"Kayıtlı Kelimeler:\n{', '.join(actions)}")
        print("-" * 40)
        
        user_input = input("Görmek istediğiniz kelimeyi yazın (Çıkış: q): ").strip()
        
        if user_input.lower() == 'q':
            print("Sistem kapatılıyor...")
            break
            
        # Kelimeyi listede ara (Büyük/küçük harf duyarsız)
        found_action = None
        for a in actions:
            if user_input.lower() == a.lower():
                found_action = a
                break
        
        if found_action:
            play_animation(found_action)
        else:
            print(f"\n[!] Üzgünüm, '{user_input}' kelimesini henüz öğrenmedim.")

if __name__ == "__main__":
    main()
