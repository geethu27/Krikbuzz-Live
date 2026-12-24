import React, { useState } from "react";
import { ClipboardCopy, Check, FileText } from "lucide-react";

export default function ReviewSummaryCard({ summary }) {
  const [copied, setCopied] = useState(false);

  if (!summary?.summary_text) return null;

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(summary.summary_text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Clipboard API may be blocked in non-HTTPS contexts
    }
  };

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-4 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <FileText className="h-5 w-5 text-teal-600" />
          <h2 className="text-lg font-semibold text-[#0F2942]">MRI Review Summary</h2>
        </div>

        <button
          type="button"
          onClick={handleCopy}
          className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-[#0F2942] transition hover:bg-blue-50"
        >
          {copied ? (
            <>
              <Check className="h-3.5 w-3.5 text-teal-600" />
              Copied
            </>
          ) : (
            <>
              <ClipboardCopy className="h-3.5 w-3.5" />
              Copy Summary
            </>
          )}
        </button>
      </div>

      <pre className="whitespace-pre-wrap rounded-xl border border-slate-200 bg-slate-50 p-4 font-sans text-sm leading-relaxed text-slate-800">
        {summary.summary_text}
      </pre>
    </section>
  );
}
