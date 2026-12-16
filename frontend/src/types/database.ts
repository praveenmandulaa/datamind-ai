export interface DatabaseHealthResponse {
  status: string;
  database: string;
  latency_ms: number | null;
  timestamp: string;
}

export interface SystemHealthResponse {
  status: string;
  application: string;
  version: string;
  environment: string;
  database: DatabaseHealthResponse;
  timestamp: string;
}
