import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { UploadPanel } from "@components/UploadPanel";
import { DiagnosisCard } from "@components/DiagnosisCard";
import { ExplainabilityPanel } from "@components/ExplainabilityPanel";
import { ReportPreview } from "@components/ReportPreview";
import { HistoryDrawer } from "@components/HistoryDrawer";
import { visualThesis } from "@utils/theme";

const tabs = ["Diagnosis", "Explainability", "Report"];

const App = () => {
  const [activeTab, setActiveTab] = useState("Diagnosis");

  return (
    <div className="min-h-screen bg-canvas text-white">
      <div
        className="relative overflow-hidden"
        style={{
          background: visualThesis.gradients.hero
        }}
      >
        <div className="max-w-6xl mx-auto px-6 py-16 space-y-4">
          <p className="text-sm uppercase tracking-[0.5em] text-accent">RadiAI</p>
          <h1 className="text-5xl md:text-6xl font-semibold leading-tight">
            Unified multi-modal radiology intelligence with PDF-ready outputs.
          </h1>
          <p className="text-lg text-gray-300 md:w-2/3">
            Drag in any CT, MRI, X-ray, or ECG file. RadiAI auto-detects the modality, routes it to tailored models, and
            delivers explainability, severity, uncertainty, and reports from one surface.
          </p>
        </div>
      </div>
      <main className="max-w-6xl mx-auto px-6 py-12 space-y-8">
        <div className="grid lg:grid-cols-[1fr,1.5fr] gap-6">
          <div className="space-y-6">
            <UploadPanel />
            <HistoryDrawer />
          </div>
          <div className="space-y-6">
            <div className="glass rounded-full p-2 flex gap-2">
              {tabs.map((tab) => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab)}
                  className={`flex-1 rounded-full py-3 text-sm transition ${
                    activeTab === tab ? "bg-white text-canvas font-semibold" : "text-gray-400"
                  }`}
                >
                  {tab}
                </button>
              ))}
            </div>
            <AnimatePresence mode="wait">
              {activeTab === "Diagnosis" && (
                <motion.div key="diagnosis" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }}>
                  <DiagnosisCard />
                </motion.div>
              )}
              {activeTab === "Explainability" && (
                <motion.div key="explainability" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }}>
                  <ExplainabilityPanel />
                </motion.div>
              )}
              {activeTab === "Report" && (
                <motion.div key="report" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }}>
                  <ReportPreview />
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </div>
      </main>
    </div>
  );
};

export default App;
