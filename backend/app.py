"""Flask API server for NeuroScan AI – Brain MRI Review Assistant."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request
from flask_cors import CORS

from prediction import MISSING_MODEL_MESSAGE, ModelNotLoadedError, ModelService
from preprocessing import MAX_FILE_SIZE_BYTES, ImageValidationError, validate_and_load_image
from summary import answer_question, generate_review_summary


def create_app(model_dir: Path | str | None = None) -> Flask:
    """Create and configure the NeuroScan AI Flask application."""
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE_BYTES
    CORS(app)

    model_service = ModelService(model_dir=model_dir)
    model_service.load()

    app.extensions["model_service"] = model_service
    app.extensions["analyzed_count"] = 0

    @app.errorhandler(413)
    def handle_file_too_large(_err: Any):
        return (
            jsonify(
                {
                    "error": (
                        f"Uploaded file exceeds the maximum allowed size of "
                        f"{MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB."
                    )
                }
            ),
            413,
        )

    @app.get("/api/health")
    def health():
        svc: ModelService = app.extensions["model_service"]
        return jsonify(
            {
                "status": "ok",
                "service": "NeuroScan AI Backend",
                "model_loaded": svc.model_loaded,
                "model_error": None if svc.model_loaded else (svc.load_error or MISSING_MODEL_MESSAGE),
                "classes": svc.class_names,
                "analyzed_count": app.extensions["analyzed_count"],
            }
        )

    @app.post("/api/predict")
    def predict():
        svc: ModelService = app.extensions["model_service"]
        if not svc.model_loaded:
            return (
                jsonify({"error": svc.load_error or MISSING_MODEL_MESSAGE}),
                503,
            )

        uploaded_file = request.files.get("file") or request.files.get("image")
        if uploaded_file is None or not uploaded_file.filename:
            return jsonify({"error": "No MRI image file was uploaded."}), 400

        try:
            file_bytes = uploaded_file.read()
            rgb_image, image_info = validate_and_load_image(
                file_bytes=file_bytes,
                filename=uploaded_file.filename,
            )
            prediction = svc.predict(rgb_image)
            summary = generate_review_summary(prediction, image_info=image_info)
            app.extensions["analyzed_count"] += 1

            return jsonify(
                {
                    **prediction,
                    "image_info": image_info,
                    "summary": summary,
                    "analyzed_count": app.extensions["analyzed_count"],
                }
            )
        except ImageValidationError as exc:
            return jsonify({"error": str(exc)}), 400
        except ModelNotLoadedError as exc:
            return jsonify({"error": str(exc)}), 503
        except Exception as exc:
            return jsonify({"error": f"Prediction failed: {exc}"}), 500

    @app.post("/api/ask")
    def ask():
        payload = request.get_json(silent=True) or {}
        question = payload.get("question", "")
        analysis_context = payload.get("analysis") or {}

        try:
            result = answer_question(question=question, analysis_context=analysis_context)
            return jsonify(result)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception as exc:
            return jsonify({"error": f"Failed to answer question: {exc}"}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
