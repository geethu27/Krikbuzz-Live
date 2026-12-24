import React from "react";
import { Brain, Activity, Info, LayoutDashboard, Wifi, WifiOff } from "lucide-react";

const NAV_ITEMS = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "analysis", label: "MRI Analysis", icon: Activity },
  { id: "about", label: "About", icon: Info },
];

export default function Navbar({ activeTab, onTabChange, backendStatus }) {
  const isConnected = backendStatus.connected;
  const modelLoaded = backendStatus.modelLoaded;

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur-sm">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3 sm:px-6 lg:px-8">
        {/* Brand Logo */}
        <button
          type="button"
          onClick={() => onTabChange("dashboard")}
          className="flex items-center gap-3 text-left focus:outline-none"
        >
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#0F2942] text-white shadow-sm">
            <Brain className="h-5 w-5 text-teal-300" />
          </div>
          <div>
            <span className="block text-lg font-bold tracking-tight text-[#0F2942]">
              NeuroScan AI
            </span>
            <span className="block text-xs text-slate-500">
              Brain MRI Review Assistant
            </span>
          </div>
        </button>

        {/* Navigation Tabs */}
        <nav className="flex items-center gap-1 rounded-xl bg-slate-100 p-1" aria-label="Main navigation">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
            const active = activeTab === id;
            return (
              <button
                key={id}
                type="button"
                onClick={() => onTabChange(id)}
                className={`flex items-center gap-2 rounded-lg px-3.5 py-2 text-sm font-medium transition-colors ${
                  active
                    ? "bg-[#0F2942] text-white shadow-sm"
                    : "text-slate-600 hover:bg-white hover:text-[#0F2942]"
                }`}
              >
                <Icon className="h-4 w-4" />
                <span>{label}</span>
              </button>
            );
          })}
        </nav>

        {/* Backend Connection Status */}
        <div className="flex items-center gap-2">
          <div
            className={`inline-flex items-center gap-2 rounded-full border px-3 py-1.5 text-xs font-medium ${
              isConnected
                ? modelLoaded
                  ? "border-teal-200 bg-teal-50 text-teal-800"
                  : "border-amber-200 bg-amber-50 text-amber-800"
                : "border-rose-200 bg-rose-50 text-rose-800"
            }`}
          >
            {isConnected ? (
              <Wifi className="h-3.5 w-3.5" />
            ) : (
              <WifiOff className="h-3.5 w-3.5" />
            )}
            <span>
              {isConnected
                ? modelLoaded
                  ? "Backend Connected • Model Ready"
                  : "Backend Connected • Model Missing"
                : "Backend Disconnected"}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}
