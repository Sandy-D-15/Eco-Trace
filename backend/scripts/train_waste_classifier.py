"""Train and evaluate the five-class EcoTrace TrashNet baseline."""
import argparse
import json
import os
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.ai.image_preprocessing import preprocess_image

CLASS_ORDER = ["Paper", "Glass", "Metal", "Plastic", "Other"]
SOURCE_TO_ECOTRACE = {
    "cardboard": "Paper",
    "paper": "Paper",
    "glass": "Glass",
    "metal": "Metal",
    "plastic": "Plastic",
    "trash": "Other",
}
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}


def collect_examples(dataset_dir):
    paths = []
    labels = []
    class_to_index = {name: index for index, name in enumerate(CLASS_ORDER)}

    for source_class, target_class in SOURCE_TO_ECOTRACE.items():
        source_dir = dataset_dir / source_class
        if not source_dir.is_dir():
            raise FileNotFoundError(f"Required TrashNet class directory is missing: {source_dir}")
        files = sorted(
            path for path in source_dir.rglob("*")
            if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
        )
        if not files:
            raise ValueError(f"No supported images found in {source_dir}")
        paths.extend(files)
        labels.extend([class_to_index[target_class]] * len(files))

    return np.asarray(paths, dtype=str), np.asarray(labels, dtype=np.int64)


def load_batch(file_paths):
    batch = []
    for path in file_paths:
        with Image.open(path) as image:
            batch.append(preprocess_image(image))
    return np.stack(batch)


def build_dataset(tf, paths, labels, batch_size, shuffle, seed):
    dataset = tf.data.Dataset.from_tensor_slices((paths, labels))
    if shuffle:
        dataset = dataset.shuffle(len(paths), seed=seed, reshuffle_each_iteration=True)

    def load_image(path, label):
        image = tf.numpy_function(
            lambda value: load_batch([value.decode("utf-8")])[0],
            [path],
            tf.float32,
        )
        image.set_shape((224, 224, 3))
        return image, tf.one_hot(label, depth=len(CLASS_ORDER))

    return dataset.map(load_image, num_parallel_calls=tf.data.AUTOTUNE).batch(batch_size).prefetch(tf.data.AUTOTUNE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-dir", required=True, type=Path, help="TrashNet root containing cardboard/glass/metal/paper/plastic/trash folders")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--fine-tune-epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parents[2] / "ai_models" / "classification")
    args = parser.parse_args()

    if args.epochs < 1 or args.fine_tune_epochs < 0 or args.batch_size < 1:
        parser.error("epochs and batch-size must be positive; fine-tune-epochs cannot be negative")

    random.seed(args.seed)
    np.random.seed(args.seed)

    try:
        import tensorflow as tf
    except ImportError as error:
        raise SystemExit("TensorFlow is required. Install backend requirements before training.") from error

    paths, labels = collect_examples(args.dataset_dir)
    train_paths, remaining_paths, train_labels, remaining_labels = train_test_split(
        paths, labels, test_size=0.30, random_state=args.seed, stratify=labels
    )
    validation_paths, test_paths, validation_labels, test_labels = train_test_split(
        remaining_paths, remaining_labels, test_size=0.50, random_state=args.seed, stratify=remaining_labels
    )

    train_ds = build_dataset(tf, train_paths, train_labels, args.batch_size, True, args.seed)
    validation_ds = build_dataset(tf, validation_paths, validation_labels, args.batch_size, False, args.seed)
    test_ds = build_dataset(tf, test_paths, test_labels, args.batch_size, False, args.seed)

    base = tf.keras.applications.MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights="imagenet",
    )
    base.trainable = False
    inputs = tf.keras.Input(shape=(224, 224, 3))
    features = base(inputs, training=False)
    features = tf.keras.layers.GlobalAveragePooling2D()(features)
    features = tf.keras.layers.Dropout(0.2)(features)
    outputs = tf.keras.layers.Dense(len(CLASS_ORDER), activation="softmax")(features)
    model = tf.keras.Model(inputs, outputs)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.fit(train_ds, validation_data=validation_ds, epochs=args.epochs, verbose=2)

    if args.fine_tune_epochs:
        base.trainable = True
        for layer in base.layers[:-30]:
            layer.trainable = False
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
            loss="categorical_crossentropy",
            metrics=["accuracy"],
        )
        model.fit(train_ds, validation_data=validation_ds, epochs=args.fine_tune_epochs, verbose=2)

    truth = []
    predicted = []
    for images, labels_batch in test_ds:
        probabilities = model.predict(images, verbose=0)
        truth.extend(np.argmax(labels_batch.numpy(), axis=1))
        predicted.extend(np.argmax(probabilities, axis=1))

    report = classification_report(
        truth,
        predicted,
        labels=list(range(len(CLASS_ORDER))),
        target_names=CLASS_ORDER,
        output_dict=True,
        zero_division=0,
    )
    matrix = confusion_matrix(truth, predicted, labels=list(range(len(CLASS_ORDER))))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    model_path = args.output_dir / "mobilenetv2_waste.keras"
    model.save(model_path)
    metadata = {
        "class_order": CLASS_ORDER,
        "source_to_ecotrace": SOURCE_TO_ECOTRACE,
        "unsupported_ecotrace_categories": ["Organic", "E-Waste", "Construction Waste", "Mixed Waste"],
        "dataset_source": "https://github.com/garythung/trashnet",
        "dataset_citation": "Gary Thung and Mindy Yang, TrashNet (2017), MIT-licensed repository and dataset.",
        "image_size": [224, 224],
        "preprocessing": "RGB, resize to 224x224, float32 pixels scaled to [-1, 1]",
        "split_counts": {
            "train": int(len(train_paths)),
            "validation": int(len(validation_paths)),
            "test": int(len(test_paths)),
        },
        "seed": args.seed,
    }
    with (args.output_dir / "mobilenetv2_waste.classes.json").open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=2)

    evaluation = {
        **metadata,
        "test_accuracy": float(accuracy_score(truth, predicted)),
        "per_class": report,
        "confusion_matrix": matrix.tolist(),
        "confusion_matrix_class_order": CLASS_ORDER,
        "model_path": str(model_path),
    }
    with (args.output_dir / "mobilenetv2_waste.test-results.json").open("w", encoding="utf-8") as file:
        json.dump(evaluation, file, indent=2)

    print(json.dumps(evaluation, indent=2))


if __name__ == "__main__":
    main()
