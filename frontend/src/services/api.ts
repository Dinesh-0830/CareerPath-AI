const TOKEN_KEY = "careerpath_access_token";
const PRODUCTION_API_URL = "https://careerpath-ai-mi6o.onrender.com";

export function resolveApiBaseUrl(
  env: { VITE_API_URL?: string; DEV?: boolean; MODE?: string } = import.meta.env
): string {
  const configured = (env.VITE_API_URL || "").trim();
  if (configured) {
    // Strip trailing slashes and any accidental trailing /api so callers passing "/api/..." never get "/api/api/..."
    return configured.replace(/\/+$/, "").replace(/\/api$/i, "");
  }
  if (env.DEV || env.MODE === "test") {
    return "";
  }
  return PRODUCTION_API_URL;
}

export const API_BASE_URL = resolveApiBaseUrl();

export function buildApiUrl(path: string, baseUrl: string = API_BASE_URL): string {
  if (/^https?:\/\//i.test(path)) {
    return path;
  }
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  if (!baseUrl) {
    return normalizedPath;
  }
  return `${baseUrl}${normalizedPath}`;
}

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

export class ApiError extends Error {
  status: number;
  detail: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.status = status;
    this.detail = detail;
  }
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit & { isFormData?: boolean } = {}
): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});

  if (!options.isFormData && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const url = buildApiUrl(path);
  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`;
    try {
      const data = await response.json();
      if (typeof data?.detail === "string") {
        detail = data.detail;
      } else if (Array.isArray(data?.detail)) {
        detail = data.detail.map((e: { msg?: string }) => e.msg || "").join(", ");
      }
    } catch {
      // ignore json parse failure
    }
    throw new ApiError(response.status, detail);
  }

  if (response.status === 204) {
    return {} as T;
  }

  // Guard against misconfigured static-host 200 OK empty/HTML responses (e.g. Content-Length: 0)
  if (typeof response.text === "function") {
    const rawText = await response.text();
    if (!rawText.trim()) {
      throw new ApiError(
        response.status,
        `Empty response received from API (${url}). Verify VITE_API_URL points to the backend server.`
      );
    }
    try {
      return JSON.parse(rawText) as T;
    } catch {
      throw new ApiError(
        response.status,
        `Unexpected non-JSON response from API (${url}). Verify VITE_API_URL and CORS settings.`
      );
    }
  }

  return (await response.json()) as T;
}
