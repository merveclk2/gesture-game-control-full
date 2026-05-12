import streamlit as st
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
import pyautogui
import random

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="AI Gesture Hub", page_icon="🤖", layout="wide")

# Modern Tasarım
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: #ffffff; }
    .status-box { padding: 15px; border-radius: 10px; background-color: #1e1e1e; border-left: 5px solid #00ff00; margin: 10px 0; }
    h1 { color: #00ff00; text-shadow: 0 0 10px #00ff00; }
    .stTextInput>div>div>input { background-color: #1e1e1e; color: #00ff00; border: 1px solid #00ff00; }
    </style>
""", unsafe_allow_html=True)

# --- INITIALIZATION ---
if 'run_camera' not in st.session_state: st.session_state.run_camera = False
if not pygame.mixer.get_init(): pygame.mixer.init()

# Model ve Sabitler
MODEL_PATH = 'my_gesture_cnn_model.h5'
PNG_DATA_PATH = 'PNG_Data'
IMG_SIZE = 128
actions = ['Guzel', 'Hayir', 'Iyi', 'Kotu', 'Lutfen', 'Merhaba', 'Nasilsin', 'Super', 'Tesekkur', 'ben', 'cirkin', 'cok', 'sevgi']
turkish_labels = {
    'Guzel': 'Güzel', 'Hayir': 'Hayır', 'Iyi': 'İyi', 'Kotu': 'Kötü', 'Lutfen': 'Lütfen',
    'Merhaba': 'Merhaba', 'Nasilsin': 'Nasılsın', 'Super': 'Süper', 'Tesekkur': 'Teşekkür',
    'ben': 'Ben', 'cirkin': 'Çirkin', 'cok': 'Çok', 'sevgi': 'Sevgi'
}

@st.cache_resource
def get_models():
    model = tf.keras.models.load_model(MODEL_PATH)
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7)
    return model, hands

def speak_text(text):
    try:
        spoken_text = turkish_labels.get(text, text)
        filename = f"voice_{text}.mp3"
        if not os.path.exists(filename): gTTS(text=spoken_text, lang='tr').save(filename)
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
    except: pass

# --- SIDEBAR ---
with st.sidebar:
    st.title("🤖 AI Menü")
    mode = st.radio("Bir Modül Seçin:", ["Giriş Ekranı", "🖱️ Mouse Kontrolü", "🎮 Oyun Modu", "🤟 İşaret Dili AI", "✍️ Metinden İşarete"])
    st.markdown("---")
    
    if mode in ["🖱️ Mouse Kontrolü", "🎮 Oyun Modu", "🤟 İşaret Dili AI"]:
        if not st.session_state.run_camera:
            if st.button("▶️ Kamerayı Başlat"):
                st.session_state.run_camera = True
                st.rerun()
        else:
            if st.button("⏹️ Kamerayı Durdur"):
                st.session_state.run_camera = False
                st.rerun()

# --- MODÜLLER ---

if mode == "Giriş Ekranı":
    st.title("🤖 Çok Modüllü Kontrol Dashboard")
    st.write("Yapay zeka ile temassız kontrol ve işaret dili iletişimi artık tek bir çatı altında.")
    col1, col2, col3 = st.columns(3)
    col1.metric("Modül Sayısı", "4")
    col2.metric("Kelime Sayısı", "13")
    col3.metric("Yön", "Çift Yönlü İletişim")
    st.image("https://mediapipe.dev/images/mobile/hand_landmarks.png", width=600)

elif mode == "✍️ Metinden İşarete":
    st.title("✍️ Metinden İşarete (Animasyon)")
    st.write("Öğrendiğim kelimeleri buraya yazın, size işaret dili karşılığını animasyon olarak göstereyim.")
    
    input_text = st.text_input("Bir kelime yazın (Örn: Merhaba, Nasılsın, Süper):", "").capitalize()
    
    # Kelimeyi temizle (Türkçe karakter mapping)
    reverse_map = {v: k for k, v in turkish_labels.items()}
    action_key = reverse_map.get(input_text, input_text)
    
    if input_text:
        if action_key in actions:
            st.success(f"'{input_text}' kelimesi bulundu! Animasyon hazırlanıyor...")
            
            # Animasyon Oynatıcı
            anim_placeholder = st.empty()
            
            # Rastgele bir sequence seç (Örn: 0-29 arası resimler)
            # PNG_Data içinde action_key klasörü var mı kontrol et
            folder_path = os.path.join(PNG_DATA_PATH, action_key)
            if os.path.exists(folder_path):
                # Örnek bir sequence (Örn: sequence 0)
                frames = []
                for i in range(30):
                    img_path = os.path.join(folder_path, f"{action_key}_0_{i}.png")
                    if os.path.exists(img_path):
                        frames.append(cv2.imread(img_path))
                
                if frames:
                    for _ in range(3): # 3 kez tekrarla
                        for frame in frames:
                            anim_placeholder.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), width=500)
                            time.sleep(0.05)
            else:
                st.error("Animasyon verisi bulunamadı.")
        else:
            st.warning(f"Üzgünüm, '{input_text}' kelimesini henüz öğrenmedim. Şunları deneyebilirsiniz: {', '.join(turkish_labels.values())}")

elif st.session_state.run_camera:
    st.title(f"🚀 {mode}")
    col_cam, col_info = st.columns([2, 1])
    with col_cam: frame_placeholder = st.empty()
    with col_info:
        st.subheader("Sistem Durumu")
        info_area = st.empty()
        meter_area = st.empty()

    model, hands = get_models()
    cap = cv2.VideoCapture(0)
    prediction_buffer = deque(maxlen=10)
    last_spoken, stable_word, start_t = "", "", time.time()

    while st.session_state.run_camera:
        ret, frame = cap.read()
        if not ret: break
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)
        info_text, progress = "El Bekleniyor...", 0.0

        if results.multi_hand_landmarks:
            for hand_lms in results.multi_hand_landmarks:
                mp.solutions.drawing_utils.draw_landmarks(frame, hand_lms, mp.solutions.hands.HAND_CONNECTIONS)
                if mode == "🖱️ Mouse Kontrolü":
                    x, y = hand_lms.landmark[8].x, hand_lms.landmark[8].y
                    sw, sh = pyautogui.size()
                    pyautogui.moveTo(np.interp(x, [0.2, 0.8], [0, sw]), np.interp(y, [0.2, 0.8], [0, sh]), _pause=False)
                    info_text = "Mouse Aktif"
                elif mode == "🎮 Oyun Modu":
                    wrist_y = hand_lms.landmark[0].y
                    if wrist_y < 0.4: pyautogui.press('up'); info_text = "ZIPLAMA"
                    elif wrist_y > 0.7: pyautogui.press('down'); info_text = "KAYMA"
                elif mode == "🤟 İşaret Dili AI":
                    skeleton = np.zeros((h, w, 3), dtype=np.uint8)
                    mp.solutions.drawing_utils.draw_landmarks(skeleton, hand_lms, mp.solutions.hands.HAND_CONNECTIONS)
                    input_img = cv2.resize(skeleton, (IMG_SIZE, IMG_SIZE))
                    input_img = np.expand_dims(input_img, axis=0)
                    res = model.predict(input_img, verbose=0)[0]
                    prediction_buffer.append(res)
                    avg = np.mean(prediction_buffer, axis=0)
                    idx = np.argmax(avg); conf = avg[idx]; word = actions[idx]
                    if word == stable_word:
                        elapsed = time.time() - start_t
                        progress = min(elapsed / 3.0, 1.0)
                        if elapsed >= 3.0 and word != last_spoken and conf > 0.7:
                            threading.Thread(target=speak_text, args=(word,)).start()
                            last_spoken = word
                    else: stable_word = word; start_t = time.time()
                    info_text = f"Tahmin: {turkish_labels.get(word, word)} (%{int(conf*100)})"

        frame_placeholder.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        info_area.markdown(f'<div class="status-box">{info_text}</div>', unsafe_allow_html=True)
        if mode == "🤟 İşaret Dili AI": meter_area.progress(progress, text="Seslendirme Analizi...")

    cap.release()
else:
    st.warning("Lütfen sidebar menüsünden 'Kamerayı Başlat' butonuna tıklayın.")
