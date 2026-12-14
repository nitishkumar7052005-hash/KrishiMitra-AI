
import os
import json
from pathlib import Path

import numpy as np
import tensorflow as tf

# =====================================
# 1. PROJECT CONFIGURATION
# =====================================

DATASET_DIR = Path("dataset/plant_disease")
MODEL_DIR = Path("models")

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32

HEAD_EPOCHS = 8
FINE_TUNE_EPOCHS = 10
FINE_TUNE_LAYERS = 30

SEED = 42
VALIDATION_RATIO = 0.20

MODEL_DIR.mkdir(parents=True, exist_ok=True)

BEST_MODEL_PATH = MODEL_DIR / "best_plant_disease_model.keras"
FINAL_MODEL_PATH = MODEL_DIR / "plant_disease_model.keras"
FINE_MODEL_PATH = MODEL_DIR / "fine_tuned_candidate.keras"

AUTOTUNE = tf.data.AUTOTUNE

tf.keras.utils.set_random_seed(SEED)

print("\n================================")
print(" KRISHIMITRA AI MODEL TRAINING")
print(" MOBILENETV2 + STRATIFIED SPLIT")
print("================================")

print("TensorFlow:", tf.__version__)


# =====================================
# 2. STRATIFIED DATASET SPLIT
# =====================================

print("\nCreating balanced train/validation split...")

if not DATASET_DIR.exists():
    raise FileNotFoundError(
        f"Dataset folder not found: {DATASET_DIR}"
    )

class_names = sorted([
    folder.name
    for folder in DATASET_DIR.iterdir()
    if folder.is_dir()
])

if not class_names:
    raise ValueError("No class folders found!")

num_classes = len(class_names)

image_extensions = {".jpg", ".jpeg", ".png"}

rng = np.random.default_rng(SEED)

train_paths = []
train_labels = []

val_paths = []
val_labels = []

class_train_counts = {}
class_val_counts = {}

for class_index, class_name in enumerate(class_names):

    folder = DATASET_DIR / class_name

    files = [
        str(file)
        for file in folder.rglob("*")
        if file.is_file()
        and file.suffix.lower() in image_extensions
    ]

    if len(files) < 2:
        raise ValueError(
            f"Not enough images in class: {class_name}"
        )

    rng.shuffle(files)

    validation_count = max(
        1,
        int(round(len(files) * VALIDATION_RATIO))
    )

    validation_files = files[:validation_count]
    training_files = files[validation_count:]

    if not training_files:
        raise ValueError(
            f"No training images in class: {class_name}"
        )

    train_paths.extend(training_files)
    train_labels.extend(
        [class_index] * len(training_files)
    )

    val_paths.extend(validation_files)
    val_labels.extend(
        [class_index] * len(validation_files)
    )

    class_train_counts[class_index] = len(training_files)
    class_val_counts[class_index] = len(validation_files)


# Convert to arrays

train_paths = np.array(train_paths)
train_labels = np.array(train_labels, dtype=np.int32)

val_paths = np.array(val_paths)
val_labels = np.array(val_labels, dtype=np.int32)


# Shuffle training data

train_order = rng.permutation(len(train_paths))

train_paths = train_paths[train_order]
train_labels = train_labels[train_order]


print("\n===== DATASET SPLIT =====")

for index, class_name in enumerate(class_names):

    print(
        f"{class_name}: "
        f"Train={class_train_counts[index]}, "
        f"Validation={class_val_counts[index]}"
    )

print("\nTotal Training Images:", len(train_paths))
print("Total Validation Images:", len(val_paths))
print("Total Classes:", num_classes)


# =====================================
# 3. SAVE DATASET INFORMATION
# =====================================

print("\nSaving dataset information...")

# Save class names

with open(MODEL_DIR / "class_names.json", "w") as f:
    json.dump(class_names, f, indent=4)


# Save training image paths

train_manifest = [
    {
        "path": str(path),
        "label": int(label),
        "class_name": class_names[int(label)]
    }
    for path, label in zip(train_paths, train_labels)
]

with open(MODEL_DIR / "train_files.json", "w") as f:
    json.dump(train_manifest, f, indent=4)


# Save validation image paths

val_manifest = [
    {
        "path": str(path),
        "label": int(label),
        "class_name": class_names[int(label)]
    }
    for path, label in zip(val_paths, val_labels)
]

with open(MODEL_DIR / "val_files.json", "w") as f:
    json.dump(val_manifest, f, indent=4)


