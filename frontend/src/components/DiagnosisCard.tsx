import { useAnalysisStore } from "@store/useAnalysisStore";
import { ArrowDownTrayIcon } from "@heroicons/react/24/outline";
import { useAnalyze } from "@hooks/useAnalyze";
import { SeverityGauge } from "./SeverityGauge";
import { UncertaintyBadge } from "./UncertaintyBadge";

export const DiagnosisCard = () => {
  const current = useAnalysisStore((state) => state.current);
  const { downloadReport } = useAnalyze();

  if (!current) {
    return (
      <div className="glass rounded-3xl p-8 text-gray-400 text-sm flex items-center justify-center min-h-[280px]">
        Upload a study to unlock AI findings.
      </div>
    );
  }

  return (
    <div className="glass rounded-3xl p-8 space-y-4">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs uppercase tracking-widest text-gray-400">{current.modality}</p>
          <h3 className="text-3xl font-semibold mt-1">{current.prediction}</h3>
          <p className="text-sm text-gray-400">Confidence {(current.confidence * 100).toFixed(1)}%</p>
        </div>
        <button
          onClick={() => downloadReport(current.id)}
          className="inline-flex items-center gap-2 text-sm bg-accent/20 text-accent px-4 py-2 rounded-full hover:bg-accent/30 transition"
        >
          <ArrowDownTrayIcon className="w-4 h-4" /> PDF Report
        </button>
      </div>
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <SeverityGauge value={current.severity_score} />
        <UncertaintyBadge flagged={current.uncertainty_flag} />
      </div>
      <div>
        <p className="text-sm text-gray-400 uppercase tracking-widest">Class Probabilities</p>
        <div className="space-y-2 mt-2">
          {Object.entries(current.class_probabilities).map(([label, prob]) => (
            <div key={label}>
              <div className="flex justify-between text-xs text-gray-400">
                <span>{label}</span>
                <span>{(prob * 100).toFixed(1)}%</span>
              </div>
              <div className="h-2 bg-white/10 rounded-full overflow-hidden">
                <div className="h-full bg-accent" style={{ width: `${prob * 100}%` }} />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
