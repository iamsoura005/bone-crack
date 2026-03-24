import axios from "axios";
import { useCallback } from "react";
import { useAnalysisStore, AnalysisResponse, HistoryEntry } from "@store/useAnalysisStore";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api";

export const useAnalyze = () => {
  const { setCurrent, setHistory, setLoading, setError, addHistory } = useAnalysisStore();

  const analyze = useCallback(
    async (file: File) => {
      const formData = new FormData();
      formData.append("file", file);
      try {
        setLoading(true);
        const { data } = await axios.post<AnalysisResponse>(`${API_BASE}/analyze`, formData, {
          headers: { "Content-Type": "multipart/form-data" }
        });
        setCurrent(data);
        setError(undefined);
        addHistory({
          id: data.id,
          modality: data.modality,
          prediction: data.prediction,
          severity_score: data.severity_score,
          confidence: data.confidence,
          created_at: data.created_at,
          preview_path: data.explainability.payload_path
        });
        return data;
      } catch (error) {
        const message = axios.isAxiosError(error) ? error.response?.data?.detail ?? error.message : "Unexpected error";
        setError(message);
        throw error;
      } finally {
        setLoading(false);
      }
    },
    [setCurrent, setError, setLoading, addHistory]
  );

  const fetchHistory = useCallback(async () => {
    try {
      const { data } = await axios.get<{ items: HistoryEntry[] }>(`${API_BASE}/history`);
      setHistory(data.items);
    } catch (error) {
      console.error("Failed to fetch history", error);
    }
  }, [setHistory]);

  const downloadReport = useCallback(async (analysisId: string) => {
    const response = await axios.get(`${API_BASE}/report/${analysisId}`, { responseType: "blob" });
    const blob = new Blob([response.data], { type: "application/pdf" });
    const url = window.URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `RadiAI-${analysisId}.pdf`;
    anchor.click();
    window.URL.revokeObjectURL(url);
  }, []);

  return { analyze, fetchHistory, downloadReport };
};