# Save split configuration

split_info = {
    "seed": SEED,
    "validation_ratio": VALIDATION_RATIO,
    "image_size": list(IMAGE_SIZE),
    "batch_size": BATCH_SIZE,
    "total_classes": num_classes,
    "total_train_images": len(train_paths),
    "total_validation_images": len(val_paths),
    "class_names": class_names
}

with open(MODEL_DIR / "split_info.json", "w") as f:
    json.dump(split_info, f, indent=4)


print("Class names saved.")
print("Training file list saved.")
print("Validation file list saved.")
print("Split configuration saved.")


# =====================================
# 4. CLASS WEIGHTS
# =====================================

print("\nCalculating class weights...")

total_train_images = len(train_labels)

class_weights = {}

for index in range(num_classes):

    count = class_train_counts[index]

    class_weights[index] = (
        total_train_images / (num_classes * count)
    )

class_weight_tensor = tf.constant(
    [class_weights[i] for i in range(num_classes)],
    dtype=tf.float32
)

print("Class weights calculated.")


# =====================================
# 5. IMAGE LOADING AND PREPROCESSING
# =====================================

def load_train_image(path, label):

    image_data = tf.io.read_file(path)

    image = tf.image.decode_image(
        image_data,
        channels=3,
        expand_animations=False
    )

    image.set_shape([None, None, 3])

    image = tf.image.resize(
        image,
        IMAGE_SIZE
    )

    image = tf.cast(image, tf.float32)

    image = tf.keras.applications.mobilenet_v2.preprocess_input(
        image
    )

    one_hot_label = tf.one_hot(
        label,
        num_classes
    )

    sample_weight = tf.gather(
        class_weight_tensor,
        label
    )

    return image, one_hot_label, sample_weight


def load_validation_image(path, label):

    image_data = tf.io.read_file(path)

    image = tf.image.decode_image(
        image_data,
        channels=3,
        expand_animations=False
    )

    image.set_shape([None, None, 3])

    image = tf.image.resize(
        image,
        IMAGE_SIZE
    )

    image = tf.cast(image, tf.float32)

    image = tf.keras.applications.mobilenet_v2.preprocess_input(
        image
    )

    one_hot_label = tf.one_hot(
        label,
        num_classes
    )

    return image, one_hot_label


# =====================================
# 6. CREATE TF.DATA DATASETS
# =====================================

print("\nPreparing TensorFlow datasets...")

train_ds = tf.data.Dataset.from_tensor_slices(
    (train_paths, train_labels)
)

train_ds = train_ds.shuffle(
    buffer_size=len(train_paths),
    seed=SEED,
    reshuffle_each_iteration=True
)

train_ds = train_ds.map(
    load_train_image,
    num_parallel_calls=AUTOTUNE
)

train_ds = train_ds.batch(BATCH_SIZE)
train_ds = train_ds.prefetch(AUTOTUNE)


val_ds = tf.data.Dataset.from_tensor_slices(
    (val_paths, val_labels)
)

val_ds = val_ds.map(
    load_validation_image,
    num_parallel_calls=AUTOTUNE
)

val_ds = val_ds.batch(BATCH_SIZE)
val_ds = val_ds.prefetch(AUTOTUNE)


# =====================================
# 7. DATA AUGMENTATION
# =====================================

data_augmentation = tf.keras.Sequential(
    [
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(0.1),
        tf.keras.layers.RandomZoom(0.1)
    ],
    name="data_augmentation"
)


# =====================================
# 8. LOAD MOBILENETV2
# =====================================

print("\nLoading MobileNetV2...")

base_model = tf.keras.applications.MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights="imagenet",
    name="mobilenetv2"
)

base_model.trainable = False


# =====================================
# 9. BUILD MODEL
# =====================================

inputs = tf.keras.Input(
    shape=(224, 224, 3)
)

x = data_augmentation(inputs)

x = base_model(
    x,
    training=False
)

x = tf.keras.layers.GlobalAveragePooling2D()(x)

x = tf.keras.layers.Dropout(0.3)(x)

outputs = tf.keras.layers.Dense(
    num_classes,
    activation="softmax"
)(x)

model = tf.keras.Model(
    inputs,
    outputs
)

model.summary()


# =====================================
# 10. INITIAL TRAINING
# =====================================

print("\n================================")
print(" PHASE 1: INITIAL TRAINING")
print("================================")

# Remove old checkpoint files

for path in [BEST_MODEL_PATH, FINE_MODEL_PATH]:

    if path.exists():
        path.unlink()


