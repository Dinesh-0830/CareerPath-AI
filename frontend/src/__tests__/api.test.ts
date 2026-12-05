import { describe, expect, it, vi } from "vitest";
import { ApiError, apiRequest, buildApiUrl, resolveApiBaseUrl } from "../services/api";

describe("API URL configuration & error handling", () => {
  it("resolves Render production URL via VITE_API_URL without duplicate /api", () => {
    expect(
      resolveApiBaseUrl({
        VITE_API_URL: "https://careerpath-ai-mi6o.onrender.com",
        DEV: false,
        MODE: "production",
      })
    ).toBe("https://careerpath-ai-mi6o.onrender.com");

    expect(
      resolveApiBaseUrl({
        VITE_API_URL: "https://careerpath-ai-mi6o.onrender.com/",
        DEV: false,
        MODE: "production",
      })
    ).toBe("https://careerpath-ai-mi6o.onrender.com");

    expect(
      resolveApiBaseUrl({
        VITE_API_URL: "https://careerpath-ai-mi6o.onrender.com/api/",
        DEV: false,
        MODE: "production",
      })
    ).toBe("https://careerpath-ai-mi6o.onrender.com");

    const base = resolveApiBaseUrl({
      VITE_API_URL: "https://careerpath-ai-mi6o.onrender.com/api",
      DEV: false,
      MODE: "production",
    });
    expect(buildApiUrl("/api/auth/login", base)).toBe(
      "https://careerpath-ai-mi6o.onrender.com/api/auth/login"
    );
    expect(buildApiUrl("/uploads/avatars/a.png", base)).toBe(
      "https://careerpath-ai-mi6o.onrender.com/uploads/avatars/a.png"
    );
  });

  it("defaults production mode to Render backend and keeps localhost dev proxy relative", () => {
    expect(resolveApiBaseUrl({ VITE_API_URL: "", DEV: false, MODE: "production" })).toBe(
      "https://careerpath-ai-mi6o.onrender.com"
    );
    expect(resolveApiBaseUrl({ VITE_API_URL: "", DEV: true, MODE: "development" })).toBe("");
    expect(buildApiUrl("/api/auth/login", "")).toBe("/api/auth/login");
  });

  it("throws a descriptive ApiError when a 200 OK response has an empty body", async () => {
    globalThis.fetch = vi.fn(
      async () =>
        new Response("", {
          status: 200,
          headers: { "Content-Length": "0" },
        })
    );

    await expect(apiRequest("/api/auth/login", { method: "POST" })).rejects.toThrow(ApiError);
    await expect(apiRequest("/api/auth/login", { method: "POST" })).rejects.toThrow(
      /Empty response received from API/i
    );
  });
});
