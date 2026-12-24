import React from "react";
import { ShieldAlert } from "lucide-react";

export default function DisclaimerBanner() {
  return (
    <aside
      role="note"
      className="rounded-xl border border-amber-200 bg-amber-50/80 px-4 py-3.5 text-xs leading-relaxed text-amber-950 sm:text-sm"
    >
      <div className="flex items-start gap-3">
        <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-amber-700" />
        <p>
          <strong>Medical Disclaimer:</strong> NeuroScan AI is an experimental
          AI-assisted image classification prototype. It is not a medical
          diagnostic tool and must not replace professional medical evaluation.
          All results require review by a qualified radiologist.
        </p>
      </div>
    </aside>
  );
}
