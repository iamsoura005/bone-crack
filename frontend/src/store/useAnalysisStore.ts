import { create } from "zustand";

export type AnalysisResponse = {
  id: string;
  modality: string;
  prediction: string;
  confidence: number;
  uncertainty_flag: boolean;
  severity_score: number;
  explainability: {
    type: string;
    payload_path?: string;
    overlay_stats?: Record<string, number>;
  };
  class_probabilities: Record<string, number>;
  report: {
    report_path: string;
    download_url?: string;
  };
  created_at: string;
};

export type HistoryEntry = {
  id: string;
  modality: string;
  prediction: string;
  severity_score: number;
  confidence: number;
  created_at: string;
  preview_path?: string;
};

type State = {
  current?: AnalysisResponse;
  history: HistoryEntry[];
  loading: boolean;
  error?: string;
};

type Actions = {
  setCurrent: (payload?: AnalysisResponse) => void;
  setHistory: (items: HistoryEntry[]) => void;
  addHistory: (entry: HistoryEntry) => void;
  setLoading: (value: boolean) => void;
  setError: (message?: string) => void;
};

export const useAnalysisStore = create<State & Actions>((set, get) => ({
  current: undefined,
  history: [],
  loading: false,
  error: undefined,
  setCurrent: (payload) => set({ current: payload }),
  setHistory: (items) => set({ history: items }),
  addHistory: (entry) => set({ history: [entry, ...get().history].slice(0, 25) }),
  setLoading: (value) => set({ loading: value }),
  setError: (message) => set({ error: message })
}));
