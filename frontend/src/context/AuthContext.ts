import { createContext } from "react";
import type {
  AuthUser,
  LoginRequest,
  RegisterRequest,
} from "../types/auth";

export interface AuthContextValue {
  user: AuthUser | null;
  loading: boolean;
  signIn: (data: LoginRequest) => Promise<void>;
  signUp: (data: RegisterRequest) => Promise<void>;
  signOut: () => Promise<void>;
}

export const AuthContext =
  createContext<AuthContextValue | null>(null);
