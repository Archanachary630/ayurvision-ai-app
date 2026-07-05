"""
AyurVision AI+ - Plant Identification Model
MobileNetV2-based transfer learning for medicinal plant classification
"""

import os
import json
import hashlib
import numpy as np
from PIL import Image

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(BASE_DIR, "models", "plant_model.h5")
CLASS_PATH = os.path.join(BASE_DIR, "models", "class_names.json")

IMG_SIZE = (224, 224)
_model = None


# ------------------------------------------------
# Load class names used during training
# ------------------------------------------------
if os.path.exists(CLASS_PATH):
    with open(CLASS_PATH) as f:
        PLANT_CLASSES = json.load(f)
else:
    print("⚠ class_names.json not found")
    PLANT_CLASSES = []


# ------------------------------------------------
# Load trained model
# ------------------------------------------------
def load_model():
    global _model

    if _model is not None:
        return _model

    try:
        import tensorflow as tf

        print("Looking for model at:", MODEL_PATH)

        if os.path.exists(MODEL_PATH):

            print("Loading trained model...")

            _model = tf.keras.models.load_model(MODEL_PATH)

            print("✅ Model loaded successfully")

            return _model

        else:
            print("❌ Model file NOT found")

    except Exception as e:
        print("❌ Model loading failed:", e)

    return None


# ------------------------------------------------
# Image preprocessing
# ------------------------------------------------
def preprocess_image(image: Image.Image) -> np.ndarray:

    img = image.convert("RGB").resize(IMG_SIZE)

    arr = np.array(img, dtype=np.float32)

    # same normalization used during training
    arr = arr / 127.5 - 1.0

    return np.expand_dims(arr, axis=0)


# ------------------------------------------------
# Plant prediction
# ------------------------------------------------
def identify_plant(image: Image.Image) -> dict:

    model = load_model()

    if model is not None:
        try:

            # Test Time Augmentation
            images = []

            images.append(preprocess_image(image))
            images.append(preprocess_image(image.transpose(Image.FLIP_LEFT_RIGHT)))
            images.append(preprocess_image(image.rotate(10)))
            images.append(preprocess_image(image.rotate(-10)))

            batch = np.vstack(images)

            predictions = model.predict(batch, verbose=0)

            preds = np.mean(predictions, axis=0)

            if len(preds) != len(PLANT_CLASSES):
                print("Prediction size mismatch")
                return _demo_predict(image)

            top5_idx = np.argsort(preds)[::-1][:5]

            top5 = [(PLANT_CLASSES[i], float(preds[i])) for i in top5_idx]

            if top5[0][1] < 0.45:
                return {
                    "plant_name": "Unknown Plant",
                    "confidence": top5[0][1],
                    "top5": top5,
                    "using_demo": False
                }

            return {
                "plant_name": top5[0][0],
                "confidence": top5[0][1],
                "top5": top5,
                "using_demo": False
            }

        except Exception as e:
            print("Prediction failed:", e)

    return _demo_predict(image)


# ------------------------------------------------
# Demo fallback predictor
# ------------------------------------------------
def _image_hash(arr: np.ndarray) -> int:
    small = arr[::8, ::8, :].astype(np.uint8).tobytes()
    return int(hashlib.md5(small).hexdigest()[:8], 16)


def _demo_predict(image: Image.Image) -> dict:

    img = image.convert("RGB").resize((128, 128))
    arr = np.array(img, dtype=np.float32)

    r = arr[:,:,0]
    g = arr[:,:,1]

    rm = r.mean()/255
    gm = g.mean()/255

    is_green = (gm > rm + 0.05)

    if is_green:
        plant = "Tulsi"
    elif rm > 0.55 and gm > 0.5:
        plant = "Turmeric"
    else:
        plant = "Neem"

    confidence = 0.80

    return {
        "plant_name": plant,
        "confidence": confidence,
        "top5": [(plant, confidence)],
        "using_demo": True
    }


# ------------------------------------------------
# Confidence helpers
# ------------------------------------------------
def get_confidence_color(confidence: float) -> str:

    if confidence >= 0.85:
        return "#27AE60"

    elif confidence >= 0.70:
        return "#E67E22"

    else:
        return "#C0392B"


def get_confidence_label(confidence: float) -> str:

    if confidence >= 0.85:
        return "High Confidence ✅"

    elif confidence >= 0.70:
        return "Medium Confidence ⚠️"

    else:
        return "Low Confidence — Please retake a clearer photo 📷"