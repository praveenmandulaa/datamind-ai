import { authApi } from "./api";
import type {
  LoginRequest,
  RegisterRequest,
  TokenResponse,
  AuthUser,
} from "../types/auth";

export async function login(data: LoginRequest) {
  const response = await authApi.post<TokenResponse>(
    "/auth/login",
    data,
  );

  return response.data;
}

export async function register(data: RegisterRequest) {
  const response = await authApi.post<AuthUser>(
    "/auth/register",
    data,
  );

  return response.data;
}

export async function logout() {
  await authApi.post("/auth/logout");
}
