import React from "react";
import { Activity, Layers, Cpu, Server, ArrowRight, AlertTriangle } from "lucide-react";

export default function Dashboard({ backendStatus, onNavigateAnalysis }) {
  const cards = [
    {
      label: "MRI Images Analyzed",
      value: backendStatus.connected ? String(backendStatus.analyzedCount) : "—",
      subtext: "Current backend session",
      icon: Activity,
      tone: "text-[#0F2942] bg-blue-50",
    },
    {
      label: "Available Prediction Classes",
      value: String(backendStatus.classes?.length || 4),
      subtext: "Glioma, Meningioma, No Tumor, Pituitary",
      icon: Layers,
      tone: "text-teal-700 bg-teal-50",
    },
    {
      label: "Current Model Status",
      value: !backendStatus.connected
        ? "Unknown"
        : backendStatus.modelLoaded
        ? "Loaded"
        : "Not Loaded",
      subtext: backendStatus.modelLoaded
        ? "neuroscan_model.keras active"
        : "Export from Colab required",
      icon: Cpu,
      tone: backendStatus.modelLoaded
        ? "text-teal-700 bg-teal-50"
        : "text-amber-700 bg-amber-50",
    },
    {
      label: "Application Status",
      value: backendStatus.connected ? "Connected" : "Offline",
      subtext: backendStatus.connected ? "Flask API responding" : "Start backend on port 5000",
      icon: Server,
      tone: backendStatus.connected
        ? "text-teal-700 bg-teal-50"
        : "text-rose-700 bg-rose-50",
    },
  ];

  return (
    <div className="space-y-6">
      {/* Welcome Hero */}
      <section className="rounded-2xl border border-slate-200 bg-gradient-to-br from-[#0F2942] to-[#19436b] p-8 text-white shadow-sm">
        <div className="max-w-2xl space-y-3">
          <span className="inline-block rounded-full bg-white/10 px-3 py-1 text-xs font-medium text-teal-200">
            MobileNetV2 Transfer Learning Prototype
          </span>
          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">
            Welcome to NeuroScan AI
          </h1>
          <p className="text-base text-blue-100 sm:text-lg">
            AI-assisted Brain MRI Image Review
          </p>
          <p className="text-sm leading-relaxed text-blue-100/90">
            Upload a brain MRI image to run four-class deep learning classification, inspect
            class probability scores, generate a structured review summary, and ask grounded
            questions about the model output.
          </p>
          <div className="pt-2">
            <button
              type="button"
              onClick={onNavigateAnalysis}
              className="inline-flex items-center gap-2 rounded-xl bg-teal-500 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-teal-400"
            >
              Start MRI Analysis
              <ArrowRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      </section>

      {/* Model Missing Warning */}
      {backendStatus.connected && !backendStatus.modelLoaded && (
        <div className="flex items-start gap-3 rounded-xl border border-amber-300 bg-amber-50 px-4 py-3.5 text-sm text-amber-950">
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-700" />
          <div>
            <p className="font-semibold">Trained Model Not Loaded</p>
            <p className="text-xs text-amber-900">
              {backendStatus.modelError ||
                "Trained model not found. Please complete the Google Colab training process and add the exported model files."}
            </p>
          </div>
        </div>
      )}

      {/* Four Real-Data Information Cards */}
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {cards.map(({ label, value, subtext, icon: Icon, tone }) => (
          <div
            key={label}
            className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs"
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-500">{label}</span>
              <div className={`flex h-9 w-9 items-center justify-center rounded-xl ${tone}`}>
                <Icon className="h-4 w-4" />
              </div>
            </div>
            <p className="mt-3 text-2xl font-bold text-[#0F2942]">{value}</p>
            <p className="mt-1 text-xs text-slate-500">{subtext}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
