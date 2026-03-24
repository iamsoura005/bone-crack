import { useAnalysisStore } from "@store/useAnalysisStore";

export const ReportPreview = () => {
  const current = useAnalysisStore((state) => state.current);

  return (
    <section className="glass rounded-3xl p-8 space-y-4">
      <header className="flex items-center justify-between">
        <h3 className="text-xl font-semibold">Report Snapshot</h3>
        {current && (
          <span className="text-xs text-gray-500">
            Generated {new Date(current.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
          </span>
        )}
      </header>
      <div className="rounded-2xl border border-white/5 bg-black/30 p-6 min-h-[180px] text-sm text-gray-300 space-y-4">
        {current ? (
          <>
            <p>
              RadiAI completed AI review for the uploaded <span className="text-white">{current.modality}</span> study.
              Prediction <span className="text-white">{current.prediction}</span> with{" "}
              {(current.confidence * 100).toFixed(1)}% confidence.
            </p>
            <p>
              Severity meter: <span className="text-white">{(current.severity_score * 100).toFixed(0)}%</span>. Download
              the PDF for a signed record containing overlays, metrics, and escalation guidance.
            </p>
          </>
        ) : (
          <p>Report preview will appear once you run an analysis.</p>
        )}
      </div>
    </section>
  );
};
