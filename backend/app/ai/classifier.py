"""
AI Waste Classifier Module for EcoTrace.
The installed TrashNet baseline predicts five classes; all other EcoTrace
categories remain available for manual resident selection.
"""
import json
import logging
import os

import numpy as np
from PIL import Image

from app.ai.image_preprocessing import preprocess_image

logger = logging.getLogger(__name__)

WASTE_CATEGORIES = [
    "Plastic",
    "Paper",
    "Glass",
    "Metal",
    "Organic",
    "E-Waste",
    "Construction Waste",
    "Mixed Waste",
    "Other",
]
DEFAULT_CLASS_ORDER = ["Paper", "Glass", "Metal", "Plastic", "Other"]
UNSUPPORTED_CATEGORIES = ["Organic", "E-Waste", "Construction Waste", "Mixed Waste"]
LOW_CONFIDENCE_THRESHOLD = float(os.getenv("AI_CLASSIFIER_CONFIDENCE_THRESHOLD", "0.60"))


class AIWasteClassifier:
    _instance = None
    _model = None
    _model_loaded = False
    _class_order = DEFAULT_CLASS_ORDER
    _model_name = "MobileNetV2-TrashNet"
    _model_version = "v1.0"

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(AIWasteClassifier, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._model_loaded:
            self._load_model()

    def _model_directory(self):
        return os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "ai_models", "classification")
        )

    def _get_model_path(self):
        path = os.path.join(self._model_directory(), "mobilenetv2_waste.keras")
        return path if os.path.exists(path) else None

    def _load_model(self):
        model_path = self._get_model_path()
        metadata_path = os.path.join(self._model_directory(), "mobilenetv2_waste.classes.json")
        if not model_path or not os.path.exists(metadata_path):
            logger.info("[AI] Fine-tuned five-class waste model and class metadata are not installed.")
            self._model = None
            self._model_loaded = True
            return

        try:
            with open(metadata_path, encoding="utf-8") as file:
                metadata = json.load(file)
            class_order = metadata.get("class_order")
            if (
                not isinstance(class_order, list)
                or not class_order
                or any(category not in WASTE_CATEGORIES for category in class_order)
            ):
                raise ValueError("Model class metadata contains an invalid class order.")

            import tensorflow as tf

            model = tf.keras.models.load_model(model_path)
            if int(model.output_shape[-1]) != len(class_order):
                raise ValueError("Model output count does not match its saved class order.")
            self._model = model
            self._class_order = class_order
            self._model_loaded = True
            logger.info("[AI] Loaded five-class waste classifier from %s", model_path)
        except Exception:
            logger.exception("[AI] Could not load the trained waste classifier.")
            self._model = None
            self._model_loaded = True

    def classify_image(self, image_path):
        if not os.path.exists(image_path):
            return {
                "prediction_status": "error",
                "predicted_category": None,
                "confidence": None,
                "model_name": self._model_name,
                "model_version": self._model_version,
                "details": "Image file does not exist on disk",
            }

        if self._model is None:
            return {
                "prediction_status": "model_unavailable",
                "predicted_category": None,
                "confidence": None,
                "model_name": self._model_name,
                "model_version": self._model_version,
                "supported_categories": self._class_order,
                "unsupported_categories": UNSUPPORTED_CATEGORIES,
                "details": "The trained five-class TrashNet model is unavailable. Choose from all EcoTrace categories manually.",
            }

        try:
            with Image.open(image_path) as image:
                img_batch = np.expand_dims(preprocess_image(image), axis=0)

            predictions = self._model.predict(img_batch, verbose=0)[0]
            top_index = int(np.argmax(predictions))
            confidence = float(predictions[top_index])
            candidate = self._class_order[top_index]
            common = {
                "confidence": round(confidence, 4),
                "model_name": self._model_name,
                "model_version": self._model_version,
                "supported_categories": self._class_order,
                "unsupported_categories": UNSUPPORTED_CATEGORIES,
            }

            if confidence < LOW_CONFIDENCE_THRESHOLD:
                return {
                    **common,
                    "prediction_status": "low_confidence",
                    "predicted_category": None,
                    "candidate_category": candidate,
                    "manual_category_required": True,
                    "available_categories": WASTE_CATEGORIES,
                    "details": (
                        f"Top candidate was {candidate} at {confidence * 100:.1f}% confidence; "
                        "select a category manually."
                    ),
                }

            return {
                **common,
                "prediction_status": "completed",
                "predicted_category": candidate,
                "manual_category_required": False,
                "details": f"Classified as {candidate} with {confidence * 100:.1f}% confidence.",
            }
        except Exception as error:
            logger.exception("[AI] Error during waste image prediction.")
            return {
                "prediction_status": "failed",
                "predicted_category": None,
                "confidence": None,
                "model_name": self._model_name,
                "model_version": self._model_version,
                "details": f"Classification error: {error}",
            }


waste_classifier = AIWasteClassifier()
