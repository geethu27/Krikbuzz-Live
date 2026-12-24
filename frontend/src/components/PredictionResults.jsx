import React from "react";
import { AlertTriangle, CheckCircle2, Info } from "lucide-react";

const DISPLAY_NAMES = {
  glioma: "Glioma",
  meningioma: "Meningioma",
  notumor: "No Tumor",
  pituitary: "Pituitary",
};

export default function PredictionResults({ result, previewUrl }) {
  if (!result) return null;

  const {
    predicted_class,
    confidence,
    class_probabilities,
    review_status,
    review_message,
    is_uncertain,
    uncertainty_message,
    summary,
    image_info,
  } = result;

  const displayCategory = DISPLAY_NAMES[predicted_class] || predicted_class;
  const confidencePct = (Number(confidence) * 100).toFixed(1);
  const isReviewRequired = review_status === "REVIEW_REQUIRED";

  const sortedProbs = Object.entries(class_probabilities || {}).sort((a, b) => b[1] - a[1]);

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-[#0F2942]">AI Classification Results</h2>
          <p className="text-xs text-slate-500">
            Generated from the MobileNetV2 deep learning classifier (not a clinical diagnosis)
          </p>
        </div>

        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-xs font-semibold ${
            isReviewRequired
              ? "border border-amber-300 bg-amber-50 text-amber-900"
              : "border border-teal-300 bg-teal-50 text-teal-900"
          }`}
        >
          {isReviewRequired ? (
            <AlertTriangle className="h-3.5 w-3.5 text-amber-600" />
          ) : (
            <CheckCircle2 className="h-3.5 w-3.5 text-teal-600" />
          )}
          {isReviewRequired ? "REVIEW REQUIRED" : "NO TUMOR PREDICTED"}
        </span>
      </div>

      {/* Uncertain prediction banner */}
      {is_uncertain && (
        <div className="mb-5 flex items-start gap-2.5 rounded-xl border border-orange-300 bg-orange-50 px-4 py-3 text-sm font-medium text-orange-950">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-orange-600" />
          <span>{uncertainty_message || "Uncertain prediction – further review is required."}</span>
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Uploaded MRI Preview */}
        <div className="lg:col-span-4">
          <div className="overflow-hidden rounded-xl border border-slate-200 bg-slate-900">
            <img
              src={previewUrl}
              alt="Analyzed brain MRI"
              className="h-56 w-full object-contain"
            />
          </div>
          {image_info && (
            <div className="mt-2.5 rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-600">
              Original: {image_info.original_width}×{image_info.original_height} px •{" "}
              {image_info.format} ({image_info.original_mode} → RGB 224×224)
            </div>
          )}
        </div>

        {/* Scores & Explanation */}
        <div className="space-y-5 lg:col-span-8">
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="rounded-xl border border-blue-100 bg-blue-50/60 p-4">
              <span className="text-xs font-medium uppercase tracking-wider text-slate-500">
                Predicted Category
              </span>
              <p className="mt-1 text-2xl font-bold text-[#0F2942]">{displayCategory}</p>
            </div>
            <div className="rounded-xl border border-teal-100 bg-teal-50/50 p-4">
              <span className="text-xs font-medium uppercase tracking-wider text-slate-500">
                Model Confidence
              </span>
              <p className="mt-1 text-2xl font-bold text-teal-800">{confidencePct}%</p>
              <p className="mt-0.5 text-[11px] text-slate-500">
                Softmax score (not a calibrated probability)
              </p>
            </div>
          </div>

          {/* Class Probability Chart */}
          <div className="space-y-3">
            <h3 className="text-sm font-semibold text-[#0F2942]">Class Probability Distribution</h3>
            <div className="space-y-2.5">
              {sortedProbs.map(([clsName, prob]) => {
                const pct = (Number(prob) * 100).toFixed(1);
                const isTop = clsName === predicted_class;
                return (
                  <div key={clsName} className="space-y-1">
                    <div className="flex items-center justify-between text-xs font-medium">
                      <span className={isTop ? "font-semibold text-[#0F2942]" : "text-slate-600"}>
                        {DISPLAY_NAMES[clsName] || clsName}
                      </span>
                      <span className={isTop ? "font-semibold text-[#0F2942]" : "text-slate-500"}>
                        {pct}%
                      </span>
                    </div>
                    <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-100">
                      <div
                        className={`h-full rounded-full transition-all duration-300 ${
                          isTop
                            ? predicted_class === "notumor"
                              ? "bg-teal-600"
                              : "bg-[#0F2942]"
                            : "bg-blue-300"
                        }`}
                        style={{ width: `${Math.max(Number(prob) * 100, 1.5)}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Review & Explanation */}
          <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-700">
            <div className="flex items-start gap-2.5">
              <Info className="mt-0.5 h-4 w-4 shrink-0 text-[#0F2942]" />
              <div className="space-y-1">
                <p className="font-medium text-[#0F2942]">{review_message}</p>
                {summary?.explanation && <p className="text-xs text-slate-600">{summary.explanation}</p>}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
