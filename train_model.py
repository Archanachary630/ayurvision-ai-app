"""
AyurVision AI+ — Model Training Script
MobileNetV2 Transfer Learning for Medicinal Plant Classification

Usage:
    python train_model.py

Requirements:
    pip install tensorflow keras pillow scikit-learn matplotlib seaborn

Dataset structure expected:
    dataset/plants_dataset/
        Tulsi/          ← folder name = class label
            img001.jpg
            img002.jpg
        Neem/
            img001.jpg
        ...

After training, the model is saved to:
    models/plant_model.h5
"""

import os
import sys
import json
import warnings
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
warnings.filterwarnings("ignore")

# ── Paths ──────────────────────────────────────────────────────────────────────
ROOT         = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR  = os.path.join(ROOT, "dataset", "plants_dataset")
MODEL_DIR    = os.path.join(ROOT, "models")
MODEL_PATH   = os.path.join(MODEL_DIR, "plant_model.h5")
CLASSES_PATH = os.path.join(MODEL_DIR, "class_names.json")
LOG_DIR      = os.path.join(ROOT, "models", "training_logs")
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(LOG_DIR,   exist_ok=True)

# ── Hyperparameters ────────────────────────────────────────────────────────────
IMG_SIZE    = (224, 224)
BATCH_SIZE  = 32
PHASE1_EPOCHS = 20
PHASE2_EPOCHS = 30
PHASE1_LR   = 1e-3
PHASE2_LR   = 1e-5
DROPOUT     = 0.3
DENSE_UNITS = 512
PATIENCE    = 5

# ── Augmentation ──────────────────────────────────────────────────────────────
AUGMENTATION_CONFIG = dict(
    rotation_range=30,
    width_shift_range=0.15,
    height_shift_range=0.15,
    shear_range=0.10,
    zoom_range=0.20,
    horizontal_flip=True,
    brightness_range=[0.8, 1.2],
    fill_mode="nearest",
    rescale=1.0/127.5,       # → [0, 2]
    preprocessing_function=lambda x: x - 1.0  # → [-1, 1]
)


def check_dataset():
    """Verify dataset structure and report class counts."""
    if not os.path.exists(DATASET_DIR):
        print(f"\n❌  Dataset folder not found: {DATASET_DIR}")
        print("\n📦  To create a demo dataset, run:")
        print("       python train_model.py --create-demo")
        sys.exit(1)

    classes = sorted([d for d in os.listdir(DATASET_DIR)
                      if os.path.isdir(os.path.join(DATASET_DIR, d))])
    if not classes:
        print("❌  No class folders found inside the dataset directory.")
        sys.exit(1)

    print(f"\n✅  Found {len(classes)} plant classes:")
    total_images = 0
    for cls in classes:
        count = len([f for f in os.listdir(os.path.join(DATASET_DIR, cls))
                     if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))])
        total_images += count
        status = "✅" if count >= 30 else "⚠️ (low count)"
        print(f"    {cls:<25} {count:>4} images  {status}")
    print(f"\n    Total: {total_images} images across {len(classes)} classes")
    return classes


