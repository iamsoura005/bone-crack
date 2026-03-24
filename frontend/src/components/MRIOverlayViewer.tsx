type Props = {
  explainabilityPath?: string | null;
};

export const MRIOverlayViewer = ({ explainabilityPath }: Props) => {
  return (
    <section className="glass rounded-3xl p-8 space-y-4">
      <header className="flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-widest text-gray-400">Brain MRI</p>
          <h3 className="text-xl font-semibold">Classification & Segmentation</h3>
        </div>
      </header>
      <div className="grid md:grid-cols-2 gap-4">
        <div className="rounded-2xl bg-black/40 border border-white/5 aspect-square flex items-center justify-center text-sm text-gray-400">
          Classification preview
        </div>
        <div className="rounded-2xl bg-black/40 border border-white/5 aspect-square flex items-center justify-center">
          {explainabilityPath ? (
            <img src={explainabilityPath} alt="Segmentation overlay" className="rounded-2xl object-cover w-full h-full" />
          ) : (
            <p className="text-sm text-gray-400">Segmentation overlay pending real Swin-UNet weights.</p>
          )}
        </div>
      </div>
    </section>
  );
};
