
import os
import json
import numpy as np
import tensorflow as tf

from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

IMAGE_PATH = os.path.join(
    BASE_DIR,
    "dataset",
    "plant_disease",
    "Tomato_Early_blight",
    os.listdir(os.path.join(
        BASE_DIR, "dataset", "plant_disease", "Tomato_Early_blight"
    ))[0]
)

MODEL_FILES = [
    "plant_disease_model.keras",
    "best_plant_disease_model.keras"
]

with open(os.path.join(BASE_DIR, "models", "class_names.json")) as f:
    class_names = json.load(f)
print("Testing Image:", IMAGE_PATH)
image = Image.open(IMAGE_PATH).convert("RGB")
image = image.resize((224, 224))

image_array = np.array(image, dtype=np.float32)
image_array = tf.keras.applications.mobilenet_v2.preprocess_input(image_array)
image_array = np.expand_dims(image_array, axis=0)

for model_file in MODEL_FILES:

    print("\nMODEL:", model_file)

    model_path = os.path.join(BASE_DIR, "models", model_file)
    model = tf.keras.models.load_model(model_path)

    predictions = model.predict(image_array, verbose=0)[0]
    top_indices = np.argsort(predictions)[-5:][::-1]

    for index in top_indices:
        print(
            class_names[index],
            ":",
            round(float(predictions[index]) * 100, 2),
            "%"
        )
