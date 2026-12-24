import React, { useEffect, useState } from "react";
import UploadSection from "../components/UploadSection";
import PredictionResults from "../components/PredictionResults";
import ReviewSummaryCard from "../components/ReviewSummaryCard";
import AskNeuroScan from "../components/AskNeuroScan";
import { predictMri, extractErrorMessage } from "../services/api";

export default function MriAnalysis({ onAnalysisComplete }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState("");
  const [analysisResult, setAnalysisResult] = useState(null);
  const [chatHistory, setChatHistory] = useState([]);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const handleFileSelect = (file) => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setError("");
    setAnalysisResult(null);
    setChatHistory([]);
  };

  const handleClearFile = () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(null);
    setPreviewUrl("");
    setError("");
    setAnalysisResult(null);
    setChatHistory([]);
  };

  const handleAnalyze = async () => {
    if (!selectedFile) {
      setError("Please upload a brain MRI image before clicking Analyze MRI.");
      return;
    }

    setIsAnalyzing(true);
    setError("");
    try {
      const data = await predictMri(selectedFile);
      setAnalysisResult(data);
      setChatHistory([]);
      onAnalysisComplete?.();
    } catch (err) {
      setError(extractErrorMessage(err, "Failed to analyze MRI image."));
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="space-y-6">
      <UploadSection
        selectedFile={selectedFile}
        previewUrl={previewUrl}
        onFileSelect={handleFileSelect}
        onClearFile={handleClearFile}
        onAnalyze={handleAnalyze}
        isAnalyzing={isAnalyzing}
        error={error}
        onValidationError={(msg) => setError(msg)}
      />

      {analysisResult && (
        <>
          <PredictionResults result={analysisResult} previewUrl={previewUrl} />
          <div className="grid gap-6 lg:grid-cols-2">
            <ReviewSummaryCard summary={analysisResult.summary} />
            <AskNeuroScan
              analysis={analysisResult}
              chatHistory={chatHistory}
              onUpdateChat={setChatHistory}
            />
          </div>
        </>
      )}
    </div>
  );
}
