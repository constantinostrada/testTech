/**
 * Typed fetch wrapper for the FastAPI backend.
 *
 * - Automatically attaches the stored JWT from localStorage.
 * - Throws ApiError on non-2xx responses.
 */

const API_BASE =
  (typeof window !== "undefined" ? "" : process.env.NEXT_PUBLIC_API_URL) ?? "";

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string
  ) {
    super(message);
    this.name = "ApiError";
  }
}

interface RequestOptions extends Omit<RequestInit, "body"> {
  body?: unknown;
}

async function request<T>(endpoint: string, options: RequestOptions = {}): Promise<T> {
  const { body, headers: extraHeaders, ...rest } = options;

  const token =
    typeof window !== "undefined" ? localStorage.getItem("access_token") : null;

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(extraHeaders as Record<string, string>),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...rest,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    let detail = response.statusText;
    try {
      const json = await response.json();
      detail = json.detail ?? detail;
    } catch {
      /* ignore */
    }
    throw new ApiError(response.status, detail);
  }

  // 204 No Content
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const apiClient = {
  get:    <T>(url: string, opts?: RequestOptions) =>
    request<T>(url, { method: "GET",    ...opts }),
  post:   <T>(url: string, body?: unknown, opts?: RequestOptions) =>
    request<T>(url, { method: "POST",   body, ...opts }),
  patch:  <T>(url: string, body?: unknown, opts?: RequestOptions) =>
    request<T>(url, { method: "PATCH",  body, ...opts }),
  put:    <T>(url: string, body?: unknown, opts?: RequestOptions) =>
    request<T>(url, { method: "PUT",    body, ...opts }),
  delete: <T>(url: string, opts?: RequestOptions) =>
    request<T>(url, { method: "DELETE", ...opts }),
};