def create_demo_dataset():
    """
    Create a small synthetic demo dataset for testing the pipeline.
    Real training requires actual plant images.
    """
    from PIL import Image, ImageDraw
    import random

    DEMO_CLASSES = ["Tulsi", "Neem", "Giloy", "Ashwagandha", "Turmeric",
                    "Ginger", "Amla", "Brahmi", "Aloe_Vera", "Mint"]
    IMAGES_PER_CLASS = 50

    print(f"\n🌿  Creating demo dataset ({len(DEMO_CLASSES)} classes × {IMAGES_PER_CLASS} images)...")
    print("    ⚠️  This is SYNTHETIC data for pipeline testing only!")
    print("    ⚠️  Use real plant images for actual training.\n")

    colors_map = {
        "Tulsi": (34,139,34), "Neem": (0,100,0), "Giloy": (50,205,50),
        "Ashwagandha": (107,142,35), "Turmeric": (255,215,0),
        "Ginger": (205,133,63), "Amla": (60,179,113), "Brahmi": (0,128,128),
        "Aloe_Vera": (144,238,144), "Mint": (0,200,100),
    }

    for cls in DEMO_CLASSES:
        cls_dir = os.path.join(DATASET_DIR, cls)
        os.makedirs(cls_dir, exist_ok=True)
        r, g, b = colors_map.get(cls, (100, 150, 100))
        for i in range(IMAGES_PER_CLASS):
            img = Image.new("RGB", (224, 224), (
                max(0, r + random.randint(-40, 40)),
                max(0, g + random.randint(-40, 40)),
                max(0, b + random.randint(-40, 40))
            ))
            draw = ImageDraw.Draw(img)
            # Draw a simple leaf shape
            for _ in range(random.randint(5, 15)):
                x, y = random.randint(20, 200), random.randint(20, 200)
                draw.ellipse([x, y, x+random.randint(20,60), y+random.randint(20,60)],
                             fill=(r//2, g, b//2))
            img.save(os.path.join(cls_dir, f"{cls}_{i:03d}.jpg"))
        print(f"    ✅  {cls}: {IMAGES_PER_CLASS} demo images created")

    print(f"\n✅  Demo dataset created at: {DATASET_DIR}")
    print("    Now run: python train_model.py")


def build_model(num_classes: int):
    """
    Build MobileNetV2 transfer learning model.
    
    Phase 1: Train only the custom head (base frozen)
    Phase 2: Fine-tune last 30 layers of base
    """
    import tensorflow as tf
    from tensorflow.keras import layers, Model
    from tensorflow.keras.applications import MobileNetV2

    # ── Base model ────────────────────────────────────────────────────────────
    base = MobileNetV2(
        weights="imagenet",
        include_top=False,
        input_shape=(IMG_SIZE[0], IMG_SIZE[1], 3)
    )
    base.trainable = False   # Freeze for Phase 1

    # ── Custom classification head ────────────────────────────────────────────
    x = base.output
    x = layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = layers.Dense(DENSE_UNITS, activation="relu", name="dense_512")(x)
    x = layers.BatchNormalization(name="batch_norm")(x)
    x = layers.Dropout(DROPOUT, name="dropout")(x)
    output = layers.Dense(num_classes, activation="softmax", name="predictions")(x)

    model = Model(inputs=base.input, outputs=output, name="AyurVision_MobileNetV2")

    print(f"\n✅  Model built:")
    print(f"    Base: MobileNetV2 (frozen)  — {base.count_params():,} params")
    print(f"    Head: Dense(512) + Dropout  — custom")
    print(f"    Output: Dense({num_classes}) softmax")
    print(f"    Total parameters: {model.count_params():,}")

    return model, base


def get_callbacks(phase: int):
    """Return Keras callbacks for training."""
    import tensorflow as tf

    return [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_accuracy",
            patience=PATIENCE,
            restore_best_weights=True,
            verbose=1
        ),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=MODEL_PATH.replace(".h5", f"_phase{phase}_best.h5"),
            monitor="val_accuracy",
            save_best_only=True,
            verbose=1
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1
        ),
        tf.keras.callbacks.CSVLogger(
            os.path.join(LOG_DIR, f"phase{phase}_training.csv")
        ),
    ]


