import "@testing-library/jest-dom";
import { render, screen, fireEvent } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import App from "../App";

globalThis.fetch = vi.fn(() =>
  Promise.resolve({
    ok: true,
    status: 200,
    json: () => Promise.resolve([]),
  } as Response)
);

describe("CareerPath AI Frontend", () => {
  it("renders landing page hero, slideshow controls, and bilingual toggle", () => {
    render(<App />);
    expect(screen.getAllByText(/CareerPath AI/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/Navigate Your B.Tech Career/i)).toBeInTheDocument();

    const nextBtn = screen.getByLabelText("Next project");
    fireEvent.click(nextBtn);
    expect(screen.getByText(/Slide 2 of/i)).toBeInTheDocument();

    const langBtn = screen.getByText("తెలుగు");
    fireEvent.click(langBtn);
    expect(screen.getByText(/మీ B.Tech కెరీర్‌ను/i)).toBeInTheDocument();
  });
});
