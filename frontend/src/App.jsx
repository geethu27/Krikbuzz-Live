import React, { useCallback, useEffect, useState } from "react";
import Navbar from "./components/Navbar";
import DisclaimerBanner from "./components/DisclaimerBanner";
import Dashboard from "./pages/Dashboard";
import MriAnalysis from "./pages/MriAnalysis";
import About from "./pages/About";
import { fetchHealth } from "./services/api";

export default function App() {
  const [activeTab, setActiveTab] = useState("dashboard");
  const [backendStatus, setBackendStatus] = useState({
    connected: false,
    modelLoaded: false,
    modelError: null,
    classes: ["glioma", "meningioma", "notumor", "pituitary"],
    analyzedCount: 0,
  });

  const refreshHealth = useCallback(async () => {
    try {
      const data = await fetchHealth();
      setBackendStatus({
        connected: true,
        modelLoaded: Boolean(data.model_loaded),
        modelError: data.model_error || null,
        classes: data.classes || ["glioma", "meningioma", "notumor", "pituitary"],
        analyzedCount: data.analyzed_count ?? 0,
      });
    } catch {
      setBackendStatus((prev) => ({
        ...prev,
        connected: false,
        modelLoaded: false,
      }));
    }
  }, []);

  useEffect(() => {
    refreshHealth();
    const timer = setInterval(refreshHealth, 15000);
    return () => clearInterval(timer);
  }, [refreshHealth]);

  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <Navbar
        activeTab={activeTab}
        onTabChange={setActiveTab}
        backendStatus={backendStatus}
      />

      <main className="mx-auto w-full max-w-7xl flex-1 space-y-6 px-4 py-6 sm:px-6 lg:px-8">
        {activeTab === "dashboard" && (
          <Dashboard
            backendStatus={backendStatus}
            onNavigateAnalysis={() => setActiveTab("analysis")}
          />
        )}
        {activeTab === "analysis" && (
          <MriAnalysis onAnalysisComplete={refreshHealth} />
        )}
        {activeTab === "about" && <About />}

        <DisclaimerBanner />
      </main>
    </div>
  );
}
