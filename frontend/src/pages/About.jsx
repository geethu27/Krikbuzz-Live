import React from "react";
import { Database, Cpu, ShieldCheck, AlertCircle } from "lucide-react";

export default function About() {
  return (
    <div className="space-y-6">
      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h1 className="text-2xl font-bold text-[#0F2942]">About NeuroScan AI</h1>
        <p className="mt-2 text-sm leading-relaxed text-slate-600">
          NeuroScan AI is an end-to-end brain MRI image classification prototype built with
          TensorFlow/Keras MobileNetV2 transfer learning, a Flask REST API backend, and a React
          dashboard. It is designed to assist with preliminary image review and transparent
          model explanation while keeping final clinical interpretation with qualified radiologists.
        </p>
      </section>

      <div className="grid gap-6 md:grid-cols-2">
        <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-3 flex items-center gap-2 text-[#0F2942]">
            <Database className="h-5 w-5 text-teal-600" />
            <h2 className="text-lg font-semibold">Dataset Overview</h2>
          </div>
          <ul className="space-y-2 text-sm text-slate-600">
            <li>
              <strong>Source:</strong> Mars-Shot-X Brain MRI Dataset (5,712 images across 4 classes).
            </li>
            <li>
              <strong>Classes:</strong> Glioma (1,321), Meningioma (1,339), No Tumor (1,595),
              Pituitary (1,457).
            </li>
            <li>
              <strong>Splitting:</strong> Exact MD5 duplicates are removed before creating a
              reproducible 70% / 15% / 15% stratified train / validation / internally held-out test split.
            </li>
          </ul>
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-3 flex items-center gap-2 text-[#0F2942]">
            <Cpu className="h-5 w-5 text-teal-600" />
            <h2 className="text-lg font-semibold">Model Architecture</h2>
          </div>
          <ul className="space-y-2 text-sm text-slate-600">
            <li>
              <strong>Backbone:</strong> MobileNetV2 pretrained on ImageNet (224×224 RGB input,
              scaled to [-1, 1]).
            </li>
            <li>
              <strong>Classification Head:</strong> GlobalAveragePooling2D → Dropout (0.3) → Dense
              (4, Softmax).
            </li>
            <li>
              <strong>Two-Stage Training:</strong> Feature-extraction training followed by careful
              upper-layer fine-tuning with EarlyStopping and ReduceLROnPlateau.
            </li>
          </ul>
        </section>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-3 flex items-center gap-2 text-[#0F2942]">
          <AlertCircle className="h-5 w-5 text-amber-600" />
          <h2 className="text-lg font-semibold">Known Limitations</h2>
        </div>
        <ul className="list-disc space-y-1.5 pl-5 text-sm text-slate-600">
          <li>
            The dataset provides four image-class labels only — not radiologist reports, tumor
            bounding boxes, staging, or clinical annotations.
          </li>
          <li>
            Patient identifiers are unavailable, so image-level splitting cannot guarantee
            patient-level separation.
          </li>
          <li>
            Softmax confidence scores are not medically calibrated probabilities.
          </li>
          <li>
            This prototype is not clinically validated and must never replace a qualified radiologist.
          </li>
        </ul>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="mb-2 flex items-center gap-2 text-[#0F2942]">
          <ShieldCheck className="h-5 w-5 text-teal-600" />
          <h2 className="text-lg font-semibold">Three-Layer Interpretation Principle</h2>
        </div>
        <p className="text-sm text-slate-600">
          NeuroScan AI clearly separates: <strong>(1) Deep learning model prediction</strong>,{" "}
          <strong>(2) Grounded explanation generated from that prediction</strong>, and{" "}
          <strong>(3) Final medical decision made by a qualified radiologist</strong>.
        </p>
      </section>
    </div>
  );
}
