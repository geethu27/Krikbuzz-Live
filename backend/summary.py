"""Grounded MRI Review Summary and Ask NeuroScan AI Q&A generator."""

from __future__ import annotations

from typing import Any

DISPLAY_LABELS = {
    "glioma": "Glioma",
    "meningioma": "Meningioma",
    "notumor": "No Tumor",
    "pituitary": "Pituitary",
}

UNSUPPORTED_CLINICAL_KEYWORDS = (
    "size",
    "diameter",
    "volume",
    "location",
    "lobe",
    "hemisphere",
    "where",
    "stage",
    "grade",
    "severity",
    "aggressive",
    "metastasis",
    "spread",
    "prognosis",
    "survival",
    "treatment",
    "surgery",
    "chemo",
    "radiation",
    "medication",
    "diagnose",
    "diagnosis",
    "biopsy",
    "symptom",
)


def _fmt_label(class_name: str) -> str:
    return DISPLAY_LABELS.get(class_name, class_name.title())


def generate_review_summary(
    prediction: dict[str, Any],
    image_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate a concise, structured MRI Review Summary strictly from model output."""
    predicted_class = prediction["predicted_class"]
    display_class = _fmt_label(predicted_class)
    confidence_pct = round(float(prediction["confidence"]) * 100, 1)
    review_status = prediction["review_status"]
    review_label = (
        "REVIEW REQUIRED" if review_status == "REVIEW_REQUIRED" else "NO TUMOR PREDICTED"
    )
    is_uncertain = bool(prediction.get("is_uncertain", False))
    probs = prediction["class_probabilities"]

    if predicted_class == "notumor":
        explanation = (
            "The model classified the uploaded MRI image as No Tumor with the highest predicted score. "
            "No tumor predicted by the model does not rule out disease."
        )
    else:
        explanation = (
            f"The model classified the uploaded MRI image as {predicted_class} "
            "with the highest predicted score."
        )

    if is_uncertain:
        explanation += " Uncertain prediction – further review is required."

    lines = [
        "MRI REVIEW SUMMARY",
        "",
        f"Uploaded image status: Validated ({image_info.get('original_width', '?')}x{image_info.get('original_height', '?')} {image_info.get('format', 'Image')})"
        if image_info
        else "Uploaded image status: Validated",
        f"Predicted category: {display_class}",
        f"Model confidence: {confidence_pct:.1f}% (softmax score, not a calibrated clinical probability)",
        f"Review status: {review_label}",
        "",
        "Class scores:",
    ]
    for cls_name, prob in sorted(probs.items(), key=lambda item: item[1], reverse=True):
        lines.append(f"- {_fmt_label(cls_name)}: {prob * 100:.1f}%")

    lines.extend(
        [
            "",
            explanation,
            "",
            "This is an AI-generated classification result, not a medical diagnosis.",
            "Final interpretation must be made by a qualified radiologist.",
        ]
    )

    return {
        "summary_text": "\n".join(lines),
        "predicted_category": display_class,
        "confidence_percent": confidence_pct,
        "review_label": review_label,
        "explanation": explanation,
        "radiologist_reminder": "Final interpretation must be made by a qualified radiologist.",
    }


def answer_question(question: str, analysis_context: dict[str, Any]) -> dict[str, Any]:
    """Answer a user question strictly grounded in the current MRI prediction context."""
    q = (question or "").strip()
    if not q:
        raise ValueError("Please enter a question.")

    if not analysis_context or "predicted_class" not in analysis_context:
        raise ValueError("No active MRI analysis context found. Please analyze an MRI image first.")

    q_lower = q.lower()
    predicted_class = analysis_context["predicted_class"]
    display_class = _fmt_label(predicted_class)
    confidence = float(analysis_context["confidence"])
    confidence_pct = round(confidence * 100, 1)
    probs: dict[str, float] = analysis_context.get("class_probabilities", {})
    review_status = analysis_context.get("review_status", "REVIEW_REQUIRED")
    is_uncertain = bool(analysis_context.get("is_uncertain", False))
    image_info = analysis_context.get("image_info") or {}

    sorted_probs = sorted(probs.items(), key=lambda item: item[1], reverse=True)
    scores_str = ", ".join(f"{_fmt_label(k)}: {v * 100:.1f}%" for k, v in sorted_probs)

    # Guardrail 1: Refuse to invent unsupported clinical details
    if any(kw in q_lower for kw in UNSUPPORTED_CLINICAL_KEYWORDS):
        answer = (
            "I cannot determine tumor size, exact anatomical location, stage, grade, severity, "
            "treatment options, or a medical diagnosis from this image. "
            f"The deep learning model only outputs image-level classification scores across four categories "
            f"(currently highest for {display_class} at {confidence_pct:.1f}%). "
            "A qualified radiologist must evaluate the full MRI study and clinical context."
        )
        return {"answer": answer, "answer_type": "scope_limitation"}

    # Question about all four category scores
    if any(phrase in q_lower for phrase in ("all four", "all 4", "all categories", "all classes", "probabilities", "scores for")):
        answer = (
            f"Based on the model's output for the uploaded MRI image, the four class scores are: {scores_str}. "
            f"Note that these are softmax scores from the classifier, not medically calibrated probabilities."
        )
        return {"answer": answer, "answer_type": "class_probabilities"}

    # Question about certainty / uncertainty
    if any(phrase in q_lower for phrase in ("certain", "uncertain", "sure", "reliable", "trust")):
        if is_uncertain:
            answer = (
                f"The model's prediction ({display_class} at {confidence_pct:.1f}%) is flagged as uncertain "
                "(low confidence or small margin between the top two categories). "
                "Further review by a qualified radiologist is required."
            )
        else:
            answer = (
                f"The model assigned its highest softmax score to {display_class} ({confidence_pct:.1f}%). "
                "However, softmax confidence is not a medically calibrated probability and does not guarantee "
                "clinical accuracy; radiologist review is still required."
            )
        return {"answer": answer, "answer_type": "certainty"}

    # Question about why marked for review
    if "review" in q_lower or "why" in q_lower:
        if review_status == "REVIEW_REQUIRED":
            answer = (
                f"This image was marked REVIEW_REQUIRED because the model's highest score was for "
                f"{display_class} ({confidence_pct:.1f}%), which is a potential tumor category. "
                + ("Additionally, the prediction was flagged as uncertain. " if is_uncertain else "")
                + "All AI-assisted results require final evaluation by a qualified radiologist."
            )
        else:
            answer = (
                f"The model predicted No Tumor ({confidence_pct:.1f}%), so it was labeled NO_TUMOR_PREDICTED. "
                "However, this does not rule out disease, and a qualified radiologist must still perform the final review."
            )
        return {"answer": answer, "answer_type": "review_status"}

    # Question about confidence score
    if "confidence" in q_lower or "score" in q_lower or "highest" in q_lower or "percent" in q_lower:
        answer = (
            f"The highest model score is for {display_class} at {confidence_pct:.1f}% "
            f"(raw score: {confidence:.4f}). All four category scores: {scores_str}."
        )
        return {"answer": answer, "answer_type": "confidence"}

    # Question about what the prediction means / predicted category
    if any(phrase in q_lower for phrase in ("predicted", "category", "class", "mean", "result", "what is")):
        if predicted_class == "notumor":
            meaning = (
                "The model assigned the highest score to No Tumor, meaning the image pattern most closely "
                "matched the 'notumor' training category. This does not rule out disease."
            )
        else:
            meaning = (
                f"The model assigned the highest score to {display_class}, meaning the image features most closely "
                f"matched the '{predicted_class}' training category. This is an AI classification output, not a diagnosis."
            )
        answer = (
            f"1. Model prediction: {display_class} ({confidence_pct:.1f}%).\n"
            f"2. Explanation: {meaning}\n"
            "3. Medical decision: Must be made by a qualified radiologist."
        )
        return {"answer": answer, "answer_type": "prediction_meaning"}

    # Question about image dimensions / format
    if any(phrase in q_lower for phrase in ("size", "dimension", "resolution", "format", "image info", "pixel")):
        if image_info:
            answer = (
                f"The uploaded image ({image_info.get('filename', 'uploaded_mri')}) has original dimensions "
                f"{image_info.get('original_width', '?')}x{image_info.get('original_height', '?')} pixels, "
                f"format {image_info.get('format', 'unknown')}, and was resized to 224x224 RGB for MobileNetV2 inference."
            )
            return {"answer": answer, "answer_type": "image_metadata"}

    # Fallback: grounded summary without inventing anything
    answer = (
        f"I can only answer questions directly supported by the current MRI analysis. "
        f"For this image, the model predicted {display_class} ({confidence_pct:.1f}%), "
        f"review status is {review_status}, and the four class scores are: {scores_str}. "
        "Please ask about the predicted category, confidence score, all four class scores, or review status."
    )
    return {"answer": answer, "answer_type": "grounded_fallback"}
