import {
  useEffect,
  useState,
  type ReactNode,
} from "react";

import { useQueryClient } from "@tanstack/react-query";
import { AuthContext } from "./AuthContext";
import type {
  AuthUser,
  LoginRequest,
  RegisterRequest,
} from "../types/auth";

import * as authService from "../services/authService";
import { refreshSession } from "../services/api";
import { setAccessToken } from "../services/tokenStore";

export default function AuthProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);
  const queryClient = useQueryClient();

  useEffect(() => {
    let active = true;

    refreshSession()
      .then((result) => {
        if (active) setUser(result.user);
      })
      .catch(() => {
        if (active) setUser(null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    const onExpired = () => {
      setAccessToken(null);
      queryClient.clear();
      setUser(null);
    };

    window.addEventListener(
      "datamind:session-expired",
      onExpired,
    );

    return () => {
      active = false;

      window.removeEventListener(
        "datamind:session-expired",
        onExpired,
      );
    };
  }, [queryClient]);

  async function signIn(data: LoginRequest) {
    const result = await authService.login(data);

    queryClient.clear();
    setAccessToken(result.access_token);
    setUser(result.user);
  }

  async function signUp(data: RegisterRequest) {
    await authService.register(data);
    await signIn({
      email: data.email,
      password: data.password,
    });
  }

  async function signOut() {
    await authService.logout();

    setAccessToken(null);
    queryClient.clear();
    setUser(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        signIn,
        signUp,
        signOut,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}
