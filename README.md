# NeuroScan AI – Brain MRI Review Assistant

## 1. Project Introduction
**NeuroScan AI** is an end-to-end, AI-assisted brain MRI image classification prototype. It combines a reproducible **MobileNetV2** transfer-learning pipeline in Google Colab, a **Flask** REST API backend for validated preprocessing and real-model inference, and a **React + Tailwind CSS** medical review dashboard featuring structured MRI Review Summaries and grounded **Ask NeuroScan AI** question-answering.

> **Disclaimer:** NeuroScan AI is an experimental AI-assisted image classification prototype. It is not a medical diagnostic tool and must not replace professional medical evaluation. All results require review by a qualified radiologist.

---

## 2. Problem Statement
Brain MRI interpretation requires specialized radiological expertise and careful review. Preliminary image triage and educational review workflows benefit from transparent AI prototypes that clearly surface class probabilities, flag uncertain or abnormal predictions for review, and avoid fabricating unsupported clinical claims.

---

## 3. Proposed Solution
NeuroScan AI implements a strict three-layer separation:
1. **Deep Learning Model Prediction:** A MobileNetV2 classifier trained on four MRI categories outputs raw softmax scores.
2. **Grounded Explanation & Summary:** The backend formats a structured **MRI Review Summary** and powers **Ask NeuroScan AI** strictly from verified prediction outputs and image metadata.
3. **Radiologist Final Review:** All tumor predictions (`glioma`, `meningioma`, `pituitary`) are marked `REVIEW_REQUIRED`, and `notumor` predictions explicitly state that disease is not ruled out.

---

## 4. Dataset Source & Inspection Findings
- **Repository:** [Mars-Shot-X-Dataset-](https://github.com/Sanvitha174/Mars-Shot-X-Dataset-/tree/main)
- **Archive URL:** `https://github.com/Sanvitha174/Mars-Shot-X-Dataset-/archive/refs/heads/main.zip`
- **Structure:** Contains `Training/` only (no official `Testing/` directory exists).
- **Total Usable Images:** **5,712** (0 corrupted images found)
  - `glioma`: 1,321
  - `meningioma`: 1,339
  - `notumor`: 1,595
  - `pituitary`: 1,457
- **Formats & Modes:** 5,707 JPEG, 5 PNG; color modes include `RGB` (3,236), `L` grayscale (2,472), `RGBA` (3), and `P` palette (1) — therefore preprocessing explicitly converts every image to `RGB`.
- **Duplicates:** 148 exact MD5 duplicate groups (191 extra files) are removed before splitting to prevent data leakage.
- **Annotation Scope:** The dataset provides **four image-class labels only** — not radiologist reports, bounding boxes, tumor staging, or patient identifiers.

---

## 5. Technologies Used
- **Deep Learning & Training:** Python, TensorFlow / Keras, MobileNetV2 (ImageNet weights), NumPy, Pillow, Scikit-learn, Matplotlib, Seaborn, Google Colab
- **Backend:** Python, Flask, Flask-CORS, TensorFlow/Keras, NumPy, Pillow, Pytest
- **Frontend:** React.js, Vite, Tailwind CSS, Lucide React, Axios

---

## 6. Model Architecture
- **Input:** `224 × 224 × 3` RGB image scaled to `[-1.0, 1.0]` via `mobilenet_v2.preprocess_input`
- **Backbone:** `MobileNetV2(include_top=False, weights="imagenet")`
- **Head:** `GlobalAveragePooling2D` → `Dropout(0.3)` → `Dense(4, activation="softmax")`

---

## 7. Training Process & How to Train in Google Colab
1. Open `training/NeuroScan_AI_Model_Training.ipynb` in **Google Colab** (enable GPU runtime: `Runtime -> Change runtime type -> T4 GPU`).
2. Run all cells sequentially from **Step 1** through **Step 11**:
   - **Step 1–3:** Downloads/extracts the dataset and verifies class counts, formats, dimensions, corrupted files, and duplicates.
   - **Step 4:** Deduplicates exact MD5 matches and creates a reproducible (`SEED=42`) **70% Train / 15% Validation / 15% Internally Held-Out Test** stratified split, with mild training-only augmentation.
   - **Step 5–6:** Trains the classification head (`Adam lr=1e-3`, `SparseCategoricalCrossentropy`, `EarlyStopping`, `ModelCheckpoint`, `ReduceLROnPlateau`).
   - **Step 7:** Unfreezes MobileNetV2 from layer 100 onward (keeping `BatchNormalization` frozen) and fine-tunes with `Adam lr=1e-5`.
   - **Step 8:** Evaluates on the internally held-out test set (accuracy, precision, recall, F1, confusion matrix, and Abnormal vs. No-Tumor sensitivity/false negatives).
   - **Step 9–11:** Exports `neuroscan_exports.zip`.

---

## 8. How to Export & Place the Trained Model
Extract `neuroscan_exports.zip` downloaded from Colab and place the files into:
- `backend/model/neuroscan_model.keras`
- `backend/model/class_names.json`
- `evaluation/evaluation_results.json`
- `evaluation/confusion_matrix.png`
- `evaluation/training_history.json`

---

## 9. Backend Setup & Running
```bash
cd backend
pip install -r requirements.txt
python app.py
```
The Flask server runs on `http://127.0.0.1:5000`.
If `neuroscan_model.keras` has not been placed in `backend/model/`, `/api/predict` returns HTTP `503` with:
`"Trained model not found. Please complete the Google Colab training process and add the exported model files."`

Run automated backend tests:
```bash
python -m pytest backend/tests/test_backend.py -v
```

---

## 10. Frontend Setup & Running
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser. Vite proxies `/api/*` requests to `http://127.0.0.1:5000`.

---

## 11. API Documentation
- `GET /api/health` — Returns backend status, `model_loaded` boolean, `model_error`, `classes`, and `analyzed_count`.
- `POST /api/predict` — Accepts `multipart/form-data` with `file` (`.jpg`, `.jpeg`, `.png`, max 10 MB). Returns `predicted_class`, `confidence`, `class_probabilities`, `review_status`, `is_uncertain`, `summary`, and `image_info`.
- `POST /api/ask` — Accepts JSON `{ "question": "...", "analysis": { ... } }` and returns a grounded answer without inventing unsupported clinical details.

---

## 12. Evaluation Results
Run `training/NeuroScan_AI_Model_Training.ipynb` in Google Colab to populate `evaluation/evaluation_results.json`, `evaluation/confusion_matrix.png`, and `evaluation/training_history.json` with your real trained model metrics.

---

## 13. Limitations & Future Improvements
- **Limitations:** Image-level splitting without patient IDs cannot guarantee patient-level separation; softmax scores are not calibrated probabilities; 2D slices lack 3D volumetric and clinical context; not medically validated.
- **Future Improvements:** Patient-grouped splitting, probability calibration (temperature scaling), Grad-CAM visual attribution overlays, and multi-slice DICOM support.
