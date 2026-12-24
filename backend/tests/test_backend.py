"""Automated tests for NeuroScan AI backend preprocessing, API, and Q&A."""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app
from prediction import MISSING_MODEL_MESSAGE
from preprocessing import (
    ImageValidationError,
    mobilenet_v2_preprocess,
    preprocess_image,
    validate_and_load_image,
)
from summary import answer_question, generate_review_summary


def _make_image_bytes(mode: str = "RGB", size: tuple[int, int] = (512, 512), fmt: str = "PNG") -> bytes:
    arr = np.full((size[1], size[0], 3), 128, dtype=np.uint8)
    img = Image.fromarray(arr, mode="RGB")
    if mode != "RGB":
        img = img.convert(mode)
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


class _FakeLoadedModel:
    """Deterministic stub simulating a loaded Keras model for API contract tests."""

    def __init__(self, probs: list[float]) -> None:
        self._probs = np.array([probs], dtype=np.float32)

    def predict(self, batch: np.ndarray, verbose: int = 0) -> np.ndarray:
        assert batch.shape == (1, 224, 224, 3)
        assert batch.dtype == np.float32
        assert float(batch.min()) >= -1.0001 and float(batch.max()) <= 1.0001
        return self._probs


def test_validate_and_load_image_converts_modes_to_rgb():
    for mode in ("RGB", "L", "RGBA", "P"):
        raw = _make_image_bytes(mode=mode, size=(300, 240), fmt="PNG")
        rgb_img, meta = validate_and_load_image(raw, filename=f"scan_{mode}.png")
        assert rgb_img.mode == "RGB"
        assert meta["original_width"] == 300
        assert meta["original_height"] == 240
        assert meta["format"] == "PNG"


def test_validate_and_load_image_rejects_invalid_files():
    with pytest.raises(ImageValidationError):
        validate_and_load_image(b"not an image", filename="notes.txt")

    with pytest.raises(ImageValidationError):
        validate_and_load_image(b"", filename="empty.jpg")

    with pytest.raises(ImageValidationError):
        validate_and_load_image(b"corrupted-jpeg-bytes", filename="corrupted.jpg")


def test_preprocess_image_shape_and_mobilenet_scaling():
    raw = _make_image_bytes(mode="L", size=(512, 512), fmt="PNG")
    rgb_img, _ = validate_and_load_image(raw, filename="gray.png")
    batch = preprocess_image(rgb_img)

    assert batch.shape == (1, 224, 224, 3)
    assert batch.dtype == np.float32
    expected = mobilenet_v2_preprocess(np.full((1, 224, 224, 3), 128.0, dtype=np.float32))
    np.testing.assert_allclose(batch, expected, atol=1e-5)


def test_health_and_predict_when_model_missing(tmp_path: Path):
    app = create_app(model_dir=tmp_path)
    client = app.test_client()

    health_res = client.get("/api/health")
    assert health_res.status_code == 200
    health_data = health_res.get_json()
    assert health_data["model_loaded"] is False
    assert health_data["model_error"] == MISSING_MODEL_MESSAGE

    img_bytes = _make_image_bytes(mode="RGB", fmt="JPEG")
    pred_res = client.post(
        "/api/predict",
        data={"file": (io.BytesIO(img_bytes), "test_mri.jpg")},
        content_type="multipart/form-data",
    )
    assert pred_res.status_code == 503
    assert pred_res.get_json()["error"] == MISSING_MODEL_MESSAGE


def test_predict_endpoint_contract_and_review_rules(tmp_path: Path):
    app = create_app(model_dir=tmp_path)
    svc = app.extensions["model_service"]
    svc.class_names = ["glioma", "meningioma", "notumor", "pituitary"]
    svc.model = _FakeLoadedModel([0.92, 0.03, 0.02, 0.03])
    svc.model_loaded = True
    svc.load_error = None

    client = app.test_client()
    img_bytes = _make_image_bytes(mode="L", fmt="JPEG")
    res = client.post(
        "/api/predict",
        data={"file": (io.BytesIO(img_bytes), "glioma_sample.jpg")},
        content_type="multipart/form-data",
    )
    assert res.status_code == 200
    data = res.get_json()

    assert data["predicted_class"] == "glioma"
    assert data["confidence"] == pytest.approx(0.92, abs=1e-5)
    assert set(data["class_probabilities"].keys()) == {"glioma", "meningioma", "notumor", "pituitary"}
    assert data["review_status"] == "REVIEW_REQUIRED"
    assert data["is_uncertain"] is False
    assert "Glioma" in data["summary"]["summary_text"]
    assert data["analyzed_count"] == 1


