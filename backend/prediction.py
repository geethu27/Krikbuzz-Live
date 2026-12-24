"""Model loading and inference service for NeuroScan AI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from preprocessing import preprocess_image

DEFAULT_MODEL_DIR = Path(__file__).resolve().parent / "model"
MODEL_FILENAME = "neuroscan_model.keras"
CLASS_NAMES_FILENAME = "class_names.json"
DEFAULT_CLASSES = ["glioma", "meningioma", "notumor", "pituitary"]

MISSING_MODEL_MESSAGE = (
    "Trained model not found. Please complete the Google Colab training process "
    "and add the exported model files."
)

LOW_CONFIDENCE_THRESHOLD = 0.70
LOW_MARGIN_THRESHOLD = 0.15


class ModelNotLoadedError(RuntimeError):
    """Raised when inference is requested before a trained model is loaded."""


class ModelService:
    """Loads the exported Keras model and runs validated MRI predictions."""

    def __init__(self, model_dir: Path | str | None = None) -> None:
        self.model_dir = Path(model_dir) if model_dir else DEFAULT_MODEL_DIR
        self.model_path = self.model_dir / MODEL_FILENAME
        self.class_names_path = self.model_dir / CLASS_NAMES_FILENAME
        self.model: Any = None
        self.class_names: list[str] = list(DEFAULT_CLASSES)
        self.model_loaded: bool = False
        self.load_error: str | None = None

    def load(self) -> bool:
        """Attempt to load the trained Keras model and class names from disk."""
        self.model = None
        self.model_loaded = False
        self.load_error = None

        if not self.model_path.exists() or not self.class_names_path.exists():
            self.load_error = MISSING_MODEL_MESSAGE
            return False

        try:
            with open(self.class_names_path, "r", encoding="utf-8") as f:
                loaded_classes = json.load(f)
            if not isinstance(loaded_classes, list) or len(loaded_classes) != 4:
                raise ValueError("class_names.json must be a JSON list of 4 class names.")
            self.class_names = [str(c) for c in loaded_classes]
        except Exception as exc:
            self.load_error = f"Failed to load class_names.json: {exc}"
            return False

        try:
            import tensorflow as tf  # Imported here so missing TF yields a clear status

            self.model = tf.keras.models.load_model(str(self.model_path))
            self.model_loaded = True
            return True
        except ImportError as exc:
            self.load_error = (
                f"TensorFlow is not installed in this Python environment ({exc}). "
                "Install backend dependencies from backend/requirements.txt."
            )
            return False
        except Exception as exc:
            self.load_error = f"Failed to load trained model from {self.model_path.name}: {exc}"
            return False

    def predict(self, rgb_image: Image.Image) -> dict[str, Any]:
        """Run inference on an RGB PIL image and return structured review output."""
        if not self.model_loaded or self.model is None:
            raise ModelNotLoadedError(self.load_error or MISSING_MODEL_MESSAGE)

        batch = preprocess_image(rgb_image)
        raw_probs = self.model.predict(batch, verbose=0)[0]
        probs = [float(p) for p in raw_probs]

        if len(probs) != len(self.class_names):
            raise RuntimeError(
                f"Model output size ({len(probs)}) does not match class_names ({len(self.class_names)})."
            )

        sorted_indices = np.argsort(probs)[::-1]
        top_idx = int(sorted_indices[0])
        second_idx = int(sorted_indices[1])

        predicted_class = self.class_names[top_idx]
        confidence = float(probs[top_idx])
        margin = float(probs[top_idx] - probs[second_idx])

        class_probabilities = {
            cls_name: round(float(prob), 6)
            for cls_name, prob in zip(self.class_names, probs)
        }

        is_uncertain = confidence < LOW_CONFIDENCE_THRESHOLD or margin < LOW_MARGIN_THRESHOLD
        uncertainty_message = (
            "Uncertain prediction – further review is required."
            if is_uncertain
            else None
        )

        if predicted_class == "notumor":
            review_status = "NO_TUMOR_PREDICTED"
            review_message = (
                "No tumor predicted by the model. This does not rule out disease "
                "and must not replace professional radiologist evaluation."
            )
        else:
            review_status = "REVIEW_REQUIRED"
            review_message = (
                f"Predicted category '{predicted_class}' requires review by a qualified radiologist."
            )

        return {
            "predicted_class": predicted_class,
            "confidence": round(confidence, 6),
            "class_probabilities": class_probabilities,
            "review_status": review_status,
            "review_message": review_message,
            "is_uncertain": is_uncertain,
            "uncertainty_message": uncertainty_message,
            "disclaimer": (
                "Softmax confidence scores are not medically calibrated probabilities. "
                "NeuroScan AI is an experimental prototype, not a medical diagnostic tool."
            ),
        }
