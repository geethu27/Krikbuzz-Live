"""Image validation and MobileNetV2 preprocessing for NeuroScan AI."""

from __future__ import annotations

import io
from typing import Any

import numpy as np
from PIL import Image, UnidentifiedImageError

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
TARGET_SIZE = (224, 224)


class ImageValidationError(ValueError):
    """Raised when an uploaded image fails validation or decoding."""


def _is_allowed_extension(filename: str) -> bool:
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[-1].lower()
    return ext in ALLOWED_EXTENSIONS


def mobilenet_v2_preprocess(arr: np.ndarray) -> np.ndarray:
    """Apply MobileNetV2 input scaling (map [0, 255] float32 to [-1.0, 1.0]).

    Matches `tf.keras.applications.mobilenet_v2.preprocess_input` exactly.
    """
    return (arr.astype(np.float32) / 127.5) - 1.0


def validate_and_load_image(
    file_bytes: bytes,
    filename: str = "",
) -> tuple[Image.Image, dict[str, Any]]:
    """Validate uploaded bytes and return an RGB PIL image plus metadata."""
    if filename and not _is_allowed_extension(filename):
        raise ImageValidationError(
            "Unsupported file format. Please upload a JPG, JPEG, or PNG brain MRI image."
        )

    if not file_bytes:
        raise ImageValidationError("Uploaded file is empty.")

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise ImageValidationError(
            f"File exceeds the maximum allowed size of {MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB."
        )

    try:
        with Image.open(io.BytesIO(file_bytes)) as img:
            img.verify()

        with Image.open(io.BytesIO(file_bytes)) as img:
            img.load()
            original_format = img.format or "UNKNOWN"
            original_mode = img.mode
            original_width, original_height = img.size

            if original_format.upper() not in {"JPEG", "PNG"}:
                raise ImageValidationError(
                    f"Unsupported decoded image format '{original_format}'. Only JPEG and PNG are supported."
                )

            rgb_image = img.convert("RGB")
    except ImageValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageValidationError(
            "Unable to open or decode the uploaded image. Please ensure it is a valid MRI image file."
        ) from exc

    metadata = {
        "filename": filename or "uploaded_mri",
        "format": original_format,
        "original_mode": original_mode,
        "original_width": original_width,
        "original_height": original_height,
        "file_size_bytes": len(file_bytes),
    }
    return rgb_image, metadata


def preprocess_image(rgb_image: Image.Image) -> np.ndarray:
    """Resize RGB image to 224x224 and apply MobileNetV2 preprocessing."""
    if rgb_image.mode != "RGB":
        rgb_image = rgb_image.convert("RGB")

    resized = rgb_image.resize(TARGET_SIZE, Image.Resampling.BILINEAR)
    arr = np.asarray(resized, dtype=np.float32)
    preprocessed = mobilenet_v2_preprocess(arr)
    return np.expand_dims(preprocessed, axis=0)
