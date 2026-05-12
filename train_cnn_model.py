import tensorflow as tf
from tensorflow.keras import layers, models
import os

# 1. Ayarlar
DATA_PATH = 'PNG_Data'
IMG_HEIGHT = 128
IMG_WIDTH = 128
BATCH_SIZE = 32

# 2. Veri Setini Yükle
print("Veri seti yukleniyor...")
train_ds = tf.keras.utils.image_dataset_from_directory(
  DATA_PATH,
  validation_split=0.2,
  subset="training",
  seed=123,
  image_size=(IMG_HEIGHT, IMG_WIDTH),
  batch_size=BATCH_SIZE)

val_ds = tf.keras.utils.image_dataset_from_directory(
  DATA_PATH,
  validation_split=0.2,
  subset="validation",
  seed=123,
  image_size=(IMG_HEIGHT, IMG_WIDTH),
  batch_size=BATCH_SIZE)

class_names = train_ds.class_names
print(f"Siniflar: {class_names}")

# Performans iyileştirmesi
AUTOTUNE = tf.data.AUTOTUNE
train_ds = train_ds.cache().shuffle(1000).prefetch(buffer_size=AUTOTUNE)
val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)

# 3. Model Mimarisi (Geliştirilmiş CNN + Data Augmentation)
num_classes = len(class_names)

# Veri artırma katmanları (Modelin farklı açılardan tanımasını sağlar)
data_augmentation = tf.keras.Sequential([
  layers.RandomRotation(0.1),
  layers.RandomZoom(0.1),
  layers.RandomTranslation(0.1, 0.1),
])

model = models.Sequential([
  layers.Rescaling(1./255, input_shape=(IMG_HEIGHT, IMG_WIDTH, 3)),
  data_augmentation, 
  layers.Conv2D(32, 3, padding='same', activation='relu'),
  layers.MaxPooling2D(),
  layers.Conv2D(64, 3, padding='same', activation='relu'),
  layers.MaxPooling2D(),
  layers.Conv2D(128, 3, padding='same', activation='relu'),
  layers.MaxPooling2D(),
  layers.Dropout(0.2), # Ezberlemeyi önlemek için
  layers.Flatten(),
  layers.Dense(256, activation='relu'),
  layers.Dense(num_classes, activation='softmax')
])

model.compile(optimizer='adam',
              loss=tf.keras.losses.SparseCategoricalCrossentropy(),
              metrics=['accuracy'])

model.summary()

# 4. Eğitim
print("Gelistirilmis egitim basliyor (40 Epoch)...")
epochs = 40
history = model.fit(
  train_ds,
  validation_data=val_ds,
  epochs=epochs
)

# 5. Modeli Kaydet
model.save('my_gesture_cnn_model.h5')
print("Model 'my_gesture_cnn_model.h5' olarak guncellendi.")

# TFLite Dönüştürme
converter = tf.lite.TFLiteConverter.from_keras_model(model)
tflite_model = converter.convert()
with open('my_gesture_cnn_model.tflite', 'wb') as f:
  f.write(tflite_model)
print("TFLite modeli guncellendi.")
