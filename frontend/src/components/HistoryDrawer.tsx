import { useEffect } from "react";
import { useAnalyze } from "@hooks/useAnalyze";
import { useAnalysisStore } from "@store/useAnalysisStore";

export const HistoryDrawer = () => {
  const { fetchHistory } = useAnalyze();
  const history = useAnalysisStore((state) => state.history);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  return (
    <section className="glass rounded-3xl p-6 space-y-4">
      <header className="flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-widest text-gray-400">History</p>
          <h3 className="text-lg font-semibold">Recent analyses</h3>
        </div>
        <span className="text-xs text-gray-500">{history.length} cases</span>
      </header>
      <div className="space-y-3 max-h-[380px] overflow-y-auto pr-2">
        {history.length === 0 && <p className="text-sm text-gray-500">No history yet.</p>}
        {history.map((item) => (
          <div key={item.id} className="flex items-center justify-between border border-white/5 rounded-2xl px-4 py-3">
            <div>
              <p className="text-sm text-gray-400 uppercase">{item.modality}</p>
              <p className="text-base font-medium">{item.prediction}</p>
            </div>
            <div className="text-right">
              <p className="text-xs text-gray-500">{new Date(item.created_at).toLocaleString()}</p>
              <p className="text-sm text-accent">{(item.confidence * 100).toFixed(0)}%</p>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
};
