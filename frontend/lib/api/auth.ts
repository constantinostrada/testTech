import { apiClient } from "./client";

interface TokenResponse {
  access_token: string;
  token_type: string;
}

export const authApi = {
  /**
   * Login with email + password.
   * Stores the JWT in localStorage on success.
   */
  async login(email: string, password: string): Promise<TokenResponse> {
    // FastAPI's OAuth2PasswordRequestForm expects form-encoded body
    const form = new URLSearchParams({ username: email, password });
    const response = await fetch("/api/v1/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: form.toString(),
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail ?? "Login failed");
    }

    const data: TokenResponse = await response.json();
    if (typeof window !== "undefined") {
      localStorage.setItem("access_token", data.access_token);
    }
    return data;
  },

  logout() {
    if (typeof window !== "undefined") {
      localStorage.removeItem("access_token");
    }
  },

  getToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("access_token");
  },
};
