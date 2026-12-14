
import json
from pathlib import Path
import numpy as np
import tensorflow as tf

BASE = Path(__file__).resolve().parent

model = tf.keras.models.load_model(
    BASE / "models" / "plant_disease_model.keras"
)

with open(BASE / "models" / "class_names.json") as f:
    class_names = json.load(f)

ds = tf.keras.utils.image_dataset_from_directory(
    BASE / "dataset" / "plant_disease",
    validation_split=0.2,
    subset="validation",
    seed=42,
    image_size=(224, 224),
    batch_size=32,
    label_mode="int",
    shuffle=False
)

print("\n===== DIRECT LABEL CHECK =====")

all_labels = np.concatenate([
    labels.numpy() for images, labels in ds
])

unique, counts = np.unique(all_labels, return_counts=True)

for index, count in zip(unique, counts):
    print(class_names[index], ":", count)

early_index = class_names.index("Tomato_Early_blight")
early_positions = np.where(all_labels == early_index)[0]

print("\nEarly Blight Index:", early_index)
print("Early Blight Images:", len(early_positions))

# Re-create dataset for prediction
ds = tf.keras.utils.image_dataset_from_directory(
    BASE / "dataset" / "plant_disease",
    validation_split=0.2,
    subset="validation",
    seed=42,
    image_size=(224, 224),
    batch_size=32,
    label_mode="int",
    shuffle=False
)

total = 0
correct = 0
position = 0

for images, labels in ds:
    images = tf.keras.applications.mobilenet_v2.preprocess_input(images)
    predictions = model.predict(images, verbose=0)

    actual = labels.numpy()
    predicted = np.argmax(predictions, axis=1)

    mask = actual == early_index

    correct += int(np.sum(predicted[mask] == early_index))
    total += int(np.sum(mask))

print("\n===== FINAL RESULT =====")
print("Early Blight Images:", total)
print("Correct Predictions:", correct)
print("Wrong Predictions:", total - correct)

if total > 0:
    print("Accuracy:", round(correct / total * 100, 2), "%")