def test_predict_endpoint_notumor_and_uncertain_rules(tmp_path: Path):
    app = create_app(model_dir=tmp_path)
    svc = app.extensions["model_service"]
    svc.class_names = ["glioma", "meningioma", "notumor", "pituitary"]
    svc.model = _FakeLoadedModel([0.20, 0.15, 0.55, 0.10])
    svc.model_loaded = True
    svc.load_error = None

    client = app.test_client()
    img_bytes = _make_image_bytes(mode="RGB", fmt="PNG")
    res = client.post(
        "/api/predict",
        data={"file": (io.BytesIO(img_bytes), "notumor_uncertain.png")},
        content_type="multipart/form-data",
    )
    assert res.status_code == 200
    data = res.get_json()

    assert data["predicted_class"] == "notumor"
    assert data["review_status"] == "NO_TUMOR_PREDICTED"
    assert "does not rule out disease" in data["review_message"]
    assert data["is_uncertain"] is True
    assert data["uncertainty_message"] == "Uncertain prediction – further review is required."


def test_predict_rejects_invalid_upload_even_when_model_loaded(tmp_path: Path):
    app = create_app(model_dir=tmp_path)
    svc = app.extensions["model_service"]
    svc.model = _FakeLoadedModel([0.9, 0.05, 0.03, 0.02])
    svc.model_loaded = True

    client = app.test_client()
    res = client.post(
        "/api/predict",
        data={"file": (io.BytesIO(b"hello"), "bad.txt")},
        content_type="multipart/form-data",
    )
    assert res.status_code == 400
    assert "Unsupported file format" in res.get_json()["error"]


def test_ask_endpoint_grounded_and_refuses_clinical_invention(tmp_path: Path):
    app = create_app(model_dir=tmp_path)
    client = app.test_client()

    analysis_context = {
        "predicted_class": "meningioma",
        "confidence": 0.88,
        "class_probabilities": {
            "glioma": 0.05,
            "meningioma": 0.88,
            "notumor": 0.03,
            "pituitary": 0.04,
        },
        "review_status": "REVIEW_REQUIRED",
        "is_uncertain": False,
        "image_info": {"filename": "mri.jpg", "original_width": 512, "original_height": 512, "format": "JPEG"},
    }

    res_scores = client.post(
        "/api/ask",
        json={"question": "What are the scores for all four categories?", "analysis": analysis_context},
    )
    assert res_scores.status_code == 200
    ans_scores = res_scores.get_json()["answer"]
    assert "Meningioma: 88.0%" in ans_scores
    assert "Glioma: 5.0%" in ans_scores

    res_size = client.post(
        "/api/ask",
        json={"question": "What is the tumor size and stage?", "analysis": analysis_context},
    )
    assert res_size.status_code == 200
    ans_size = res_size.get_json()["answer"]
    assert "cannot determine tumor size" in ans_size.lower()


def test_real_exported_model_consistency_if_present():
    """If the real Colab-trained model has been exported, verify API matches direct model.predict."""
    model_path = BACKEND_DIR / "model" / "neuroscan_model.keras"
    class_names_path = BACKEND_DIR / "model" / "class_names.json"
    if not model_path.exists() or not class_names_path.exists():
        pytest.skip("Real exported model not yet placed in backend/model/.")

    tf = pytest.importorskip("tensorflow")
    direct_model = tf.keras.models.load_model(str(model_path))
    with open(class_names_path, "r", encoding="utf-8") as f:
        class_names = json.load(f)

    img_bytes = _make_image_bytes(mode="RGB", size=(512, 512), fmt="JPEG")
    rgb_img, _ = validate_and_load_image(img_bytes, "consistency.jpg")
    direct_probs = direct_model.predict(preprocess_image(rgb_img), verbose=0)[0]

    app = create_app()
    client = app.test_client()
    res = client.post(
        "/api/predict",
        data={"file": (io.BytesIO(img_bytes), "consistency.jpg")},
        content_type="multipart/form-data",
    )
    assert res.status_code == 200
    api_data = res.get_json()
    for idx, cls_name in enumerate(class_names):
        assert api_data["class_probabilities"][cls_name] == pytest.approx(float(direct_probs[idx]), abs=1e-4)
