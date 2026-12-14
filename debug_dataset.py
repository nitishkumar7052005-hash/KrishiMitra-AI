
from pathlib import Path
import tensorflow as tf
import numpy as np

DATASET_DIR = Path("dataset/plant_disease")

# Load validation dataset
ds = tf.keras.utils.image_dataset_from_directory(
    DATASET_DIR,
    validation_split=0.2,
    subset="validation",
    seed=42,
    image_size=(224, 224),
    batch_size=32,
    label_mode="int",
    shuffle=False
)

print("\n===== CLASS NAMES =====")
for i, name in enumerate(ds.class_names):
    print(i, name)

print("\n===== FIRST 10 BATCHES =====")

for batch_no, (images, labels) in enumerate(ds.take(10)):
    values, counts = np.unique(
        labels.numpy(),
        return_counts=True
    )

    print(
        f"Batch {batch_no + 1}:",
        dict(zip(values.tolist(), counts.tolist()))
    )

print("\n===== FILE PATH CHECK =====")

for path in ds.file_paths[:20]:
    print(path)
