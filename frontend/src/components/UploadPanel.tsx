import { useCallback, useState } from "react";
import { useAnalyze } from "@hooks/useAnalyze";
import { useAnalysisStore } from "@store/useAnalysisStore";
import { CloudArrowUpIcon } from "@heroicons/react/24/outline";
import classNames from "classnames";

export const UploadPanel = () => {
  const { analyze } = useAnalyze();
  const { loading, error } = useAnalysisStore();
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const handleFiles = useCallback(
    async (fileList: FileList | null) => {
      if (!fileList || !fileList.length) return;
      const file = fileList[0];
      setSelectedFile(file);
      try {
        await analyze(file);
      } catch (error) {
        console.error("Analysis failed", error);
      }
    },
    [analyze]
  );

  const onDrop = useCallback(
    async (event: React.DragEvent<HTMLLabelElement>) => {
      event.preventDefault();
      setDragActive(false);
      await handleFiles(event.dataTransfer.files);
    },
    [handleFiles]
  );

  return (
    <section className="glass rounded-3xl p-8 space-y-6 min-h-[360px]">
      <div>
        <p className="text-sm uppercase tracking-widest text-accent">Upload</p>
        <h2 className="text-2xl font-semibold mt-1">Drop a study or signal</h2>
        <p className="text-sm text-gray-400">
          RadiAI auto-detects modality, routes to the right model, and returns a PDF-ready diagnosis.
        </p>
      </div>
      <label
        onDragOver={(e) => {
          e.preventDefault();
          setDragActive(true);
        }}
        onDragLeave={() => setDragActive(false)}
        onDrop={onDrop}
        className={classNames(
          "border-2 border-dashed rounded-2xl flex flex-col items-center justify-center py-16 cursor-pointer transition-all",
          dragActive ? "border-accent/70 bg-white/5" : "border-white/10"
        )}
      >
        <CloudArrowUpIcon className="w-12 h-12 text-accent" />
        <p className="mt-4 text-lg font-medium">Drag & drop or click to browse</p>
        <p className="text-xs text-gray-400">PNG, JPG, DICOM, CSV up to 50 MB</p>
        <input
          type="file"
          className="sr-only"
          onChange={(event) => handleFiles(event.target.files)}
          accept=".png,.jpg,.jpeg,.tif,.tiff,.dicom,.dcm,.csv,.npy"
        />
      </label>
      {selectedFile && (
        <p className="text-xs text-gray-400">
          Selected: <span className="text-white">{selectedFile.name}</span>
        </p>
      )}
      {loading && <p className="text-sm text-accent animate-pulse">Analyzing...</p>}
      {error && <p className="text-sm text-red-400">{error}</p>}
    </section>
  );
};
