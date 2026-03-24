import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { UploadPanel } from "./UploadPanel";
import { useAnalysisStore } from "@store/useAnalysisStore";

describe("UploadPanel", () => {
  it("renders headline", () => {
    render(<UploadPanel />);
    expect(screen.getByText(/Drop a study/i)).toBeInTheDocument();
  });
});
