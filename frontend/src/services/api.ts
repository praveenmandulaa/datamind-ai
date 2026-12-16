import axios from "axios";
import type { TokenResponse } from "../types/auth";
import {
  getAccessToken,
  setAccessToken,
} from "./tokenStore";

const baseURL =
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000/api/v1";

export const authApi = axios.create({
  baseURL,
  withCredentials: true,
  timeout: 15000,
});

const api = axios.create({
  baseURL,
  withCredentials: true,
  timeout: 15000,
});

let refreshPromise: Promise<TokenResponse> | null = null;

export function refreshSession(): Promise<TokenResponse> {
  if (!refreshPromise) {
    refreshPromise = authApi
      .post<TokenResponse>("/auth/refresh")
      .then(({ data }) => {
        setAccessToken(data.access_token);
        return data;
      })
      .finally(() => {
        refreshPromise = null;
      });
  }

  return refreshPromise;
}

api.interceptors.request.use((config) => {
  const token = getAccessToken();

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;

    if (
      error.response?.status !== 401 ||
      !original ||
      original._retry
    ) {
      return Promise.reject(error);
    }

    original._retry = true;

    try {
      const result = await refreshSession();

      original.headers.Authorization =
        `Bearer ${result.access_token}`;

      return api(original);
    } catch (refreshError) {
      setAccessToken(null);

      window.dispatchEvent(
        new Event("datamind:session-expired"),
      );

      return Promise.reject(refreshError);
    }
  },
);

export default api;