def plot_history(history1, history2, num_classes: int):
    """Plot training curves for both phases."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("AyurVision AI+ — MobileNetV2 Training History", fontsize=14, fontweight="bold")

    # Combine histories
    acc  = history1.history["accuracy"]       + history2.history["accuracy"]
    vacc = history1.history["val_accuracy"]   + history2.history["val_accuracy"]
    loss = history1.history["loss"]           + history2.history["loss"]
    vloss= history1.history["val_loss"]       + history2.history["val_loss"]
    ep1  = len(history1.history["accuracy"])

    for ax, y, yv, title, ylabel in zip(
        axes.flat,
        [acc, loss, acc, loss],
        [vacc, vloss, vacc, vloss],
        ["Accuracy", "Loss", "Accuracy (Fine-tune)", "Loss (Fine-tune)"],
        ["Accuracy", "Loss", "Accuracy", "Loss"],
    ):
        ax.plot(y,  label="Train", color="#1E8449")
        ax.plot(yv, label="Val",   color="#2E86C1")
        ax.axvline(ep1, color="red", linestyle="--", alpha=0.5, label="Phase 2 start")
        ax.set_title(title, fontweight="bold")
        ax.set_xlabel("Epoch")
        ax.set_ylabel(ylabel)
        ax.legend()
        ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plot_path = os.path.join(LOG_DIR, "training_curves.png")
    plt.savefig(plot_path, dpi=120, bbox_inches="tight")
    print(f"    ✅  Training curves saved: {plot_path}")
    plt.close()


def evaluate_model(model, test_gen, class_names: list):
    """Run evaluation and print classification report."""
    import tensorflow as tf
    from sklearn.metrics import classification_report, confusion_matrix

    print("\n📊  Evaluating on test set...")
    test_gen.reset()
    preds     = model.predict(test_gen, verbose=1)
    y_pred    = np.argmax(preds, axis=1)
    y_true    = test_gen.classes

    # Top-1 accuracy
    top1_acc = np.mean(y_pred == y_true)

    # Top-5 accuracy
    top5_preds = np.argsort(preds, axis=1)[:, -5:]
    top5_acc   = np.mean([y_true[i] in top5_preds[i] for i in range(len(y_true))])

    print(f"\n    📈  Top-1 Accuracy:  {top1_acc*100:.2f}%")
    print(f"    📈  Top-5 Accuracy:  {top5_acc*100:.2f}%")

    # Classification report
    report = classification_report(y_true, y_pred, target_names=class_names, zero_division=0)
    report_path = os.path.join(LOG_DIR, "classification_report.txt")
    with open(report_path, "w") as f:
        f.write(f"AyurVision AI+ — Classification Report\n")
        f.write(f"Top-1 Accuracy: {top1_acc*100:.2f}%\n")
        f.write(f"Top-5 Accuracy: {top5_acc*100:.2f}%\n\n")
        f.write(report)
    print(f"    📄  Full report saved: {report_path}")

    # Confusion matrix (small datasets only)
    if len(class_names) <= 30:
        cm = confusion_matrix(y_true, y_pred)
        plt.figure(figsize=(12, 10))
        sns.heatmap(cm, annot=True, fmt="d", cmap="Greens",
                    xticklabels=class_names, yticklabels=class_names)
        plt.title("AyurVision AI+ — Confusion Matrix", fontweight="bold")
        plt.tight_layout()
        cm_path = os.path.join(LOG_DIR, "confusion_matrix.png")
        plt.savefig(cm_path, dpi=100, bbox_inches="tight")
        print(f"    📊  Confusion matrix saved: {cm_path}")
        plt.close()

    return top1_acc, top5_acc


def export_tflite(model, class_names: list):
    """Export model to TFLite INT8 quantized format for mobile deployment."""
    import tensorflow as tf

    print("\n📱  Exporting to TFLite (INT8 quantized)...")
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]

    tflite_model = converter.convert()
    tflite_path  = MODEL_PATH.replace(".h5", "_int8.tflite")
    with open(tflite_path, "wb") as f:
        f.write(tflite_model)

    h5_size      = os.path.getsize(MODEL_PATH)     / 1024 / 1024
    tflite_size  = os.path.getsize(tflite_path)    / 1024 / 1024
    print(f"    ✅  TFLite model: {tflite_path}")
    print(f"    📦  Original .h5: {h5_size:.1f} MB")
    print(f"    📦  TFLite INT8:  {tflite_size:.1f} MB  ({(1 - tflite_size/h5_size)*100:.0f}% smaller)")


def main():
    import tensorflow as tf

    print("=" * 60)
    print("  AyurVision AI+ — Plant Classification Model Training")
    print("  MobileNetV2 Transfer Learning")
    print("=" * 60)

    # ── Check for --create-demo flag ──────────────────────────────────────────
    if "--create-demo" in sys.argv:
        create_demo_dataset()
        sys.exit(0)

    # ── Check TF version ──────────────────────────────────────────────────────
    print(f"\n🔧  TensorFlow version: {tf.__version__}")
    gpus = tf.config.list_physical_devices("GPU")
    print(f"🔧  GPUs available: {len(gpus)}  {'(GPU training!)' if gpus else '(CPU training — slower)'}")

    # ── Dataset check ─────────────────────────────────────────────────────────
    class_names = check_dataset()
    num_classes = len(class_names)

    # Save class names
    with open(CLASSES_PATH, "w") as f:
        json.dump(class_names, f, indent=2)
    print(f"\n✅  Class names saved: {CLASSES_PATH}")

    # ── Data generators ───────────────────────────────────────────────────────
    from tensorflow.keras.preprocessing.image import ImageDataGenerator

    # Training augmentation
    train_datagen = ImageDataGenerator(
        rescale=1.0 / 127.5,
        preprocessing_function=lambda x: x - 1.0,
        rotation_range=30,
        width_shift_range=0.15,
        height_shift_range=0.15,
        shear_range=0.10,
        zoom_range=0.20,
        horizontal_flip=True,
        brightness_range=[0.8, 1.2],
        validation_split=0.20,
        fill_mode="nearest",
    )
    # Val/test — only normalisation
    test_datagen = ImageDataGenerator(
        rescale=1.0 / 127.5,
        preprocessing_function=lambda x: x - 1.0,
    )

    train_gen = train_datagen.flow_from_directory(
        DATASET_DIR, target_size=IMG_SIZE, batch_size=BATCH_SIZE,
        class_mode="categorical", subset="training", shuffle=True,
        classes=class_names,
    )
    val_gen = train_datagen.flow_from_directory(
        DATASET_DIR, target_size=IMG_SIZE, batch_size=BATCH_SIZE,
        class_mode="categorical", subset="validation", shuffle=False,
        classes=class_names,
    )

    print(f"\n✅  Training samples:   {train_gen.samples}")
    print(f"✅  Validation samples: {val_gen.samples}")

    # ── Build model ───────────────────────────────────────────────────────────
    model, base = build_model(num_classes)

    # ══ Phase 1: Feature extraction (frozen base) ═════════════════════════════
    print("\n" + "=" * 60)
    print("  PHASE 1 — Feature Extraction (base frozen)")
    print("=" * 60)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=PHASE1_LR),
        loss="categorical_crossentropy",
        metrics=["accuracy", tf.keras.metrics.TopKCategoricalAccuracy(k=5, name="top5_accuracy")]
    )
    history1 = model.fit(
        train_gen,
        epochs=PHASE1_EPOCHS,
        validation_data=val_gen,
        callbacks=get_callbacks(1),
        verbose=1,
    )
    p1_best_val = max(history1.history["val_accuracy"])
    print(f"\n✅  Phase 1 complete — Best Val Accuracy: {p1_best_val*100:.2f}%")

    # ══ Phase 2: Fine-tuning (unfreeze last 30 layers) ════════════════════════
    print("\n" + "=" * 60)
    print("  PHASE 2 — Fine-tuning (last 30 layers unfrozen)")
    print("=" * 60)
    for layer in base.layers[-30:]:
        layer.trainable = True

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=PHASE2_LR),
        loss="categorical_crossentropy",
        metrics=["accuracy", tf.keras.metrics.TopKCategoricalAccuracy(k=5, name="top5_accuracy")]
    )
    history2 = model.fit(
        train_gen,
        epochs=PHASE2_EPOCHS,
        validation_data=val_gen,
        callbacks=get_callbacks(2),
        verbose=1,
    )
    p2_best_val = max(history2.history["val_accuracy"])
    print(f"\n✅  Phase 2 complete — Best Val Accuracy: {p2_best_val*100:.2f}%")

    # ── Save final model ──────────────────────────────────────────────────────
    model.save(MODEL_PATH)
    print(f"\n✅  Final model saved: {MODEL_PATH}")

    # ── Evaluate ──────────────────────────────────────────────────────────────
    test_gen = test_datagen.flow_from_directory(
        DATASET_DIR, target_size=IMG_SIZE, batch_size=BATCH_SIZE,
        class_mode="categorical", shuffle=False, classes=class_names,
    )
    top1, top5 = evaluate_model(model, test_gen, class_names)

    # ── Plot training curves ──────────────────────────────────────────────────
    plot_history(history1, history2, num_classes)

    # ── Export TFLite ─────────────────────────────────────────────────────────
    export_tflite(model, class_names)

    # ── Summary ──────────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("  TRAINING COMPLETE — Summary")
    print("=" * 60)
    print(f"  Classes trained:    {num_classes}")
    print(f"  Phase 1 best val:   {p1_best_val*100:.2f}%")
    print(f"  Phase 2 best val:   {p2_best_val*100:.2f}%")
    print(f"  Final Top-1 Acc:    {top1*100:.2f}%")
    print(f"  Final Top-5 Acc:    {top5*100:.2f}%")
    print(f"  Model saved to:     {MODEL_PATH}")
    print(f"  Class names:        {CLASSES_PATH}")
    print(f"  Training logs:      {LOG_DIR}/")
    print("=" * 60)
    print("\n🚀  Run the app:  streamlit run app.py\n")


if __name__ == "__main__":
    main()
