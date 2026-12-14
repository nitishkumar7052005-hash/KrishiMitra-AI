
import os
import json
import numpy as np
import tensorflow as tf

from PIL import Image
from io import BytesIO

# Project root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(
    BASE_DIR, "models", "plant_disease_model.keras"
)

CLASS_PATH = os.path.join(
    BASE_DIR, "models", "class_names.json"
)

# Load trained AI model
model = tf.keras.models.load_model(MODEL_PATH)

# Load disease class names
with open(CLASS_PATH, "r") as file:
    class_names = json.load(file)


def predict_disease(image_file):

    # Read image
    image = Image.open(
        BytesIO(image_file.read())
    ).convert("RGB")

    # Convert image to NumPy array
    image_array = np.array(image, dtype=np.float32)

    # Resize using TensorFlow Bilinear interpolation
    image_array = tf.image.resize(
        image_array,
        (224, 224),
        method="bilinear"
    ).numpy()

    # MobileNetV2 preprocessing
    image_array = tf.keras.applications.mobilenet_v2.preprocess_input(
        image_array
    )

    # Add batch dimension
    image_array = np.expand_dims(image_array, axis=0)

    # AI prediction
    predictions = model.predict(image_array, verbose=0)[0]

    predicted_index = int(np.argmax(predictions))

    confidence = float(predictions[predicted_index]) * 100

    disease_name = class_names[predicted_index]

    # Show top 5 predictions in terminal
    top_indices = np.argsort(predictions)[-5:][::-1]

    print("\n========== TOP 5 AI PREDICTIONS ==========")

    for index in top_indices:
        print(
            class_names[index],
            ":",
            round(float(predictions[index]) * 100, 2),
            "%"
        )

    print("==========================================\n")

    return {
        "disease": disease_name.replace("_", " "),
        "raw_label": disease_name,
        "confidence": round(confidence, 2)
    }
