import "@testing-library/jest-dom";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { ThemeProvider } from "../contexts/ThemeContext";
import { LanguageProvider } from "../contexts/LanguageContext";
import { ToastProvider } from "../contexts/ToastContext";
import { AuthProvider } from "../contexts/AuthContext";
import { AssistantPage } from "../pages/AssistantPage";

function renderAssistant() {
  return render(
    <ThemeProvider>
      <LanguageProvider>
        <ToastProvider>
          <AuthProvider>
            <MemoryRouter>
              <AssistantPage />
            </MemoryRouter>
          </AuthProvider>
        </ToastProvider>
      </LanguageProvider>
    </ThemeProvider>
  );
}

describe("CareerPath AI Assistant UI", () => {
  beforeEach(() => {
    window.HTMLElement.prototype.scrollIntoView = vi.fn();
    localStorage.clear();
  });

  it("handles sending a message, empty validation, API failure + retry, New Chat, and Clear Chat", async () => {
    let chatAttempt = 0;
    globalThis.fetch = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = typeof input === "string" ? input : input.toString();

      if (url.includes("/api/assistant/suggestions")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({ questions: ["What career options are available for ECE?"] }),
        } as Response;
      }
      if (url.includes("/api/assistant/status")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            ai_mode: "local_hybrid_rag_fallback",
            external_llm_configured: false,
            languages_supported: ["en", "te", "mixed"],
            knowledge_counts: { careers: 30, projects: 42, courses: 14 },
          }),
        } as Response;
      }
      if (url.includes("/api/assistant/conversations") && (!init?.method || init.method === "GET")) {
        return { ok: true, status: 200, json: async () => [] } as Response;
      }
      if (url.endsWith("/api/assistant/conversations") && init?.method === "POST") {
        return {
          ok: true,
          status: 201,
          json: async () => ({ id: "conv-new", title: "New Career Chat", language: "en", messages: [] }),
        } as Response;
      }
      if (url.includes("/clear") && init?.method === "POST") {
        return {
          ok: true,
          status: 200,
          json: async () => ({ id: "conv-1", title: "New Career Chat", language: "en", messages: [] }),
        } as Response;
      }
      if (url.includes("/api/assistant/chat") && init?.method === "POST") {
        chatAttempt += 1;
        if (chatAttempt === 1) {
          return {
            ok: false,
            status: 503,
            json: async () => ({ detail: "AI service temporarily unavailable" }),
          } as Response;
        }
        return {
          ok: true,
          status: 200,
          json: async () => ({
            conversation_id: "conv-1",
            title: "ECE Career Guidance",
            reply: {
              id: "msg-ai-1",
              sender: "assistant",
              content: "With ECE + C + Python, Embedded Systems Engineer and IoT Developer fit well.",
              sources: [{ title: "Embedded Systems Engineer", category: "Career Role", reference: "Career Explorer" }],
              detected_language: "en",
              used_fallback: true,
              next_steps: ["Start Embedded C + STM32"],
            },
          }),
        } as Response;
      }

      return { ok: true, status: 200, json: async () => ({}) } as Response;
    });

    renderAssistant();

    expect(await screen.findByText(/CareerPath AI Assistant/i)).toBeInTheDocument();

    // 1. Empty message guard
    const sendBtn = screen.getByRole("button", { name: /Send/i });
    fireEvent.click(sendBtn);
    expect(await screen.findByText(/Please enter a career question before sending/i)).toBeInTheDocument();

    // 2. API failure + Retry
    const textarea = screen.getByPlaceholderText(/Ask about any B.Tech branch/i);
    fireEvent.change(textarea, { target: { value: "3rd-year ECE with C and Python" } });
    fireEvent.keyDown(textarea, { key: "Enter", shiftKey: false });

    expect(await screen.findByText(/Message failed to send/i)).toBeInTheDocument();
    const retryBtn = screen.getByRole("button", { name: /Retry/i });
    fireEvent.click(retryBtn);

    expect(
      await screen.findByText(/Embedded Systems Engineer and IoT Developer fit well/i)
    ).toBeInTheDocument();

    // 3. Clear Chat
    const clearBtn = screen.getByRole("button", { name: /Clear Chat/i });
    fireEvent.click(clearBtn);
    await waitFor(() => {
      expect(screen.queryByText(/Embedded Systems Engineer and IoT Developer fit well/i)).not.toBeInTheDocument();
    });

    // 4. New Chat
    const newBtn = screen.getByRole("button", { name: /New Chat/i });
    fireEvent.click(newBtn);
    expect(await screen.findByText(/New Career Chat/i)).toBeInTheDocument();
  });
});
