import { useAnalysisStore } from "@store/useAnalysisStore";
import { MRIOverlayViewer } from "./MRIOverlayViewer";

export const ExplainabilityPanel = () => {
  const current = useAnalysisStore((state) => state.current);

  if (!current) {
    return (
      <section className="glass rounded-3xl p-8 text-gray-500 text-sm flex items-center justify-center min-h-[260px]">
        Explainability overlays will land here once you analyze a study.
      </section>
    );
  }

  const assetPath = current.explainability.payload_path;
  const resolveSrc = (path?: string | null) => {
    if (!path) return undefined;
    if (path.startsWith("http")) return path;
    return path;
  };

  if (current.modality === "brain_mri") {
    return <MRIOverlayViewer explainabilityPath={assetPath ? resolveSrc(assetPath) : undefined} />;
  }

  return (
    <section className="glass rounded-3xl p-8 space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-xl font-semibold">Explainability</h3>
        <p className="text-xs text-gray-400 uppercase tracking-widest">{current.explainability.type}</p>
      </div>
      {assetPath ? (
        <img src={resolveSrc(assetPath)} alt="Explainability overlay" className="rounded-2xl w-full object-cover" />
      ) : (
        <p className="text-sm text-gray-400">Overlay metadata unavailable for this modality.</p>
      )}
    </section>
  );
};
