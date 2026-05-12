# Çok Modüllü Bilgisayar Kontrolü ve İşaret Dili Sistem Raporu

### İçindekiler
1. [Amaç](#amaç)
2. [Proje İçeriği ve Özellikler](#proje-içeriği-ve-özellikler)
3. [Kullanılan Teknolojiler ve Kütüphaneler](#kullanılan-teknolojiler-ve-kütüphaneler)
4. [Veri Seti Yapısı](#veri-seti-yapısı)
5. [Model Mimarisi (CNN)](#model-mimarisi-cnn)
6. [Pipeline (İşlem Adımları)](#pipeline-işlem-adımları)
7. [Model Çıktıları](#model-çıktıları)
8. [Proje Dosya Yapısı](#proje-dosya-yapısı)
9. [Kurulum ve Kullanım Rehberi](#kurulum-ve-kullanım-rehberi)

---

### Amaç
Bu projenin amacı, yapay zeka ve bilgisayarlı görü teknolojilerini kullanarak el hareketlerini dijital komutlara dönüştürmek; böylece bilgisayar kullanımını daha sezgisel ve temassız bir hale getirmektir. Bilgisayar kamerasını kullanarak el hareketlerini analiz eden, bu hareketleri bilgisayar komutlarına (mouse/klavye) dönüştüren ve işaret dilini gerçek zamanlı sınıflandıran entegre bir sistemdir.

---

### Proje İçeriği ve Özellikler
Sistem dört ana fonksiyonel modülden oluşmaktadır:

1.  **Temassız İmleç Kontrolü:** Mouse kullanmadan sadece işaret parmağı ile imleci hareket ettirme ve başparmak-işaret parmağı mesafesiyle tıklama yapma.
2.  **Gestürel Oyun Kontrolü:** El hareketlerini yön komutlarına çevirerek Subway Surfers gibi oyunları ekrana dokunmadan yönetme.
3.  **İşaret Dili Sınıflandırma ve Seslendirme:** Türk İşaret Dili (TİD) kelimelerini CNN mimarisi ile tanıma ve Google TTS (Text-to-Speech) yapay zeka sesiyle seslendirme.
4.  **Metinden İşaret Diline Animasyon Dönüşümü:** Kullanıcı tarafından girilen metin girişlerini, profesyonel animasyon kütüphanesi (GIF/MP4) ile eşleştirerek anlık olarak işaret diline çevirme ve bu sayede çift yönlü iletişim köprüsü kurma.

### 📚 10+ Kelimelik Animasyon Sözlüğü
Proje kapsamında aşağıdaki kelime ve cümleler için profesyonel animasyonlar sisteme dahil edilmiştir:
- **Günlük:** Nasılsın?, Teşekkür ederim,Tamam, Evet, Hayır,Seni seviyorum,Mutlu, Üzgünüm,Havalı, Özledim.


### Kullanılan Teknolojiler ve Kütüphaneler
• **MediaPipe:** El üzerindeki 21 eklem noktasının gerçek zamanlı tespiti için kullanılır.
• **TensorFlow/Keras:** CNN modelinin eğitimi ve tahmini için kullanılır.
• **gTTS (Google Text-to-Speech):** Tahmin edilen kelimeleri doğal yapay zeka sesine dönüştürür.
• **Pygame:** Oluşturulan ses dosyalarını stabil bir şekilde oynatmak için kullanılır.
• **OpenCV:** Görüntü işleme ve kamera yönetimi için kullanılır.
• **PyAutoGUI:** Yazılımsal mouse ve klavye komutları üretmek için kullanılır.
• **Pillow (PIL):** GIF dosyalarının kare kare ayıklanması ve işlenmesi için kullanılmıştır.
• **Threading:** Eşzamanlı metin girişi ve animasyon oynatımı için kullanılmıştır.

---

### Veri Seti Yapısı
• **MP_Data/:** MediaPipe landmark koordinatlarını (.npy) içerir.
• **PNG_Data/:** Modelin öğrendiği iskelet (skeleton) görüntülerini içerir.

---

### Model Mimarisi (CNN)
İşaret dili kelimelerinin sınıflandırılması için tasarlanan CNN yapısı şu katmanlardan oluşmaktadır:
• **Giriş Katmanı:** 128x128x3 boyutunda iskelet görüntüleri.
• **Veri Artırma:** Eğitim sırasında esnekliği artırmak için döndürme ve kaydırma yapar.
• **Öznitelik Çıkarımı:** Üç adet ardışık Conv2D ve MaxPooling2D katmanı.
• **Dropout:** %20 oranında ezberlemeyi önleme katmanı.
• **Tam Bağlantılı Katman (Dense):** 256 nöronluk derin katman ve Softmax çıkışı.

---

### Pipeline (İşlem Adımları)

#### 1. Modül: Mouse Kontrol Sistemi (main.py)
• **Adım 1:** Kamera açılır ve MediaPipe ile el landmarkları tespit edilir.
• **Adım 2:** İşaret parmağının koordinatları ekran çözünürlüğüne oranlanır.
• **Adım 3:** Mesafe analiziyle tıklama komutu gönderilir.

#### 2. Modül: Oyun Kontrol Sistemi (subway_surfers.py)
• **Adım 1:** Elin merkez noktasının hareket yönü (yön vektörü) hesaplanır.
• **Adım 2:** Hareket yönüne göre ilgili klavye tuşu simüle edilir.

#### 3. Modül: İşaret Dili Tanıma ve Seslendirme Sistemi (predict_cnn.py)
* **Adım 1 (Veri Toplama):** Her kelime için videolar çekilir ve el koordinatları kaydedilir.
* **Adım 2 (Ön İşleme):** Koordinatlar siyah arka plan üzerine beyaz iskelet resimlerine çevrilir.
* **Adım 3 (Eğitim):** CNN modeli bu resimler üzerinden eğitilir ve model dosyası oluşturulur.
* **Adım 4 (Stabilite Kontrolü):** Tahmin edilen kelime 3 saniye boyunca değişmeden kalırsa "kararlı tahmin" olarak kabul edilir.
* **Adım 5 (Seslendirme):** Kararlı hale gelen tahmin, gTTS kütüphanesi ile yapay zeka sesine dönüştürülür ve eşzamanlı olarak seslendirilir.

#### 4. Modül: Metinden İşaret Diline Dönüştürücü (text_to_sign_v2.py)
* **Adım 1:** Threading kütüphanesi kullanılarak arka planda bir dinleyici (listener) başlatılır ve kullanıcıdan terminal üzerinden metin girişi beklenir.
* **Adım 2:** Girilen kelime Animations kütüphanesiyle eşleştirilir ve Pillow/OpenCV yardımıyla ilgili animasyonun kareleri anlık olarak belleğe yüklenir.
* **Adım 3:** Belleğe alınan kareler ana görsel pencerede döngüsel olarak oynatılır; yeni bir komut gelene kadar kesintisiz görsel iletişim sağlanır.

---

### Model Çıktıları
• **my_gesture_cnn_model.h5:** Ana model dosyası.
• **my_gesture_cnn_model.tflite:** Optimize edilmiş düşük gecikmeli model.

---

### Proje Dosya Yapısı
* **`main.py`**: Fare kontrolü ve temel el takip mekanizması (Sanal Mouse).
* **`subway_surfers.py`**: Oyun kontrollerini (Yukarı, Aşağı, Sağ, Sol) yöneten modül.
* **`data_collection.py`**: Eğitim için ham landmark verisi toplama aracı (.npy kayıtları).
* **`convert_to_png.py`**: Koordinatları iskelet görsellerine (PNG) dönüştüren modül.
* **`train_cnn_model.py`**: CNN modelinin eğitimini gerçekleştiren ana script.
* **`predict_cnn.py`**: Seslendirme (TTS) ve görsel log destekli canlı tahmin modülü.
* **`text_to_sign_v2.py`**: Metinden işaret diline dönüştürme ve dinamik animasyon modülü.
* **`Animations/`**: Profesyonel işaret dili animasyonlarını ve mizahi içerikleri barındıran kütüphane.
* **`MP_Data/`**: MediaPipe üzerinden elde edilen ham koordinat verileri (.npy).
* **`PNG_Data/`**: Landmark verilerinden üretilen görsel iskelet verileri (Eğitim seti).
* **`my_gesture_cnn_model.h5`**: Sistemin ana beyin dosyası (Eğitilmiş CNN Modeli).

---

### Kurulum ve Kullanım Rehberi

#### 1. Kütüphaneleri Kurun
Terminali açın ve aşağıdaki komutu yapıştırın:
`pip install mediapipe opencv-python tensorflow pyautogui numpy gTTS pygame pillow`

#### 2. Mouse ve Oyun Kontrolünü Deneyin
* **Mouse kontrolü için:** `python main.py`
* **Oyun kontrolü için:** `python subway_surfers.py`

#### 3. İşaret Dili Tanıma ve Seslendirme
`python predict_cnn.py`
*(Not: Seslendirme özelliği için internet bağlantısı gereklidir ve bir kelimenin seslendirilmesi için o hareketin 3 saniye boyunca sabit tutulması gerekir.)*

#### 4. Metinden İşaret Dili Sözlüğü
`python text_to_sign_v2.py`
*(Not: Kelimeyi yazın ve pencereyi kapatmadan yeni kelimeler girerek animasyonları anlık olarak izleyebilirsiniz.)*