model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=0.001
    ),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)


phase1_callbacks = [

    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=3,
        restore_best_weights=True
    ),

    tf.keras.callbacks.ModelCheckpoint(
        filepath=str(BEST_MODEL_PATH),
        monitor="val_loss",
        save_best_only=True,
        verbose=1
    )
]


history1 = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=HEAD_EPOCHS,
    callbacks=phase1_callbacks
)


# =====================================
# 11. LOAD BEST INITIAL MODEL
# =====================================

print("\nLoading best initial model...")

model = tf.keras.models.load_model(
    BEST_MODEL_PATH
)

base_model = model.get_layer("mobilenetv2")


# =====================================
# 12. FINE TUNING
# =====================================

print("\n================================")
print(" PHASE 2: FINE TUNING")
print("================================")

base_model.trainable = True

for layer in base_model.layers:
    layer.trainable = False

for layer in base_model.layers[-FINE_TUNE_LAYERS:]:

    if not isinstance(
        layer,
        tf.keras.layers.BatchNormalization
    ):
        layer.trainable = True


print(
    "Trainable layers:",
    sum(
        1 for layer in base_model.layers
        if layer.trainable
    )
)


model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=0.00001
    ),
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)


phase2_callbacks = [

    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=3,
        restore_best_weights=True
    ),

    tf.keras.callbacks.ModelCheckpoint(
        filepath=str(FINE_MODEL_PATH),
        monitor="val_loss",
        save_best_only=True,
        verbose=1
    )
]


history2 = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=FINE_TUNE_EPOCHS,
    callbacks=phase2_callbacks
)


# =====================================
# 13. COMPARE MODELS
# =====================================

print("\nComparing both models...")

initial_model = tf.keras.models.load_model(
    BEST_MODEL_PATH
)

initial_loss, initial_accuracy = initial_model.evaluate(
    val_ds,
    verbose=0
)


if FINE_MODEL_PATH.exists():

    fine_model = tf.keras.models.load_model(
        FINE_MODEL_PATH
    )

    fine_loss, fine_accuracy = fine_model.evaluate(
        val_ds,
        verbose=0
    )

else:

    fine_model = initial_model
    fine_loss = initial_loss
    fine_accuracy = initial_accuracy


print(
    "\nInitial Validation Accuracy:",
    round(initial_accuracy * 100, 2),
    "%"
)

print(
    "Fine-Tuned Validation Accuracy:",
    round(fine_accuracy * 100, 2),
    "%"
)


if fine_loss < initial_loss:

    selected_model = fine_model

    print("\nFine-tuned model selected.")

else:

    selected_model = initial_model

    print("\nInitial model selected.")


# =====================================
# 14. SAVE FINAL MODEL
# =====================================

selected_model.save(FINAL_MODEL_PATH)

selected_model.save(BEST_MODEL_PATH)

print("\nFinal model saved successfully.")


# =====================================
# 15. FINAL EVALUATION
# =====================================

final_loss, final_accuracy = selected_model.evaluate(
    val_ds,
    verbose=0
)


print("\n================================")
print(" PER-CLASS VALIDATION ACCURACY")
print("================================")


actual_all = []
predicted_all = []

for images, labels in val_ds:

    predictions = selected_model.predict(
        images,
        verbose=0
    )

    actual_all.extend(
        np.argmax(labels.numpy(), axis=1)
    )

    predicted_all.extend(
        np.argmax(predictions, axis=1)
    )


actual_all = np.array(actual_all)
predicted_all = np.array(predicted_all)


for index, class_name in enumerate(class_names):

    mask = actual_all == index

    class_total = int(np.sum(mask))

    class_correct = int(
        np.sum(predicted_all[mask] == index)
    )

    accuracy = (
        class_correct / class_total * 100
        if class_total > 0 else 0
    )

    print(
        f"{class_name}: "
        f"{class_correct}/{class_total} "
        f"({accuracy:.2f}%)"
    )


# =====================================
# 16. FINAL TRAINING SUMMARY
# =====================================

print("\n================================")
print("       TRAINING COMPLETED")
print("================================")

print(
    "Final Validation Accuracy:",
    round(final_accuracy * 100, 2),
    "%"
)

print(
    "Final Validation Loss:",
    round(final_loss, 4)
)

print("Final Model:", FINAL_MODEL_PATH)

print("Validation Manifest:", MODEL_DIR / "val_files.json")

print("\nAI MODEL READY!")
