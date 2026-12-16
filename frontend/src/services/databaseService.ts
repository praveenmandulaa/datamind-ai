import api from "./api";
import type {
  DatabaseHealthResponse,
  SystemHealthResponse,
} from "../types/database";

export async function getDatabaseHealth():
  Promise<DatabaseHealthResponse> {
  const response = await api.get<DatabaseHealthResponse>(
    "/health/database",
    {
      validateStatus: (status) =>
        status === 200 || status === 503,
    },
  );

  return response.data;
}

export async function getSystemHealth():
  Promise<SystemHealthResponse> {
  const response = await api.get<SystemHealthResponse>(
    "/health/summary",
    {
      validateStatus: (status) =>
        status === 200 || status === 503,
    },
  );

  return response.data;
}
