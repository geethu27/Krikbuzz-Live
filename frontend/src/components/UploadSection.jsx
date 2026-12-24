import React, { useRef, useState } from "react";
import { UploadCloud, X, ScanSearch, Loader2, FileImage, AlertCircle } from "lucide-react";

const ALLOWED_TYPES = ["image/jpeg", "image/jpg", "image/png"];
const ALLOWED_EXTS = [".jpg", ".jpeg", ".png"];
const MAX_SIZE_BYTES = 10 * 1024 * 1024;

export default function UploadSection({
  selectedFile,
  previewUrl,
  onFileSelect,
  onClearFile,
  onAnalyze,
  isAnalyzing,
  error,
  onValidationError,
}) {
  const inputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);

  const validateAndSet = (file) => {
    if (!file) return;
    const lowerName = file.name.toLowerCase();
    const hasValidExt = ALLOWED_EXTS.some((ext) => lowerName.endsWith(ext));
    const hasValidMime = !file.type || ALLOWED_TYPES.includes(file.type.toLowerCase());

    if (!hasValidExt || !hasValidMime) {
      onValidationError("Invalid file type. Please upload a JPG, JPEG, or PNG brain MRI image.");
      return;
    }
    if (file.size === 0) {
      onValidationError("The selected file is empty.");
      return;
    }
    if (file.size > MAX_SIZE_BYTES) {
      onValidationError("File size exceeds the 10 MB limit.");
      return;
    }
    onFileSelect(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer?.files?.[0];
    validateAndSet(file);
  };

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-4 flex items-center justify-between gap-2">
        <div>
          <h2 className="text-lg font-semibold text-[#0F2942]">Upload Brain MRI Image</h2>
          <p className="text-sm text-slate-500">
            Upload a brain MRI image to begin AI-assisted review.
          </p>
        </div>
        <span className="rounded-lg bg-blue-50 px-2.5 py-1 text-xs font-medium text-[#0F2942]">
          JPG, JPEG, PNG • Max 10 MB
        </span>
      </div>

      {!previewUrl ? (
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={() => inputRef.current?.click()}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              inputRef.current?.click();
            }
          }}
          className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-12 text-center transition-colors ${
            isDragging
              ? "border-teal-500 bg-teal-50/60"
              : "border-slate-300 bg-slate-50/70 hover:border-[#0F2942] hover:bg-blue-50/40"
          }`}
        >
          <div className="mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-blue-100 text-[#0F2942]">
            <UploadCloud className="h-7 w-7" />
          </div>
          <p className="text-sm font-semibold text-[#0F2942]">
            Drag and drop your brain MRI image here
          </p>
          <p className="mt-1 text-xs text-slate-500">or click to browse from your device</p>
          <button
            type="button"
            className="mt-4 rounded-lg border border-slate-300 bg-white px-4 py-2 text-xs font-medium text-[#0F2942] shadow-xs hover:bg-slate-50"
          >
            Browse Files
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex flex-col gap-4 rounded-xl border border-slate-200 bg-slate-50 p-4 sm:flex-row sm:items-center">
            <div className="relative h-36 w-36 shrink-0 overflow-hidden rounded-xl border border-slate-200 bg-slate-900">
              <img
                src={previewUrl}
                alt="Uploaded brain MRI preview"
                className="h-full w-full object-contain"
              />
            </div>

            <div className="flex-1 space-y-2">
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2 text-sm font-semibold text-[#0F2942]">
                  <FileImage className="h-4 w-4 text-teal-600" />
                  <span className="break-all">{selectedFile?.name}</span>
                </div>
                <button
                  type="button"
                  onClick={onClearFile}
                  disabled={isAnalyzing}
                  title="Remove image"
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-600 hover:bg-rose-50 hover:text-rose-700 disabled:opacity-50"
                >
                  <X className="h-3.5 w-3.5" />
                  Remove
                </button>
              </div>
              <p className="text-xs text-slate-500">
                File size: {(selectedFile.size / 1024).toFixed(1)} KB • Ready for 224×224 RGB preprocessing
              </p>

              <div className="pt-2">
                <button
                  type="button"
                  onClick={onAnalyze}
                  disabled={isAnalyzing}
                  className="inline-flex items-center gap-2 rounded-xl bg-[#0F2942] px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-[#163a5c] disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {isAnalyzing ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" />
                      Analyzing MRI...
                    </>
                  ) : (
                    <>
                      <ScanSearch className="h-4 w-4 text-teal-300" />
                      Analyze MRI
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      <input
        ref={inputRef}
        type="file"
        accept=".jpg,.jpeg,.png,image/jpeg,image/png"
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0];
          validateAndSet(file);
          e.target.value = "";
        }}
      />

      {error && (
        <div className="mt-4 flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}
    </section>
  );
}
